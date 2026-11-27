"""Traducción de gestos y ejecución segura del Modo Global.

El intérprete separa la lógica de negocio de la GUI: recibe el nombre de un
gesto y retorna el valor configurado para el modo activo. En el modo global,
la ejecución de atajos se encapsula en métodos que validan las teclas y
convierten cualquier excepción de ``pyautogui`` en ``GlobalShortcutError``.
"""

from __future__ import annotations

from typing import Any

try:  # pyautogui puede no estar disponible en entornos headless.
    import pyautogui
except Exception:  # pragma: no cover - depende del entorno del sistema
    pyautogui = None  # type: ignore[assignment]

MODES = ("texto", "comandos", "acciones", "global")
NO_VALUES = {"", "NINGUNA", "NONE", "NULL"}

VALID_COMMANDS = {
    "NINGUNA",
    "SIGUIENTE_PESTANA",
    "PESTANA_ANTERIOR",
    "IR_OPERACION",
    "IR_CATALOGO",
    "IR_AYUDA",
    "ENFOCAR_EDITOR",
}

VALID_ACTIONS = {
    "NINGUNA",
    "PAUSAR_CAMARA",
    "REANUDAR_CAMARA",
    "ALTERNAR_CAMARA",
    "LIMPIAR_TEXTO",
    "COPIAR_TEXTO",
    "EXPORTAR_TXT",
    "RESTAURAR_CATALOGO",
}

# Tokens del catálogo -> teclas reales de pyautogui.
GLOBAL_KEY_MAP = {
    "KEY_SPACE": "space",
    "KEY_LEFT": "left",
    "KEY_RIGHT": "right",
    "KEY_ENTER": "enter",
    "KEY_ESC": "esc",
    "VOLUME_UP": "volumeup",
    "VOLUME_DOWN": "volumedown",
    "VOLUME_MUTE": "volumemute",
}
VALID_GLOBAL_ACTIONS = set(GLOBAL_KEY_MAP) | {"NINGUNA"}

_MODIFIERS = {"ctrl", "alt", "shift", "win", "cmd", "command", "option"}

_FALLBACK_KEYS = (
    set("abcdefghijklmnopqrstuvwxyz0123456789")
    | {f"f{index}" for index in range(1, 13)}
    | {
        "space",
        "enter",
        "return",
        "esc",
        "escape",
        "left",
        "right",
        "up",
        "down",
        "tab",
        "backspace",
        "delete",
        "home",
        "end",
        "pageup",
        "pagedown",
        "insert",
        "printscreen",
        "pause",
        "capslock",
        "numlock",
        "scrolllock",
        "shift",
        "ctrl",
        "alt",
        "win",
        "command",
        "option",
        "volumeup",
        "volumedown",
        "volumemute",
        "playpause",
        "nexttrack",
        "prevtrack",
        "stop",
    }
)


def _allowed_keys() -> set[str]:
    keys = set(_FALLBACK_KEYS)
    if pyautogui is not None and hasattr(pyautogui, "KEYBOARD_KEYS"):
        try:
            keys.update(str(key).lower() for key in pyautogui.KEYBOARD_KEYS)
        except Exception:
            pass
    return keys


_ALLOWED_KEYS = _allowed_keys()


class InterpreterError(Exception):
    """Error de interpretación o de configuración de equivalencias."""


class GlobalShortcutError(InterpreterError):
    """El atajo global no es válido o no pudo enviarse al sistema operativo."""


class Interpreter:
    """Traduce gestos según el modo activo."""

    def __init__(self, config: dict[str, Any], mode: str = "texto") -> None:
        self.config = config
        self._index: dict[str, dict[str, Any]] = {}
        self.mode = "texto"
        self.update_config(config)
        self.set_mode(mode)

    def update_config(self, config: dict[str, Any]) -> None:
        self.config = config
        self._index = {
            gesture["nombre"]: gesture
            for gesture in config.get("gestures", [])
            if isinstance(gesture, dict) and "nombre" in gesture
        }

    def set_mode(self, mode: str) -> None:
        normalized = (mode or "").lower()
        if normalized not in MODES:
            raise InterpreterError(
                f"Modo inválido: '{mode}'. Modos válidos: {', '.join(MODES)}."
            )
        self.mode = normalized

    def _raw_value(self, gesture_name: str, mode: str) -> str | None:
        gesture = self._index.get(gesture_name)
        if not gesture or not gesture.get("activo", True):
            return None
        value = gesture.get("equivalencias", {}).get(mode)
        return value if isinstance(value, str) else None

    def _action_value(self, gesture_name: str, mode: str) -> str | None:
        value = self._raw_value(gesture_name, mode)
        if value is None:
            return None
        stripped = value.strip()
        if stripped.upper() in NO_VALUES:
            return None
        return stripped

    def get_text(self, gesture_name: str) -> str | None:
        """Retorna el texto tal cual, preservando espacios y saltos de línea."""

        value = self._raw_value(gesture_name, "texto")
        if value is None or value == "":
            return None
        return value

    def get_command(self, gesture_name: str) -> str | None:
        return self._action_value(gesture_name, "comandos")

    def get_action(self, gesture_name: str) -> str | None:
        return self._action_value(gesture_name, "acciones")

    def get_global(self, gesture_name: str) -> str | None:
        return self._action_value(gesture_name, "global")

    def validate_config_values(self) -> None:
        """Valida comandos, acciones y tokens globales del catálogo."""

        for gesture in self.config.get("gestures", []):
            name = gesture.get("nombre", "<sin nombre>")
            command = self.get_command(name)
            action = self.get_action(name)
            global_value = self.get_global(name)

            if command is not None and command not in VALID_COMMANDS:
                raise InterpreterError(
                    f"Comando desconocido en '{name}': {command}. "
                    f"Válidos: {', '.join(sorted(VALID_COMMANDS))}."
                )
            if action is not None and action not in VALID_ACTIONS:
                raise InterpreterError(
                    f"Acción desconocida en '{name}': {action}. "
                    f"Válidas: {', '.join(sorted(VALID_ACTIONS))}."
                )
            if global_value is not None and not self.validate_shortcut(global_value):
                raise InterpreterError(
                    f"Atajo global desconocido en '{name}': {global_value}. "
                    f"Válidos: {', '.join(sorted(VALID_GLOBAL_ACTIONS))}."
                )

    def execute_global(self, gesture_name: str) -> bool:
        """Ejecuta el atajo global del gesto. Retorna True si se ejecutó."""

        token = self.get_global(gesture_name)
        if token is None:
            return False
        self.execute_global_token(token)
        return True

    def execute_global_token(self, token: str) -> None:
        """Traduce un token del catálogo o un atajo y lo envía al SO."""

        shortcut = (token or "").strip()
        if not shortcut:
            raise GlobalShortcutError("El atajo global está vacío.")

        mapped = GLOBAL_KEY_MAP.get(shortcut.upper())
        if mapped is not None:
            self._press(mapped)
            return

        if "+" in shortcut:
            parts = [part.strip().lower() for part in shortcut.split("+") if part.strip()]
            if len(parts) < 2:
                raise GlobalShortcutError(f"Atajo inválido: {shortcut!r}.")
            *modifiers, key = parts
            if not all(modifier in _MODIFIERS for modifier in modifiers):
                raise GlobalShortcutError(
                    f"Modificadores no permitidos en {shortcut!r}."
                )
            if key not in _ALLOWED_KEYS:
                raise GlobalShortcutError(f"Tecla no permitida en {shortcut!r}.")
            self._hotkey(*modifiers, key)
            return

        key = shortcut.lower()
        if key in _ALLOWED_KEYS:
            self._press(key)
            return

        raise GlobalShortcutError(
            f"Atajo global no reconocido: {shortcut!r}. "
            f"Use uno de {', '.join(sorted(VALID_GLOBAL_ACTIONS))}."
        )

    @staticmethod
    def validate_shortcut(shortcut: str) -> bool:
        """Valida un atajo sin ejecutarlo."""

        value = (shortcut or "").strip()
        if not value:
            return False
        if value.upper() in GLOBAL_KEY_MAP:
            return True
        if "+" in value:
            parts = [part.strip().lower() for part in value.split("+") if part.strip()]
            if len(parts) < 2:
                return False
            *modifiers, key = parts
            return all(modifier in _MODIFIERS for modifier in modifiers) and (
                key in _ALLOWED_KEYS
            )
        return value.lower() in _ALLOWED_KEYS

    @staticmethod
    def _ensure_pyautogui() -> Any:
        if pyautogui is None:
            raise GlobalShortcutError(
                "pyautogui no está instalado o no está disponible en este sistema."
            )
        return pyautogui

    def _press(self, key: str) -> None:
        gui = self._ensure_pyautogui()
        try:
            gui.press(key)
        except Exception as exc:  # pragma: no cover - depende del SO
            raise GlobalShortcutError(
                f"No se pudo enviar la tecla '{key}' al sistema operativo: {exc}"
            ) from exc

    def _hotkey(self, *keys: str) -> None:
        gui = self._ensure_pyautogui()
        try:
            gui.hotkey(*keys)
        except Exception as exc:  # pragma: no cover - depende del SO
            raise GlobalShortcutError(
                f"No se pudo enviar el atajo {'+'.join(keys)}: {exc}"
            ) from exc
