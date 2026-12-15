"""Pruebas del filtro de estabilidad, enfriamiento y rearme (REQ-F-012)."""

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


def test_release_then_reemit_after_one_second_without_hand() -> None:
    debounce = DebounceFilter(stability_frames=3, cooldown_ms=1000, release_ms=1000)
    assert debounce.update("Victoria", 0) is None
    assert debounce.update("Victoria", 10) is None
    assert debounce.update("Victoria", 20) == "Victoria"

    # La mano se retira de 30 ms a 1030 ms (un segundo completo).
    for timestamp in range(30, 1040, 50):
        assert debounce.update(NO_GESTURE, timestamp, hand_present=False) is None

    assert debounce.update("Victoria", 1100) is None
    assert debounce.update("Victoria", 1110) is None
    assert debounce.update("Victoria", 1120) == "Victoria"


def test_brief_release_does_not_rearm_same_gesture() -> None:
    """Retirar la mano solo dos fotogramas (~0,13 s a 15 FPS) no basta."""

    debounce = DebounceFilter(stability_frames=3, cooldown_ms=1000, release_ms=1000)
    assert debounce.update("Victoria", 0) is None
    assert debounce.update("Victoria", 67) is None
    assert debounce.update("Victoria", 133) == "Victoria"

    assert debounce.update(NO_GESTURE, 200, hand_present=False) is None
    assert debounce.update(NO_GESTURE, 267, hand_present=False) is None

    # Aunque ya pasó el enfriamiento, la mano no estuvo ausente 1 s.
    for timestamp in range(333, 4000, 67):
        assert debounce.update("Victoria", timestamp) is None


def test_low_confidence_with_hand_visible_does_not_rearm() -> None:
    debounce = DebounceFilter(stability_frames=3, cooldown_ms=1000, release_ms=1000)
    assert debounce.update("OK", 0) is None
    assert debounce.update("OK", 10) is None
    assert debounce.update("OK", 20) == "OK"

    # Mano visible pero sin coincidencia válida durante 2 s.
    for timestamp in range(30, 2030, 50):
        assert debounce.update(NO_GESTURE, timestamp, hand_present=True) is None

    for timestamp in range(2030, 4000, 50):
        assert debounce.update("OK", timestamp) is None


def test_interrupted_absence_restarts_the_release_timer() -> None:
    debounce = DebounceFilter(stability_frames=3, cooldown_ms=0, release_ms=1000)
    for timestamp in (0, 10, 20):
        debounce.update("OK", timestamp)

    for timestamp in range(30, 630, 50):  # 0,6 s sin mano
        debounce.update(NO_GESTURE, timestamp, hand_present=False)
    debounce.update("OK", 650)  # la mano vuelve un instante
    for timestamp in range(700, 1300, 50):  # otros 0,6 s sin mano
        debounce.update(NO_GESTURE, timestamp, hand_present=False)

    assert [debounce.update("OK", t) for t in (1300, 1310, 1320)] == [None, None, None]


def test_ers_acceptance_criterion_req_f_012() -> None:
    """Sostener 3 s produce una activación; retirar 1 s y repetir produce otra."""

    debounce = DebounceFilter(stability_frames=3, cooldown_ms=1000, release_ms=1000)
    period = 1000 / 15
    emitted = []
    t = 0.0
    while t < 3000:
        emitted.append(debounce.update("Pulgar Arriba", t))
        t += period
    while t < 4000 + period:
        emitted.append(debounce.update(NO_GESTURE, t, hand_present=False))
        t += period
    while t < 5500:
        emitted.append(debounce.update("Pulgar Arriba", t))
        t += period

    assert [e for e in emitted if e] == ["Pulgar Arriba", "Pulgar Arriba"]


def test_candidate_since_marks_start_of_presentation() -> None:
    debounce = DebounceFilter(stability_frames=3, cooldown_ms=1000)
    debounce.update("OK", 100)
    debounce.update("OK", 167)
    assert debounce.update("OK", 233) == "OK"
    assert debounce.candidate_since_ms == 100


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


def test_zero_cooldown_and_release_allow_immediate_reemit() -> None:
    debounce = DebounceFilter(stability_frames=3, cooldown_ms=0, release_ms=0)

    assert debounce.update("OK", 0) is None
    assert debounce.update("OK", 1) is None
    assert debounce.update("OK", 2) == "OK"

    assert debounce.update(NO_GESTURE, 3, hand_present=False) is None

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
        DebounceFilter(release_ms=-1)
