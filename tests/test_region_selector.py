import json
from unittest.mock import Mock, patch

from PySide6.QtCore import QPoint, QRectF, Qt

from src.region_selector import (
    map_region,
    load_region,
    RegionSelector
)


MONITOR = {
    "left": -1920,
    "top": 0,
    "width": 1920,
    "height": 1080
}


def test_reverse_drag():
    # check dragging backwards
    preview = QRectF(20, 30, 960, 540)

    result = map_region(
        QRectF(420, 230, -300, -100),
        preview,
        MONITOR
    )

    assert result == {
        "left": -1720,
        "top": 200,
        "width": 600,
        "height": 200
    }


def test_clip_edges():
    # check selection stays inside monitor
    preview = QRectF(20, 30, 960, 540)

    result = map_region(
        QRectF(0, 0, 1100, 700),
        preview,
        MONITOR
    )

    assert result == MONITOR


def test_saved_region():
    # fake saved settings
    settings = Mock()

    settings.value.return_value = json.dumps({
        "layout": [MONITOR],
        "region": MONITOR
    })

    # load saved region
    assert load_region(settings, [MONITOR]) == MONITOR

    # reject changed monitor layout
    assert load_region(settings, []) is None


def test_drag_preview(qtbot):
    # fake screen capture
    with patch("src.region_selector.mss.MSS") as capture:
        shot = capture.return_value.__enter__.return_value.grab.return_value

        shot.width = 1920
        shot.height = 1080
        shot.rgb = bytes(1920 * 1080 * 3)

        dialog = RegionSelector([MONITOR])

    qtbot.addWidget(dialog)
    dialog.show()

    view = dialog.preview
    view.repaint()

    start = view.rect().center()

    # simulate mouse drag
    qtbot.mousePress(
        view,
        Qt.MouseButton.LeftButton,
        pos=start
    )

    qtbot.mouseRelease(
        view,
        Qt.MouseButton.LeftButton,
        pos=start + QPoint(100, 80)
    )

    assert dialog.result() == 1
    assert dialog.region["left"] < 0
    assert dialog.region["width"] > 0


def test_overlay_capture(qtbot, monkeypatch):
    from src import overlay

    # fake saved region
    settings = Mock()

    settings.value.return_value = json.dumps({
        "layout": [MONITOR],
        "region": MONITOR
    })

    monkeypatch.setattr(
        overlay,
        "QSettings",
        lambda *args: settings
    )

    monkeypatch.setattr(
        overlay,
        "monitor_layout",
        lambda: [MONITOR]
    )

    # fake ocr results
    detect = Mock(
        side_effect=["Name a chemical element", None]
    )

    monkeypatch.setattr(
        overlay,
        "detect_question",
        detect
    )

    # fake api
    api = Mock()

    monkeypatch.setattr(
        overlay,
        "generate_answers",
        api
    )

    window = overlay.KrillionOverlay()
    qtbot.addWidget(window)

    # capture question
    window.capture_button.click()

    detect.assert_called_once_with(region=MONITOR)

    assert window.yes_button.isEnabled()

    # reject api request
    window.no_button.click()

    # simulate missing question
    window.capture_button.click()

    assert not window.yes_button.isEnabled()
    assert window.current_question is None

    # no paid requests
    api.assert_not_called()