"""Paleta, tipografía y medidas de la interfaz de Gestify.

Todos los colores de la GUI salen de aquí para que la apariencia sea
coherente y se pueda ajustar en un solo lugar. Los contrastes de texto sobre
las superficies cumplen WCAG 2.1 AA (>= 4,5:1, REQ-NFR-009).
"""

from __future__ import annotations

import sys

import customtkinter as ctk

# Superficies (de más profunda a más elevada)
BG = "#0E1117"
SIDEBAR = "#121722"
SURFACE = "#171D2A"
SURFACE_ALT = "#1E2535"
SURFACE_HOVER = "#262E41"
BORDER = "#2A3347"

# Texto
TEXT = "#E8ECF4"
MUTED = "#9AA4B8"
SUBTLE = "#7F8AA0"

# Acentos y estados
ACCENT = "#4FD1A5"
ACCENT_HOVER = "#3DB990"
ACCENT_DIM = "#1F4B3E"
ACCENT_STRONG = "#22735A"  # fondo de selección con texto claro (contraste > 5:1)
BLUE = "#7C9CFF"
BLUE_DIM = "#28345A"
AMBER = "#F2B84B"
RED = "#F2626B"
RED_HOVER = "#D94F58"
ON_ACCENT = "#0B1A14"

STATE_COLORS = {
    "Iniciando": SUBTLE,
    "Capturando": ACCENT,
    "Pausado": AMBER,
    "Error": RED,
}

RADIUS = 14
RADIUS_SMALL = 9
PAD = 18

_FAMILY = "Segoe UI" if sys.platform.startswith("win") else "Helvetica"
_MONO = "Consolas" if sys.platform.startswith("win") else "Courier"


def font(size: int = 13, weight: str = "normal") -> ctk.CTkFont:
    return ctk.CTkFont(family=_FAMILY, size=size, weight=weight)


def mono(size: int = 12) -> ctk.CTkFont:
    return ctk.CTkFont(family=_MONO, size=size)


def primary_button(master, text: str, command, width: int = 140, **kwargs) -> ctk.CTkButton:
    return ctk.CTkButton(
        master,
        text=text,
        command=command,
        width=width,
        height=kwargs.pop("height", 36),
        corner_radius=RADIUS_SMALL,
        fg_color=ACCENT,
        hover_color=ACCENT_HOVER,
        text_color=ON_ACCENT,
        font=font(13, "bold"),
        **kwargs,
    )


def secondary_button(master, text: str, command, width: int = 120, **kwargs) -> ctk.CTkButton:
    return ctk.CTkButton(
        master,
        text=text,
        command=command,
        width=width,
        height=kwargs.pop("height", 36),
        corner_radius=RADIUS_SMALL,
        fg_color=SURFACE_ALT,
        hover_color=SURFACE_HOVER,
        border_width=1,
        border_color=BORDER,
        text_color=TEXT,
        font=font(13),
        **kwargs,
    )


def danger_button(master, text: str, command, width: int = 140, **kwargs) -> ctk.CTkButton:
    return ctk.CTkButton(
        master,
        text=text,
        command=command,
        width=width,
        height=kwargs.pop("height", 36),
        corner_radius=RADIUS_SMALL,
        fg_color="transparent",
        hover_color="#3A1E24",
        border_width=1,
        border_color=RED,
        text_color=RED,
        font=font(13),
        **kwargs,
    )
