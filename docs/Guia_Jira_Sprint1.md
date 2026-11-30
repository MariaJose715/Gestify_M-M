# Guía de Jira y evidencias — Sprint 1 Gestify (claves reales)

**Proyecto:** Gestify M&M — Sistema de Reconocimiento e Interpretación de Gestos  
**Clave Jira:** `GEST`  
**Tablero:** https://gestify-unal.atlassian.net/jira/software/projects/GEST/boards/1/backlog  
**Repositorio:** https://github.com/MariaJose715/Gestify_M-M  
**Equipo:** María José Cuadros Ortega (`NO`) y Mariana Zuluaga Yepes (`MY`)  
**Sprint:** Sprint 1 — Incremento funcional  
**Duración:** 10 días hábiles  
**Fecha de inicio:** ______________________  
**Fecha de fin:** ______________________  

**Objetivo del sprint:**  
Entregar un incremento funcional y demostrable de Gestify capaz de capturar video local en tiempo real, detectar los 21 landmarks de la mano y clasificar los 8 gestos estáticos con umbral de confianza ≥ 0,80, traducirlos a texto con debounce de 1000 ms y persistir la configuración en JSON y el texto en TXT UTF-8.

> **Claves reales del tablero:** las Historias de Usuario son `GEST-11` a `GEST-31`. Las claves `GEST-1` a `GEST-10` están ocupadas por las épicas. No usar las claves antiguas del Documento Maestro en Jira, ramas, commits ni evidencias.

---

## 1. Reparto oficial del Sprint 1

| Integrante | Tarjetas del Sprint 1 | Puntos | Subtareas |
|---|---|---|---|
| **María José Cuadros Ortega (`NO`)** | GEST-14, GEST-15, GEST-17, GEST-28 | **28** | GEST-14-1, GEST-15-1, GEST-17-1, GEST-17-2, GEST-28-1, GEST-28-2b |
| **Mariana Zuluaga Yepes (`MY`)** | GEST-11, GEST-12, GEST-18, GEST-19, GEST-20, GEST-23, GEST-26 | **29** | GEST-11-1, GEST-12-1, GEST-14-2, GEST-18-1, GEST-19-1, GEST-20-1, GEST-23-1, GEST-23-2, GEST-26-1, GEST-28-2a |
| **Total** | **11 tarjetas** | **57** | **16 subtareas** |

**Horas:**

- Base: **58 h** → María José 30 h / Mariana 28 h.
- Ajuste opcional para 56 h: bajar GEST-17-2 de 11 h a 9 h → María José 28 h / Mariana 28 h.
- Las subtareas GEST-11-1, GEST-12-1 y GEST-23-2 no llevan hora separada: están incluidas en GEST-14-2 y GEST-23-1 respectivamente.

---

## 2. Flujo de trabajo en Jira

Cada Historia de Usuario debe recorrer:

1. **Por hacer (To Do):** todos los campos completos antes de iniciar.
2. **En curso (In Progress):** comentario de inicio con responsable, rama y estimación.
3. **Avances:** comentarios con progreso, evidencias y bloqueos.
4. **Listo (Done):** solo con las 7 condiciones del Definition of Done y todas las evidencias adjuntas.

No se mueve una tarjeta a **Done** solo porque el código esté escrito.

---

## 3. Configuración del proyecto y del sprint

| Elemento | Valor |
|---|---|
| Clave / Nombre | `GEST` · Gestify M&M |
| Tipo | Software / Scrum |
| Descripción | Sistema de escritorio para reconocimiento e interpretación de 8 gestos estáticos, 100 % local. |
| Enlace GitHub | https://github.com/MariaJose715/Gestify_M-M |
| Docente | Agregarlo como miembro del proyecto con acceso de lectura o administración. |
| Integrantes | Verificar permisos de edición de `NO` y `MY` en Jira y GitHub. |
| Sprint | Sprint 1 — Incremento funcional |
| Duración | 10 días hábiles |
| Columnas | Por hacer, En curso, Listo |
| Épicas | Gestión de cámara, Reconocimiento de gestos, Interacción mediante gestos, Gestión de texto, Catálogo y personalización, Interfaz y asistencia |
| Autenticación | No aplica: aplicación local monousuario sin backend. Justificarlo en la descripción del proyecto y en el README. |

---

## 4. Product Backlog y Sprint Backlog

### 4.1. Sprint Backlog comprometido: 11 tarjetas / 57 puntos

| Clave Jira | HU | Título en Jira | Puntos | Responsable |
|---|---|---|---|---:|---|
| GEST-11 | HU-01 | Visualizar el estado y los controles de la cámara | 3 | Mariana (`MY`) |
| GEST-12 | HU-02 | Autorizar acceso a la cámara | 2 | Mariana (`MY`) |
| GEST-14 | HU-04 | Iniciar captura y visualizar la cámara | 5 | María José (`NO`) |
| GEST-15 | HU-05 | Detener captura y proteger las imágenes | 2 | María José (`NO`) |
| GEST-17 | HU-07 | Detectar y reconocer gestos del catálogo (21 landmarks + 8 gestos) | 16 | María José (`NO`) |
| GEST-18 | HU-08 | Identificar gestos no reconocidos (umbral < 0,80 y estabilidad) | 5 | Mariana (`MY`) |
| GEST-19 | HU-09 | Evitar activaciones repetidas de un gesto (debounce 1000 ms) | 5 | Mariana (`MY`) |
| GEST-20 | HU-10 | Seleccionar el modo de interpretación | 3 | Mariana (`MY`) |
| GEST-23 | HU-13 | Generar texto mediante gestos (Modo Texto y buffer) | 8 | Mariana (`MY`) |
| GEST-26 | HU-16 | Exportar el texto a un archivo TXT (UTF-8) | 3 | Mariana (`MY`) |
| GEST-28 | HU-18 | Configurar y conservar equivalencias de gestos (JSON atómico) | 5 | María José (`NO`) |
| **Total** |  | **11 tarjetas** | **57** | **28 / 29** |

### 4.2. Historias fuera del Sprint 1: 10 tarjetas / 39 puntos

| Clave Jira | HU | Título en Jira | Puntos |
|---|---|---|---:|
| GEST-13 | HU-03 | Consultar y seleccionar cámara disponible | 3 |
| GEST-16 | HU-06 | Recibir avisos ante fallos de cámara | 5 |
| GEST-21 | HU-11 | Navegar por Gestify mediante gestos | 5 |
| GEST-22 | HU-12 | Ejecutar acciones internas mediante gestos | 5 |
| GEST-24 | HU-14 | Copiar el texto generado | 3 |
| GEST-25 | HU-15 | Limpiar el texto generado | 2 |
| GEST-27 | HU-17 | Consultar el catálogo y los detalles de los gestos | 3 |
| GEST-29 | HU-19 | Restablecer las equivalencias predeterminadas | 3 |
| GEST-30 | HU-20 | Consultar instrucciones de uso | 5 |
| GEST-31 | HU-21 | Utilizar una interfaz accesible | 5 |
| **Total** |  | **10 tarjetas** | **39** |

### 4.3. Verificación de cifras

- Product Backlog: **21 HUs**. La guía oficial reporta **99 puntos**.
- Sprint 1: **11 tarjetas / 57 Story Points**.
- Historias restantes: **10 tarjetas / 39 puntos**.
- La suma 57 + 39 = **96**, no 99. Antes de cerrar, revisen la suma real en Jira:
  - Si el tablero suma **96**, reporten 96 en Jira, README, resumen y video.
  - Si el tablero suma **99**, ajusten 3 puntos en las historias restantes o expliquen la diferencia (por ejemplo, la navegación de HU-11 integrada en el flujo de modos).
  - No dejen dos cifras distintas en los entregables.
- Cobertura mínima: 11 de 21 HUs = **52,4 %**, superior al 30 % exigido.

---

## 5. Campos obligatorios en cada Historia de Usuario

| Campo | Qué escribir |
|---|---|
| **Summary** | `[GEST-XX] Título corto` |
| **Descripción** | “Como [rol], quiero [funcionalidad], para [beneficio]”, contexto técnico y alcance. |
| **Épica** | La épica real del tablero (Gestión de cámara, Reconocimiento, etc.). |
| **Prioridad** | Alta, Media o Baja. |
| **Story Points** | Los de la tabla del Sprint Backlog. |
| **Responsable** | `NO` o `MY` según el reparto oficial. |
| **Sprint** | Sprint 1 — Incremento funcional. |
| **Estado** | Por hacer, En curso o Listo. |
| **Due date** | Fecha límite de la historia. |
| **Labels** | `sprint-1`, `vision`, `gui`, `persistencia`, `pruebas`, `global`. |
| **Components** | Captura, Detección, Clasificación, Interpretación, Persistencia, GUI, Pruebas. |
| **Criterios de aceptación** | Verificables, tomados del Documento Maestro. |
| **Dependencias** | Tarjetas o subtareas previas. |
| **Subtareas** | Con responsable, horas y fecha. |
| **Anexos** | Capturas, logs, archivos de evidencia. |
| **Vínculos** | Commits, PRs, video y documentos. |
| **Comentarios** | Inicio, avances, bloqueos y cierre. |

### Plantilla de descripción

```text
Como [rol], quiero [funcionalidad], para [beneficio].

Contexto técnico:
- Módulo: [cámara / hand tracker / clasificador / debounce / intérprete / storage / GUI]
- Requisito(s): REQ-F-XXX, RNF-XXX
- Archivos principales: src/...

Criterios de aceptación:
1. ...
2. ...

Dependencias:
- ...

Definition of Done:
- Código integrado en main.
- pytest -v en verde.
- Evidencia adjunta en la tarjeta.
- Documentación actualizada.
```

---

## 6. Evidencias por Historia de Usuario

Las capturas deben mostrar la ventana completa de Gestify, el gesto realizado, la confianza, el FPS y el resultado concreto. No sirven solo capturas de código.

### 6.1. GEST-11 y GEST-12 · Estado, controles y autorización de cámara

- **Puntos:** 3 + 2 = 5 · **Responsable:** Mariana (`MY`)
- **Alcance:** badges de estado de cámara (verde/amarillo/rojo), botones iniciar/pausar, validación de permisos y disponibilidad de la webcam al iniciar.
- **Subtareas:** GEST-11-1 y GEST-12-1 (horas incluidas en GEST-14-2).

**Sube Mariana:**
- Capturas de la interfaz con los badges de estado y los botones activos/pausados.
- Captura del mensaje de error o permiso denegado.
- Enlaces a commits de `src/main.py` y `src/camera.py`.
- Comentario de cierre con los casos probados.

**Sube María José:**
- Comentario de validación verificando la sincronización entre `CameraWorker` y la GUI.

**Archivos mínimos:** `GEST-11_estados_camara.png`, `GEST-12_permisos_camara.png`, commits/PR.

---

### 6.2. GEST-14 · Iniciar captura y visualizar la cámara

- **Puntos:** 5 · **Responsable:** María José (`NO`)
- **Historia:** Como operador, quiero iniciar la captura y ver la vista previa para encuadrar mi mano.
- **Criterio:** Video 640×480 renderizado en la GUI a ≥ 12 FPS sostenidos.

| Subtarea | Descripción | Responsable | Horas |
|---|---|---|---:|
| GEST-14-1 | Implementar `CameraWorker` con OpenCV en `src/camera.py`. | María José | 4 |
| GEST-14-2 | Renderizar frames en el panel de video de `src/main.py`. | Mariana | 3 |

**Sube María José:**
- Captura del worker capturando a 640×480 y log con FPS ≥ 12.
- Enlace al commit de `src/camera.py`.

**Sube Mariana:**
- Captura de la GUI con vista previa fluida.
- Comentario verificando que la UI no se congela.
- Enlace al commit de `src/main.py`.

**Archivos mínimos:** `GEST-14_preview_640x480.png`, `GEST-14_fps.txt`, commit/PR.

---

### 6.3. GEST-15 · Detener captura y proteger las imágenes

- **Puntos:** 2 · **Responsable:** María José (`NO`)
- **Historia:** Como sistema, quiero detener la captura, liberar la cámara y no guardar frames en disco.
- **Criterio:** `release()` y cierre de hilos en < 500 ms, sin procesos residuales ni archivos de imagen.

| Subtarea | Descripción | Responsable | Horas |
|---|---|---|---:|
| GEST-15-1 | Implementar `stop_capture()`, `release()` y procesamiento solo en RAM. | María José | 2 |

**Sube María José:**
- Captura tras pulsar **Pausar cámara** con el badge amarillo **PAUSADA**.
- Captura del Administrador de tareas sin un proceso `python` reteniendo la webcam.
- Log del tiempo de cierre (< 500 ms).
- Enlace al commit.

**Sube Mariana:**
- Comentario verificando que la UI responde y el botón cambia a **Reanudar cámara**.

**Archivos mínimos:** `GEST-15_release.png`, `GEST-15_tiempo.txt`, commit/PR.

---

### 6.4. GEST-17 · Detectar y reconocer gestos del catálogo

- **Puntos:** 16 · **Responsable:** María José (`NO`)
- **Historia:** Como sistema, quiero extraer los 21 landmarks 3D y clasificar los 8 gestos estáticos.
- **Criterio:** MediaPipe (`HandLandmarker`), esqueleto sobre la vista previa y clasificación geométrica normalizada con confianza ≥ 0,80.

| Subtarea | Descripción | Responsable | Horas |
|---|---|---|---:|
| GEST-17-1 | Integrar MediaPipe y dibujar el esqueleto de 21 landmarks en `src/hand_tracker.py`. | María José | 7 |
| GEST-17-2 | Clasificador geométrico de 8 gestos en `src/classifier.py` y pruebas en `tests/test_classifier.py`. | María José | 11 |

> Ajuste opcional: GEST-17-2 a 9 h para que el total del sprint sea 56 h y el reparto de horas quede 28/28.

**Sube María José:**
- Captura del esqueleto verde de 21 puntos sobre la mano.
- Mosaico o capturas de los 8 gestos reconocidos con confianza ≥ 80 %.
- Log de `pytest tests/test_classifier.py -v` en verde.
- Enlaces a commits de `src/hand_tracker.py`, `src/classifier.py` y las pruebas.

**Sube Mariana:**
- Prueba independiente de al menos 3 gestos (Mano Abierta, Victoria y OK).
- Captura de la GUI y comentario con los resultados.

**Archivos mínimos:** `GEST-17_landmarks_21.png`, `GEST-17_8_gestos.png`, `GEST-17_pytest.txt`, commits/PR.

---

### 6.5. GEST-18 · Identificar gestos no reconocidos

- **Puntos:** 5 · **Responsable:** Mariana (`MY`)
- **Historia:** Como sistema, quiero descartar confianza < 0,80 y exigir 3 fotogramas estables.
- **Criterio:** Detecciones < 0,80 → “No identificado”; transiciones < 100 ms no disparan acciones.

| Subtarea | Descripción | Responsable | Horas |
|---|---|---|---:|
| GEST-18-1 | Implementar umbral de confianza y filtro de estabilidad de 3 frames. | Mariana | 4 |

**Sube Mariana:**
- Captura de la GUI con “No identificado” y confianza < 80 %.
- Captura de la barra de estabilidad antes de completar los 3 frames.
- Log de `pytest` y enlace al commit.

**Sube María José:**
- Comentario de revisión y prueba con un gesto ambiguo.

**Archivos mínimos:** `GEST-18_umbral.png`, `GEST-18_estabilidad.png`, `GEST-18_pytest.txt`.

---

### 6.6. GEST-19 · Evitar activaciones repetidas / Debounce

- **Puntos:** 5 · **Responsable:** Mariana (`MY`)
- **Historia:** Como sistema, quiero aplicar un debounce de 1000 ms tras cada gesto válido.
- **Criterio:** Mantener un gesto 5 s dispara una única ejecución por ciclo de cooldown.

| Subtarea | Descripción | Responsable | Horas |
|---|---|---|---:|
| GEST-19-1 | Implementar `DebounceFilter` y pruebas en `tests/test_debounce.py`. | Mariana | 5 |

**Sube Mariana:**
- GIF o video manteniendo un gesto 5 s con una sola ejecución por ciclo.
- Log de `pytest tests/test_debounce.py -v` en verde.
- Enlace al commit de `src/debounce.py` y las pruebas.

**Sube María José:**
- Comentario de revisión y prueba de transición entre dos gestos sin disparo accidental.

**Archivos mínimos:** `GEST-19_debounce_5s.gif`, `GEST-19_pytest.txt`, commit/PR.

---

### 6.7. GEST-20 y GEST-23 · Modo de interpretación y generación de texto

- **Puntos:** 3 + 8 = 11 · **Responsable:** Mariana (`MY`)
- **Historia:** Como usuario en Modo Texto, quiero seleccionar el modo y que los gestos inserten caracteres o palabras en un editor con latencia ≤ 1,5 s.
- **Criterio:** Selector de los 4 modos, inserción en el cursor y cola thread-safe entre worker y UI.

| Subtarea | Descripción | Responsable | Horas |
|---|---|---|---:|
| GEST-20-1 | Selector de modo activo y enrutamiento en `src/interpreter.py`. | Mariana | 3 |
| GEST-23-1 | Motor de traducción, editor interactivo y cola `queue.Queue`. | Mariana | 8 |
| GEST-23-2 | Integración y verificación de la cola thread-safe (incluida en GEST-23-1). | Mariana | — |

**Sube Mariana:**
- Captura del editor con la frase `Hola mundo. Gestify!` escrita mediante gestos.
- Captura del selector de modos (texto, comandos, acciones, global).
- GIF de la secuencia.
- Log de `pytest tests/test_interpreter.py -v` en verde.
- Enlaces a commits de `src/interpreter.py` y `src/main.py`.

**Sube María José:**
- Comentario verificando inserción en el cursor, latencia ≤ 1,5 s y cambio de modo.

**Archivos mínimos:** `GEST-20_modos.png`, `GEST-23_texto.png`, `GEST-23_demo.gif`, `GEST-23_pytest.txt`.

---

### 6.8. GEST-26 · Exportar el texto a un archivo TXT UTF-8

- **Puntos:** 3 · **Responsable:** Mariana (`MY`)
- **Historia:** Como usuario, quiero exportar el texto a un `.txt` en UTF-8 para conservar mis redacciones.
- **Criterio:** El diálogo guarda un `.txt` preservando tildes, ñ y saltos de línea.

| Subtarea | Descripción | Responsable | Horas |
|---|---|---|---:|
| GEST-26-1 | Exportación UTF-8 en `src/storage.py` y diálogo en `src/main.py`. | Mariana | 3 |

**Sube Mariana:**
- Captura del diálogo de guardado y del archivo abierto en Notepad con tildes, ñ y saltos de línea.
- Log de `pytest tests/test_storage.py -v`.
- Enlace al commit.

**Sube María José:**
- Comentario verificando la apertura correcta y la codificación UTF-8.

**Archivos mínimos:** `GEST-26_export_utf8.png`, `GEST-26_archivo.txt`, `GEST-26_pytest.txt`.

---

### 6.9. GEST-28 · Configurar y conservar equivalencias / JSON atómico

- **Puntos:** 5 · **Responsable:** María José (`NO`)
- **Historia:** Como sistema, quiero leer y guardar atómicamente la configuración en `config/gestures_config.json`.
- **Criterio:** Carga al iniciar; ante corrupción o ausencia regenera valores por defecto y conserva cambios entre reinicios.

| Subtarea | Descripción | Responsable | Horas |
|---|---|---|---:|
| GEST-28-1 | Esquema JSON y escritura atómica (`tempfile` + `os.replace`) en `src/storage.py`. | María José | 4 |
| GEST-28-2a | Pruebas de integración end-to-end y recarga en UI. | Mariana | 2 |
| GEST-28-2b | Documentación final, README y evidencias de persistencia. | María José | 2 |

**Sube María José:**
- Captura de `config/gestures_config.json` con los 8 gestos y sus 4 modos.
- Log de `pytest tests/test_storage.py -v` con escritura atómica, corrupción y respaldo.
- Captura de la app tras reiniciar, conservando una equivalencia modificada.
- Enlace al commit de `src/storage.py`.

**Sube Mariana:**
- Captura de la app recargando la configuración desde el archivo.
- Comentario con el resultado de la prueba end-to-end.

**Archivos mínimos:** `GEST-28_json.png`, `GEST-28_pytest.txt`, `GEST-28_recarga.png`, commits/PR.

---

## 7. Estándares de evidencia

### 7.1. Capturas

Deben mostrar la ventana completa, el gesto, la confianza, el FPS y el resultado. Nombrar así:

```text
GEST-11_estados_camara.png
GEST-14_preview_640x480.png
GEST-15_release.png
GEST-17_landmarks_21.png
GEST-17_8_gestos.png
GEST-18_umbral.png
GEST-19_debounce_5s.gif
GEST-20_modos.png
GEST-23_texto.png
GEST-26_export_utf8.png
GEST-28_json.png
```

### 7.2. Logs

Adjuntar la salida completa de `pytest -v` en un `.txt`:

```text
$ pytest -v
...
68 passed in 0.48s
```

Guardar como `GEST-XX_pytest.txt`.

### 7.3. Commits y PRs

- Incluir la clave real de Jira en la primera línea.
- Enlazar cada PR a su tarjeta.
- No usar mensajes genéricos.

Ejemplos:

```text
feat(GEST-14): implementar CameraWorker y vista previa 640x480
feat(GEST-15): liberar camara y proteger frames en memoria
feat(GEST-17): integrar 21 landmarks y clasificador de 8 gestos
test(GEST-17): agregar pruebas del clasificador y umbral 0.80
feat(GEST-19): implementar debounce de 1000 ms y rearmado
feat(GEST-20): agregar selector de modos de interpretacion
feat(GEST-23): implementar Modo Texto y buffer interactivo
feat(GEST-26): exportar buffer a TXT UTF-8
feat(GEST-28): agregar persistencia atomica y recuperacion de JSON
```

---

## 8. Comentarios y Definition of Done

### 8.1. Plantillas de comentarios

**Inicio:**

```text
Inicio de GEST-XX.
Responsable: [NO / MY]
Rama: feature/GEST-XX-descripcion
Estimación: [horas]
Criterios de aceptación: [resumen]
Dependencias: [si aplica]
```

**Avance:**

```text
Avance GEST-XX:
- Hecho: ...
- En curso: ...
- Evidencia: [enlace/adjunto]
- Bloqueo: [ninguno / descripción]
- Próximo paso: ...
```

**Cierre:**

```text
Done GEST-XX.
Criterios verificados:
1. ...
2. ...
Evidencias:
- Captura: ...
- Log pytest: ...
- Commit: ...
- PR: ...
Pruebas: pytest -v (X passed).
Horas reales: ...
```

### 8.2. Definition of Done

1. Implementación completa, PEP 8 y fusionada en `main`.
2. Commit y PR revisado, aprobado y fusionado.
3. Criterios de aceptación verificados.
4. `pytest -v` sin fallos y prueba manual en la GUI.
5. Funcionalidad demostrable en vivo.
6. README actualizado y capturas/logs adjuntos.
7. Tarjeta en Done con horas reales registradas.

---

## 9. GitHub: ramas, commits y PRs

### 9.1. Estado actual

Repositorio: https://github.com/MariaJose715/Gestify_M-M

El repositorio tiene el proyecto completo y un commit inicial. Para cumplir el mínimo de **3 commits significativos por integrante**, ambas deben agregar commits propios con las claves reales de Jira.

### 9.2. Acceso de Mariana

María José debe agregar a Mariana como colaboradora en GitHub (Settings → Collaborators) o Mariana debe hacer fork y abrir PRs. La opción de colaboradora es más sencilla.

### 9.3. Ramas sugeridas

```text
feature/GEST-11-estado-camara
feature/GEST-12-permisos-camara
feature/GEST-14-captura-preview
feature/GEST-15-release-camara
feature/GEST-17-landmarks-clasificador
feature/GEST-18-umbral-estabilidad
feature/GEST-19-debounce
feature/GEST-20-modos
feature/GEST-23-modo-texto
feature/GEST-26-export-txt
feature/GEST-28-json-atomico
```

### 9.4. Plan mínimo de commits

| Persona | Commits sugeridos | Archivos |
|---|---|---|
| María José | `feat(GEST-14): ...` | `src/camera.py`, `src/main.py` |
| María José | `feat(GEST-15): ...` | `src/camera.py` |
| María José | `feat(GEST-17): ...` + `test(GEST-17): ...` | `src/hand_tracker.py`, `src/classifier.py`, `tests/test_classifier.py` |
| María José | `feat(GEST-28): ...` + `test(GEST-28): ...` | `src/storage.py`, `tests/test_storage.py` |
| Mariana | `feat(GEST-11): ...` | `src/main.py` |
| Mariana | `feat(GEST-12): ...` | `src/camera.py`, `src/main.py` |
| Mariana | `feat(GEST-18): ...` | `src/classifier.py`, `src/debounce.py` |
| Mariana | `feat(GEST-19): ...` + `test(GEST-19): ...` | `src/debounce.py`, `tests/test_debounce.py` |
| Mariana | `feat(GEST-20): ...` + `feat(GEST-23): ...` | `src/interpreter.py`, `src/main.py` |
| Mariana | `feat(GEST-26): ...` | `src/storage.py`, `src/main.py` |
| Mariana | `docs(GEST-28): ...` | `README.md`, `docs/Resumen_Cierre_Sprint1.md` |

### 9.5. Comandos para Mariana

```powershell
git clone https://github.com/MariaJose715/Gestify_M-M.git
cd Gestify_M-M
git config user.name "Mariana Zuluaga Yepes"
git config user.email "correo-de-mariana@unal.edu.co"
git checkout -b feature/GEST-19-debounce
# hacer cambios
git add .
git commit -m "feat(GEST-19): implementar debounce de 1000 ms y rearmado"
git push -u origin feature/GEST-19-debounce
```

Luego abre el Pull Request en GitHub y lo enlaza en Jira.

### 9.6. Plantilla de Pull Request

```text
## Qué cambia
...

## Jira
GEST-XX

## Cómo probar
1. ...
2. ...

## Evidencias
- Captura: ...
- pytest: ...

## Checklist
- [ ] Código probado
- [ ] pytest -v sin fallos
- [ ] README actualizado
- [ ] Sin .venv, __pycache__ ni .pytest_cache
```

---

## 10. Video y cierre

### 10.1. Video (máximo 12 minutos)

| Bloque | Duración | Participa | Contenido |
|---|---:|---|---|
| 1 | 2,0 min | María José | Proyecto, problema, alcance y Sprint Goal. |
| 2 | 2,5 min | Mariana | Jira: sprint, 11 tarjetas, responsables, subtareas y evidencias. |
| 3 | 4,5 min | Ambas | Demostración: cámara, landmarks, 8 gestos, umbral, debounce, texto y exportación. |
| 4 | 1,5 min | Mariana | Resultados: comprometido vs. terminado, burndown. |
| 5 | 1,5 min | María José | Dificultades, aprendizajes y mejoras. |

Subir el enlace del video a Jira y al README.

### 10.2. Cierre

- Captura final del tablero con las 11 tarjetas en Listo.
- Captura del burndown.
- Comentario de retrospectiva.
- `docs/Resumen_Cierre_Sprint1.md` diligenciado.
- Verificar que Jira, README, resumen y video usen las mismas cifras.

---

## 11. Consistencia numérica

| Tema | Cifra oficial | Acción |
|---|---|---|
| Product Backlog | 21 HUs / 99 pts (según guía) | Verificar la suma real en Jira; 57 + 39 = 96. Si el tablero da 96, usar 96; si da 99, ajustar 3 pts y explicar. |
| Sprint Backlog | 11 tarjetas / 57 pts | Usar esta cifra en Jira, README y video. |
| Reparto | María José 28 pts / Mariana 29 pts | Mantener exactamente 28/29. |
| GEST-17 | 16 pts | No usar 13 pts. |
| GEST-20 | 3 pts | No usar 5 pts. |
| Horas | 58 h (María José 30 / Mariana 28) | Opcional: 56 h bajando GEST-17-2 a 9 h → 28/28. |
| Subtareas | 16 | GEST-11-1, GEST-12-1 y GEST-23-2 no llevan hora separada. |
| Pruebas | 68 passed | Adjuntar el log de `pytest -v`. |
| Commits | Mínimo 3 por integrante | Agregar commits de Mariana; el commit inicial es de María José. |

---

## 12. Checklists por persona

### 12.1. María José (`NO`)

- [ ] Crear el Sprint 1 con nombre, objetivo, fechas y duración.
- [ ] Configurar el tablero y el enlace del repositorio.
- [ ] Verificar acceso de Mariana y del docente.
- [ ] Completar GEST-14, GEST-15, GEST-17 y GEST-28.
- [ ] Crear GEST-14-1, GEST-15-1, GEST-17-1, GEST-17-2, GEST-28-1 y GEST-28-2b.
- [ ] Adjuntar capturas de preview, release, 21 landmarks, 8 gestos, JSON y recarga.
- [ ] Adjuntar logs de `test_classifier.py` y `test_storage.py`.
- [ ] Subir al menos 3 commits con claves GEST-14, GEST-15, GEST-17 y GEST-28.
- [ ] Enlazar PRs y mover las tarjetas a Listo.
- [ ] Participar en los bloques 1, 3 y 5 del video.
- [ ] Firmar el resumen de cierre.

### 12.2. Mariana (`MY`)

- [ ] Revisar la configuración del sprint y el Product Backlog de 21 HUs.
- [ ] Completar GEST-11, GEST-12, GEST-18, GEST-19, GEST-20, GEST-23 y GEST-26.
- [ ] Crear GEST-11-1, GEST-12-1, GEST-14-2, GEST-18-1, GEST-19-1, GEST-20-1, GEST-23-1, GEST-23-2, GEST-26-1 y GEST-28-2a.
- [ ] Adjuntar capturas de estados de cámara, permisos, umbral, estabilidad, debounce, modos, texto y exportación.
- [ ] Adjuntar logs de `test_debounce.py`, `test_interpreter.py` y `test_storage.py`.
- [ ] Subir al menos 3 commits con claves GEST-11, GEST-12, GEST-18, GEST-19, GEST-20, GEST-23 y GEST-26.
- [ ] Enlazar PRs y mover las tarjetas a Listo.
- [ ] Participar en los bloques 2, 3 y 4 del video.
- [ ] Redactar el resumen de cierre y subir el video a Jira.

### 12.3. Compartido

- [ ] Las 11 tarjetas del Sprint 1 en Listo.
- [ ] Captura final del tablero y burndown.
- [ ] Enlace del video en Jira y README.
- [ ] `docs/Resumen_Cierre_Sprint1.md` diligenciado.
- [ ] Comentario de retrospectiva.
- [ ] Cifras consistentes en Jira, README, resumen y video.

---

## 13. Checklist final

### Jira

- [ ] Proyecto `GEST` con las 21 HUs en el Product Backlog.
- [ ] Sprint 1 con 11 tarjetas, 57 puntos, fechas y Sprint Goal.
- [ ] Reparto 28/29 y subtareas con horas.
- [ ] Evidencias, commits y PRs en cada tarjeta.
- [ ] Comentarios de inicio, avance y cierre.
- [ ] 11 tarjetas en Listo.
- [ ] Burndown y retrospectiva.
- [ ] Docente con acceso.

### GitHub

- [ ] Repositorio público con README, `src/`, `tests/`, `config/` y `assets/`.
- [ ] `.gitignore` excluye `.venv`, `__pycache__` y `.pytest_cache`.
- [ ] Al menos 3 commits por integrante con claves reales.
- [ ] Ramas `feature/GEST-XX` y PRs fusionados.
- [ ] `pytest -v` en verde.
- [ ] Enlace del repositorio en Jira.

### Video y documentación

- [ ] Video máximo 12 min, con ambas integrantes.
- [ ] Jira, demo, resultados y conclusiones.
- [ ] Enlace del video en Jira y README.
- [ ] Resumen de cierre diligenciado.
- [ ] Cifras consistentes.
