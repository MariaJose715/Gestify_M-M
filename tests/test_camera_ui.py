"""Pruebas del ciclo de cámara sin crear una ventana ni usar hardware."""

import queue
from types import MethodType, SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

pytest.importorskip("customtkinter")
from src.main import GestifyApp
from src.camera import STATUS_ERROR


def make_app():
    app = SimpleNamespace(
        _closing=False, paused=False, _camera_scan_active=False,
        _last_error=None, _tick=0, _current_page="Operacion",
        worker=MagicMock(), frame_queue=queue.Queue(),
        status_queue=queue.Queue(), gesture_queue=queue.Queue(),
        _ui_queue=queue.Queue(),
    )
    for name in (
        "_flash", "_set_badge", "_clear_preview", "_display_frame",
        "_handle_gesture", "after", "_request_camera_permission",
        "camera_button", "gesture_chip", "m_gesture", "m_confidence",
        "stability_bar", "stability_label", "detect_button",
    ):
        setattr(app, name, MagicMock())
    for name in (
        "_clear_queues",
        "_can_process_camera_events",
        "_apply_status",
        "_poll",
    ):
        setattr(app, name, MethodType(getattr(GestifyApp, name), app))
    app.worker.accepts_events = True
    app.worker.capture_stalled = False
    return app


def test_detection_denied_does_not_start_scan():
    app = make_app()
    app.paused = True
    app.worker = None
    app._request_camera_permission.return_value = False
    with patch("src.main.threading.Thread") as thread:
        GestifyApp._detect_cameras(app)
    thread.assert_not_called()
    assert not app._camera_scan_active


def test_start_blocked_during_scan():
    app = make_app()
    app.paused = True
    app._camera_scan_active = True
    with patch("src.main.CameraWorker") as worker:
        GestifyApp.start_camera(app)
    worker.assert_not_called()


def test_pause_timeout_keeps_worker_and_blocks_restart():
    app = make_app()
    worker = app.worker
    worker.stop.return_value = False
    worker.is_alive.return_value = True
    GestifyApp.pause_camera(app)
    assert app.paused
    assert app.worker is worker
    with patch("src.main.CameraWorker") as new_worker:
        GestifyApp.start_camera(app)
    new_worker.assert_not_called()


def test_error_discards_queued_frames_and_gestures():
    app = make_app()
    app.status_queue.put({"state": STATUS_ERROR, "error": "Sin señal"})
    app.frame_queue.put(object())
    app.gesture_queue.put({"gesture": "Indice"})
    with patch("src.main.messagebox.showerror") as dialog:
        GestifyApp._poll(app)
    dialog.assert_called_once()
    assert app.paused
    app._display_frame.assert_not_called()
    app._handle_gesture.assert_not_called()
    assert app.frame_queue.empty() and app.gesture_queue.empty()


def test_late_events_discarded_before_error_status_arrives():
    app = make_app()
    app.worker.accepts_events = False
    app.frame_queue.put(object())
    app.gesture_queue.put({"gesture": "Indice"})
    GestifyApp._poll(app)
    app._display_frame.assert_not_called()
    app._handle_gesture.assert_not_called()


def test_active_capture_still_displays_frames_and_gestures():
    app = make_app()
    frame = object()
    event = {"gesture": "Indice"}
    app.frame_queue.put(frame)
    app.gesture_queue.put(event)
    GestifyApp._poll(app)
    app._display_frame.assert_called_once_with(frame)
    app._handle_gesture.assert_called_once_with(event)

def test_watchdog_blocks_late_events():
    app = make_app()
    app.worker.capture_stalled = True

    app.frame_queue.put(object())
    app.gesture_queue.put({"gesture": "Indice"})

    with patch("src.main.messagebox.showerror") as dialog:
        GestifyApp._poll(app)

    app.worker.request_stop.assert_called_once()
    dialog.assert_called_once()

    assert app.paused

    app._clear_preview.assert_called_once()
    app._display_frame.assert_not_called()
    app._handle_gesture.assert_not_called()

    assert app.frame_queue.empty()
    assert app.gesture_queue.empty()