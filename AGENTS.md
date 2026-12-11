# AGENTS.md - Especificación Técnica de Gestify (con Modo Global)

## Propósito del Proyecto
Gestify es una aplicación de escritorio en Python 3.10+ para reconocimiento e interpretación en tiempo real de 8 gestos estáticos de la mano (100% local/offline, sin servidores externos ni bases de datos SQL).

## Stack y Dependencias (`requirements.txt`)
- `opencv-python>=4.9.0` (captura 640x480 a >= 12 FPS)
- `mediapipe>=0.10.14` (MediaPipe Hands: 21 landmarks 3D)
- `customtkinter>=5.2.2` + `Pillow>=10.3.0` (GUI accesible)
- `pyperclip>=1.8.2` (portapapeles del SO)
- `pyautogui>=0.9.54` (emulación de teclas y multimedia del SO para el Modo Global)
- `pytest>=8.2.0` (pruebas unitarias)

## Estructura Obligatoria de Archivos
- `config/gestures_config.json`: Catálogo de 8 gestos con 4 modos (`texto`, `comandos`, `acciones`, `global`) y configuración (`confidence_threshold: 0.80`, `debounce_ms: 1000`, `stability_frames: 3`).
- `src/storage.py`: Lectura/escritura atómica JSON (`tempfile` + `os.replace`), recuperación con valores por defecto ante corrupción y exportación `.txt` en `utf-8`.
- `src/hand_tracker.py`: Extracción de 21 landmarks con MediaPipe Hands y dibujo del esqueleto sobre el frame.
- `src/classifier.py`: Clasificación geométrica invariante a escala/distancia de los 8 gestos (`Mano Abierta`, `Puno Cerrado`, `Indice Arriba`, `Victoria`, `OK`, `Pulgar Arriba`, `Pulgar Abajo`, `Pellizco`), normalizando respecto a la muñeca (landmark 0) y tamaño de palma (distancia landmark 0 a landmark 9). Descarta confianza < 0.80 retornando `("No identificado", confianza)`.
- `src/debounce.py`: Filtro de estabilidad (3 fotogramas seguidos) y enfriamiento (`1000 ms`).
- `src/interpreter.py`: Traductor de gestos según modo activo (`texto`, `comandos`, `acciones`, `global`) y ejecutor seguro de atajos de sistema operativo (`pyautogui`) para el Modo Global.
- `src/camera.py`: Hilo secundario `CameraWorker` (`threading.Thread`) que publica eventos en `queue.Queue` y libera `cv2.VideoCapture.release()` al detenerse.
- `src/signal_filter.py`: Filtro One Euro (pasa-bajos adaptativo) por coordenada de landmark y `NoiseMeter` (reducción de jitter en dB). `CameraWorker` filtra antes de clasificar; `filter_enabled` permite apagarlo en vivo.
- `src/iot/`: `mqtt.py` (broker local en memoria y cliente `paho-mqtt` restringido a localhost; validación de temas y tamaño de paquetes MQTT 3.1.1), `analyzer.py` (throughput, latencia, jitter RFC 3550, eficiencia) y `publisher.py` (cada gesto → JSON en `gestify/<id>/gesto`, QoS 1; estado retenido). Un fallo de red nunca detiene la aplicación.
- `src/ui/iot_panel.py`: página *Red IoT* con indicadores, gráfica de tráfico y registro de paquetes.
- `src/ui/theme.py` y `src/ui/widgets.py`: Paleta (contraste WCAG AA), tipografía y componentes reutilizables (`Card`, `MetricCard`, `NavButton`, `StatusDot`, `HandGlyph`, `SignalScope`).
- `src/main.py`: Interfaz CustomTkinter con barra lateral y páginas (`Operacion`, `Catalogo`, `Red`, `Ayuda`), osciloscopio de señal, métricas de FPS/confianza/latencia, selector de cámara, selector de los 4 modos (`texto`, `comandos`, `acciones`, `global`), barra de progreso de estabilización, editor de texto, exportación `.txt` UTF-8, copia al portapapeles y editor del catálogo JSON.
- `tests/`: `test_storage.py`, `test_classifier.py`, `test_debounce.py`, `test_signal_filter.py`, `test_iot.py`, `test_interpreter.py` (mockeando `pyautogui` para no pulsar teclas reales durante las pruebas).

## Reglas de Ingeniería
1. NUNCA bloquees el hilo principal de CustomTkinter con bucles `while` de OpenCV.
2. En `tests/test_interpreter.py`, usa `unittest.mock.patch` sobre `pyautogui` para probar el Modo Global sin disparar eventos reales de teclado en el sistema.
3. Todo cambio debe validar con `pytest -v` antes de finalizar.

## Modo Global (claves válidas)
El catálogo usa estos tokens para el modo global, traducidos internamente a teclas de `pyautogui`:
`KEY_SPACE`, `KEY_LEFT`, `KEY_RIGHT`, `KEY_ENTER`, `KEY_ESC`, `VOLUME_UP`, `VOLUME_DOWN`, `VOLUME_MUTE`.
