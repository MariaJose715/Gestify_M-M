"""Publicación de los gestos reconocidos como eventos MQTT.

Temas (``<id>`` es el identificador del equipo, por defecto ``gestify-01``):

* ``gestify/<id>/gesto``  — un evento JSON por gesto (QoS 1).
* ``gestify/<id>/estado`` — ``en_linea`` / ``desconectado``, retenido (QoS 1),
  para que un suscriptor que llega tarde conozca el estado actual.

El publicador también se suscribe a sus propios temas. Así mide la latencia
de ida y vuelta de cada evento a través del broker, usando el número de
secuencia ``seq`` que viaja en la carga útil.
"""

from __future__ import annotations

import json
import threading
import time
from typing import Any

from src.iot.analyzer import TrafficAnalyzer
from src.iot.mqtt import TOPIC_ROOT, Message, MessageBus

EVENT_QOS = 1


class GesturePublisher:
    """Convierte gestos en mensajes MQTT y alimenta el analizador."""

    def __init__(self, bus: MessageBus, analyzer: TrafficAnalyzer,
                 client_id: str = "gestify-01") -> None:
        self.client_id = client_id
        self.analyzer = analyzer
        self.enabled = True
        self._seq = 0
        self._pending: dict[int, float] = {}
        self._lock = threading.Lock()
        self.bus: MessageBus | None = None
        self.set_bus(bus)

    @property
    def topic_events(self) -> str:
        return f"{TOPIC_ROOT}/{self.client_id}/gesto"

    @property
    def topic_status(self) -> str:
        return f"{TOPIC_ROOT}/{self.client_id}/estado"

    def set_bus(self, bus: MessageBus) -> None:
        """Cambia de broker: avisa la desconexión en el anterior."""

        if self.bus is not None:
            self._publish_status(False)
            self.bus.close()
        self.bus = bus
        with self._lock:
            self._pending.clear()
        bus.subscribe(f"{TOPIC_ROOT}/{self.client_id}/#", self._on_message)
        self._publish_status(True)

    def _publish(self, topic: str, data: dict[str, Any], retain: bool = False) -> Message:
        assert self.bus is not None
        payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        # Se registra antes de publicar: el broker local entrega de forma síncrona.
        self.analyzer.record_publish(topic, payload, EVENT_QOS)
        return self.bus.publish(topic, payload, qos=EVENT_QOS, retain=retain)

    def _publish_status(self, online: bool) -> None:
        self._publish(self.topic_status,
                      {"dispositivo": self.client_id,
                       "estado": "en_linea" if online else "desconectado"},
                      retain=True)

    def publish_gesture(self, gesture: str, mode: str, action: str | None,
                        confidence: float) -> Message | None:
        """Publica un gesto reconocido. Retorna None si la publicación está apagada."""

        if not self.enabled or self.bus is None:
            return None
        with self._lock:
            self._seq += 1
            seq = self._seq
            self._pending[seq] = time.perf_counter()
            if len(self._pending) > 500:  # mensajes que nunca volvieron
                self._pending.pop(next(iter(self._pending)))
        return self._publish(self.topic_events, {
            "seq": seq,
            "dispositivo": self.client_id,
            "gesto": gesture,
            "modo": mode,
            "accion": action or "NINGUNA",
            "confianza": round(float(confidence), 3),
            "ts": round(time.time(), 3),
        })

    def _on_message(self, message: Message) -> None:
        latency: float | None = None
        if message.topic == self.topic_events:
            try:
                seq = int(json.loads(message.payload.decode("utf-8"))["seq"])
            except (ValueError, KeyError, TypeError):
                seq = -1
            with self._lock:
                sent = self._pending.pop(seq, None)
            if sent is not None:
                latency = max(0.0, (message.timestamp - sent) * 1000.0)
        self.analyzer.record_delivery(message.topic, message.payload, message.qos, latency)

    def close(self) -> None:
        if self.bus is not None:
            self._publish_status(False)
            self.bus.close()
            self.bus = None
