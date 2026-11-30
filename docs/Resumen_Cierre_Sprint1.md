# Resumen de cierre — Sprint 1 Gestify

> Diligenciar al finalizar el sprint, guardar en `docs/Resumen_Cierre_Sprint1.md` y adjuntar o enlazar en Jira. Las cifras deben coincidir con el tablero, el README y el video.

## 1. Información general

| Campo | Valor |
|---|---|
| Proyecto | Gestify M&M — Sistema de Reconocimiento e Interpretación de Gestos |
| Clave Jira | `GEST` |
| Integrantes | María José Cuadros Ortega (`NO`) y Mariana Zuluaga Yepes (`MY`) |
| Sprint | Sprint 1 — Incremento funcional |
| Duración | 10 días hábiles |
| Fecha de inicio | ______________________ |
| Fecha de fin | ______________________ |
| Sprint Goal | Entregar un incremento funcional y demostrable de Gestify capaz de capturar video local en tiempo real, detectar los 21 landmarks de la mano y clasificar los 8 gestos estáticos con umbral ≥ 0,80, traducirlos a texto con debounce de 1000 ms y persistir la configuración en JSON y el texto en TXT UTF-8. |
| Repositorio | https://github.com/MariaJose715/Gestify_M-M |
| Video | ______________________ |

## 2. Métricas del sprint

| Métrica | Comprometido | Completado |
|---|---|---|
| Historias de Usuario (tarjetas Jira en Sprint 1) | 11 | ______ |
| Puntos de Historia (Sprint 1) | 57 | ______ |
| Reparto de Story Points | María José 28 / Mariana 29 | ______ |
| Subtareas técnicas | 16 | ______ |
| Horas estimadas | 58 h (o 56 h ajustando GEST-17-2 a 9 h) | ______ |
| Horas reales | — | ______ |
| Pruebas `pytest -v` | 68 passed | ______ |
| Product Backlog | 21 HUs / 99 pts (verificar suma real en Jira) | ______ |

> Nota: la suma de las 10 historias restantes es 39 pts y la del sprint es 57 pts; 57 + 39 = 96. La guía oficial reporta 99. Antes de cerrar, verifiquen la suma real en Jira y usen una sola cifra en Jira, README, resumen y video.

## 3. Historias de Usuario del Sprint 1

| Clave Jira | HU | Título | Puntos | Responsable | Estado | Evidencia |
|---|---|---|---:|---|---|---|
| GEST-11 | HU-01 | Visualizar el estado y los controles de la cámara | 3 | Mariana (`MY`) | ______ | ______ |
| GEST-12 | HU-02 | Autorizar acceso a la cámara | 2 | Mariana (`MY`) | ______ | ______ |
| GEST-14 | HU-04 | Iniciar captura y visualizar la cámara | 5 | María José (`NO`) | ______ | ______ |
| GEST-15 | HU-05 | Detener captura y proteger las imágenes | 2 | María José (`NO`) | ______ | ______ |
| GEST-17 | HU-07 | Detectar y reconocer gestos del catálogo | 16 | María José (`NO`) | ______ | ______ |
| GEST-18 | HU-08 | Identificar gestos no reconocidos | 5 | Mariana (`MY`) | ______ | ______ |
| GEST-19 | HU-09 | Evitar activaciones repetidas (debounce) | 5 | Mariana (`MY`) | ______ | ______ |
| GEST-20 | HU-10 | Seleccionar el modo de interpretación | 3 | Mariana (`MY`) | ______ | ______ |
| GEST-23 | HU-13 | Generar texto mediante gestos | 8 | Mariana (`MY`) | ______ | ______ |
| GEST-26 | HU-16 | Exportar el texto a un archivo TXT | 3 | Mariana (`MY`) | ______ | ______ |
| GEST-28 | HU-18 | Configurar y conservar equivalencias (JSON) | 5 | María José (`NO`) | ______ | ______ |
| **Total** |  | **11 tarjetas** | **57** | **28 / 29** |  |  |

## 4. Resultados

### 4.1. Incremento entregado

- Captura de video 640×480 a ≥ 12 FPS.
- Detección de 21 landmarks con MediaPipe (`HandLandmarker`).
- Clasificación de 8 gestos con confianza ≥ 0,80.
- Estabilidad de 3 fotogramas y debounce de 1000 ms.
- Selector de modos y Modo Texto con editor interactivo.
- Exportación a `.txt` UTF-8 y copia al portapapeles.
- Persistencia atómica en `config/gestures_config.json`.
- Modo Global con teclas para diapositivas y multimedia.
- 68 pruebas automatizadas.

### 4.2. Dificultades

- ...

### 4.3. Decisiones técnicas relevantes

- Uso de MediaPipe Tasks (`HandLandmarker`) por compatibilidad con la versión instalada.
- Separación de hilos: `CameraWorker` + `queue.Queue` para no bloquear la GUI.
- Clasificador geométrico normalizado por muñeca y tamaño de palma.
- Validación de duplicados y escritura atómica del JSON.

## 5. GitHub

| Métrica | Valor |
|---|---|
| Repositorio | https://github.com/MariaJose715/Gestify_M-M |
| Rama principal | `main` |
| Commits de María José | ______ |
| Commits de Mariana | ______ |
| Pull Requests fusionados | ______ |
| Resultado de pruebas | ______ |

> El repositorio debe tener al menos 3 commits significativos por integrante, con claves reales de Jira (`GEST-11` a `GEST-28`).

## 6. Evidencias

- Tablero final: ______________________
- Burndown: ______________________
- Video demostrativo: ______________________
- Capturas y logs: ______________________
- Pull Requests: ______________________

## 7. Retrospectiva

### 7.1. Lo que salió bien

- ...

### 7.2. Lo que se puede mejorar

- ...

### 7.3. Acciones para el siguiente sprint

- ...

## 8. Conclusión

...

---

**Firmas:**

María José Cuadros Ortega (`NO`): ______________________

Mariana Zuluaga Yepes (`MY`): ______________________
