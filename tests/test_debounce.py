"""Pruebas del filtro de estabilidad y cooldown."""

from __future__ import annotations

import pytest

from src.classifier import NO_GESTURE
from src.debounce import DebounceFilter


def test_requires_three_consecutive_frames() -> None:
    debounce = DebounceFilter(stability_frames=3, cooldown_ms=1000)

    assert debounce.update("Mano Abierta", 0) is None
    assert debounce.update("Mano Abierta", 10) is None
    assert debounce.progress == pytest.approx(2 / 3)
    assert debounce.update("Mano Abierta", 20) == "Mano Abierta"
    assert debounce.progress == pytest.approx(1.0)


def test_holding_the_gesture_does_not_repeat_it() -> None:
    debounce = DebounceFilter(stability_frames=3, cooldown_ms=1000)
    assert debounce.update("OK", 0) is None
    assert debounce.update("OK", 10) is None
    assert debounce.update("OK", 20) == "OK"

    for timestamp in range(30, 5000, 10):
        assert debounce.update("OK", timestamp) is None


def test_release_then_reemit_after_cooldown() -> None:
    debounce = DebounceFilter(stability_frames=3, cooldown_ms=1000)
    assert debounce.update("Victoria", 0) is None
    assert debounce.update("Victoria", 10) is None
    assert debounce.update("Victoria", 20) == "Victoria"

    # La mano se retira durante dos frames y el gesto se rearma.
    assert debounce.update(NO_GESTURE, 30) is None
    assert debounce.update(NO_GESTURE, 40) is None

    assert debounce.update("Victoria", 50) is None
    assert debounce.update("Victoria", 60) is None
    assert debounce.update("Victoria", 70) is None  # aún dentro del cooldown
    assert debounce.update("Victoria", 1020) == "Victoria"


def test_switching_gesture_respects_cooldown() -> None:
    debounce = DebounceFilter(stability_frames=3, cooldown_ms=1000)
    assert debounce.update("OK", 0) is None
    assert debounce.update("OK", 10) is None
    assert debounce.update("OK", 20) == "OK"

    assert debounce.update("Puno Cerrado", 30) is None
    assert debounce.update("Puno Cerrado", 40) is None
    assert debounce.update("Puno Cerrado", 50) is None  # todavía en cooldown
    assert debounce.update("Puno Cerrado", 1020) == "Puno Cerrado"


def test_no_gesture_never_emits() -> None:
    debounce = DebounceFilter(stability_frames=3, cooldown_ms=1000)

    for timestamp in range(0, 5000, 10):
        assert debounce.update(NO_GESTURE, timestamp) is None
    assert debounce.progress == 0.0


def test_progress_resets_when_candidate_changes() -> None:
    debounce = DebounceFilter(stability_frames=3, cooldown_ms=1000)

    debounce.update("OK", 0)
    debounce.update("OK", 10)
    assert debounce.progress == pytest.approx(2 / 3)

    debounce.update("Victoria", 20)
    assert debounce.progress == pytest.approx(1 / 3)

    debounce.update(NO_GESTURE, 30)
    assert debounce.progress == 0.0


def test_cooldown_of_zero_allows_immediate_reemit_after_release() -> None:
    debounce = DebounceFilter(stability_frames=3, cooldown_ms=0)

    assert debounce.update("OK", 0) is None
    assert debounce.update("OK", 1) is None
    assert debounce.update("OK", 2) == "OK"

    assert debounce.update(NO_GESTURE, 3) is None
    assert debounce.update(NO_GESTURE, 4) is None

    assert debounce.update("OK", 5) is None
    assert debounce.update("OK", 6) is None
    assert debounce.update("OK", 7) == "OK"


def test_reset_clears_all_state() -> None:
    debounce = DebounceFilter(stability_frames=3, cooldown_ms=1000)
    debounce.update("OK", 0)
    debounce.update("OK", 10)
    debounce.update("OK", 20)

    debounce.reset()

    assert debounce.candidate is None
    assert debounce.progress == 0.0
    assert debounce.last_emitted is None
    assert debounce.update("OK", 0) is None
    assert debounce.update("OK", 1) is None
    assert debounce.update("OK", 2) == "OK"


def test_invalid_parameters_are_rejected() -> None:
    with pytest.raises(ValueError):
        DebounceFilter(stability_frames=0)
    with pytest.raises(ValueError):
        DebounceFilter(cooldown_ms=-1)
    with pytest.raises(ValueError):
        DebounceFilter(release_frames=0)
