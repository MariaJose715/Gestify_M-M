"""Vocabularios: conjuntos de palabras por gesto para el modo Texto.

Un vocabulario asigna un texto a cada uno de los 8 gestos. El usuario puede
tener varios (por ejemplo «Saludos» o «Necesidades básicas») y cambiar entre
ellos según lo que quiera escribir. El vocabulario especial ``CATALOG_NAME``
usa la columna Texto del catálogo de gestos y no se edita aquí.

Los vocabularios se guardan en ``config/vocabularios.json``:

    {
      "version": 1,
      "activo": "Saludos",
      "vocabularios": {
        "Saludos": {"Mano Abierta": "Hola ", "Victoria": "gracias ", ...}
      }
    }
"""

from __future__ import annotations

import json
import os
from copy import deepcopy
from pathlib import Path
from typing import Iterable

from src.storage import BASE_DIR, write_json_atomic

DEFAULT_VOCABULARY_PATH = BASE_DIR / "config" / "vocabularios.json"
CATALOG_NAME = "Catálogo"
MAX_NAME_LENGTH = 40
MAX_TEXT_LENGTH = 200

DEFAULT_VOCABULARIES: dict[str, dict[str, str]] = {
    "Saludos": {
        "Mano Abierta": "Hola ",
        "Puno Cerrado": "\n",
        "Indice Arriba": "buenos días ",
        "Victoria": "gracias ",
        "OK": "de acuerdo ",
        "Pulgar Arriba": "¿cómo estás? ",
        "Pulgar Abajo": "hasta luego ",
        "Pellizco": ". ",
    },
    "Necesidades básicas": {
        "Mano Abierta": "Necesito ayuda. ",
        "Puno Cerrado": "Me duele. ",
        "Indice Arriba": "Tengo sed. ",
        "Victoria": "Tengo hambre. ",
        "OK": "Estoy bien. ",
        "Pulgar Arriba": "Sí. ",
        "Pulgar Abajo": "No. ",
        "Pellizco": "Necesito ir al baño. ",
    },
}


class VocabularyError(ValueError):
    """Nombre o contenido de vocabulario inválido."""


def to_display(value: str) -> str:
    """Muestra espacios y saltos de línea de forma editable en una sola línea."""

    if value == " ":
        return "␠"
    return value.replace("\n", "\\n").replace("\t", "\\t")


def from_display(value: str) -> str:
    """Operación inversa de :func:`to_display`."""

    return value.replace("\\n", "\n").replace("\\t", "\t").replace("␠", " ")


class VocabularyStore:
    """Administra los vocabularios y cuál está activo."""

    def __init__(self, gestures: Iterable[str],
                 path: str | os.PathLike[str] | None = None) -> None:
        self.gestures = list(gestures)
        self.path = Path(path) if path is not None else DEFAULT_VOCABULARY_PATH
        self._vocabularies: dict[str, dict[str, str]] = {}
        self._active = CATALOG_NAME
        self.reset_to_defaults()

    # ---------------------------------------------------------- consulta
    @property
    def active(self) -> str:
        return self._active

    @property
    def uses_catalog(self) -> bool:
        return self._active == CATALOG_NAME

    def names(self) -> list[str]:
        """Nombres disponibles; el catálogo siempre va primero."""

        return [CATALOG_NAME, *self._vocabularies]

    def get(self, name: str) -> dict[str, str]:
        if name not in self._vocabularies:
            raise VocabularyError(f"No existe el vocabulario «{name}».")
        return dict(self._vocabularies[name])

    def text_for(self, gesture: str) -> str | None:
        """Texto del gesto en el vocabulario activo; None si no escribe nada."""

        if self.uses_catalog:
            return None
        value = self._vocabularies[self._active].get(gesture, "")
        return value or None

    # ------------------------------------------------------- validación
    def validate_name(self, name: str, *, current: str | None = None) -> str:
        clean = (name or "").strip()
        if not clean:
            raise VocabularyError("El nombre no puede estar vacío.")
        if len(clean) > MAX_NAME_LENGTH:
            raise VocabularyError(f"El nombre admite máximo {MAX_NAME_LENGTH} caracteres.")
        taken = {n.casefold() for n in self.names() if n != current}
        if clean.casefold() in taken:
            raise VocabularyError(f"Ya existe un vocabulario llamado «{clean}».")
        return clean

    def _clean_mapping(self, mapping: dict[str, str]) -> dict[str, str]:
        unknown = set(mapping) - set(self.gestures)
        if unknown:
            raise VocabularyError(f"Gestos desconocidos: {', '.join(sorted(unknown))}.")
        clean: dict[str, str] = {}
        for gesture in self.gestures:
            value = mapping.get(gesture, "")
            if not isinstance(value, str):
                raise VocabularyError(f"El texto de «{gesture}» debe ser una cadena.")
            if len(value) > MAX_TEXT_LENGTH:
                raise VocabularyError(
                    f"El texto de «{gesture}» supera {MAX_TEXT_LENGTH} caracteres.")
            clean[gesture] = value
        return clean

    # ------------------------------------------------------ modificación
    def create(self, name: str, base: dict[str, str] | None = None) -> str:
        clean = self.validate_name(name)
        self._vocabularies[clean] = self._clean_mapping(base or {})
        return clean

    def update(self, name: str, mapping: dict[str, str]) -> None:
        if name == CATALOG_NAME:
            raise VocabularyError("El vocabulario del catálogo se edita en la página Catálogo.")
        if name not in self._vocabularies:
            raise VocabularyError(f"No existe el vocabulario «{name}».")
        self._vocabularies[name] = self._clean_mapping(mapping)

    def rename(self, old: str, new: str) -> str:
        if old == CATALOG_NAME:
            raise VocabularyError("El vocabulario del catálogo no se puede renombrar.")
        if old not in self._vocabularies:
            raise VocabularyError(f"No existe el vocabulario «{old}».")
        clean = self.validate_name(new, current=old)
        self._vocabularies = {
            (clean if key == old else key): value for key, value in self._vocabularies.items()
        }
        if self._active == old:
            self._active = clean
        return clean

    def delete(self, name: str) -> None:
        if name == CATALOG_NAME:
            raise VocabularyError("El vocabulario del catálogo no se puede eliminar.")
        if name not in self._vocabularies:
            raise VocabularyError(f"No existe el vocabulario «{name}».")
        del self._vocabularies[name]
        if self._active == name:
            self._active = CATALOG_NAME

    def set_active(self, name: str) -> None:
        if name != CATALOG_NAME and name not in self._vocabularies:
            raise VocabularyError(f"No existe el vocabulario «{name}».")
        self._active = name

    def reset_to_defaults(self) -> None:
        self._vocabularies = {
            name: self._clean_mapping({g: t for g, t in words.items() if g in self.gestures})
            for name, words in DEFAULT_VOCABULARIES.items()
        }
        self._active = CATALOG_NAME

    # ------------------------------------------------------ persistencia
    def to_dict(self) -> dict:
        return {"version": 1, "activo": self._active,
                "vocabularios": deepcopy(self._vocabularies)}

    def save(self) -> Path:
        return write_json_atomic(self.to_dict(), self.path)

    def load(self, warnings: list[str] | None = None) -> None:
        """Carga el archivo; si falta usa los ejemplos y si está dañado lo respalda."""

        if not self.path.exists():
            self.reset_to_defaults()
            return
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            vocabularies = data["vocabularios"]
            if not isinstance(vocabularies, dict):
                raise VocabularyError("'vocabularios' debe ser un objeto.")
            loaded: dict[str, dict[str, str]] = {}
            for name, mapping in vocabularies.items():
                if not isinstance(mapping, dict):
                    raise VocabularyError(f"El vocabulario «{name}» no es válido.")
                self._vocabularies = loaded
                clean_name = self.validate_name(name)
                loaded[clean_name] = self._clean_mapping(mapping)
            self._vocabularies = loaded
            active = data.get("activo", CATALOG_NAME)
            self._active = active if active in self.names() else CATALOG_NAME
        except (OSError, ValueError, KeyError, TypeError) as exc:
            backup = self.path.with_name(self.path.name + ".bak")
            try:
                os.replace(self.path, backup)
            except OSError:
                pass
            self.reset_to_defaults()
            if warnings is not None:
                warnings.append(
                    f"El archivo de vocabularios estaba dañado ({exc}). Se restauraron los "
                    f"ejemplos y la copia anterior quedó en {backup.name}."
                )
