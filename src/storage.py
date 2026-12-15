"""Persistencia local de Gestify.

Este módulo concentra la lectura/escritura del catálogo de gestos, la
validación del esquema y la exportación de texto a archivos UTF-8. No depende
de la GUI ni de OpenCV, por lo que puede probarse de forma aislada.
"""

from __future__ import annotations

import json
import os
import shutil
import tempfile
from copy import deepcopy
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG_PATH = BASE_DIR / "config" / "gestures_config.json"

MODES = ("texto", "comandos", "acciones", "global")
GESTURE_NAMES = (
    "Mano Abierta",
    "Puno Cerrado",
    "Indice Arriba",
    "Victoria",
    "OK",
    "Pulgar Arriba",
    "Pulgar Abajo",
    "Pellizco",
)
NO_ACTION_VALUES = {"", "NINGUNA", "NONE", "NULL"}


class ConfigError(ValueError):
    """Error de validación de la configuración de Gestify."""


_DEFAULT_CONFIG: dict[str, Any] = {
    "version": 1,
    "system_config": {
        "confidence_threshold": 0.80,
        "debounce_ms": 1000,
        "stability_frames": 3,
        "camera_index": 0,
        "resolution": {"width": 640, "height": 480},
        "target_fps": 15,
    },
    "gestures": [
        {
            "id": "GEST_001",
            "nombre": "Mano Abierta",
            "descripcion": "Todos los dedos extendidos y separados",
            "activo": True,
            "equivalencias": {
                "texto": " ",
                "comandos": "SIGUIENTE_PESTANA",
                "acciones": "PAUSAR_CAMARA",
                "global": "KEY_SPACE",
            },
        },
        {
            "id": "GEST_002",
            "nombre": "Puno Cerrado",
            "descripcion": "Todos los dedos flexionados hacia la palma",
            "activo": True,
            "equivalencias": {
                "texto": "\n",
                "comandos": "PESTANA_ANTERIOR",
                "acciones": "ALTERNAR_CAMARA",
                "global": "KEY_ENTER",
            },
        },
        {
            "id": "GEST_003",
            "nombre": "Indice Arriba",
            "descripcion": "Solo el dedo indice extendido hacia arriba",
            "activo": True,
            "equivalencias": {
                "texto": "Hola",
                "comandos": "IR_OPERACION",
                "acciones": "NINGUNA",
                "global": "KEY_LEFT",
            },
        },
        {
            "id": "GEST_004",
            "nombre": "Victoria",
            "descripcion": "Indice y medio extendidos y separados",
            "activo": True,
            "equivalencias": {
                "texto": "mundo",
                "comandos": "IR_CATALOGO",
                "acciones": "NINGUNA",
                "global": "KEY_RIGHT",
            },
        },
        {
            "id": "GEST_005",
            "nombre": "OK",
            "descripcion": "Pulgar e indice formando un circulo, resto extendido",
            "activo": True,
            "equivalencias": {
                "texto": ".",
                "comandos": "IR_AYUDA",
                "acciones": "COPIAR_TEXTO",
                "global": "KEY_ESC",
            },
        },
        {
            "id": "GEST_006",
            "nombre": "Pulgar Arriba",
            "descripcion": "Puno con el pulgar extendido hacia arriba",
            "activo": True,
            "equivalencias": {
                "texto": "Gestify",
                "comandos": "ENFOCAR_EDITOR",
                "acciones": "NINGUNA",
                "global": "VOLUME_UP",
            },
        },
        {
            "id": "GEST_007",
            "nombre": "Pulgar Abajo",
            "descripcion": "Puno con el pulgar extendido hacia abajo",
            "activo": True,
            "equivalencias": {
                "texto": "!",
                "comandos": "NINGUNA",
                "acciones": "LIMPIAR_TEXTO",
                "global": "VOLUME_DOWN",
            },
        },
        {
            "id": "GEST_008",
            "nombre": "Pellizco",
            "descripcion": "Pulgar e indice juntos, resto de dedos flexionados",
            "activo": True,
            "equivalencias": {
                "texto": ",",
                "comandos": "NINGUNA",
                "acciones": "EXPORTAR_TXT",
                "global": "VOLUME_MUTE",
            },
        },
    ],
}


def default_config() -> dict[str, Any]:
    """Retorna una copia profunda de la configuración de fábrica."""

    return deepcopy(_DEFAULT_CONFIG)


def _append_warning(warnings: list[str] | None, message: str) -> None:
    if warnings is not None:
        warnings.append(message)


def _resolve_path(path: str | os.PathLike[str] | None) -> Path:
    return Path(path) if path is not None else DEFAULT_CONFIG_PATH


def load_config(
    path: str | os.PathLike[str] | None = None,
    warnings: list[str] | None = None,
) -> dict[str, Any]:
    """Carga y valida el catálogo JSON.

    Si el archivo no existe, está corrupto o no cumple el esquema, se crea una
    copia de respaldo (``*.bak``) cuando sea posible y se restauran los valores
    de fábrica. Los detalles se agregan a ``warnings`` si se proporciona una
    lista.
    """

    config_path = _resolve_path(path)

    if not config_path.exists():
        config = default_config()
        save_config(config, config_path)
        _append_warning(
            warnings,
            f"No existía {config_path.name}; se creó con los valores de fábrica.",
        )
        return config

    try:
        with config_path.open("r", encoding="utf-8") as file:
            config = json.load(file)
        validate_config(config)
        return config
    except (OSError, json.JSONDecodeError, ConfigError, TypeError, ValueError) as exc:
        backup_path = config_path.with_name(config_path.name + ".bak")
        try:
            shutil.copy2(config_path, backup_path)
        except OSError:
            backup_path = None  # type: ignore[assignment]

        config = default_config()
        save_config(config, config_path)
        detail = f" Se guardó una copia en {backup_path.name}." if backup_path else ""
        _append_warning(
            warnings,
            f"La configuración era inválida ({exc}). Se restauraron los valores "
            f"de fábrica.{detail}",
        )
        return config


def write_json_atomic(data: Any, path: str | os.PathLike[str]) -> Path:
    """Escribe ``data`` como JSON UTF-8 sin dejar nunca un archivo a medias.

    Se escribe primero en un archivo temporal del mismo directorio y después
    se reemplaza el destino con ``os.replace`` (operación atómica).
    """

    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="\n",
            dir=target.parent,
            prefix=target.name + ".",
            suffix=".tmp",
            delete=False,
        ) as tmp_file:
            tmp_path = Path(tmp_file.name)
            json.dump(data, tmp_file, ensure_ascii=False, indent=2)
            tmp_file.write("\n")
            tmp_file.flush()
            os.fsync(tmp_file.fileno())

        os.replace(tmp_path, target)
        return target
    except Exception:
        if tmp_path is not None:
            try:
                tmp_path.unlink(missing_ok=True)
            except OSError:
                pass
        raise


def save_config(
    config: dict[str, Any],
    path: str | os.PathLike[str] | None = None,
) -> Path:
    """Valida y guarda el catálogo de forma atómica.

    Se escribe primero en un archivo temporal dentro del mismo directorio y
    después se reemplaza el destino con ``os.replace``. Así nunca queda un JSON
    parcialmente escrito.
    """

    validate_config(config)
    config_path = _resolve_path(path)
    config_path.parent.mkdir(parents=True, exist_ok=True)

    write_json_atomic(config, config_path)
    return config_path


def restore_defaults(path: str | os.PathLike[str] | None = None) -> dict[str, Any]:
    """Restaura el catálogo de fábrica y lo persiste."""

    config = default_config()
    save_config(config, path)
    return config


def export_text(text: str, path: str | os.PathLike[str]) -> Path:
    """Exporta ``text`` a un archivo de texto plano codificado en UTF-8."""

    export_path = Path(path)
    export_path.parent.mkdir(parents=True, exist_ok=True)
    with export_path.open("w", encoding="utf-8", newline="\n") as file:
        file.write(text)
    return export_path


def _is_positive_int(value: Any, *, allow_zero: bool = False) -> bool:
    if isinstance(value, bool) or not isinstance(value, int):
        return False
    return value >= 0 if allow_zero else value > 0


def validate_config(config: dict[str, Any]) -> None:
    """Valida la estructura mínima del catálogo.

    Lanza :class:`ConfigError` con un mensaje descriptivo ante el primer
    problema encontrado.
    """

    if not isinstance(config, dict):
        raise ConfigError("La configuración debe ser un objeto JSON.")

    if "version" in config and not isinstance(config["version"], int):
        raise ConfigError("La versión de la configuración debe ser un entero.")

    system = config.get("system_config")
    if not isinstance(system, dict):
        raise ConfigError("Falta el objeto 'system_config'.")

    threshold = system.get("confidence_threshold")
    if (
        isinstance(threshold, bool)
        or not isinstance(threshold, (int, float))
        or not 0 < float(threshold) <= 1
    ):
        raise ConfigError("'confidence_threshold' debe estar entre 0 y 1.")

    if not _is_positive_int(system.get("debounce_ms"), allow_zero=True):
        raise ConfigError("'debounce_ms' debe ser un entero mayor o igual a 0.")

    if not _is_positive_int(system.get("stability_frames")):
        raise ConfigError("'stability_frames' debe ser un entero mayor que 0.")

    if not _is_positive_int(system.get("camera_index"), allow_zero=True):
        raise ConfigError("'camera_index' debe ser un entero mayor o igual a 0.")

    if not _is_positive_int(system.get("target_fps")):
        raise ConfigError("'target_fps' debe ser un entero mayor que 0.")

    resolution = system.get("resolution")
    if not isinstance(resolution, dict):
        raise ConfigError("Falta el objeto 'resolution'.")
    if not _is_positive_int(resolution.get("width")):
        raise ConfigError("La resolución debe tener un ancho positivo.")
    if not _is_positive_int(resolution.get("height")):
        raise ConfigError("La resolución debe tener un alto positivo.")

    gestures = config.get("gestures")
    if not isinstance(gestures, list):
        raise ConfigError("'gestures' debe ser una lista.")
    if len(gestures) != len(GESTURE_NAMES):
        raise ConfigError(
            f"El catálogo debe contener exactamente {len(GESTURE_NAMES)} gestos."
        )

    names: list[str] = []
    ids: list[str] = []
    for index, gesture in enumerate(gestures):
        if not isinstance(gesture, dict):
            raise ConfigError(f"El gesto #{index + 1} debe ser un objeto JSON.")

        gesture_id = gesture.get("id")
        if not isinstance(gesture_id, str) or not gesture_id.strip():
            raise ConfigError(f"El gesto #{index + 1} no tiene un 'id' válido.")
        ids.append(gesture_id.strip())

        name = gesture.get("nombre")
        if not isinstance(name, str) or not name.strip():
            raise ConfigError(f"El gesto #{index + 1} no tiene un 'nombre' válido.")
        names.append(name.strip())

        if not isinstance(gesture.get("activo"), bool):
            raise ConfigError(f"El gesto '{name}' debe tener 'activo' booleano.")

        if "descripcion" in gesture and not isinstance(gesture["descripcion"], str):
            raise ConfigError(f"La descripción de '{name}' debe ser texto.")

        equivalences = gesture.get("equivalencias")
        if not isinstance(equivalences, dict):
            raise ConfigError(f"El gesto '{name}' no tiene 'equivalencias'.")

        for mode in MODES:
            if mode not in equivalences:
                raise ConfigError(f"El gesto '{name}' no tiene la equivalencia '{mode}'.")
            value = equivalences[mode]
            if value is not None and not isinstance(value, str):
                raise ConfigError(
                    f"La equivalencia '{mode}' de '{name}' debe ser texto o null."
                )

    if len(set(ids)) != len(ids):
        raise ConfigError("Los identificadores de los gestos no pueden repetirse.")

    missing = set(GESTURE_NAMES) - set(names)
    extra = set(names) - set(GESTURE_NAMES)
    if missing or extra:
        raise ConfigError(
            "El catálogo debe conservar los 8 gestos canónicos. "
            f"Faltan: {sorted(missing)}; sobran: {sorted(extra)}."
        )

    # REQ-F-026: no se permiten comandos, acciones ni atajos globales duplicados.
    for mode in ("comandos", "acciones", "global"):
        seen: dict[str, str] = {}
        for gesture in gestures:
            raw_value = gesture["equivalencias"].get(mode)
            value = (raw_value or "").strip()
            if not value or value.casefold() in {v.casefold() for v in NO_ACTION_VALUES}:
                continue
            key = value.casefold()
            if key in seen:
                raise ConfigError(
                    f"El valor '{value}' del modo '{mode}' está asignado a "
                    f"'{seen[key]}' y a '{gesture['nombre']}'."
                )
            seen[key] = gesture["nombre"]
