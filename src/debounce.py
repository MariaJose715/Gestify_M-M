"""Filtro temporal de gestos: estabilidad y enfriamiento.

El filtro exige que un mismo gesto aparezca durante ``stability_frames``
fotogramas consecutivos antes de emitirlo. Después de emitirlo, el gesto queda
"desarmado" hasta que la mano se retire o cambie durante ``release_frames``
fotogramas; además se respeta un cooldown de ``cooldown_ms`` milisegundos.

Este comportamiento de flanco evita que mantener la mano en la misma postura
genere una repetición infinita de caracteres o comandos.
"""

from __future__ import annotations

import time

from src.classifier import NO_GESTURE


class DebounceFilter:
    """Máquina de estados simple y determinista para estabilizar gestos."""

    def __init__(
        self,
        stability_frames: int = 3,
        cooldown_ms: int = 1000,
        release_frames: int = 2,
    ) -> None:
        if stability_frames < 1:
            raise ValueError("stability_frames debe ser >= 1.")
        if cooldown_ms < 0:
            raise ValueError("cooldown_ms debe ser >= 0.")
        if release_frames < 1:
            raise ValueError("release_frames debe ser >= 1.")

        self.stability_frames = int(stability_frames)
        self.cooldown_ms = int(cooldown_ms)
        self.release_frames = int(release_frames)

        self._candidate: str | None = None
        self._count = 0
        self._emitted: str | None = None
        self._release_count = 0
        self._armed = True
        self._last_emit_ms: float | None = None

    @property
    def candidate(self) -> str | None:
        return self._candidate

    @property
    def progress(self) -> float:
        """Progreso de estabilización en [0, 1], útil para la barra de la GUI."""

        if self._candidate is None:
            return 0.0
        return min(1.0, self._count / self.stability_frames)

    @property
    def last_emitted(self) -> str | None:
        return self._emitted

    def update(self, gesture: str | None, now_ms: float | None = None) -> str | None:
        """Procesa un fotograma y retorna el gesto a ejecutar, o ``None``."""

        current = NO_GESTURE if not gesture else str(gesture)
        now = time.monotonic() * 1000.0 if now_ms is None else float(now_ms)

        if current == NO_GESTURE:
            self._candidate = None
            self._count = 0
            if self._emitted is not None:
                self._release_count += 1
                if self._release_count >= self.release_frames:
                    self._emitted = None
                    self._armed = True
            return None

        if current == self._candidate:
            self._count += 1
        else:
            self._candidate = current
            self._count = 1

        # Si el gesto emitido cambia o desaparece, evaluar la re-armada.
        if self._emitted is not None and current != self._emitted:
            self._release_count += 1
            if self._release_count >= self.release_frames:
                self._emitted = None
                self._armed = True
        elif current == self._emitted:
            self._release_count = 0

        if self._armed and self._count >= self.stability_frames:
            cooldown_ok = (
                self._last_emit_ms is None
                or (now - self._last_emit_ms) >= self.cooldown_ms
            )
            if cooldown_ok:
                self._armed = False
                self._emitted = current
                self._release_count = 0
                self._last_emit_ms = now
                return current

        return None

    def reset(self) -> None:
        """Reinicia por completo el estado del filtro."""

        self._candidate = None
        self._count = 0
        self._emitted = None
        self._release_count = 0
        self._armed = True
        self._last_emit_ms = None
