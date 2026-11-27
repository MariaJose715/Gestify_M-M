"""Punto de entrada e interfaz gráfica de Gestify.

La GUI corre en el hilo principal de Tkinter. Todo el procesamiento de video
ocurre en ``CameraWorker`` y se comunica mediante ``queue.Queue``; la interfaz
solo consume frames y eventos con ``after()``.
"""

from __future__ import annotations

import os
import queue
import tkinter as tk
from copy import deepcopy
from tkinter import filedialog, messagebox
from typing import Any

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
from src.storage import (
    ConfigError,
    export_text,
    load_config,
    restore_defaults,
    save_config,
    validate_config,
)

MODE_LABELS = {
    "Texto": "texto",
    "Comandos": "comandos",
    "Acciones": "acciones",
    "Global": "global",
}

MODE_HINTS = {
    "texto": "Los gestos insertan caracteres o palabras en el editor.",
    "comandos": "Los gestos navegan entre pestañas y enfocan el editor.",
    "acciones": "Los gestos pausan, copian, limpian o exportan el texto.",
    "global": (
        "⚠ MODO GLOBAL: los gestos envían teclas reales al sistema operativo. "
        "Úsalo con cuidado; puede afectar otras aplicaciones."
    ),
}

STATE_STYLES = {
    "Iniciando": ("CÁMARA: INICIANDO", "#475569"),
    "Capturando": ("CÁMARA: ACTIVA", "#16a34a"),
    "Pausado": ("CÁMARA: PAUSADA", "#ca8a04"),
    "Error": ("CÁMARA: ERROR", "#dc2626"),
}

HELP_TEXT = """GESTIFY · AYUDA RÁPIDA

1. QUÉ HACE
Gestify captura video de la webcam, detecta 21 puntos de la mano con
MediaPipe y clasifica 8 gestos estáticos. Cada gesto se traduce según el
modo activo. Todo el procesamiento es local: el video no se envía a internet.

2. MODOS DE OPERACIÓN
• Texto: inserta la equivalencia de texto en el editor.
• Comandos: navega por las pestañas de la aplicación.
• Acciones: pausa/reanuda la cámara, copia, limpia o exporta el texto.
• Global: envía teclas reales al sistema operativo (diapositivas, multimedia).

3. MODO GLOBAL
Antes de activarlo, Gestify pide confirmación. Las teclas configuradas son:
• KEY_SPACE     → espacio (avanzar diapositiva)
• KEY_LEFT      → flecha izquierda (diapositiva anterior)
• KEY_RIGHT     → flecha derecha (siguiente diapositiva)
• KEY_ENTER     → Enter
• KEY_ESC       → Escape
• VOLUME_UP     → subir volumen
• VOLUME_DOWN   → bajar volumen
• VOLUME_MUTE   → silenciar/activar sonido

También se aceptan combinaciones como ctrl+s o alt+tab si se edita el JSON,
pero el catálogo de fábrica usa los tokens anteriores.

4. GESTOS
• Mano Abierta: todos los dedos extendidos.
• Puno Cerrado: todos los dedos flexionados.
• Indice Arriba: solo el índice extendido hacia arriba.
• Victoria: índice y medio extendidos y separados.
• OK: pulgar e índice formando un círculo, resto extendido.
• Pulgar Arriba: puño con el pulgar hacia arriba.
• Pulgar Abajo: puño con el pulgar hacia abajo.
• Pellizco: pulgar e índice juntos, resto flexionado.

5. CATÁLOGO
Puedes editar las equivalencias de los 4 modos. En el modo Texto:
• Escribe \\n para representar un salto de línea.
• Escribe ␠ para representar un espacio.
En Comandos, Acciones y Global usa los tokens válidos; no se permiten valores
duplicados dentro del mismo modo. Los cambios se guardan de forma atómica en
config/gestures_config.json.

6. CONSEJOS
• Ilumina la mano de frente y evita contraluz fuerte.
• Mantén la mano entre 30 y 100 cm de la cámara.
• Espera a que la barra de estabilidad se complete (3 fotogramas).
• Si un gesto se repite demasiado, retira la mano antes de volver a hacerlo.
• Presiona "Reintentar" si la cámara se desconecta.

7. PRIVACIDAD
Los frames viven en memoria RAM y se descartan después de la inferencia.
No se guardan videos ni se transmiten datos por la red.
"""


class GestifyApp(ctk.CTk):
    """Ventana principal de Gestify."""

    def __init__(self) -> None:
        super().__init__()

        self.title("Gestify · Reconocimiento de gestos")
        self.geometry("1240x800")
        self.minsize(1120, 720)
        self.configure(fg_color="#0b0f14")

        self.frame_queue: queue.Queue = queue.Queue(maxsize=1)
        self.status_queue: queue.Queue = queue.Queue(maxsize=60)
        self.gesture_queue: queue.Queue = queue.Queue(maxsize=20)

        self._warnings: list[str] = []
        self.config_data = load_config(warnings=self._warnings)
        self.interpreter = Interpreter(self.config_data)

        self.worker: CameraWorker | None = None
        self.paused = True
        self._closing = False
        self._current_image: Any | None = None
        self._last_error: str | None = None
        self._feedback_after_id: str | None = None
        self._mode_label = "Texto"
        self.catalog_vars: dict[str, dict[str, tk.StringVar]] = {}

        self._build_ui()
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self.after(33, self._poll)

        if self._warnings:
            self.after(700, self._show_load_warnings)
        if os.environ.get("GESTIFY_NO_AUTOSTART") != "1":
            self.after(150, self.start_camera)

    # ------------------------------------------------------------------ UI
    def _build_ui(self) -> None:
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=24, pady=(18, 8))
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="GESTIFY",
            font=ctk.CTkFont(size=30, weight="bold"),
            text_color="#f8fafc",
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkLabel(
            header,
            text="Reconocimiento e interpretación de gestos en tiempo real · 100% local",
            font=ctk.CTkFont(size=13),
            text_color="#94a3b8",
        ).grid(row=1, column=0, sticky="w", pady=(2, 0))

        self.camera_badge = ctk.CTkLabel(
            header,
            text="CÁMARA: INICIANDO",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#ffffff",
            fg_color="#475569",
            corner_radius=10,
            padx=12,
            pady=6,
        )
        self.camera_badge.grid(row=0, column=1, rowspan=2, sticky="e")

        self.tabview = ctk.CTkTabview(
            self,
            fg_color="#0f172a",
            segmented_button_selected_color="#2563eb",
            segmented_button_selected_hover_color="#1d4ed8",
        )
        self.tabview.grid(row=1, column=0, sticky="nsew", padx=18, pady=(0, 18))
        self.tabview.add("Operacion")
        self.tabview.add("Catalogo")
        self.tabview.add("Ayuda")

        self._build_operation_tab(self.tabview.tab("Operacion"))
        self._build_catalog_tab(self.tabview.tab("Catalogo"))
        self._build_help_tab(self.tabview.tab("Ayuda"))

    def _build_operation_tab(self, tab: ctk.CTkFrame) -> None:
        tab.grid_columnconfigure(0, weight=3)
        tab.grid_columnconfigure(1, weight=2)
        tab.grid_rowconfigure(0, weight=1)

        video_card = ctk.CTkFrame(tab, fg_color="#111827", corner_radius=14)
        video_card.grid(row=0, column=0, sticky="nsew", padx=(8, 6), pady=8)
        video_card.grid_columnconfigure(0, weight=1)
        video_card.grid_rowconfigure(0, weight=1)

        self.video_label = ctk.CTkLabel(
            video_card,
            text="Esperando cámara...",
            width=640,
            height=480,
            fg_color="#020617",
            corner_radius=10,
            font=ctk.CTkFont(size=16),
            text_color="#64748b",
        )
        self.video_label.grid(row=0, column=0, padx=12, pady=(12, 6))

        status_frame = ctk.CTkFrame(video_card, fg_color="transparent")
        status_frame.grid(row=1, column=0, sticky="ew", padx=12, pady=(0, 4))
        for column in range(3):
            status_frame.grid_columnconfigure(column, weight=1)

        self.fps_label = ctk.CTkLabel(
            status_frame, text="FPS: --", font=ctk.CTkFont(size=13, weight="bold")
        )
        self.fps_label.grid(row=0, column=0, sticky="w")
        self.gesture_label = ctk.CTkLabel(
            status_frame, text="Gesto: --", font=ctk.CTkFont(size=13, weight="bold")
        )
        self.gesture_label.grid(row=0, column=1)
        self.confidence_label = ctk.CTkLabel(
            status_frame, text="Confianza: --", font=ctk.CTkFont(size=13, weight="bold")
        )
        self.confidence_label.grid(row=0, column=2, sticky="e")

        stability_frame = ctk.CTkFrame(video_card, fg_color="transparent")
        stability_frame.grid(row=2, column=0, sticky="ew", padx=12, pady=(0, 4))
        stability_frame.grid_columnconfigure(0, weight=1)
        self.stability_bar = ctk.CTkProgressBar(
            stability_frame, height=8, progress_color="#38bdf8"
        )
        self.stability_bar.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self.stability_bar.set(0)
        self.stability_label = ctk.CTkLabel(
            stability_frame, text="Estabilidad: 0%", font=ctk.CTkFont(size=12)
        )
        self.stability_label.grid(row=0, column=1, sticky="e")

        controls = ctk.CTkFrame(video_card, fg_color="transparent")
        controls.grid(row=3, column=0, sticky="ew", padx=12, pady=(4, 12))
        controls.grid_columnconfigure(2, weight=1)

        self.camera_button = ctk.CTkButton(
            controls,
            text="Pausar cámara",
            width=150,
            command=self.toggle_camera,
            fg_color="#2563eb",
            hover_color="#1d4ed8",
        )
        self.camera_button.grid(row=0, column=0, padx=(0, 8))

        self.retry_button = ctk.CTkButton(
            controls,
            text="Reintentar",
            width=110,
            command=self.start_camera,
            fg_color="#334155",
            hover_color="#475569",
        )
        self.retry_button.grid(row=0, column=1)

        control_card = ctk.CTkFrame(tab, fg_color="#111827", corner_radius=14)
        control_card.grid(row=0, column=1, sticky="nsew", padx=(6, 8), pady=8)
        control_card.grid_columnconfigure(0, weight=1)
        control_card.grid_rowconfigure(4, weight=1)

        ctk.CTkLabel(
            control_card,
            text="Modo de operación",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="#cbd5e1",
        ).grid(row=0, column=0, sticky="w", padx=14, pady=(14, 4))

        self.mode_selector = ctk.CTkSegmentedButton(
            control_card,
            values=list(MODE_LABELS.keys()),
            command=self._on_mode_change,
            font=ctk.CTkFont(size=12),
        )
        self.mode_selector.grid(row=1, column=0, sticky="ew", padx=14, pady=(0, 4))
        self.mode_selector.set("Texto")

        self.mode_hint = ctk.CTkLabel(
            control_card,
            text=MODE_HINTS["texto"],
            font=ctk.CTkFont(size=12),
            text_color="#94a3b8",
            wraplength=360,
            justify="left",
        )
        self.mode_hint.grid(row=2, column=0, sticky="w", padx=14, pady=(0, 8))

        ctk.CTkLabel(
            control_card,
            text="Texto reconocido",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="#cbd5e1",
        ).grid(row=3, column=0, sticky="w", padx=14)

        self.textbox = ctk.CTkTextbox(
            control_card,
            wrap="word",
            height=270,
            font=ctk.CTkFont(size=15),
        )
        self.textbox.grid(row=4, column=0, sticky="nsew", padx=14, pady=(4, 8))

        buttons = ctk.CTkFrame(control_card, fg_color="transparent")
        buttons.grid(row=5, column=0, sticky="ew", padx=14, pady=(0, 8))
        for column in range(3):
            buttons.grid_columnconfigure(column, weight=1)

        self.copy_button = ctk.CTkButton(
            buttons, text="Copiar", command=self._copy_text, fg_color="#334155"
        )
        self.copy_button.grid(row=0, column=0, padx=(0, 4), sticky="ew")
        self.clear_button = ctk.CTkButton(
            buttons, text="Limpiar", command=self._clear_text, fg_color="#475569"
        )
        self.clear_button.grid(row=0, column=1, padx=4, sticky="ew")
        self.export_button = ctk.CTkButton(
            buttons, text="Exportar .TXT", command=self._export_text, fg_color="#16a34a"
        )
        self.export_button.grid(row=0, column=2, padx=(4, 0), sticky="ew")

        self.feedback_label = ctk.CTkLabel(
            control_card,
            text="Listo.",
            font=ctk.CTkFont(size=12),
            text_color="#94a3b8",
            wraplength=360,
            justify="left",
        )
        self.feedback_label.grid(row=6, column=0, sticky="w", padx=14, pady=(0, 14))

    def _build_catalog_tab(self, tab: ctk.CTkFrame) -> None:
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            tab,
            text=(
                "Edita las equivalencias de cada gesto. En Texto, usa \\n para "
                "salto de línea y ␠ para un espacio. No se permiten comandos, "
                "acciones ni teclas globales duplicadas dentro del mismo modo."
            ),
            font=ctk.CTkFont(size=12),
            text_color="#94a3b8",
            wraplength=1050,
            justify="left",
        ).grid(row=0, column=0, sticky="w", padx=12, pady=(10, 4))

        scroll = ctk.CTkScrollableFrame(tab, fg_color="#111827", corner_radius=12)
        scroll.grid(row=1, column=0, sticky="nsew", padx=8, pady=4)
        for column in range(5):
            scroll.grid_columnconfigure(column, weight=1)

        headers = ["Gesto", "Texto", "Comandos", "Acciones", "Global"]
        for column, header in enumerate(headers):
            ctk.CTkLabel(
                scroll,
                text=header,
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color="#cbd5e1",
            ).grid(row=0, column=column, padx=4, pady=(6, 8), sticky="ew")

        for row, gesture in enumerate(self.config_data["gestures"], start=1):
            ctk.CTkLabel(
                scroll,
                text=gesture["nombre"],
                font=ctk.CTkFont(size=12, weight="bold"),
                anchor="w",
            ).grid(row=row, column=0, padx=4, pady=3, sticky="ew")

            variables: dict[str, tk.StringVar] = {}
            for column, mode in enumerate(MODES, start=1):
                variable = tk.StringVar(
                    value=self._display_value(
                        mode, gesture["equivalencias"].get(mode) or ""
                    )
                )
                entry = ctk.CTkEntry(scroll, textvariable=variable, width=150)
                entry.grid(row=row, column=column, padx=4, pady=3, sticky="ew")
                variables[mode] = variable
            self.catalog_vars[gesture["nombre"]] = variables

        actions = ctk.CTkFrame(tab, fg_color="transparent")
        actions.grid(row=2, column=0, sticky="ew", padx=8, pady=(4, 4))
        actions.grid_columnconfigure(2, weight=1)

        ctk.CTkButton(
            actions,
            text="Guardar catálogo",
            command=self._save_catalog,
            fg_color="#16a34a",
            hover_color="#15803d",
            width=170,
        ).grid(row=0, column=0, padx=(0, 8))

        ctk.CTkButton(
            actions,
            text="Restaurar fábrica",
            command=self._reset_catalog,
            fg_color="#dc2626",
            hover_color="#b91c1c",
            width=170,
        ).grid(row=0, column=1)

        ctk.CTkLabel(
            tab,
            text=(
                "Comandos válidos: " + ", ".join(sorted(VALID_COMMANDS)) + "\n"
                "Acciones válidas: " + ", ".join(sorted(VALID_ACTIONS)) + "\n"
                "Global válido: " + ", ".join(sorted(VALID_GLOBAL_ACTIONS))
            ),
            font=ctk.CTkFont(size=11),
            text_color="#64748b",
            wraplength=1050,
            justify="left",
        ).grid(row=3, column=0, sticky="w", padx=12, pady=(2, 10))

    def _build_help_tab(self, tab: ctk.CTkFrame) -> None:
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(0, weight=1)

        help_box = ctk.CTkTextbox(tab, wrap="word", font=ctk.CTkFont(size=13))
        help_box.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)
        help_box.insert("1.0", HELP_TEXT)
        help_box.configure(state="disabled")

    # ------------------------------------------------------------ cámara/UI
    def start_camera(self) -> None:
        if self._closing:
            return
        if self.worker is not None and self.worker.is_alive():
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
        )
        self.worker.start()
        self.paused = False
        self._last_error = None
        self.camera_button.configure(text="Pausar cámara")
        self._set_badge("Iniciando")
        self._flash("Iniciando cámara...")

    def pause_camera(self) -> None:
        if self.worker is not None:
            self.worker.stop(timeout=2.0)
            self.worker = None
        self._clear_queues(keep_frame=True)
        self.paused = True
        self.camera_button.configure(text="Reanudar cámara")
        self._set_badge("Pausado")
        self._flash("Cámara pausada. Puedes seguir editando el texto o el catálogo.")

    def toggle_camera(self) -> None:
        if self.paused or self.worker is None or not self.worker.is_alive():
            self.start_camera()
        else:
            self.pause_camera()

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

    def _poll(self) -> None:
        if self._closing:
            return

        latest_frame: Any | None = None
        while True:
            try:
                latest_frame = self.frame_queue.get_nowait()
            except queue.Empty:
                break
        if latest_frame is not None:
            self._display_frame(latest_frame)

        while True:
            try:
                status = self.status_queue.get_nowait()
            except queue.Empty:
                break
            self._apply_status(status)

        while True:
            try:
                gesture = self.gesture_queue.get_nowait()
            except queue.Empty:
                break
            self._handle_gesture(gesture)

        self.after(33, self._poll)

    def _display_frame(self, frame_rgb: Any) -> None:
        try:
            image = Image.fromarray(frame_rgb)
        except Exception as exc:
            self._flash(f"No se pudo renderizar el frame: {exc}", error=True)
            return
        ctk_image = ctk.CTkImage(
            light_image=image, dark_image=image, size=(640, 480)
        )
        self.video_label.configure(image=ctk_image, text="")
        self._current_image = ctk_image

    def _apply_status(self, status: dict[str, Any]) -> None:
        state = status.get("state", "")
        if state == STATUS_ERROR:
            self._set_badge("Error")
            self.paused = True
            self.camera_button.configure(text="Reanudar cámara")
            error = status.get("error")
            if error and error != self._last_error:
                self._last_error = error
                self._flash(error, error=True)
                messagebox.showerror("Error de cámara", error, parent=self)
        elif state == STATUS_CAPTURING:
            self._set_badge("Capturando")
            self.paused = False
            self._last_error = None
            self.camera_button.configure(text="Pausar cámara")
        elif state == STATUS_INIT:
            self._set_badge("Iniciando")

        fps = float(status.get("fps", 0.0) or 0.0)
        gesture = status.get("gesture") or NO_GESTURE
        confidence = float(status.get("confidence", 0.0) or 0.0)
        stability = float(status.get("stability", 0.0) or 0.0)

        self.fps_label.configure(text=f"FPS: {fps:.1f}")
        self.gesture_label.configure(
            text=f"Gesto: {gesture if gesture != NO_GESTURE else '—'}"
        )
        self.confidence_label.configure(
            text=f"Confianza: {confidence * 100:.0f}%" if confidence else "Confianza: —"
        )
        self.stability_bar.set(max(0.0, min(1.0, stability)))
        self.stability_label.configure(text=f"Estabilidad: {stability * 100:.0f}%")

    def _set_badge(self, state: str) -> None:
        text, color = STATE_STYLES.get(state, STATE_STYLES["Iniciando"])
        self.camera_badge.configure(text=text, fg_color=color)

    def _show_load_warnings(self) -> None:
        if self._closing:
            return
        messagebox.showwarning(
            "Configuración restaurada",
            "\n\n".join(self._warnings),
            parent=self,
        )

    # ------------------------------------------------------------- acciones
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
        self.mode_hint.configure(text=MODE_HINTS[mode])
        if mode == "global":
            self._flash(
                "Modo Global activo: los gestos enviarán teclas reales al sistema.",
                error=True,
            )
        else:
            self._flash(f"Modo {label} activo.")

    def _handle_gesture(self, gesture: str) -> None:
        if not gesture or gesture == NO_GESTURE:
            return

        mode = self.interpreter.mode
        try:
            if mode == "texto":
                text = self.interpreter.get_text(gesture)
                if text is not None:
                    self._insert_text(text)
                    self._flash(f"{gesture}: texto insertado.")
            elif mode == "comandos":
                command = self.interpreter.get_command(gesture)
                if command:
                    self._run_command(command)
                    self._flash(f"{gesture}: {command}.")
            elif mode == "acciones":
                action = self.interpreter.get_action(gesture)
                if action:
                    self._run_action(action)
                    self._flash(f"{gesture}: {action}.")
            elif mode == "global":
                token = self.interpreter.get_global(gesture)
                if token:
                    self.interpreter.execute_global_token(token)
                    self._flash(f"{gesture}: {token} enviado al sistema.")
        except (GlobalShortcutError, InterpreterError, ConfigError) as exc:
            self._flash(str(exc), error=True)
            messagebox.showerror("Gestify", str(exc), parent=self)
        except Exception as exc:
            self._flash(f"Error inesperado: {exc}", error=True)

    def _insert_text(self, text: str) -> None:
        self.textbox.insert("insert", text)
        self.textbox.see("insert")

    def _run_command(self, command: str) -> None:
        if not command or command == "NINGUNA":
            return

        tabs = ["Operacion", "Catalogo", "Ayuda"]
        current = self.tabview.get()
        if current not in tabs:
            current = tabs[0]

        if command == "SIGUIENTE_PESTANA":
            self.tabview.set(tabs[(tabs.index(current) + 1) % len(tabs)])
        elif command == "PESTANA_ANTERIOR":
            self.tabview.set(tabs[(tabs.index(current) - 1) % len(tabs)])
        elif command == "IR_OPERACION":
            self.tabview.set("Operacion")
        elif command == "IR_CATALOGO":
            self.tabview.set("Catalogo")
        elif command == "IR_AYUDA":
            self.tabview.set("Ayuda")
        elif command == "ENFOCAR_EDITOR":
            self.tabview.set("Operacion")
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

    def _get_text(self) -> str:
        return self.textbox.get("1.0", "end-1c")

    def _clear_text(self) -> None:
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
            messagebox.showerror(
                "No se pudo exportar", f"No se pudo escribir el archivo:\n{exc}", parent=self
            )
            return

        messagebox.showinfo(
            "Texto exportado",
            f"El archivo se guardó correctamente en:\n{path}",
            parent=self,
        )
        self._flash("Archivo .txt exportado en UTF-8.")

    def _flash(self, message: str, error: bool = False) -> None:
        if self._feedback_after_id is not None:
            try:
                self.after_cancel(self._feedback_after_id)
            except Exception:
                pass
        self.feedback_label.configure(
            text=message, text_color="#f87171" if error else "#4ade80"
        )
        self._feedback_after_id = self.after(2500, self._clear_feedback)

    def _clear_feedback(self) -> None:
        if self._closing:
            return
        self.feedback_label.configure(text="Listo.", text_color="#94a3b8")
        self._feedback_after_id = None

    # -------------------------------------------------------------- catálogo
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
        for gesture in self.config_data["gestures"]:
            variables = self.catalog_vars.get(gesture["nombre"])
            if not variables:
                continue
            for mode in MODES:
                variables[mode].set(
                    self._display_value(
                        mode, gesture["equivalencias"].get(mode) or ""
                    )
                )

    def _save_catalog(self) -> None:
        try:
            new_config = self._collect_catalog_config()
            validate_config(new_config)
            Interpreter(new_config).validate_config_values()
            save_config(new_config)
        except (ConfigError, InterpreterError, OSError) as exc:
            messagebox.showerror(
                "No se pudo guardar el catálogo", str(exc), parent=self
            )
            return

        self.config_data = new_config
        self.interpreter.update_config(new_config)
        self._refresh_catalog_vars()
        messagebox.showinfo(
            "Catálogo guardado",
            "Las equivalencias se guardaron correctamente en "
            "config/gestures_config.json.",
            parent=self,
        )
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
            messagebox.showerror(
                "No se pudo restaurar", f"No se pudo escribir el catálogo:\n{exc}",
                parent=self,
            )
            return

        self.config_data = config
        self.interpreter.update_config(config)
        self._refresh_catalog_vars()
        messagebox.showinfo(
            "Catálogo restaurado",
            "Se restauraron los valores de fábrica.",
            parent=self,
        )
        self._flash("Catálogo restaurado.")

    # ---------------------------------------------------------------- cierre
    def _on_close(self) -> None:
        self._closing = True
        if self.worker is not None:
            self.worker.stop(timeout=2.0)
            self.worker = None
        try:
            save_config(self.config_data)
        except Exception:
            pass
        self.destroy()


def main() -> None:
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")
    app = GestifyApp()
    app.mainloop()


if __name__ == "__main__":
    main()
