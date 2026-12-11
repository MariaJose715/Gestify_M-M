# Guía de usuario — Gestify

## 1. Antes de empezar

- Una webcam integrada o USB.
- Un lugar con luz frontal; evita tener una ventana detrás.
- La mano a una distancia de 30 a 100 cm de la cámara.

## 2. Instalación

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

En Linux o macOS, activa el entorno con `source .venv/bin/activate`.

## 3. Primer uso

1. Abre Gestify con `python -m src.main`.
2. La cámara se inicia sola. En la barra lateral, el estado **Cámara** debe decir *Activa*.
3. Si tienes varias cámaras, pausa la cámara, pulsa **Detectar** y elige una en la lista.
4. Muestra un gesto y mantenlo quieto hasta que la barra de **Estabilidad** se llene.
5. Para repetir el mismo gesto, retira la mano y vuelve a mostrarlo.

## 4. Los 8 gestos

| Gesto | Cómo hacerlo |
|-------|--------------|
| Mano Abierta | Todos los dedos extendidos y separados. |
| Puño Cerrado | Todos los dedos flexionados hacia la palma. |
| Índice Arriba | Solo el índice extendido hacia arriba. |
| Victoria | Índice y medio extendidos y separados. |
| OK | Pulgar e índice forman un círculo; el resto extendido. |
| Pulgar Arriba | Puño con el pulgar apuntando hacia arriba. |
| Pulgar Abajo | Puño con el pulgar apuntando hacia abajo. |
| Pellizco | Pulgar e índice juntos; el resto flexionado. |

En **Catálogo**, el botón **Ver** de cada gesto muestra la posición de cada dedo.

## 5. Modos

| Modo | Para qué sirve |
|------|----------------|
| Texto | Escribir palabras o caracteres en el editor. |
| Comandos | Cambiar de página o enfocar el editor. |
| Acciones | Pausar la cámara y copiar, limpiar o exportar el texto. |
| Global | Enviar teclas a otras aplicaciones, por ejemplo para pasar diapositivas o subir el volumen. Pide confirmación antes de activarse. |

## 6. Personalizar el catálogo

1. Ve a **Catálogo**.
2. Cambia lo que hace cada gesto en cada modo. En Texto, `\n` es un salto de línea y `␠` un espacio.
3. Pulsa **Guardar catálogo** o `Ctrl+S`.

Un mismo comando, acción o tecla no puede repetirse dentro de un modo. **Restaurar fábrica** vuelve a los valores originales.

## 7. Atajos de teclado

| Atajo | Acción |
|-------|--------|
| `Ctrl+S` | Guardar el catálogo. |
| `Ctrl+E` | Exportar el texto a `.txt`. |
| `F5` | Pausar o reanudar la cámara. |

## 8. Conectar otra aplicación (MQTT)

Gestify publica cada gesto reconocido en el tema `gestify/gestify-01/gesto`. Para recibirlos con un broker Mosquitto en el mismo equipo:

1. Instala Mosquitto y la librería del cliente: `pip install paho-mqtt`.
2. En **Red IoT**, elige **Mosquitto (localhost:1883)**.
3. Escucha los eventos desde una terminal:

```powershell
mosquitto_sub -t "gestify/#" -v
```

Cada mensaje es un JSON con el gesto, el modo, la acción ejecutada y la confianza. La página Red IoT muestra el throughput, la latencia, el jitter y la eficiencia del tráfico.

## 9. Solución de problemas

| Problema | Qué hacer |
|----------|-----------|
| La cámara no abre | Cierra otras aplicaciones que la usen (videollamadas) y pulsa **Reintentar**. |
| Hay varias cámaras y abre la incorrecta | Pausa la cámara, pulsa **Detectar** y elige otra. |
| El gesto no se reconoce | Mejora la luz, acerca la mano y muestra la palma completa a la cámara. |
| El gesto cambia o parpadea | Verifica que el **Filtro One Euro** esté activo en la tarjeta *Señal*. |
| Un gesto se ejecuta dos veces | Retira la mano entre repeticiones. |
| No llegan mensajes a Mosquitto | Revisa que el servicio esté corriendo en el puerto 1883. |
| El catálogo no carga | Gestify avisa y restaura los valores de fábrica; la copia anterior queda como `.bak`. |
