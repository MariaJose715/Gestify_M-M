"""Pruebas de la mensajería MQTT, el analizador de tráfico y el publicador."""

import json

import pytest

from src.iot import (
    GesturePublisher,
    LocalBroker,
    MosquittoBroker,
    MQTTError,
    TrafficAnalyzer,
    create_bus,
    packet_size,
    topic_matches,
    validate_topic,
)
from src.iot.analyzer import percentile, wire_bytes
from src.iot.mqtt import remaining_length_bytes


# ------------------------------------------------------------- temas
@pytest.mark.parametrize("pattern,topic,expected", [
    ("gestify/+/gesto", "gestify/pc1/gesto", True),
    ("gestify/+/gesto", "gestify/pc1/estado", False),
    ("gestify/#", "gestify/pc1/gesto", True),
    ("gestify/#", "gestify", True),
    ("gestify/pc1", "gestify/pc1/gesto", False),
    ("gestify/pc1/gesto", "gestify/pc1/gesto", True),
    ("+/+", "a/b", True),
    ("+", "a/b", False),
])
def test_topic_matches(pattern, topic, expected):
    assert topic_matches(pattern, topic) is expected


@pytest.mark.parametrize("topic", ["", "a/#/b", "a/b#", "a/+b"])
def test_validate_topic_rejects_invalid_filters(topic):
    with pytest.raises(MQTTError):
        validate_topic(topic, allow_wildcards=True)


def test_validate_topic_rejects_wildcards_on_publish():
    with pytest.raises(MQTTError):
        validate_topic("gestify/+/gesto")


# --------------------------------------------------- tamaño de paquete
@pytest.mark.parametrize("value,size", [(0, 1), (127, 1), (128, 2), (16_383, 2),
                                        (16_384, 3), (2_097_152, 4)])
def test_remaining_length_bytes(value, size):
    assert remaining_length_bytes(value) == size


def test_packet_size_follows_mqtt_311():
    # tema "a/b" (3 B) + 2 B de longitud; carga de 10 B; QoS 0 -> 1 + 1 + 15
    assert packet_size("a/b", 10, qos=0) == 17
    # QoS 1 agrega el identificador de paquete (2 B)
    assert packet_size("a/b", 10, qos=1) == 19
    # carga grande: la longitud restante ocupa 2 bytes
    assert packet_size("a/b", 200, qos=0) == 1 + 2 + 5 + 200


def test_wire_bytes_counts_acknowledgements():
    base = packet_size("a/b", 10, 0)
    assert wire_bytes("a/b", 10, 0) == base
    assert wire_bytes("a/b", 10, 1) == packet_size("a/b", 10, 1) + 4
    assert wire_bytes("a/b", 10, 2) == packet_size("a/b", 10, 2) + 12


# ------------------------------------------------------- broker local
def test_local_broker_delivers_to_matching_subscribers():
    broker = LocalBroker()
    received = []
    broker.subscribe("gestify/+/gesto", received.append)
    broker.publish("gestify/pc1/gesto", b"hola", qos=1)
    broker.publish("gestify/pc1/estado", b"x")
    assert [m.payload for m in received] == [b"hola"]
    assert received[0].qos == 1


def test_local_broker_retained_messages():
    broker = LocalBroker()
    broker.publish("gestify/pc1/estado", b"en_linea", retain=True)
    late = []
    broker.subscribe("gestify/#", late.append)
    assert late and late[0].payload == b"en_linea"
    broker.publish("gestify/pc1/estado", b"", retain=True)
    assert broker.retained("gestify/pc1/estado") is None


def test_local_broker_rejects_invalid_qos():
    with pytest.raises(MQTTError):
        LocalBroker().publish("a", b"x", qos=3)


def test_mosquitto_only_allows_localhost():
    with pytest.raises(MQTTError):
        MosquittoBroker(host="broker.example.com")


def test_create_bus_falls_back_to_local(monkeypatch):
    def fail(*_args, **_kwargs):
        raise MQTTError("sin broker")
    monkeypatch.setattr("src.iot.mqtt.MosquittoBroker", fail)
    bus, error = create_bus(use_mosquitto=True)
    assert isinstance(bus, LocalBroker)
    assert error == "sin broker"
    assert create_bus(False)[1] is None


# ------------------------------------------------------- analizador
def test_analyzer_throughput_and_rate():
    analyzer = TrafficAnalyzer(window_s=10.0)
    for i in range(5):
        analyzer.record_publish("a/b", b"0123456789", qos=0, now=100.0 + i)
    stats = analyzer.snapshot(now=105.0)
    assert stats["published"] == 5
    assert stats["wire_bytes"] == 5 * 17
    assert stats["throughput_bps"] == pytest.approx(5 * 17 * 8 / 10.0)
    assert stats["msg_rate"] == pytest.approx(0.5)
    assert stats["efficiency"] == pytest.approx(50 / 85)


def test_analyzer_window_excludes_old_traffic():
    analyzer = TrafficAnalyzer(window_s=10.0)
    analyzer.record_publish("a/b", b"x", now=0.0)
    assert analyzer.snapshot(now=30.0)["throughput_bps"] == 0.0


def test_analyzer_latency_and_rfc3550_jitter():
    analyzer = TrafficAnalyzer()
    for latency in (10.0, 14.0, 10.0):
        analyzer.record_delivery("a/b", b"x", latency_ms=latency)
    stats = analyzer.snapshot()
    assert stats["latency_avg_ms"] == pytest.approx(34.0 / 3)
    # J1 = 0 + (4 - 0)/16 = 0.25 ; J2 = 0.25 + (4 - 0.25)/16
    assert stats["jitter_ms"] == pytest.approx(0.25 + 3.75 / 16)


def test_percentile_nearest_rank():
    assert percentile([], 0.95) == 0.0
    assert percentile(list(range(1, 101)), 0.95) == 95


def test_throughput_series_buckets():
    analyzer = TrafficAnalyzer()
    analyzer.record_publish("a/b", b"0123456789", now=99.5)
    analyzer.record_publish("a/b", b"0123456789", now=97.2)
    series = analyzer.throughput_series(buckets=5, now=100.0)
    assert series == [0, 0, 17, 0, 17]


# -------------------------------------------------------- publicador
def test_publisher_announces_status_and_publishes_json():
    broker = LocalBroker()
    analyzer = TrafficAnalyzer()
    publisher = GesturePublisher(broker, analyzer, client_id="pc1")
    assert json.loads(broker.retained("gestify/pc1/estado").payload)["estado"] == "en_linea"

    seen = []
    broker.subscribe("gestify/pc1/gesto", seen.append)
    publisher.publish_gesture("Victoria", "texto", "mundo", 0.912)
    event = json.loads(seen[0].payload)
    assert event["gesto"] == "Victoria" and event["accion"] == "mundo"
    assert event["confianza"] == 0.912 and event["seq"] == 1


def test_publisher_measures_round_trip_latency():
    analyzer = TrafficAnalyzer()
    publisher = GesturePublisher(LocalBroker(), analyzer)
    publisher.publish_gesture("OK", "acciones", None, 0.9)
    deliveries = [r for r in analyzer.recent() if r.direction == "SUB" and r.latency_ms is not None]
    assert len(deliveries) == 1
    assert deliveries[0].latency_ms >= 0
    assert analyzer.snapshot()["latency_avg_ms"] >= 0


def test_publisher_disabled_sends_nothing():
    analyzer = TrafficAnalyzer()
    publisher = GesturePublisher(LocalBroker(), analyzer)
    before = analyzer.published
    publisher.enabled = False
    assert publisher.publish_gesture("OK", "texto", ".", 0.9) is None
    assert analyzer.published == before


def test_publisher_switching_bus_marks_old_offline():
    old, new = LocalBroker(), LocalBroker()
    publisher = GesturePublisher(old, TrafficAnalyzer(), client_id="pc1")
    publisher.set_bus(new)
    assert json.loads(old.retained("gestify/pc1/estado").payload)["estado"] == "desconectado"
    assert json.loads(new.retained("gestify/pc1/estado").payload)["estado"] == "en_linea"
    publisher.close()
    assert publisher.bus is None
