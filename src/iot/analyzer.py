"""Analizador del tráfico MQTT generado por Gestify.

Registra cada paquete publicado y recibido y calcula indicadores de red:

* **Throughput**: bits por segundo en una ventana deslizante.
* **Tasa de mensajes**: mensajes por segundo en la misma ventana.
* **Latencia** de ida y vuelta (publicación → entrega al suscriptor), media
  y percentil 95.
* **Jitter**: estimador de RFC 3550 (sección 6.4.1),
  ``J = J + (|D| - J) / 16``, donde ``D`` es la diferencia entre dos
  latencias consecutivas.
* **Eficiencia del protocolo**: bytes de carga útil / bytes en el cable,
  contando cabeceras MQTT y paquetes de confirmación según el QoS.
"""

from __future__ import annotations

import math
import threading
import time
from collections import deque
from dataclasses import dataclass

from src.iot.mqtt import ACK_BYTES, ACK_PACKETS_BY_QOS, packet_size


@dataclass(frozen=True)
class TrafficRecord:
    """Un paquete visto por el analizador."""

    wall_time: float
    direction: str  # "PUB" o "SUB"
    topic: str
    packet_bytes: int
    payload_bytes: int
    qos: int
    latency_ms: float | None = None
    payload_preview: str = ""


def wire_bytes(topic: str, payload_len: int, qos: int) -> int:
    """Bytes en el cable de una publicación, con sus confirmaciones."""

    return packet_size(topic, payload_len, qos) + ACK_PACKETS_BY_QOS.get(qos, 0) * ACK_BYTES


def percentile(values: list[float], fraction: float) -> float:
    """Percentil por el método del rango más cercano."""

    if not values:
        return 0.0
    ordered = sorted(values)
    rank = math.ceil(fraction * len(ordered))  # rango = ⌈p·N⌉
    index = max(0, min(len(ordered) - 1, rank - 1))
    return ordered[index]


class TrafficAnalyzer:
    """Acumula estadísticas de tráfico; seguro entre hilos."""

    def __init__(self, window_s: float = 10.0, history: int = 300) -> None:
        if window_s <= 0:
            raise ValueError("La ventana debe ser mayor que 0.")
        self.window_s = float(window_s)
        self._lock = threading.Lock()
        self._records: deque[TrafficRecord] = deque(maxlen=history)
        self._events: deque[tuple[float, int]] = deque()
        self._latencies: deque[float] = deque(maxlen=200)
        self.reset()

    def reset(self) -> None:
        with self._lock:
            self._records.clear()
            self._events.clear()
            self._latencies.clear()
            self.published = 0
            self.delivered = 0
            self.total_wire_bytes = 0
            self.total_payload_bytes = 0
            self.jitter_ms = 0.0
            self._last_latency: float | None = None

    # --------------------------------------------------------- registro
    def _add(self, record: TrafficRecord, now: float) -> None:
        wire = wire_bytes(record.topic, record.payload_bytes, record.qos)
        self._records.append(record)
        self._events.append((now, wire))
        self.total_wire_bytes += wire
        self.total_payload_bytes += record.payload_bytes
        horizon = now - max(self.window_s, 60.0)
        while self._events and self._events[0][0] < horizon:
            self._events.popleft()

    def record_publish(self, topic: str, payload: bytes, qos: int = 0,
                       now: float | None = None) -> TrafficRecord:
        now = time.perf_counter() if now is None else now
        record = TrafficRecord(time.time(), "PUB", topic, packet_size(topic, len(payload), qos),
                               len(payload), qos, None, _preview(payload))
        with self._lock:
            self.published += 1
            self._add(record, now)
        return record

    def record_delivery(self, topic: str, payload: bytes, qos: int = 0,
                        latency_ms: float | None = None,
                        now: float | None = None) -> TrafficRecord:
        now = time.perf_counter() if now is None else now
        record = TrafficRecord(time.time(), "SUB", topic, packet_size(topic, len(payload), qos),
                               len(payload), qos, latency_ms, _preview(payload))
        with self._lock:
            self.delivered += 1
            self._add(record, now)
            if latency_ms is not None:
                self._latencies.append(latency_ms)
                if self._last_latency is not None:
                    diff = abs(latency_ms - self._last_latency)
                    self.jitter_ms += (diff - self.jitter_ms) / 16.0
                self._last_latency = latency_ms
        return record

    # -------------------------------------------------------- consultas
    def snapshot(self, now: float | None = None) -> dict[str, float]:
        now = time.perf_counter() if now is None else now
        with self._lock:
            start = now - self.window_s
            window = [(t, b) for t, b in self._events if t >= start]
            latencies = list(self._latencies)
            wire, payload = self.total_wire_bytes, self.total_payload_bytes
            snapshot = {
                "published": float(self.published),
                "delivered": float(self.delivered),
                "wire_bytes": float(wire),
                "payload_bytes": float(payload),
                "jitter_ms": self.jitter_ms,
            }
        snapshot["throughput_bps"] = sum(b for _, b in window) * 8.0 / self.window_s
        snapshot["msg_rate"] = len(window) / self.window_s
        snapshot["latency_avg_ms"] = sum(latencies) / len(latencies) if latencies else 0.0
        snapshot["latency_p95_ms"] = percentile(latencies, 0.95)
        snapshot["efficiency"] = payload / wire if wire else 0.0
        return snapshot

    def recent(self, count: int = 50) -> list[TrafficRecord]:
        with self._lock:
            return list(self._records)[-count:]

    def throughput_series(self, buckets: int = 30, bucket_s: float = 1.0,
                          now: float | None = None) -> list[int]:
        """Bytes por intervalo para los últimos ``buckets`` intervalos."""

        now = time.perf_counter() if now is None else now
        series = [0] * buckets
        with self._lock:
            events = list(self._events)
        for t, size in events:
            age = now - t
            if 0 <= age < buckets * bucket_s:
                series[buckets - 1 - int(age // bucket_s)] += size
        return series


def _preview(payload: bytes, limit: int = 90) -> str:
    text = payload.decode("utf-8", errors="replace")
    return text if len(text) <= limit else text[: limit - 1] + "…"
