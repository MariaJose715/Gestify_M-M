"""Pruebas del procesamiento de señal de landmarks (filtro One Euro)."""

import math
import random

import pytest

from src.signal_filter import (
    LandmarkFilter,
    LowPassFilter,
    NoiseMeter,
    OneEuroFilter,
    smoothing_factor,
)

FS = 15.0  # Hz, tasa típica de la cámara
TE = 1.0 / FS


def test_smoothing_factor_matches_rc_formula():
    tau = 1.0 / (2 * math.pi * 1.0)
    assert smoothing_factor(TE, 1.0) == pytest.approx(1.0 / (1.0 + tau / TE))


def test_smoothing_factor_grows_with_cutoff():
    assert smoothing_factor(TE, 5.0) > smoothing_factor(TE, 1.0)


@pytest.mark.parametrize("period,cutoff", [(0, 1.0), (TE, 0), (-1, 1.0)])
def test_smoothing_factor_rejects_invalid_values(period, cutoff):
    with pytest.raises(ValueError):
        smoothing_factor(period, cutoff)


def test_low_pass_first_sample_passes_through():
    lp = LowPassFilter()
    assert lp.apply(3.0, 0.2) == 3.0
    assert lp.apply(4.0, 0.5) == pytest.approx(3.5)


def test_one_euro_constant_signal_is_unchanged():
    f = OneEuroFilter()
    out = [f.apply(0.5, n * TE) for n in range(30)]
    assert all(v == pytest.approx(0.5) for v in out)


def test_one_euro_reduces_noise_on_static_hand():
    rng = random.Random(7)
    f = OneEuroFilter(min_cutoff=1.0, beta=0.02)
    raw = [0.5 + rng.gauss(0, 0.01) for _ in range(200)]
    filtered = [f.apply(x, n * TE) for n, x in enumerate(raw)]
    def std(values):
        m = sum(values) / len(values)
        return math.sqrt(sum((v - m) ** 2 for v in values) / len(values))
    assert std(filtered[20:]) < 0.5 * std(raw[20:])


def test_one_euro_follows_step_change():
    f = OneEuroFilter(min_cutoff=1.0, beta=0.5)
    for n in range(10):
        f.apply(0.0, n * TE)
    value = 0.0
    for n in range(10, 25):
        value = f.apply(1.0, n * TE)
    assert value > 0.9  # converge en ~1 s sin retardo excesivo


def test_one_euro_reset_and_non_monotonic_time():
    f = OneEuroFilter()
    f.apply(0.0, 1.0)
    assert f.apply(5.0, 0.5) == 5.0  # reloj hacia atrás: reinicia
    f.reset()
    assert f.apply(2.0, 0.0) == 2.0


def test_one_euro_rejects_invalid_parameters():
    with pytest.raises(ValueError):
        OneEuroFilter(min_cutoff=0)
    with pytest.raises(ValueError):
        OneEuroFilter(beta=-1)


def test_landmark_filter_keeps_shape():
    lf = LandmarkFilter()
    points = [(i / 21, 0.5, 0.0) for i in range(21)]
    out = lf.apply(points, 0.0)
    assert len(out) == 21 and all(len(p) == 3 for p in out)
    assert out[3] == pytest.approx(points[3])


def test_noise_meter_reports_positive_reduction():
    rng = random.Random(3)
    lf, meter = LandmarkFilter(), NoiseMeter(window=60)
    for n in range(120):
        raw = [(0.5 + rng.gauss(0, 0.01), 0.5 + rng.gauss(0, 0.01), 0.0) for _ in range(21)]
        meter.update(raw, lf.apply(raw, n * TE))
    assert meter.filtered_jitter < meter.raw_jitter
    assert meter.reduction_db > 3.0


def test_noise_meter_empty_and_reset():
    meter = NoiseMeter()
    assert meter.reduction_db == 0.0
    pts = [(0.1, 0.1, 0.0)] * 21
    meter.update(pts, pts)
    meter.reset()
    assert meter.raw_jitter == 0.0
