"""Hilo de captura, inferencia y publicación de eventos de Gestify.

El hilo nunca toca widgets de Tkinter: publica frames RGB en una cola de
tamaño 1 (descartando frames viejos), estados en otra cola y gestos ya
estabilizados en una tercera. La GUI consume esas colas desde el hilo
principal con ``after()``.
"""

from __future__ import annotations

import logging
import queue
import sys
import threading
import time
from typing import Any

import cv2

from src.classifier import NO_GESTURE, GestureClassifier
from src.debounce import DebounceFilter
from src.hand_tracker import HandTracker
from src.signal_filter import LandmarkFilter, NoiseMeter

logger = logging.getLogger(__name__)

STATUS_INIT = "Iniciando"
STATUS_CAPTURING = "Capturando"
STATUS_ERROR = "Error"

CAMERA_TIMEOUT_S = 2.0

class CameraWorker(threading.Thread):
    """Captura video, extrae landmarks, clasifica y publica eventos."""

    def __init__(
        self,
        frame_queue: queue.Queue,
        status_queue: queue.Queue,
        gesture_queue: queue.Queue,
        camera_index: int = 0,
        width: int = 640,
        height: int = 480,
        target_fps: int = 15,
        confidence_threshold: float = 0.80,
        debounce_ms: int = 1000,
        stability_frames: int = 3,
        filter_enabled: bool = True,
        release_ms: int = 1000,
    ) -> None:
        super().__init__(name="GestifyCameraWorker", daemon=True)
        self.frame_queue = frame_queue
        self.status_queue = status_queue
        self.gesture_queue = gesture_queue
        self.camera_index = int(camera_index)
        self.width = int(width)
        self.height = int(height)
        self.target_fps = max(1, int(target_fps))
        self.confidence_threshold = float(confidence_threshold)
        self.debounce_ms = int(debounce_ms)
        self.stability_frames = int(stability_frames)
        # Tiempo mínimo sin mano para repetir el mismo gesto (REQ-F-012).
        self.release_ms = int(release_ms)
        # Filtro One Euro sobre los landmarks; la GUI puede apagarlo en vivo
        # para comparar (asignar un bool es atómico en CPython).
        self.filter_enabled = bool(filter_enabled)

        self._stop_event = threading.Event()
        self._cap: Any | None = None
        self._last_error: str | None = None
        self._last_frame_at: float | None = None

    def run(self) -> None:
        tracker: HandTracker | None = None
        cap: Any | None = None
        try:
            self._publish_status(
                state=STATUS_INIT,
                fps=0.0,
                gesture=NO_GESTURE,
                confidence=0.0,
                stability=0.0,
            )

            tracker = HandTracker()
            classifier = GestureClassifier(self.confidence_threshold)
            debounce = DebounceFilter(
                stability_frames=self.stability_frames,
                cooldown_ms=self.debounce_ms,
                release_ms=self.release_ms,
            )
            landmark_filter = LandmarkFilter(min_cutoff=1.0, beta=0.02)
            noise = NoiseMeter(window=30)

            cap = self._open_capture()
            if cap is None:
                if self._stop_event.is_set():
                    return
                self._publish_error(
                    "No se pudo abrir la cámara. Verifica que esté conectada, "
                    "que no esté siendo usada por otra aplicación y que los "
                    "permisos de cámara estén habilitados."
                )
                return

            if self._stop_event.is_set():
                return

            self._cap = cap
            print(f"Backend de cámara activo: {cap.getBackendName()}")
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
            cap.set(cv2.CAP_PROP_FPS, self.target_fps)
            self._last_frame_at = time.monotonic()
            self._publish_status(
                state=STATUS_CAPTURING,
                fps=0.0,
                gesture=NO_GESTURE,
                confidence=0.0,
                stability=0.0,
            )

            last_fps_time = time.perf_counter()
            frames_since_fps = 0
            fps = 0.0
            failed_reads = 0
            target_period = 1.0 / self.target_fps

            while not self._stop_event.is_set():
                loop_start = time.perf_counter()
                ok, frame = cap.read()

                if self._stop_event.is_set():
                    return

                valid_frame = (
                    ok
                    and frame is not None
                    and frame.size > 0
                    and frame.ndim == 3
                    and frame.shape[2] == 3
                )

                if not valid_frame:
                    failed_reads += 1

                    if failed_reads >= 10:
                        self._publish_error(
                            "Se perdió la señal de video. Reconecta la cámara "
                            "y presiona 'Iniciar cámara'."
                        )
                        return

                    self._stop_event.wait(0.05)
                    continue

                failed_reads = 0
                self._last_frame_at = time.monotonic()

                # Vista tipo espejo, más natural para el usuario.
                frame = cv2.flip(frame, 1)
                annotated, landmarks = tracker.process(frame)

                if landmarks:
                    filtered = landmark_filter.apply(landmarks, time.perf_counter())
                    noise.update(landmarks, filtered)
                    source = filtered if self.filter_enabled else landmarks
                    gesture, confidence = classifier.classify(source)
                else:
                    landmark_filter.reset()
                    noise.reset()
                    gesture, confidence = NO_GESTURE, 0.0

                hand_present = bool(landmarks)
                now_ms = time.perf_counter() * 1000.0
                emitted = debounce.update(gesture, now_ms, hand_present=hand_present)
                rgb = cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB)
                if self._stop_event.is_set():
                    return
                self._put_latest(self.frame_queue, rgb)

                frames_since_fps += 1
                now = time.perf_counter()
                if now - last_fps_time >= 0.5:
                    fps = frames_since_fps / (now - last_fps_time)
                    frames_since_fps = 0
                    last_fps_time = now

                self._publish_status(
                    state=STATUS_CAPTURING,
                    fps=fps,
                    gesture=gesture,
                    confidence=confidence,
                    stability=debounce.progress,
                    noise_db=noise.reduction_db,
                    hand=hand_present,
                )

                if emitted:
                    # REQ-NFR-001: la latencia se mide desde que empezó la
                    # presentación estable del gesto hasta que la GUI muestra
                    # su etiqueta, por eso se envía el inicio de la presentación.
                    since_ms = debounce.candidate_since_ms or now_ms
                    self._put_latest(
                        self.gesture_queue,
                        {"gesture": emitted, "t": since_ms / 1000.0},
                    )

                elapsed = time.perf_counter() - loop_start
                remaining = target_period - elapsed
                if remaining > 0:
                    self._stop_event.wait(remaining)

        except Exception as exc:  # pragma: no cover - depende de cámara/SO
            logger.exception("Fallo en CameraWorker")
            self._publish_error(f"Error interno de cámara: {exc}")
        finally:
            self._stop_event.set()
            if cap is not None:
                try:
                    cap.release()
                except Exception:
                    logger.exception("No se pudo liberar VideoCapture")
            self._cap = None
            if tracker is not None:
                try:
                    tracker.close()
                except Exception:
                    logger.exception("No se pudo cerrar MediaPipe Hands")

    @property
    def accepts_events(self) -> bool:
        """La sesión no está detenida ni en proceso de cierre o error."""
        return self.is_alive() and not self._stop_event.is_set()

    @property
    def capture_stalled(self) -> bool:
        """Detecta una interrupción prolongada de la captura."""

        last_frame_at = self._last_frame_at

        return (
            self.accepts_events
            and last_frame_at is not None
            and time.monotonic() - last_frame_at >= CAMERA_TIMEOUT_S
        )

    def request_stop(self) -> None:
        """Solicita detener la captura sin bloquear la interfaz."""
        self._stop_event.set()

    def stop(self, timeout: float = 2.0) -> bool:
        """Solicita detenerse; el hilo de captura libera su propio recurso."""

        self._stop_event.set()

        if self.is_alive():
            self.join(timeout=timeout)
        return not self.is_alive()

    @staticmethod
    def list_cameras(max_index: int = 4) -> list[int]:
        """Retorna los índices de cámara que se pueden abrir (REQ-F-003).

        Puede tardar algunos segundos, por eso la GUI lo llama desde un hilo
        aparte. No debe usarse mientras el ``CameraWorker`` tiene la cámara.
        """

        backend = cv2.CAP_DSHOW if sys.platform.startswith("win") else cv2.CAP_ANY
        available: list[int] = []
        for index in range(max_index):
            cap = None
            try:
                cap = cv2.VideoCapture(index, backend)
                if cap.isOpened():
                    available.append(index)
            except Exception:
                logger.debug("No se pudo probar la cámara %s", index)
            finally:
                if cap is not None:
                    cap.release()
        return available

    def _open_capture(self) -> Any | None:
        """Abre la cámara probando backends rápidos según el sistema.

        En Windows se prueba DirectShow/MF primero: su fallo es inmediato si
        no hay cámara, mientras que el backend automático puede tardar varios
        segundos. El recurso se abre y se libera desde el hilo de captura;
        ``stop()`` solo solicita la detención y espera su finalización.
        """

        def try_backend(backend: int | None) -> Any | None:
            if self._stop_event.is_set():
                return None

            try:
                cap = (
                    cv2.VideoCapture(self.camera_index)
                    if backend is None
                    else cv2.VideoCapture(self.camera_index, backend)
                )
            except Exception:
                logger.exception("No se pudo crear VideoCapture")
                return None

            self._cap = cap

            if cap.isOpened():
                return cap

            try:
                cap.release()
            except Exception:
                pass

            self._cap = None
            return None

        if sys.platform.startswith("win"):
            for backend in (cv2.CAP_MSMF, cv2.CAP_DSHOW):
                cap = try_backend(backend)
                if cap is not None:
                    return cap

            return try_backend(None)

        cap = try_backend(None)

        if cap is not None:
            return cap

        if sys.platform.startswith("linux"):
            return try_backend(cv2.CAP_V4L2)

        return None

    def _publish_status(
        self,
        *,
        state: str,
        fps: float,
        gesture: str,
        confidence: float,
        stability: float,
        error: str | None = None,
        noise_db: float = 0.0,
        hand: bool = False,
    ) -> None:
        payload = {
            "hand": bool(hand),
            "state": state,
            "fps": float(fps),
            "gesture": gesture,
            "confidence": float(confidence),
            "stability": float(stability),
            "error": error,
            "noise_db": float(noise_db),
        }
        self._put_latest(self.status_queue, payload)

    def _publish_error(self, message: str) -> None:
        if self._stop_event.is_set() or message == self._last_error:
            return
        self._stop_event.set()
        self._last_error = message
        self._publish_status(
            state=STATUS_ERROR,
            fps=0.0,
            gesture=NO_GESTURE,
            confidence=0.0,
            stability=0.0,
            error=message,
        )

    @staticmethod
    def _put_latest(target: queue.Queue, item: Any) -> None:
        """Inserta en una cola pequeña descartando el elemento más viejo."""

        try:
            target.put_nowait(item)
            return
        except queue.Full:
            pass
        try:
            target.get_nowait()
        except queue.Empty:
            pass
        try:
            target.put_nowait(item)
        except queue.Full:
            pass
