"""Pruebas de la detección de cámaras sin hardware real."""

from unittest.mock import MagicMock, patch

from src.camera import CameraWorker


def _fake_capture(available):
    created = []

    def factory(index, *_args):
        cap = MagicMock()
        cap.isOpened.return_value = index in available
        created.append(cap)
        return cap

    return factory, created


def test_list_cameras_returns_only_open_indices():
    factory, created = _fake_capture({0, 2})
    with patch("src.camera.cv2.VideoCapture", side_effect=factory):
        assert CameraWorker.list_cameras(max_index=4) == [0, 2]
    assert len(created) == 4
    for cap in created:
        cap.release.assert_called_once()


def test_list_cameras_without_devices():
    factory, created = _fake_capture(set())
    with patch("src.camera.cv2.VideoCapture", side_effect=factory):
        assert CameraWorker.list_cameras(max_index=3) == []
    assert all(cap.release.called for cap in created)


def test_list_cameras_survives_backend_errors():
    def factory(index, *_args):
        if index == 1:
            raise RuntimeError("backend no disponible")
        cap = MagicMock()
        cap.isOpened.return_value = True
        return cap

    with patch("src.camera.cv2.VideoCapture", side_effect=factory):
        assert CameraWorker.list_cameras(max_index=3) == [0, 2]
