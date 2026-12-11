"""Mensajería MQTT para publicar los gestos reconocidos.

Gestify puede enviar cada gesto como un evento MQTT para que otras
aplicaciones del mismo equipo (un tablero, un lector de pantalla, un control
de presentaciones) reaccionen a él. Hay dos implementaciones del bus:

* ``LocalBroker``: broker en memoria, sin dependencias. Implementa los temas
  jerárquicos, los comodines ``+`` y ``#`` y los mensajes retenidos.
* ``MosquittoBroker``: cliente ``paho-mqtt`` hacia un broker real. Solo acepta
  ``localhost`` para cumplir la restricción de procesamiento 100 % local.

``packet_size`` calcula el tamaño real en bytes de un paquete PUBLISH según la
especificación MQTT 3.1.1 (sección 3.3). El analizador de tráfico lo usa para
medir la sobrecarga del protocolo.
"""

from __future__ import annotations

import threading
import time
import uuid
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Callable

TOPIC_ROOT = "gestify"
LOCAL_HOSTS = frozenset({"localhost", "127.0.0.1", "::1"})
DEFAULT_PORT = 1883

# Tamaño de los paquetes de confirmación (cabecera fija 2 B + id de paquete 2 B).
ACK_BYTES = 4
ACK_PACKETS_BY_QOS = {0: 0, 1: 1, 2: 3}  # QoS 1: PUBACK; QoS 2: PUBREC, PUBREL, PUBCOMP


class MQTTError(Exception):
    """Error de configuración o de conexión del bus MQTT."""


@dataclass(frozen=True)
class Message:
    """Mensaje MQTT tal como lo ve la aplicación."""

    topic: str
    payload: bytes
    qos: int = 0
    retain: bool = False
    timestamp: float = field(default_factory=time.perf_counter)


Callback = Callable[[Message], None]


def validate_topic(topic: str, allow_wildcards: bool = False) -> None:
    """Valida un nombre de tema (publicación) o un filtro (suscripción)."""

    if not isinstance(topic, str) or not topic:
        raise MQTTError("El tema no puede estar vacío.")
    if len(topic.encode("utf-8")) > 65535:
        raise MQTTError("El tema supera 65535 bytes.")
    levels = topic.split("/")
    for index, level in enumerate(levels):
        if not allow_wildcards and ("+" in level or "#" in level):
            raise MQTTError("Los comodines + y # solo se permiten al suscribirse.")
        if "#" in level and (level != "#" or index != len(levels) - 1):
            raise MQTTError("'#' debe ocupar todo el último nivel del filtro.")
        if "+" in level and level != "+":
            raise MQTTError("'+' debe ocupar un nivel completo.")


def topic_matches(pattern: str, topic: str) -> bool:
    """True si ``topic`` coincide con el filtro ``pattern`` (con + y #)."""

    pattern_levels = pattern.split("/")
    topic_levels = topic.split("/")
    for index, level in enumerate(pattern_levels):
        if level == "#":
            return True
        if index >= len(topic_levels):
            return False
        if level != "+" and level != topic_levels[index]:
            return False
    return len(pattern_levels) == len(topic_levels)


def remaining_length_bytes(value: int) -> int:
    """Bytes que ocupa el campo «Remaining Length» (entero de longitud variable)."""

    if value < 0:
        raise ValueError("La longitud no puede ser negativa.")
    for size, limit in enumerate((128, 16_384, 2_097_152, 268_435_456), start=1):
        if value < limit:
            return size
    raise ValueError("El paquete supera el tamaño máximo de MQTT (256 MB).")


def packet_size(topic: str, payload_len: int, qos: int = 0) -> int:
    """Tamaño en bytes de un paquete PUBLISH de MQTT 3.1.1.

    cabecera fija (1 B + longitud variable) + longitud del tema (2 B) + tema
    + identificador de paquete (2 B, solo QoS > 0) + carga útil.
    """

    variable_header = 2 + len(topic.encode("utf-8")) + (2 if qos > 0 else 0)
    remaining = variable_header + payload_len
    return 1 + remaining_length_bytes(remaining) + remaining


class MessageBus(ABC):
    """Interfaz común de los buses de mensajes."""

    name = "bus"

    @abstractmethod
    def subscribe(self, pattern: str, callback: Callback) -> None:
        """Registra ``callback`` para los temas que coinciden con ``pattern``."""

    @abstractmethod
    def publish(self, topic: str, payload: bytes, qos: int = 0, retain: bool = False) -> Message:
        """Publica un mensaje y lo retorna."""

    def close(self) -> None:
        """Libera los recursos del bus."""


class LocalBroker(MessageBus):
    """Broker MQTT en memoria, con entrega síncrona y mensajes retenidos."""

    name = "Broker local"

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._subscriptions: list[tuple[str, Callback]] = []
        self._retained: dict[str, Message] = {}

    def subscribe(self, pattern: str, callback: Callback) -> None:
        validate_topic(pattern, allow_wildcards=True)
        with self._lock:
            self._subscriptions.append((pattern, callback))
            retained = [m for t, m in self._retained.items() if topic_matches(pattern, t)]
        for message in retained:
            callback(message)

    def publish(self, topic: str, payload: bytes, qos: int = 0, retain: bool = False) -> Message:
        validate_topic(topic)
        if qos not in (0, 1, 2):
            raise MQTTError("QoS debe ser 0, 1 o 2.")
        message = Message(topic, bytes(payload), qos, retain)
        with self._lock:
            if retain:
                if payload:
                    self._retained[topic] = message
                else:
                    self._retained.pop(topic, None)  # carga vacía borra el retenido
            targets = [cb for pattern, cb in self._subscriptions if topic_matches(pattern, topic)]
        for callback in targets:
            callback(Message(topic, message.payload, qos, retain, time.perf_counter()))
        return message

    def retained(self, topic: str) -> Message | None:
        with self._lock:
            return self._retained.get(topic)

    def close(self) -> None:
        with self._lock:
            self._subscriptions.clear()


class MosquittoBroker(MessageBus):
    """Cliente paho-mqtt hacia un broker en el mismo equipo."""

    name = "Mosquitto"

    def __init__(self, host: str = "localhost", port: int = DEFAULT_PORT,
                 timeout: float = 2.0) -> None:
        if host not in LOCAL_HOSTS:
            raise MQTTError("Por privacidad solo se permite un broker en localhost.")
        try:
            import paho.mqtt.client as mqtt
        except ImportError as exc:
            raise MQTTError("Instala paho-mqtt para usar Mosquitto: pip install paho-mqtt") from exc

        client_id = f"gestify-{uuid.uuid4().hex[:8]}"
        try:
            client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=client_id)
        except AttributeError:  # paho-mqtt 1.x
            client = mqtt.Client(client_id=client_id)

        self._lock = threading.Lock()
        self._subscriptions: list[tuple[str, Callback]] = []
        self._connected = threading.Event()
        self._client = client
        self.name = f"Mosquitto {host}:{port}"

        def on_connect(_client, _userdata, _flags, reason_code, *_args) -> None:
            if not getattr(reason_code, "is_failure", bool(reason_code)):
                self._connected.set()

        client.on_connect = on_connect
        client.on_message = self._on_message
        try:
            client.connect(host, port, keepalive=30)
        except OSError as exc:
            raise MQTTError(f"No hay un broker escuchando en {host}:{port}.") from exc
        client.loop_start()
        if not self._connected.wait(timeout):
            client.loop_stop()
            raise MQTTError(f"El broker en {host}:{port} no respondió.")

    def _on_message(self, _client, _userdata, raw) -> None:
        message = Message(raw.topic, bytes(raw.payload), raw.qos, bool(raw.retain))
        with self._lock:
            targets = [cb for p, cb in self._subscriptions if topic_matches(p, raw.topic)]
        for callback in targets:
            callback(message)

    def subscribe(self, pattern: str, callback: Callback) -> None:
        validate_topic(pattern, allow_wildcards=True)
        with self._lock:
            self._subscriptions.append((pattern, callback))
        self._client.subscribe(pattern, qos=1)

    def publish(self, topic: str, payload: bytes, qos: int = 0, retain: bool = False) -> Message:
        validate_topic(topic)
        message = Message(topic, bytes(payload), qos, retain)
        self._client.publish(topic, payload, qos=qos, retain=retain)
        return message

    def close(self) -> None:
        try:
            self._client.loop_stop()
            self._client.disconnect()
        except Exception:
            pass


def create_bus(use_mosquitto: bool = False, host: str = "localhost",
               port: int = DEFAULT_PORT) -> tuple[MessageBus, str | None]:
    """Crea el bus pedido; si Mosquitto falla, retorna el local y el motivo."""

    if not use_mosquitto:
        return LocalBroker(), None
    try:
        return MosquittoBroker(host, port), None
    except MQTTError as exc:
        return LocalBroker(), str(exc)
