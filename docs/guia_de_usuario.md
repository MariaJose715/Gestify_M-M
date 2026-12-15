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
2. Gestify abre con la cámara detenida. Pulsa **Iniciar cámara** y autoriza el acceso cuando lo pida. En la barra lateral, el estado **Cámara** debe pasar a *Activa*.
3. Si tienes varias cámaras, detén la cámara, pulsa **Detectar** y elige una en la lista.
4. Muestra un gesto y mantenlo quieto hasta que la barra de **Estabilidad** se llene.
5. Para repetir el mismo gesto, retira la mano del cuadro al menos 1 segundo y vuelve a mostrarlo.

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
| Texto | Escribir en el editor las palabras del vocabulario elegido (ver sección 6). |
| Comandos | Cambiar de página o enfocar el editor. |
| Acciones | Detener la cámara y copiar, limpiar o exportar el texto. Limpiar pide confirmación. |
| Global | Enviar teclas a otras aplicaciones, por ejemplo para pasar diapositivas o subir el volumen. Pide confirmación antes de activarse. |

## 6. Vocabularios: cambiar lo que escribe cada gesto

En la página **Vocabularios** puedes tener varios grupos de palabras y cambiar entre ellos según lo que quieras escribir. Por ejemplo, uno para saludar y otro para pedir ayuda.

1. Pulsa **Nuevo** y escribe un nombre; también puedes **Duplicar** uno existente.
2. Escribe la palabra o frase de cada gesto. Si dejas un gesto vacío, no escribe nada.
3. Pulsa **Guardar cambios** y después **Usar para escribir**.

También puedes cambiar de vocabulario desde **Operación**, en la lista *Vocabulario para Texto*. El vocabulario **Catálogo** usa la columna Texto de la página Catálogo. Gestify incluye dos ejemplos: *Saludos* y *Necesidades básicas*.

## 7. Personalizar el catálogo

1. Ve a **Catálogo**.
2. Cambia lo que hace cada gesto en cada modo. En Texto, `\n` es un salto de línea y `␠` un espacio.
3. Pulsa **Guardar catálogo** o `Ctrl+S`.

Un mismo comando, acción o tecla no puede repetirse dentro de un modo. **Restaurar fábrica** vuelve a los valores originales.

## 8. Atajos de teclado

| Atajo | Acción |
|-------|--------|
| `Ctrl+S` | Guardar el catálogo. |
| `Ctrl+E` | Exportar el texto a `.txt`. |
| `F5` | Iniciar o detener la cámara. |

## 9. Conectar otra aplicación (MQTT)

Gestify publica cada gesto reconocido en el tema `gestify/gestify-01/gesto`. Para recibirlos con un broker Mosquitto en el mismo equipo:

1. Instala Mosquitto y la librería del cliente: `pip install paho-mqtt`.
2. En **Red IoT**, elige **Mosquitto (localhost:1883)**.
3. Escucha los eventos desde una terminal:

```powershell
mosquitto_sub -t "gestify/#" -v
```

Cada mensaje es un JSON con el gesto, el modo, la acción ejecutada y la confianza. La página Red IoT muestra el throughput, la latencia, el jitter y la eficiencia del tráfico.

## 10. Solución de problemas

| Problema | Qué hacer |
|----------|-----------|
| La cámara no abre | Cierra otras aplicaciones que la usen (videollamadas) y pulsa **Reintentar**. |
| Hay varias cámaras y abre la incorrecta | Detén la cámara, pulsa **Detectar** y elige otra. |
| El gesto no se reconoce | Mejora la luz, acerca la mano y muestra la palma completa a la cámara. |
| El gesto cambia o parpadea | Verifica que el **Filtro One Euro** esté activo en la tarjeta *Señal*. |
| Un gesto se ejecuta dos veces | Retira la mano entre repeticiones. |
| No llegan mensajes a Mosquitto | Revisa que el servicio esté corriendo en el puerto 1883. |
| El catálogo no carga | Gestify avisa y restaura los valores de fábrica; la copia anterior queda como `.bak`. |
