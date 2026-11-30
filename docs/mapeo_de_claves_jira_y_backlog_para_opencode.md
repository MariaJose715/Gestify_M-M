# Mapeo Oficial de Jira (Gestify M&M) para Revisión en OpenCode

- **URL del Tablero:** https://gestify-unal.atlassian.net/jira/software/projects/GEST/boards/1/backlog
- **Proyecto:** Gestify M&M (`GEST`)
- **Total de actividades en el Backlog:** 21 Historias de Usuario (`GEST-11` a `GEST-31`)
- **Nota sobre numeración:** Las claves `GEST-1` a `GEST-10` corresponden a las Épicas del proyecto; por ello las Historias de Usuario (`HU-01` a `HU-21`) inician en `GEST-11` y terminan en `GEST-31`.
- **Usuarios en Jira:**
  - `NO`: María José Cuadros Ortega
  - `MY`: Mariana Zuluaga Yepes

---

## 1. Transcripción Exacta del Backlog Actual en Jira (21 Historias)

| Clave Jira | Título en Jira | Épica Asignada | Estado Actual | Puntos | Usuario Actual |
| :--- | :--- | :--- | :--- | :---: | :---: |
| `GEST-11` | HU-01 — Visualizar el estado y los controles de la cámara | Gestión de cámara | Por hacer | `-` | `MY` |
| `GEST-12` | HU-02 — Autorizar acceso a la cámara | Gestión de cámara | Por hacer | `-` | `MY` |
| `GEST-13` | HU-03 — Consultar y seleccionar cámara disponible | Gestión de cámara | Por hacer | `-` | `MY` |
| `GEST-14` | HU-04 — Iniciar captura y visualizar la cámara | Gestión de cámara | Por hacer | `-` | `MY` |
| `GEST-15` | HU-05 — Detener captura y proteger las imágenes | Gestión de cámara | Por hacer | `-` | `MY` |
| `GEST-16` | HU-06 — Recibir avisos ante fallos de cámara | Gestión de cámara | Por hacer | `-` | `MY` |
| `GEST-17` | HU-07 — Detectar y reconocer gestos del catálogo | Reconocimiento de gestos | Por hacer | `-` | `MY` |
| `GEST-18` | HU-08 — Identificar gestos no reconocidos | Reconocimiento de gestos | Por hacer | `-` | `MY` |
| `GEST-19` | HU-09 — Evitar activaciones repetidas de un gesto | Reconocimiento de gestos | Por hacer | `-` | `MY` |
| `GEST-20` | HU-10 — Seleccionar el modo de interpretación | Interacción mediante gestos | Por hacer | `-` | `MY` |
| `GEST-21` | HU-11 — Navegar por Gestify mediante gestos | Interacción mediante gestos | Por hacer | `-` | `MY` |
| `GEST-22` | HU-12 — Ejecutar acciones internas mediante gestos | Interacción mediante gestos | Por hacer | `-` | `MY` |
| `GEST-23` | HU-13 — Generar texto mediante gestos | Gestión de texto | Por hacer | `-` | `MY` |
| `GEST-24` | HU-14 — Copiar el texto generado | Gestión de texto | Por hacer | `-` | `MY` |
| `GEST-25` | HU-15 — Limpiar el texto generado | Gestión de texto | Por hacer | `-` | `MY` |
| `GEST-26` | HU-16 — Exportar el texto a un archivo TXT | Gestión de texto | Por hacer | `-` | `MY` |
| `GEST-27` | HU-17 — Consultar el catálogo y los detalles de los gestos | Catálogo y personalización | Por hacer | `-` | `MY` |
| `GEST-28` | HU-18 — Configurar y conservar equivalencias de gestos | Catálogo y personalización | Por hacer | `-` | `MY` |
| `GEST-29` | HU-19 — Restablecer las equivalencias predeterminadas | Catálogo y personalización | Por hacer | `-` | `MY` |
| `GEST-30` | HU-20 — Consultar instrucciones de uso | Interfaz y asistencia | Por hacer | `-` | `MY` |
| `GEST-31` | HU-21 — Utilizar una interfaz accesible | Interfaz y asistencia | Por hacer | `-` | `MY` |

---

## 2. Alcance del Sprint 1 y Mapeo con el Código Fuente (`src/` y `tests/`)

Las siguientes **11 Historias de Usuario (57 puntos)** conforman el alcance del **Sprint 1 — Incremento funcional**:

| Clave Jira | HU | Módulo / Archivo(s) Asociado(s) | Responsable Correcto | Puntos |
| :--- | :--- | :--- | :---: | :---: |
| `GEST-11` | HU-01 | `src/main.py` (panel de estado, FPS y controles de cámara) | Mariana (`MY`) | 3 |
| `GEST-12` | HU-02 | `src/camera.py`, `src/main.py` (manejo de permisos y acceso a webcam) | Mariana (`MY`) | 2 |
| `GEST-14` | HU-04 | `src/camera.py`, `src/main.py` (captura 640x480 a >= 12 FPS) | María José (`NO`) | 5 |
| `GEST-15` | HU-05 | `src/camera.py` (`stop_capture()`, `release()` sin bloqueo ni guardado de video) | María José (`NO`) | 2 |
| `GEST-17` | HU-07 | `src/hand_tracker.py`, `src/classifier.py`, `tests/test_classifier.py` (21 landmarks + 8 gestos) | María José (`NO`) | 16 |
| `GEST-18` | HU-08 | `src/classifier.py`, `src/debounce.py` (umbral < 0.80 -> "No identificado") | Mariana (`MY`) | 5 |
| `GEST-19` | HU-09 | `src/debounce.py`, `tests/test_debounce.py` (estabilidad 3 frames + debounce 1000 ms) | Mariana (`MY`) | 5 |
| `GEST-20` | HU-10 | `src/interpreter.py`, `src/main.py` (selector de modos: texto, comandos, acciones, global) | Mariana (`MY`) | 3 |
| `GEST-23` | HU-13 | `src/interpreter.py`, `src/main.py`, `tests/test_interpreter.py` (inserción en editor de texto) | Mariana (`MY`) | 8 |
| `GEST-26` | HU-16 | `src/storage.py`, `src/main.py`, `tests/test_storage.py` (exportación `.txt` en UTF-8) | Mariana (`MY`) | 3 |
| `GEST-28` | HU-18 | `src/storage.py`, `config/gestures_config.json`, `tests/test_storage.py` (persistencia atómica JSON) | María José (`NO`) | 5 |

*(Nota: Las 10 historias restantes — `GEST-13`, `GEST-16`, `GEST-21`, `GEST-22`, `GEST-24`, `GEST-25`, `GEST-27`, `GEST-29`, `GEST-30`, `GEST-31` — permanecen en el Product Backlog para sprints posteriores).*

---

## 3. Instrucciones para OpenCode (Correcciones Requeridas en el Repositorio)

1. **Actualizar referencias de IDs de Jira:** Reemplazar en `README.md`, `AGENTS.md`, `docs/` y comentarios/docstrings cualquier referencia antigua (`GEST-01`..`GEST-20`) por las claves reales del tablero (`GEST-11`, `GEST-12`, `GEST-14`, `GEST-15`, `GEST-17`, `GEST-18`, `GEST-19`, `GEST-20`, `GEST-23`, `GEST-26`, `GEST-28`).
2. **Verificar cobertura funcional del Sprint 1:** Confirmar que cada una de las 11 historias listadas en la Sección 2 esté implementada, probada con `pytest -v` y documentada en `README.md`.
3. **Actualizar `docs/Resumen_Cierre_Sprint1.md`:** Sincronizar la tabla de Historias de Usuario y el reparto de puntos (María José `NO`: 28 pts; Mariana `MY`: 29 pts; Total Sprint 1: 57 pts).