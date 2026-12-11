"""Página «Red IoT»: publicación MQTT de los gestos y análisis del tráfico."""

from __future__ import annotations

import time
from typing import Callable

import customtkinter as ctk

from src.iot.analyzer import TrafficAnalyzer
from src.ui import theme as t
from src.ui.widgets import Card, MetricCard, TrafficChart

BROKER_LOCAL = "Broker local"
BROKER_MOSQUITTO = "Mosquitto (localhost:1883)"


def format_rate(bps: float) -> str:
    if bps >= 1_000_000:
        return f"{bps / 1_000_000:.2f} Mb/s"
    if bps >= 1_000:
        return f"{bps / 1_000:.1f} kb/s"
    return f"{bps:.0f} b/s"


def format_bytes(count: float) -> str:
    if count >= 1_048_576:
        return f"{count / 1_048_576:.2f} MB"
    if count >= 1024:
        return f"{count / 1024:.1f} kB"
    return f"{count:.0f} B"


class IoTPanel(ctk.CTkFrame):
    """Controles del bus MQTT, indicadores de red y registro de paquetes."""

    def __init__(
        self,
        master,
        analyzer: TrafficAnalyzer,
        topic_events: str,
        topic_status: str,
        on_toggle_publish: Callable[[bool], None],
        on_select_broker: Callable[[bool], None],
        on_send_test: Callable[[], None],
    ) -> None:
        super().__init__(master, fg_color="transparent")
        self.analyzer = analyzer
        self._on_select_broker = on_select_broker
        self._log_count = 0
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(4, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 14))
        header.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(header, text="Red IoT", font=t.font(24, "bold"), text_color=t.TEXT,
                     anchor="w").grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(
            header,
            text="Cada gesto reconocido se publica como evento MQTT para que otras aplicaciones "
                 "del equipo lo usen. El tráfico no sale de localhost.",
            font=t.font(13), text_color=t.MUTED, anchor="w", justify="left", wraplength=820,
        ).grid(row=1, column=0, sticky="w", pady=(2, 0))

        # Controles
        controls = Card(self)
        controls.grid(row=1, column=0, sticky="ew", pady=(0, 12))
        row = ctk.CTkFrame(controls, fg_color="transparent")
        row.grid(row=0, column=0, sticky="ew", padx=16, pady=14)
        row.grid_columnconfigure(2, weight=1)
        self.publish_switch = ctk.CTkSwitch(
            row, text="Publicar gestos", font=t.font(13, "bold"), text_color=t.TEXT,
            progress_color=t.ACCENT, command=lambda: on_toggle_publish(bool(self.publish_switch.get())),
        )
        self.publish_switch.grid(row=0, column=0, padx=(0, 18))
        self.publish_switch.select()
        self.broker_selector = ctk.CTkSegmentedButton(
            row, values=[BROKER_LOCAL, BROKER_MOSQUITTO], command=self._broker_changed,
            font=t.font(12), height=32, corner_radius=t.RADIUS_SMALL,
            fg_color=t.SURFACE_ALT, unselected_color=t.SURFACE_ALT,
            unselected_hover_color=t.SURFACE_HOVER, selected_color=t.ACCENT_STRONG,
            selected_hover_color=t.ACCENT_STRONG, text_color=t.TEXT,
        )
        self.broker_selector.grid(row=0, column=1)
        self.broker_selector.set(BROKER_LOCAL)
        t.secondary_button(row, "Enviar prueba", on_send_test, width=130).grid(
            row=0, column=3, sticky="e")

        topics = ctk.CTkFrame(controls, fg_color="transparent")
        topics.grid(row=1, column=0, sticky="ew", padx=16, pady=(0, 14))
        for column, (label, topic, detail) in enumerate((
            ("Eventos", topic_events, "QoS 1 · JSON"),
            ("Estado", topic_status, "QoS 1 · retenido"),
        )):
            ctk.CTkLabel(topics, text=label.upper(), font=t.font(10, "bold"),
                         text_color=t.SUBTLE).grid(row=0, column=column * 3, padx=(0, 8))
            ctk.CTkLabel(topics, text=f" {topic} ", font=t.mono(12), fg_color=t.BG,
                         corner_radius=6, text_color=t.ACCENT).grid(row=0, column=column * 3 + 1)
            ctk.CTkLabel(topics, text=detail, font=t.font(11), text_color=t.MUTED).grid(
                row=0, column=column * 3 + 2, padx=(8, 28))

        # Indicadores
        metrics = ctk.CTkFrame(self, fg_color="transparent")
        metrics.grid(row=2, column=0, sticky="ew", pady=(0, 12))
        metrics.grid_columnconfigure(tuple(range(5)), weight=1, uniform="m")
        self.m_messages = MetricCard(metrics, "Mensajes", "0", "publicados / entregados")
        self.m_throughput = MetricCard(metrics, "Throughput", "0 b/s", "ventana de 10 s")
        self.m_latency = MetricCard(metrics, "Latencia", "—", "ida y vuelta · p95 —")
        self.m_jitter = MetricCard(metrics, "Jitter", "—", "estimador RFC 3550")
        self.m_efficiency = MetricCard(metrics, "Eficiencia", "—", "carga útil / bytes en red")
        for column, card in enumerate((self.m_messages, self.m_throughput, self.m_latency,
                                       self.m_jitter, self.m_efficiency)):
            card.grid(row=0, column=column, sticky="ew", padx=(0 if column == 0 else 6, 0))

        chart = Card(self, title="Tráfico por segundo")
        chart.grid(row=3, column=0, sticky="ew", pady=(0, 12))
        self.chart = TrafficChart(chart, width=1000, height=110)
        self.chart.grid(row=chart.body_row, column=0, sticky="ew", padx=16, pady=(6, 14))

        log = Card(self, title="Registro de paquetes")
        log.grid(row=4, column=0, sticky="nsew")
        log.grid_rowconfigure(log.body_row, weight=1)
        self.log = ctk.CTkTextbox(log, font=t.mono(12), fg_color=t.BG, text_color=t.MUTED,
                                  border_width=0, corner_radius=t.RADIUS_SMALL, wrap="none")
        self.log.grid(row=log.body_row, column=0, sticky="nsew", padx=16, pady=(8, 16))
        for tag, color in (("pub", t.BLUE), ("sub", t.ACCENT), ("topic", t.TEXT),
                           ("lat", t.AMBER)):
            self.log.tag_config(tag, foreground=color)
        self.log.configure(state="disabled")

    def _broker_changed(self, value: str) -> None:
        self._on_select_broker(value == BROKER_MOSQUITTO)

    def set_broker(self, use_mosquitto: bool) -> None:
        self.broker_selector.set(BROKER_MOSQUITTO if use_mosquitto else BROKER_LOCAL)

    def refresh(self) -> None:
        stats = self.analyzer.snapshot()
        self.m_messages.set(f"{stats['published']:.0f} / {stats['delivered']:.0f}",
                            caption=f"{format_bytes(stats['wire_bytes'])} en total")
        self.m_throughput.set(format_rate(stats["throughput_bps"]),
                              caption=f"{stats['msg_rate']:.2f} msg/s · ventana 10 s")
        if stats["latency_avg_ms"] > 0:
            self.m_latency.set(f"{stats['latency_avg_ms']:.2f} ms",
                               caption=f"ida y vuelta · p95 {stats['latency_p95_ms']:.2f} ms")
            self.m_jitter.set(f"{stats['jitter_ms']:.2f} ms")
        if stats["wire_bytes"]:
            efficiency = stats["efficiency"]
            self.m_efficiency.set(f"{efficiency * 100:.0f} %",
                                  color=t.ACCENT if efficiency >= 0.6 else t.AMBER)
        self.chart.set_series(self.analyzer.throughput_series(buckets=40))
        self._refresh_log()

    def _refresh_log(self) -> None:
        records = self.analyzer.recent(80)
        total = int(self.analyzer.published + self.analyzer.delivered)
        if total == self._log_count:
            return
        self._log_count = total
        self.log.configure(state="normal")
        self.log.delete("1.0", "end")
        for record in reversed(records):
            clock = time.strftime("%H:%M:%S", time.localtime(record.wall_time))
            millis = int((record.wall_time % 1) * 1000)
            self.log.insert("end", f"{clock}.{millis:03d}  ")
            self.log.insert("end", f"{record.direction}  ", "pub" if record.direction == "PUB" else "sub")
            self.log.insert("end", f"{record.topic:<26}", "topic")
            self.log.insert("end", f"  QoS{record.qos}  {record.packet_bytes:>4} B  ")
            if record.latency_ms is not None:
                self.log.insert("end", f"{record.latency_ms:6.2f} ms  ", "lat")
            self.log.insert("end", f"{record.payload_preview}\n")
        self.log.configure(state="disabled")
