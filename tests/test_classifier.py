"""Pruebas del clasificador geométrico de Gestify.

Los casos se construyen con una mano sintética en coordenadas de imagen
(x hacia la derecha, y hacia abajo). La muñeca está en (0, 0) y la base del
dedo medio en (0, -1); las posturas se generan plegando o extendiendo cada
dedo.
"""

from __future__ import annotations

import math
from typing import Iterable

import pytest

from src.classifier import (
    GESTURES,
    INDICE_ARRIBA,
    MANO_ABIERTA,
    NO_GESTURE,
    OK,
    PELLIZCO,
    PULGAR_ABAJO,
    PULGAR_ARRIBA,
    PUNO_CERRADO,
    VICTORIA,
    GestureClassifier,
)

Point = tuple[float, float, float]

_FINGERS = {
    "index": (5, (-0.30, -0.85), (-0.15, -0.99)),
    "middle": (9, (0.00, -1.00), (0.00, -1.00)),
    "ring": (13, (0.28, -0.88), (0.10, -0.995)),
    "pinky": (17, (0.50, -0.70), (0.18, -0.984)),
}

_THUMBS = {
    # CMC, MCP, IP, TIP
    "folded": (
        (-0.18, -0.18),
        (-0.35, -0.30),
        (-0.05, -0.40),
        (0.20, -0.35),
    ),
    "up": (
        (-0.18, -0.18),
        (-0.45, -0.35),
        (-0.60, -0.55),
        (-0.75, -0.75),
    ),
    "down": (
        (-0.18, 0.05),
        (-0.45, 0.15),
        (-0.60, 0.30),
        (-0.75, 0.45),
    ),
    "pinch": (
        (-0.18, -0.18),
        (-0.45, -0.40),
        (-0.60, -0.65),
        (-0.55, -0.90),
    ),
}


def _unit(vector: tuple[float, float]) -> tuple[float, float]:
    norm = math.hypot(*vector)
    return (vector[0] / norm, vector[1] / norm)


def _extended_joints(mcp: tuple[float, float], direction: tuple[float, float]):
    dx, dy = _unit(direction)
    p1 = (mcp[0] + dx * 0.35, mcp[1] + dy * 0.35)
    p2 = (p1[0] + dx * 0.25, p1[1] + dy * 0.25)
    p3 = (p2[0] + dx * 0.20, p2[1] + dy * 0.20)
    return p1, p2, p3


def _folded_joints(mcp: tuple[float, float], direction: tuple[float, float]):
    dx, dy = _unit(direction)
    p1 = (mcp[0] + dx * 0.16, mcp[1] + dy * 0.16)
    p2 = (p1[0] + 0.14, p1[1] + 0.12)
    p3 = (p2[0] + 0.12, p2[1] + 0.10)
    return p1, p2, p3


def make_hand(
    extended: tuple[bool, bool, bool, bool],
    thumb: str = "folded",
) -> list[Point]:
    """Construye 21 landmarks sintéticos para una postura."""

    points: list[Point] = [(0.0, 0.0, 0.0) for _ in range(21)]
    points[0] = (0.0, 0.0, 0.0)

    for state, (name, (mcp_index, mcp, direction)) in zip(extended, _FINGERS.items()):
        points[mcp_index] = (mcp[0], mcp[1], 0.0)
        joints = (
            _extended_joints(mcp, direction)
            if state
            else _folded_joints(mcp, direction)
        )
        for offset, (x, y) in enumerate(joints, start=1):
            points[mcp_index + offset] = (x, y, 0.0)

    thumb_points = _THUMBS[thumb]
    for offset, (x, y) in enumerate(thumb_points, start=1):
        points[offset] = (x, y, 0.0)

    if thumb == "pinch":
        # El índice se curva para tocar la punta del pulgar.
        points[5] = (-0.30, -0.85, 0.0)
        points[6] = (-0.38, -1.18, 0.0)
        points[7] = (-0.48, -1.05, 0.0)
        points[8] = (-0.55, -0.90, 0.0)

    return points


CASES = [
    (MANO_ABIERTA, (True, True, True, True), "up"),
    (PUNO_CERRADO, (False, False, False, False), "folded"),
    (INDICE_ARRIBA, (True, False, False, False), "folded"),
    (VICTORIA, (True, True, False, False), "folded"),
    (OK, (False, True, True, True), "pinch"),
    (PULGAR_ARRIBA, (False, False, False, False), "up"),
    (PULGAR_ABAJO, (False, False, False, False), "down"),
    (PELLIZCO, (False, False, False, False), "pinch"),
]


def _transform(points: Iterable[Point], scale: float, dx: float, dy: float):
    return [(x * scale + dx, y * scale + dy, z * scale) for x, y, z in points]


@pytest.mark.parametrize("expected, extended, thumb", CASES)
def test_each_gesture_is_recognized(expected, extended, thumb) -> None:
    classifier = GestureClassifier()
    name, confidence = classifier.classify(make_hand(extended, thumb))

    assert name == expected
    assert confidence >= 0.80
    assert confidence <= 0.99


@pytest.mark.parametrize("expected, extended, thumb", CASES)
def test_scale_and_translation_invariance(expected, extended, thumb) -> None:
    classifier = GestureClassifier()
    points = make_hand(extended, thumb)
    moved = _transform(points, scale=2.7, dx=120.0, dy=-45.0)

    assert classifier.classify(moved)[0] == expected
    assert classifier.classify(_transform(points, 0.55, -30.0, 80.0))[0] == expected


def test_all_eight_gestures_are_in_the_public_catalog() -> None:
    assert len(GESTURES) == 8
    assert set(GESTURES) == {case[0] for case in CASES}


def test_no_landmarks_returns_no_gesture() -> None:
    classifier = GestureClassifier()

    assert classifier.classify(None) == (NO_GESTURE, 0.0)
    assert classifier.classify([]) == (NO_GESTURE, 0.0)
    assert classifier.classify(make_hand((True,) * 4)[:20]) == (NO_GESTURE, 0.0)


def test_invalid_coordinates_return_no_gesture() -> None:
    classifier = GestureClassifier()
    points = make_hand((True, True, True, True), "up")
    points[8] = (float("nan"), 0.0, 0.0)

    assert classifier.classify(points) == (NO_GESTURE, 0.0)


def test_ambiguous_hand_is_not_identified() -> None:
    classifier = GestureClassifier()
    name, confidence = classifier.classify(
        make_hand((True, False, True, False), "folded")
    )

    assert name == NO_GESTURE
    assert confidence < 0.80


def test_ok_and_pinch_are_distinguished_by_the_other_fingers() -> None:
    classifier = GestureClassifier()

    assert classifier.classify(make_hand((False, True, True, True), "pinch"))[0] == OK
    assert (
        classifier.classify(make_hand((False, False, False, False), "pinch"))[0]
        == PELLIZCO
    )


def test_victoria_and_index_are_distinguished_by_the_middle_finger() -> None:
    classifier = GestureClassifier()

    assert classifier.classify(make_hand((True, True, False, False)))[0] == VICTORIA
    assert classifier.classify(make_hand((True, False, False, False)))[0] == INDICE_ARRIBA


def test_thumb_up_and_down_are_distinguished_by_orientation() -> None:
    classifier = GestureClassifier()

    assert classifier.classify(make_hand((False,) * 4, "up"))[0] == PULGAR_ARRIBA
    assert classifier.classify(make_hand((False,) * 4, "down"))[0] == PULGAR_ABAJO


def test_threshold_rejects_a_valid_but_low_confidence_gesture() -> None:
    classifier = GestureClassifier(confidence_threshold=0.995)
    name, confidence = classifier.classify(make_hand((False,) * 4, "folded"))

    assert name == NO_GESTURE
    assert confidence < 0.995
    assert confidence >= 0.80


def test_normalization_uses_wrist_and_palm_size() -> None:
    points = make_hand((True, True, True, True), "up")
    normalized = GestureClassifier.normalize(points)

    assert normalized is not None
    assert normalized[0] == pytest.approx((0.0, 0.0, 0.0))
    assert normalized[9] == pytest.approx((0.0, -1.0, 0.0))


def test_mediapipe_like_objects_are_supported() -> None:
    class Landmark:
        def __init__(self, x: float, y: float, z: float) -> None:
            self.x = x
            self.y = y
            self.z = z

    points = make_hand((True, False, False, False), "folded")
    landmarks = [Landmark(x, y, z) for x, y, z in points]

    assert GestureClassifier().classify(landmarks)[0] == INDICE_ARRIBA


def test_invalid_threshold_is_rejected() -> None:
    with pytest.raises(ValueError):
        GestureClassifier(confidence_threshold=0.0)
    with pytest.raises(ValueError):
        GestureClassifier(confidence_threshold=1.5)
