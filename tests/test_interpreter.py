"""Pruebas del intérprete y del Modo Global.

``pyautogui`` se reemplaza con un mock para no enviar teclas reales al sistema
operativo durante la ejecución de las pruebas.
"""

from __future__ import annotations

from copy import deepcopy
from unittest.mock import MagicMock, patch

import pytest

from src.interpreter import (
    GLOBAL_KEY_MAP,
    VALID_GLOBAL_ACTIONS,
    GlobalShortcutError,
    Interpreter,
    InterpreterError,
)
from src.storage import default_config


def _config() -> dict:
    return default_config()


def test_text_mode_preserves_spaces_and_newlines() -> None:
    interpreter = Interpreter(_config())

    assert interpreter.get_text("Mano Abierta") == " "
    assert interpreter.get_text("Puno Cerrado") == "\n"
    assert interpreter.get_text("Indice Arriba") == "Hola"


def test_commands_and_actions_are_returned() -> None:
    interpreter = Interpreter(_config())

    assert interpreter.get_command("Mano Abierta") == "SIGUIENTE_PESTANA"
    assert interpreter.get_command("Puno Cerrado") == "PESTANA_ANTERIOR"
    assert interpreter.get_action("Mano Abierta") == "PAUSAR_CAMARA"
    assert interpreter.get_action("Puno Cerrado") == "ALTERNAR_CAMARA"
    assert interpreter.get_command("Pulgar Abajo") is None


def test_global_values_are_returned() -> None:
    interpreter = Interpreter(_config())

    assert interpreter.get_global("Mano Abierta") == "KEY_SPACE"
    assert interpreter.get_global("Pulgar Arriba") == "VOLUME_UP"
    assert interpreter.get_global("Pulgar Abajo") == "VOLUME_DOWN"
    assert interpreter.get_global("Pellizco") == "VOLUME_MUTE"


def test_unknown_or_inactive_gesture_returns_none() -> None:
    config = _config()
    config["gestures"][0]["activo"] = False
    interpreter = Interpreter(config)

    assert interpreter.get_text("Mano Abierta") is None
    assert interpreter.get_command("No existe") is None
    assert interpreter.get_global("No existe") is None


def test_set_mode_validates_values() -> None:
    interpreter = Interpreter(_config())

    for mode in ("texto", "comandos", "acciones", "global"):
        interpreter.set_mode(mode)
        assert interpreter.mode == mode

    with pytest.raises(InterpreterError, match="Modo inválido"):
        interpreter.set_mode("otro")


def test_validate_config_values_accepts_default_catalog() -> None:
    Interpreter(_config()).validate_config_values()


def test_invalid_command_is_rejected() -> None:
    config = _config()
    config["gestures"][0]["equivalencias"]["comandos"] = "COMANDO_INEXISTENTE"

    with pytest.raises(InterpreterError, match="Comando desconocido"):
        Interpreter(config).validate_config_values()


def test_invalid_action_is_rejected() -> None:
    config = _config()
    config["gestures"][0]["equivalencias"]["acciones"] = "ACCION_INEXISTENTE"

    with pytest.raises(InterpreterError, match="Acción desconocida"):
        Interpreter(config).validate_config_values()


def test_invalid_global_token_is_rejected() -> None:
    config = _config()
    config["gestures"][0]["equivalencias"]["global"] = "KEY_INEXISTENTE"

    with pytest.raises(InterpreterError, match="Atajo global desconocido"):
        Interpreter(config).validate_config_values()


@patch("src.interpreter.pyautogui")
def test_global_mode_presses_space(gui: MagicMock) -> None:
    interpreter = Interpreter(_config())

    assert interpreter.execute_global("Mano Abierta") is True
    gui.press.assert_called_once_with("space")


@patch("src.interpreter.pyautogui")
def test_global_mode_supports_media_keys(gui: MagicMock) -> None:
    interpreter = Interpreter(_config())

    assert interpreter.execute_global("Pulgar Arriba") is True
    gui.press.assert_called_with("volumeup")

    assert interpreter.execute_global("Pulgar Abajo") is True
    gui.press.assert_called_with("volumedown")

    assert interpreter.execute_global("Pellizco") is True
    gui.press.assert_called_with("volumemute")


@patch("src.interpreter.pyautogui")
def test_global_mode_returns_false_for_ninguna(gui: MagicMock) -> None:
    config = _config()
    config["gestures"][0]["equivalencias"]["global"] = "NINGUNA"
    interpreter = Interpreter(config)

    assert interpreter.execute_global("Mano Abierta") is False
    gui.press.assert_not_called()


@patch("src.interpreter.pyautogui")
def test_invalid_global_does_not_press(gui: MagicMock) -> None:
    config = _config()
    config["gestures"][0]["equivalencias"]["global"] = "NOT_A_KEY"
    interpreter = Interpreter(config)

    with pytest.raises(GlobalShortcutError):
        interpreter.execute_global("Mano Abierta")
    gui.press.assert_not_called()


@patch("src.interpreter.pyautogui")
def test_pyautogui_exception_is_wrapped(gui: MagicMock) -> None:
    gui.press.side_effect = OSError("fallo del sistema")
    interpreter = Interpreter(_config())

    with pytest.raises(GlobalShortcutError, match="No se pudo enviar"):
        interpreter.execute_global("Mano Abierta")


@patch("src.interpreter.pyautogui")
def test_hotkey_combination_is_supported(gui: MagicMock) -> None:
    config = _config()
    config["gestures"][0]["equivalencias"]["global"] = "ctrl+s"
    interpreter = Interpreter(config)

    assert interpreter.validate_shortcut("ctrl+s") is True
    assert interpreter.execute_global("Mano Abierta") is True
    gui.hotkey.assert_called_once_with("ctrl", "s")


def test_validate_shortcut_rejects_unknown_values() -> None:
    assert Interpreter.validate_shortcut("KEY_SPACE") is True
    assert Interpreter.validate_shortcut("VOLUME_MUTE") is True
    assert Interpreter.validate_shortcut("ctrl+s") is True
    assert Interpreter.validate_shortcut("tecla_inventada") is False
    assert Interpreter.validate_shortcut("") is False
    assert Interpreter.validate_shortcut("ctrl+") is False


def test_catalog_global_tokens_are_valid() -> None:
    config = _config()
    tokens = {
        gesture["equivalencias"]["global"]
        for gesture in config["gestures"]
        if gesture["equivalencias"]["global"]
    }

    assert tokens == set(GLOBAL_KEY_MAP)
    assert tokens <= VALID_GLOBAL_ACTIONS


def test_config_update_reindexes_gestures() -> None:
    interpreter = Interpreter(_config())
    config = deepcopy(_config())
    config["gestures"][0]["equivalencias"]["texto"] = "nuevo"

    interpreter.update_config(config)

    assert interpreter.get_text("Mano Abierta") == "nuevo"
