# Especificación de requisitos — Gestify

Este documento recoge los requisitos de la ERS v0.9 de Gestify con su numeración original: **31 requisitos funcionales** (REQ-F-001 a REQ-F-031), 12 no funcionales (REQ-NFR) y 4 de interfaz (REQ-I). Los mismos identificadores aparecen en los comentarios del código y en las historias de usuario de Jira (GEST-xx).

## 1. Descripción del producto

Gestify es una aplicación de escritorio que reconoce 8 gestos estáticos de una mano con una webcam y los interpreta como texto, comandos de navegación o acciones internas, según el modo elegido (Texto, Comandos o Acciones). Las imágenes se procesan solo en la memoria del equipo: no se graban, no se guardan en archivos y no se envían a destinos remotos.

La aplicación incluye además funciones complementarias (Modo Global, vocabularios, publicación por MQTT y filtro de señal). No forman parte de los 31 requisitos y se describen en el [README](../README.md) y en la [arquitectura](arquitectura.md).

## 2. Requisitos funcionales (31)

Prioridad según la ERS: *Must* (obligatorio), *Should* (importante), *Could* (deseable).

### Cámara y captura

#### REQ-F-001 — Presentar pantalla inicial

- **Prioridad:** Must · **Historia:** HU-01 · GEST-11
- **Descripción:** Al abrir la aplicación, el sistema debe mostrar una pantalla principal con el estado de la cámara y los controles para iniciar el reconocimiento.
- **Criterio de aceptación:** Dada una apertura normal, se visualizan el estado «cámara detenida» y el control «Iniciar» sin iniciar captura automáticamente.
- **Implementación:** `GestifyApp.__init__` abre con la cámara detenida y el botón «Iniciar cámara»
- **Verificación:** Manual

#### REQ-F-002 — Solicitar autorización de cámara

- **Prioridad:** Must · **Historia:** HU-02 · GEST-12
- **Descripción:** Antes de acceder a imágenes de la cámara, el sistema debe solicitar la autorización correspondiente mediante el mecanismo del entorno de ejecución.
- **Criterio de aceptación:** Si el usuario deniega la autorización, no se muestra imagen ni se inicia el reconocimiento; si la concede, se habilita la captura.
- **Implementación:** `GestifyApp._request_camera_permission`; si el sistema operativo niega el permiso, `CameraWorker` publica el error
- **Verificación:** Manual

#### REQ-F-003 — Listar cámaras disponibles

- **Prioridad:** Should · **Historia:** HU-03 · GEST-13
- **Descripción:** El sistema debe mostrar las cámaras de video detectadas y disponibles para la aplicación.
- **Criterio de aceptación:** Con dos cámaras conectadas se muestran dos opciones distinguibles; sin cámaras, se informa que no hay dispositivos disponibles.
- **Implementación:** `CameraWorker.list_cameras`, `GestifyApp._detect_cameras`
- **Verificación:** `tests/test_camera.py`

#### REQ-F-004 — Seleccionar cámara

- **Prioridad:** Should · **Historia:** HU-03 · GEST-13
- **Descripción:** El sistema debe permitir seleccionar una cámara disponible como fuente de captura.
- **Criterio de aceptación:** Dadas dos cámaras detectadas, al seleccionar una se utiliza esa fuente al iniciar la sesión.
- **Implementación:** `GestifyApp._on_camera_select`
- **Verificación:** Manual

#### REQ-F-005 — Iniciar captura

- **Prioridad:** Must · **Historia:** HU-04 · GEST-14
- **Descripción:** El sistema debe permitir iniciar la captura de video desde la cámara autorizada, utilizando la fuente seleccionada o una fuente predeterminada cuando no se haya elegido otra.
- **Criterio de aceptación:** Dada una cámara autorizada y disponible, al activar «Iniciar» comienza la vista previa y el estado cambia a «capturando».
- **Implementación:** `GestifyApp.start_camera`, `CameraWorker.run`
- **Verificación:** Manual (cámara física)

#### REQ-F-006 — Detener captura

- **Prioridad:** Must · **Historia:** HU-05 · GEST-15
- **Descripción:** El sistema debe permitir detener la captura de video durante una sesión de reconocimiento.
- **Criterio de aceptación:** Al seleccionar «Detener», deja de actualizarse la imagen y el estado cambia a «cámara detenida».
- **Implementación:** `GestifyApp.pause_camera`, `CameraWorker.stop`
- **Verificación:** Manual (cámara física)

#### REQ-F-007 — Mostrar vista previa

- **Prioridad:** Must · **Historia:** HU-04 · GEST-14
- **Descripción:** Durante una captura activa, el sistema debe mostrar una vista previa de la imagen recibida desde la cámara.
- **Criterio de aceptación:** Con captura activa, el usuario observa su mano en la vista previa; con captura detenida, la vista previa deja de actualizarse.
- **Implementación:** `CameraWorker.run` → `frame_queue` → `GestifyApp._display_frame`
- **Verificación:** Manual (cámara física)

### Reconocimiento

#### REQ-F-008 — Detectar presencia de mano

- **Prioridad:** Must · **Historia:** HU-07 · GEST-17
- **Descripción:** El sistema debe identificar si hay una mano visible en la región de captura antes de intentar clasificar un gesto.
- **Criterio de aceptación:** En una secuencia de prueba sin manos se muestra el estado «sin mano detectada»; al introducir una mano visible se habilita la clasificación.
- **Implementación:** `HandTracker.process`; el estado lleva `hand` y la interfaz muestra «sin mano detectada»
- **Verificación:** Manual (cámara física)

#### REQ-F-009 — Clasificar gesto del catálogo

- **Prioridad:** Must · **Historia:** HU-07 · GEST-17
- **Descripción:** El sistema debe comparar el gesto de una mano detectada con el catálogo activo de ocho gestos estáticos predefinidos y producir una etiqueta cuando exista coincidencia válida.
- **Criterio de aceptación:** En un ensayo con gestos del catálogo, cada detección válida produce una de las ocho etiquetas documentadas; nunca una etiqueta fuera del catálogo.
- **Implementación:** `GestureClassifier.classify` (8 etiquetas)
- **Verificación:** `tests/test_classifier.py`

#### REQ-F-010 — Gestionar gesto no reconocido

- **Prioridad:** Must · **Historia:** HU-08 · GEST-18
- **Descripción:** Cuando el puntaje de coincidencia de la clasificación sea inferior al umbral provisional de 0,80 (escala 0–1), el sistema debe indicar «gesto no reconocido» sin producir texto ni ejecutar comandos o acciones.
- **Criterio de aceptación:** Dada una clasificación con puntaje inferior a 0,80, aparece el mensaje y no se modifica el resultado ni se ejecuta una acción.
- **Implementación:** `GestureClassifier.classify` (umbral 0,80); la interfaz muestra «gesto no reconocido»
- **Verificación:** `tests/test_classifier.py`

#### REQ-F-011 — Mostrar resultado reconocido

- **Prioridad:** Must · **Historia:** HU-07 · GEST-17
- **Descripción:** Después de reconocer válidamente un gesto, el sistema debe mostrar su etiqueta en la interfaz.
- **Criterio de aceptación:** Tras presentar un gesto válido, se muestra la etiqueta correspondiente y permanece visible hasta un nuevo resultado o la detención.
- **Implementación:** `GestifyApp._show_gesture_label`; el último resultado sigue visible
- **Verificación:** Manual

#### REQ-F-012 — Evitar activaciones repetidas involuntarias

- **Prioridad:** Must · **Historia:** HU-09 · GEST-19
- **Descripción:** El sistema debe generar una sola activación por gesto reconocido mientras la mano permanezca sosteniendo la misma postura, y permitir una nueva activación tras retirar la mano al menos un segundo.
- **Criterio de aceptación:** Al mantener el mismo gesto durante 3 segundos se produce una sola activación; después de retirar la mano 1 segundo y repetirlo se produce otra.
- **Implementación:** `DebounceFilter.update` (3 fotogramas, 1000 ms de enfriamiento, rearme tras 1 s sin mano)
- **Verificación:** `tests/test_debounce.py`

### Interpretación

#### REQ-F-013 — Seleccionar modo de interpretación

- **Prioridad:** Must · **Historia:** HU-10 · GEST-20
- **Descripción:** El sistema debe permitir al usuario seleccionar uno de los modos «Texto», «Comandos» o «Acciones» antes o durante una sesión.
- **Criterio de aceptación:** Al elegir un modo, la interfaz muestra el modo activo y las activaciones posteriores utilizan únicamente las asociaciones de ese modo.
- **Implementación:** `Interpreter.set_mode`, `GestifyApp._on_mode_change`
- **Verificación:** `tests/test_interpreter.py`

#### REQ-F-014 — Resolver equivalencia de texto

- **Prioridad:** Must · **Historia:** HU-13 · GEST-23
- **Descripción:** En el modo «Texto», el sistema debe obtener la palabra o frase asociada al gesto reconocido en la configuración activa.
- **Criterio de aceptación:** Dado un gesto asociado a «Hola», el resultado interpretado en modo Texto es exactamente «Hola».
- **Implementación:** `Interpreter.get_text`
- **Verificación:** `tests/test_interpreter.py`

#### REQ-F-015 — Añadir texto interpretado

- **Prioridad:** Must · **Historia:** HU-13 · GEST-23
- **Descripción:** En el modo «Texto», el sistema debe añadir a un área de salida la palabra o frase asociada a cada activación válida, conservando el orden de aparición.
- **Criterio de aceptación:** Al activar consecutivamente gestos asociados a «Hola» y «Gracias», el área de salida presenta «Hola Gracias» en ese orden.
- **Implementación:** `GestifyApp._insert_text`
- **Verificación:** Manual

#### REQ-F-016 — Copiar texto generado

- **Prioridad:** Must · **Historia:** HU-14 · GEST-24
- **Descripción:** El sistema debe permitir copiar al portapapeles del equipo el contenido actual del área de texto mediante un control explícito.
- **Criterio de aceptación:** Con «Hola Gracias» en el área, al pulsar «Copiar», el portapapeles contiene exactamente «Hola Gracias».
- **Implementación:** `GestifyApp._copy_text` (`pyperclip`)
- **Verificación:** Manual

#### REQ-F-017 — Limpiar área de texto

- **Prioridad:** Must · **Historia:** HU-15 · GEST-25
- **Descripción:** El sistema debe permitir vaciar el área de texto generado mediante un control que solicite confirmación cuando exista contenido.
- **Criterio de aceptación:** Con texto no vacío, «Limpiar» solicita confirmación; «Cancelar» conserva el texto y «Confirmar» lo elimina.
- **Implementación:** `GestifyApp._clear_text` (pide confirmación)
- **Verificación:** Manual

#### REQ-F-018 — Exportar texto a archivo

- **Prioridad:** Could · **Historia:** HU-16 · GEST-26
- **Descripción:** El sistema debe permitir guardar el texto generado en un archivo local de formato TXT mediante una acción explícita del usuario.
- **Criterio de aceptación:** Con texto generado, al elegir «Guardar TXT» se crea un archivo UTF-8 cuyo contenido coincide con el área de texto.
- **Implementación:** `storage.export_text`, `GestifyApp._export_text`
- **Verificación:** `tests/test_storage.py`

#### REQ-F-019 — Resolver equivalencia de comando

- **Prioridad:** Must · **Historia:** HU-11 · GEST-21
- **Descripción:** En el modo «Comandos», el sistema debe obtener el comando de navegación interna asociado al gesto reconocido según la configuración activa.
- **Criterio de aceptación:** Dado un gesto asociado a «Ir al catálogo», se identifica ese comando y no se agrega texto al mensaje.
- **Implementación:** `Interpreter.get_command`
- **Verificación:** `tests/test_interpreter.py`

#### REQ-F-020 — Ejecutar comando de navegación

- **Prioridad:** Must · **Historia:** HU-11 · GEST-21
- **Descripción:** El sistema debe ejecutar dentro de su propia interfaz el comando de navegación obtenido de un gesto válido.
- **Criterio de aceptación:** Dado el comando «Ir al catálogo», la vista activa cambia al catálogo; no se ejecutan acciones en aplicaciones externas.
- **Implementación:** `GestifyApp._run_command`
- **Verificación:** Manual

#### REQ-F-021 — Resolver equivalencia de acción

- **Prioridad:** Must · **Historia:** HU-12 · GEST-22
- **Descripción:** En el modo «Acciones», el sistema debe identificar la operación interna asociada al gesto reconocido en la configuración activa.
- **Criterio de aceptación:** Dado un gesto asociado a «Copiar texto», se selecciona esa operación sin cambiar de modo ni agregar texto.
- **Implementación:** `Interpreter.get_action`
- **Verificación:** `tests/test_interpreter.py`

#### REQ-F-022 — Ejecutar acción interna

- **Prioridad:** Must · **Historia:** HU-12 · GEST-22
- **Descripción:** El sistema debe ejecutar la operación interna asociada a un gesto válido del modo «Acciones», respetando las confirmaciones exigidas por dicha operación.
- **Criterio de aceptación:** Dado «Copiar texto», se copia el contenido; dada «Limpiar texto» con contenido, se solicita confirmación antes de borrar.
- **Implementación:** `GestifyApp._run_action`
- **Verificación:** Manual

### Catálogo

#### REQ-F-023 — Consultar catálogo de gestos

- **Prioridad:** Must · **Historia:** HU-17 · GEST-27
- **Descripción:** El sistema debe mostrar una lista de los ocho gestos reconocibles del catálogo activo.
- **Criterio de aceptación:** Al abrir «Catálogo», se visualizan ocho elementos con nombre identificable, sin elementos ajenos al catálogo.
- **Implementación:** `GestifyApp._build_catalog_page`
- **Verificación:** Manual

#### REQ-F-024 — Consultar detalle de gesto

- **Prioridad:** Should · **Historia:** HU-17 · GEST-27
- **Descripción:** El sistema debe permitir consultar para cada gesto del catálogo una descripción de la postura y sus equivalencias en los tres modos.
- **Criterio de aceptación:** Al abrir un gesto, se muestra su descripción y las asociaciones de Texto, Comandos y Acciones vigentes.
- **Implementación:** `GestifyApp._show_gesture_detail`
- **Verificación:** Manual

#### REQ-F-025 — Editar asociación de gesto

- **Prioridad:** Should · **Historia:** HU-18 · GEST-28
- **Descripción:** El sistema debe permitir modificar la salida asociada a un gesto del catálogo para uno de los tres modos, sin alterar el gesto que reconoce el modelo.
- **Criterio de aceptación:** Al cambiar la asociación textual de un gesto a «Buenos días», el siguiente reconocimiento en modo Texto produce «Buenos días».
- **Implementación:** `GestifyApp._collect_catalog_config`, `GestifyApp._save_catalog`
- **Verificación:** `tests/test_storage.py`

#### REQ-F-026 — Validar asociaciones configuradas

- **Prioridad:** Should · **Historia:** HU-18 · GEST-28
- **Descripción:** Antes de guardar una asociación, el sistema debe rechazar valores vacíos y operaciones que no pertenezcan al conjunto permitido para el modo seleccionado.
- **Criterio de aceptación:** Una asociación vacía o un comando inexistente genera un mensaje de error y no modifica la configuración vigente.
- **Implementación:** `storage.validate_config`, `Interpreter.validate_config_values`
- **Verificación:** `tests/test_storage.py`, `tests/test_interpreter.py`

#### REQ-F-027 — Conservar configuración local

- **Prioridad:** Should · **Historia:** HU-18 · GEST-28
- **Descripción:** El sistema debe guardar localmente las asociaciones válidas de los gestos y recuperarlas en la siguiente apertura de la aplicación.
- **Criterio de aceptación:** Después de cambiar una asociación, cerrar y abrir la aplicación, se recupera el mismo valor en 10 de 10 pruebas.
- **Implementación:** `storage.save_config` / `load_config` (escritura atómica en JSON)
- **Verificación:** `tests/test_storage.py`

#### REQ-F-028 — Restablecer asociaciones predeterminadas

- **Prioridad:** Should · **Historia:** HU-19 · GEST-29
- **Descripción:** El sistema debe permitir restablecer las asociaciones originales del catálogo después de una confirmación del usuario.
- **Criterio de aceptación:** Tras modificar dos asociaciones, al confirmar «Restablecer», ambas recuperan sus valores predeterminados.
- **Implementación:** `storage.restore_defaults`, `GestifyApp._reset_catalog`
- **Verificación:** `tests/test_storage.py`

### Fallos y ayuda

#### REQ-F-029 — Informar fallos de cámara

- **Prioridad:** Must · **Historia:** HU-06 · GEST-16
- **Descripción:** El sistema debe informar al usuario cuando no exista cámara disponible, se deniegue el permiso o se interrumpa la captura, sin continuar interpretando gestos.
- **Criterio de aceptación:** En cada una de las tres condiciones, se presenta un mensaje específico y no se ejecutan nuevas activaciones hasta restablecer la captura.
- **Implementación:** `CameraWorker._publish_error` (sin cámara, permiso denegado, señal perdida), `GestifyApp._apply_status`
- **Verificación:** Manual (cámara física)

#### REQ-F-030 — Mostrar instrucciones de uso

- **Prioridad:** Should · **Historia:** HU-20 · GEST-30
- **Descripción:** El sistema debe proporcionar instrucciones visibles para ubicar la mano, iniciar o detener la captura y cambiar el modo de interpretación.
- **Criterio de aceptación:** Desde la pantalla principal se accede a instrucciones que describen esas tres operaciones y el alcance limitado del catálogo.
- **Implementación:** `GestifyApp._build_help_page`
- **Verificación:** Manual

#### REQ-F-031 — Descartar imágenes temporales al detener

- **Prioridad:** Must · **Historia:** HU-05 · GEST-15
- **Descripción:** Al detener una sesión, el sistema debe liberar los fotogramas temporales utilizados para el reconocimiento y no conservarlos como archivos persistentes.
- **Criterio de aceptación:** Tras detener la captura, no existen archivos de imagen o video generados por la sesión y el búfer de captura deja de estar disponible para nuevas clasificaciones.
- **Implementación:** `GestifyApp.pause_camera` y `_clear_preview`: el hilo termina, se vacían las colas y se borra la vista previa; nunca se escriben imágenes a disco
- **Verificación:** Manual

## 3. Requisitos no funcionales

| ID | Atributo | Prioridad | Criterio de aceptación |
|----|----------|-----------|------------------------|
| REQ-NFR-001 | Latencia de reconocimiento | Must | Prueba de 200 presentaciones de gestos del catálogo; al menos 190 muestran la etiqueta en ≤1,5 s, con cámara a 640×480 y equipo de referencia documentado. |
| REQ-NFR-002 | Fluidez de vista previa | Should | Se registra la tasa de cuadros durante 10 minutos; el promedio es ≥12 FPS. |
| REQ-NFR-003 | Exactitud del reconocimiento | Must | Con 3 participantes, 8 gestos y 10 intentos por gesto y participante (240 intentos), al menos 204 clasificaciones coinciden con la etiqueta esperada. |
| REQ-NFR-004 | Control de falsos positivos | Must | De 100 presentaciones de gestos no catalogados, no más de 10 producen una activación de texto, comando o acción. |
| REQ-NFR-005 | Tiempo de aviso ante fallo de cámara | Must | En 10 desconexiones controladas, el mensaje aparece en ≤3 s en los 10 ensayos. |
| REQ-NFR-006 | Procesamiento local de imágenes | Must | Con una captura de tráfico de red durante una sesión de 15 minutos, no se detecta envío de fotogramas, video ni derivados de imagen a destinos remotos. |
| REQ-NFR-007 | Ausencia de grabación automática | Must | Antes y después de una sesión de 15 minutos se inspeccionan los directorios de datos de la aplicación y no aparecen archivos de imagen o video creados por la sesión. |
| REQ-NFR-008 | Operación por teclado | Should | En una prueba de recorrido, el 100 % de los controles visibles se alcanza mediante Tab y se activa con Enter o Espacio, según corresponda. |
| REQ-NFR-009 | Contraste de texto | Should | Una inspección con herramienta de contraste confirma ≥4,5:1 en todas las etiquetas y textos informativos evaluados. |
| REQ-NFR-010 | Tiempo de apertura | Should | En 10 aperturas desde estado cerrado, las 10 muestran la pantalla inicial utilizable en ≤5 s. |
| REQ-NFR-011 | Compatibilidad con cámaras habituales | Must | En el equipo de prueba se ejecutan sesiones de 5 minutos con una cámara integrada y otra USB; ambas entregan vista previa y permiten reconocimiento. |
| REQ-NFR-012 | Estabilidad de sesión | Should | Una prueba de 30 minutos con gestos intermitentes finaliza sin cierres inesperados y el control «Detener» responde al concluir. |

## 4. Requisitos de interfaces externas

| ID | Interfaz | Prioridad | Criterio de aceptación |
|----|----------|-----------|------------------------|
| REQ-I-001 | Interfaz de cámara | Must | Con una cámara compatible que entregue 640×480, el sistema obtiene imágenes y muestra la vista previa durante 5 minutos. |
| REQ-I-002 | Interfaz visual de usuario | Must | Mediante inspección de la aplicación se localizan y utilizan los seis elementos indicados desde sus vistas correspondientes. |
| REQ-I-003 | Interfaz con portapapeles | Must | Tras copiar «Hola Gracias», pegar en un editor de texto produce exactamente «Hola Gracias». |
| REQ-I-004 | Interfaz con almacenamiento local | Should | Después de guardar preferencias y exportar texto, se identifican solo esos archivos; no se generan grabaciones de cámara. |

## 5. Verificación

- **Pruebas automáticas:** `pytest` (carpeta `tests/`) cubre clasificación, estabilidad y rearme, interpretación, persistencia, validación y exportación.
- **Pruebas manuales:** los requisitos marcados como *Manual* se verifican con la aplicación abierta siguiendo su criterio de aceptación.
- **Pruebas experimentales:** los requisitos no funcionales (latencia, FPS, exactitud, falsos positivos, aviso ante fallo, privacidad, apertura y estabilidad) se verifican con los ensayos que indica cada criterio. La página Operación muestra FPS y latencia en vivo como apoyo, pero no reemplaza esos ensayos.
