"""Procesamiento de la señal de landmarks.

Las coordenadas que entrega MediaPipe tienen ruido de alta frecuencia
(temblor de la mano, ruido del sensor y de compresión de la webcam). Ese
ruido hace que la clasificación "parpadee" entre gestos. Aquí se trata cada
coordenada como una señal muestreada en el tiempo y se filtra con un
**filtro One Euro** (Casiez, Roussel y Vogel, CHI 2012):

* Es un filtro pasa-bajos de primer orden (suavizado exponencial) cuya
  frecuencia de corte se adapta a la velocidad de la señal:
  ``fc = f_min + beta * |dx/dt|``.
* Con la mano quieta la frecuencia de corte es baja: se elimina el temblor.
* Con la mano en movimiento la frecuencia de corte sube: casi no hay retardo.

El coeficiente de suavizado de un filtro RC discreto con periodo de muestreo
``Te`` y frecuencia de corte ``fc`` es ``alpha = 1 / (1 + tau / Te)`` con
``tau = 1 / (2*pi*fc)``.

``NoiseMeter`` estima cuánto ruido se eliminó comparando la energía de las
variaciones cuadro a cuadro antes y después del filtro, expresada en dB.
"""

from __future__ import annotations

import math
from collections import deque
from typing import Sequence

Point = tuple[float, float, float]


def smoothing_factor(sample_period: float, cutoff_hz: float) -> float:
    """Coeficiente alpha de un pasa-bajos RC discreto."""

    if sample_period <= 0 or cutoff_hz <= 0:
        raise ValueError("El periodo de muestreo y la frecuencia de corte deben ser > 0.")
    tau = 1.0 / (2.0 * math.pi * cutoff_hz)
    return 1.0 / (1.0 + tau / sample_period)


class LowPassFilter:
    """Suavizado exponencial: y[n] = alpha * x[n] + (1 - alpha) * y[n-1]."""

    def __init__(self) -> None:
        self.value: float | None = None

    def apply(self, sample: float, alpha: float) -> float:
        if self.value is None:
            self.value = sample
        else:
            self.value = alpha * sample + (1.0 - alpha) * self.value
        return self.value

    def reset(self) -> None:
        self.value = None


class OneEuroFilter:
    """Filtro One Euro para una sola señal escalar."""

    def __init__(self, min_cutoff: float = 1.0, beta: float = 0.02, d_cutoff: float = 1.0) -> None:
        if min_cutoff <= 0 or d_cutoff <= 0 or beta < 0:
            raise ValueError("min_cutoff y d_cutoff deben ser > 0 y beta >= 0.")
        self.min_cutoff = float(min_cutoff)
        self.beta = float(beta)
        self.d_cutoff = float(d_cutoff)
        self._x = LowPassFilter()
        self._dx = LowPassFilter()
        self._last_t: float | None = None
        self._last_raw: float | None = None

    def apply(self, sample: float, t: float) -> float:
        """Filtra ``sample`` tomado en el instante ``t`` (segundos)."""

        if self._last_t is None or t <= self._last_t:
            # Primera muestra (o reloj no monótono): se inicializa sin filtrar.
            self._last_t = t
            self._last_raw = sample
            self._dx.reset()
            self._x.reset()
            return self._x.apply(sample, 1.0)

        period = t - self._last_t
        derivative = (sample - (self._last_raw or 0.0)) / period
        smoothed_derivative = self._dx.apply(derivative, smoothing_factor(period, self.d_cutoff))
        cutoff = self.min_cutoff + self.beta * abs(smoothed_derivative)
        value = self._x.apply(sample, smoothing_factor(period, cutoff))

        self._last_t = t
        self._last_raw = sample
        return value

    def reset(self) -> None:
        self._x.reset()
        self._dx.reset()
        self._last_t = None
        self._last_raw = None


class LandmarkFilter:
    """Aplica un One Euro independiente a cada coordenada de los 21 puntos."""

    def __init__(self, min_cutoff: float = 1.0, beta: float = 0.02, d_cutoff: float = 1.0) -> None:
        self.min_cutoff = min_cutoff
        self.beta = beta
        self.d_cutoff = d_cutoff
        self._filters: list[tuple[OneEuroFilter, OneEuroFilter, OneEuroFilter]] = []

    def apply(self, landmarks: Sequence[Point], t: float) -> list[Point]:
        if len(self._filters) != len(landmarks):
            self._filters = [
                tuple(OneEuroFilter(self.min_cutoff, self.beta, self.d_cutoff) for _ in range(3))
                for _ in landmarks
            ]  # type: ignore[misc]
        return [
            (fx.apply(x, t), fy.apply(y, t), fz.apply(z, t))
            for (fx, fy, fz), (x, y, z) in zip(self._filters, landmarks)
        ]

    def reset(self) -> None:
        self._filters = []


class NoiseMeter:
    """Mide el ruido cuadro a cuadro de la señal cruda y de la filtrada.

    El "jitter" es el valor RMS del desplazamiento de los puntos entre dos
    cuadros consecutivos. La reducción de ruido se expresa en decibeles:
    ``20 * log10(rms_crudo / rms_filtrado)``.
    """

    def __init__(self, window: int = 30) -> None:
        self._raw: deque[float] = deque(maxlen=window)
        self._filtered: deque[float] = deque(maxlen=window)
        self._prev_raw: list[Point] | None = None
        self._prev_filtered: list[Point] | None = None

    @staticmethod
    def _displacement(current: Sequence[Point], previous: Sequence[Point]) -> float:
        total = 0.0
        for (x1, y1, _), (x0, y0, _) in zip(current, previous):
            total += (x1 - x0) ** 2 + (y1 - y0) ** 2
        return math.sqrt(total / max(len(current), 1))

    def update(self, raw: Sequence[Point], filtered: Sequence[Point]) -> None:
        if self._prev_raw is not None and len(self._prev_raw) == len(raw):
            self._raw.append(self._displacement(raw, self._prev_raw))
            self._filtered.append(self._displacement(filtered, self._prev_filtered or filtered))
        self._prev_raw = list(raw)
        self._prev_filtered = list(filtered)

    def reset(self) -> None:
        self._raw.clear()
        self._filtered.clear()
        self._prev_raw = None
        self._prev_filtered = None

    @staticmethod
    def _rms(values: Sequence[float]) -> float:
        return math.sqrt(sum(v * v for v in values) / len(values)) if values else 0.0

    @property
    def raw_jitter(self) -> float:
        return self._rms(self._raw)

    @property
    def filtered_jitter(self) -> float:
        return self._rms(self._filtered)

    @property
    def reduction_db(self) -> float:
        raw, filtered = self.raw_jitter, self.filtered_jitter
        if raw <= 0 or filtered <= 0:
            return 0.0
        return 20.0 * math.log10(raw / filtered)
