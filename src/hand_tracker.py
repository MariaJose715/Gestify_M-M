"""Extracción de los 21 landmarks de la mano con MediaPipe.

Soporta las dos APIs vigentes de MediaPipe:

* ``HandLandmarker`` (Tasks API), disponible en MediaPipe 0.10.30+ y en las
  versiones 1.x. Requiere el modelo ``assets/hand_landmarker.task``.
* ``mp.solutions.hands`` (API legacy), disponible en versiones anteriores.

El resto del sistema recibe siempre 21 tuplas ``(x, y, z)`` normalizadas y un
frame BGR anotado con el esqueleto.
"""

from __future__ import annotations

import time
from pathlib import Path
from typing import Any

import numpy as np

try:
    import cv2
except Exception:  # pragma: no cover - depende del entorno
    cv2 = None  # type: ignore[assignment]

try:
    import mediapipe as mp
except Exception as exc:  # pragma: no cover - depende del entorno
    mp = None  # type: ignore[assignment]
    _MEDIAPIPE_IMPORT_ERROR: Exception | None = exc
else:
    _MEDIAPIPE_IMPORT_ERROR = None

try:
    from mediapipe.tasks import python as _mp_python
    from mediapipe.tasks.python import vision as _mp_vision
except Exception:  # pragma: no cover - versiones antiguas sin Tasks API
    _mp_python = None  # type: ignore[assignment]
    _mp_vision = None  # type: ignore[assignment]

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_MODEL_PATH = BASE_DIR / "assets" / "hand_landmarker.task"

# Conexiones estándar de los 21 landmarks de la mano.
HAND_CONNECTIONS: tuple[tuple[int, int], ...] = (
    (0, 1),
    (1, 2),
    (2, 3),
    (3, 4),
    (0, 5),
    (5, 6),
    (6, 7),
    (7, 8),
    (5, 9),
    (9, 10),
    (10, 11),
    (11, 12),
    (9, 13),
    (13, 14),
    (14, 15),
    (15, 16),
    (13, 17),
    (17, 18),
    (18, 19),
    (19, 20),
    (0, 17),
)


class HandTracker:
    """Detecta una mano y retorna sus 21 landmarks."""

    def __init__(
        self,
        max_num_hands: int = 1,
        model_complexity: int = 0,
        min_detection_confidence: float = 0.60,
        min_tracking_confidence: float = 0.60,
        model_path: str | Path | None = None,
    ) -> None:
        if cv2 is None:
            raise RuntimeError(
                "OpenCV no está instalado. Ejecuta: pip install -r requirements.txt"
            )
        if mp is None:
            raise RuntimeError(
                "MediaPipe no está instalado o no se pudo importar. "
                f"Detalle: {_MEDIAPIPE_IMPORT_ERROR}"
            )

        self.max_num_hands = int(max_num_hands)
        self.min_detection_confidence = float(min_detection_confidence)
        self.min_tracking_confidence = float(min_tracking_confidence)
        self._mode: str | None = None
        self._legacy_hands: Any | None = None
        self._landmarker: Any | None = None
        self._last_timestamp_ms = -1

        solutions = getattr(mp, "solutions", None)
        hands_module = getattr(solutions, "hands", None) if solutions else None

        if hands_module is not None:
            self._legacy_hands = hands_module.Hands(
                static_image_mode=False,
                max_num_hands=self.max_num_hands,
                model_complexity=int(model_complexity),
                min_detection_confidence=self.min_detection_confidence,
                min_tracking_confidence=self.min_tracking_confidence,
            )
            self._mode = "legacy"
            return

        if _mp_python is None or _mp_vision is None:
            raise RuntimeError(
                "MediaPipe no expone ni 'mp.solutions.hands' ni la Tasks API. "
                "Instala una versión compatible: "
                "pip install 'mediapipe>=0.10.14,<0.11'."
            )

        resolved_model = Path(model_path) if model_path else DEFAULT_MODEL_PATH
        if not resolved_model.exists():
            raise RuntimeError(
                "No se encontró el modelo de MediaPipe en "
                f"{resolved_model}. Descárgalo desde "
                "https://storage.googleapis.com/mediapipe-models/hand_landmarker/"
                "hand_landmarker/float16/1/hand_landmarker.task "
                "y guárdalo en assets/hand_landmarker.task."
            )

        base_options = _mp_python.BaseOptions(
            model_asset_buffer=resolved_model.read_bytes()
        )
        options = _mp_vision.HandLandmarkerOptions(
            base_options=base_options,
            running_mode=_mp_vision.RunningMode.VIDEO,
            num_hands=self.max_num_hands,
            min_hand_detection_confidence=self.min_detection_confidence,
            min_hand_presence_confidence=self.min_detection_confidence,
            min_tracking_confidence=self.min_tracking_confidence,
        )
        self._landmarker = _mp_vision.HandLandmarker.create_from_options(options)
        self._mode = "tasks"

    def process(self, frame_bgr: Any) -> tuple[Any, list[tuple[float, float, float]] | None]:
        """Procesa un frame BGR y retorna ``(frame_anotado, landmarks)``."""

        if self._mode == "legacy":
            return self._process_legacy(frame_bgr)
        if self._mode == "tasks":
            return self._process_tasks(frame_bgr)
        raise RuntimeError("HandTracker no fue inicializado correctamente.")

    def _process_legacy(self, frame_bgr: Any):
        rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        rgb.flags.writeable = False
        results = self._legacy_hands.process(rgb)
        rgb.flags.writeable = True

        annotated = frame_bgr.copy()
        landmarks: list[tuple[float, float, float]] | None = None
        if results.multi_hand_landmarks:
            hand = results.multi_hand_landmarks[0]
            landmarks = [
                (float(point.x), float(point.y), float(point.z))
                for point in hand.landmark
            ]
            self._draw_landmarks(annotated, landmarks)
        return annotated, landmarks

    def _process_tasks(self, frame_bgr: Any):
        rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=np.ascontiguousarray(rgb),
        )

        timestamp_ms = int(time.monotonic() * 1000)
        if timestamp_ms <= self._last_timestamp_ms:
            timestamp_ms = self._last_timestamp_ms + 1
        self._last_timestamp_ms = timestamp_ms

        result = self._landmarker.detect_for_video(mp_image, timestamp_ms)
        annotated = frame_bgr.copy()
        landmarks: list[tuple[float, float, float]] | None = None

        hand_landmarks = getattr(result, "hand_landmarks", None)
        if hand_landmarks:
            hand = hand_landmarks[0]
            landmarks = [
                (float(point.x), float(point.y), float(point.z))
                for point in hand
            ]
            self._draw_landmarks(annotated, landmarks)

        return annotated, landmarks

    @staticmethod
    def _draw_landmarks(
        frame: Any, landmarks: list[tuple[float, float, float]]
    ) -> None:
        height, width = frame.shape[:2]
        points = [
            (int(_clamp(x) * width), int(_clamp(y) * height))
            for x, y, _ in landmarks
        ]

        for start, end in HAND_CONNECTIONS:
            cv2.line(frame, points[start], points[end], (0, 255, 0), 2)
        for index, point in enumerate(points):
            radius = 4 if index in (0, 4, 8, 12, 16, 20) else 3
            cv2.circle(frame, point, radius, (255, 255, 255), -1)
            cv2.circle(frame, point, radius, (0, 120, 0), 1)

    def close(self) -> None:
        if self._legacy_hands is not None:
            try:
                self._legacy_hands.close()
            finally:
                self._legacy_hands = None
        if self._landmarker is not None:
            try:
                self._landmarker.close()
            finally:
                self._landmarker = None

    def __enter__(self) -> "HandTracker":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()


def _clamp(value: float) -> float:
    return max(0.0, min(1.0, float(value)))
