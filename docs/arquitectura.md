# Arquitectura — Gestify

Versión 1.0.0

## 1. Vista general

Gestify sigue una **arquitectura por capas dirigida por eventos**. El procesamiento de video corre en un hilo propio y se comunica con la interfaz mediante colas (`queue.Queue`). Así la interfaz nunca se bloquea, aunque la inferencia tarde.

```
┌──────────────────────────────────────────────────────────────────────┐
│ Presentación         src/main.py · src/ui/                           │
│   Operación · Catálogo · Red IoT · Ayuda                             │
├──────────────────────────────────────────────────────────────────────┤
│ Aplicación           src/interpreter.py · src/iot/publisher.py       │
│   modos de interpretación · publicación de eventos                   │
├──────────────────────────────────────────────────────────────────────┤
│ Dominio (hilo)       src/camera.py                                   │
│   captura → landmarks → filtro → clasificador → estabilidad          │
├──────────────────────────────────────────────────────────────────────┤
│ Infraestructura      src/storage.py · src/iot/mqtt.py                │
│   JSON atómico · exportación UTF-8 · bus MQTT                        │
└──────────────────────────────────────────────────────────────────────┘
```

### 1.1 Contexto

```
  Usuario final ─────────┐
  Usuario con movilidad  ├──► ┌──────────────┐ ──► Sistema operativo
  reducida               │    │   Gestify    │     (portapapeles, archivos, teclas)
  Configurador ──────────┘    │  (escritorio)│
                              └──────┬───────┘ ──► Aplicación suscriptora
            Cámara web ──fotogramas──┘              (MQTT, solo localhost)
```

| Elemento | Tipo | Relación con Gestify |
|----------|------|----------------------|
| Usuario final | Persona | Presenta gestos y redacta texto. |
| Usuario con movilidad reducida | Persona | Usa gestos y navegación por teclado. |
| Configurador | Persona | Edita y restaura el catálogo. |
| Cámara web | Sistema externo | Entrega fotogramas de 640×480 (DirectShow, V4L2 o AVFoundation). |
| Sistema operativo | Sistema externo | Portapapeles, archivos y eventos de teclado del Modo Global. |
| Aplicación suscriptora | Sistema externo (opcional) | Recibe los gestos por MQTT a través del broker interno o de Mosquitto local. |

### 1.2 Contenedores

| Contenedor | Tecnología | Contenido |
|------------|------------|-----------|
| Aplicación de escritorio | Python 3.10+, CustomTkinter, OpenCV, MediaPipe | Todo el código de `src/`. |
| Catálogo | JSON (`config/gestures_config.json`) | Parámetros del sistema y equivalencias de los 8 gestos. |
| Modelo de mano | `assets/hand_landmarker.task` | Modelo preentrenado de MediaPipe (float16). |
| Broker MQTT | En memoria, o Mosquitto en `localhost:1883` | Distribuye los eventos de gesto. |

## 2. Hilos y comunicación

| Hilo | Responsabilidad | Comunicación |
|------|-----------------|--------------|
| Principal (Tkinter) | Dibujar la interfaz, interpretar los gestos y publicar eventos. | Consume las colas con `after(33 ms)`. |
| `CameraWorker` | Captura, inferencia, filtrado, clasificación y estabilidad. | Produce en 3 colas: `frame_queue` (tamaño 1, solo el último fotograma), `status_queue` y `gesture_queue`. |
| Detección de cámaras | Probar los índices de cámara sin bloquear la interfaz. | Devuelve el resultado por `_ui_queue`. |
| Cliente MQTT (opcional) | Red con Mosquitto (`paho-mqtt`). | Llama al analizador, protegido con `threading.Lock`. |

El `CameraWorker` nunca toca widgets. Cada evento de gesto lleva el instante en que empezó la presentación estable del gesto, de modo que la interfaz mide la latencia hasta que la etiqueta queda visible (REQ-NFR-001).

## 3. Pipeline de reconocimiento

```
Webcam 640×480
  → HandTracker (MediaPipe): 21 landmarks (x, y, z)
  → LandmarkFilter (One Euro por coordenada) + NoiseMeter (dB)
  → GestureClassifier: normaliza por muñeca y tamaño de palma → gesto + confianza
  → umbral ≥ 0,80 (REQ-F-010)
  → DebounceFilter: 3 fotogramas estables, enfriamiento de 1000 ms y rearme tras 1 s sin mano (REQ-F-012)
  → gesture_queue
```

### 3.1 Filtro de señal

Cada coordenada se trata como una señal muestreada a la tasa de la cámara. El filtro One Euro es un pasa-bajos RC de primer orden discretizado:

```
y[n] = α·x[n] + (1 − α)·y[n−1]      α = 1 / (1 + τ/Tₑ)      τ = 1 / (2π·f_c)
f_c  = f_min + β·|dx/dt|
```

Con la mano quieta, `f_c` es baja y se elimina el temblor; en movimiento, `f_c` sube y el retardo es mínimo. `NoiseMeter` compara el jitter RMS cuadro a cuadro antes y después del filtro: `20·log₁₀(rms_crudo / rms_filtrado)`.

## 4. Módulos

| Módulo | Responsabilidad |
|--------|-----------------|
| `src/camera.py` | `CameraWorker`: ciclo de captura, apertura con varios backends, detección de cámaras y liberación de recursos. |
| `src/hand_tracker.py` | Adaptador de MediaPipe (API Tasks y legacy) y dibujo del esqueleto. |
| `src/signal_filter.py` | `OneEuroFilter`, `LandmarkFilter` y `NoiseMeter`. |
| `src/classifier.py` | Clasificación geométrica de los 8 gestos, invariante a escala y traslación. |
| `src/debounce.py` | Estabilidad por fotogramas, enfriamiento y rearme por liberación. |
| `src/interpreter.py` | Traducción por modo y envío seguro de teclas en el Modo Global. |
| `src/storage.py` | Carga, validación, escritura atómica, restauración y exportación. |
| `src/vocabularies.py` | `VocabularyStore`: vocabularios del modo Texto, vocabulario activo y persistencia. |
| `src/iot/mqtt.py` | Broker interno, cliente Mosquitto, validación de temas y tamaño de paquetes. |
| `src/iot/analyzer.py` | Throughput, tasa de mensajes, latencia, jitter y eficiencia. |
| `src/iot/publisher.py` | Conversión de gestos en eventos y medición de ida y vuelta. |
| `src/ui/theme.py` | Paleta, tipografía y botones. |
| `src/ui/widgets.py` | `Card`, `MetricCard`, `NavButton`, `StatusDot`, `HandGlyph`, `SignalScope`, `TrafficChart`. |
| `src/ui/iot_panel.py` | Página Red IoT. |
| `src/ui/vocab_panel.py` | Página Vocabularios. |
| `src/main.py` | Ventana, páginas y coordinación de los módulos. |

## 5. Patrones de diseño

| Patrón | Dónde | Propósito |
|--------|-------|-----------|
| Productor–consumidor | `CameraWorker` → colas → interfaz | Desacoplar la inferencia de la interfaz. |
| Pipes and filters | Pipeline de reconocimiento | Cada etapa transforma la salida de la anterior. |
| Adapter | `HandTracker`, `MosquittoBroker` | Aislar las APIs de MediaPipe y paho-mqtt. |
| Strategy | `MessageBus` (`LocalBroker` / `MosquittoBroker`) | Cambiar de broker sin cambiar el publicador. |
| Observer / publish–subscribe | Bus MQTT | Los suscriptores reaccionan a los eventos sin conocer al emisor. |
| Factory | `create_bus()` | Crear el bus y caer al broker interno si Mosquitto no está. |

## 6. Datos

### 6.1 `config/gestures_config.json`

```json
{
  "version": 1,
  "system_config": {
    "confidence_threshold": 0.8,
    "debounce_ms": 1000,
    "stability_frames": 3,
    "camera_index": 0,
    "resolution": { "width": 640, "height": 480 },
    "target_fps": 15
  },
  "gestures": [
    {
      "id": "GEST_001",
      "nombre": "Mano Abierta",
      "descripcion": "Todos los dedos extendidos y separados",
      "activo": true,
      "equivalencias": {
        "texto": " ",
        "comandos": "SIGUIENTE_PESTANA",
        "acciones": "PAUSAR_CAMARA",
        "global": "KEY_SPACE"
      }
    }
  ]
}
```

La escritura usa un archivo temporal más `os.replace`, así que un corte de energía no deja un archivo a medias. Si el JSON está dañado, se crea una copia `.bak` y se cargan los valores de fábrica (REQ-F-029).

### 6.2 `config/vocabularios.json`

Se crea al guardar el primer cambio; mientras no existe se usan los ejemplos incluidos. Es un dato del usuario, por eso no se versiona.

```json
{
  "version": 1,
  "activo": "Saludos",
  "vocabularios": {
    "Saludos": { "Mano Abierta": "Hola ", "Victoria": "gracias ", "Puno Cerrado": "\n" }
  }
}
```

Con el vocabulario «Catálogo» activo, el modo Texto usa la columna Texto de `gestures_config.json`. Si el archivo está dañado, se respalda como `.bak` y se restauran los ejemplos.

### 6.3 Eventos MQTT

| Tema | QoS | Retenido | Carga útil |
|------|-----|----------|------------|
| `gestify/<id>/gesto` | 1 | No | `{"seq":12,"dispositivo":"gestify-01","gesto":"Victoria","modo":"texto","accion":"mundo","confianza":0.91,"ts":1765400000.123}` |
| `gestify/<id>/estado` | 1 | Sí | `{"dispositivo":"gestify-01","estado":"en_linea"}` |

Tamaño de un PUBLISH según MQTT 3.1.1:

```
1 B (cabecera) + Remaining Length (1–4 B) + 2 B + tema + 2 B (id de paquete, QoS > 0) + carga útil
```

Con QoS 1 se suma el PUBACK (4 B). La eficiencia del protocolo es `carga útil / bytes en el cable`. El jitter se estima según RFC 3550: `J ← J + (|D| − J)/16`.

## 7. Seguridad y privacidad

- Los fotogramas solo existen en memoria y se descartan tras la inferencia; al detener la captura se vacían las colas y se borra la vista previa (REQ-F-031).
- `MosquittoBroker` rechaza cualquier host que no sea `localhost`, `127.0.0.1` o `::1`.
- Por MQTT solo viajan nombres de gestos y metadatos, nunca imágenes.
- El Modo Global pide confirmación porque envía teclas reales a otras aplicaciones.
- Un fallo de red nunca detiene el reconocimiento: el error se muestra y la aplicación sigue.

## 8. Pruebas

| Archivo | Cubre |
|---------|-------|
| `tests/test_classifier.py` | 8 gestos, invariancia, umbral y casos ambiguos. |
| `tests/test_debounce.py` | Estabilidad, enfriamiento y rearme. |
| `tests/test_interpreter.py` | 4 modos y Modo Global con `pyautogui` simulado. |
| `tests/test_storage.py` | Escritura atómica, recuperación, duplicados y UTF-8. |
| `tests/test_signal_filter.py` | Fórmula RC, reducción de ruido, seguimiento y dB. |
| `tests/test_iot.py` | Temas, comodines, retenidos, tamaño de paquetes, métricas y publicador. |
