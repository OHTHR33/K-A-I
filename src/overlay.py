import json
import sys

from PySide6.QtCore import Qt, QSettings, QTimer
from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton
)

from src.ai_client import (
    create_client,
    generate_answers,
    get_cached_answers
)

from src.pipeline import detect_question
from src.usage_tracker import UsageTracker
from src.region_selector import (
    RegionSelector,
    load_region,
    monitor_layout
)


class KrillionOverlay(QWidget):
    def __init__(self):
        super().__init__()

        # window settings
        self.setWindowTitle("Krillion AI")
        self.resize(380, 400)
        self.setMinimumSize(350, 350)

        self.setWindowFlags(
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Window
        )

        # backend setup
        self.client = None
        self.cache = {}
        self.tracker = UsageTracker(max_requests=20)
        self.current_question = None

        # region settings
        self.settings = QSettings("KAI", "KrillionOverlay")
        self.region = None

        # main layout
        layout = QVBoxLayout()
        layout.setSpacing(12)

        # heading
        heading = QLabel("Krillion AI Assistant")
        heading.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(heading)

        # question section
        question_title = QLabel("Detected Question:")
        layout.addWidget(question_title)

        self.question_label = QLabel("Waiting for question...")
        self.question_label.setWordWrap(True)
        self.question_label.setTextFormat(Qt.TextFormat.PlainText)

        layout.addWidget(self.question_label)

        # answer section
        answer_title = QLabel("Suggested Answers:")
        layout.addWidget(answer_title)

        self.answer_labels = []

        for i in range(5):
            label = QLabel(f"{i + 1}. —")
            label.setWordWrap(True)

            layout.addWidget(label)
            self.answer_labels.append(label)

        # status section
        self.status_label = QLabel("Status: Ready")
        self.status_label.setWordWrap(True)
        layout.addWidget(self.status_label)

        self.usage_label = QLabel("API requests: 0 / 20")
        layout.addWidget(self.usage_label)

        # select region button
        self.select_button = QPushButton("Select Region")
        self.select_button.clicked.connect(self.select_region)

        layout.addWidget(self.select_button)

        # control buttons
        button_layout = QHBoxLayout()

        self.capture_button = QPushButton("Capture Screen")
        self.yes_button = QPushButton("Yes")
        self.no_button = QPushButton("No")
        self.close_button = QPushButton("Close")

        # keep buttons off until a question is found
        self.yes_button.setEnabled(False)
        self.no_button.setEnabled(False)

        button_layout.addWidget(self.capture_button)
        button_layout.addWidget(self.yes_button)
        button_layout.addWidget(self.no_button)
        button_layout.addWidget(self.close_button)

        layout.addLayout(button_layout)

        # connect buttons
        self.capture_button.clicked.connect(self.request_capture)
        self.yes_button.clicked.connect(self.approve_request)
        self.no_button.clicked.connect(self.reject_request)
        self.close_button.clicked.connect(self.close)

        layout.addStretch()
        self.setLayout(layout)

        # load previous region
        self.restore_region()

    def restore_region(self):
        # check for saved coords
        try:
            self.monitors = monitor_layout()
            self.region = load_region(
                self.settings,
                self.monitors
            )

        except Exception:
            self.region = None

        self.capture_button.setEnabled(
            self.region is not None
        )

        if self.region:
            self.status_label.setText("Status: Region loaded")
        else:
            self.status_label.setText(
                "Status: Select a region first"
            )

    def clear_results(self):
        # clear previous question and answers
        self.current_question = None

        self.yes_button.setEnabled(False)
        self.no_button.setEnabled(False)

        self.question_label.setText("Waiting for question...")

        for i, label in enumerate(self.answer_labels, 1):
            label.setText(f"{i}. —")

    def select_region(self):
        self.clear_results()

        # hide overlay before taking ss
        self.setWindowOpacity(0)

        self.select_button.setEnabled(False)
        self.capture_button.setEnabled(False)

        QTimer.singleShot(180, self.open_selector)

    def open_selector(self):
        try:
            monitors = monitor_layout()

            selector = RegionSelector(monitors, self)

            if selector.exec():
                self.region = selector.region
                self.monitors = monitors

                # save selected coords
                self.settings.setValue(
                    "selection",
                    json.dumps({
                        "layout": monitors,
                        "region": self.region
                    })
                )

                self.settings.sync()

                self.status_label.setText(
                    "Status: Region selected"
                )

            else:
                self.status_label.setText(
                    "Status: Selection cancelled"
                )

            selector.deleteLater()

        except Exception as error:
            self.status_label.setText(
                f"Selection failed. {error}"
            )

        finally:
            # show overlay again
            self.setWindowOpacity(1)

            self.select_button.setEnabled(True)
            self.capture_button.setEnabled(
                self.region is not None
            )

            self.activateWindow()

    def display_results(self, question, answers):
        # update question
        self.question_label.setText(question)

        # update answers
        for i, label in enumerate(self.answer_labels):
            if i < len(answers):
                label.setText(f"{i + 1}. {answers[i]}")
            else:
                label.setText(f"{i + 1}. —")

        self.status_label.setText("Status: Answers ready")

    def request_capture(self):
        self.clear_results()

        if not self.region:
            return

        self.status_label.setText("Status: Capturing...")

        try:
            # check if monitors changed
            if monitor_layout() != self.monitors:
                self.region = None
                self.capture_button.setEnabled(False)

                self.status_label.setText(
                    "Display changed. Select the region again."
                )
                return

            # capture selected region
            question = detect_question(region=self.region)

        except Exception as error:
            self.status_label.setText(
                f"Capture failed. {error}"
            )
            return

        if not question:
            self.status_label.setText(
                "Status: No question found"
            )
            return

        self.current_question = question
        self.question_label.setText(question)

        # check cache
        cached = get_cached_answers(question, self.cache)

        if cached is not None:
            self.display_results(question, cached)

            self.status_label.setText(
                "Status: Loaded from cache"
            )
            return

        # ask before api call
        self.status_label.setText(
            "Status: Send API request?"
        )

        self.yes_button.setEnabled(True)
        self.no_button.setEnabled(True)

    def approve_request(self):
        if not self.current_question:
            return

        self.yes_button.setEnabled(False)
        self.no_button.setEnabled(False)

        self.status_label.setText(
            "Status: Generating answers..."
        )

        # create client when needed
        if self.client is None:
            self.client = create_client().with_options(
                max_retries=0,
                timeout=20.0
            )

        answers = generate_answers(
            self.client,
            self.current_question,
            self.cache,
            self.tracker
        )

        self.display_results(
            self.current_question,
            answers
        )

        # update usage counter
        self.usage_label.setText(
            f"API requests: {self.tracker.requests} / "
            f"{self.tracker.max_requests}"
        )

    def reject_request(self):
        # skip api request
        self.status_label.setText(
            "Status: Request cancelled"
        )

        self.yes_button.setEnabled(False)
        self.no_button.setEnabled(False)


def main():
    app = QApplication(sys.argv)

    window = KrillionOverlay()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()