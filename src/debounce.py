"""Filtro temporal de gestos: estabilidad, enfriamiento y rearme (REQ-F-012).

Reglas:

1. Un gesto se emite solo después de verse en ``stability_frames``
   fotogramas consecutivos.
2. Mientras la mano sostiene la misma postura, ese gesto se emite una
   sola vez.
3. El mismo gesto solo puede volver a emitirse después de que la mano
   desaparezca del cuadro durante al menos ``release_ms`` milisegundos
   seguidos. Una clasificación de baja confianza con la mano todavía
   visible **no** cuenta como retirar la mano.
4. Entre dos emisiones cualesquiera debe pasar al menos ``cooldown_ms``.

El enfriamiento (regla 4) y la ausencia de la mano (regla 3) son condiciones
independientes: cumplir una no sustituye a la otra.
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
        release_ms: int = 1000,
    ) -> None:
        if stability_frames < 1:
            raise ValueError("stability_frames debe ser >= 1.")
        if cooldown_ms < 0:
            raise ValueError("cooldown_ms debe ser >= 0.")
        if release_ms < 0:
            raise ValueError("release_ms debe ser >= 0.")

        self.stability_frames = int(stability_frames)
        self.cooldown_ms = int(cooldown_ms)
        self.release_ms = int(release_ms)

        self._candidate: str | None = None
        self._candidate_since_ms: float | None = None
        self._count = 0
        self._emitted: str | None = None
        self._hand_absent_since_ms: float | None = None
        self._last_emit_ms: float | None = None

    @property
    def candidate(self) -> str | None:
        return self._candidate

    @property
    def candidate_since_ms(self) -> float | None:
        """Instante en que empezó la presentación del candidato actual."""

        return self._candidate_since_ms

    @property
    def progress(self) -> float:
        """Progreso de estabilización en [0, 1], útil para la barra de la GUI."""

        if self._candidate is None:
            return 0.0
        return min(1.0, self._count / self.stability_frames)

    @property
    def last_emitted(self) -> str | None:
        return self._emitted

    def update(
        self,
        gesture: str | None,
        now_ms: float | None = None,
        hand_present: bool | None = None,
    ) -> str | None:
        """Procesa un fotograma y retorna el gesto a ejecutar, o ``None``.

        ``hand_present`` indica si el rastreador vio una mano en el cuadro.
        Si se omite, se asume que hay mano cuando ``gesture`` es un gesto
        válido.
        """

        current = NO_GESTURE if not gesture else str(gesture)
        now = time.monotonic() * 1000.0 if now_ms is None else float(now_ms)
        if hand_present is None:
            hand_present = current != NO_GESTURE

        if not hand_present:
            if self._hand_absent_since_ms is None:
                self._hand_absent_since_ms = now
            if (
                self._emitted is not None
                and now - self._hand_absent_since_ms >= self.release_ms
            ):
                self._emitted = None
        else:
            # La ausencia termina cuando la mano vuelve: si duró lo suficiente,
            # el gesto emitido queda rearmado.
            if (
                self._hand_absent_since_ms is not None
                and now - self._hand_absent_since_ms >= self.release_ms
            ):
                self._emitted = None
            self._hand_absent_since_ms = None

        if current == NO_GESTURE:
            self._candidate = None
            self._candidate_since_ms = None
            self._count = 0
            return None

        if current == self._candidate:
            self._count += 1
        else:
            self._candidate = current
            self._candidate_since_ms = now
            self._count = 1

        if self._count < self.stability_frames or current == self._emitted:
            return None

        if self._last_emit_ms is not None and now - self._last_emit_ms < self.cooldown_ms:
            return None

        self._emitted = current
        self._last_emit_ms = now
        return current

    def reset(self) -> None:
        """Reinicia por completo el estado del filtro."""

        self._candidate = None
        self._candidate_since_ms = None
        self._count = 0
        self._emitted = None
        self._hand_absent_since_ms = None
        self._last_emit_ms = None
