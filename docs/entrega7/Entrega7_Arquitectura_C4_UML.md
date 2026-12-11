# Entrega 7 – Arquitectura del Sistema (Modelo C4) + Diagramas de Clases UML

**Proyecto:** Gestify – Sistema de Reconocimiento e Interpretación de Gestos
**Curso:** Ingeniería de Software I (man-4100553-1-2026-03)
**Autoras:** María José Cuadros Ortega y Mariana Zuluaga Yepes
**Fecha de cierre:** domingo, 13 de diciembre de 2026

---

## 1. Objetivo y contenido de la entrega

Documentar la arquitectura de Gestify con el modelo C4. Los niveles 1 a 3 se escriben en Structurizr DSL y el nivel 4 (Código) se presenta como diagramas de clases UML que cubren los 31 requisitos funcionales (REQ-F-001 a REQ-F-031) del Documento Maestro. Todo el modelo se obtuvo del código fuente real (`src/`), así que cada elemento se puede comprobar en el repositorio.

| Entregable del enunciado | Archivo en `docs/entrega7/` |
| :-- | :-- |
| Código del modelo C4 en Structurizr | `workspace.dsl` |
| Diagramas de clases del nivel 4 en WhiteStarUML | `Gestify_Nivel4.uml` (lo dibujan las autoras siguiendo la sección 4) y `diagramas_clases_referencia.puml` (referencia textual) |
| Matriz de trazabilidad RF ↔ clases UML | `matriz_trazabilidad.csv` y sección 5 de este documento |

---

## 2. Decisiones arquitectónicas

Siguiendo el proceso de selección visto en clase (requisitos → atributos de calidad → alternativas → compromisos → justificación):

| Atributo de calidad prioritario | RNF | Decisión arquitectónica | Patrón |
| :-- | :-- | :-- | :-- |
| Rendimiento: ≥ 12 FPS y latencia ≤ 1,5 s | RNF-001, RNF-002 | La visión artificial corre en un hilo secundario (`CameraWorker`) y la GUI nunca se bloquea | **Basada en eventos** (productor–consumidor con `queue.Queue`) |
| Mantenibilidad | RNF-009 | Separación en presentación, aplicación/interpretación, dominio de visión y persistencia | **Arquitectura en capas** |
| Procesamiento secuencial del video | RNF-004 | Cada fotograma pasa por etapas independientes: captura → landmarks → clasificación → estabilidad | **Tubería y filtro** |
| Seguridad y privacidad (100 % local) | RNF-006, RN-005 | Sin red: los fotogramas viven solo en RAM y la persistencia son archivos locales | Restricción de despliegue (aplicación standalone) |
| Confiabilidad del catálogo | RN-003, RN-004 | Validar antes de escribir y escribir de forma atómica (`tempfile` + `os.replace`) | Repositorio local en archivo |

**Compromiso (trade-off) aceptado:** se eligió un monolito modular de escritorio en vez de servicios separados. Se gana simplicidad, menor latencia y privacidad, a cambio de no poder escalar horizontalmente, algo que este producto no necesita.

---

## 3. Modelo C4 – Niveles 1 a 3 (Structurizr)

**Cómo verlo:** abrir <https://structurizr.com/dsl> (o Structurizr Lite), pegar el contenido de `workspace.dsl` y pulsar *Render*. En el selector de vistas aparecen `C1_Contexto`, `C2_Contenedores`, `C3_Componentes`, `Flujo_Reconocimiento` y `Flujo_Catalogo`.

### 3.1 C1 – Contexto

| Elemento | Tipo | Relación con Gestify |
| :-- | :-- | :-- |
| Operador por gestos | Persona | Presenta gestos y redacta texto |
| Usuario con movilidad reducida | Persona | Opera con gestos y con el teclado (Tab, flechas, Enter) |
| Administrador / Configurador local | Persona | Edita y restaura el catálogo de equivalencias |
| Cámara web | Sistema externo | Entrega los fotogramas 640×480 (`cv2.VideoCapture`) |
| Sistema operativo | Sistema externo | Portapapeles (`pyperclip`), archivos `.txt` y teclas del Modo Global (`pyautogui`) |

### 3.2 C2 – Contenedores

| Contenedor | Tecnología | Responsabilidad |
| :-- | :-- | :-- |
| Aplicación de escritorio Gestify | Python 3.10+, CustomTkinter, OpenCV, MediaPipe | Único proceso ejecutable: captura, reconoce, interpreta y muestra |
| Catálogo de gestos | Archivo JSON `config/gestures_config.json` | Configuración del sistema y equivalencias de los 8 gestos en 4 modos |
| Modelo de landmarks | `assets/hand_landmarker.task` | Modelo preentrenado de MediaPipe para detectar la mano |

### 3.3 C3 – Componentes de la aplicación de escritorio

| Componente | Archivo | Responsabilidad principal |
| :-- | :-- | :-- |
| GestifyApp | `src/main.py` | Interfaz gráfica y orquestación de comandos y acciones |
| CameraWorker | `src/camera.py` | Hilo de captura y pipeline de visión; publica eventos en colas |
| HandTracker | `src/hand_tracker.py` | Extracción de 21 landmarks y dibujo del esqueleto |
| GestureClassifier | `src/classifier.py` | Clasificación geométrica de 8 gestos con umbral de 0,80 |
| DebounceFilter | `src/debounce.py` | Estabilidad de 3 fotogramas y enfriamiento de 1000 ms |
| Interpreter | `src/interpreter.py` | Traducción del gesto según el modo; teclas del Modo Global |
| Storage | `src/storage.py` | Carga, validación, guardado atómico, restauración y exportación |

---

## 4. Nivel 4 – Diagramas de clases UML (WhiteStarUML)

Siguiendo el ejemplo del curso ("Módulo de préstamos – Vista de Código (C4)"), se hace **un diagrama de clases por componente** y una vista general.

### 4.1 Diagramas que se deben dibujar

| Diagrama | Componente(s) C3 | Clases que contiene |
| :-- | :-- | :-- |
| D0 – Vista general | Todos | GestifyApp, CameraWorker, HandTracker, GestureClassifier, DebounceFilter, Interpreter, Storage, CatalogoGestos (solo nombres y relaciones) |
| D1 – Presentación | GestifyApp | GestifyApp, `customtkinter.CTk`, EstadoCamara, ModoOperacion |
| D2 – Captura y detección | CameraWorker, HandTracker | CameraWorker, `threading.Thread`, HandTracker |
| D3 – Reconocimiento | GestureClassifier, DebounceFilter | GestureClassifier, DebounceFilter, TipoGesto |
| D4 – Interpretación | Interpreter | Interpreter, InterpreterError, GlobalShortcutError, `Exception`, ComandoNavegacion, AccionInterna, TeclaGlobal |
| D5 – Persistencia y datos | Storage | Storage «utility», ConfigError, `ValueError`, CatalogoGestos, ConfiguracionSistema, Resolucion, Gesto, Equivalencias |

Los atributos y operaciones exactos de cada clase están en `diagramas_clases_referencia.puml`, que puede abrirse con cualquier visor de PlantUML para tener una imagen de guía mientras se dibuja.

### 4.2 Convenciones de modelado (Python → UML)

| En el código Python | En UML |
| :-- | :-- |
| Nombre con prefijo `_` | Visibilidad privada (`-`) |
| `@staticmethod` | Operación estática (subrayada; en WhiteStarUML: *OwnerScope = classifier*) |
| `@property` | Operación con estereotipo «property» |
| Módulo de funciones (`storage.py`) | Clase con estereotipo «utility» y operaciones estáticas |
| Estructuras del JSON (dicts) | Clases con estereotipo «entity» (modelo de datos del catálogo) |
| Conjuntos de constantes (`VALID_ACTIONS`, `MODES`…) | «enumeration» |
| Clase de librería externa | Clase con estereotipo «library» (sin miembros) |
| Operación que el diseño requiere y el código aún no tiene | Operación con estereotipo «propuesto» |

### 4.3 Relaciones del nivel 4

| Origen | Relación | Destino | Multiplicidad / etiqueta |
| :-- | :-- | :-- | :-- |
| GestifyApp | Generalización | customtkinter.CTk | — |
| GestifyApp | Composición | Interpreter | 1 → 1, `interpreter` |
| GestifyApp | Agregación | CameraWorker | 1 → 0..1, `worker` |
| GestifyApp | Dependencia «use» | Storage, EstadoCamara, ModoOperacion | — |
| GestifyApp | Asociación | CatalogoGestos | 1, `config_data` (solo en D0) |
| CameraWorker | Generalización | threading.Thread | — |
| CameraWorker | Dependencia «create» | HandTracker, GestureClassifier, DebounceFilter | — |
| GestureClassifier | Dependencia «return» | TipoGesto | — |
| DebounceFilter | Dependencia «use» | TipoGesto | — |
| Interpreter | Asociación | CatalogoGestos | 1, `config` |
| Interpreter | Dependencia «throw» | InterpreterError, GlobalShortcutError | — |
| Interpreter | Dependencia «use» | ComandoNavegacion, AccionInterna, TeclaGlobal | — |
| InterpreterError | Generalización | Exception | — |
| GlobalShortcutError | Generalización | InterpreterError | — |
| ConfigError | Generalización | ValueError | — |
| Storage | Dependencia «create» / «throw» | CatalogoGestos / ConfigError | — |
| CatalogoGestos | Composición | ConfiguracionSistema | 1 → 1, `system_config` |
| ConfiguracionSistema | Composición | Resolucion | 1 → 1, `resolution` |
| CatalogoGestos | Composición | Gesto | 1 → 8, `gestures` |
| Gesto | Composición | Equivalencias | 1 → 1, `equivalencias` |

### 4.4 Pasos para dibujarlos en WhiteStarUML

1. *File → New Project → Empty Project*. Guardar como `docs/entrega7/Gestify_Nivel4.uml`.
2. En el *Model Explorer*, agregar un modelo `Gestify` y dentro un paquete por componente: `presentacion`, `captura`, `reconocimiento`, `interpretacion`, `persistencia`.
3. En cada paquete: *Add Diagram → Class Diagram*, con los nombres D0 a D5 de la tabla 4.1.
4. Crear cada clase con la herramienta *Class*. Agregar atributos (*Add Attribute*) y operaciones (*Add Operation*) copiándolos de `diagramas_clases_referencia.puml`. Ajustar la visibilidad en *Properties → Visibility* y marcar las estáticas con *OwnerScope = classifier*.
5. Escribir los estereotipos («utility», «entity», «enumeration», «library», «propuesto») en *Properties → Stereotype*. Para los enumerados se puede usar la herramienta *Enumeration*.
6. Dibujar las relaciones de la tabla 4.3: *Generalization*, *Composition*, *Aggregation*, *Association* y *Dependency* (con el estereotipo «use», «create», «throw» o «return»). Poner las multiplicidades en *End1/End2 → Multiplicity*.
7. Una clase que aparece en varios diagramas se arrastra desde el *Model Explorer*, no se crea de nuevo, para que sea el mismo elemento del modelo.
8. Exportar cada diagrama como imagen (*File → Export Diagram*) para anexarlo a la entrega.

### 4.5 Correspondencia C3 – C4

| Componente (C3) | Elementos de código (C4) |
| :-- | :-- |
| GestifyApp | Clase `GestifyApp` (hereda de `CTk`) + enumeraciones `EstadoCamara`, `ModoOperacion` |
| CameraWorker | Clase `CameraWorker` (hereda de `threading.Thread`) |
| HandTracker | Clase `HandTracker` (adapta la API *Tasks* y la API *legacy* de MediaPipe) |
| GestureClassifier | Clase `GestureClassifier` + enumeración `TipoGesto` |
| DebounceFilter | Clase `DebounceFilter` |
| Interpreter | Clase `Interpreter`, excepciones `InterpreterError` y `GlobalShortcutError`, enumeraciones `ComandoNavegacion`, `AccionInterna`, `TeclaGlobal` |
| Storage | Módulo `storage` («utility»), excepción `ConfigError`, entidades `CatalogoGestos`, `ConfiguracionSistema`, `Resolucion`, `Gesto`, `Equivalencias` |

---

## 5. Matriz de trazabilidad: requisitos funcionales ↔ clases UML

La versión completa, con operaciones y evidencias (pruebas y funciones), está en `matriz_trazabilidad.csv` (separado por `;`, se abre directamente en Excel). Resumen:

| RF | Nombre | Clases UML | Diagrama | Estado |
| :-- | :-- | :-- | :-- | :-- |
| F-001 | Vista previa en tiempo real | CameraWorker, GestifyApp, ConfiguracionSistema, Resolucion | D1, D2, D5 | Implementado |
| F-002 | Iniciar / detener captura | GestifyApp, CameraWorker, Interpreter, AccionInterna | D1, D2, D4 | Implementado |
| F-003 | Enumerar y seleccionar cámaras | CameraWorker, GestifyApp, ConfiguracionSistema | D1, D2, D5 | Parcial |
| F-004 | Liberación limpia de recursos | CameraWorker, HandTracker, GestifyApp | D1, D2 | Implementado |
| F-005 | Reconexión por desconexión | CameraWorker, GestifyApp, EstadoCamara | D1, D2 | Implementado |
| F-006 | Indicador de estado | GestifyApp, EstadoCamara | D1 | Implementado |
| F-007 | Detección de landmarks | HandTracker | D2 | Implementado |
| F-008 | Clasificación de 8 gestos | GestureClassifier, TipoGesto | D3 | Implementado |
| F-009 | Umbral de confianza | GestureClassifier, ConfiguracionSistema, TipoGesto | D3, D5 | Implementado |
| F-010 | Filtrado de falsos positivos | DebounceFilter, ConfiguracionSistema | D3, D5 | Implementado |
| F-011 | Visualización de confianza | CameraWorker, GestifyApp | D1, D2 | Implementado |
| F-012 | Control de enfriamiento | DebounceFilter, ConfiguracionSistema | D3, D5 | Implementado |
| F-013 | Selección de modo | GestifyApp, Interpreter, ModoOperacion | D1, D4 | Implementado |
| F-014 | Traducción en Modo Texto | Interpreter, GestifyApp, Equivalencias | D1, D4, D5 | Implementado |
| F-015 | Acumulación en buffer | GestifyApp | D1 | Implementado |
| F-016 | Copia al portapapeles | GestifyApp, AccionInterna | D1, D4 | Implementado |
| F-017 | Limpieza de buffer | GestifyApp, AccionInterna | D1, D4 | Implementado |
| F-018 | Exportación a .txt | GestifyApp, Storage, AccionInterna | D1, D5 | Implementado |
| F-019 | Comandos de navegación | Interpreter, GestifyApp, ComandoNavegacion | D1, D4 | Implementado |
| F-020 | Ejecución de acciones | Interpreter, GestifyApp, AccionInterna | D1, D4 | Implementado |
| F-021 | Retroalimentación visual/sonora | GestifyApp | D1 | Parcial |
| F-022 | Bloqueo por edición | GestifyApp («propuesto» `_is_editing_input`) | D1 | Pendiente |
| F-023 | Consulta de catálogo | GestifyApp, CatalogoGestos, Gesto, Equivalencias | D1, D5 | Implementado |
| F-024 | Detalle de gesto | GestifyApp («propuesto» `_show_gesture_detail`), Gesto | D1, D5 | Pendiente |
| F-025 | Edición de equivalencias | GestifyApp, Interpreter, Equivalencias | D1, D4, D5 | Implementado |
| F-026 | Validación de unicidad | Storage, Interpreter, ConfigError, InterpreterError | D4, D5 | Implementado |
| F-027 | Persistencia local JSON | Storage, CatalogoGestos | D5 | Implementado |
| F-028 | Restauración de fábrica | GestifyApp, Storage, AccionInterna | D1, D5 | Implementado |
| F-029 | Notificación de errores | Storage, ConfigError, InterpreterError, GlobalShortcutError, GestifyApp | D1, D4, D5 | Implementado |
| F-030 | Guía de uso integrada | GestifyApp | D1 | Parcial |
| F-031 | Cierre seguro de sesión | GestifyApp, CameraWorker, Storage | D1, D2, D5 | Parcial |

**Cobertura:** los 31 RF quedan asignados a por lo menos una clase. En el código hay 25 implementados, 4 parciales y 2 pendientes. Los parciales y pendientes ya tienen en el diseño su operación «propuesto»:

- F-003: `CameraWorker.list_cameras()` y `GestifyApp._on_camera_select()`. Hoy la cámara se elige con `camera_index` en el JSON.
- F-021: `GestifyApp._flash_preview_border()`. Hoy hay un mensaje de color en la barra de retroalimentación.
- F-022: `GestifyApp._is_editing_input()`, que `_handle_gesture()` debe consultar antes de ejecutar comandos o acciones.
- F-024: `GestifyApp._show_gesture_detail()`, que usaría `Gesto.descripcion`.
- F-030: la ayuda existe como texto (`HELP_TEXT`), pero no tiene ilustraciones de los gestos.
- F-031: `GestifyApp._confirm_close()`. Hoy el cierre guarda y detiene los hilos, pero no pide confirmación.

> Nota: REQ-F-013 menciona 3 modos. El sistema implementa además el **Modo Global** (teclas reales del SO), definido en la especificación técnica del proyecto (AGENTS.md).

---

## 6. Calidad del diseño: cohesión, acoplamiento y patrones

| Criterio | Evaluación |
| :-- | :-- |
| **Cohesión** | `GestureClassifier`, `DebounceFilter`, `HandTracker` e `Interpreter` tienen cohesión **funcional**: cada una hace una sola cosa. `storage` tiene cohesión **comunicacional**: todas sus funciones operan sobre el mismo catálogo. `GestifyApp` reúne responsabilidades de interfaz, salida de texto y gestión del catálogo, lo que la acerca a una "clase todopoderosa". |
| **Acoplamiento** | `CameraWorker` y `GestifyApp` se comunican solo por colas: acoplamiento **por datos** y asíncrono. Las clases del reconocimiento no conocen la GUI. `Interpreter` y `Storage` reciben y devuelven `dict` (acoplamiento **por estampado**). |
| **Encapsulamiento** | El estado interno (`_stop_event`, `_cap`, `_index`, `_candidate`…) es privado y solo se expone mediante operaciones o propiedades. |

**Patrones de diseño presentes en el código:**

- **Template Method:** `CameraWorker` redefine `run()` de `threading.Thread`.
- **Adapter:** `HandTracker.process()` ofrece una sola interfaz sobre dos APIs distintas de MediaPipe (`_process_tasks` / `_process_legacy`).
- **Productor–Consumidor (Observer asíncrono):** `CameraWorker` publica y `GestifyApp._poll()` consume.

**Mejora propuesta (refinamiento del diseño):** para subir la cohesión de `GestifyApp` se podrían extraer un `CatalogController` (`_collect_catalog_config`, `_save_catalog`, `_reset_catalog`, `_refresh_catalog_vars`) y un `TextOutputService` (`_insert_text`, `_copy_text`, `_clear_text`, `_export_text`), y definir una interfaz `IRepositorioCatalogo` implementada por `storage`. Esto bajaría el acoplamiento de la GUI con la persistencia sin cambiar el comportamiento.
