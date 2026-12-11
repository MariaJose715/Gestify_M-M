"""Pruebas del formato de unidades de la página Red IoT."""

import pytest

from src.ui.iot_panel import format_bytes, format_rate


@pytest.mark.parametrize("bps,expected", [
    (0, "0 b/s"),
    (500, "500 b/s"),
    (1_500, "1.5 kb/s"),
    (2_500_000, "2.50 Mb/s"),
])
def test_format_rate(bps, expected):
    assert format_rate(bps) == expected


@pytest.mark.parametrize("count,expected", [
    (100, "100 B"),
    (1023, "1023 B"),
    (2048, "2.0 kB"),
    (3 * 1_048_576, "3.00 MB"),
])
def test_format_bytes(count, expected):
    assert format_bytes(count) == expected
