import ctypes
import os
import sys
import tempfile
from pathlib import Path

import pytesseract
from dotenv import dotenv_values
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication, QMessageBox

from src.overlay import KrillionOverlay


class DesktopOverlay(KrillionOverlay):
    def request_capture(self):
        super().request_capture()

        # disable api requests if no key is found
        if self.yes_button.isEnabled() and not os.getenv("OPENAI_API_KEY"):
            self.yes_button.setDisabled(True)
            self.status_label.setText(
                "Add your key to .env and restart for AI answers."
            )


def main():
    # get app directory
    root = Path(__file__).resolve().parent

    # check if running as an exe
    frozen = getattr(sys, "frozen", False)

    folder = Path(sys.executable).parent if frozen else root

    check = "--smoke-test" in sys.argv

    # set windows taskbar id
    if sys.platform == "win32":
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
            "KAI.Overlay.1"
        )

    app = QApplication(sys.argv)

    # load custom icon
    icon = QIcon(str(root / "assets" / "K-A-I.ico"))
    app.setWindowIcon(icon)

    # use bundled tesseract
    if frozen:
        ocr = root / "ocr"

        pytesseract.pytesseract.tesseract_cmd = str(
            ocr / "tesseract.exe"
        )

        os.environ["TESSDATA_PREFIX"] = str(ocr / "tessdata")

    # test build without making api calls
    if check:
        try:
            if icon.pixmap(32, 32).isNull():
                return 2

            if "eng" not in pytesseract.get_languages(config=""):
                return 3

            window = DesktopOverlay()
            window.show()

            app.processEvents()

            window.close()
            return 0

        except Exception:
            return 4

    # load users own api key
    key = (
        dotenv_values(
            folder / ".env",
            interpolate=False
        ).get("OPENAI_API_KEY") or ""
    ).strip()

    os.environ["OPENAI_API_KEY"] = key

    window = DesktopOverlay()

    # warn user if api key is missing
    if not key:
        QMessageBox.information(
            window,
            "K-A-I setup",
            "OCR works without an API key. "
            "For AI answers, copy .env.example to .env "
            "beside K-A-I.exe, add your own key and restart."
        )

    # keep screenshots out of the app folder
    previous = Path.cwd()

    with tempfile.TemporaryDirectory(prefix="KAI-") as temp:
        os.chdir(temp)

        try:
            window.show()
            return app.exec()

        finally:
            os.chdir(previous)


if __name__ == "__main__":
    sys.exit(main())