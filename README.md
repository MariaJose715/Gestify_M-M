# Gestify

Aplicación de escritorio en Python para **reconocer 8 gestos estáticos de la mano** con la webcam y convertirlos en texto, comandos de interfaz, acciones internas o teclas del sistema operativo.

- Procesamiento **100 % local** (sin nube, sin servidores, sin base de datos SQL).
- Detección de **21 landmarks** con MediaPipe.
- Clasificación geométrica invariante a escala y distancia.
- Interfaz **CustomTkinter** con vista previa, FPS, confianza y editor de catálogo.
- Persistencia atómica en JSON y exportación de texto UTF-8.

---

## 1. Requisitos

- Python **3.10 o superior** (probado con 3.13).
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

La aplicación abre la cámara automáticamente. Si no hay cámara o está ocupada, muestra el estado en rojo y permite reintentar.

Para abrir la interfaz sin iniciar la cámara (útil para pruebas):

```powershell
$env:GESTIFY_NO_AUTOSTART="1"
python -m src.main
```

## 4. Modos de operación

El selector de la pestaña **Operacion** cambia el modo activo. Cada gesto tiene una equivalencia distinta por modo.

### Modo Texto
Inserta el texto configurado en el editor, en la posición del cursor. Es el modo recomendado para demostrar la redacción.

Con 8 gestos no se escribe texto libre como con un teclado; el catálogo permite asignar palabras o caracteres. La configuración de fábrica permite componer, por ejemplo, `Hola mundo. Gestify!`.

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

En la pestaña **Catalogo** se pueden modificar las 4 equivalencias de cada gesto. Al guardar:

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
  → Normalización por muñeca y tamaño de palma
  → Clasificador geométrico (8 gestos + confianza)
  → Umbral ≥ 0.80
  → Estabilizador: 3 fotogramas
  → Cooldown: 1000 ms + edge-trigger
  → queue.Queue
  → Hilo principal de CustomTkinter (texto / comandos / acciones / global)
```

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
│   ├── main.py                    # GUI CustomTkinter
│   └── storage.py                 # JSON atómico y exportación UTF-8
├── tests/
│   ├── test_classifier.py
│   ├── test_debounce.py
│   ├── test_interpreter.py
│   └── test_storage.py
├── AGENTS.md
├── README.md
└── requirements.txt
```

## 8. Pruebas

```bash
pytest -v
```

La suite cubre:

- Los 8 gestos, la invariancia a escala/traslación, el umbral de confianza y los casos ambiguos.
- La estabilidad de 3 fotogramas, el cooldown y el rearmado por liberación.
- Los 4 modos del intérprete y el Modo Global con `pyautogui` simulado (no se envían teclas reales durante las pruebas).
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
- Usa el botón **Reintentar** si la cámara se desconecta.
- Revisa la pestaña **Ayuda** para consultar los tokens y las recomendaciones.

## 10. Privacidad

Los frames se procesan en memoria RAM y se descartan después de la inferencia. Gestify no guarda video, no abre conexiones de red y no envía datos biométricos a ningún servidor.
