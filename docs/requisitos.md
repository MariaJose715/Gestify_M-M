# Especificación de requisitos — Gestify

Versión 1.0.0

## 1. Propósito

Este documento describe qué hace Gestify, con qué restricciones opera y cómo se verifica cada requisito. Los identificadores (`REQ-F-xxx`, `RNF-xxx`, `RN-xxx`) también aparecen en los comentarios del código, para rastrear cada requisito hasta su implementación.

## 2. Descripción del producto

Gestify es una aplicación de escritorio que reconoce 8 gestos estáticos de la mano con una webcam y los convierte en texto, comandos de la interfaz, acciones internas o teclas del sistema operativo. Está pensada para personas que no pueden usar el teclado y el mouse con comodidad, o que prefieren no hacerlo: movilidad reducida, lesiones por esfuerzo repetitivo, presentaciones o entornos donde no se puede tocar el equipo.

Todo el procesamiento ocurre en el equipo del usuario. El video nunca se guarda ni se transmite.

### 2.1 Usuarios

| Perfil | Necesidad principal |
|--------|---------------------|
| Usuario final | Escribir y ejecutar acciones con gestos, con retroalimentación clara. |
| Usuario con movilidad reducida | Un canal de entrada alternativo y una interfaz con alto contraste. |
| Configurador | Adaptar lo que hace cada gesto en cada modo. |
| Integrador | Recibir los gestos en otra aplicación del equipo mediante MQTT. |

### 2.2 Alcance

**Incluido**

- Captura de video local a 640×480.
- Reconocimiento de 8 gestos estáticos con umbral de confianza configurable.
- Cuatro modos de interpretación: Texto, Comandos, Acciones y Global.
- Catálogo editable, persistido en JSON, con restauración de fábrica.
- Exportación de texto `.txt` en UTF-8 y copia al portapapeles.
- Publicación de gestos como eventos MQTT hacia aplicaciones del mismo equipo, con análisis del tráfico.

**No incluido**

- Procesamiento en la nube o en servidores remotos.
- Reconocimiento de lengua de señas continua (secuencias dinámicas).
- Envío de datos fuera del equipo.

### 2.3 Restricciones

- Python 3.10 o superior; Windows 10/11, Linux de 64 bits o macOS 12+.
- Hardware de referencia: CPU Intel Core i3 / AMD Ryzen 3, 4 GB de RAM y webcam de 640×480 a 15 FPS. No requiere GPU.
- Iluminación frontal uniforme y la mano a 30–100 cm de la cámara.

## 3. Requisitos funcionales

### 3.1 Captura

| ID | Requisito | Criterio de aceptación |
|----|-----------|------------------------|
| REQ-F-001 | Vista previa en tiempo real | La vista previa se mantiene en ≥ 12 FPS. |
| REQ-F-002 | Iniciar y detener la captura | Detener libera el hilo de lectura en < 500 ms. |
| REQ-F-003 | Detectar y seleccionar cámaras | Al cambiar de cámara, el pipeline se reinicia en < 2 s. |
| REQ-F-004 | Liberar los recursos | Al cerrar, ningún proceso retiene la cámara. |
| REQ-F-005 | Detectar la desconexión | Si se desconecta la cámara, la aplicación pasa a pausa y alerta en ≤ 3 s. |
| REQ-F-006 | Indicador de estado | El indicador cambia de color: activa, pausada o error. |
| REQ-F-031 | Cierre seguro | Al cerrar se pide confirmación, se guarda la configuración y terminan los hilos. |

### 3.2 Detección y clasificación

| ID | Requisito | Criterio de aceptación |
|----|-----------|------------------------|
| REQ-F-007 | Extraer 21 landmarks | El esqueleto de la mano se dibuja sobre la vista previa. |
| REQ-F-008 | Clasificar 8 gestos | Se reconocen Mano Abierta, Puño Cerrado, Índice Arriba, Victoria, OK, Pulgar Arriba, Pulgar Abajo y Pellizco. |
| REQ-F-009 | Umbral de confianza | Con confianza < 0,80 el resultado es «No identificado» y no se ejecuta nada. |
| REQ-F-010 | Estabilidad temporal | El gesto debe repetirse en 3 fotogramas consecutivos. |
| REQ-F-011 | Mostrar gesto y confianza | La interfaz muestra el nombre del gesto y el porcentaje de confianza. |
| REQ-F-012 | Enfriamiento | Mantener un gesto 5 s lo ejecuta una sola vez por ciclo (1000 ms por defecto). |
| REQ-F-034 | Filtro de señal | Las coordenadas se suavizan con un filtro One Euro, que se puede activar o desactivar en vivo. La interfaz muestra la reducción de ruido en dB. |

### 3.3 Interpretación

| ID | Requisito | Criterio de aceptación |
|----|-----------|------------------------|
| REQ-F-013 | Seleccionar el modo | El cambio de modo aplica de inmediato las equivalencias del modo nuevo. |
| REQ-F-014 | Modo Texto | El gesto inserta el carácter o la palabra configurada. |
| REQ-F-015 | Editor de texto | El texto se acumula en un editor que también admite edición manual. |
| REQ-F-016 | Copiar al portapapeles | El texto queda disponible para pegarlo en otras aplicaciones. |
| REQ-F-017 | Limpiar el texto | El editor queda vacío. |
| REQ-F-018 | Exportar `.txt` | El archivo se guarda en UTF-8 y conserva las tildes. |
| REQ-F-019 | Modo Comandos | Los gestos cambian de página o enfocan el editor. |
| REQ-F-020 | Modo Acciones | Los gestos pausan o reanudan la cámara, copian, limpian o exportan el texto. |
| REQ-F-035 | Modo Global | Los gestos envían teclas al sistema operativo (diapositivas, volumen). Activarlo requiere confirmación. |
| REQ-F-021 | Retroalimentación visual | El borde de la vista previa destella en verde al ejecutar un gesto. |
| REQ-F-022 | Bloqueo durante la edición | Los gestos de comandos y acciones se ignoran mientras se edita el catálogo o un vocabulario. |
| REQ-F-036 | Vocabularios de texto | El usuario crea, renombra, duplica y elimina vocabularios con un texto por gesto, y elige cuál usa el modo Texto. El catálogo sigue disponible como vocabulario predeterminado. |

### 3.4 Catálogo

| ID | Requisito | Criterio de aceptación |
|----|-----------|------------------------|
| REQ-F-023 | Consultar el catálogo | Se muestran los 8 gestos con sus equivalencias en cada modo. |
| REQ-F-024 | Detalle del gesto | Una ventana muestra la postura de referencia de cada dedo y las equivalencias. |
| REQ-F-025 | Editar las equivalencias | Los cambios se reflejan al guardar. |
| REQ-F-026 | Validar la unicidad | Se rechazan los comandos, acciones o teclas repetidos dentro de un modo. |
| REQ-F-027 | Persistencia en JSON | Los cambios se mantienen después de reiniciar. |
| REQ-F-028 | Restaurar de fábrica | El catálogo vuelve a los valores predeterminados. |

### 3.5 Integración IoT

| ID | Requisito | Criterio de aceptación |
|----|-----------|------------------------|
| REQ-F-032 | Publicar gestos por MQTT | Cada gesto reconocido se publica como JSON en `gestify/<id>/gesto`, con QoS 1. El estado del equipo se publica retenido en `gestify/<id>/estado`. |
| REQ-F-033 | Analizar el tráfico | Se muestran mensajes, throughput, latencia de ida y vuelta (media y p95), jitter y eficiencia del protocolo. |

### 3.6 Ayuda y errores

| ID | Requisito | Criterio de aceptación |
|----|-----------|------------------------|
| REQ-F-029 | Notificar los errores | Si el JSON está dañado, se avisa al usuario y se cargan valores seguros. |
| REQ-F-030 | Guía integrada | La página Ayuda explica la postura, la distancia y cada gesto. |

## 4. Interfaces externas

| ID | Interfaz | Detalle |
|----|----------|---------|
| REQ-I-001 | Cámara | `cv2.VideoCapture` (DirectShow, V4L2 o AVFoundation), 640×480. |
| REQ-I-002 | Interfaz gráfica | CustomTkinter, ventana de al menos 1240×800, tema oscuro. |
| REQ-I-003 | Portapapeles | `pyperclip`, con Tkinter como respaldo. |
| REQ-I-004 | Sistema de archivos | `gestures_config.json` y `vocabularios.json` con escritura atómica; exportación `.txt` en UTF-8. |
| REQ-I-005 | Mensajería | MQTT 3.1.1: broker interno o Mosquitto en `localhost:1883` mediante `paho-mqtt`. |

## 5. Requisitos no funcionales

| ID | Atributo | Requisito |
|----|----------|-----------|
| RNF-001 | Rendimiento | ≥ 12 FPS en CPU. |
| RNF-002 | Latencia | Del gesto estable a la acción: ≤ 1,5 s. La interfaz muestra la medición. |
| RNF-003 | Arranque | Interfaz y modelo listos en ≤ 5 s. |
| RNF-004 | Precisión | Confianza mínima de 0,80; falsos positivos en transiciones ≤ 10 %. |
| RNF-005 | Estabilidad | 30 minutos de uso continuo sin crecimiento de memoria > 5 %. |
| RNF-006 | Privacidad | El video vive solo en RAM. Por la red solo viajan eventos de gesto, sin imágenes y solo hacia `localhost`. |
| RNF-007 | Accesibilidad | Funciones operables con teclado (Tab, flechas, Enter). |
| RNF-008 | Contraste | Texto con contraste ≥ 4,5:1 (WCAG 2.1 AA). |
| RNF-009 | Mantenibilidad | Módulos por capas, docstrings y PEP 8. |
| RNF-010 | Portabilidad | Windows, Linux y macOS sin cambios en el código. |

## 6. Reglas de negocio

| ID | Regla |
|----|-------|
| RN-001 | No se ejecuta ningún gesto con confianza < 0,80. |
| RN-002 | Los gestos se interpretan solo en el modo activo. |
| RN-003 | El catálogo se valida antes de sobrescribir el archivo. |
| RN-004 | No se repiten comandos, acciones ni teclas dentro de un mismo modo. |
| RN-005 | Los fotogramas se descartan después de la inferencia. |
| RN-006 | Un gesto es válido tras 3 fotogramas estables y respetando el enfriamiento de 1000 ms. |

## 7. Verificación

La suite de `pytest` (`tests/`) verifica automáticamente los requisitos de clasificación, estabilidad, interpretación, persistencia, filtro de señal y mensajería. Los requisitos de rendimiento (RNF-001, RNF-002) se observan en vivo en las métricas de la página Operación.
