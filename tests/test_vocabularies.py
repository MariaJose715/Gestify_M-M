"""Pruebas de los vocabularios del modo Texto."""

import json

import pytest

from src.vocabularies import (
    CATALOG_NAME,
    MAX_NAME_LENGTH,
    MAX_TEXT_LENGTH,
    VocabularyError,
    VocabularyStore,
    from_display,
    to_display,
)

GESTURES = ["Mano Abierta", "Puno Cerrado", "Indice Arriba", "Victoria",
            "OK", "Pulgar Arriba", "Pulgar Abajo", "Pellizco"]


@pytest.fixture
def store(tmp_path):
    return VocabularyStore(GESTURES, tmp_path / "vocabularios.json")


def test_defaults_use_catalog_and_include_examples(store):
    assert store.active == CATALOG_NAME
    assert store.uses_catalog
    assert store.names()[0] == CATALOG_NAME
    assert "Saludos" in store.names()
    assert store.text_for("Mano Abierta") is None  # el catálogo decide


def test_active_vocabulary_changes_written_text(store):
    store.set_active("Saludos")
    assert store.text_for("Mano Abierta") == "Hola "
    store.set_active("Necesidades básicas")
    assert store.text_for("Indice Arriba") == "Tengo sed. "


def test_create_and_update_custom_vocabulary(store):
    name = store.create("  Compras  ")
    assert name == "Compras"
    store.update("Compras", {"Victoria": "pan ", "OK": "leche "})
    store.set_active("Compras")
    assert store.text_for("Victoria") == "pan "
    assert store.text_for("Pellizco") is None  # vacío: no escribe nada


@pytest.mark.parametrize("name", ["", "   ", "x" * (MAX_NAME_LENGTH + 1), "saludos",
                                  CATALOG_NAME.upper()])
def test_invalid_names_are_rejected(store, name):
    with pytest.raises(VocabularyError):
        store.create(name)


def test_rejects_unknown_gesture_and_long_text(store):
    store.create("Prueba")
    with pytest.raises(VocabularyError):
        store.update("Prueba", {"Saludo raro": "x"})
    with pytest.raises(VocabularyError):
        store.update("Prueba", {"OK": "x" * (MAX_TEXT_LENGTH + 1)})


def test_catalog_cannot_be_edited_renamed_or_deleted(store):
    with pytest.raises(VocabularyError):
        store.update(CATALOG_NAME, {"OK": "x"})
    with pytest.raises(VocabularyError):
        store.rename(CATALOG_NAME, "Otro")
    with pytest.raises(VocabularyError):
        store.delete(CATALOG_NAME)


def test_rename_keeps_active_and_order(store):
    store.set_active("Saludos")
    store.rename("Saludos", "Bienvenida")
    assert store.active == "Bienvenida"
    assert store.names()[1] == "Bienvenida"
    store.rename("Bienvenida", "bienvenida")  # cambiar solo mayúsculas es válido
    assert store.active == "bienvenida"


def test_delete_active_falls_back_to_catalog(store):
    store.set_active("Saludos")
    store.delete("Saludos")
    assert store.active == CATALOG_NAME
    assert "Saludos" not in store.names()


def test_save_and_load_round_trip(store, tmp_path):
    store.create("Clase")
    store.update("Clase", {"OK": "Presente\n"})
    store.set_active("Clase")
    store.save()

    other = VocabularyStore(GESTURES, tmp_path / "vocabularios.json")
    other.load()
    assert other.active == "Clase"
    assert other.text_for("OK") == "Presente\n"
    saved = json.loads((tmp_path / "vocabularios.json").read_text(encoding="utf-8"))
    assert saved["activo"] == "Clase"


def test_corrupt_file_is_backed_up(tmp_path):
    path = tmp_path / "vocabularios.json"
    path.write_text("{no es json", encoding="utf-8")
    warnings = []
    store = VocabularyStore(GESTURES, path)
    store.load(warnings=warnings)
    assert warnings and "dañado" in warnings[0]
    assert (tmp_path / "vocabularios.json.bak").exists()
    assert "Saludos" in store.names()


def test_unknown_active_in_file_falls_back(tmp_path):
    path = tmp_path / "vocabularios.json"
    path.write_text(json.dumps({"version": 1, "activo": "Fantasma",
                                "vocabularios": {"A": {"OK": "hola"}}}), encoding="utf-8")
    store = VocabularyStore(GESTURES, path)
    store.load()
    assert store.active == CATALOG_NAME
    assert store.names() == [CATALOG_NAME, "A"]


@pytest.mark.parametrize("raw,shown", [(" ", "␠"), ("Hola\n", "Hola\\n"), ("a\tb", "a\\tb")])
def test_display_round_trip(raw, shown):
    assert to_display(raw) == shown
    assert from_display(shown) == raw
