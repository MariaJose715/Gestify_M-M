"""Pruebas de persistencia, validación y exportación de Gestify."""

from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path

import pytest

from src.storage import (
    ConfigError,
    default_config,
    export_text,
    load_config,
    save_config,
    validate_config,
)


def _valid_config() -> dict:
    return default_config()


def test_default_config_is_a_deep_copy() -> None:
    first = default_config()
    first["gestures"][0]["nombre"] = "Modificado"
    second = default_config()
    assert second["gestures"][0]["nombre"] == "Mano Abierta"
    assert len(second["gestures"]) == 8


def test_load_creates_default_when_missing(tmp_path: Path) -> None:
    path = tmp_path / "gestures_config.json"
    warnings: list[str] = []

    config = load_config(path, warnings=warnings)

    assert path.exists()
    assert len(config["gestures"]) == 8
    assert {gesture["nombre"] for gesture in config["gestures"]} == {
        "Mano Abierta",
        "Puno Cerrado",
        "Indice Arriba",
        "Victoria",
        "OK",
        "Pulgar Arriba",
        "Pulgar Abajo",
        "Pellizco",
    }
    assert warnings and "valores de fábrica" in warnings[0]


def test_roundtrip_preserves_utf8_and_modes(tmp_path: Path) -> None:
    path = tmp_path / "gestures_config.json"
    config = _valid_config()
    config["gestures"][0]["equivalencias"]["texto"] = "mañana, ¿cómo estás?"
    config["gestures"][1]["equivalencias"]["global"] = "VOLUME_MUTE"
    config["gestures"][7]["equivalencias"]["global"] = "KEY_ENTER"

    save_config(config, path)
    loaded = load_config(path)

    assert loaded["gestures"][0]["equivalencias"]["texto"] == "mañana, ¿cómo estás?"
    assert loaded["gestures"][1]["equivalencias"]["global"] == "VOLUME_MUTE"
    assert loaded["gestures"][7]["equivalencias"]["global"] == "KEY_ENTER"
    assert "mañana" in path.read_text(encoding="utf-8")


def test_corrupt_json_recovers_with_backup(tmp_path: Path) -> None:
    path = tmp_path / "gestures_config.json"
    path.write_text("{ esto no es json", encoding="utf-8")
    warnings: list[str] = []

    config = load_config(path, warnings=warnings)

    assert len(config["gestures"]) == 8
    assert (tmp_path / "gestures_config.json.bak").exists()
    assert warnings and "inválida" in warnings[0]
    json.loads(path.read_text(encoding="utf-8"))


def test_invalid_schema_recovers_with_backup(tmp_path: Path) -> None:
    path = tmp_path / "gestures_config.json"
    broken = _valid_config()
    del broken["gestures"][0]["equivalencias"]["global"]
    path.write_text(json.dumps(broken, ensure_ascii=False), encoding="utf-8")
    warnings: list[str] = []

    config = load_config(path, warnings=warnings)

    assert len(config["gestures"]) == 8
    assert (tmp_path / "gestures_config.json.bak").exists()
    assert warnings


def test_duplicate_actions_are_rejected() -> None:
    config = _valid_config()
    config["gestures"][1]["equivalencias"]["acciones"] = "PAUSAR_CAMARA"

    with pytest.raises(ConfigError, match="duplicado|asignado"):
        validate_config(config)


def test_duplicate_global_keys_are_rejected() -> None:
    config = _valid_config()
    config["gestures"][2]["equivalencias"]["global"] = "KEY_SPACE"

    with pytest.raises(ConfigError, match="duplicado|asignado"):
        validate_config(config)


def test_duplicate_commands_are_rejected() -> None:
    config = _valid_config()
    config["gestures"][2]["equivalencias"]["comandos"] = "SIGUIENTE_PESTANA"

    with pytest.raises(ConfigError, match="duplicado|asignado"):
        validate_config(config)


def test_ninguna_can_repeat_without_error() -> None:
    config = _valid_config()
    for gesture in config["gestures"]:
        gesture["equivalencias"]["acciones"] = "NINGUNA"
        gesture["equivalencias"]["comandos"] = "NINGUNA"
    validate_config(config)


def test_invalid_threshold_is_rejected() -> None:
    config = _valid_config()
    config["system_config"]["confidence_threshold"] = 1.5

    with pytest.raises(ConfigError, match="confidence_threshold"):
        validate_config(config)


def test_missing_canonical_gesture_is_rejected() -> None:
    config = _valid_config()
    config["gestures"][0]["nombre"] = "Otro gesto"

    with pytest.raises(ConfigError, match="canónicos"):
        validate_config(config)


def test_save_does_not_leave_temporary_files(tmp_path: Path) -> None:
    path = tmp_path / "gestures_config.json"
    save_config(_valid_config(), path)

    assert path.exists()
    assert not list(tmp_path.glob("*.tmp"))


def test_failed_atomic_replace_keeps_previous_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = tmp_path / "gestures_config.json"
    original = _valid_config()
    save_config(original, path)
    original_bytes = path.read_bytes()

    modified = deepcopy(original)
    modified["gestures"][0]["equivalencias"]["texto"] = "cambio"

    def fail_replace(src, dst):  # noqa: ARG001
        raise OSError("fallo simulado de disco")

    monkeypatch.setattr("src.storage.os.replace", fail_replace)

    with pytest.raises(OSError, match="fallo simulado"):
        save_config(modified, path)

    assert path.read_bytes() == original_bytes
    assert not list(tmp_path.glob("*.tmp"))


def test_export_text_utf8(tmp_path: Path) -> None:
    path = tmp_path / "salida.txt"
    text = "Hola mundo.\nAñadimos tildes: á, é, í, ó, ú, ñ, ¿¡!\n"

    export_text(text, path)

    assert path.read_text(encoding="utf-8") == text
    assert "ñ" in path.read_text(encoding="utf-8")
