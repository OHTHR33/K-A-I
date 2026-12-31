import json
from math import ceil, floor

import mss
from PySide6.QtCore import QRectF, Qt, QTimer
from PySide6.QtGui import QColor, QImage, QPainter, QPen
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QLabel,
    QVBoxLayout,
    QWidget
)


def monitor_layout():
    # get connected monitors
    with mss.MSS() as sct:
        return [
            {k: m[k] for k in ("left", "top", "width", "height")}
            for m in sct.monitors[1:]
        ]


def map_region(rect, preview, monitor):
    # map the selection back to mss coords
    rect = rect.normalized().intersected(preview)

    if rect.isEmpty():
        return None

    sx = monitor["width"] / preview.width()
    sy = monitor["height"] / preview.height()

    x = max(0, floor((rect.left() - preview.left()) * sx))
    y = max(0, floor((rect.top() - preview.top()) * sy))

    end_x = min(
        monitor["width"],
        ceil((rect.right() - preview.left()) * sx)
    )

    end_y = min(
        monitor["height"],
        ceil((rect.bottom() - preview.top()) * sy)
    )

    return {
        "left": monitor["left"] + x,
        "top": monitor["top"] + y,
        "width": end_x - x,
        "height": end_y - y
    }


def load_region(settings, monitors):
    # load saved region
    try:
        saved = json.loads(settings.value("selection", "null"))

        # check if monitor layout changed
        if not isinstance(saved, dict) or saved.get("layout") != monitors:
            return None

        region = saved["region"]

        if not isinstance(region, dict) or set(region) != {
            "left", "top", "width", "height"
        }:
            return None

        # check coords are valid
        if any(type(v) is not int for v in region.values()):
            return None

        rect = QRectF(
            region["left"],
            region["top"],
            region["width"],
            region["height"]
        )

        # check region fits inside a monitor
        for m in monitors:
            screen = QRectF(
                m["left"],
                m["top"],
                m["width"],
                m["height"]
            )

            if rect.isValid() and screen.contains(rect):
                return region

    except (ValueError, TypeError, KeyError, OverflowError):
        pass

    return None


class Preview(QWidget):
    def __init__(self, dialog):
        super().__init__(dialog)

        self.dialog = dialog
        self.image = QImage()
        self.start = None

        self.setCursor(Qt.CursorShape.CrossCursor)
        self.setMinimumSize(320, 180)

    def image_rect(self):
        # fit ss inside preview
        w = self.image.width()
        h = self.image.height()

        scale = min(self.width() / w, self.height() / h)

        return QRectF(
            (self.width() - w * scale) / 2,
            (self.height() - h * scale) / 2,
            w * scale,
            h * scale
        )

    def paintEvent(self, event):
        painter = QPainter(self)

        # preview background
        painter.fillRect(self.rect(), QColor("#111827"))

        if not self.image.isNull():
            painter.drawImage(self.image_rect(), self.image)

            # darken unselected area
            painter.fillRect(
                self.image_rect(),
                QColor(0, 0, 0, 65)
            )

            if self.start is not None:
                box = QRectF(
                    self.start, self.end
                ).normalized().intersected(self.image_rect())

                # show selected area
                painter.setClipRect(box)
                painter.drawImage(self.image_rect(), self.image)
                painter.setClipping(False)

                # draw selection border
                painter.setPen(QPen(QColor("#38e8cc"), 2))
                painter.drawRect(box)

        painter.end()

    def mousePressEvent(self, event):
        # start selection
        if event.button() == Qt.MouseButton.LeftButton:
            if not self.image.isNull():
                if self.image_rect().contains(event.position()):
                    self.start = self.end = event.position()

    def mouseMoveEvent(self, event):
        # update selection while dragging
        if self.start is not None:
            self.end = event.position()
            self.update()

    def mouseReleaseEvent(self, event):
        # finish selection
        if self.start is None:
            return

        if event.button() != Qt.MouseButton.LeftButton:
            return

        box = QRectF(
            self.start,
            event.position()
        ).normalized().intersected(self.image_rect())

        self.start = None
        self.update()

        # ignore tiny selections
        if box.width() < 10 or box.height() < 10:
            self.dialog.hint.setText(
                "Selection too small. Drag again or press Esc."
            )
            return

        # get actual screen coords
        self.dialog.region = map_region(
            box,
            self.image_rect(),
            self.dialog.monitor
        )
        
        self.dialog.accept()


class RegionSelector(QDialog):
    def __init__(self, monitors, parent=None):
        super().__init__(parent)

        self.setWindowTitle("Select question area")
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint)

        self.monitors = monitors
        self.region = None

        layout = QVBoxLayout(self)

        # monitor dropdown
        self.combo = QComboBox()

        for i, m in enumerate(monitors, 1):
            self.combo.addItem(
                f"Monitor {i} - {m['width']} x {m['height']}"
            )

        self.hint = QLabel()
        self.hint.setWordWrap(True)

        self.preview = Preview(self)

        layout.addWidget(self.combo)
        layout.addWidget(self.hint)
        layout.addWidget(self.preview)

        self.resize(960, 640)

        self.combo.currentIndexChanged.connect(
            self.switch_monitor
        )

        self.refresh(0)

    def switch_monitor(self, index):
        # keep selector out of next ss
        self.combo.setEnabled(False)
        self.preview.setEnabled(False)

        self.setWindowOpacity(0)

        QTimer.singleShot(
            180,
            lambda: self.refresh(index) if self.isVisible() else None
        )

    def refresh(self, index):
        self.monitor = self.monitors[index]
        self.preview.start = None

        try:
            # keep full ss in memory
            with mss.MSS() as sct:
                shot = sct.grab(self.monitor)

                self.preview.image = QImage(
                    shot.rgb,
                    shot.width,
                    shot.height,
                    shot.width * 3,
                    QImage.Format.Format_RGB888
                ).copy()

            self.hint.setText(
                "Drag around PROMPT, the question and footer. "
                "Release to save. Esc cancels."
            )

        except Exception as error:
            self.preview.image = QImage()
            self.hint.setText(f"Preview failed. {error}")

        finally:
            self.preview.update()
            self.setWindowOpacity(1)

            self.combo.setEnabled(True)
            self.preview.setEnabled(True)