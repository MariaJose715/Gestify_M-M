# Resumen de cierre — Sprint 1 Gestify

> Diligenciar este archivo al final del sprint, guardarlo en `docs/` y adjuntarlo o enlazarlo en Jira. Las cifras deben coincidir con las del tablero, el README y el video.

## 1. Información general

| Campo | Valor |
|---|---|
| Proyecto | Gestify — Sistema de Reconocimiento e Interpretación de Gestos |
| Integrantes | María José Cuadros Ortega y Mariana Zuluaga Yepes |
| Sprint | Sprint 1 — Incremento funcional |
| Fecha de inicio | ______________________ |
| Fecha de fin | ______________________ |
| Duración | 10 días hábiles |
| Sprint Goal | Entregar un incremento funcional y demostrable de Gestify capaz de capturar video local en tiempo real, detectar los 21 landmarks de la mano y clasificar los 8 gestos estáticos con umbral ≥ 0,80, traducirlos a texto con debounce de 1000 ms y persistir la configuración en JSON y el texto en TXT UTF-8. |
| Repositorio | https://github.com/MariaJose715/Gestify_M-M |
| Video | ______________________ |

## 2. Métricas del sprint

| Métrica | Comprometido | Completado |
|---|---|---|
| Historias de Usuario (tarjetas) | 10 | ______ |
| Puntos de Historia (tarjetas) | 57 | ______ |
| HUs del backlog cubiertas | 11 (GEST-10 incluye HU-10 y HU-11) | ______ |
| Puntos del backlog cubiertos | 60 | ______ |
| Subtareas técnicas | 16 | ______ |
| Horas estimadas | 58 h (o 56 h si se ajusta GEST-05) | ______ |
| Horas reales | — | ______ |
| Pruebas `pytest` | 68 | ______ |

> Nota: el Product Backlog completo tiene 21 HUs y suma 99 puntos. El Documento Maestro menciona 95; usar la cifra corregida de forma consistente.

## 3. Historias de Usuario

| ID | Título | Puntos | Responsable | Estado | Evidencia |
|---|---|---|---|---|---|
| GEST-01 | Vista previa de cámara en tiempo real | 5 | Mariana | ______ | ______ |
| GEST-03 | Liberación limpia de recursos | 2 | María José | ______ | ______ |
| GEST-04 | Extracción de 21 landmarks | 8 | María José | ______ | ______ |
| GEST-05 | Clasificación de 8 gestos | 13 | María José | ______ | ______ |
| GEST-06 | Umbral y estabilidad | 5 | Mariana | ______ | ______ |
| GEST-07 | Etiqueta de gesto y confianza | 3 | Mariana | ______ | ______ |
| GEST-08 | Debounce de 1000 ms | 5 | Mariana | ______ | ______ |
| GEST-10 | Modo Texto y buffer | 8 | Mariana | ______ | ______ |
| GEST-15 | Exportación TXT UTF-8 | 3 | Mariana | ______ | ______ |
| GEST-20 | Persistencia JSON atómica | 5 | María José | ______ | ______ |
| **Total** |  | **57** |  |  |  |

## 4. Resultados

### 4.1. Lo que se entregó

- Captura de video 640×480 a ≥ 12 FPS.
- Detección de 21 landmarks con MediaPipe.
- Clasificación de 8 gestos con confianza ≥ 0,80.
- Estabilidad de 3 fotogramas y debounce de 1000 ms.
- Modo Texto con editor interactivo.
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
| Commits de María José | ______ |
| Commits de Mariana | ______ |
| Pull Requests fusionados | ______ |
| Rama principal | `main` |
| Resultado de pruebas | ______ |

> El repositorio debe tener al menos 3 commits significativos por integrante, con IDs de Jira en los mensajes.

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

María José Cuadros Ortega: ______________________

Mariana Zuluaga Yepes: ______________________
