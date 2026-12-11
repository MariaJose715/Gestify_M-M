/*
 * Entrega 7 - Arquitectura del sistema (Modelo C4, niveles 1 a 3)
 * Proyecto: Gestify - Sistema de Reconocimiento e Interpretacion de Gestos
 * Curso: Ingenieria de Software I (man-4100553-1-2026-03)
 * Autoras: Maria Jose Cuadros Ortega y Mariana Zuluaga Yepes
 *
 * Abrir en https://structurizr.com/dsl (o Structurizr Lite) pegando este archivo.
 * Vistas generadas:
 *   C1 - Contexto       -> "C1_Contexto"
 *   C2 - Contenedores   -> "C2_Contenedores"
 *   C3 - Componentes    -> "C3_Componentes"
 *   Dinamica (flujo 1)  -> "Flujo_Reconocimiento"
 *   Dinamica (flujo 2)  -> "Flujo_Catalogo"
 * El nivel 4 (Codigo) se documenta con diagramas de clases UML en WhiteStarUML.
 */
workspace "Gestify" "Arquitectura C4 de Gestify. Autoras: Maria Jose Cuadros Ortega y Mariana Zuluaga Yepes." {

    model {
        # ------------------------------------------------------------ Personas
        operador = person "Operador por gestos" "Persona que redacta texto o ejecuta acciones presentando gestos de la mano frente a la camara."
        usuarioMR = person "Usuario con movilidad reducida" "Usuario con limitaciones motoras que usa gestos y navegacion por teclado como entrada alternativa."
        admin = person "Administrador / Configurador local" "Personaliza las equivalencias de los 8 gestos en el catalogo."

        # ------------------------------------------------- Sistemas externos
        camara = softwareSystem "Camara web" "Dispositivo de video USB o integrado. Entrega fotogramas BGR de 640x480 (DirectShow / V4L2 / AVFoundation)." "Externo"
        so = softwareSystem "Sistema operativo" "Portapapeles global, sistema de archivos local y cola de eventos de teclado del equipo del usuario." "Externo"

        # ---------------------------------------------------- Sistema principal
        gestify = softwareSystem "Gestify" "Reconoce 8 gestos estaticos de la mano en tiempo real y los convierte en texto, comandos de interfaz, acciones internas o teclas del sistema operativo. Procesamiento 100 % local." {

            app = container "Aplicacion de escritorio Gestify" "Captura video, detecta 21 landmarks, clasifica el gesto, aplica estabilidad y enfriamiento, e interpreta el gesto segun el modo activo." "Python 3.10+, CustomTkinter, OpenCV, MediaPipe" {

                ui = component "GestifyApp" "Interfaz grafica: vista previa, FPS, gesto y confianza, selector de modo, editor de texto, catalogo y ayuda. Orquesta la ejecucion de comandos y acciones." "CustomTkinter - src/main.py" "UI"
                worker = component "CameraWorker" "Hilo secundario: lee fotogramas, ejecuta el pipeline de vision y publica frames, estado y gestos en colas hilo-seguras. Libera la camara al detenerse." "threading.Thread + queue.Queue - src/camera.py"
                tracker = component "HandTracker" "Extrae las 21 coordenadas 3D de la mano y dibuja el esqueleto sobre el fotograma." "MediaPipe Hands / Tasks - src/hand_tracker.py"
                classifier = component "GestureClassifier" "Clasifica 8 gestos estaticos con reglas geometricas invariantes a escala y descarta confianza < 0,80." "Python - src/classifier.py"
                debounce = component "DebounceFilter" "Exige 3 fotogramas estables y aplica un enfriamiento de 1000 ms antes de emitir un gesto." "Python - src/debounce.py"
                interpreter = component "Interpreter" "Traduce el gesto a texto, comando, accion o tecla segun el modo activo (texto, comandos, acciones, global) y valida los valores del catalogo." "Python + pyautogui - src/interpreter.py"
                storage = component "Storage" "Carga, valida (incluida la no duplicidad RN-004) y guarda atomicamente el catalogo; restaura valores de fabrica y exporta texto UTF-8." "json + tempfile + os.replace - src/storage.py"
            }

            catalogo = container "Catalogo de gestos" "Configuracion del sistema y equivalencias de los 8 gestos por modo." "Archivo JSON - config/gestures_config.json" "Archivo"
            modelo = container "Modelo de landmarks" "Modelo preentrenado de deteccion de mano usado por MediaPipe." "hand_landmarker.task (float16) - assets/" "Archivo"
        }

        # ------------------------------------------------ Relaciones (C1)
        operador -> gestify "Presenta gestos y redacta texto con" "Webcam + GUI"
        usuarioMR -> gestify "Opera con gestos y teclado (Tab, flechas, Enter)" "GUI"
        admin -> gestify "Edita y restaura el catalogo de equivalencias de" "GUI"
        operador -> camara "Se ubica frente a" "30 a 100 cm"

        # ------------------------------------------- Relaciones (C2 y C3)
        operador -> ui "Observa la vista previa y usa el editor de texto de"
        usuarioMR -> ui "Navega con teclado por"
        admin -> ui "Edita equivalencias en la pestana Catalogo de"

        ui -> worker "Inicia, pausa y detiene" "start() / stop()"
        worker -> ui "Publica frames, estado y gestos emitidos" "queue.Queue (asincrono)"
        worker -> camara "Lee fotogramas 640x480" "cv2.VideoCapture"
        worker -> tracker "Envia cada fotograma para extraer landmarks" "process(frame)"
        worker -> classifier "Clasifica los 21 landmarks" "classify(landmarks)"
        worker -> debounce "Filtra estabilidad y enfriamiento" "update(gesture)"
        tracker -> modelo "Carga" "MediaPipe Tasks"
        ui -> interpreter "Consulta la equivalencia del gesto en el modo activo" "get_text / get_command / get_action / get_global"
        interpreter -> so "Envia teclas reales (Modo Global)" "pyautogui"
        ui -> storage "Carga, valida, guarda y restaura el catalogo; exporta texto" "load_config / save_config / restore_defaults / export_text"
        storage -> catalogo "Lee y escribe atomicamente" "JSON UTF-8"
        storage -> so "Escribe archivos .txt exportados" "File I/O UTF-8"
        ui -> so "Copia el texto al portapapeles" "pyperclip"
    }

    views {
        systemContext gestify "C1_Contexto" "Nivel 1 - Contexto: quien usa Gestify y con que sistemas externos se relaciona." {
            include *
            autoLayout lr
        }

        container gestify "C2_Contenedores" "Nivel 2 - Contenedores: aplicacion de escritorio y archivos locales que la componen." {
            include *
            autoLayout lr
        }

        component app "C3_Componentes" "Nivel 3 - Componentes de la aplicacion de escritorio Gestify." {
            include *
            autoLayout tb
        }

        dynamic app "Flujo_Reconocimiento" "Flujo critico 1: del fotograma al texto en pantalla (Modo Texto)." {
            worker -> camara "1. Lee un fotograma BGR"
            worker -> tracker "2. Extrae los 21 landmarks"
            worker -> classifier "3. Clasifica el gesto (confianza >= 0,80)"
            worker -> debounce "4. Verifica 3 frames estables y 1000 ms de enfriamiento"
            worker -> ui "5. Publica el gesto emitido en la cola"
            ui -> interpreter "6. Obtiene el texto equivalente del gesto"
            autoLayout lr
        }

        dynamic app "Flujo_Catalogo" "Flujo critico 2: edicion, validacion y persistencia del catalogo." {
            admin -> ui "1. Modifica una equivalencia y pulsa Guardar catalogo"
            ui -> interpreter "2. Valida comandos, acciones y teclas globales"
            ui -> storage "3. Valida estructura y no duplicidad y guarda"
            storage -> catalogo "4. Escribe el JSON de forma atomica"
            autoLayout lr
        }

        styles {
            element "Element" {
                color #ffffff
            }
            element "Person" {
                shape Person
                background #08427b
            }
            element "Software System" {
                background #1168bd
            }
            element "Externo" {
                background #999999
            }
            element "Container" {
                background #438dd5
            }
            element "Archivo" {
                shape Folder
                background #2e7d32
            }
            element "Component" {
                background #85bbf0
                color #000000
            }
            element "UI" {
                shape WebBrowser
            }
        }

        theme default
    }
}
