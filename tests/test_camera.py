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


def test_error_blocks_new_events_before_status_is_consumed():
    import queue
    from src.camera import STATUS_ERROR

    worker = CameraWorker(queue.Queue(), queue.Queue(), queue.Queue())
    with patch.object(worker, "is_alive", return_value=True):
        assert worker.accepts_events
        worker._publish_error("Sin señal")
        assert not worker.accepts_events
        assert worker.status_queue.get_nowait()["state"] == STATUS_ERROR
        worker._publish_error("Otro error")
        assert worker.status_queue.empty()


def test_stop_timeout_does_not_release_capture_from_caller():
    import queue

    worker = CameraWorker(queue.Queue(), queue.Queue(), queue.Queue())
    worker._cap = MagicMock()
    with patch.object(worker, "is_alive", return_value=True), patch.object(worker, "join") as join:
        assert worker.stop(timeout=0.01) is False
        join.assert_called_once_with(timeout=0.01)
        worker._cap.release.assert_not_called()
        assert not worker.accepts_events


def test_cancel_during_open_releases_capture_once():
    import queue

    worker = CameraWorker(queue.Queue(), queue.Queue(), queue.Queue())
    cap = MagicMock()

    def open_then_cancel():
        worker._stop_event.set()
        return cap

    with patch("src.camera.HandTracker"), patch.object(worker, "_open_capture", side_effect=open_then_cancel):
        worker.run()
    cap.release.assert_called_once()
    cap.read.assert_not_called()
    assert worker.frame_queue.empty()
    assert worker.gesture_queue.empty()

def test_watchdog_timeout():
    import queue

    worker = CameraWorker(
        queue.Queue(),
        queue.Queue(),
        queue.Queue(),
    )

    with patch.object(
        worker, "is_alive", return_value=True
    ), patch(
        "src.camera.time.monotonic", return_value=10.0
    ):
        # La cámara todavía no ha iniciado.
        assert not worker.capture_stalled

        # Han transcurrido 1,9 segundos.
        worker._last_frame_at = 8.1
        assert not worker.capture_stalled

        # Han transcurrido 2 segundos.
        worker._last_frame_at = 8.0
        assert worker.capture_stalled

        # Una cámara detenida no debe generar nuevas alertas.
        worker.request_stop()
        assert not worker.capture_stalled