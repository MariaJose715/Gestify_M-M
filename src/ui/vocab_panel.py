"""Página «Vocabularios»: palabras por gesto para el modo Texto, editadas a mano."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox
from typing import Callable

import customtkinter as ctk

from src.ui import theme as t
from src.ui.widgets import Card, HandGlyph
from src.vocabularies import (
    CATALOG_NAME,
    MAX_TEXT_LENGTH,
    VocabularyError,
    VocabularyStore,
    from_display,
    to_display,
)


class VocabularyPanel(ctk.CTkFrame):
    """Lista de vocabularios a la izquierda y editor de palabras a la derecha."""

    def __init__(
        self,
        master,
        store: VocabularyStore,
        catalog_texts: Callable[[], dict[str, str]],
        on_changed: Callable[[], None],
        notify: Callable[[str, bool], None],
    ) -> None:
        super().__init__(master, fg_color="transparent")
        self.store = store
        self._catalog_texts = catalog_texts
        self._on_changed = on_changed
        self._notify = notify
        self._selected = store.active if store.active != CATALOG_NAME else (
            store.names()[1] if len(store.names()) > 1 else CATALOG_NAME)
        self._vars: dict[str, tk.StringVar] = {}
        self._entries: dict[str, ctk.CTkEntry] = {}
        self._list_buttons: dict[str, ctk.CTkButton] = {}

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 14))
        ctk.CTkLabel(header, text="Vocabularios", font=t.font(24, "bold"), text_color=t.TEXT,
                     anchor="w").grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(
            header,
            text="Crea grupos de palabras para el modo Texto y elige qué escribe cada gesto. "
                 "Activa un vocabulario aquí o desde Operación según lo que quieras escribir.",
            font=t.font(13), text_color=t.MUTED, anchor="w", justify="left", wraplength=860,
        ).grid(row=1, column=0, sticky="w", pady=(2, 0))

        self._build_list()
        self._build_editor()
        self.refresh()

    # ------------------------------------------------------------ lista
    def _build_list(self) -> None:
        card = Card(self, title="Mis vocabularios")
        card.grid(row=1, column=0, sticky="nsw", padx=(0, 14))
        card.configure(width=270)
        card.grid_rowconfigure(card.body_row, weight=1)
        self._list = ctk.CTkScrollableFrame(card, fg_color="transparent", width=236)
        self._list.grid(row=card.body_row, column=0, sticky="nsew", padx=8, pady=(8, 8))
        self._list.grid_columnconfigure(0, weight=1)

        actions = ctk.CTkFrame(card, fg_color="transparent")
        actions.grid(row=card.body_row + 1, column=0, sticky="ew", padx=16, pady=(0, 16))
        actions.grid_columnconfigure((0, 1), weight=1)
        t.primary_button(actions, "Nuevo", self._new, width=110).grid(
            row=0, column=0, sticky="ew", padx=(0, 4), pady=(0, 8))
        t.secondary_button(actions, "Duplicar", self._duplicate, width=110).grid(
            row=0, column=1, sticky="ew", padx=(4, 0), pady=(0, 8))
        self._rename_button = t.secondary_button(actions, "Renombrar", self._rename, width=110)
        self._rename_button.grid(row=1, column=0, sticky="ew", padx=(0, 4))
        self._delete_button = t.danger_button(actions, "Eliminar", self._delete, width=110)
        self._delete_button.grid(row=1, column=1, sticky="ew", padx=(4, 0))

    def _refresh_list(self) -> None:
        for button in self._list_buttons.values():
            button.destroy()
        self._list_buttons.clear()
        for row, name in enumerate(self.store.names()):
            active = name == self.store.active
            selected = name == self._selected
            label = f"{name}   ● en uso" if active else name
            button = ctk.CTkButton(
                self._list, text=label, anchor="w", height=36, corner_radius=t.RADIUS_SMALL,
                font=t.font(13, "bold" if selected else "normal"),
                fg_color=t.SURFACE_ALT if selected else "transparent",
                hover_color=t.SURFACE_HOVER,
                text_color=t.ACCENT if active else (t.TEXT if selected else t.MUTED),
                command=lambda n=name: self._select(n),
            )
            button.grid(row=row, column=0, sticky="ew", pady=2)
            self._list_buttons[name] = button

    # ----------------------------------------------------------- editor
    def _build_editor(self) -> None:
        card = Card(self)
        card.grid(row=1, column=1, sticky="nsew")
        card.grid_rowconfigure(2, weight=1)

        top = ctk.CTkFrame(card, fg_color="transparent")
        top.grid(row=0, column=0, sticky="ew", padx=20, pady=(16, 0))
        top.grid_columnconfigure(0, weight=1)
        self._title = ctk.CTkLabel(top, text="", font=t.font(20, "bold"), text_color=t.TEXT,
                                   anchor="w")
        self._title.grid(row=0, column=0, sticky="w")
        self._chip = ctk.CTkLabel(top, text="", font=t.font(11, "bold"), corner_radius=6,
                                  fg_color=t.ACCENT_DIM, text_color=t.ACCENT)
        self._chip.grid(row=0, column=1, sticky="e")
        self._note = ctk.CTkLabel(card, text="", font=t.font(12), text_color=t.MUTED,
                                  anchor="w", justify="left", wraplength=640)
        self._note.grid(row=1, column=0, sticky="ew", padx=20, pady=(2, 8))

        rows = ctk.CTkScrollableFrame(card, fg_color="transparent")
        rows.grid(row=2, column=0, sticky="nsew", padx=8)
        rows.grid_columnconfigure(2, weight=1)
        for index, gesture in enumerate(self.store.gestures):
            HandGlyph(rows, gesture, size=34, bg=t.SURFACE).grid(
                row=index, column=0, padx=(10, 10), pady=5)
            ctk.CTkLabel(rows, text=gesture, font=t.font(13, "bold"), text_color=t.TEXT,
                         width=130, anchor="w").grid(row=index, column=1, sticky="w")
            variable = tk.StringVar()
            entry = ctk.CTkEntry(rows, textvariable=variable, height=34, corner_radius=8,
                                 fg_color=t.BG, border_color=t.BORDER, text_color=t.TEXT,
                                 font=t.font(14))
            entry.grid(row=index, column=2, sticky="ew", padx=(8, 12), pady=5)
            self._vars[gesture] = variable
            self._entries[gesture] = entry

        footer = ctk.CTkFrame(card, fg_color="transparent")
        footer.grid(row=3, column=0, sticky="ew", padx=20, pady=(8, 18))
        footer.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(footer, text="\\n = salto de línea · ␠ = espacio · vacío = el gesto no "
                                  "escribe nada", font=t.font(11),
                     text_color=t.SUBTLE, anchor="w").grid(row=0, column=0, columnspan=4,
                                                           sticky="w", pady=(0, 8))
        self._discard_button = t.secondary_button(footer, "Descartar", self._load_editor,
                                                  width=110)
        self._discard_button.grid(row=1, column=1, padx=(8, 0))
        self._save_button = t.secondary_button(footer, "Guardar cambios", self._save,
                                               width=150)
        self._save_button.grid(row=1, column=2, padx=(8, 0))
        self._activate_button = t.primary_button(footer, "Usar para escribir", self._activate,
                                                 width=170)
        self._activate_button.grid(row=1, column=3, padx=(8, 0))

    def _load_editor(self) -> None:
        name = self._selected
        is_catalog = name == CATALOG_NAME
        values = self._catalog_texts() if is_catalog else self.store.get(name)
        for gesture, variable in self._vars.items():
            variable.set(to_display(values.get(gesture, "")))
            self._entries[gesture].configure(
                state="disabled" if is_catalog else "normal",
                text_color=t.MUTED if is_catalog else t.TEXT,
            )
        self._title.configure(text=name)
        active = name == self.store.active
        self._chip.configure(text="  EN USO  " if active else "",
                             fg_color=t.ACCENT_DIM if active else "transparent")
        self._note.configure(
            text="Usa la columna Texto del catálogo de gestos. Para cambiarla, ve a Catálogo."
            if is_catalog else
            "Escribe la palabra o frase que quieres que produzca cada gesto en el modo Texto.")
        editable = "disabled" if is_catalog else "normal"
        for button in (self._save_button, self._discard_button, self._rename_button,
                       self._delete_button):
            button.configure(state=editable)
        if active:
            self._activate_button.configure(state="disabled", text="En uso",
                                            fg_color=t.SURFACE_ALT,
                                            text_color_disabled=t.ACCENT)
        else:
            self._activate_button.configure(state="normal", text="Usar para escribir",
                                            fg_color=t.ACCENT)

    def _collect(self) -> dict[str, str]:
        return {gesture: from_display(var.get()) for gesture, var in self._vars.items()}

    def _is_dirty(self) -> bool:
        if self._selected == CATALOG_NAME:
            return False
        return self._collect() != self.store.get(self._selected)

    # --------------------------------------------------------- acciones
    def refresh(self) -> None:
        if self._selected not in self.store.names():
            self._selected = self.store.active
        self._refresh_list()
        self._load_editor()

    def _select(self, name: str) -> None:
        if name == self._selected:
            return
        if self._is_dirty():
            answer = messagebox.askyesnocancel(
                "Cambios sin guardar",
                f"¿Guardar los cambios de «{self._selected}» antes de cambiar?", parent=self)
            if answer is None:
                return
            if answer and not self._save():
                return
        self._selected = name
        self.refresh()

    def _persist(self, message: str) -> bool:
        try:
            self.store.save()
        except OSError as exc:
            messagebox.showerror("No se pudo guardar", str(exc), parent=self)
            return False
        self.refresh()
        self._on_changed()
        self._notify(message, False)
        return True

    def _save(self) -> bool:
        try:
            self.store.update(self._selected, self._collect())
        except VocabularyError as exc:
            messagebox.showerror("Vocabulario inválido", str(exc), parent=self)
            return False
        return self._persist(f"Vocabulario «{self._selected}» guardado.")

    def _activate(self) -> None:
        if self._is_dirty() and not self._save():
            return
        self.store.set_active(self._selected)
        self._persist(f"Ahora el modo Texto usa «{self._selected}».")

    def _ask_name(self, title: str, text: str) -> str | None:
        dialog = ctk.CTkInputDialog(title=title, text=text)
        value = dialog.get_input()
        return value.strip() if value else None

    def _new(self) -> None:
        name = self._ask_name("Nuevo vocabulario", "Nombre del vocabulario:")
        if not name:
            return
        try:
            self._selected = self.store.create(name)
        except VocabularyError as exc:
            messagebox.showerror("Nombre inválido", str(exc), parent=self)
            return
        self._persist(f"Vocabulario «{self._selected}» creado. Escribe sus palabras.")

    def _duplicate(self) -> None:
        base = self._catalog_texts() if self._selected == CATALOG_NAME else self._collect()
        name = self._ask_name("Duplicar vocabulario",
                              f"Nombre para la copia de «{self._selected}»:")
        if not name:
            return
        try:
            base = {g: v[:MAX_TEXT_LENGTH] for g, v in base.items()}
            self._selected = self.store.create(name, base)
        except VocabularyError as exc:
            messagebox.showerror("Nombre inválido", str(exc), parent=self)
            return
        self._persist(f"Copia «{self._selected}» creada.")

    def _rename(self) -> None:
        name = self._ask_name("Renombrar vocabulario", f"Nuevo nombre para «{self._selected}»:")
        if not name:
            return
        try:
            self._selected = self.store.rename(self._selected, name)
        except VocabularyError as exc:
            messagebox.showerror("Nombre inválido", str(exc), parent=self)
            return
        self._persist(f"Vocabulario renombrado a «{self._selected}».")

    def _delete(self) -> None:
        if not messagebox.askyesno("Eliminar vocabulario",
                                   f"¿Eliminar «{self._selected}»? No se puede deshacer.",
                                   parent=self):
            return
        name = self._selected
        try:
            self.store.delete(name)
        except VocabularyError as exc:
            messagebox.showerror("No se pudo eliminar", str(exc), parent=self)
            return
        self._selected = self.store.active
        self._persist(f"Vocabulario «{name}» eliminado.")
