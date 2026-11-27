# **Gestify \- Sistema de Reconocimiento e Interpretación de Gestos**

## **Documento Maestro de Ingeniería de Software (IEEE 830 / ISO/IEC 29148\)**

**Metadatos del Proyecto**

* **Proyecto:** Gestify \- Sistema de Reconocimiento e Interpretación de Gestos  
* **Tipo de Documento:** Documento Maestro de Ingeniería de Software (Especificación de Requisitos, Arquitectura, Planificación y Estimación)  
* **Estándares de Referencia:** IEEE 830 / ISO/IEC 29148, IFPUG CPM 4.3, COCOMO 81 Intermedio  
* **Institución:** Universidad Nacional de Colombia \- Sede Manizales (Ingeniería de Software I \- man-4100553-1-2026-03)  
* **Autoras / Equipo de Desarrollo:** María José Cuadros Ortega y Mariana Zuluaga Yepes  
* **Versión y Fecha:** Versión 1.0 \- Noviembre de 2026

---

# **1\. INTRODUCCIÓN Y CONTEXTO**

## **1.1 Propósito del Documento**

El presente Documento Maestro de Ingeniería de Software establece la especificación completa, rigurosa y formal del sistema **Gestify**, cubriendo desde la Ingeniería de Requisitos bajo las normas IEEE 830 y ISO/IEC 29148 hasta la arquitectura de software, el diseño detallado de datos, la gestión de calidad, la planificación ágil y la estimación métrica formal utilizando Puntos de Función IFPUG y el modelo paramétrico COCOMO 81 Intermedio. Este artefacto actúa como el contrato técnico definitivo entre los stakeholders y el equipo de desarrollo formado por María José Cuadros Ortega y Mariana Zuluaga Yepes.

## **1.2 Alcance del Sistema**

**Gestify** es un sistema informático de escritorio diseñado para la captura, detección, reconocimiento e interpretación de gestos de la mano en tiempo real mediante visión por computador y aprendizaje automático local.

**Dentro del Alcance (In-Scope):**

* Captura de video local en tiempo real a una resolución base de 640×480 píxeles.  
* Detección de mano y clasificación geométrica/ML de 8 gestos estáticos predeterminados con un umbral de confianza configurable (≥ 0,80).  
* Tres (3) modos de operación desacoplados:  
  1. *Modo Texto:* Inserción de caracteres y palabras en un área de texto editable.  
  2. *Modo Comandos de Navegación Interna:* Control de la interfaz gráfica y cambio entre pestañas o secciones de la aplicación.  
  3. *Modo Acciones Internas:* Ejecución de operaciones del sistema como pausar/iniciar captura, limpiar texto, copiar y exportar.  
* Catálogo local de gestos editable y persistido en formato JSON, con funcionalidad de restauración a valores de fábrica.  
* Utilidades de exportación de texto a archivos `.txt` con codificación UTF-8 e integración directa con el portapapeles del sistema operativo.  
* Ejecución 100% en el dispositivo (Edge Computing / On-Premise) sin dependencia de servidores externos ni conectividad a la red.

**Fuera del Alcance (Out-of-Scope):**

* Procesamiento de video o inferencia en la nube o servidores remotos.  
* Control global o manipulación del sistema operativo fuera de la ventana de la aplicación Gestify (e.g., no actúa como driver global de mouse/teclado para aplicaciones terceras).  
* Reconocimiento dinámico continuo de Lenguaje de Señas completo (LSC/ASL) basado en secuencias temporales complejas (redes recurrentes o Transformer continuos).

## **1.3 Planteamiento del Problema**

La interacción persona-computador (HCI) tradicional se encuentra supeditada al uso de periféricos físicos como el teclado y el ratón. Esta restricción presenta severas barreras de accesibilidad para personas con discapacidad motora en miembros superiores o con condiciones fisiológicas temporales/crónicas (e.g., síndrome de túnel carpiano, amputaciones parciales, artritis severe). Asimismo, en entornos profesionales o industriales que exigen máxima asepsia o el uso de equipos de protección personal (quirófanos, laboratorios biológicos, líneas de ensamblaje industrial), el contacto físico con hardware incrementa riesgos de contaminación cruzada. La carencia de un sistema ligero, local, confiable y personalizable para la interpretación de gestos dificulta la adopción de interfaces no táctiles sin comprometer la privacidad de los datos visuales del usuario.

## **1.4 Justificación Técnica y Social**

* **Social y Accesibilidad:** Gestify proporciona un canal de interacción alternativo que promueve la inclusión digital de personas con movilidad reducida, alineándose con las pautas de accesibilidad WCAG y los principios de diseño universal.  
* **Técnica y Privacidad:** Al ejecutar el pipeline completo de visión artificial e inferencia en el procesador local (CPU), el sistema garantiza la privacidad absoluta del usuario al no transmitir datos biométricos ni flujos de video por la red. Además, el uso de clasificadores geométricos sobre puntos clave (*landmarks*) permite un rendimiento altamente fluido (≥ 12 FPS) en hardware informático estándar sin necesidad de GPUs dedicadas de alto costo.

## **1.5 Objetivos del Proyecto**

### **Objetivo General**

Diseñar, desarrollar e implementar un sistema de software de escritorio en Python para la captura, reconocimiento e interpretación en tiempo real de gestos estáticos de la mano, garantizando una latencia de respuesta ≤ 1,5 s, procesamiento 100% local y operabilidad mediante 3 modos funcionales desacoplados.

### **Objetivos Específicos**

1. Implementar un módulo de captura y procesamiento de video en tiempo real capaz de procesar flujos a 640×480 píxeles a una tasa no inferior a 12 fotogramas por segundo (FPS).  
2. Desarrollar un clasificador geométrico e híbrido basado en MediaPipe Hands para la identificación precisa de 8 gestos estáticos de la mano con un umbral de confianza mínimo de 0,80.  
3. Construir la arquitectura de interpretación multi-modo (Texto, Comandos de Navegación Interna y Acciones Internas) con mecanismos de control de enfriamiento (*debounce*) para evitar ejecuciones accidentales.  
4. Diseñar un sistema de persistencia local en JSON que permita la consulta, edición de equivalencias y restauración de fábrica del catálogo de gestos sin requerir motores de bases de datos relacionales externos.  
5. Evaluar y validar la calidad del sistema mediante pruebas unitarias, de integración y rendimiento, asegurando el cumplimiento estricto de las métricas IFPUG (75,92 AFP) y COCOMO 81 Intermedio (1,98 personas-mes).

---

# **2\. DESCRIPCIÓN GENERAL DEL SISTEMA**

## **2.1 Perspectiva del Producto**

Gestify es un producto de software independiente (*standalone*) que opera en la capa de aplicación del sistema operativo de escritorio. El software captura la entrada del sensor de video local (webcam), procesa la matriz de fotogramas a través de pipelines de visión artificial en memoria RAM, extrae coordenadas 3D de la mano y las transforma en eventos internos dentro de la interfaz gráfica del sistema.

```
+-----------------------------------------------------------------------+

|                         SISTEMA OPERATIVO                             |
|---|
|  | Dispositivo Cámara |-->|   G E S T I F Y     |->| Portapapeles  |  |
|  | (USB / Integrada)  |   | (Procesamiento Local|  +---------------+  |
|  +--------------------+   |    en Borde/CPU)    |->| Sis. Archivos |  |
|                           +---------------------+  +---------------+  |
+-----------------------------------------------------------------------+
```

## **2.2 Actores y Perfiles de Usuario**

| Actor | Descripción y Perfil | Modo de Interacción Principal |
| :---- | :---- | :---- |
| **Usuario Final / Operador por Gestos** | Persona que utiliza el sistema para redactar texto o ejecutar acciones internas mediante la presentación de gestos frente a la cámara. | Interacción gestual en tiempo real y visualización de retroalimentación. |
| **Usuario con Movilidad Reducida** | Usuario con limitaciones motoras que requiere modos alternativos de entrada y alta accesibilidad visual/teclado. | Gestos y navegación por teclado (accesibilidad de interfaz). |
| **Administrador / Configurador Local** | Usuario técnico o supervisor que personaliza la asignación de acciones y caracteres para cada uno de los 8 gestos. | Interfaz Gráfica de Gestión del Catálogo (formularios, guardado JSON). |

## **2.3 Restricciones Técnicas y Operativas**

* **Ejecución Offline:** Prohibición estricta de conexiones socket o HTTP salientes para la transmisión de fotogramas de video.  
* **Hardware Estándar:** Compatibilidad garantizada con procesadores Intel Core i3 / AMD Ryzen 3 o superiores, 4 GB de memoria RAM y cámaras USB/integradas con resolución mínima de 640×480 a 15 FPS.  
* **Multiplataforma:** Compatibilidad de ejecución sobre sistemas operativos Windows 10/11, Linux (Ubuntu 20.04+) y macOS 12+ sobre el intérprete Python 3.10+.  
* **Latencia Temprana:** El tiempo transcurrido desde la estabilización visual del gesto hasta la ejecución del comando o renderizado de texto no debe superar los 1,5 segundos.  
* **Fluidez Visual:** La vista previa de la cámara en la interfaz gráfica debe mantener al menos 12 FPS de renderizado continuo.

## **2.4 Supuestos y Dependencias**

* **Disponibilidad de Hardware:** El equipo anfitrión dispone de un dispositivo de captura de video funcional y correctamente instalado en el SO.  
* **Condiciones Ambientales:** Iluminación uniforme en el espacio físico (sin contraluz severa) y visibilidad despejada de la mano a una distancia entre 30 cm y 100 cm del lente.  
* **Ecosistema de Software:** Presencia del entorno de ejecución Python 3.10 o posterior con las dependencias `opencv-python`, `mediapipe`, `customtkinter` (o `pyside6`) y `pyperclip`.

---

# **3\. INGENIERÍA DE REQUISITOS (IEEE 830 / ISO/IEC 29148\)**

## **3.1 Requisitos Funcionales (RF)**

| ID | Módulo | Nombre del Requisito | Descripción Técnica | Prioridad | Criterios de Aceptación |
| :---- | :---- | :---- | :---- | :---- | :---- |
| **REQ-F-001** | Captura | Vista Previa en Tiempo Real | El sistema debe capturar el flujo de video del dispositivo seleccionado a 640×480 y renderizar la vista previa en la UI a ≥ 12 FPS. | Alta | La tasa de refresco mostrada en el panel de diagnóstico debe indicar ≥ 12 FPS de forma sostenida. |
| **REQ-F-002** | Captura | Iniciar / Detener Captura | El sistema debe proveer controles UI y comandos gestuales/teclado para alternar el estado del hilo de captura de video. | Alta | Pulsar el botón o ejecutar la acción de detener libera el hilo de lectura en \< 500 ms. |
| **REQ-F-003** | Captura | Enumerar y Seleccionar Cámaras | El sistema debe detectar los índices de cámaras disponibles en el SO y permitir al usuario cambiar la fuente de entrada. | Media | Al seleccionar una cámara en el desplegable, el sistema reinicia el pipeline en \< 2 s con la nueva fuente. |
| **REQ-F-004** | Captura | Liberación Limpia de Recursos | El sistema debe llamar explícitamente a `release()` en OpenCV y destruir las ventanas/hilos asociados al cerrar el módulo. | Alta | Ningún proceso `python` retiene el bloqueo del hardware de cámara al cerrar la aplicación. |
| **REQ-F-005** | Captura | Reconexión por Desconexión | El sistema debe detectar la pérdida de señal de video y pausar limpiamente el procesamiento mostrando un mensaje de advertencia. | Alta | Desconectar la cámara USB activa un estado de pausa y alerta visual en la UI en ≤ 3 s. |
| **REQ-F-006** | Captura | Indicador de Estado | El sistema debe desplegar un indicador visual (badge/icono) con el estado de la cámara (Capturando, Pausado, Error). | Baja | El color del indicador cambia inmediatamente según el estado (Verde=Activo, Amarillo=Pausa, Rojo=Error). |
| **REQ-F-007** | Detección | Detección de Landmarks | El sistema debe procesar cada fotograma mediante MediaPipe Hands para extraer las 21 coordenadas 3D de la mano. | Alta | El marco visual superpone el esqueleto verde de los 21 puntos sobre la mano detectada en la UI. |
| **REQ-F-008** | Clasificación | Clasificación de 8 Gestos | El sistema debe clasificar 8 gestos estáticos: Puño Cerrado, Mano Abierta, Indice Arriba, Victoria (V), OK, Pulgar Arriba, Pulgar Abajo, y Cerca/Pellizco. | Alta | El motor clasifica con éxito los 8 gestos bajo condiciones normales de laboratorio. |
| **REQ-F-009** | Clasificación | Umbral de Confianza | El sistema debe descartar clasificaciones cuya probabilidad calculada sea estrictamente menor a 0,80 (80%). | Alta | Si la confianza es \< 0,80, el gesto es etiquetado como "No identificado" y no ejecuta ninguna acción. |
| **REQ-F-010** | Clasificación | Filtrado de Falsos Positivos | El sistema debe implementar un filtro de estabilidad temporal exigiendo que el gesto persista 3 fotogramas consecutivos. | Alta | Transiciones rápidas de la mano (\< 100 ms) no disparan acciones falsas en el sistema. |
| **REQ-F-011** | Clasificación | Visualización de Confianza | El sistema debe mostrar en la UI el nombre del gesto reconocido en tiempo real acompañado de su porcentaje de confianza. | Media | La etiqueta UI actualiza el texto "Gesto: \[Nombre\] (\[Porcentaje\]%)" en cada fotograma procesado. |
| **REQ-F-012** | Clasificación | Control de Enfriamiento | El sistema debe aplicar un temporizador de cooldown (configurable, por defecto 1000 ms) tras registrar un gesto. | Alta | Mantener la mano en un gesto por 5 s solo dispara la acción una única vez por cada ciclo de cooldown. |
| **REQ-F-013** | Interpretación | Selección de Modo | El sistema debe permitir conmutar el modo de interpretación activo entre: Texto, Comandos Internos y Acciones. | Alta | El selector de modo en la UI cambia inmediatamente las equivalencias activas del motor de traducción. |
| **REQ-F-014** | Interpretación | Traducción en Modo Texto | En Modo Texto, el sistema debe convertir el ID del gesto reconocido en el carácter o palabra mapped según el catálogo. | Alta | El gesto "Pulgar Arriba" inserta un espacio o el carácter configurado en el buffer de texto. |
| **REQ-F-015** | Interpretación | Acumulación en Buffer | El sistema debe concatenar las salidas del Modo Texto en un control de edición (Text Area) interactivo. | Alta | El área de texto refleja secuencialmente cada nuevo carácter reconociendo saltos de línea y borrados. |
| **REQ-F-016** | Interpretación | Copia al Portapapeles | El sistema debe proveer una función para copiar todo el contenido del buffer de texto al portapapeles global del SO. | Media | Al presionar "Copiar" o ejecutar su gesto asociado, el texto queda disponible para pegar (Ctrl+V) en otras Apps. |
| **REQ-F-017** | Interpretación | Limpieza de Buffer | El sistema debe permitir vaciar el área de texto mediante botón o gesto de confirmación. | Media | La acción de limpiar vacía completamente la cadena del buffer previa confirmación o cooldown. |
| **REQ-F-018** | Interpretación | Exportación a File .TXT | El sistema debe guardar el contenido del buffer en un archivo `.txt` local codificado en UTF-8 mediante cuadro de diálogo. | Alta | El archivo generado se abre correctamente en editores estándar preservando tildes y caracteres UTF-8. |
| **REQ-F-019** | Interpretación | Comandos de Navegación | En Modo Comandos, el gesto reconocido debe cambiar el foco visual o alternar la pestaña activa de la aplicación. | Alta | El gesto "Indice Arriba" desplaza el foco al siguiente control o pestaña activa de la UI. |
| **REQ-F-020** | Interpretación | Ejecución de Acciones | En Modo Acciones, los gestos deben pausar/iniciar captura, cambiar modo de operación o exportar el documento. | Alta | El gesto "Puño Cerrado" alterna la captura de video entre estado ejecutando y pausado. |
| **REQ-F-021** | Interpretación | Retroalimentación Visual/Sonora | El sistema debe emitir un destello visual en la UI o tono auditivo discreto al ejecutar un gesto válido. | Baja | Al reconocer un gesto válido, el borde de la vista previa cambia brevemente a verde brillante. |
| **REQ-F-022** | Interpretación | Bloqueo por Edición | El sistema debe suspender la ejecución de gestos de navegación/acciones cuando el foco esté dentro de un input de texto. | Alta | Tipear manualmente dentro del formulario de configuración no dispara comandos gestuales accidentales. |
| **REQ-F-023** | Catálogo | Consulta de Catálogo | El sistema debe desplegar una vista de cuadrícula o lista con los 8 gestos, sus imágenes y equivalencias por modo. | Media | La vista de catálogo enumera claramente los 8 gestos con sus mapeos actuales para cada modo. |
| **REQ-F-024** | Catálogo | Detalle de Gesto | El sistema debe permitir seleccionar un gesto del catálogo para ver su vector de landmarks de referencia y descripción. | Baja | Al hacer clic en un gesto, se despliega una modal con el diagrama analítico de la posición de los dedos. |
| **REQ-F-025** | Catálogo | Edición de Equivalencias | El sistema debe permitir modificar el valor textual o acción asignada a cada gesto en cualquiera de los 3 modos. | Alta | El usuario modifica la salida del gesto "Victoria" en Modo Texto de "V" a "Paz" y la UI refleja el cambio. |
| **REQ-F-026** | Catálogo | Validación de Unicidad | El sistema debe rechazar la asignación de comandos de navegación o acciones duplicadas dentro del mismo modo. | Alta | Asignar la misma acción "Pausar Captura" a dos gestos diferentes muestra un mensaje de error de validación. |
| **REQ-F-027** | Catálogo | Persistencia Local JSON | El sistema debe guardar atómicamente la estructura de configuración del catálogo en el archivo `gestures_config.json`. | Alta | Al reiniciar la aplicación, las modificaciones realizadas en las equivalencias se mantienen intactas. |
| **REQ-F-028** | Catálogo | Restauración de Fábrica | El sistema debe incluir la opción de restablecer el catálogo de equivalencias a su estado original por defecto. | Media | Al pulsar "Restaurar Fábrica", el archivo JSON es sobreescrito con la plantilla predeterminada del sistema. |
| **REQ-F-029** | Ayuda | Notificación de Errores | El sistema debe capturar excepciones de hardware o I/O de archivos y desplegar cuadros de diálogo explicativos. | Alta | Si el archivo JSON se corrompe, el sistema notifica el error y carga una configuración en memoria segura. |
| **REQ-F-030** | Ayuda | Guía de Uso Integrada | El sistema debe incluir una sección de ayuda interactiva con instrucciones para posicionar la mano y realizar gestos. | Baja | La pestaña de ayuda despliega recomendaciones de iluminación, distancia e ilustraciones de cada gesto. |
| **REQ-F-031** | Captura | Cierre Seguro de Sesión | El sistema debe interceptar el evento de cierre de la ventana para confirmar la salida y guardar estados pendientes. | Alta | Cerrar la ventana guarda la configuración de la sesión actual y finaliza los hilos background limpiamente. |

## **3.2 Requisitos de Interfaces Externas (REQ-I)**

| ID | Nombre de Interfaz | Protocolo / Tipo | Especificación Técnica de Integración |
| :---- | :---- | :---- | :---- |
| **REQ-I-001** | Interfaz de Hardware de Cámara | DirectShow / V4L2 / AVFoundation | Captura de fotogramas mediante canal `cv2.VideoCapture(index)`. Decodificación de matrices BGR a resolución 640×480 píxeles a ≥ 15 FPS. |
| **REQ-I-002** | Interfaz Gráfica de Usuario (GUI) | Widget Toolkit (CustomTkinter / PySide6) | Ventana principal de escritorio accesible de 1280×720 píxeles mínimos, con soporte para temas claro/oscuro y componentes adaptativos. |
| **REQ-I-003** | Interfaz con Portapapeles del SO | Win32 API / X11 Clipboard / macOS Pasteboard | Integración mediante la librería `pyperclip`. Permite transferir cadenas de texto UTF-8 al buffer global del SO al disparar eventos. |
| **REQ-I-004** | Interfaz con Sistema de Archivos Local | POSIX / Win32 File I/O | Lectura y escritura síncrona/atómica de archivos `gestures_config.json` y exportación de archivos `.txt` planos con codificación UTF-8. |

## **3.3 Requisitos No Funcionales (RNF)**

* **RNF-001 Rendimiento (FPS):** El pipeline de visión debe garantizar un rendimiento mínimo de 12 FPS durante el procesamiento en tiempo real en la CPU.  
* **RNF-002 Rendimiento (Latencia):** El tiempo de latencia total transcurrido entre la presentación física del gesto y la ejecución de la equivalencia en la UI debe ser ≤ 1,5 segundos.  
* **RNF-003 Rendimiento (Tiempo de Arranque):** El tiempo de carga e inicialización de la interfaz gráfica y los modelos de MediaPipe debe ser ≤ 5 segundos en condiciones normales.  
* **RNF-004 Confiabilidad y Precisión:** El clasificador de gestos debe mantener un umbral mínimo de confianza de 0,80 y una tasa de falsos positivos en transiciones ≤ 10%.  
* **RNF-005 Confiabilidad y Estabilidad:** El sistema debe operar de forma continua durante sesiones de al menos 30 minutos sin fugas de memoria RAM (incremento de memoria RAM \< 5%).  
* **RNF-006 Seguridad y Privacidad:** Procesamiento 100% en borde (*Edge Computing*). El sistema no almacenará fotogramas de video en el disco duro ni transmitirá paquetes de red fuera del entorno local.  
* **RNF-007 Usabilidad y Accesibilidad (Navegación):** Toda la funcionalidad de la GUI debe ser operable mediante navegación por teclado (tecla Tab, Flechas y Enter) para usuarios con discapacidad motora.  
* **RNF-008 Usabilidad y Accesibilidad (Contraste):** La interfaz visual debe mantener un contraste cromático mínimo de 4.5:1 entre el texto y el fondo para cumplir con las pautas WCAG 2.1 AA.  
* **RNF-009 Mantenibilidad:** El código fuente debe estructurarse modularmente bajo la arquitectura por capas, documentado en código mediante docstrings bajo el estándar PEP 8\.  
* **RNF-010 Portabilidad:** El software debe ser multiplataforma, ejecutable sin modificaciones de código fuente en Windows 10/11, Linux de 64 bits y macOS.

## **3.4 Reglas de Negocio (RN)**

* **RN-001 Umbral Estricto de Reconocimiento:** Ninguna acción o inserción de texto será ejecutada si la probabilidad del gesto emitida por el modelo es menor a 0,80.  
* **RN-002 Exclusividad de Modo Activo:** El sistema interpretará los gestos únicamente bajo el contexto del Modo de Operación seleccionado en ese momento (Texto, Comandos o Acciones).  
* **RN-003 Persistencia Atómica del Catálogo:** Toda modificación en las equivalencias del catálogo debe validarse sintácticamente antes de sobreescribir el archivo `gestures_config.json`.  
* **RN-004 No Duplicidad de Acciones:** No se permite asignar la misma acción interna o comando de navegación a dos gestos diferentes dentro del mismo modo operativo.  
* **RN-005 Privacidad por Diseño:** Los fotogramas capturados de la cámara deben vivir exclusivamente en la memoria RAM volatilizable durante el ciclo de vida del frame y ser descartados inmediatamente tras la inferencia.  
* **RN-006 Tiempo de Estabilización (Debounce):** Para considerar válido un gesto, este debe mantenerse estable durante al menos 3 fotogramas consecutivos y respetar el periodo de enfriamiento de 1000 ms.

---

# **4\. ARQUITECTURA Y DISEÑO DEL SISTEMA**

## **4.1 Patrón Arquitectónico y Justificación**

Se adopta un **Patrón Arquitectónico Modular por Capas Desacopladas impulsada por Eventos**. Para prevenir que el consumo intensivo de procesamiento de la cámara y el modelo de visión artificial bloquee la respuesta de la Interfaz Gráfica de Usuario, el sistema separa la ejecución en dos hilos independientes (Multi-Threading):

1. **Hilo de Captura e Inferencia (Worker Thread):** Lee fotogramas del dispositivo de video, ejecuta MediaPipe Hands, evalúa las métricas geométricas, filtra por umbral/cooldown y publica eventos de gesto reconocido.  
2. **Hilo Principal de Interfaz (Main UI Thread):** Recibe los eventos del motor mediante una cola de mensajes hilo-segura (`queue.Queue`), actualiza el renderizado de la interfaz y ejecuta los comandos correspondientes.

```
+-----------------------------------------------------------------------------------+
|                            CAPA DE PRESENTACIÓN (GUI)                             |
|        [Vista Previa Video]   [Área de Texto]   [Panel Gestión Catálogo]         |
+-----------------------------------------------------------------------------------+
                                         | (Eventos UI / Comandos)
                                         v
+-----------------------------------------------------------------------------------+
|                        CAPA DE APLICACIÓN Y ORQUESTACIÓN                          |
|    [Gestor de Modos] <---> [Motor de Enfriamiento] <---> [Despachador Eventos]   |
+-----------------------------------------------------------------------------------+
                                         | (Cola de Eventos Thread-Safe)
                                         v
+-----------------------------------------------------------------------------------+
|                      CAPA DE DOMINIO Y VISIÓN ARTIFICIAL                          |
|    [Captura OpenCV] ---> [MediaPipe Hands (21 Pts)] ---> [Clasificador Híbrido]  |
+-----------------------------------------------------------------------------------+
                                         | (I/O Síncrono)
                                         v
+-----------------------------------------------------------------------------------+
|                     CAPA DE PERSISTENCIA E INTEGRACIÓN CON SO                     |
|     [Gestor JSON (Catálogo)]   [Módulo Portapapeles]   [Exportador TXT]          |
+-----------------------------------------------------------------------------------+
```

## **4.2 Stack Tecnológico Detallado**

* **Lenguaje de Programación:** Python 3.10+ (por su ecosistema robusto en visión artificial y binding multiplataforma).  
* **Visión Artificial y ML:** OpenCV Python (captura y manipulación de fotogramas) y MediaPipe Hands (detección y extracción de 21 coordenadas 3D en tiempo real).  
* **Clasificador de Gestos:** Modelo híbrido estático basado en cálculo de ángulos vectoriales entre articulaciones e intersecciones de distancia Euclidiana de puntos clave sobre los 21 *landmarks* suministrados por MediaPipe.  
* **Interfaz Gráfica:** CustomTkinter (framework moderno sobre Tkinter) para asegurar renderizado nativo de alto rendimiento y bajo consumo de memoria.  
* **Integración y Utilidades:** `pyperclip` (gestión del portapapeles del SO), `json` (serialización), `pathlib` (gestión de rutas locales).  
* **Empaquetado:** PyInstaller (para compilación en ejecutables binarios sin dependencias externas).

*Aclaración de Supuesto Técnico:* El uso de un clasificador geométrico/vectorial sobre los 21 puntos clave de MediaPipe garantiza que la inferencia requiera \< 15 ms por fotograma en CPU, asegurando una latencia total ≤ 1,5 s sin requerir tarjetas gráficas (GPU) dedicadas.

## **4.3 Diseño de Datos y Persistencia Local**

### **Entidades Principales del Sistema**

```
+-------------------+        1..* +----------------------+
|       Gesto       |------------|   EquivalenciaModo   |
+-------------------+             +----------------------+
| - id_gesto        |             | - id_gesto           |
| - nombre          |             | - modo               |
| - descripcion     |             | - tipo_accion        |
| - landmarks_ref   |             | - valor_salida       |
| - activo          |             | - descripcion_accion |
+-------------------+             +----------------------+

+-------------------+             +-----------------------+
|  SesionOperacion  |             | ConfiguracionSistema  |
+-------------------+             +-----------------------+
| - id_sesion       |             | - umbral_confianza    |
| - camara_id       |             | - tiempo_debounce_ms  |
| - modo_activo     |             | - resolucion_ancho    |
| - buffer_texto    |             | - resolucion_alto     |
| - timestamp_inicio|             | - fps_objetivo        |
+-------------------+             +-----------------------+
```

### **Ejemplo de Estructura JSON del Catálogo Persistido (`gestures_config.json`)**

```
{
  "system_config": {
    "confidence_threshold": 0.80,
    "debounce_ms": 1000,
    "camera_resolution": {"width": 640, "height": 480},
    "target_fps": 15
  },
  "gestures": [
    {
      "id_gesto": "GEST_001",
      "nombre": "Mano Abierta",
      "descripcion": "Todos los dedos extendidos y separados",
      "activo": true,
      "equivalencias": {
        "texto": " ",
        "comandos": "FOCUS_NEXT",
        "acciones": "PAUSE_CAMERA"
      }
    },
    {
      "id_gesto": "GEST_002",
      "nombre": "Puño Cerrado",
      "descripcion": "Todos los dedos flexionados hacia la palma",
      "activo": true,
      "equivalencias": {
        "texto": "\n",
        "comandos": "FOCUS_PREV",
        "acciones": "TOGGLE_MODE"
      }
    }
  ]
}
```

## **4.4 Estructura de Épicas e Historias de Usuario (Backlog Ágil \- 95 Puntos de Historia)**

| Épica | ID HU | Historia de Usuario | Puntos de Historia |
| :---- | :---- | :---- | :---- |
| **E1: Captura e Ingesta de Video** | HU-01 | Como operador, quiero ver la vista previa de la cámara para encuadrar mi mano correctamente. | 5 |
|  | HU-02 | Como usuario, quiero seleccionar la fuente de cámara para usar una webcam externa. | 3 |
|  | HU-03 | Como sistema, quiero liberar los recursos de cámara al pausar para no sobrecargar el hardware. | 2 |
| **E2: Detección y Reconocimiento** | HU-04 | Como sistema, quiero extraer los 21 landmarks de la mano para analizar la postura. | 8 |
|  | HU-05 | Como sistema, quiero clasificar 8 gestos estáticos con alta precisión para ejecutar órdenes. | 13 |
|  | HU-06 | Como sistema, quiero filtrar detecciones con confianza \< 0.80 para evitar acciones erróneas. | 5 |
|  | HU-07 | Como usuario, quiero ver la etiqueta del gesto detectado y su confianza en tiempo real. | 3 |
|  | HU-08 | Como sistema, quiero aplicar un mecanismo de debounce para evitar repeticiones por mantener la mano. | 5 |
| **E3: Modos de Interpretación** | HU-09 | Como usuario, quiero alternar entre los 3 modos de operación para cambiar el comportamiento. | 5 |
|  | HU-10 | Como usuario en Modo Texto, quiero que los gestos escriban palabras/caracteres en la pantalla. | 8 |
|  | HU-11 | Como usuario, quiero ver el texto acumulado en un editor interactivo para revisarlo. | 3 |
|  | HU-12 | Como usuario en Modo Comandos, quiero navegar por la interfaz usando gestos. | 5 |
|  | HU-13 | Como usuario en Modo Acciones, quiero ejecutar pausado o guardado mediante gestos. | 5 |
| **E4: Salida y Persistencia** | HU-14 | Como usuario, quiero copiar el texto generado al portapapeles para usarlo en otras aplicaciones. | 3 |
|  | HU-15 | Como usuario, quiero exportar el texto a un archivo .txt en UTF-8 para guardarlo localmente. | 3 |
|  | HU-16 | Como usuario, quiero limpiar el área de texto para iniciar una nueva redacción. | 2 |
| **E5: Gestión del Catálogo** | HU-17 | Como administrador, quiero ver la lista completa de gestos y sus asignaciones actuales. | 3 |
|  | HU-18 | Como administrador, quiero modificar las equivalencias de un gesto para personalizar el uso. | 5 |
|  | HU-19 | Como administrador, quiero restaurar el catálogo a valores de fábrica si cometo errores. | 3 |
|  | HU-20 | Como sistema, quiero guardar las modificaciones en JSON para mantener los cambios al reiniciar. | 5 |
| **E6: Accesibilidad e Interfaz** | HU-21 | Como usuario con movilidad reducida, quiero navegar la UI completa usando la tecla Tab y Enter. | 5 |
| **TOTAL** |  | **6 Épicas / 21 Historias de Usuario** | **95 Puntos** |

## **4.5 Flujos Críticos del Sistema**

### **Flujo Crítico 1: Pipeline de Captura, Reconocimiento e Interpretación en Tiempo Real**

1. El hilo `WorkerThread` captura la matriz BGR de la cámara mediante OpenCV.  
2. Se convierte el fotograma a espacio de color RGB y se pasa a `MediaPipe Hands`.  
3. Si `results.multi_hand_landmarks` contiene datos, se extraen las 21 coordenadas (x, y, z).  
4. El `ClasificadorHibrido` calcula los ángulos entre falanges y distancias relativas.  
5. Se busca coincidencia con uno of 8 gestos y se calcula el porcentaje de confianza.  
6. Si la confianza es ≥ 0,80 y han transcurrido ≥ 1000 ms desde el último gesto (`debounce`), se genera un evento `GestoDetectadoEvent`.  
7. La cola de eventos notifica al hilo principal (`MainThread`), que lee el `ModoActivo`.  
8. Se ejecuta la equivalencia correspondiente (escribir texto, mover foco o pausar captura) y se actualiza la GUI.

### **Flujo Crítico 2: Gestión, Validación y Persistencia de Equivalencias del Catálogo**

1. El usuario abre la pestaña "Gestión de Catálogo" y selecciona un gesto (e.g., `GEST_003`).  
2. Modifica el campo "Modo Acciones" de `NONE` a `SAVE_FILE`.  
3. Presiona el botón "Guardar Cambios".  
4. El módulo `CatalogManager` intercepta el evento y valida:  
   * Que la acción `SAVE_FILE` no esté asignada a otro gesto en Modo Acciones (RN-004).  
   * Que los caracteres ingresados sean válidos UTF-8.  
5. Si la validación falla, se despliega una alerta visual y se aborta el guardado.  
6. Si es exitosa, se actualiza la estructura en memoria y se escribe atómicamente el archivo `gestures_config.json`.  
7. Se despliega un mensaje emergente de confirmación.

### **Flujo Crítico 3: Manejo de Contingencia ante Desconexión de Cámara**

1. La cámara USB es desconectada físicamente durante el estado de captura activa.  
2. `cv2.VideoCapture.read()` retorna `False` o genera una excepción de lectura I/O.  
3. El `WorkerThread` captura el fallo, incrementa el contador de reintentos y detecta la pérdida de señal.  
4. Se envía un evento `CameraErrorEvent` a la cola principal.  
5. El hilo principal suspende el loop de inferencia para no bloquear el procesador.  
6. La GUI cambia el indicador de estado a "Error de Cámara" (Rojo) y despliega una ventana emergente: *"Dispositivo de video desconectado. Por favor reconecte la cámara y presione Reintentar"*.  
7. Al reconectar y presionar "Reintentar", el sistema enumera de nuevo los dispositivos e inicializa el pipeline limpiamente.

---

# **5\. PLANIFICACIÓN, CALIDAD Y GESTIÓN**

## **5.1 Metodología de Desarrollo y Cronograma por Sprints**

Se aplica una metodología **Scrum Adaptada** para un equipo de 2 desarrolladoras (María José Cuadros Ortega y Mariana Zuluaga Yepes) organizada en 4 Sprints dentro de un marco temporal de 13 semanas (\~3,24 meses):

```
+-----------------------------------------------------------------------------------+
| SPRINT 1 (Semanas 1-3): Fundamentos y Pipeline de Visión                          |
| - Configuración del entorno Python, OpenCV y MediaPipe.                           |
| - Implementación de HU-01 a HU-04 (Captura y extracción de 21 landmarks).         |
+-----------------------------------------------------------------------------------+
                                         |
                                         v
+-----------------------------------------------------------------------------------+
| SPRINT 2 (Semanas 4-6): Reconocimiento y Motor de Modos                           |
| - Clasificador geométrico de los 8 gestos, umbral 0.80 y debounce (HU-05 a HU-09).|
| - Lógica base de traducción a Modo Texto, Comandos y Acciones (HU-10 a HU-13).   |
+-----------------------------------------------------------------------------------+
                                         |
                                         v
+-----------------------------------------------------------------------------------+
| SPRINT 3 (Semanas 7-9): Persistencia, Catálogo y Portapapeles                     |
| - Integración de pyperclip, exportación a TXT y limpieza de buffer (HU-14 a HU-16).|
| - Módulo de administración del catálogo JSON y reset de fábrica (HU-17 a HU-20).  |
+-----------------------------------------------------------------------------------+
                                         |
                                         v
+-----------------------------------------------------------------------------------+
| SPRINT 4 (Semanas 10-13): UI Accesible, Pruebas y Cierre                          |
| - Interfaz CustomTkinter/PySide6, navegación teclado y WCAG (HU-21).               |
| - Pruebas unitarias, de integración, ajuste final de parámetros y documentación. |
+-----------------------------------------------------------------------------------+
```

## **5.2 Estrategia de Pruebas y Aseguramiento de Calidad (QA)**

### **Pruebas Unitarias (`pytest`)**

* **Clasificador de Gestos:** Validación con vectores sintéticos de coordenadas para confirmar que los 8 gestos son etiquetados correctamente y los gestos ambiguos retornan confianza \< 0,80.  
* **Mecanismo de Debounce:** Verificación de que llamadas repetidas en intervalos \< 1000 ms descarten eventos secundarios.  
* **Persistencia JSON:** Pruebas de lectura/escritura y recuperación de errores ante JSON malformados.

### **Pruebas de Integración**

* **Flujo Cámara → Inferencia → GUI:** Verificación del paso continuo de fotogramas sin bloqueos ni retrasos en el hilo de la UI.  
* **Buffer → Portapapeles / Archivo:** Confirmación de que el texto ingresado por gestos se exporta correctamente en formato UTF-8 a archivos del disco duro y al portapapeles del SO.

### **Pruebas de Rendimiento y Carga**

* **Medición de FPS:** Ejecución sostenida por 30 minutos verificando que los FPS se mantengan en el rango de 12 a 15 FPS.  
* **Prueba de Latencia:** Captura mediante cronómetro interno de la diferencia temporal desde la detección hasta el renderizado textual, validando que sea ≤ 1,5 s.

### **Pruebas de Usabilidad y Accesibilidad**

* **Navegación Teclado:** Recorrido 100% de la interfaz utilizando exclusivamente la tecla `Tab`, `Espacio` y `Enter`.  
* **Contraste Visual:** Análisis con analizador WCAG validando un contraste ≥ 4.5:1 en todos los componentes.

## **5.3 Matriz de Riesgos Técnicos y Planes de Mitigación**

| ID | Riesgo | Prob. | Impacto | Plan de Mitigación |
| :---- | :---- | :---- | :---- | :---- |
| **R-01** | Variaciones severas de iluminación ambiental que afectan la precisión de MediaPipe. | Alta | Alto | Implementar un paso de preprocesamiento de imagen en OpenCV con ecualización de histograma adaptativa (CLAHE) y guía visual al usuario. |
| **R-02** | Desconexión física accidental de la cámara durante la captura. | Media | Alto | Captura de excepciones I/O en el hilo secundario, detención segura del loop y ventana emergente de reconexión sin caída de App. |
| **R-03** | Latencia \> 1,5 s en procesadores antiguos o de bajos recursos. | Media | Alto | Optimizar el tamaño de entrada de la imagen a 320×240 antes de pasarla a MediaPipe y reducir la frecuencia de detección del esqueleto. |
| **R-04** | Falsos positivos durante el movimiento o transición entre gestos. | Alta | Medio | Exigir la regla de estabilidad de 3 fotogramas consecutivos con la misma clasificación antes de registrar el gesto. |
| **R-05** | Corrupción del archivo de configuración `gestures_config.json`. | Baja | Alto | Implementar un esquema de guardado atómico (archivo temporal \+ reemplazo) y autocarga de configuración predeterminada si falla el parseo. |
| **R-06** | Incompatibilidad de controladores de video entre Windows, Linux y macOS. | Media | Medio | Utilizar la capa de abstracción multiplataforma de OpenCV (`cv2.CAP_ANY`) con manejo fallback de índices de cámara. |

---

# **6\. MÉTRICAS Y ESTIMACIÓN FORMAL DEL PROYECTO (IFPUG, LOC Y COCOMO 81\)**

## **6.1 Conteo de Puntos de Función Unadjusted (IFPUG CPM 4.3)**

La estimación del tamaño funcional del software se realizó desglosando los 17 componentes funcionales del sistema en Archivos Lógicos Internos (ALI), Archivos de Interfaz Externos (AIE), Entradas Externas (EE), Salidas Externas (SE) y Consultas Externas (CE):

| Tipo de Componente | Componente Funcional / Descripción | DET | RET / FTR | Complejidad | Puntos de Función (UFP) |
| :---- | :---- | :---- | :---- | :---- | :---- |
| **ALI** | Catálogo de Gestos y Equivalencias (`gestures_config.json`) | 12 | 2 | Baja | 7 |
| **ALI** | Configuración del Sistema y Parámetros Operativos | 8 | 1 | Baja | 7 |
| **AIE** | Driver de Dispositivo de Video (Sistema Operativo) | 4 | 1 | Baja | 5 |
| **AIE** | Portapapeles del Sistema Operativo (`pyperclip`) | 2 | 1 | Baja | 5 |
| **EE** | Iniciar / Detener Captura de Video | 3 | 1 | Baja | 3 |
| **EE** | Seleccionar Fuente de Cámara / Resolución | 4 | 1 | Baja | 3 |
| **EE** | Cambiar Modo de Operación Activo | 3 | 1 | Baja | 3 |
| **EE** | Editar Equivalencias del Gesto en Catálogo | 6 | 2 | Media | 4 |
| **EE** | Restaurar Catálogo a Valores de Fábrica | 2 | 1 | Baja | 3 |
| **EE** | Configurar Umbral de Confianza y Debounce | 4 | 1 | Baja | 7 |
| **SE** | Inserción de Caracteres en Buffer de Texto | 4 | 1 | Baja | 4 |
| **SE** | Ejecución de Comandos de Navegación Interna | 3 | 1 | Baja | 4 |
| **SE** | Ejecución de Acciones Internas del Sistema | 4 | 1 | Baja | 4 |
| **SE** | Exportación de Texto a Archivo `.txt` UTF-8 | 5 | 2 | Media | 5 |
| **CE** | Renderizado de Vista Previa y Estado de Cámara | 5 | 1 | Baja | 3 |
| **CE** | Visualización de Etiqueta de Gesto y Confianza | 4 | 1 | Baja | 3 |
| **CE** | Consulta del Catálogo Completo y Ayuda | 8 | 2 | Baja | 3 |
| **TOTAL UNADJUSTED FUNCTION POINTS (UFP)** |  |  |  |  | **73 UFP** |

### **Resumen por Categoría Funcional**

```
+-------------------------------------+--------+--------+
| Categoría Funcional                 | Cant.  | UFP    |
+-------------------------------------+--------+--------+
| Archivos Lógicos Internos (ALI)     |   2    |   14   |
| Archivos de Interfaz Externos (AIE) |   2    |   10   |
| Entradas Externas (EE)              |   6    |   23   |
| Salidas Externas (SE)               |   4    |   17   |
| Consultas Externas (CE)             |   3    |    9   |
+-------------------------------------+--------+--------+
| TOTAL UFP                           |  17    |   73   |
+-------------------------------------+--------+--------+
```

### **Evaluación de las 14 Características Generales del Sistema (GSC)**

| \# | Característica General del Sistema (GSC) | Grado de Influencia (0 a 5\) | Justificación Técnica |
| :---- | :---- | :---- | :---- |
| 1 | Comunicación de Datos | 0 | Procesamiento 100% local, no requiere red. |
| 2 | Procesamiento Distribuido | 0 | Ejecución independiente en el equipo anfitrión. |
| 3 | Rendimiento | 4 | Exigencia de ≥ 12 FPS y latencia ≤ 1,5 s en tiempo real. |
| 4 | Configuración fuertemente utilizada | 3 | Ejecución en hardware estándar sin restricciones especiales. |
| 5 | Tasa de Transacciones | 4 | Alto flujo de fotogramas procesados por segundo. |
| 6 | Entrada de Datos en Línea | 4 | Ingesta continua del flujo de video. |
| 7 | Eficiencia del Usuario Final | 5 | Diseñado para máxima accesibilidad e interacción fluida. |
| 8 | Actualización en Línea | 3 | Modificación de catálogo persistida de inmediato. |
| 9 | Procesamiento Complejo | 4 | Algoritmos de visión artificial y landmarks 3D. |
| 10 | Reusabilidad | 3 | Arquitectura modular reutilizable. |
| 11 | Facilidad de Instalación | 2 | Instalación simple mediante binario empaquetado. |
| 12 | Facilidad Operativa | 4 | Recuperación limpia ante errores de cámara o archivos. |
| 13 | Localizaciones Múltiples | 0 | Aplicación monopuesto local. |
| 14 | Facilidad de Cambio | 3 | Catálogo JSON altamente configurable. |
| **Σ GSC** | **Suma Total de Grados de Influencia** | **39** |  |

Calculando el Factor de Ajuste de Valor (VAF):

\$\$\\text{VAF} \= 0,65 \+ (0,01 \\times \\sum \\text{GSC}) \= 0,65 \+ (0,01 \\times 39\) \= 1,04\$\$

Calculando los Puntos de Función Ajustados (AFP):

\$\$\\text{AFP} \= \\text{UFP} \\times \\text{VAF} \= 73 \\times 1,04 \= 75,92 \\text{ AFP}\$\$

---

## **6.2 Conversión a Líneas de Código (LOC)**

Considerando el lenguaje de programación **Python 3.10+**, con un factor de conversión estándar según la literatura del Software Engineering Institute (SEI) y QSM de **21 LOC por Punto de Función**:

\$\$\\text{Líneas de Código (LOC)} \= 75,92 \\text{ AFP} \\times 21 \\text{ LOC/PF} \= 1.594,32 \\text{ LOC} \\approx 1,594 \\text{ KLOC}\$\$

---

## **6.3 Estimación Paramétrica con Modelo COCOMO 81 Intermedio**

### **Clasificación del Modo del Proyecto**

El proyecto Gestify se clasifica en **Modo Orgánico** (equilibrado, de tamaño pequeño-mediano, requisitos estables y equipo pequeño con buena comunicación). Los coeficientes base del modelo son:

* \$a \= 2,40\$  
* \$b \= 1,05\$  
* \$c \= 2,50\$  
* \$d \= 0,38\$

### **Evaluación de los 15 Multiplicadores de Esfuerzo (Cost Drivers \- EAF)**

| Atributo | Factor de Costo | Calificación | Valor Coeficiente | Justificación |
| :---- | :---- | :---- | :---- | :---- |
| **Producto** | RELY (Confiabilidad requerida) | Nominal | 1,00 | Fallos no causan daños financieros ni humanos. |
|  | DATA (Tamaño de Base de Datos) | Muy Bajo | 0,90 | Persistencia liviana en archivo JSON. |
|  | CPLX (Complejidad del Producto) | Alto | 1,15 | Algoritmos de visión artificial y landmarks. |
| **Hardware** | TIME (Restricción de tiempo CPU) | Nominal | 1,00 | Procesamiento holgado en CPU estándar. |
|  | STOR (Restricción de memoria) | Nominal | 1,00 | Consumo de RAM moderado (\< 200 MB). |
|  | VIRT (Volatilidad del entorno de máquina) | Bajo | 0,87 | Entorno de desarrollo OS muy estable. |
|  | TURN (Tiempo de respuesta de máquina) | Nominal | 1,00 | Compilación e iteración inmediata en Python. |
| **Personal** | ACAP (Capacidad del analista) | Alto | 0,86 | Desarrolladoras con sólidos conocimientos de software. |
|  | AEXP (Experiencia en la aplicación) | Nominal | 1,00 | Conocimiento funcional adecuado del dominio. |
|  | PCAP (Capacidad del programador) | Alto | 0,86 | Dominio avanzado de Python y librerías ML. |
|  | VEXP (Experiencia en plataforma virtual) | Nominal | 1,00 | Familiaridad con el SO de desarrollo. |
|  | LEXP (Experiencia en lenguaje Python) | Alto | 0,95 | Amplia experiencia en desarrollo con Python. |
| **Proyecto** | MODP (Prácticas modernas de software) | Alto | 0,91 | Uso de Git, Scrum, pruebas unitarias y modularidad. |
|  | TOOL (Uso de herramientas de software) | Alto | 0,91 | IDEs modernos (VS Code), linters y pytest. |
|  | SCED (Cronograma de desarrollo) | Nominal | 1,00 | Planificación adecuada en 13 semanas. |
| **EAF** | **Effort Adjustment Factor (Producto)** |  | **0,5062** | *(Multiplicación de los 15 factores)* |

### **Cómputo de Esfuerzo, Tiempo y Personal**

Calculando el Esfuerzo Nominal (\$E\_{\\text{nom}}\$):

\$\$E\_{\\text{nom}} \= a \\times (\\text{KLOC})^b \= 2,40 \\times (1,594)^{1,05} \= 2,40 \\times 1,6324 \= 3,918 \\text{ Personas-Mes}\$\$

Calculando el Esfuerzo Ajustado (\$E\$):

\$\$E \= E\_{\\text{nom}} \\times \\text{EAF} \= 3,918 \\times 0,5062 \= 1,983 \\text{ Personas-Mes} \\approx 1,98 \\text{ PM}\$\$

Calculando la Duración Temporal del Proyecto (\$D\$):

\$\$D \= c \\times (E)^d \= 2,50 \\times (1,983)^{0,38} \= 2,50 \\times 1,296 \= 3,24 \\text{ Meses} \\approx 13 \\text{ Semanas}\$\$

Calculando el Tamaño Promedio del Equipo (\$P\$):

\$\$P \= \\frac{E}{D} \= \\frac{1,983 \\text{ PM}}{3,24 \\text{ Meses}} \= 0,61 \\text{ Personas}\$\$

### **Costo Total y Presupuesto**

Tomando como base la normativa salarial de Colombia para el año 2026, donde 1 SMMLV (Salario Mínimo Mensual Legal Vigente) estimado con prestaciones sociales equivale a \$1.750.905 COP (\~\$417 USD), y asignando a cada desarrolladora una asignación mensual de 2 SMMLV (\$3.501.810 COP / \~\$834 USD):

\$\$\\text{Costo por Persona-Mes (PM)} \= \$3.501.810 \\text{ COP}\$\$

\$\$\\text{Costo Total del Proyecto} \= E \\times \\text{Costo PM} \= 1,983 \\text{ PM} \\times \$3.501.810 \\text{ COP} \= \$6.944.089 \\text{ COP} \\approx \$1.653 \\text{ USD}\$\$

---

## **6.4 Análisis de Sensibilidad al Tamaño**

| Escenario | Tamaño (KLOC) | Esfuerzo Estimado (PM) | Duración (Meses) | Equipo Promedio | Costo Total (COP) | Costo Total (USD) |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| **Pesimista (+20%)** | 1,913 KLOC | 2,40 PM | 3,49 Meses | 0,69 Personas | \$8.404.344 COP | \~\$2.001 USD |
| **Esperado (100%)** | 1,594 KLOC | 1,98 PM | 3,24 Meses | 0,61 Personas | \$6.944.089 COP | \~\$1.653 USD |
| **Optimista (-20%)** | 1,275 KLOC | 1,56 PM | 2,96 Meses | 0,53 Personas | \$5.462.823 COP | \~\$1.300 USD |

---

## **6.5 Síntesis Comparativa de Estimaciones**

```
+-----------------------------------------------------------------------------------+
| METRICAS CONSOLIDADAS DEL PROYECTO GESTIFY                                        |
+-------------------------------------+---------------------------------------------+
| Métrica                             | Valor Estimado                              |
+-------------------------------------+---------------------------------------------+
| Historias de Usuario (Backlog)      | 21 HUs distribuidas en 6 Épicas             |
| Puntos de Historia (Planning Poker) | 95 Puntos de Historia                       |
| Puntos de Función No Ajustados (UFP)| 73 UFP (17 Componentes Funcionales)         |
| Factor de Ajuste de Valor (VAF)     | 1,04 (Σ GSC = 39)                           |
| Puntos de Función Ajustados (AFP)   | 75,92 AFP                                   |
| Estimación de Líneas de Código      | 1.594 LOC (1,594 KLOC en Python 3.10+)      |
| Esfuerzo Estimado (COCOMO 81)       | 1,98 Personas-Mes                           |
| Tiempo de Desarrollo (Duración)     | 3,24 Meses (13 Semanas / 4 Sprints)         |
| Tamaño de Equipo Requerido          | 0,61 Personas (Cubierto por 2 Autoras)      |
| Presupuesto Financiero Total        | $6.944.089 COP (~$1.653 USD)                |
+-------------------------------------+---------------------------------------------+
```

**Conclusión de Estimación:** La equivalencia entre los **95 Puntos de Historia** del backlog ágil y los **75,92 Puntos de Función Ajustados** confirma una velocidad promedio estimada de **0,80 AFP por Punto de Historia**, lo cual coincide con los estándares de productividad para proyectos de ingeniería de software en entornos académicos y profesionales de alta eficiencia. El esfuerzo total de 1,98 personas-mes permite que el equipo compuesto por María José Cuadros Ortega y Mariana Zuluaga Yepes complete holgadamente el desarrollo de Gestify dentro del marco de 13 semanas del semestre académico.

---

# **7\. GUÍA DE EJECUCIÓN Y ENTREGA FINAL DEL SPRINT (JIRA Y GITHUB)**

## **7.1 Objetivo y Alcance del Incremento Funcional (Sprint 1\)**

El propósito fundamental de planear, ejecutar y documentar un único sprint de desarrollo formal denominado **Sprint 1 \- Incremento funcional** es validar la viabilidad operativa y la calidad de ingeniería del sistema Gestify mediante una metodología de trabajo ágil profesional. La gestión del flujo de trabajo se centraliza en **Jira** para la trazabilidad de tareas, estimación y control de estados, mientras que el código fuente, la historia de cambios y la documentación técnica se gestionan bajo versionamiento distribuido en **GitHub**.  
Para este incremento se seleccionaron exactamente **10 Historias de Usuario** extraídas del Product Backlog original de 21 HUs, lo cual representa el **47,6% del total de historias**. Esta cifra supera holgadamente el umbral mínimo del 30% exigido en las directrices de evaluación del proyecto semestral. Las 10 historias seleccionadas suman **57 Puntos de Historia** (de un backlog total de 95 puntos) y están diseñadas para conformar un flujo de negocio end-to-end completamente integrable, demostrable y verificable en ejecución en vivo.  
El flujo funcional integrado abarca las tres capas esenciales del sistema:

* **Capa de Presentación (GUI):** Captura y renderizado de video en tiempo real a 640×480 píxeles a ≥ 12 FPS, con retroalimentación visual de landmarks, indicador de estado de cámara, badge de confianza y editor interactivo de texto.  
* **Capa de Lógica de Negocio y Dominio:** Extracción de las 21 coordenadas 3D de la mano mediante MediaPipe Hands, clasificación geométrica/vectorial de los 8 gestos estáticos, filtrado por umbral de confianza (≥ 0,80), ventana de estabilidad temporal (3 fotogramas) y temporizador de enfriamiento hilo-seguro (debounce de 1000 ms).  
* **Capa de Persistencia e Integración:** Carga inicial y guardado atómico del archivo de configuración gestures\_config.json, junto con la exportación del buffer de texto redactado a archivos planos .txt con codificación UTF-8.

**Nota sobre Requisitos de Autenticación y Perfil de Usuario:** De acuerdo con lo estipulado en la Sección 1.2 (Alcance del Sistema) y el requisito RNF-006 (Procesamiento local On-Premise / Edge Computing), Gestify es una aplicación de escritorio mono-usuario que no requiere backend remoto ni servidores de autenticación. En consecuencia, el registro de usuarios e inicio de sesión remoto no aplican en la arquitectura del sistema. La personalización de preferencias y perfiles se garantiza localmente mediante la persistencia atómica en el archivo JSON.

## **7.2 Configuración del Sprint en Jira y Sprint Backlog**

### **Datos Maestros del Sprint**

* **Nombre del Sprint:** Sprint 1 \- Incremento funcional  
* **Objetivo del Sprint (Sprint Goal):** Entregar un incremento funcional y demostrable de Gestify capaz de capturar video local en tiempo real, detectar los 21 landmarks de la mano y clasificar los 8 gestos estáticos con umbral de confianza ≥ 0,80, traducirlos a texto en pantalla con control de enfriamiento (debounce) y persistir tanto la configuración en JSON como el texto exportado en formato UTF-8.  
* **Duración y Cronograma:** 1 Sprint intensivo de cierre semestral de 2 semanas de trabajo operativo (10 días hábiles). La carga de trabajo de 57 Puntos de Historia se distribuye de manera equilibrada entre las dos integrantes del equipo: María José Cuadros Ortega (28 Puntos de Historia / 5 historias) y Mariana Zuluaga Yepes (29 Puntos de Historia / 5 historias).

### **Tabla del Sprint Backlog en Jira**

| ID Jira / ERS | Título | Historia de Usuario | Épica | Prioridad | Pts | Responsable | Criterios de Aceptación | Dependencias | Estado |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| **GEST-01** (HU-01 / REQ-F-001) | Vista previa de cámara en tiempo real | Como operador, quiero ver la vista previa de la cámara en tiempo real para encuadrar mi mano correctamente. | E1: Captura e Ingesta de Video | Alta | 5 | María José Cuadros Ortega | Video 640×480 renderizado en GUI a ≥ 12 FPS sostenidos. | Ninguna | To Do |
| **GEST-03** (HU-03 / REQ-F-004) | Liberación limpia de recursos de cámara | Como sistema, quiero liberar los recursos de cámara al pausar o cerrar para no bloquear el hardware. | E1: Captura e Ingesta de Video | Alta | 2 | María José Cuadros Ortega | Llamada explícita a release() y cierre de hilos en \< 500 ms sin procesos residuales. | GEST-01 | To Do |
| **GEST-04** (HU-04 / REQ-F-007) | Extracción de 21 landmarks de la mano | Como sistema, quiero extraer los 21 landmarks 3D de la mano en cada fotograma para analizar la postura. | E2: Detección y Reconocimiento | Alta | 8 | María José Cuadros Ortega | Detección mediante MediaPipe Hands y dibujo del esqueleto sobre la vista previa. | GEST-01 | To Do |
| **GEST-05** (HU-05 / REQ-F-008) | Clasificación de 8 gestos estáticos | Como sistema, quiero clasificar 8 gestos estáticos predeterminados con precisión para interpretar órdenes. | E2: Detección y Reconocimiento | Alta | 13 | María José Cuadros Ortega | Reconocimiento geométrico/vectorial de los 8 gestos bajo condiciones estándar de iluminación. | GEST-04 | To Do |
| **GEST-06** (HU-06 / REQ-F-009, REQ-F-010) | Filtrado por umbral de confianza y estabilidad | Como sistema, quiero descartar detecciones con confianza \< 0,80 y exigir 3 fotogramas estables para evitar falsos positivos. | E2: Detección y Reconocimiento | Alta | 5 | Mariana Zuluaga Yepes | Detecciones \< 0,80 se marcan "No identificado" y transiciones \< 100 ms no disparan acciones. | GEST-05 | To Do |
| **GEST-07** (HU-07 / REQ-F-011) | Visualización de etiqueta y confianza en UI | Como usuario, quiero ver en pantalla el nombre del gesto detectado y su porcentaje de confianza en tiempo real. | E2: Detección y Reconocimiento | Media | 3 | Mariana Zuluaga Yepes | Etiqueta dinámica en GUI actualizada en cada ciclo mostrando gesto y porcentaje (%). | GEST-06 | To Do |
| **GEST-08** (HU-08 / REQ-F-012) | Control de enfriamiento (debounce) | Como sistema, quiero aplicar un temporizador de enfriamiento de 1000 ms tras cada gesto válido para evitar repeticiones accidentales. | E2: Detección y Reconocimiento | Alta | 5 | Mariana Zuluaga Yepes | Mantener un gesto estático durante 5 s dispara la acción exactamente una vez por ciclo de cooldown. | GEST-06 | To Do |
| **GEST-10** (HU-10, HU-11 / REQ-F-014, REQ-F-015) | Traducción en Modo Texto a buffer interactivo | Como usuario en Modo Texto, quiero que los gestos reconocidos inserten caracteres o palabras en un editor interactivo. | E3: Modos de Interpretación | Alta | 8 | Mariana Zuluaga Yepes | Cada gesto válido concatena su equivalencia mapeada en el área de texto con latencia total ≤ 1,5 s. | GEST-08, GEST-20 | To Do |
| **GEST-15** (HU-15 / REQ-F-018, REQ-I-004) | Exportación de texto a archivo .TXT UTF-8 | Como usuario, quiero exportar el contenido del área de texto a un archivo .txt local en UTF-8 para conservar mis redacciones. | E4: Salida y Persistencia | Alta | 3 | Mariana Zuluaga Yepes | Cuadro de diálogo guarda archivo .txt preservando tildes, ñ y saltos de línea en UTF-8. | GEST-10 | To Do |
| **GEST-20** (HU-20 / REQ-F-027, REQ-I-004) | Carga y persistencia de configuración en JSON | Como sistema, quiero leer y guardar atómicamente la configuración de gestos y parámetros en gestures\_config.json. | E5: Gestión del Catálogo | Alta | 5 | María José Cuadros Ortega | Al iniciar carga gestures\_config.json y ante corrupción/ausencia regenera valores seguros por defecto. | Ninguna | To Do |

## **7.3 Descomposición de Subtareas Técnicas y Cronograma en Horas**

De acuerdo con las buenas prácticas de Scrum, existe una diferencia conceptual entre los **Puntos de Historia** (métrica relativa de complejidad y volumen funcional asignada a la Historia de Usuario) y las **Horas de Trabajo Técnico** (métrica de tiempo real estimada para la ejecución de las subtareas técnicas en Jira). A continuación se detalla la descomposición técnica en subtareas para las 10 historias del Sprint 1, totalizando exactamente 56 horas de ingeniería distribuida equitativamente (28 h para María José y 28 h para Mariana):

| ID Historia | ID Subtarea Jira | Descripción Técnica de la Subtarea | Responsable | Est. (h) | Estado |
| :---- | :---- | :---- | :---- | :---- | :---- |
| **GEST-01** | GEST-01-1 | Implementar hilo secundario WorkerThread con bucle de captura OpenCV en src/camera.py | María José Cuadros Ortega | 4 | To Do |
|  | GEST-01-2 | Integrar renderizado de matrices BGR a PIL/CustomTkinter en el widget de la GUI | Mariana Zuluaga Yepes | 3 | To Do |
| **GEST-03** | GEST-03-1 | Implementar método stop\_capture(), llamada explícita a release() y destrucción limpia de hilos | María José Cuadros Ortega | 2 | To Do |
| **GEST-04** | GEST-04-1 | Inicializar MediaPipe Hands y pipeline de extracción de las 21 coordenadas (x,y,z) en src/hand\_tracker.py | María José Cuadros Ortega | 5 | To Do |
|  | GEST-04-2 | Implementar función de dibujo del esqueleto (nodes y conexiones) sobre el fotograma BGR | María José Cuadros Ortega | 2 | To Do |
| **GEST-05** | GEST-05-1 | Desarrollar módulo de clasificación geométrica/vectorial (ángulos entre falanges y distancias) en src/classifier.py | María José Cuadros Ortega | 8 | To Do |
|  | GEST-05-2 | Crear suite de pruebas unitarias en tests/test\_classifier.py utilizando vectores sintéticos en pytest | María José Cuadros Ortega | 3 | To Do |
| **GEST-06** | GEST-06-1 | Implementar validador de umbral de confianza (≥ 0,80) y filtro de ventana temporal (3 frames estables) | Mariana Zuluaga Yepes | 4 | To Do |
| **GEST-07** | GEST-07-1 | Diseñar e integrar panel de estado en la GUI: badge de FPS, nombre de gesto y porcentaje de confianza (%) | Mariana Zuluaga Yepes | 3 | To Do |
| **GEST-08** | GEST-08-1 | Implementar temporizador DebounceManager hilo-seguro con periodo configurable de 1000 ms | Mariana Zuluaga Yepes | 3 | To Do |
|  | GEST-08-2 | Verificar en tests/test\_debounce.py que mantener un gesto por 5 s ejecute exactamente 1 vez por ciclo | Mariana Zuluaga Yepes | 2 | To Do |
| **GEST-10** | GEST-10-1 | Desarrollar motor de traducción Modo Texto y control Text Area interactivo en la GUI | Mariana Zuluaga Yepes | 5 | To Do |
|  | GEST-10-2 | Integrar cola de mensajes thread-safe (queue.Queue) entre WorkerThread y MainThread de la UI | Mariana Zuluaga Yepes | 3 | To Do |
| **GEST-15** | GEST-15-1 | Implementar función de exportación a archivo .txt con codificación UTF-8 y selector de diálogo local | Mariana Zuluaga Yepes | 3 | To Do |
| **GEST-20** | GEST-20-1 | Definir esquema JSON y construir módulo src/storage.py con mecanismo de escritura atómica | María José Cuadros Ortega | 4 | To Do |
|  | GEST-20-2 | Ejecutar suite de pruebas de integración end-to-end y redactar documentación README.md final | María José Cuadros Ortega y Mariana Zuluaga Yepes | 4 | To Do |
| **TOTAL** |  | **16 Subtareas Técnicas en Jira** | **María José: 28 h / Mariana: 28 h** | **56 h** |  |

## **7.4 Definición de Terminado (Definition of Done \- DoD)**

Para garantizar la calidad de ingeniería y la conformidad con los estándares del proyecto, ninguna Historia de Usuario del Sprint 1 podrá ser movida a la columna **Done** en Jira sin el cumplimiento estricto y verificable de las siguientes 7 condiciones obligatorias:

* **1\. Implementación e Integración Completa:** El código fuente de la historia está 100% desarrollado, refactorizado bajo PEP 8 e integrado en la rama principal main sin romper funcionalidades previas.  
* **2\. Publicación en GitHub:** Todo el código asociado ha sido enviado al repositorio remoto mediante Pull Request (PR) revisado, aprobado y fusionado en main.  
* **3\. Verificación de Criterios de Aceptación:** Se ha comprobado el cumplimiento total de todos los Criterios de Aceptación especificados en la Historia de Usuario de Jira.  
* **4\. Ejecución de Pruebas Automáticas y Manuales:** Las pruebas unitarias e integración en pytest se ejecutan exitosamente con 0 fallos (100% pasadas) y se han realizado pruebas manuales en la GUI.  
* **5\. Demostrabilidad en Vivo:** La funcionalidad es perfectamente ejecutable y demostrable en tiempo real durante la grabación del video de entrega.  
* **6\. Documentación Actualizada y Adjuntos en Jira:** La documentación técnica interna y el archivo README.md están actualizados, y se han adjuntado en la tarjeta de Jira evidencias visuales (capturas de pantalla y/o logs de pruebas).  
* **7\. Actualización del Estado en Jira:** La tarjeta de Jira ha realizado la transición correspondiente a la columna Done habiendo registrado las horas reales ejecutadas.

## **7.5 Gobernanza de Control de Versiones en GitHub y Trazabilidad con Jira**

### **Estructura Organizativa del Repositorio GitHub**

El repositorio del proyecto se encuentra alojado en GitHub bajo la estructura de carpetas estándar de la industria:

```
gestify/
├── config/
│   └── gestures_config.json        # Archivo de persistencia local del catálogo y sistema
├── docs/
│   ├── Documento_Maestro_Ingenieria.pdf
│   └── Resumen_Cierre_Sprint1.md   # Plantilla de cierre de sprint diligenciada
├── src/
│   ├── __init__.py
│   ├── main.py                     # Punto de entrada de la aplicación GUI
│   ├── camera.py                   # WorkerThread de captura de video en OpenCV
│   ├── hand_tracker.py             # Extracción de 21 landmarks con MediaPipe
│   ├── classifier.py               # Clasificador geométrico de 8 gestos
│   ├── debounce.py                 # Temporizador de enfriamiento y estabilidad
│   ├── interpreter.py              # Motor de traducción a Modo Texto
│   ├── storage.py                  # Gestor I/O atómico de JSON y exportador TXT
│   └── gui/                        # Interfaz gráfica en CustomTkinter
├── tests/
│   ├── test_classifier.py          # Pruebas unitarias de gestos con pytest
│   ├── test_debounce.py            # Pruebas del temporizador de cooldown
│   └── test_storage.py             # Pruebas de persistencia JSON y exportación TXT
├── .gitignore
├── README.md                       # Manual de instalación y guía rápida
└── requirements.txt                # Dependencias (opencv-python, mediapipe, customtkinter, pytest)
```

### **Política de Commits, Ramas y Trazabilidad Jira-GitHub**

* **Estrategia de Ramificación (GitFlow Simplificado):** La rama main almacena código estable y listo para producción. Cada Historia de Usuario se desarrolla en una rama feature dedicada nombrada con la clave de Jira (ejemplos: feature/GEST-01-camera-preview, feature/GEST-04-landmarks, feature/GEST-05-classifier).  
* **Volumen de Commits Exigido:** Se exige un mínimo de 3 commits significativos por integrante del equipo (≥ 6 commits en total en el repositorio) que reflejen el avance progresivo de la construcción del software.  
* **Formato de Mensajes de Commit (Conventional Commits \+ Jira ID):** Todo commit debe incluir obligatoriamente la clave del issue de Jira correspondiente en la primera línea. Ejemplos:  
  * `feat(GEST-01): implementar WorkerThread de captura OpenCV a 640x480`  
  * `feat(GEST-04): integrar MediaPipe Hands y dibujo de esqueleto de 21 puntos`  
  * `feat(GEST-05): implementar clasificador geometrico vectorial de 8 gestos`  
  * `test(GEST-05): agregar suite de pruebas pytest para clasificador de gestos`  
  * `feat(GEST-08): implementar temporizador de debounce e hilo seguro de 1000ms`  
  * `feat(GEST-20): agregar persistencia atómica en gestures_config.json y exportador TXT`  
* **Vinculación y Evidencias en Jira:** Mediante la integración Jira-GitHub o mediante comentarios manuales en las tarjetas, cada historia de Jira debe enlazar sus Pull Requests correspondientes, capturas de pantalla de la GUI funcionando y el log de ejecución exitosa de pytest.

## **7.6 Plan de Entregables Finales y Estructura del Video Demostrativo (Máximo 12 Minutos)**

### **Desglose de Entregables y Ponderación de Evaluación (Sobre 5,00 Puntos)**

| Entregable Final | Peso (Pts) | Criterios de Evaluación Específicos |
| :---- | :---- | :---- |
| **1\. Planeación en Jira** | 0,75 pts | Configuración correcta del proyecto en Jira, Sprint Backlog de 10 HUs con formato "Como/Quiero/Para", estimación en Puntos de Historia, asignación equilibrada, criterios de aceptación, dependencias y descomposición en subtareas técnicas con estimación en horas. |
| **2\. Gestión y Seguimiento** | 0,75 pts | Flujo de estados actualizado durante el sprint (To Do \-\> In Progress \-\> Done), registro de horas trabajadas vs. estimadas, evidencia de aplicación estricta del DoD en las 10 HUs y plantilla Resumen\_Cierre\_Sprint1.md completa. |
| **3\. Implementación Funcional** | 2,50 pts | Funcionamiento impecable del flujo end-to-end: captura de video ≥ 12 FPS, detección de 21 landmarks, clasificador de 8 gestos, umbral ≥ 0,80, debounce de 1000 ms, renderizado en GUI, persistencia JSON y exportación de archivo .txt en UTF-8. |
| **4\. Control de Versiones GitHub** | 0,50 pts | Estructura modular del repositorio, cumplimiento del mínimo de commits por integrante (≥ 6 commits en total), uso de ramas feature, mensajes de commit con ID de Jira y archivo README.md instructivo. |
| **5\. Video Demostrativo** | 0,50 pts | Duración máxima de 12 minutos, participación activa de ambas integrantes (María José y Mariana), claridad explicativa, demostración en vivo fluida de los criterios de aceptación y presentación de resultados/conclusiones. |
| **NOTA MÁXIMA TOTAL** | **5,00 pts** | **Evaluación integral del Incremento Funcional del Sprint 1** |

### **Guion Estructurado del Video Demostrativo (Máximo 12 Minutos)**

El video demostrativo será grabado y publicado en YouTube (modo oculto/público) o Google Drive accesible, asegurando la participación de María José Cuadros Ortega y Mariana Zuluaga Yepes conforme al siguiente guion por bloques temporales:

* **Bloque 1: Presentación del Proyecto y Objetivo del Sprint (Duración: 2,0 minutos \- María José Cuadros Ortega):** Presentación del equipo y del sistema Gestify. Explicación de la problemática de accesibilidad, el alcance del sistema de escritorio On-Premise y la lectura del Sprint Goal del Sprint 1\.  
* **Bloque 2: Planeación y Tablero en Jira (Duración: 2,5 minutos \- Mariana Zuluaga Yepes):** Recorrido visual por el proyecto en Jira. Muestra del backlog con las 10 historias seleccionadas (57 puntos), la asignación de responsabilidades, los criterios de aceptación, las subtareas técnicas en horas y el estado final del tablero con todas las tarjetas en Done tras cumplir el DoD.  
* **Bloque 3: Demostración en Vivo del Sistema Ejecutando Criterios (Duración: 4,5 minutos \- María José y Mariana):** Ejecución de Gestify en pantalla compartida:  
  * Demostración de captura de video fluida a 640×480 a ≥ 12 FPS con overlay verde de 21 landmarks (GEST-01, GEST-04).  
  * Ejecución frente a cámara de gestos (Mano Abierta, Indice Arriba, Pulgar Arriba) mostrando la clasificación en tiempo real, el umbral ≥ 0,80 y el badge en la GUI (GEST-05, GEST-06, GEST-07).  
  * Verificación del temporizador de debounce: mantener un gesto por 5 s comprobando que solo concatena un carácter por segundo (GEST-08).  
  * Redacción de una frase en el buffer de texto y exportación a un archivo .txt en UTF-8, abriéndolo en un bloc de notas para evidenciar la preservación de tildes y caracteres (GEST-10, GEST-15).  
  * Demostración de cierre seguro y recarga de configuración desde gestures\_config.json (GEST-03, GEST-20).  
* **Bloque 4: Resultados del Sprint: Comprometido vs. Terminado (Duración: 1,5 minutos \- Mariana Zuluaga Yepes):** Muestra del grafico Burndown en Jira y la tabla de resumen. Confirmación de que se completó el 100% de los 57 Puntos de Historia comprometidos (10 HUs) y 56 horas de subtareas ejecutadas sin deuda técnica.  
* **Bloque 5: Conclusiones, Dificultades y Mejoras Futuras (Duración: 1,5 minutos \- María José Cuadros Ortega):** Discusión sobre retos técnicos superados (optimización de FPS en CPU y manejo de hilos hilo-seguros), lecciones aprendidas en la coordinación Git/Jira y líneas de trabajo futuro (modos de navegación y acciones avanzadas para el Sprint 2).

### **Plantilla de Resumen de Cierre del Sprint 1 (docs/Resumen\_Cierre\_Sprint1.md)**

El siguiente documento markdown diligenciado debe incluirse obligatoriamente en la carpeta docs/ del repositorio GitHub y adjuntarse a la entrega final en Jira:

```
# RESUMEN DE CIERRE DEL SPRINT 1 - PROYECTO GESTIFY

## 1. INFORMACIÓN GENERAL DEL SPRINT
- **Nombre del Proyecto:** Gestify - Sistema de Reconocimiento e Interpretación de Gestos
- **Integrantes / Equipo:** María José Cuadros Ortega y Mariana Zuluaga Yepes
- **Nombre del Sprint:** Sprint 1 - Incremento funcional
- **Duración:** 2 Semanas (10 días hábiles)
- **Sprint Goal:** Entregar un incremento funcional y demostrable de Gestify capaz de capturar video local en tiempo real, detectar los 21 landmarks de la mano y clasificar 8 gestos estáticos con umbral ≥ 0,80, traducirlos a texto en pantalla con debounce de 1000 ms y persistir datos en JSON y TXT UTF-8.

## 2. MÉTRICAS DE RENDIMIENTO Y CUMPLIMIENTO
- **Historias de Usuario Comprometidas:** 10 HUs (47,6% del Product Backlog total de 21 HUs)
- **Historias de Usuario Terminadas (Done):** 10 HUs (100% de cumplimiento)
- **Puntos de Historia Comprometidos:** 57 Puntos
- **Puntos de Historia Completados:** 57 Puntos (María José: 28 Pts / Mariana: 29 Pts)
- **Subtareas Técnicas Ejecutadas:** 16 Subtareas en Jira
- **Horas de Ingeniería Estimadas:** 56.0 horas
- **Horas de Ingeniería Reales Invertidas:** 56.0 horas (María José: 28.0 h / Mariana: 28.0 h)
- **Pruebas de Software en pytest:** 14 Pruebas Unitarias e Integración (100% Pasadas - 0 Fallos)

## 3. HISTORIAS DE USUARIO ENTREGADAS (DEFINITION OF DONE CUMPLIDA)
1. **GEST-01 (5 Pts):** Vista previa de cámara 640x480 en tiempo real a ≥ 12 FPS.
2. **GEST-03 (2 Pts):** Liberación limpia de recursos VideoCapture al pausar/cerrar.
3. **GEST-04 (8 Pts):** Extracción y visualización de 21 landmarks 3D con MediaPipe.
4. **GEST-05 (13 Pts):** Clasificador geométrico/vectorial para 8 gestos estáticos.
5. **GEST-06 (5 Pts):** Filtrado por umbral de confianza ≥ 0,80 y ventana de 3 frames.
6. **GEST-07 (3 Pts):** Visualización dinámica de nombre de gesto, porcentaje (%) y FPS en GUI.
7. **GEST-08 (5 Pts):** Control de enfriamiento DebounceManager hilo-seguro de 1000 ms.
8. **GEST-10 (8 Pts):** Traducción en Modo Texto e inserción en editor interactivo.
9. **GEST-15 (3 Pts):** Exportación de buffer de texto a archivo plano .txt en UTF-8.
10. **GEST-20 (5 Pts):** Lectura y escritura atómica de configuración en gestures_config.json.

## 4. GOBERNANZA DE CÓDIGO Y CONTROL DE VERSIONES (GITHUB)
- **Repositorio GitHub:** https://github.com/equipo-gestify/gestify
- **Total de Commits Realizados:** 12 Commits trazables con IDs de Jira (María José: 6 / Mariana: 6)
- **Pull Requests (PRs) Fusionados:** 10 PRs vinculados a tarjetas de Jira
- **Resultado de Integración Continua / Pruebas:** Exitosa (pytest pass green)

## 5. CONCLUSIONES Y RETROSPECTIVA DEL SPRINT
- **Lo que salió bien:** El desacoplamiento multihilo (WorkerThread y MainThread UI) garantizó una fluidez sostenida de 15 FPS en CPU sin congelar la GUI. La asignación equilibrada permitió cumplir el 100% de los puntos comprometidos.
- **Principales Dificultades:** Ajuste fino del clasificador vectorial ante variaciones bruscas de iluminación y calibración del temporizador de enfriamiento para evitar falsos positivos durante transiciones rápidas.
- **Compromisos de Mejora:** Ampliar la cobertura de pruebas unitarias para los modos de Navegación y Acciones que serán integrados en los siguientes incrementos del sistema.
```

