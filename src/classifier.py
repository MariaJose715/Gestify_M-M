"""Clasificador geométrico de los 8 gestos estáticos de Gestify.

El clasificador trabaja sobre los 21 landmarks que entrega MediaPipe. Las
coordenadas se normalizan respecto a la muñeca (landmark 0) y al tamaño de la
palma (distancia muñeca -> base del dedo medio, landmark 9), de modo que el
resultado no dependa de la distancia a la cámara ni de la posición de la mano
en la imagen.

La confianza es una heurística propia: MediaPipe entrega landmarks y una
confianza de detección de mano, pero no una probabilidad de gesto. Por eso cada
regla asigna una puntuación en [0, 1] y el umbral se aplica sobre esa
puntuación.
"""

from __future__ import annotations

import math
from typing import Any, Sequence

NO_GESTURE = "No identificado"

MANO_ABIERTA = "Mano Abierta"
PUNO_CERRADO = "Puno Cerrado"
INDICE_ARRIBA = "Indice Arriba"
VICTORIA = "Victoria"
OK = "OK"
PULGAR_ARRIBA = "Pulgar Arriba"
PULGAR_ABAJO = "Pulgar Abajo"
PELLIZCO = "Pellizco"

GESTURES = (
    MANO_ABIERTA,
    PUNO_CERRADO,
    INDICE_ARRIBA,
    VICTORIA,
    OK,
    PULGAR_ARRIBA,
    PULGAR_ABAJO,
    PELLIZCO,
)

Point = tuple[float, float, float]

# Umbrales geométricos, expresados en unidades de "largo de palma".
_PINCH_THRESHOLD = 0.32
_EXTENSION_ANGLE = 145.0
_EXTENSION_REACH = 1.05
_THUMB_EXTENSION_REACH = 1.10
_MIN_UP = 0.30
_MIN_THUMB_UP = 0.20
_MIN_V_SPREAD = 0.28


def _clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, value))


def _dist(a: Point, b: Point) -> float:
    return math.sqrt(
        (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2
    )


def _angle(a: Point, b: Point, c: Point) -> float:
    """Ángulo ABC en grados."""

    v1 = (a[0] - b[0], a[1] - b[1], a[2] - b[2])
    v2 = (c[0] - b[0], c[1] - b[1], c[2] - b[2])
    n1 = math.sqrt(v1[0] ** 2 + v1[1] ** 2 + v1[2] ** 2)
    n2 = math.sqrt(v2[0] ** 2 + v2[1] ** 2 + v2[2] ** 2)
    if n1 < 1e-9 or n2 < 1e-9:
        return 0.0
    cosine = (v1[0] * v2[0] + v1[1] * v2[1] + v1[2] * v2[2]) / (n1 * n2)
    return math.degrees(math.acos(_clamp(cosine, -1.0, 1.0)))


def _confidence(base: float, strength: float) -> float:
    return round(min(0.99, base + 0.09 * _clamp(strength)), 2)


def _finger_extended(
    lm: Sequence[Point], mcp: int, pip: int, dip: int, tip: int
) -> bool:
    angle_pip = _angle(lm[mcp], lm[pip], lm[dip])
    angle_dip = _angle(lm[pip], lm[dip], lm[tip])
    reach = _dist(lm[tip], lm[0]) / max(_dist(lm[pip], lm[0]), 1e-9)
    return min(angle_pip, angle_dip) > _EXTENSION_ANGLE and reach > _EXTENSION_REACH


def _thumb_extended(lm: Sequence[Point]) -> bool:
    angle_mcp = _angle(lm[1], lm[2], lm[3])
    angle_ip = _angle(lm[2], lm[3], lm[4])
    reach = _dist(lm[4], lm[0]) / max(_dist(lm[2], lm[0]), 1e-9)
    return min(angle_mcp, angle_ip) > _EXTENSION_ANGLE and reach > _THUMB_EXTENSION_REACH


class GestureClassifier:
    """Clasifica una mano de 21 landmarks en uno de los 8 gestos."""

    def __init__(self, confidence_threshold: float = 0.80) -> None:
        if isinstance(confidence_threshold, bool) or not isinstance(
            confidence_threshold, (int, float)
        ):
            raise TypeError("confidence_threshold debe ser numérico.")
        if not 0 < float(confidence_threshold) <= 1:
            raise ValueError("confidence_threshold debe estar entre 0 y 1.")
        self.confidence_threshold = float(confidence_threshold)

    def classify(self, landmarks: Sequence[Any] | None) -> tuple[str, float]:
        """Retorna ``(nombre_del_gesto, confianza)``.

        Si no hay mano, los landmarks son inválidos o la confianza no supera el
        umbral, retorna ``("No identificado", confianza)``.
        """

        if not landmarks or len(landmarks) < 21:
            return NO_GESTURE, 0.0

        try:
            points = self._extract_points(landmarks)
            normalized = self.normalize(points)
        except (TypeError, ValueError, IndexError):
            return NO_GESTURE, 0.0

        if normalized is None:
            return NO_GESTURE, 0.0

        name, confidence = self._classify_normalized(normalized)
        if name != NO_GESTURE and confidence < self.confidence_threshold:
            return NO_GESTURE, confidence
        return name, confidence

    @staticmethod
    def _extract_points(landmarks: Sequence[Any]) -> list[Point]:
        points: list[Point] = []
        for landmark in landmarks[:21]:
            if hasattr(landmark, "x"):
                x = float(landmark.x)
                y = float(landmark.y)
                z = float(getattr(landmark, "z", 0.0))
            elif isinstance(landmark, dict):
                x = float(landmark["x"])
                y = float(landmark["y"])
                z = float(landmark.get("z", 0.0))
            else:
                values = list(landmark)
                if len(values) < 2:
                    raise ValueError("Un landmark debe tener al menos x e y.")
                x = float(values[0])
                y = float(values[1])
                z = float(values[2]) if len(values) > 2 else 0.0

            if not all(math.isfinite(v) for v in (x, y, z)):
                raise ValueError("Los landmarks deben ser valores finitos.")
            points.append((x, y, z))

        if len(points) != 21:
            raise ValueError("Se requieren exactamente 21 landmarks.")
        return points

    @staticmethod
    def normalize(points: Sequence[Point]) -> list[Point] | None:
        """Normaliza por muñeca y largo de palma."""

        origin = points[0]
        scale = _dist(points[0], points[9])
        if scale < 1e-9:
            return None
        return [
            (
                (point[0] - origin[0]) / scale,
                (point[1] - origin[1]) / scale,
                (point[2] - origin[2]) / scale,
            )
            for point in points
        ]

    def _classify_normalized(self, lm: Sequence[Point]) -> tuple[str, float]:
        extended = (
            _finger_extended(lm, 5, 6, 7, 8),      # índice
            _finger_extended(lm, 9, 10, 11, 12),   # medio
            _finger_extended(lm, 13, 14, 15, 16),  # anular
            _finger_extended(lm, 17, 18, 19, 20),  # meñique
        )
        thumb_extended = _thumb_extended(lm)

        pinch_distance = _dist(lm[4], lm[8])
        is_pinch = pinch_distance < _PINCH_THRESHOLD
        pinch_strength = 1.0 - pinch_distance / _PINCH_THRESHOLD

        index_up = lm[5][1] - lm[8][1]
        middle_up = lm[9][1] - lm[12][1]
        thumb_up = lm[2][1] - lm[4][1]
        thumb_down = -thumb_up
        index_middle_separation = _dist(lm[8], lm[12])
        spread = _dist(lm[8], lm[20])

        # OK: pulgar e índice se tocan; medio, anular y meñique extendidos.
        if is_pinch and extended[1] and extended[2] and extended[3]:
            return OK, _confidence(0.90, pinch_strength)

        # Pellizco: pulgar e índice se tocan; el resto está flexionado.
        if is_pinch and not extended[1] and not extended[2] and not extended[3]:
            return PELLIZCO, _confidence(0.90, pinch_strength)

        # Mano abierta: los cuatro dedos extendidos.
        if all(extended):
            spread_strength = (spread - 0.35) / 0.80
            return MANO_ABIERTA, _confidence(0.90, spread_strength)

        # Índice arriba: solo el índice extendido y apuntando hacia arriba.
        if extended[0] and not extended[1] and not extended[2] and not extended[3]:
            if not is_pinch and index_up > _MIN_UP:
                return INDICE_ARRIBA, _confidence(0.88, index_up / 0.90)

        # Victoria: índice y medio extendidos, separados y hacia arriba.
        if extended[0] and extended[1] and not extended[2] and not extended[3]:
            if (
                not is_pinch
                and index_middle_separation > _MIN_V_SPREAD
                and index_up > 0.15
                and middle_up > 0.15
            ):
                return VICTORIA, _confidence(
                    0.88, index_middle_separation / 0.80
                )

        # Puño, pulgar arriba o pulgar abajo: los cuatro dedos flexionados.
        if not any(extended):
            if thumb_extended and not is_pinch:
                if thumb_up > _MIN_THUMB_UP and thumb_up >= thumb_down:
                    return PULGAR_ARRIBA, _confidence(0.88, thumb_up / 0.80)
                if thumb_down > _MIN_THUMB_UP:
                    return PULGAR_ABAJO, _confidence(0.88, thumb_down / 0.80)
            if not is_pinch:
                return PUNO_CERRADO, _confidence(
                    0.90, (pinch_distance - _PINCH_THRESHOLD) / 0.60
                )

        return NO_GESTURE, 0.0
