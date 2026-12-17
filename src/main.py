"""Punto de entrada e interfaz gráfica de Gestify.

La GUI corre en el hilo principal de Tkinter. Todo el procesamiento de video
ocurre en ``CameraWorker`` y se comunica mediante ``queue.Queue``; la interfaz
solo consume frames y eventos con ``after()``.

Organización de la ventana:

* Barra lateral: navegación entre páginas y estado de la cámara y del filtro.
* Operación: video, osciloscopio de la señal, métricas en vivo, selector de
  modo y editor de texto.
* Catálogo: equivalencias de los 8 gestos en los 4 modos.
* Vocabularios: palabras por gesto para el modo Texto, editadas a mano.
* Red IoT: publicación MQTT de los gestos y análisis del tráfico.
* Ayuda: guía de uso.
"""

from __future__ import annotations

import queue
import threading
import time
import tkinter as tk
from copy import deepcopy
from tkinter import filedialog, messagebox
from typing import Any, Callable

import customtkinter as ctk
from PIL import Image

try:
    import pyperclip
except Exception:  # pragma: no cover - depende del entorno
    pyperclip = None  # type: ignore[assignment]

from src.camera import CameraWorker, STATUS_CAPTURING, STATUS_ERROR, STATUS_INIT
from src.classifier import NO_GESTURE
from src.interpreter import (
    GlobalShortcutError,
    Interpreter,
    InterpreterError,
    MODES,
    VALID_ACTIONS,
    VALID_COMMANDS,
    VALID_GLOBAL_ACTIONS,
)
from src.vocabularies import VocabularyError, VocabularyStore
from src.storage import (
    ConfigError,
    export_text,
    load_config,
    restore_defaults,
    save_config,
    validate_config,
)
from src.iot import GesturePublisher, LocalBroker, TrafficAnalyzer, create_bus
from src.ui import theme as t
from src.ui.iot_panel import IoTPanel
from src.ui.vocab_panel import VocabularyPanel
from src.ui.widgets import (
    FINGER_NAMES,
    FINGER_STATE_TEXT,
    GESTURE_GLYPHS,
    Card,
    HandGlyph,
    MetricCard,
    NavButton,
    SignalScope,
    StatusDot,
)

MODE_LABELS = {
    "Texto": "texto",
    "Comandos": "comandos",
    "Acciones": "acciones",
    "Global": "global",
}
MODE_NAMES = {value: key for key, value in MODE_LABELS.items()}

MODE_HINTS = {
    "texto": "Los gestos escriben las palabras del vocabulario elegido en el editor.",
    "comandos": "Los gestos navegan entre las páginas y enfocan el editor.",
    "acciones": "Los gestos detienen la cámara y copian, limpian o exportan el texto.",
    "global": "Los gestos envían teclas reales al sistema operativo (diapositivas, "
              "volumen). Puede afectar otras aplicaciones.",
}

PAGES = ("Operacion", "Catalogo", "Vocabularios", "Red", "Ayuda")
PAGE_NAV = {
    "Operacion": ("Operación", "Cámara y modos"),
    "Catalogo": ("Catálogo", "Equivalencias"),
    "Vocabularios": ("Vocabularios", "Palabras por gesto"),
    "Red": ("Red IoT", "MQTT y tráfico"),
    "Ayuda": ("Ayuda", "Guía de uso"),
}
IDLE_PREVIEW_TEXT = "Cámara detenida\nPulsa «Iniciar cámara» para empezar"
CAMERA_STATE_TEXT = {
    "Iniciando": "Iniciando",
    "Capturando": "Activa",
    "Pausado": "Detenida",
    "Error": "Error",
}
GESTURE_DESCRIPTIONS = {
    "Mano Abierta": "Todos los dedos extendidos y separados.",
    "Puno Cerrado": "Todos los dedos flexionados hacia la palma.",
    "Indice Arriba": "Solo el índice extendido hacia arriba.",
    "Victoria": "Índice y medio extendidos y separados.",
    "OK": "Pulgar e índice forman un círculo; el resto extendido.",
    "Pulgar Arriba": "Puño con el pulgar apuntando hacia arriba.",
    "Pulgar Abajo": "Puño con el pulgar apuntando hacia abajo.",
    "Pellizco": "Pulgar e índice juntos; el resto flexionado.",
}
LATENCY_LIMIT_MS = 1500.0  # REQ-NFR-001


class GestifyApp(ctk.CTk):
    """Ventana principal de Gestify."""

    def __init__(self) -> None:
        super().__init__()
        ctk.set_appearance_mode("dark")

        self.title("Gestify · Escritura y control por gestos")
        self.geometry("1340x840")
        self.minsize(1240, 800)
        self.configure(fg_color=t.BG)

        self.frame_queue: queue.Queue = queue.Queue(maxsize=1)
        self.status_queue: queue.Queue = queue.Queue(maxsize=60)
        self.gesture_queue: queue.Queue = queue.Queue(maxsize=20)
        self._ui_queue: queue.Queue[Callable[[], None]] = queue.Queue()

        self._warnings: list[str] = []
        self.config_data = load_config(warnings=self._warnings)
        self.interpreter = Interpreter(self.config_data)
        self.vocabularies = VocabularyStore(g["nombre"] for g in self.config_data["gestures"])
        self.vocabularies.load(warnings=self._warnings)
        self.analyzer = TrafficAnalyzer(window_s=10.0)
        self.publisher = GesturePublisher(LocalBroker(), self.analyzer)
        self._use_mosquitto = False
        self._last_confidence = 0.0
        self._tick = 0

        self.worker: CameraWorker | None = None
        # REQ-F-001: Gestify abre con la cámara detenida; REQ-F-002: la
        # autorización se pide antes de detectar dispositivos o iniciar captura.
        self.paused = True
        self._camera_authorized = False
        self._camera_scan_active = False
        self._closing = False
        self._current_image: Any | None = None
        self._last_error: str | None = None
        self._feedback_after_id: str | None = None
        self._flash_after_id: str | None = None
        self._mode_label = "Texto"
        self._current_page = "Operacion"
        self.catalog_vars: dict[str, dict[str, tk.StringVar]] = {}
        self.pages: dict[str, ctk.CTkFrame] = {}
        self.nav_buttons: dict[str, NavButton] = {}

        self._build_ui()
        self._show_page("Operacion")
        self._set_badge("Pausado")
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self._bind_shortcuts()
        self.after(33, self._poll)

        if self._warnings:
            self.after(700, self._show_load_warnings)

    # ================================================================== UI
    def _build_ui(self) -> None:
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._build_sidebar()

        content = ctk.CTkFrame(self, fg_color="transparent")
        content.grid(row=0, column=1, sticky="nsew", padx=(24, 24), pady=(22, 10))
        content.grid_columnconfigure(0, weight=1)
        content.grid_rowconfigure(0, weight=1)
        self._content = content

        self.pages["Operacion"] = self._build_operation_page(content)
        self.pages["Catalogo"] = self._build_catalog_page(content)
        self.pages["Vocabularios"] = VocabularyPanel(
            content,
            self.vocabularies,
            catalog_texts=self._catalog_texts,
            on_changed=self._refresh_vocabulary_ui,
            notify=lambda message, error: self._flash(message, error=error),
        )
        self.pages["Red"] = IoTPanel(
            content,
            self.analyzer,
            topic_events=self.publisher.topic_events,
            topic_status=self.publisher.topic_status,
            on_toggle_publish=self._toggle_publish,
            on_select_broker=self._select_broker,
            on_send_test=self._send_test_message,
        )
        self.pages["Ayuda"] = self._build_help_page(content)
        for page in self.pages.values():
            page.grid(row=0, column=0, sticky="nsew")

        status = ctk.CTkFrame(self, fg_color="transparent", height=30)
        status.grid(row=1, column=1, sticky="ew", padx=24, pady=(0, 12))
        status.grid_columnconfigure(0, weight=1)
        self.feedback_label = ctk.CTkLabel(status, text="Listo.", font=t.font(12),
                                           text_color=t.MUTED, anchor="w")
        self.feedback_label.grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(status, text="Procesamiento local · el video no sale del equipo",
                     font=t.font(11), text_color=t.SUBTLE).grid(row=0, column=1, sticky="e")

    # ------------------------------------------------------------ sidebar
    def _build_sidebar(self) -> None:
        sidebar = ctk.CTkFrame(self, fg_color=t.SIDEBAR, corner_radius=0, width=250)
        sidebar.grid(row=0, column=0, rowspan=2, sticky="nsw")
        sidebar.grid_propagate(False)
        sidebar.grid_columnconfigure(0, weight=1)
        sidebar.grid_rowconfigure(2, weight=1)

        brand = ctk.CTkFrame(sidebar, fg_color="transparent")
        brand.grid(row=0, column=0, sticky="ew", padx=20, pady=(24, 26))
        HandGlyph(brand, "Mano Abierta", size=42, bg=t.SIDEBAR).grid(row=0, column=0, rowspan=2,
                                                                     padx=(0, 12))
        ctk.CTkLabel(brand, text="Gestify", font=t.font(24, "bold"), text_color=t.TEXT,
                     anchor="w").grid(row=0, column=1, sticky="sw")
        ctk.CTkLabel(brand, text="escribe y controla con gestos", font=t.font(11),
                     text_color=t.MUTED, anchor="w").grid(row=1, column=1, sticky="nw")

        nav = ctk.CTkFrame(sidebar, fg_color="transparent")
        nav.grid(row=1, column=0, sticky="ew", padx=12)
        nav.grid_columnconfigure(0, weight=1)
        for index, page in enumerate(PAGES):
            title, caption = PAGE_NAV[page]
            button = NavButton(nav, title, caption, command=lambda p=page: self._show_page(p))
            button.grid(row=index, column=0, sticky="ew", pady=2)
            self.nav_buttons[page] = button

        info = ctk.CTkFrame(sidebar, fg_color="transparent")
        info.grid(row=3, column=0, sticky="ew", padx=22, pady=(0, 18))
        info.grid_columnconfigure(0, weight=1)
        self.camera_status = StatusDot(info, "CÁMARA", "Pausada", t.AMBER)
        self.camera_status.grid(row=0, column=0, sticky="w", pady=(0, 4))
        self.mode_status = StatusDot(info, "MODO", "Texto", t.BLUE)
        self.mode_status.grid(row=1, column=0, sticky="w", pady=(0, 4))
        self.filter_status = StatusDot(info, "FILTRO DE SEÑAL", "One Euro activo", t.ACCENT)
        self.filter_status.grid(row=2, column=0, sticky="w", pady=(0, 4))
        self.network_status = StatusDot(info, "RED IoT", "Broker local", t.ACCENT)
        self.network_status.grid(row=3, column=0, sticky="w", pady=(0, 12))

        ctk.CTkFrame(info, height=1, fg_color=t.BORDER).grid(row=4, column=0, sticky="ew",
                                                             pady=(0, 12))
        ctk.CTkLabel(info, text="María José Cuadros Ortega\nMariana Zuluaga Yepes",
                     font=t.font(11), text_color=t.MUTED, justify="left",
                     anchor="w").grid(row=5, column=0, sticky="w")
        ctk.CTkLabel(info, text="Versión 1.0.0", font=t.font(10),
                     text_color=t.SUBTLE, anchor="w").grid(row=6, column=0, sticky="w",
                                                           pady=(4, 0))

    def _bind_shortcuts(self) -> None:
        """Atajos de teclado para las acciones más usadas (REQ-NFR-008)."""

        shortcuts = {
            "<Control-s>": self._save_catalog,
            "<Control-S>": self._save_catalog,
            "<Control-e>": self._export_text,
            "<Control-E>": self._export_text,
            "<F5>": self.toggle_camera,
        }
        for sequence, handler in shortcuts.items():
            self.bind_all(sequence, lambda _event, h=handler: (h(), "break")[1])

    def _show_page(self, page: str) -> None:
        if page not in self.pages:
            return
        self._current_page = page
        self.pages[page].tkraise()
        if page == "Red":
            self.pages["Red"].refresh()
        for name, button in self.nav_buttons.items():
            button.set_active(name == page)

    def _page_header(self, master, title: str, subtitle: str, wrap: int = 820) -> ctk.CTkFrame:
        header = ctk.CTkFrame(master, fg_color="transparent")
        header.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(header, text=title, font=t.font(24, "bold"), text_color=t.TEXT,
                     anchor="w").grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(header, text=subtitle, font=t.font(13), text_color=t.MUTED, anchor="w",
                     justify="left", wraplength=wrap).grid(row=1, column=0, sticky="w",
                                                          pady=(2, 0))
        return header

    # ---------------------------------------------------------- operación
    def _build_operation_page(self, master) -> ctk.CTkFrame:
        page = ctk.CTkFrame(master, fg_color="transparent")
        page.grid_columnconfigure(0, weight=0)
        page.grid_columnconfigure(1, weight=1)
        page.grid_rowconfigure(1, weight=1)

        self._page_header(
            page, "Operación",
            "Muestra un gesto frente a la cámara y mantenlo hasta que la barra de "
            "estabilidad se llene.",
        ).grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 14))

        # Columna izquierda: video y controles de cámara
        left = ctk.CTkFrame(page, fg_color="transparent")
        left.grid(row=1, column=0, sticky="nsw", padx=(0, 16))

        self.video_card = ctk.CTkFrame(left, fg_color=t.SURFACE, corner_radius=t.RADIUS,
                                       border_width=2, border_color=t.BORDER)
        self.video_card.grid(row=0, column=0, sticky="n")
        self.video_label = ctk.CTkLabel(
            self.video_card, text=IDLE_PREVIEW_TEXT,
            width=576, height=432, fg_color=t.BG, corner_radius=t.RADIUS_SMALL,
            font=t.font(15), text_color=t.SUBTLE,
        )
        self.video_label.grid(row=0, column=0, padx=8, pady=8)
        self.live_chip = ctk.CTkLabel(self.video_card, text="  DETENIDA  ", font=t.font(10, "bold"),
                                      fg_color=t.SURFACE_ALT, text_color=t.AMBER, corner_radius=6)
        self.live_chip.place(x=22, y=22)
        self.gesture_chip = ctk.CTkLabel(self.video_card, text="", font=t.font(16, "bold"),
                                         fg_color=t.SURFACE_ALT, text_color=t.TEXT,
                                         corner_radius=8)

        controls = ctk.CTkFrame(left, fg_color="transparent")
        controls.grid(row=1, column=0, sticky="ew", pady=(12, 0))
        controls.grid_columnconfigure(2, weight=1)
        self.camera_button = t.primary_button(controls, "Iniciar cámara", self.toggle_camera,
                                              width=150)
        self.camera_button.grid(row=0, column=0, padx=(0, 8))
        self.retry_button = t.secondary_button(controls, "Reintentar", self.start_camera,
                                               width=110)
        self.retry_button.grid(row=0, column=1)

        camera_index = int(self.config_data["system_config"].get("camera_index", 0))
        self.camera_var = tk.StringVar(value=f"Cámara {camera_index}")
        self.camera_menu = ctk.CTkOptionMenu(
            controls, variable=self.camera_var, values=[f"Cámara {i}" for i in range(4)],
            command=self._on_camera_select, width=130, height=36, corner_radius=t.RADIUS_SMALL,
            fg_color=t.SURFACE_ALT, button_color=t.SURFACE_HOVER,
            button_hover_color=t.BORDER, dropdown_fg_color=t.SURFACE_ALT,
            text_color=t.TEXT, font=t.font(12),
        )
        self.camera_menu.grid(row=0, column=3, padx=(8, 8))
        self.detect_button = t.secondary_button(controls, "Detectar", self._detect_cameras,
                                                width=90)
        self.detect_button.grid(row=0, column=4)

        scope_card = Card(left)
        scope_card.grid(row=2, column=0, sticky="ew", pady=(12, 0))
        top = ctk.CTkFrame(scope_card, fg_color="transparent")
        top.grid(row=0, column=0, sticky="ew", padx=16, pady=(12, 6))
        top.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(top, text="Señal", font=t.font(14, "bold"), text_color=t.TEXT).grid(
            row=0, column=0, sticky="w")
        legend = ctk.CTkFrame(top, fg_color="transparent")
        legend.grid(row=0, column=1, sticky="w", padx=12)
        ctk.CTkLabel(legend, text="● confianza", font=t.font(11),
                     text_color=t.ACCENT).grid(row=0, column=0, padx=(0, 10))
        ctk.CTkLabel(legend, text="● estabilidad", font=t.font(11),
                     text_color=t.BLUE).grid(row=0, column=1)
        self.noise_label = ctk.CTkLabel(top, text="Ruido: —", font=t.font(11),
                                        text_color=t.MUTED)
        self.noise_label.grid(row=0, column=2, sticky="e", padx=(0, 12))
        self.filter_switch = ctk.CTkSwitch(top, text="Filtro One Euro", font=t.font(12),
                                           text_color=t.TEXT, progress_color=t.ACCENT,
                                           command=self._toggle_filter)
        self.filter_switch.grid(row=0, column=3, sticky="e")
        self.filter_switch.select()
        self.scope = SignalScope(scope_card, width=558, height=86)
        self.scope.grid(row=1, column=0, sticky="ew", padx=16, pady=(0, 14))

        # Columna derecha: métricas, modo y editor
        right = ctk.CTkFrame(page, fg_color="transparent")
        right.grid(row=1, column=1, sticky="nsew")
        right.grid_columnconfigure((0, 1), weight=1)
        right.grid_rowconfigure(3, weight=1)

        self.m_gesture = MetricCard(right, "Gesto", "—", "cámara detenida")
        self.m_gesture.grid(row=0, column=0, sticky="ew", padx=(0, 6), pady=(0, 12))
        self.m_confidence = MetricCard(right, "Confianza", "—", "umbral 80 %")
        self.m_confidence.grid(row=0, column=1, sticky="ew", padx=(6, 0), pady=(0, 12))
        self.m_fps = MetricCard(right, "Fotogramas", "—", "objetivo ≥ 12 FPS")
        self.m_fps.grid(row=1, column=0, sticky="ew", padx=(0, 6), pady=(0, 12))
        self.m_latency = MetricCard(right, "Latencia", "—", "gesto → acción ≤ 1,5 s")
        self.m_latency.grid(row=1, column=1, sticky="ew", padx=(6, 0), pady=(0, 12))

        mode_card = Card(right, title="Modo de interpretación")
        mode_card.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(0, 12))
        stab = ctk.CTkFrame(mode_card, fg_color="transparent")
        stab.grid(row=mode_card.body_row, column=0, sticky="ew", padx=16, pady=(10, 0))
        stab.grid_columnconfigure(0, weight=1)
        self.stability_bar = ctk.CTkProgressBar(stab, height=8, corner_radius=4,
                                                fg_color=t.SURFACE_ALT, progress_color=t.ACCENT)
        self.stability_bar.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.stability_bar.set(0)
        self.stability_label = ctk.CTkLabel(stab, text="Estabilidad 0 %", font=t.font(11),
                                            text_color=t.MUTED, width=100, anchor="e")
        self.stability_label.grid(row=0, column=1, sticky="e")

        self.mode_selector = ctk.CTkSegmentedButton(
            mode_card, values=list(MODE_LABELS.keys()), command=self._on_mode_change,
            font=t.font(12), height=34, corner_radius=t.RADIUS_SMALL,
            fg_color=t.SURFACE_ALT, unselected_color=t.SURFACE_ALT,
            unselected_hover_color=t.SURFACE_HOVER, selected_color=t.ACCENT_STRONG,
            selected_hover_color=t.ACCENT_STRONG, text_color=t.TEXT,
        )
        self.mode_selector.grid(row=mode_card.body_row + 1, column=0, sticky="ew", padx=16,
                                pady=(12, 6))
        self.mode_selector.set("Texto")
        self.mode_hint = ctk.CTkLabel(mode_card, text=MODE_HINTS["texto"], font=t.font(12),
                                      text_color=t.MUTED, wraplength=440, justify="left",
                                      anchor="w")
        self.mode_hint.grid(row=mode_card.body_row + 2, column=0, sticky="ew", padx=16,
                            pady=(0, 8))
        vocab_row = ctk.CTkFrame(mode_card, fg_color="transparent")
        vocab_row.grid(row=mode_card.body_row + 3, column=0, sticky="ew", padx=16, pady=(0, 14))
        vocab_row.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(vocab_row, text="Vocabulario para Texto", font=t.font(12),
                     text_color=t.MUTED).grid(row=0, column=0, sticky="w", padx=(0, 10))
        self.vocab_var = tk.StringVar(value=self.vocabularies.active)
        self.vocab_menu = ctk.CTkOptionMenu(
            vocab_row, variable=self.vocab_var, values=self.vocabularies.names(),
            command=self._on_vocabulary_select, height=30, corner_radius=8,
            fg_color=t.SURFACE_ALT, button_color=t.SURFACE_HOVER,
            button_hover_color=t.BORDER, dropdown_fg_color=t.SURFACE_ALT,
            text_color=t.TEXT, font=t.font(12), dynamic_resizing=False, width=220,
        )
        self.vocab_menu.grid(row=0, column=1, sticky="w")
        t.secondary_button(vocab_row, "Editar", lambda: self._show_page("Vocabularios"),
                           width=80, height=30).grid(row=0, column=2, sticky="e")

        editor = Card(right, title="Texto reconocido")
        editor.grid(row=3, column=0, columnspan=2, sticky="nsew")
        editor.grid_rowconfigure(editor.body_row, weight=1)
        self.textbox = ctk.CTkTextbox(editor, wrap="word", font=t.font(16), fg_color=t.BG,
                                      text_color=t.TEXT, border_width=1, border_color=t.BORDER,
                                      corner_radius=t.RADIUS_SMALL)
        self.textbox.grid(row=editor.body_row, column=0, sticky="nsew", padx=16, pady=(10, 10))
        buttons = ctk.CTkFrame(editor, fg_color="transparent")
        buttons.grid(row=editor.body_row + 1, column=0, sticky="ew", padx=16, pady=(0, 16))
        buttons.grid_columnconfigure((0, 1, 2), weight=1)
        self.copy_button = t.secondary_button(buttons, "Copiar", self._copy_text)
        self.copy_button.grid(row=0, column=0, sticky="ew", padx=(0, 5))
        self.clear_button = t.secondary_button(buttons, "Limpiar", self._clear_text)
        self.clear_button.grid(row=0, column=1, sticky="ew", padx=5)
        self.export_button = t.primary_button(buttons, "Exportar .txt", self._export_text)
        self.export_button.grid(row=0, column=2, sticky="ew", padx=(5, 0))
        return page

    # ----------------------------------------------------------- catálogo
    def _build_catalog_page(self, master) -> ctk.CTkFrame:
        page = ctk.CTkFrame(master, fg_color="transparent")
        page.grid_columnconfigure(0, weight=1)
        page.grid_rowconfigure(1, weight=1)

        header = self._page_header(
            page, "Catálogo de gestos",
            "Asigna qué hace cada gesto en cada modo. En Texto usa \\n para salto de línea "
            "y ␠ para espacio. No se permiten valores repetidos dentro de un mismo modo.",
            wrap=640,
        )
        header.grid(row=0, column=0, sticky="ew", pady=(0, 14))
        actions = ctk.CTkFrame(header, fg_color="transparent")
        actions.grid(row=0, column=1, rowspan=2, sticky="e")
        t.danger_button(actions, "Restaurar fábrica", self._reset_catalog).grid(
            row=0, column=0, padx=(0, 8))
        t.primary_button(actions, "Guardar catálogo", self._save_catalog, width=160).grid(
            row=0, column=1)

        table = Card(page)
        table.grid(row=1, column=0, sticky="nsew")
        table.grid_rowconfigure(0, weight=1)
        scroll = ctk.CTkScrollableFrame(table, fg_color="transparent")
        scroll.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)
        self._catalog_scroll = scroll

        headers = ["Gesto", "Texto", "Comandos", "Acciones", "Global", ""]
        weights = [3, 2, 3, 3, 3, 0]
        for column, (title, weight) in enumerate(zip(headers, weights)):
            scroll.grid_columnconfigure(column, weight=weight)
            ctk.CTkLabel(scroll, text=title.upper(), font=t.font(10, "bold"),
                         text_color=t.SUBTLE, anchor="w").grid(row=0, column=column, sticky="ew",
                                                               padx=6, pady=(4, 8))

        options = {
            "comandos": sorted(VALID_COMMANDS),
            "acciones": sorted(VALID_ACTIONS),
            "global": sorted(VALID_GLOBAL_ACTIONS),
        }
        for row, gesture in enumerate(self.config_data["gestures"], start=1):
            name = gesture["nombre"]
            cell = ctk.CTkFrame(scroll, fg_color="transparent")
            cell.grid(row=row, column=0, sticky="ew", padx=6, pady=5)
            HandGlyph(cell, name, size=34, bg=t.SURFACE).grid(row=0, column=0, padx=(0, 10))
            ctk.CTkLabel(cell, text=name, font=t.font(13, "bold"), text_color=t.TEXT,
                         anchor="w").grid(row=0, column=1, sticky="w")

            variables: dict[str, tk.StringVar] = {}
            for column, mode in enumerate(MODES, start=1):
                value = self._display_value(mode, gesture["equivalencias"].get(mode) or "")
                variable = tk.StringVar(value=value)
                if mode == "texto":
                    widget = ctk.CTkEntry(scroll, textvariable=variable, height=32,
                                          corner_radius=8, fg_color=t.BG, border_color=t.BORDER,
                                          text_color=t.TEXT, font=t.font(12))
                elif mode == "global":
                    widget = ctk.CTkComboBox(scroll, variable=variable, values=options[mode],
                                             height=32, corner_radius=8, fg_color=t.BG,
                                             border_color=t.BORDER, button_color=t.SURFACE_ALT,
                                             dropdown_fg_color=t.SURFACE_ALT,
                                             text_color=t.TEXT, font=t.font(12))
                else:
                    widget = ctk.CTkOptionMenu(scroll, variable=variable, values=options[mode],
                                               height=32, corner_radius=8, fg_color=t.BG,
                                               button_color=t.SURFACE_ALT,
                                               button_hover_color=t.SURFACE_HOVER,
                                               dropdown_fg_color=t.SURFACE_ALT,
                                               text_color=t.TEXT, font=t.font(12),
                                               dynamic_resizing=False)
                widget.grid(row=row, column=column, sticky="ew", padx=6, pady=5)
                variables[mode] = variable
            self.catalog_vars[name] = variables

            ctk.CTkButton(scroll, text="Ver", width=48, height=30, corner_radius=8,
                          fg_color="transparent", hover_color=t.SURFACE_HOVER, border_width=1,
                          border_color=t.BORDER, text_color=t.MUTED, font=t.font(12),
                          command=lambda n=name: self._show_gesture_detail(n)).grid(
                row=row, column=len(MODES) + 1, padx=6, pady=5)
        return page

    # -------------------------------------------------------------- ayuda
    def _build_help_page(self, master) -> ctk.CTkFrame:
        # El marco desplazable va dentro de un contenedor normal para que
        # tkraise() funcione al cambiar de página.
        container = ctk.CTkFrame(master, fg_color="transparent")
        container.grid_columnconfigure(0, weight=1)
        container.grid_rowconfigure(0, weight=1)
        page = ctk.CTkScrollableFrame(container, fg_color="transparent")
        page.grid(row=0, column=0, sticky="nsew")
        page.grid_columnconfigure((0, 1), weight=1)

        self._page_header(
            page, "Ayuda",
            "Gestify reconoce 8 gestos estáticos con la cámara y los convierte en texto, "
            "comandos, acciones o teclas del sistema, sin tocar el teclado ni el mouse.",
        ).grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 14))

        steps = Card(page, title="Cómo empezar")
        steps.grid(row=1, column=0, sticky="nsew", padx=(0, 8), pady=(0, 14))
        for index, text in enumerate((
            "Pulsa «Iniciar cámara» en Operación (o elige otra cámara en la lista).",
            "Ubica la mano a 30–100 cm, con luz de frente y sin contraluz.",
            "Elige el modo y mantén el gesto hasta que la barra de estabilidad se llene.",
            "Para repetir un gesto, retira la mano al menos 1 segundo y vuelve a mostrarlo.",
            "Atajos: Ctrl+S guarda el catálogo, Ctrl+E exporta el texto y F5 inicia o "
            "detiene la cámara.",
        ), start=1):
            self._help_line(steps, steps.body_row + index - 1, f"{index}", text)

        modes = Card(page, title="Modos de interpretación")
        modes.grid(row=1, column=1, sticky="nsew", padx=(8, 0), pady=(0, 14))
        for index, (label, mode) in enumerate(MODE_LABELS.items()):
            self._help_line(modes, modes.body_row + index, label, MODE_HINTS[mode])

        gestures = Card(page, title="Los 8 gestos")
        gestures.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(0, 14))
        grid = ctk.CTkFrame(gestures, fg_color="transparent")
        grid.grid(row=gestures.body_row, column=0, sticky="ew", padx=12, pady=(10, 14))
        grid.grid_columnconfigure((0, 1, 2, 3), weight=1, uniform="g")
        for index, name in enumerate(GESTURE_GLYPHS):
            cell = ctk.CTkFrame(grid, fg_color=t.SURFACE_ALT, corner_radius=t.RADIUS_SMALL)
            cell.grid(row=index // 4, column=index % 4, sticky="nsew", padx=4, pady=4)
            cell.grid_columnconfigure(0, weight=1)
            HandGlyph(cell, name, size=60, bg=t.SURFACE_ALT).grid(row=0, column=0, pady=(12, 4))
            ctk.CTkLabel(cell, text=name, font=t.font(13, "bold"), text_color=t.TEXT).grid(
                row=1, column=0)
            ctk.CTkLabel(cell, text=GESTURE_DESCRIPTIONS[name], font=t.font(11),
                         text_color=t.MUTED, wraplength=200, justify="center").grid(
                row=2, column=0, padx=8, pady=(0, 12))

        tips = Card(page, title="Procesamiento de la señal")
        tips.grid(row=3, column=0, sticky="nsew", padx=(0, 8))
        for index, text in enumerate((
            "Cada coordenada de la mano se trata como una señal muestreada a ~15 Hz.",
            "Un filtro One Euro (pasa-bajos adaptativo) elimina el temblor sin agregar retardo.",
            "El osciloscopio muestra la confianza y la estabilidad frente al umbral de 0,80.",
            "La reducción de ruido se mide en dB comparando la señal cruda y la filtrada.",
        )):
            self._help_line(tips, tips.body_row + index, "•", text)

        privacy = Card(page, title="Privacidad y seguridad")
        privacy.grid(row=3, column=1, sticky="nsew", padx=(8, 0))
        for index, text in enumerate((
            "Los fotogramas solo viven en memoria RAM y se descartan tras la inferencia.",
            "No se guarda video; por MQTT solo viaja el nombre del gesto y solo a localhost.",
            "El Modo Global pide confirmación porque envía teclas reales.",
            "Los gestos de acciones se ignoran mientras editas el catálogo.",
        )):
            self._help_line(privacy, privacy.body_row + index, "•", text)

        network = Card(page, title="Red IoT (MQTT)")
        network.grid(row=4, column=0, columnspan=2, sticky="ew", pady=(14, 0))
        for index, text in enumerate((
            "Cada gesto reconocido se publica en gestify/gestify-01/gesto como JSON, con QoS 1.",
            "Otra aplicación puede suscribirse (por ejemplo: mosquitto_sub -t \"gestify/#\") "
            "y reaccionar a los gestos.",
            "Sin Mosquitto se usa un broker interno; con Mosquitto instalado elige "
            "«Mosquitto (localhost:1883)».",
            "La página Red IoT mide throughput, latencia, jitter y la eficiencia del protocolo.",
        )):
            self._help_line(network, network.body_row + index, "•", text)
        return container

    @staticmethod
    def _help_line(card: Card, row: int, bullet: str, text: str) -> None:
        line = ctk.CTkFrame(card, fg_color="transparent")
        line.grid(row=row, column=0, sticky="ew", padx=16, pady=(8, 0))
        line.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(line, text=bullet, font=t.font(12, "bold"), text_color=t.ACCENT,
                     width=86 if len(bullet) > 2 else 22, anchor="nw").grid(row=0, column=0, sticky="nw")
        ctk.CTkLabel(line, text=text, font=t.font(12), text_color=t.MUTED, anchor="w",
                     justify="left", wraplength=360).grid(row=0, column=1, sticky="w")
        card.grid_rowconfigure(row + 1, minsize=12)

    # =========================================================== cámara
    def start_camera(self) -> None:
        if self._closing:
            return
        if self._camera_scan_active:
            self._flash("Espera a que termine la detección de cámaras.", error=True)
            return
        if self.worker is not None and self.worker.is_alive():
            if self.paused:
                self._flash("La captura anterior todavía se está cerrando.", error=True)
            return
        if not self._request_camera_permission():
            return

        self._clear_queues()
        config = self.config_data.get("system_config", {})
        resolution = config.get("resolution", {})
        self.worker = CameraWorker(
            frame_queue=self.frame_queue,
            status_queue=self.status_queue,
            gesture_queue=self.gesture_queue,
            camera_index=int(config.get("camera_index", 0)),
            width=int(resolution.get("width", 640)),
            height=int(resolution.get("height", 480)),
            target_fps=int(config.get("target_fps", 15)),
            confidence_threshold=float(config.get("confidence_threshold", 0.80)),
            debounce_ms=int(config.get("debounce_ms", 1000)),
            stability_frames=int(config.get("stability_frames", 3)),
            filter_enabled=bool(self.filter_switch.get()),
        )
        self.worker.start()
        self.paused = False
        self._last_error = None
        self.camera_button.configure(text="Detener cámara")
        self._set_badge("Iniciando")
        self._flash("Iniciando cámara...")

    def _request_camera_permission(self) -> bool:
        """REQ-F-002: pide autorización antes de acceder a la cámara.

        La respuesta vale para la sesión. Si el usuario la deniega no se abre
        la cámara, no se muestra imagen y no se inicia el reconocimiento. El
        sistema operativo puede pedir además su propio permiso; si lo niega,
        la cámara no abre y ``CameraWorker`` publica el error.
        """

        if self._camera_authorized:
            return True
        allowed = messagebox.askyesno(
            "Autorizar cámara",
            "Gestify necesita acceder a la cámara para reconocer tus gestos.\n\n"
            "Las imágenes se procesan solo en la memoria de este equipo: no se "
            "graban, no se guardan en archivos y no se envían por la red.\n\n"
            "¿Autorizas el acceso a la cámara?",
            parent=self,
        )
        if not allowed:
            self._set_badge("Pausado")
            self._flash("Acceso a la cámara no autorizado: el reconocimiento no se inicia.",
                        error=True)
            return False
        self._camera_authorized = True
        return True

    def pause_camera(self) -> None:
        """REQ-F-006 y REQ-F-031: detiene la captura y descarta las imágenes.

        Espera a que el hilo termine (lo que libera la cámara), vacía todas
        las colas, incluido el último fotograma, y borra la imagen mostrada.
        Solo informa «cámara detenida» cuando el hilo terminó de verdad.
        """

        self.paused = True
        stopped = True
        if self.worker is not None:
            stopped = self.worker.stop(timeout=2.0)
            if stopped:
                self.worker = None
        self._clear_queues()
        self._clear_preview()
        self.camera_button.configure(text="Iniciar cámara")
        self.gesture_chip.place_forget()
        self.m_gesture.set("—", caption="cámara detenida")
        self.m_confidence.set("—")
        if stopped:
            self._set_badge("Pausado")
            self._flash("Cámara detenida y liberada. No se conserva ninguna imagen.")
        else:
            self._set_badge("Error")
            self._flash("La cámara sigue cerrándose. Espera antes de reintentar.", error=True)

    def _clear_preview(self) -> None:
        """Borra el último fotograma retenido por la vista previa."""

        self._current_image = None
        try:
            self.video_label.configure(image=None, text=IDLE_PREVIEW_TEXT)
            # CTkLabel no suelta la imagen de su Label interno con image=None.
            self.video_label._label.configure(image="")
        except (tk.TclError, AttributeError):
            pass

    def toggle_camera(self) -> None:
        if self.paused or self.worker is None or not self.worker.is_alive():
            self.start_camera()
        else:
            self.pause_camera()

    def _on_camera_select(self, label: str) -> None:
        """REQ-F-004: cambia la fuente de video y reinicia el pipeline."""

        try:
            index = int(label.split()[-1])
        except (ValueError, IndexError):
            return
        new_config = deepcopy(self.config_data)
        new_config["system_config"]["camera_index"] = index
        try:
            save_config(new_config)
        except (ConfigError, OSError) as exc:
            self._flash(f"No se pudo guardar la cámara: {exc}", error=True)
            return
        self.config_data = new_config
        self.interpreter.update_config(new_config)
        if not self.paused:
            self.pause_camera()
            self.start_camera()
        self._flash(f"Fuente de video: cámara {index}.")

    def _detect_cameras(self) -> None:
        if self._closing or self._camera_scan_active:
            return
        if not self.paused or (self.worker is not None and self.worker.is_alive()):
            self._flash("Detén la cámara antes de detectar dispositivos.", error=True)
            return
        if not self._request_camera_permission():
            return
        self._camera_scan_active = True
        self.detect_button.configure(state="disabled", text="Buscando…")

        def work() -> None:
            try:
                found = CameraWorker.list_cameras()
            except Exception:
                found = []
            self._ui_queue.put(lambda: self._on_cameras_detected(found))

        threading.Thread(target=work, name="GestifyCameraScan", daemon=True).start()

    def _on_cameras_detected(self, found: list[int]) -> None:
        self._camera_scan_active = False
        self.detect_button.configure(state="normal", text="Detectar")
        if not found:
            self._flash("No se encontró ninguna cámara disponible.", error=True)
            return
        self.camera_menu.configure(values=[f"Cámara {i}" for i in found])
        if self.camera_var.get() not in [f"Cámara {i}" for i in found]:
            self.camera_var.set(f"Cámara {found[0]}")
            self._on_camera_select(self.camera_var.get())
        self._flash(f"Cámaras disponibles: {', '.join(str(i) for i in found)}.")

    def _clear_queues(self, keep_frame: bool = False) -> None:
        queues = [self.status_queue, self.gesture_queue]
        if not keep_frame:
            queues.append(self.frame_queue)
        for target in queues:
            while True:
                try:
                    target.get_nowait()
                except queue.Empty:
                    break

    # ============================================================ ciclo
    def _can_process_camera_events(self) -> bool:
        return (
            not self._closing
            and not self.paused
            and self.worker is not None
            and self.worker.accepts_events
        )

    def _poll(self) -> None:
        if self._closing:
            return

        # Procesar los estados (en especial los errores) antes de las imágenes
        # y los gestos. Si la sesión ya se detuvo, descartar estados antiguos.
        while True:
            try:
                status = self.status_queue.get_nowait()
            except queue.Empty:
                break
            if not self.paused:
                self._apply_status(status)

        # Watchdog de cámara (REQ-F-029 y REQ-NFR-005).
        if (
            not self.paused
            and self.worker is not None
            and self.worker.capture_stalled
        ):
            self.worker.request_stop()

            self._apply_status({
                "state": STATUS_ERROR,
                "error": (
                    "Se perdió la señal de video. "
                    "Verifica la conexión de la cámara."
                ),
                "fps": 0.0,
                "confidence": 0.0,
                "stability": 0.0,
            })

        latest_frame: Any | None = None
        while True:
            try:
                latest_frame = self.frame_queue.get_nowait()
            except queue.Empty:
                break
        if latest_frame is not None and self._can_process_camera_events():
            self._display_frame(latest_frame)

        while True:
            try:
                event = self.gesture_queue.get_nowait()
            except queue.Empty:
                break
            if self._can_process_camera_events():
                self._handle_gesture(event)

        while True:
            try:
                callback = self._ui_queue.get_nowait()
            except queue.Empty:
                break
            callback()

        self._tick += 1
        if self._current_page == "Red" and self._tick % 8 == 0:
            self.pages["Red"].refresh()
        if self._tick % 30 == 0:
            self._refresh_network_status()

        self.after(33, self._poll)

    def _display_frame(self, frame_rgb: Any) -> None:
        try:
            image = Image.fromarray(frame_rgb)
        except Exception as exc:
            self._flash(f"No se pudo renderizar el frame: {exc}", error=True)
            return
        ctk_image = ctk.CTkImage(light_image=image, dark_image=image, size=(576, 432))
        self.video_label.configure(image=ctk_image, text="")
        self._current_image = ctk_image

    def _apply_status(self, status: dict[str, Any]) -> None:
        state = status.get("state", "")
        if state == STATUS_ERROR:
            self.paused = True
            self._clear_queues()
            self._clear_preview()
            self.gesture_chip.place_forget()
            self.m_gesture.set("—", caption="error de cámara")
            self.m_confidence.set("—")
            self._set_badge("Error")
            self.camera_button.configure(text="Iniciar cámara")
            error = status.get("error")
            if error and error != self._last_error:
                self._last_error = error
                self._flash(error, error=True)
                messagebox.showerror("Error de cámara", error, parent=self)
        elif state == STATUS_CAPTURING:
            self._set_badge("Capturando")
            self.paused = False
            self._last_error = None
            self.camera_button.configure(text="Detener cámara")
        elif state == STATUS_INIT:
            self._set_badge("Iniciando")

        fps = float(status.get("fps", 0.0) or 0.0)
        gesture = status.get("gesture") or NO_GESTURE
        confidence = float(status.get("confidence", 0.0) or 0.0)
        if confidence:
            self._last_confidence = confidence
        stability = float(status.get("stability", 0.0) or 0.0)

        if state == STATUS_CAPTURING:
            self.scope.push(confidence, stability)
            noise_db = float(status.get("noise_db", 0.0) or 0.0)
            if noise_db > 0.05:
                self.noise_label.configure(text=f"Ruido −{noise_db:.1f} dB")
            self.m_fps.set(f"{fps:.1f}", color=t.ACCENT if fps >= 12 else t.AMBER)
            # REQ-F-008, REQ-F-010 y REQ-F-011: distinguir sin mano, mano
            # sin coincidencia válida y gesto reconocido.
            if gesture != NO_GESTURE:
                self._show_gesture_label(gesture)
            # El último resultado sigue visible (REQ-F-011); solo cambia el estado.
            elif status.get("hand"):
                self.m_gesture.caption.configure(text="gesto no reconocido")
                self.gesture_chip.configure(text="  Gesto no reconocido  ")
                self.gesture_chip.place(relx=0.5, rely=1.0, x=0, y=-28, anchor="s")
            else:
                self.m_gesture.caption.configure(text="sin mano detectada")
                self.gesture_chip.place_forget()
            if confidence:
                color = t.ACCENT if confidence >= 0.8 else t.AMBER
                self.m_confidence.set(f"{confidence * 100:.0f} %", color=color)
            else:
                self.m_confidence.set("—")

        stability = max(0.0, min(1.0, stability))
        self.stability_bar.set(stability)
        self.stability_label.configure(text=f"Estabilidad {stability * 100:.0f} %")

    def _show_gesture_label(self, gesture: str) -> None:
        self.m_gesture.set(gesture, caption="reconocido")
        self.gesture_chip.configure(text=f"  {gesture}  ")
        self.gesture_chip.place(relx=0.5, rely=1.0, x=0, y=-28, anchor="s")

    def _set_badge(self, state: str) -> None:
        color = t.STATE_COLORS.get(state, t.SUBTLE)
        self.camera_status.set(CAMERA_STATE_TEXT.get(state, state), color)
        chip = {"Capturando": "  ● EN VIVO  ", "Pausado": "  DETENIDA  ",
                "Error": "  SIN SEÑAL  ", "Iniciando": "  INICIANDO  "}.get(state, "")
        self.live_chip.configure(text=chip, text_color=color)
        if state in ("Pausado", "Error"):
            self.m_fps.set("—")

    def _show_load_warnings(self) -> None:
        if self._closing:
            return
        messagebox.showwarning("Configuración", "\n\n".join(self._warnings), parent=self)

    # ========================================================== gestos
    def _on_mode_change(self, label: str) -> None:
        mode = MODE_LABELS.get(label, "texto")
        if mode == "global":
            confirmed = messagebox.askyesno(
                "Activar Modo Global",
                "El Modo Global enviará teclas reales al sistema operativo.\n\n"
                "Los gestos podrían afectar otras aplicaciones (por ejemplo, "
                "cambiar de diapositiva o el volumen). ¿Deseas activarlo?",
                parent=self,
            )
            if not confirmed:
                self.mode_selector.set(self._mode_label)
                return

        try:
            self.interpreter.set_mode(mode)
        except InterpreterError as exc:
            messagebox.showerror("Modo inválido", str(exc), parent=self)
            self.mode_selector.set(self._mode_label)
            return

        self._mode_label = label
        self.mode_hint.configure(text=MODE_HINTS[mode],
                                 text_color=t.AMBER if mode == "global" else t.MUTED)
        self.mode_status.set(label, t.AMBER if mode == "global" else t.BLUE)
        if mode == "global":
            self._flash("Modo Global activo: los gestos enviarán teclas reales al sistema.",
                        error=True)
        else:
            self._flash(f"Modo {label} activo.")

    def _is_editing_input(self) -> bool:
        """True si el foco está en un campo del catálogo o de vocabularios.

        Evita que un gesto ejecute comandos mientras el usuario escribe.
        """

        focused = self.focus_get()
        if not isinstance(focused, (tk.Entry, tk.Text)):
            return False
        editors = [self.pages.get("Catalogo"), self.pages.get("Vocabularios")]
        widget = focused
        while widget is not None:
            if any(widget is page for page in editors if page is not None):
                return True
            widget = getattr(widget, "master", None)
        return False

    def _handle_gesture(self, event: Any) -> None:
        if not self._can_process_camera_events():
            return
        if isinstance(event, dict):
            gesture = event.get("gesture")
            presented_at = event.get("t")
        else:
            gesture, presented_at = event, None
        if not gesture or gesture == NO_GESTURE:
            return

        # REQ-NFR-001: latencia desde el inicio de la presentación estable del
        # gesto hasta que su etiqueta queda visible en pantalla.
        self._show_gesture_label(gesture)
        if presented_at is not None:
            self.update_idletasks()
            latency = (time.perf_counter() - float(presented_at)) * 1000.0
            color = t.ACCENT if latency <= LATENCY_LIMIT_MS else t.RED
            self.m_latency.set(f"{latency:.0f} ms", color=color)

        if not self._can_process_camera_events():
            return
        mode = self.interpreter.mode
        if mode != "texto" and self._is_editing_input():
            self._flash(f"{gesture} ignorado: estás editando un campo de texto.", error=True)
            return

        executed = False
        result: str | None = None
        try:
            if mode == "texto":
                if self.vocabularies.uses_catalog:
                    text = result = self.interpreter.get_text(gesture)
                else:
                    text = result = self.vocabularies.text_for(gesture)
                if text is not None:
                    self._insert_text(text)
                    self._flash(f"{gesture}: texto insertado ({self.vocabularies.active}).")
                    executed = True
            elif mode == "comandos":
                command = result = self.interpreter.get_command(gesture)
                if command:
                    self._run_command(command)
                    self._flash(f"{gesture}: {command}.")
                    executed = True
            elif mode == "acciones":
                action = result = self.interpreter.get_action(gesture)
                if action:
                    self._run_action(action)
                    self._flash(f"{gesture}: {action}.")
                    executed = True
            elif mode == "global":
                token = result = self.interpreter.get_global(gesture)
                if token:
                    self.interpreter.execute_global_token(token)
                    self._flash(f"{gesture}: {token} enviado al sistema.")
                    executed = True
        except (GlobalShortcutError, InterpreterError, ConfigError) as exc:
            self._flash(str(exc), error=True)
            messagebox.showerror("Gestify", str(exc), parent=self)
        except Exception as exc:
            self._flash(f"Error inesperado: {exc}", error=True)

        self._publish_gesture(gesture, mode, result)

        if executed:
            self._flash_preview_border()

    def _flash_preview_border(self) -> None:
        """REQ-F-011: destello verde en el borde de la vista previa al activar un gesto."""

        if self._flash_after_id is not None:
            self.after_cancel(self._flash_after_id)
        self.video_card.configure(border_color=t.ACCENT)
        self._flash_after_id = self.after(
            350, lambda: self.video_card.configure(border_color=t.BORDER)
        )

    def _insert_text(self, text: str) -> None:
        self.textbox.insert("insert", text)
        self.textbox.see("insert")

    def _run_command(self, command: str) -> None:
        if not command or command == "NINGUNA":
            return
        current = self._current_page if self._current_page in PAGES else PAGES[0]
        targets = {
            "IR_OPERACION": "Operacion",
            "IR_CATALOGO": "Catalogo",
            "IR_AYUDA": "Ayuda",
        }
        if command == "SIGUIENTE_PESTANA":
            self._show_page(PAGES[(PAGES.index(current) + 1) % len(PAGES)])
        elif command == "PESTANA_ANTERIOR":
            self._show_page(PAGES[(PAGES.index(current) - 1) % len(PAGES)])
        elif command in targets:
            self._show_page(targets[command])
        elif command == "ENFOCAR_EDITOR":
            self._show_page("Operacion")
            self.textbox.focus_set()

    def _run_action(self, action: str) -> None:
        if not action or action == "NINGUNA":
            return
        if action == "PAUSAR_CAMARA":
            if not self.paused:
                self.pause_camera()
        elif action == "REANUDAR_CAMARA":
            if self.paused:
                self.start_camera()
        elif action == "ALTERNAR_CAMARA":
            self.toggle_camera()
        elif action == "LIMPIAR_TEXTO":
            self._clear_text()
        elif action == "COPIAR_TEXTO":
            self._copy_text()
        elif action == "EXPORTAR_TXT":
            self._export_text()
        elif action == "RESTAURAR_CATALOGO":
            self._reset_catalog()

    # ============================================================ texto
    def _get_text(self) -> str:
        return self.textbox.get("1.0", "end-1c")

    def _clear_text(self) -> None:
        """REQ-F-017 y REQ-F-022: limpiar pide confirmación si hay texto."""

        if not self._get_text():
            return
        if not messagebox.askyesno("Limpiar texto",
                                   "¿Deseas borrar todo el texto generado?", parent=self):
            self._flash("Se conservó el texto.")
            return
        self.textbox.delete("1.0", "end")
        self._flash("Texto limpiado.")

    def _copy_text(self) -> None:
        text = self._get_text()
        if not text:
            self._flash("No hay texto para copiar.", error=True)
            return
        try:
            if pyperclip is None:
                raise RuntimeError("pyperclip no disponible")
            pyperclip.copy(text)
        except Exception:
            self.clipboard_clear()
            self.clipboard_append(text)
            self.update_idletasks()
        self._flash("Texto copiado al portapapeles.")

    def _export_text(self) -> None:
        text = self._get_text()
        if not text:
            self._flash("No hay texto para exportar.", error=True)
            return
        path = filedialog.asksaveasfilename(
            parent=self,
            title="Exportar texto de Gestify",
            defaultextension=".txt",
            initialfile="gestify_texto.txt",
            filetypes=[("Archivo de texto", "*.txt"), ("Todos los archivos", "*.*")],
        )
        if not path:
            return
        try:
            export_text(text, path)
        except OSError as exc:
            messagebox.showerror("No se pudo exportar",
                                 f"No se pudo escribir el archivo:\n{exc}", parent=self)
            return
        messagebox.showinfo("Texto exportado", f"El archivo se guardó en:\n{path}", parent=self)
        self._flash("Archivo .txt exportado en UTF-8.")

    def _flash(self, message: str, error: bool = False) -> None:
        if self._feedback_after_id is not None:
            try:
                self.after_cancel(self._feedback_after_id)
            except Exception:
                pass
        self.feedback_label.configure(text=message, text_color=t.RED if error else t.ACCENT)
        self._feedback_after_id = self.after(3000, self._clear_feedback)

    def _clear_feedback(self) -> None:
        if self._closing:
            return
        self.feedback_label.configure(text="Listo.", text_color=t.MUTED)
        self._feedback_after_id = None

    # ========================================================= catálogo
    @staticmethod
    def _display_value(mode: str, value: str) -> str:
        if mode == "texto":
            if value == " ":
                return "␠"
            return str(value).replace("\n", "\\n").replace("\t", "\\t")
        return str(value)

    @staticmethod
    def _decode_text_value(value: str) -> str:
        return value.replace("\\n", "\n").replace("\\t", "\t").replace("␠", " ")

    def _collect_catalog_config(self) -> dict[str, Any]:
        config = deepcopy(self.config_data)
        for gesture in config["gestures"]:
            variables = self.catalog_vars.get(gesture["nombre"])
            if not variables:
                continue
            for mode in MODES:
                raw = variables[mode].get()
                if mode == "texto":
                    gesture["equivalencias"][mode] = self._decode_text_value(raw)
                else:
                    value = raw.strip()
                    if mode in ("comandos", "acciones"):
                        value = value.upper()
                    gesture["equivalencias"][mode] = value if value else "NINGUNA"
        return config

    def _refresh_catalog_vars(self) -> None:
        if "Vocabularios" in self.pages:
            self.pages["Vocabularios"].refresh()
        for gesture in self.config_data["gestures"]:
            variables = self.catalog_vars.get(gesture["nombre"])
            if not variables:
                continue
            for mode in MODES:
                variables[mode].set(
                    self._display_value(mode, gesture["equivalencias"].get(mode) or "")
                )

    def _save_catalog(self) -> None:
        try:
            new_config = self._collect_catalog_config()
            validate_config(new_config)
            Interpreter(new_config).validate_config_values()
            save_config(new_config)
        except (ConfigError, InterpreterError, OSError) as exc:
            messagebox.showerror("No se pudo guardar el catálogo", str(exc), parent=self)
            return

        self.config_data = new_config
        self.interpreter.update_config(new_config)
        self._refresh_catalog_vars()
        messagebox.showinfo("Catálogo guardado",
                            "Las equivalencias se guardaron en config/gestures_config.json.",
                            parent=self)
        self._flash("Catálogo guardado.")

    def _reset_catalog(self) -> None:
        confirmed = messagebox.askyesno(
            "Restaurar catálogo",
            "¿Restaurar las equivalencias de fábrica? Se perderán los cambios "
            "guardados en gestures_config.json.",
            parent=self,
        )
        if not confirmed:
            return
        try:
            config = restore_defaults()
        except OSError as exc:
            messagebox.showerror("No se pudo restaurar",
                                 f"No se pudo escribir el catálogo:\n{exc}", parent=self)
            return
        self.config_data = config
        self.interpreter.update_config(config)
        self._refresh_catalog_vars()
        messagebox.showinfo("Catálogo restaurado", "Se restauraron los valores de fábrica.",
                            parent=self)
        self._flash("Catálogo restaurado.")

    def _show_gesture_detail(self, name: str) -> None:
        """REQ-F-024: ventana con la postura de referencia y las equivalencias."""

        gesture = next((g for g in self.config_data["gestures"] if g["nombre"] == name), None)
        if gesture is None:
            return
        window = ctk.CTkToplevel(self)
        window.title(f"Gesto · {name}")
        window.geometry("520x470")
        window.resizable(False, False)
        window.configure(fg_color=t.BG)
        window.transient(self)
        window.grid_columnconfigure(1, weight=1)

        HandGlyph(window, name, size=120, bg=t.BG).grid(row=0, column=0, rowspan=3,
                                                        padx=(24, 18), pady=24, sticky="n")
        ctk.CTkLabel(window, text=name, font=t.font(22, "bold"), text_color=t.TEXT,
                     anchor="w").grid(row=0, column=1, sticky="sw", pady=(24, 0))
        ctk.CTkLabel(window, text=GESTURE_DESCRIPTIONS.get(name, gesture.get("descripcion", "")),
                     font=t.font(12), text_color=t.MUTED, anchor="w", justify="left",
                     wraplength=320).grid(row=1, column=1, sticky="nw")

        fingers = ctk.CTkFrame(window, fg_color="transparent")
        fingers.grid(row=2, column=1, sticky="nw", pady=(10, 0))
        for index, (finger, state) in enumerate(zip(FINGER_NAMES, GESTURE_GLYPHS[name])):
            ctk.CTkLabel(fingers, text=finger, font=t.font(12), text_color=t.SUBTLE, width=70,
                         anchor="w").grid(row=index, column=0, sticky="w")
            ctk.CTkLabel(fingers, text=FINGER_STATE_TEXT[state], font=t.font(12, "bold"),
                         text_color=t.TEXT if state != "fold" else t.MUTED, anchor="w").grid(
                row=index, column=1, sticky="w")

        card = Card(window, title="Equivalencias actuales")
        card.grid(row=3, column=0, columnspan=2, sticky="ew", padx=24, pady=(4, 24))
        for index, mode in enumerate(MODES):
            value = self._display_value(mode, gesture["equivalencias"].get(mode) or "") or "—"
            ctk.CTkLabel(card, text=MODE_NAMES[mode], font=t.font(12), text_color=t.MUTED,
                         anchor="w").grid(row=card.body_row + index, column=0, sticky="w",
                                          padx=16, pady=(6 if index == 0 else 2, 0))
            ctk.CTkLabel(card, text=value, font=t.mono(12), text_color=t.ACCENT,
                         anchor="e").grid(row=card.body_row + index, column=0, sticky="e",
                                          padx=16, pady=(6 if index == 0 else 2, 0))
        card.grid_rowconfigure(card.body_row + len(MODES), minsize=14)
        window.after(50, window.focus_force)

    # ============================================================ señal
    def _toggle_filter(self) -> None:
        enabled = bool(self.filter_switch.get())
        if self.worker is not None:
            self.worker.filter_enabled = enabled
        self.filter_status.set("One Euro activo" if enabled else "Desactivado",
                               t.ACCENT if enabled else t.SUBTLE)
        self._flash("Filtro de señal activado." if enabled else
                    "Filtro de señal desactivado: compara la estabilidad en el osciloscopio.")

    # ====================================================== vocabularios
    def _catalog_texts(self) -> dict[str, str]:
        return {g["nombre"]: g["equivalencias"].get("texto") or ""
                for g in self.config_data["gestures"]}

    def _on_vocabulary_select(self, name: str) -> None:
        try:
            self.vocabularies.set_active(name)
            self.vocabularies.save()
        except (VocabularyError, OSError) as exc:
            self._flash(f"No se pudo cambiar el vocabulario: {exc}", error=True)
            self.vocab_var.set(self.vocabularies.active)
            return
        self._refresh_vocabulary_ui()
        self.pages["Vocabularios"].refresh()
        self._flash(f"Modo Texto: vocabulario «{name}».")

    def _refresh_vocabulary_ui(self) -> None:
        """Sincroniza el selector de Operación con los vocabularios guardados."""

        self.vocab_menu.configure(values=self.vocabularies.names())
        self.vocab_var.set(self.vocabularies.active)

    # ========================================================== red IoT
    def _publish_gesture(self, gesture: str, mode: str, result: str | None) -> None:
        """Publica el gesto por MQTT; un fallo de red no detiene la aplicación."""

        try:
            self.publisher.publish_gesture(gesture, mode, result, self._last_confidence)
        except Exception as exc:
            self._flash(f"No se pudo publicar el gesto por MQTT: {exc}", error=True)

    def _toggle_publish(self, enabled: bool) -> None:
        self.publisher.enabled = enabled
        self._refresh_network_status()
        self._flash("Publicación MQTT activada." if enabled else "Publicación MQTT desactivada.")

    def _select_broker(self, use_mosquitto: bool) -> None:
        if use_mosquitto == self._use_mosquitto:
            return
        bus, error = create_bus(use_mosquitto)
        if error:
            self.pages["Red"].set_broker(self._use_mosquitto)
            self._flash(f"{error} Se sigue usando el broker local.", error=True)
            return
        self.publisher.set_bus(bus)
        self._use_mosquitto = use_mosquitto
        self._refresh_network_status()
        self._flash(f"Conectado a {bus.name}.")

    def _send_test_message(self) -> None:
        if not self.publisher.enabled:
            self._flash("Activa «Publicar gestos» para enviar la prueba.", error=True)
            return
        self.publisher.publish_gesture("Prueba", self.interpreter.mode, "PING", 1.0)
        self.pages["Red"].refresh()
        self._flash("Mensaje de prueba publicado.")

    def _refresh_network_status(self) -> None:
        if not self.publisher.enabled:
            self.network_status.set("Publicación apagada", t.SUBTLE)
            return
        name = self.publisher.bus.name if self.publisher.bus else "Sin broker"
        sent = int(self.analyzer.published)
        self.network_status.set(f"{name} · {sent} msg", t.ACCENT)

    # ============================================================ cierre
    def _on_close(self) -> None:
        """Cierre seguro: confirma, guarda la configuración y detiene los hilos (REQ-F-031)."""

        if not messagebox.askokcancel("Salir de Gestify", "¿Deseas cerrar Gestify?",
                                      parent=self):
            return
        if self._camera_scan_active:
            self._flash("Espera a que termine la detección de cámaras.", error=True)
            return
        if self.worker is not None:
            self.pause_camera()
            if self.worker is not None:
                return
        self._closing = True
        try:
            save_config(self.config_data)
        except Exception:
            pass
        try:
            self.publisher.close()
        except Exception:
            pass
        self.destroy()


def main() -> None:
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")

    # Ajuste de escala de la interfaz gráfica.
    ctk.set_widget_scaling(0.75)
    ctk.set_window_scaling(0.75)

    app = GestifyApp()
    app.mainloop()


if __name__ == "__main__":
    main()
