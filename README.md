# Gestify

**Escribe y controla tu computador con gestos de la mano.**

Gestify reconoce 8 gestos estáticos con una webcam común y los convierte en texto, comandos de la interfaz, acciones o teclas del sistema operativo. Está pensado para personas con movilidad reducida, para quienes necesitan descansar del teclado y el mouse, y para presentar o controlar el equipo sin tocarlo.

- El video se procesa **solo en el equipo**: no se graba, no se guarda en archivos y no se envía por la red.
- Detección de **21 landmarks** con MediaPipe.
- **Filtro One Euro** sobre las coordenadas de la mano: atenúa el temblor y limita el retardo mediante una frecuencia de corte adaptativa.
- Clasificación geométrica invariante a escala y distancia.
- Interfaz **CustomTkinter** con barra lateral, osciloscopio de la señal, métricas en vivo (FPS, confianza, latencia) y editor de catálogo con listas desplegables.
- **Integración IoT por MQTT**: cada gesto se publica como evento para otras aplicaciones, con un analizador de tráfico (throughput, latencia, jitter y eficiencia del protocolo).
- Persistencia atómica en JSON y exportación de texto UTF-8.

---

## Alcance del Sprint 1 — MVP

El incremento comprometido comprende 10 historias de usuario (49 puntos de historia): estado y controles de cámara (GEST-11), autorización (GEST-12), inicio y vista previa (GEST-14), detención y descarte de imágenes (GEST-15), gestión de fallos (GEST-16), reconocimiento del catálogo (GEST-17), gestos no reconocidos (GEST-18), prevención de activaciones repetidas (GEST-19), generación de texto (GEST-23) y exportación TXT (GEST-26).

El repositorio también incluye otros modos de operación, vocabularios e integración MQTT. Estas funcionalidades adicionales se documentan aquí, pero no forman parte de las diez historias comprometidas en el Sprint 1.

## 1. Requisitos

- Python **3.10 o superior**, sujeto a la compatibilidad de las dependencias. Entorno de validación confirmado: Windows con Python 3.13.2.
- Webcam de 640×480 o superior.
- Windows 10/11, Linux o macOS.
- En Linux, `pyautogui` puede requerir dependencias del sistema para el Modo Global (por ejemplo `xclip`, `xsel` o las librerías de X11).

## 2. Instalación

Desde la carpeta raíz del proyecto:

```bash
python -m venv .venv
```

**Windows (PowerShell):**

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

**Linux / macOS:**

```bash
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

> El modelo de MediaPipe para la API moderna ya está incluido en `assets/hand_landmarker.task`. Si falta, descárgalo desde:
> `https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task`
> y guárdalo con ese nombre dentro de `assets/`.

## 3. Ejecución

```bash
python -m src.main
```

Gestify abre con la cámara **detenida**. Al pulsar **Iniciar cámara** o **Detectar** por primera vez en cada sesión, solicita autorización para acceder a la cámara. Si no lo autorizas, no se inicia la captura ni la búsqueda de dispositivos.

Estados que muestra la tarjeta **Gesto**:

| Situación | Mensaje |
|-----------|---------|
| Cámara detenida | *cámara detenida* |
| Cámara activa sin mano | *sin mano detectada* |
| Mano visible sin coincidencia válida (confianza < 0,80) | *gesto no reconocido* |
| Mano visible con coincidencia válida | nombre del gesto |

El último gesto reconocido sigue visible hasta que haya otro resultado o se detenga la cámara.

Cada postura sostenida se activa **una sola vez**. Para repetir el mismo gesto, retira la mano del cuadro durante **al menos 1 segundo**.

Al pulsar **Detener cámara**, Gestify solicita la finalización del hilo de captura, vacía las colas y borra la última imagen de la vista previa. El hilo libera la cámara al terminar. Si no finaliza dentro del tiempo de espera, se informa al usuario y se bloquea el reinicio mientras siga activo. Si no hay cámara, está ocupada o se desconecta, muestra un mensaje específico y deja de interpretar gestos.

La captura dispone de un mecanismo de supervisión (*watchdog*) con un umbral de 2 segundos sin fotogramas válidos, además de la detección de lecturas fallidas y la validación de la estructura de los fotogramas. En Windows se prioriza el backend Media Foundation (MSMF), con DirectShow como alternativa. Ante una interrupción detectada, se bloquea el procesamiento de eventos pendientes, se limpia la vista previa y se informa al usuario. Una vez restablecida la cámara y finalizado el hilo anterior, se puede pulsar **Iniciar cámara** para continuar sin cerrar Gestify. El umbral del watchdog no constituye por sí solo una garantía de detección de todos los tipos de fallo del dispositivo.

## 4. Modos de operación

El selector de la página **Operación** cambia el modo activo. Cada gesto tiene una equivalencia distinta por modo.

### Modo Texto
Inserta el texto configurado en el editor, en la posición del cursor. Es el modo principal para redactar.

Con 8 gestos no se escribe texto libre como con un teclado; el catálogo permite asignar palabras o caracteres. La configuración de fábrica permite componer, por ejemplo, `Hola mundo. Gestify!`.

En la página **Vocabularios** se pueden crear varios conjuntos de palabras, por ejemplo *Saludos* o *Necesidades básicas*, editarlos a mano y elegir cuál usa el modo Texto. También se puede cambiar de vocabulario desde Operación.

### Modo Comandos
Navega por la interfaz:

- `SIGUIENTE_PESTANA` / `PESTANA_ANTERIOR`
- `IR_OPERACION`, `IR_CATALOGO`, `IR_AYUDA`
- `ENFOCAR_EDITOR`

### Modo Acciones
Ejecuta operaciones internas:

- `PAUSAR_CAMARA`, `REANUDAR_CAMARA`, `ALTERNAR_CAMARA`
- `LIMPIAR_TEXTO`, `COPIAR_TEXTO`, `EXPORTAR_TXT`
- `RESTAURAR_CATALOGO`

### Modo Global (diapositivas y multimedia)
Envía **teclas reales** al sistema operativo mediante `pyautogui`. Antes de activarlo, Gestify pide confirmación para evitar pulsaciones accidentales.

| Token en el catálogo | Tecla enviada | Uso típico |
|---|---|---|
| `KEY_SPACE` | `space` | Avanzar diapositiva |
| `KEY_LEFT` | `left` | Diapositiva anterior |
| `KEY_RIGHT` | `right` | Siguiente diapositiva |
| `KEY_ENTER` | `enter` | Confirmar / reproducir |
| `KEY_ESC` | `esc` | Salir de pantalla completa |
| `VOLUME_UP` | `volumeup` | Subir volumen |
| `VOLUME_DOWN` | `volumedown` | Bajar volumen |
| `VOLUME_MUTE` | `volumemute` | Silenciar / activar sonido |

El intérprete también admite combinaciones como `ctrl+s` o `alt+tab` si se edita el JSON, validando las teclas antes de ejecutarlas y encapsulando cualquier error de `pyautogui` en `GlobalShortcutError`.

> **Advertencia:** el Modo Global puede afectar otras aplicaciones. Úsalo con la ventana de la presentación o del reproductor enfocada y evita mantener gestos repetidos.

## 5. Gestos y configuración de fábrica

| Gesto | Texto | Comandos | Acciones | Global |
|---|---|---|---|---|
| Mano Abierta | espacio | `SIGUIENTE_PESTANA` | `PAUSAR_CAMARA` | `KEY_SPACE` |
| Puno Cerrado | salto de línea | `PESTANA_ANTERIOR` | `ALTERNAR_CAMARA` | `KEY_ENTER` |
| Indice Arriba | `Hola` | `IR_OPERACION` | `NINGUNA` | `KEY_LEFT` |
| Victoria | `mundo` | `IR_CATALOGO` | `NINGUNA` | `KEY_RIGHT` |
| OK | `.` | `IR_AYUDA` | `COPIAR_TEXTO` | `KEY_ESC` |
| Pulgar Arriba | `Gestify` | `ENFOCAR_EDITOR` | `NINGUNA` | `VOLUME_UP` |
| Pulgar Abajo | `!` | `NINGUNA` | `LIMPIAR_TEXTO` | `VOLUME_DOWN` |
| Pellizco | `,` | `NINGUNA` | `EXPORTAR_TXT` | `VOLUME_MUTE` |

### Edición del catálogo

En la página **Catálogo** se pueden modificar las 4 equivalencias de cada gesto. Al guardar:

1. Se valida el esquema del JSON.
2. Se rechazan comandos, acciones o tokens globales duplicados dentro del mismo modo.
3. Se validan los tokens permitidos.
4. Se escribe el archivo de forma atómica (`tempfile` + `os.replace`) en `config/gestures_config.json`.

En el campo **Texto**, usa `\n` para un salto de línea y `␠` para un espacio. El botón **Restaurar fábrica** devuelve el catálogo a su estado original.

## 6. Cómo funciona

```
Webcam
  → OpenCV (640×480)
  → MediaPipe HandLandmarker (21 landmarks)
  → Filtro One Euro por coordenada (pasa-bajos adaptativo)
  → Normalización por muñeca y tamaño de palma
  → Clasificador geométrico (8 gestos + confianza)
  → Umbral ≥ 0.80
  → Estabilizador: 3 fotogramas
  → Cooldown: 1000 ms + edge-trigger
  → queue.Queue
  → Hilo principal de CustomTkinter (texto / comandos / acciones / global)
```

### Procesamiento de la señal

Cada una de las 63 coordenadas (21 puntos × x, y, z) se trata como una señal muestreada a la tasa efectiva de procesamiento de la cámara, que depende del equipo. El ruido del sensor y el temblor natural de la mano producen variaciones de alta frecuencia que hacen oscilar la clasificación entre dos gestos. Para atenuarlo, `src/signal_filter.py` implementa un **filtro One Euro** (Casiez et al., 2012):

- Es un pasa-bajos RC de primer orden discretizado: `y[n] = α·x[n] + (1 − α)·y[n−1]`, con `α = 1 / (1 + τ/Tₑ)` y `τ = 1 / (2π·f_c)`.
- La frecuencia de corte se adapta a la velocidad de la señal: `f_c = f_min + β·|dx/dt|`. Con la mano quieta, `f_c` es baja y se atenúa el temblor; con la mano en movimiento, `f_c` sube para reducir el retardo.
- `NoiseMeter` compara el *jitter* RMS cuadro a cuadro antes y después del filtro y lo reporta en decibeles: `20·log₁₀(rms_crudo / rms_filtrado)`.

En la página **Operación**, la tarjeta *Señal* muestra un osciloscopio con la confianza y la estabilidad frente al umbral de 0,80, la reducción de ruido en dB y un interruptor para comparar el comportamiento con y sin filtro.

### Red IoT (MQTT)

Cuando la publicación está habilitada, Gestify publica cada gesto reconocido como un evento MQTT. Con un broker Mosquitto local, otras aplicaciones del mismo equipo pueden suscribirse a los eventos sin modificar Gestify. El broker en memoria permite probar la publicación y el análisis dentro del propio proceso.

| Tema | QoS | Contenido |
|------|-----|-----------|
| `gestify/gestify-01/gesto` | 1 | `{"seq", "dispositivo", "gesto", "modo", "accion", "confianza", "ts"}` |
| `gestify/gestify-01/estado` | 1, retenido | `en_linea` / `desconectado` |

- **Broker local** (por defecto): implementado en memoria, sin dependencias, con temas jerárquicos, comodines `+`/`#` y mensajes retenidos.
- **Mosquitto**: si está instalado y se instala `paho-mqtt`, la página *Red IoT* permite conectarse a `localhost:1883`. Para ver los eventos desde otra terminal: `mosquitto_sub -t "gestify/#" -v`. Por privacidad solo se aceptan direcciones locales.

La página **Red IoT** analiza el tráfico:

- **Tamaño del paquete** según MQTT 3.1.1: `1 B + Remaining Length (1–4 B) + 2 B + tema + 2 B (id, QoS>0) + carga útil`. Con QoS 1 se suma el PUBACK (4 B).
- **Throughput** (b/s) y **tasa de mensajes** en una ventana deslizante de 10 s.
- **Latencia de ida y vuelta**: el publicador se suscribe a su propio tema y empareja cada evento por su `seq`. Se reportan la media y el percentil 95.
- **Jitter** con el estimador de RFC 3550: `J = J + (|D| − J) / 16`.
- **Eficiencia**: bytes de carga útil / bytes en el cable.

El hilo `CameraWorker` nunca toca widgets de Tkinter. Publica frames RGB en una cola de tamaño 1, estados y gestos estabilizados en colas separadas. La GUI consume todo con `after()`.

## 7. Estructura del proyecto

```
gestify/
├── assets/
│   └── hand_landmarker.task       # Modelo de MediaPipe Tasks
├── config/
│   └── gestures_config.json       # Catálogo y parámetros
├── src/
│   ├── __init__.py
│   ├── camera.py                  # CameraWorker (hilo + queue.Queue)
│   ├── classifier.py              # Clasificador geométrico de 8 gestos
│   ├── debounce.py                # Estabilidad + cooldown
│   ├── hand_tracker.py            # MediaPipe Tasks / API legacy
│   ├── interpreter.py             # Traducción y Modo Global seguro
│   ├── iot/
│   │   ├── mqtt.py                # Broker local, cliente Mosquitto, tamaño de paquetes
│   │   ├── analyzer.py            # Throughput, latencia, jitter y eficiencia
│   │   └── publisher.py           # Gestos → eventos MQTT
│   ├── main.py                    # GUI CustomTkinter (páginas y lógica de UI)
│   ├── signal_filter.py           # Filtro One Euro y medidor de ruido
│   ├── storage.py                 # JSON atómico y exportación UTF-8
│   ├── vocabularies.py            # Vocabularios del modo Texto
│   └── ui/
│       ├── iot_panel.py           # Página Red IoT
│       ├── vocab_panel.py         # Página Vocabularios
│       ├── theme.py               # Paleta, tipografía y botones
│       └── widgets.py             # Tarjetas, métricas, osciloscopio, íconos de gestos
├── tests/
│   ├── __init__.py
│   ├── test_camera.py
│   ├── test_camera_ui.py
│   ├── test_classifier.py
│   ├── test_debounce.py
│   ├── test_formatos.py
│   ├── test_interpreter.py
│   ├── test_iot.py
│   ├── test_signal_filter.py
│   ├── test_storage.py
│   └── test_vocabularies.py
├── docs/
│   ├── arquitectura.md            # Capas, hilos, pipeline, patrones y formatos de datos
│   ├── guia_de_usuario.md         # Uso, personalización y solución de problemas
│   └── requisitos.md              # Los 31 requisitos funcionales de la ERS y su verificación
├── CHANGELOG.md
├── README.md
└── requirements.txt
```

## 8. Pruebas

```bash
python -m pytest -q
```

**Última ejecución registrada (17 de diciembre de 2026):** 162 pruebas aprobadas en 2,80 segundos, sin fallos ni omisiones, en Windows con Python 3.13.2, sobre la rama `main` en el commit `22e66e2`, después de integrar el Pull Request #5. El repositorio local estaba sincronizado y sin cambios pendientes al finalizar esa validación.

### Resultados del Sprint 1

| Indicador | Resultado |
|---|---:|
| Historias del Product Backlog | 21 |
| Historias comprometidas y finalizadas en Jira | 10/10 |
| Puntos de historia registrados como completados | 49/49 |
| Proporción de historias desarrolladas | 47,62 % |
| Casos de prueba funcionales aprobados | 45/45 |
| Pruebas automatizadas aprobadas | 162/162 |
| Requisitos no funcionales aprobados según los resultados reportados por el equipo | 12/12 |
| Ensayos de aviso ante interrupción de cámara dentro de 3 s (REQ-NFR-005) | 10/10 |
| Tiempo promedio de aviso ante interrupción | 2,30 s |
| Historias restantes en el Product Backlog | 11 |

El detalle de los criterios, protocolos y evidencias de validación se registra en Jira, en las historias correspondientes y en GEST-63. Los resultados de RNF son los reportados por el equipo; su respaldo corresponde a los registros de ejecución de cada protocolo.

**Integración de correcciones:**

- [Pull Request #4 — Correcciones de estabilidad y validación técnica](https://github.com/MariaJose715/Gestify_M-M/pull/4): commit de integración `23e6acb`, con 160 pruebas aprobadas en esa etapa.
- [Pull Request #5 — Detección y recuperación ante interrupciones de cámara](https://github.com/MariaJose715/Gestify_M-M/pull/5): commits `4f1bc2a` (implementación) y `b2b1a09` (pruebas de regresión); integración `22e66e2`, con 162 pruebas aprobadas.

Las pruebas automatizadas no sustituyen la validación manual con una cámara real ni las mediciones de rendimiento y exactitud establecidas en la ERS.

La suite cubre:

- La gestión de cámara, autorización, detención, fallos, supervisión de captura y descarte de eventos pendientes, incluidas las pruebas de regresión de la interfaz.
- Los 8 gestos, la invariancia a escala/traslación, el umbral de confianza y los casos ambiguos.
- La estabilidad de 3 fotogramas, el cooldown y el rearmado por liberación.
- Los 4 modos del intérprete y el Modo Global con `pyautogui` simulado (no se envían teclas reales durante las pruebas).
- El filtro One Euro: fórmula RC, reducción de ruido con mano quieta, seguimiento de cambios bruscos y medición en dB.
- MQTT: coincidencia de temas con comodines, mensajes retenidos, tamaño de paquetes, throughput, jitter RFC 3550, latencia de ida y vuelta y respaldo al broker local.
- La escritura atómica, la recuperación ante JSON corrupto, la validación de duplicados y la exportación UTF-8.

Para probar solo una parte:

```bash
pytest tests/test_classifier.py -v
pytest tests/test_storage.py -v
```

## 9. Consejos de uso

- Ilumina la mano de frente; evita contraluz fuerte.
- Mantén la mano entre 30 y 100 cm de la cámara.
- Espera a que la barra de **estabilidad** se complete antes de cambiar de gesto.
- Si un gesto se repite, retira la mano y vuelve a hacerlo.
- Si la cámara se desconecta, restablece su disponibilidad y pulsa **Iniciar cámara** cuando haya finalizado la captura anterior.
- Revisa la página **Ayuda** para consultar los gestos y las recomendaciones.
- Si la clasificación "parpadea", verifica que el **Filtro One Euro** esté activo en la tarjeta *Señal*.

## 10. Privacidad

Los fotogramas se procesan en memoria RAM; se conservan temporalmente los necesarios para el procesamiento y la vista previa, que se limpia al detener la captura o ante un fallo. Gestify no guarda video ni transmite fotogramas o coordenadas de la mano a un servidor. Cuando se utiliza MQTT, los eventos contienen metadatos como identificador del dispositivo, gesto, modo, acción, confianza, secuencia y marca de tiempo; también se publican mensajes de estado. La conexión a un broker externo al proceso está limitada a direcciones locales.

## 11. Documentación

- [Guía de usuario](docs/guia_de_usuario.md): primer uso, gestos, catálogo, atajos, MQTT y solución de problemas.
- [Arquitectura](docs/arquitectura.md): capas, hilos, pipeline de reconocimiento, patrones de diseño y formatos de datos.
- [Requisitos](docs/requisitos.md): los 31 requisitos funcionales de la ERS, los no funcionales y de interfaz, con sus criterios de aceptación y dónde se implementa cada uno.
- [Historial de cambios](CHANGELOG.md).

## 12. Entregables académicos — Sprint 1

**Asignatura:** Ingeniería de Software I — Universidad Nacional de Colombia.  
**Periodo planificado:** 30 de noviembre al 9 de diciembre de 2026.  
**Objetivo:** integrar la gestión de cámara, el reconocimiento de gestos, la generación de texto y su exportación a TXT.

Las actividades complementarias de corrección, integración y validación se extendieron más allá del periodo inicialmente planificado.

| Entregable | Acceso |
|---|---|
| Código fuente, documentación e historial de commits | [Repositorio Gestify](https://github.com/MariaJose715/Gestify_M-M) |
| Proyecto Jira: Product Backlog, Sprint Backlog, estimaciones, responsables y evidencias | [Consultar proyecto Jira](https://gestify-unal.atlassian.net/jira/software/projects/GEST/boards/1?filter=&groupBy=none&sprint=](https://gestify-unal.atlassian.net/jira/software/projects/GEST/list?jql=project%20%3D%20GEST%20ORDER%20BY%20cf%5B10019%5D%20ASC)) |
| Resumen de cierre, validación funcional y de RNF, Review y Retrospective | [Consultar GEST-63](https://gestify-unal.atlassian.net/browse/GEST-63) |
| Video demostrativo (máximo 12 minutos) | [Ver video demostrativo en Google Drive](https://drive.google.com/drive/u/0/folders/1RZb-GzEeSL8KOrMRRiWiOwlgMkPzBWsF) |

El repositorio conserva el historial de cambios y la rama `main` contiene la versión de trabajo actualizada. La versión de código utilizada para la última validación técnica corresponde al commit `22e66e2`. Las actualizaciones posteriores deben conservar su trazabilidad y ajustarse a las condiciones de entrega establecidas por el docente.

## 13. Autoras

María José Cuadros Ortega y Mariana Zuluaga Yepes.
