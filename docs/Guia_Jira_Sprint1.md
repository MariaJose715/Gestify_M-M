# Guía de Jira y evidencias — Sprint 1 Gestify

**Proyecto:** Gestify — Sistema de Reconocimiento e Interpretación de Gestos  
**Repositorio:** https://github.com/MariaJose715/Gestify_M-M  
**Equipo:** María José Cuadros Ortega y Mariana Zuluaga Yepes  
**Sprint:** Sprint 1 — Incremento funcional  
**Duración:** 2 semanas / 10 días hábiles  
**Fecha de inicio:** ______________________  
**Fecha de fin:** ______________________  

**Objetivo del sprint:**  
Entregar un incremento funcional y demostrable de Gestify capaz de capturar video local en tiempo real, detectar los 21 landmarks de la mano y clasificar los 8 gestos estáticos con umbral de confianza ≥ 0,80, traducirlos a texto en pantalla con control de enfriamiento (debounce) y persistir tanto la configuración en JSON como el texto exportado en formato UTF-8.

> Esta guía indica qué debe completar, adjuntar, vincular y comentar cada integrante en Jira. No basta con subir código: cada historia debe tener evidencia verificable de funcionamiento, pruebas y trazabilidad con GitHub.

---

## 1. Regla general

Cada Historia de Usuario debe cumplir este ciclo:

1. **To Do:** todos los campos completos antes de empezar.
2. **In Progress:** comentario de inicio, rama de trabajo y responsable.
3. **Avances:** comentarios periódicos con evidencias y bloqueos.
4. **Done:** solo cuando se cumpla el Definition of Done y estén adjuntas las evidencias.

Cada persona debe subir **su propia evidencia** de las historias en las que participa. En las historias compartidas, ambas dejan comentario y evidencia de su parte.

---

## 2. Resumen: qué sube cada una

| Rubro | María José | Mariana |
|---|---|---|
| **Configuración del sprint** | Crea el sprint, el Sprint Goal, las fechas, el tablero y el enlace al repositorio. Agrega a Mariana como colaboradora y al docente como miembro del proyecto. | Revisa y completa la configuración. Verifica que el Product Backlog y el Sprint Backlog estén completos. |
| **Historias asignadas** | GEST-03, GEST-04, GEST-05, GEST-20 | GEST-01, GEST-06, GEST-07, GEST-08, GEST-10, GEST-15 |
| **Subtareas asignadas** | GEST-01-1, GEST-03-1, GEST-04-1, GEST-04-2, GEST-05-1, GEST-05-2, GEST-20-1, GEST-20-2b | GEST-01-2, GEST-06-1, GEST-07-1, GEST-08-1, GEST-08-2, GEST-10-1, GEST-10-2, GEST-15-1, GEST-20-2a |
| **Evidencias principales** | Vista previa y FPS, 21 landmarks, clasificación de los 8 gestos, JSON atómico, logs de `test_classifier.py` y `test_storage.py`. | Umbral y estabilidad, badge de gesto/confianza, debounce, Modo Texto, exportación UTF-8, logs de `test_debounce.py`, `test_interpreter.py` y `test_storage.py`. |
| **GitHub** | Commits de cámara, hand tracker, clasificador y persistencia. PRs correspondientes. | Commits de GUI, debounce, intérprete y exportación. PRs correspondientes. |
| **Video** | Bloques 1, 3 y 5. | Bloques 2, 3 y 4. |
| **Cierre** | Revisa y firma el resumen. Sube evidencia de persistencia y recuperación. | Redacta y sube el resumen de cierre. Sube evidencia de pruebas y video. |

> **Reparto recomendado:** para que los puntos sumen 28/29 como indica el Documento Maestro, GEST-01 se asigna a Mariana y María José conserva GEST-03, GEST-04, GEST-05 y GEST-20. Si en Jira ya quedó GEST-01 con María José, no es necesario moverla: en ese caso el reparto real es 33/24 y deben corregir esa cifra en el resumen de cierre. Ver sección 12.

---

## 3. Configuración del proyecto y del sprint

### 3.1. Proyecto Jira

| Elemento | Valor |
|---|---|
| Clave del proyecto | `GEST` (o la clave real que ya esté creada) |
| Nombre | Gestify |
| Tipo | Software / Scrum |
| Descripción | Sistema de escritorio para reconocimiento e interpretación de 8 gestos estáticos de la mano, 100 % local. |
| Enlace GitHub | https://github.com/MariaJose715/Gestify_M-M |
| Docente | Agregarlo como miembro del proyecto con acceso de lectura o administración. |
| Colaboradora | Agregar a Mariana Zuluaga Yepes al proyecto Jira y al repositorio GitHub. |

### 3.2. Sprint

| Campo | Valor |
|---|---|
| Nombre | Sprint 1 — Incremento funcional |
| Sprint Goal | El objetivo del sprint de la sección superior. |
| Fecha de inicio | ______________________ |
| Fecha de fin | ______________________ |
| Duración | 10 días hábiles |
| Historias comprometidas | 10 tarjetas / 57 puntos |
| Historias del backlog cubiertas | 11 HUs (GEST-10 agrupa HU-10 y HU-11) |

### 3.3. Tablero

Columnas mínimas:

- **To Do**
- **In Progress**
- **Done**

Si necesitan una columna **Blocked**, úsenla, pero no dejen tarjetas bloqueadas sin comentario explicando el impedimento.

### 3.4. Etiquetas y componentes sugeridos

- Etiquetas: `sprint-1`, `vision`, `gui`, `persistencia`, `pruebas`, `global`.
- Componentes: `Captura`, `Detección`, `Clasificación`, `Interpretación`, `Persistencia`, `GUI`, `Pruebas`.

### 3.5. Nota sobre autenticación

El enunciado pide incluir registro o inicio de sesión “cuando corresponda”. Gestify es una aplicación local monousuario sin backend ni servidores de autenticación. Dejen esta justificación en la descripción del proyecto y en el README:

> “No aplica registro/inicio de sesión: aplicación de escritorio monousuario, 100 % local y sin backend remoto. La personalización se persiste en `config/gestures_config.json`.”

---

## 4. Product Backlog y Sprint Backlog

### 4.1. Product Backlog

El Product Backlog debe contener las **21 HUs** del Documento Maestro, no solo las 10 del sprint. La suma real de las 21 HUs es **99 puntos** (el Documento Maestro dice 95; corrijan esa cifra o ajusten una historia).

Las 10 tarjetas del Sprint 1 suman **57 puntos**, pero cubren **11 HUs y 60 puntos del backlog**, porque GEST-10 agrupa HU-10 (8 pts) y HU-11 (3 pts). Expliquen esta decisión en la descripción de GEST-10.

Las 10 HUs que quedan fuera del sprint deben permanecer en el Product Backlog, sin asignarlas al Sprint 1:

| Épica | HU | Historia | Puntos |
|---|---|---|---|
| E1 | HU-02 | Seleccionar fuente de cámara | 3 |
| E3 | HU-09 | Cambiar modo de operación | 5 |
| E3 | HU-12 | Navegación por comandos | 5 |
| E3 | HU-13 | Acciones internas | 5 |
| E4 | HU-14 | Copiar al portapapeles | 3 |
| E4 | HU-16 | Limpiar buffer de texto | 2 |
| E5 | HU-17 | Consultar catálogo | 3 |
| E5 | HU-18 | Editar equivalencias | 5 |
| E5 | HU-19 | Restaurar catálogo de fábrica | 3 |
| E6 | HU-21 | Navegación completa por teclado | 5 |
| **Total** |  | **10 HUs restantes** | **39** |

### 4.2. Sprint Backlog

| ID Jira | Título | Épica | Prioridad | Puntos | Responsable |
|---|---|---|---|---|---|
| GEST-01 | Vista previa de cámara en tiempo real | E1 | Alta | 5 | Mariana |
| GEST-03 | Liberación limpia de recursos de cámara | E1 | Alta | 2 | María José |
| GEST-04 | Extracción de 21 landmarks | E2 | Alta | 8 | María José |
| GEST-05 | Clasificación de 8 gestos estáticos | E2 | Alta | 13 | María José |
| GEST-06 | Umbral de confianza y estabilidad | E2 | Alta | 5 | Mariana |
| GEST-07 | Etiqueta de gesto y confianza en UI | E2 | Media | 3 | Mariana |
| GEST-08 | Control de enfriamiento (debounce) | E2 | Alta | 5 | Mariana |
| GEST-10 | Modo Texto y buffer interactivo | E3 | Alta | 8 | Mariana |
| GEST-15 | Exportación a `.txt` UTF-8 | E4 | Alta | 3 | Mariana |
| GEST-20 | Persistencia JSON atómica | E5 | Alta | 5 | María José |
| **Total** |  |  |  | **57** |  |

> Si se conserva el reparto original del Documento Maestro (GEST-01 con María José), el total por persona queda 33/24. La tabla anterior usa el reparto recomendado 28/29.

---

## 5. Campos obligatorios en cada Historia de Usuario

Antes de mover una tarjeta a **In Progress**, debe tener:

| Campo | Qué escribir |
|---|---|
| **Summary** | `[GEST-XX] Título corto` |
| **Descripción** | Historia en formato “Como [rol], quiero [funcionalidad], para [beneficio]”, contexto técnico y alcance. |
| **Épica** | E1, E2, E3, E4 o E5 según corresponda. |
| **Prioridad** | Alta, Media o Baja. |
| **Story Points** | 5, 2, 8, 13, 5, 3, 5, 8, 3 o 5 según la tabla. |
| **Responsable** | La persona asignada. |
| **Sprint** | Sprint 1 — Incremento funcional. |
| **Estado** | To Do, In Progress o Done. |
| **Due date** | Fecha límite de la historia. |
| **Labels** | `sprint-1` y la etiqueta del módulo. |
| **Components** | Captura, Detección, Clasificación, Interpretación, Persistencia, GUI o Pruebas. |
| **Criterios de aceptación** | Los del Documento Maestro, verificables. |
| **Dependencias** | Historias o subtareas previas. |
| **Subtareas** | Tareas técnicas con responsable, horas y fecha. |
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
- Pruebas ejecutadas.
- Evidencia adjunta.
- Documentación actualizada.
```

---

## 6. Evidencias por Historia de Usuario

Para cada historia se indican las subtareas, lo que sube María José y lo que sube Mariana. Las capturas deben mostrar la aplicación completa, el gesto realizado, la confianza, el FPS y el resultado; no solo fragmentos de código.

### GEST-01 · Vista previa de cámara en tiempo real

- **Historia:** Como operador, quiero ver la vista previa de la cámara para encuadrar mi mano correctamente.
- **Épica:** E1 · **Prioridad:** Alta · **Puntos:** 5 · **Responsable:** Mariana
- **Criterio:** Video 640×480 renderizado en la GUI a ≥ 12 FPS sostenidos.
- **Dependencias:** Ninguna.

| Subtarea | Descripción | Responsable | Horas |
|---|---|---|---|
| GEST-01-1 | Implementar `CameraWorker` con OpenCV en `src/camera.py`. | María José | 4 |
| GEST-01-2 | Renderizar frames BGR/RGB en el widget de la GUI. | Mariana | 3 |

**Sube María José:**
- Captura del worker en estado `Capturando` y log con FPS.
- Enlace al commit de `src/camera.py`.
- Comentario con la prueba manual: abrir cámara, verificar 640×480 y ≥ 12 FPS.
- Evidencia de que `stop()` libera la cámara (puede ser la misma de GEST-03).

**Sube Mariana:**
- Captura de la GUI mostrando la vista previa y el badge de FPS.
- Enlace al commit de `src/main.py` donde se integra el panel de video.
- Comentario de integración: “El frame se renderiza sin congelar la UI”.

**Evidencia mínima:** `GEST-01_preview.png`, `GEST-01_fps.txt`, commit/PR.

---

### GEST-03 · Liberación limpia de recursos de cámara

- **Historia:** Como sistema, quiero liberar los recursos de cámara al pausar o cerrar para no bloquear el hardware.
- **Épica:** E1 · **Prioridad:** Alta · **Puntos:** 2 · **Responsable:** María José
- **Criterio:** Llamada explícita a `release()` y cierre de hilos en < 500 ms, sin procesos residuales.
- **Dependencias:** GEST-01.

| Subtarea | Descripción | Responsable | Horas |
|---|---|---|---|
| GEST-03-1 | Implementar `stop_capture()`, `release()` y cierre limpio de hilos. | María José | 2 |

**Sube María José:**
- Captura o video corto del botón **Pausar cámara** y del badge amarillo **CÁMARA: PAUSADA**.
- Captura del Administrador de tareas sin un proceso `python` reteniendo la cámara.
- Log o comentario con el tiempo de cierre (< 500 ms).
- Enlace al commit de `src/camera.py`.

**Sube Mariana:**
- Captura de la GUI respondiendo después de pausar.
- Comentario verificando que la interfaz no se congela y que el botón cambia a **Reanudar cámara**.

**Evidencia mínima:** `GEST-03_release.png`, `GEST-03_tiempo.txt`, commit/PR.

---

### GEST-04 · Extracción de 21 landmarks

- **Historia:** Como sistema, quiero extraer los 21 landmarks 3D de la mano en cada fotograma para analizar la postura.
- **Épica:** E2 · **Prioridad:** Alta · **Puntos:** 8 · **Responsable:** María José
- **Criterio:** Detección con MediaPipe y dibujo del esqueleto sobre la vista previa.
- **Dependencias:** GEST-01.

| Subtarea | Descripción | Responsable | Horas |
|---|---|---|---|
| GEST-04-1 | Inicializar MediaPipe y extraer las 21 coordenadas en `src/hand_tracker.py`. | María José | 5 |
| GEST-04-2 | Dibujar nodos y conexiones del esqueleto sobre el frame. | María José | 2 |

**Sube María José:**
- Captura de la mano con el esqueleto verde de 21 puntos.
- Log o tabla con las 21 coordenadas `(x, y, z)` de un frame.
- Enlace al commit de `src/hand_tracker.py`.
- Comentario con la prueba: mano detectada, 21 landmarks y overlay correcto.

**Sube Mariana:**
- Captura del overlay dentro de la GUI.
- Comentario verificando que el esqueleto se actualiza en tiempo real y no bloquea la UI.

**Evidencia mínima:** `GEST-04_landmarks.png`, `GEST-04_coordenadas.txt`, commit/PR.

---

### GEST-05 · Clasificación de 8 gestos estáticos

- **Historia:** Como sistema, quiero clasificar 8 gestos estáticos predeterminados con precisión para interpretar órdenes.
- **Épica:** E2 · **Prioridad:** Alta · **Puntos:** 13 · **Responsable:** María José
- **Criterio:** Reconocimiento geométrico/vectorial de los 8 gestos en condiciones estándar de iluminación.
- **Dependencias:** GEST-04.

| Subtarea | Descripción | Responsable | Horas |
|---|---|---|---|
| GEST-05-1 | Desarrollar el clasificador geométrico en `src/classifier.py`. | María José | 8 |
| GEST-05-2 | Crear pruebas unitarias con vectores sintéticos en `tests/test_classifier.py`. | María José | 3 |

**Sube María José:**
- Captura o tabla con los 8 gestos reconocidos y su confianza (≥ 80 %).
- Log de `pytest tests/test_classifier.py -v` con todas las pruebas en verde.
- Enlace al commit de `src/classifier.py` y al commit de las pruebas.
- Comentario con la matriz de resultados o los gestos probados.

**Sube Mariana:**
- Prueba independiente de al menos 3 gestos (por ejemplo, Mano Abierta, Victoria y OK).
- Captura de la GUI mostrando el nombre y la confianza de esos gestos.
- Comentario con los resultados y cualquier ajuste solicitado.

**Evidencia mínima:** `GEST-05_8_gestos.png`, `GEST-05_pytest.txt`, commits/PR.

---

### GEST-06 · Umbral de confianza y estabilidad

- **Historia:** Como sistema, quiero descartar detecciones con confianza < 0,80 y exigir 3 fotogramas estables para evitar falsos positivos.
- **Épica:** E2 · **Prioridad:** Alta · **Puntos:** 5 · **Responsable:** Mariana
- **Criterio:** Detecciones < 0,80 se marcan “No identificado” y las transiciones < 100 ms no disparan acciones.
- **Dependencias:** GEST-05.

| Subtarea | Descripción | Responsable | Horas |
|---|---|---|---|
| GEST-06-1 | Implementar el validador de umbral y la ventana de 3 frames. | Mariana | 4 |

**Sube Mariana:**
- Captura de la GUI con “No identificado” y confianza < 80 %.
- Captura de la barra de estabilidad antes de completar los 3 frames.
- Log de `pytest` con las pruebas de umbral y estabilidad.
- Enlace al commit de `src/debounce.py` y/o `src/classifier.py`.

**Sube María José:**
- Comentario de revisión del código y prueba del umbral con un gesto ambiguo.
- Captura o log adicional si encuentra un caso límite.

**Evidencia mínima:** `GEST-06_umbral.png`, `GEST-06_estabilidad.png`, `GEST-06_pytest.txt`.

---

### GEST-07 · Etiqueta de gesto y confianza en la UI

- **Historia:** Como usuario, quiero ver en pantalla el nombre del gesto detectado y su porcentaje de confianza en tiempo real.
- **Épica:** E2 · **Prioridad:** Media · **Puntos:** 3 · **Responsable:** Mariana
- **Criterio:** Etiqueta dinámica actualizada en cada ciclo con gesto y porcentaje.
- **Dependencias:** GEST-06.

| Subtarea | Descripción | Responsable | Horas |
|---|---|---|---|
| GEST-07-1 | Diseñar e integrar el panel de estado: FPS, gesto y confianza. | Mariana | 3 |

**Sube Mariana:**
- Captura de la GUI con `Gesto: [Nombre]`, `Confianza: [%]` y FPS visibles.
- GIF o video corto mostrando la actualización en tiempo real.
- Enlace al commit de `src/main.py`.

**Sube María José:**
- Comentario verificando que el nombre y el porcentaje coinciden con la salida del clasificador.

**Evidencia mínima:** `GEST-07_badge.png`, `GEST-07_demo.gif`, commit/PR.

---

### GEST-08 · Control de enfriamiento (debounce)

- **Historia:** Como sistema, quiero aplicar un temporizador de enfriamiento de 1000 ms tras cada gesto válido para evitar repeticiones accidentales.
- **Épica:** E2 · **Prioridad:** Alta · **Puntos:** 5 · **Responsable:** Mariana
- **Criterio:** Mantener un gesto estático durante 5 s dispara la acción exactamente una vez por ciclo de cooldown.
- **Dependencias:** GEST-06.

| Subtarea | Descripción | Responsable | Horas |
|---|---|---|---|
| GEST-08-1 | Implementar `DebounceFilter` con estabilidad y cooldown. | Mariana | 3 |
| GEST-08-2 | Verificar con `tests/test_debounce.py` que no hay repeticiones. | Mariana | 2 |

**Sube Mariana:**
- Video o GIF manteniendo un gesto 5 s y mostrando una sola ejecución por ciclo.
- Log de `pytest tests/test_debounce.py -v` en verde.
- Enlace al commit de `src/debounce.py` y a las pruebas.

**Sube María José:**
- Comentario de revisión y prueba de cambio entre dos gestos sin repetición accidental.

**Evidencia mínima:** `GEST-08_debounce.gif`, `GEST-08_pytest.txt`, commit/PR.

---

### GEST-10 · Modo Texto y buffer interactivo

- **Historia:** Como usuario en Modo Texto, quiero que los gestos reconocidos inserten caracteres o palabras en un editor interactivo.
- **Épica:** E3 · **Prioridad:** Alta · **Puntos:** 8 · **Responsable:** Mariana
- **Criterio:** Cada gesto válido concatena su equivalencia en el área de texto con latencia total ≤ 1,5 s.
- **Dependencias:** GEST-08, GEST-20.

| Subtarea | Descripción | Responsable | Horas |
|---|---|---|---|
| GEST-10-1 | Desarrollar el motor de traducción y el editor de texto. | Mariana | 5 |
| GEST-10-2 | Integrar la cola thread-safe entre el worker y la UI. | Mariana | 3 |

**Sube Mariana:**
- Captura del editor con la frase `Hola mundo. Gestify!` escrita por gestos.
- GIF o video corto de la secuencia.
- Log de `pytest tests/test_interpreter.py -v` en verde.
- Enlace al commit de `src/interpreter.py` y `src/main.py`.

**Sube María José:**
- Comentario verificando la inserción en el cursor y la latencia.
- Captura adicional si prueba la frase completa.

**Evidencia mínima:** `GEST-10_texto.png`, `GEST-10_demo.gif`, `GEST-10_pytest.txt`.

---

### GEST-15 · Exportación a `.txt` UTF-8

- **Historia:** Como usuario, quiero exportar el contenido del área de texto a un archivo `.txt` local en UTF-8 para conservar mis redacciones.
- **Épica:** E4 · **Prioridad:** Alta · **Puntos:** 3 · **Responsable:** Mariana
- **Criterio:** El diálogo guarda un `.txt` preservando tildes, ñ y saltos de línea en UTF-8.
- **Dependencias:** GEST-10.

| Subtarea | Descripción | Responsable | Horas |
|---|---|---|---|
| GEST-15-1 | Implementar exportación UTF-8 y diálogo de guardado. | Mariana | 3 |

**Sube Mariana:**
- Captura del diálogo de guardado y del archivo abierto en Notepad con tildes, ñ y saltos de línea.
- Log de `pytest tests/test_storage.py -v` con la prueba de exportación.
- Enlace al commit de `src/storage.py` y `src/main.py`.

**Sube María José:**
- Comentario verificando que el archivo se abre correctamente y conserva los caracteres.

**Evidencia mínima:** `GEST-15_export.png`, `GEST-15_archivo.txt`, `GEST-15_pytest.txt`.

---

### GEST-20 · Persistencia JSON atómica

- **Historia:** Como sistema, quiero leer y guardar atómicamente la configuración de gestos y parámetros en `gestures_config.json`.
- **Épica:** E5 · **Prioridad:** Alta · **Puntos:** 5 · **Responsable:** María José
- **Criterio:** Al iniciar carga el JSON; ante corrupción o ausencia regenera valores seguros por defecto.
- **Dependencias:** Ninguna.

| Subtarea | Descripción | Responsable | Horas |
|---|---|---|---|
| GEST-20-1 | Definir el esquema JSON y la escritura atómica en `src/storage.py`. | María José | 4 |
| GEST-20-2a | Pruebas de integración end-to-end y verificación de recarga. | Mariana | 2 |
| GEST-20-2b | Documentación final, README y evidencias de persistencia. | María José | 2 |

**Sube María José:**
- Captura del `config/gestures_config.json` con los 8 gestos y los 4 modos.
- Log de `pytest tests/test_storage.py -v` con escritura atómica, corrupción y respaldo.
- Captura de la app después de reiniciar, conservando una equivalencia modificada.
- Enlace al commit de `src/storage.py`.

**Sube Mariana:**
- Captura de la app recargando la configuración desde el archivo.
- Log de la prueba de integración end-to-end.
- Comentario con el resultado de la prueba y enlace al commit/PR de la parte de integración.

**Evidencia mínima:** `GEST-20_json.png`, `GEST-20_pytest.txt`, `GEST-20_recarga.png`, commits/PR.

---

## 7. Checklist por persona

### 7.1. María José

- [ ] Crear el Sprint 1 con nombre, objetivo, fechas y duración.
- [ ] Configurar el tablero con To Do, In Progress y Done.
- [ ] Agregar el enlace del repositorio GitHub en la descripción del proyecto.
- [ ] Agregar a Mariana como colaboradora de Jira y GitHub.
- [ ] Verificar que el docente tenga acceso al proyecto Jira.
- [ ] Completar los campos de GEST-03, GEST-04, GEST-05 y GEST-20.
- [ ] Crear las subtareas GEST-01-1, GEST-03-1, GEST-04-1, GEST-04-2, GEST-05-1, GEST-05-2, GEST-20-1 y GEST-20-2b.
- [ ] Adjuntar capturas de vista previa, 21 landmarks, 8 gestos y JSON.
- [ ] Adjuntar logs de `test_classifier.py` y `test_storage.py`.
- [ ] Vincular commits y PRs de sus ramas.
- [ ] Comentar avances, bloqueos y cierre en cada tarjeta.
- [ ] Mover a Done solo cuando se cumpla el DoD.
- [ ] Participar en los bloques 1, 3 y 5 del video.
- [ ] Revisar y firmar el resumen de cierre.

### 7.2. Mariana

- [ ] Revisar la configuración del sprint y del tablero.
- [ ] Verificar que el Product Backlog tenga las 21 HUs.
- [ ] Completar los campos de GEST-01, GEST-06, GEST-07, GEST-08, GEST-10 y GEST-15.
- [ ] Crear las subtareas GEST-01-2, GEST-06-1, GEST-07-1, GEST-08-1, GEST-08-2, GEST-10-1, GEST-10-2, GEST-15-1 y GEST-20-2a.
- [ ] Adjuntar capturas de umbral, estabilidad, badge, debounce, texto y exportación.
- [ ] Adjuntar logs de `test_debounce.py`, `test_interpreter.py` y `test_storage.py`.
- [ ] Vincular commits y PRs de sus ramas.
- [ ] Comentar avances, bloqueos y cierre en cada tarjeta.
- [ ] Mover a Done solo cuando se cumpla el DoD.
- [ ] Participar en los bloques 2, 3 y 4 del video.
- [ ] Redactar y subir el resumen de cierre.
- [ ] Subir el enlace del video a Jira.

### 7.3. Compartido

- [ ] GEST-20-2: integración, README y evidencia de recarga.
- [ ] Captura final del tablero con las 10 tarjetas en Done.
- [ ] Captura del burndown de Jira.
- [ ] Enlace del video demostrativo.
- [ ] `docs/Resumen_Cierre_Sprint1.md` diligenciado.
- [ ] Comentario de retrospectiva en Jira.
- [ ] Verificar que las cifras de Jira, README, resumen y video coincidan.

---

## 8. Estándares de evidencia

### 8.1. Capturas de pantalla

Cada captura debe mostrar:

- La ventana completa de Gestify.
- El gesto o la acción realizada.
- El nombre del gesto y el porcentaje de confianza.
- El FPS y el estado de la cámara.
- El resultado concreto: texto insertado, archivo exportado, tarjeta de Jira, etc.

Nombrar los archivos así:

```text
GEST-01_preview_640x480.png
GEST-04_landmarks_21.png
GEST-05_8_gestos.png
GEST-08_debounce_5s.gif
GEST-15_export_utf8.png
```

### 8.2. Logs de pruebas

Adjuntar el archivo de texto con la salida completa:

```text
$ pytest -v
...
68 passed in 0.48s
```

Guardar como `GEST-XX_pytest.txt`. Si la prueba es específica, incluir el comando y el resultado.

### 8.3. Commits y PRs

- Cada commit debe incluir el ID de Jira en la primera línea.
- Cada PR debe enlazar la tarjeta de Jira y describir qué se cambió y qué pruebas se ejecutaron.
- No usar mensajes genéricos como “cambios” o “arreglos”.

Ejemplos:

```text
feat(GEST-01): implementar CameraWorker y vista previa 640x480
feat(GEST-04): integrar MediaPipe y overlay de 21 landmarks
feat(GEST-05): implementar clasificador geométrico de 8 gestos
test(GEST-05): agregar pruebas del clasificador y umbral 0.80
feat(GEST-08): implementar debounce de 1000 ms y rearmado
feat(GEST-10): implementar Modo Texto y buffer interactivo
feat(GEST-15): exportar buffer a TXT UTF-8
feat(GEST-20): agregar persistencia atómica y recuperación de JSON
```

### 8.4. Videos y GIFs

- Para el debounce, un GIF de 10–20 s es suficiente.
- Para la demostración final, usar un enlace de YouTube o Google Drive; no adjuntar un video pesado a Jira.
- El video final debe durar máximo 12 minutos y participar ambas integrantes.

---

## 9. Comentarios y seguimiento en Jira

Cada tarjeta debe tener al menos estos comentarios:

### Inicio

```text
Inicio de GEST-XX.
Responsable: [nombre]
Rama: feature/GEST-XX-descripcion
Estimación: [horas]
Criterios de aceptación: [resumen]
Dependencias: [si aplica]
```

### Avance diario

```text
Avance GEST-XX:
- Hecho: ...
- En curso: ...
- Evidencia: [enlace o adjunto]
- Bloqueo: [ninguno / descripción]
- Próximo paso: ...
```

### Bloqueo

```text
Bloqueo GEST-XX:
- Descripción: ...
- Impacto: ...
- Acción tomada: ...
- Responsable de desbloquear: ...
```

### Cierre

```text
Done GEST-XX.
Criterios de aceptación verificados:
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

---

## 10. Definition of Done

Una historia solo pasa a **Done** si cumple las 7 condiciones:

1. **Implementación e integración completa:** código terminado, PEP 8 y fusionado en `main` sin romper lo anterior.
2. **Publicación en GitHub:** commit y PR revisado, aprobado y fusionado.
3. **Criterios de aceptación verificados:** todos los de la tarjeta.
4. **Pruebas automáticas y manuales:** `pytest -v` sin fallos y prueba manual en la GUI.
5. **Demostrabilidad en vivo:** se puede mostrar durante el video.
6. **Documentación y evidencias:** README actualizado y capturas/logs adjuntos en Jira.
7. **Estado y horas:** tarjeta en Done con las horas reales registradas.

---

## 11. GitHub: commits, ramas y PRs

### 11.1. Estado actual

El repositorio ya está publicado en:

**https://github.com/MariaJose715/Gestify_M-M**

Tiene un commit inicial con el proyecto completo. Para cumplir el requisito de **mínimo 3 commits significativos por integrante**, ambas deben agregar commits propios con mensajes que incluyan el ID de Jira.

### 11.2. Acceso de Mariana

Mariana necesita poder subir ramas. Dos opciones:

1. **Colaboradora:** María José la agrega en GitHub → Settings → Collaborators → Add people.
2. **Fork + PR:** Mariana hace fork, sube su rama a su fork y abre un Pull Request hacia `main`.

La opción de colaboradora es más sencilla para el trabajo en equipo.

### 11.3. Ramas

```text
feature/GEST-01-camera-preview
feature/GEST-04-landmarks
feature/GEST-05-classifier
feature/GEST-06-threshold-stability
feature/GEST-08-debounce
feature/GEST-10-text-mode
feature/GEST-15-export-txt
feature/GEST-20-json-storage
```

### 11.4. Plan mínimo de commits por persona

| Persona | Commits sugeridos | Archivos/evidencia |
|---|---|---|
| María José | `feat(GEST-01): ...` | `src/camera.py`, `src/main.py` (panel de video) |
| María José | `feat(GEST-04): ...` | `src/hand_tracker.py` |
| María José | `feat(GEST-05): ...` + `test(GEST-05): ...` | `src/classifier.py`, `tests/test_classifier.py` |
| María José | `feat(GEST-20): ...` + `test(GEST-20): ...` | `src/storage.py`, `tests/test_storage.py` |
| Mariana | `feat(GEST-06): ...` | `src/debounce.py`, `src/main.py` |
| Mariana | `feat(GEST-07): ...` | `src/main.py` |
| Mariana | `feat(GEST-08): ...` + `test(GEST-08): ...` | `src/debounce.py`, `tests/test_debounce.py` |
| Mariana | `feat(GEST-10): ...` + `test(GEST-10): ...` | `src/interpreter.py`, `tests/test_interpreter.py` |
| Mariana | `feat(GEST-15): ...` | `src/storage.py`, `src/main.py` |
| Mariana | `docs(GEST-20): ...` | `README.md`, `docs/Resumen_Cierre_Sprint1.md` |

> Si el código ya está en `main`, pueden hacer commits de documentación, pruebas adicionales, correcciones o evidencias. Lo importante es que sean cambios reales y significativos, no commits vacíos.

### 11.5. Comandos para Mariana

```powershell
git clone https://github.com/MariaJose715/Gestify_M-M.git
cd Gestify_M-M
git config user.name "Mariana Zuluaga Yepes"
git config user.email "correo-de-mariana@unal.edu.co"
git checkout -b feature/GEST-08-debounce
# hacer cambios
git add .
git commit -m "feat(GEST-08): implementar debounce de 1000 ms y rearmado"
git push -u origin feature/GEST-08-debounce
```

Luego abre el Pull Request en GitHub y lo enlaza en la tarjeta de Jira.

### 11.6. Plantilla de Pull Request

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
- [ ] Sin archivos temporales (.venv, __pycache__, .pytest_cache)
```

---

## 12. Consistencia numérica antes de cerrar

El Documento Maestro tiene algunas cifras que no coinciden. Antes de cerrar el sprint, elijan una sola versión y úsenla en Jira, README, resumen y video.

| Tema | Situación | Recomendación |
|---|---|---|
| Puntos del Product Backlog | El documento dice 95, pero la suma de las 21 HUs es **99**. | Actualizar a 99 o ajustar una historia. |
| Puntos del Sprint | 10 tarjetas suman **57**. GEST-10 agrupa HU-10 (8) + HU-11 (3); si se cuenta HU-11, el sprint cubre **60** puntos del backlog. | Explicar en GEST-10 y usar una sola cifra: 57 de tarjetas o 60 de backlog cubierto. |
| Reparto por persona | El documento dice 28/29, pero la tabla original asigna 33 a María José y 24 a Mariana. | Usar el reparto recomendado: GEST-01 a Mariana → 28/29 (4 y 6 HUs). Si ya está creado con GEST-01 en María José, corregir el resumen a 33/24. |
| Horas del sprint | Las 16 subtareas suman **58 h**, no 56. | Usar 58 h y corregir el resumen, o ajustar GEST-05-1 a 7 h y GEST-05-2 a 2 h para llegar a 56 h. |
| Commits | Hay un commit inicial de María José; Mariana aún no tiene commits. | Agregar al menos 3 commits significativos por integrante, con IDs de Jira. |
| HU-11 | GEST-10 incluye HU-10 y HU-11, pero solo cuenta 8 puntos. | Aclarar en la descripción de GEST-10; si se cuenta HU-11, sumar 3 puntos. |

---

## 13. Checklist final antes de entregar

### Jira

- [ ] Proyecto con las 21 HUs en el Product Backlog.
- [ ] Sprint 1 creado con nombre, objetivo, fechas y duración.
- [ ] 10 tarjetas en el Sprint Backlog con puntos, responsables, prioridad y criterios.
- [ ] Subtareas técnicas con horas, responsables y fechas.
- [ ] Todas las tarjetas con evidencia adjunta y commits/PRs vinculados.
- [ ] Comentarios de inicio, avance, bloqueos y cierre.
- [ ] Tablero final con las 10 tarjetas en Done.
- [ ] Burndown y captura final del tablero.
- [ ] Resumen de cierre y retrospectiva.
- [ ] Docente con acceso al proyecto.

### GitHub

- [ ] Repositorio público con README, `src/`, `tests/`, `config/` y `assets/`.
- [ ] `.gitignore` excluye `.venv`, `__pycache__` y `.pytest_cache`.
- [ ] Al menos 3 commits significativos por integrante.
- [ ] Ramas `feature/GEST-XX` y PRs fusionados.
- [ ] Mensajes de commit con ID de Jira.
- [ ] `pytest -v` en verde.
- [ ] Enlace del repositorio en Jira.

### Video

- [ ] Duración máxima 12 minutos.
- [ ] Participan María José y Mariana.
- [ ] Se muestra Jira: sprint, tarjetas, responsables, subtareas y evidencias.
- [ ] Se demuestra el sistema: cámara, landmarks, 8 gestos, umbral, debounce, texto, exportación.
- [ ] Se muestran resultados, dificultades y conclusiones.
- [ ] Enlace del video en Jira y README.

### Documentación

- [ ] `README.md` con instalación, ejecución, modos y pruebas.
- [ ] `docs/Resumen_Cierre_Sprint1.md` diligenciado.
- [ ] Capturas y logs organizados.
- [ ] Cifras consistentes en Jira, README, resumen y video.

---

## Anexo: plantilla de comentario de cierre del sprint

```text
Sprint 1 — Incremento funcional: cierre

Objetivo: [Sprint Goal]
Fechas: [inicio] a [fin]
Historias comprometidas: 10 tarjetas / 57 puntos
Historias terminadas: [número] / [puntos]
HUs del backlog cubiertas: 11 (GEST-10 agrupa HU-10 y HU-11)
Horas estimadas: [56/58] h
Horas reales: [ ] h
Pruebas: pytest -v → [68] passed

Resultados:
- ...

Dificultades:
- ...

Retrospectiva:
- Lo que salió bien: ...
- Lo que se puede mejorar: ...
- Acciones para el próximo sprint: ...

Evidencias:
- Tablero final: [enlace/adjunto]
- Burndown: [enlace/adjunto]
- Video: [enlace]
- Repositorio: https://github.com/MariaJose715/Gestify_M-M
```
