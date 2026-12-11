# Historial de cambios

Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y versionado semántico.

## [Sin publicar]

### Agregado
- Página Vocabularios: varios conjuntos de palabras por gesto para el modo Texto, editables a mano y activables desde Operación. Incluye los ejemplos «Saludos» y «Necesidades básicas».
- Atajos de teclado: Ctrl+S guarda el catálogo, Ctrl+E exporta el texto y F5 pausa o reanuda la cámara.

## [1.0.0] — 2026-12

### Agregado
- Reconocimiento de 8 gestos estáticos con MediaPipe y un clasificador geométrico invariante a escala.
- Cuatro modos de interpretación: Texto, Comandos, Acciones y Global.
- Filtro One Euro sobre los landmarks, con medición de la reducción de ruido en dB y un interruptor en vivo.
- Osciloscopio de confianza y estabilidad frente al umbral de decisión.
- Métricas en vivo: fotogramas por segundo, confianza y latencia gesto → acción.
- Selector de cámara con detección automática de dispositivos.
- Catálogo editable con listas desplegables, validación de duplicados y ventana de detalle por gesto.
- Publicación de gestos como eventos MQTT (broker interno o Mosquitto en localhost).
- Página Red IoT: throughput, latencia de ida y vuelta, jitter (RFC 3550), eficiencia del protocolo y registro de paquetes.
- Persistencia atómica en JSON, recuperación ante archivos dañados y exportación de texto en UTF-8.
- Destello visual al ejecutar un gesto, bloqueo de gestos durante la edición y confirmación al cerrar.
