"""Componentes visuales reutilizables de la interfaz."""

from __future__ import annotations

import tkinter as tk
from typing import Callable

import customtkinter as ctk

from src.ui import theme as t

# Estado de cada dedo (pulgar, índice, medio, anular, meñique):
# "up" extendido, "fold" flexionado, "touch" pulgar e índice unidos,
# "thumb_up" / "thumb_down" pulgar apuntando arriba o abajo.
GESTURE_GLYPHS: dict[str, tuple[str, str, str, str, str]] = {
    "Mano Abierta": ("up", "up", "up", "up", "up"),
    "Puno Cerrado": ("fold", "fold", "fold", "fold", "fold"),
    "Indice Arriba": ("fold", "up", "fold", "fold", "fold"),
    "Victoria": ("fold", "up", "up", "fold", "fold"),
    "OK": ("touch", "touch", "up", "up", "up"),
    "Pulgar Arriba": ("thumb_up", "fold", "fold", "fold", "fold"),
    "Pulgar Abajo": ("thumb_down", "fold", "fold", "fold", "fold"),
    "Pellizco": ("touch", "touch", "fold", "fold", "fold"),
}

FINGER_NAMES = ("Pulgar", "Índice", "Medio", "Anular", "Meñique")
FINGER_STATE_TEXT = {
    "up": "extendido",
    "fold": "flexionado",
    "touch": "en contacto",
    "thumb_up": "hacia arriba",
    "thumb_down": "hacia abajo",
}


class HandGlyph(tk.Canvas):
    """Dibujo esquemático de la mano para un gesto (sin imágenes externas)."""

    def __init__(
        self,
        master,
        gesture: str,
        size: int = 56,
        color: str = t.ACCENT,
        bg: str = t.SURFACE,
    ) -> None:
        super().__init__(master, width=size, height=size, bg=bg, highlightthickness=0, bd=0)
        self._size = size
        self._color = color
        self.draw(gesture)

    def draw(self, gesture: str, color: str | None = None) -> None:
        self.delete("all")
        color = color or self._color
        s = self._size
        width = max(3, int(s * 0.1))
        pattern = GESTURE_GLYPHS.get(gesture)
        if pattern is None:
            self.create_text(s / 2, s / 2, text="?", fill=t.SUBTLE, font=(None, int(s * 0.4)))
            return

        thumb, *fingers = pattern
        dim = t.SUBTLE

        # Palma
        self.create_rectangle(
            s * 0.28, s * 0.52, s * 0.80, s * 0.86, outline=color, width=max(2, width // 2)
        )

        # Índice, medio, anular y meñique
        xs = (0.34, 0.47, 0.60, 0.73)
        tops = (0.12, 0.08, 0.12, 0.20)
        for x, top, state in zip(xs, tops, fingers):
            if state == "up":
                self.create_line(s * x, s * 0.52, s * x, s * top, fill=color, width=width,
                                 capstyle="round")
            elif state == "touch":
                self.create_line(s * x, s * 0.52, s * x, s * 0.36, fill=color, width=width,
                                 capstyle="round")
            else:
                self.create_line(s * x, s * 0.52, s * x, s * 0.44, fill=dim, width=width,
                                 capstyle="round")

        # Pulgar
        if thumb == "up":
            self.create_line(s * 0.28, s * 0.66, s * 0.10, s * 0.42, fill=color, width=width,
                             capstyle="round")
        elif thumb == "thumb_up":
            self.create_line(s * 0.24, s * 0.58, s * 0.24, s * 0.14, fill=color, width=width,
                             capstyle="round")
        elif thumb == "thumb_down":
            self.create_line(s * 0.24, s * 0.80, s * 0.24, s * 0.98, fill=color, width=width,
                             capstyle="round")
        elif thumb == "touch":
            self.create_line(s * 0.28, s * 0.66, s * 0.22, s * 0.40, fill=color, width=width,
                             capstyle="round")
            r = s * 0.075
            self.create_oval(s * 0.28 - r, s * 0.33 - r, s * 0.28 + r, s * 0.33 + r,
                             outline=color, width=max(2, width // 2))
        else:
            self.create_line(s * 0.28, s * 0.70, s * 0.20, s * 0.62, fill=dim, width=width,
                             capstyle="round")


class Card(ctk.CTkFrame):
    """Superficie con borde suave y título opcional."""

    def __init__(self, master, title: str | None = None, subtitle: str | None = None, **kwargs):
        kwargs.setdefault("fg_color", t.SURFACE)
        kwargs.setdefault("corner_radius", t.RADIUS)
        kwargs.setdefault("border_width", 1)
        kwargs.setdefault("border_color", t.BORDER)
        super().__init__(master, **kwargs)
        self.grid_columnconfigure(0, weight=1)
        self._next_row = 0
        if title:
            ctk.CTkLabel(self, text=title, font=t.font(14, "bold"), text_color=t.TEXT,
                         anchor="w").grid(row=0, column=0, sticky="ew", padx=16, pady=(14, 0))
            self._next_row = 1
        if subtitle:
            ctk.CTkLabel(self, text=subtitle, font=t.font(12), text_color=t.MUTED, anchor="w",
                         justify="left", wraplength=520).grid(
                row=self._next_row, column=0, sticky="ew", padx=16, pady=(2, 0))
            self._next_row += 1

    @property
    def body_row(self) -> int:
        """Primera fila libre debajo del título."""

        return self._next_row


class MetricCard(ctk.CTkFrame):
    """Indicador numérico compacto (FPS, latencia, confianza...)."""

    def __init__(self, master, title: str, value: str = "—", caption: str = "") -> None:
        super().__init__(master, fg_color=t.SURFACE, corner_radius=t.RADIUS_SMALL + 2,
                         border_width=1, border_color=t.BORDER)
        self.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(self, text=title.upper(), font=t.font(10, "bold"), text_color=t.SUBTLE,
                     anchor="w").grid(row=0, column=0, sticky="ew", padx=14, pady=(10, 0))
        self.value = ctk.CTkLabel(self, text=value, font=t.font(22, "bold"), text_color=t.TEXT,
                                  anchor="w")
        self.value.grid(row=1, column=0, sticky="ew", padx=14)
        self.caption = ctk.CTkLabel(self, text=caption, font=t.font(11), text_color=t.MUTED,
                                    anchor="w")
        self.caption.grid(row=2, column=0, sticky="ew", padx=14, pady=(0, 10))

    def set(self, value: str, color: str | None = None, caption: str | None = None) -> None:
        self.value.configure(text=value, text_color=color or t.TEXT)
        if caption is not None:
            self.caption.configure(text=caption)


class NavButton(ctk.CTkFrame):
    """Elemento de la barra lateral con indicador del ítem activo."""

    def __init__(self, master, text: str, caption: str, command: Callable[[], None]) -> None:
        super().__init__(master, fg_color="transparent", corner_radius=t.RADIUS_SMALL)
        self.grid_columnconfigure(1, weight=1)
        self._indicator = ctk.CTkFrame(self, width=4, height=34, corner_radius=2,
                                       fg_color="transparent")
        self._indicator.grid(row=0, column=0, rowspan=2, sticky="ns", padx=(0, 10), pady=6)
        self._title = ctk.CTkLabel(self, text=text, font=t.font(14, "bold"), text_color=t.MUTED,
                                   anchor="w")
        self._title.grid(row=0, column=1, sticky="ew", pady=(7, 0))
        self._caption = ctk.CTkLabel(self, text=caption, font=t.font(11), text_color=t.SUBTLE,
                                     anchor="w")
        self._caption.grid(row=1, column=1, sticky="ew", pady=(0, 7))
        for widget in (self, self._title, self._caption):
            widget.bind("<Button-1>", lambda _e: command())
            widget.bind("<Enter>", lambda _e: self._hover(True))
            widget.bind("<Leave>", lambda _e: self._hover(False))
        self._active = False

    def _hover(self, inside: bool) -> None:
        if not self._active:
            self.configure(fg_color=t.SURFACE if inside else "transparent")

    def set_active(self, active: bool) -> None:
        self._active = active
        self.configure(fg_color=t.SURFACE_ALT if active else "transparent")
        self._indicator.configure(fg_color=t.ACCENT if active else "transparent")
        self._title.configure(text_color=t.TEXT if active else t.MUTED)


class StatusDot(ctk.CTkFrame):
    """Punto de color + texto, para estados en la barra lateral."""

    def __init__(self, master, label: str, value: str, color: str = t.SUBTLE) -> None:
        super().__init__(master, fg_color="transparent")
        self._dot = tk.Canvas(self, width=10, height=10, bg=t.SIDEBAR, highlightthickness=0)
        self._dot.grid(row=0, column=0, rowspan=2, padx=(0, 10))
        ctk.CTkLabel(self, text=label, font=t.font(10, "bold"), text_color=t.SUBTLE,
                     anchor="w").grid(row=0, column=1, sticky="w")
        self._value = ctk.CTkLabel(self, text=value, font=t.font(12), text_color=t.TEXT,
                                   anchor="w")
        self._value.grid(row=1, column=1, sticky="w")
        self.set(value, color)

    def set(self, value: str, color: str) -> None:
        self._dot.delete("all")
        self._dot.create_oval(1, 1, 9, 9, fill=color, outline=color)
        self._value.configure(text=value)


class SignalScope(tk.Canvas):
    """Osciloscopio de dos canales para la confianza y la estabilidad.

    Dibuja las últimas ``samples`` muestras como trazas, con una retícula de
    fondo y una línea punteada en el umbral de decisión (0,80).
    """

    def __init__(self, master, width: int = 640, height: int = 120, samples: int = 160,
                 threshold: float = 0.80, bg: str = t.BG) -> None:
        super().__init__(master, width=width, height=height, bg=bg, highlightthickness=0, bd=0)
        self._width, self._height = width, height
        self._samples = samples
        self._threshold = threshold
        self._confidence: list[float] = []
        self._stability: list[float] = []
        self.bind("<Configure>", self._on_resize)
        self.redraw()

    def _on_resize(self, event) -> None:
        self._width, self._height = max(event.width, 50), max(event.height, 40)
        self.redraw()

    def push(self, confidence: float, stability: float) -> None:
        self._confidence.append(max(0.0, min(1.0, confidence)))
        self._stability.append(max(0.0, min(1.0, stability)))
        del self._confidence[:-self._samples]
        del self._stability[:-self._samples]
        self.redraw()

    def clear(self) -> None:
        self._confidence.clear()
        self._stability.clear()
        self.redraw()

    def _y(self, value: float) -> float:
        pad = 8
        return pad + (1.0 - value) * (self._height - 2 * pad)

    def redraw(self) -> None:
        self.delete("all")
        w, h = self._width, self._height
        for i in range(1, 8):
            x = w * i / 8
            self.create_line(x, 0, x, h, fill="#1A2130")
        for value in (0.25, 0.5, 0.75):
            y = self._y(value)
            self.create_line(0, y, w, y, fill="#1A2130")
        y = self._y(self._threshold)
        self.create_line(0, y, w, y, fill=t.AMBER, dash=(4, 4))
        self.create_text(w - 6, y - 8, text="umbral 0,80", fill=t.AMBER, anchor="e",
                         font=(None, 8))
        for series, color in ((self._stability, t.BLUE), (self._confidence, t.ACCENT)):
            if len(series) < 2:
                continue
            step = w / (self._samples - 1)
            offset = self._samples - len(series)
            points: list[float] = []
            for index, value in enumerate(series):
                points.extend(((offset + index) * step, self._y(value)))
            self.create_line(*points, fill=color, width=2, smooth=False)


class TrafficChart(tk.Canvas):
    """Barras de bytes por segundo, como un monitor de tráfico de red."""

    def __init__(self, master, width: int = 600, height: int = 120, bg: str = t.SURFACE) -> None:
        super().__init__(master, width=width, height=height, bg=bg, highlightthickness=0, bd=0)
        self._width, self._height = width, height
        self._series: list[int] = []
        self.bind("<Configure>", self._on_resize)
        self.redraw()

    def _on_resize(self, event) -> None:
        self._width, self._height = max(event.width, 50), max(event.height, 40)
        self.redraw()

    def set_series(self, series: list[int]) -> None:
        if series != self._series:
            self._series = list(series)
            self.redraw()

    def redraw(self) -> None:
        self.delete("all")
        w, h = self._width, self._height
        top, bottom = 18, h - 16
        for value in (0.0, 0.5, 1.0):
            y = bottom - value * (bottom - top)
            self.create_line(0, y, w, y, fill="#232B3C")
        peak = max(self._series) if self._series else 0
        scale = max(peak, 1)
        self.create_text(4, 8, text=f"máx {peak} B/s", fill=t.SUBTLE, anchor="w", font=(None, 8))
        self.create_text(4, h - 6, text=f"-{len(self._series)} s", fill=t.SUBTLE, anchor="w",
                         font=(None, 8))
        self.create_text(w - 4, h - 6, text="ahora", fill=t.SUBTLE, anchor="e", font=(None, 8))
        if not self._series:
            return
        slot = w / len(self._series)
        for index, value in enumerate(self._series):
            if value <= 0:
                continue
            x0 = index * slot + 2
            y0 = bottom - (value / scale) * (bottom - top)
            self.create_rectangle(x0, y0, x0 + max(slot - 4, 1), bottom, fill=t.BLUE, width=0)
