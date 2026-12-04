
import sys
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton
)
from src.ai_client import create_client, generate_answers, get_cached_answers
from src.pipeline import detect_question
from src.usage_tracker import UsageTracker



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
        layout.addWidget(self.status_label)

        self.usage_label = QLabel("API requests: 0 / 20")
        layout.addWidget(self.usage_label)

        # button section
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

        # button functionality
        self.capture_button.clicked.connect(self.request_capture)
        self.yes_button.clicked.connect(self.approve_request)
        self.no_button.clicked.connect(self.reject_request)
        self.close_button.clicked.connect(self.close)

        layout.addStretch()
        self.setLayout(layout)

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
        # detect question
        self.status_label.setText("Status: Capturing...")

        question = detect_question()

        if not question:
            self.status_label.setText("Status: No question found")
            self.yes_button.setEnabled(False)
            self.no_button.setEnabled(False)
            return

        self.current_question = question
        self.question_label.setText(question)

        # check cache
        cached = get_cached_answers(question, self.cache)

        if cached is not None:
            self.display_results(question, cached)
            self.status_label.setText("Status: Loaded from cache")
            return

        # ask user before api call
        self.status_label.setText("Status: Send API request?")
        self.yes_button.setEnabled(True)
        self.no_button.setEnabled(True)


    
    def approve_request(self):
        if not self.current_question:
            return

        self.yes_button.setEnabled(False)
        self.no_button.setEnabled(False)

        self.status_label.setText("Status: Generating answers...")

        # create client when first needed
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

        self.display_results(self.current_question, answers)

        # update usage counter
        self.usage_label.setText(
            f"API requests: {self.tracker.requests} / "
            f"{self.tracker.max_requests}"
        )


    def reject_request(self):
        # skip api request
        self.status_label.setText("Status: Request cancelled")
        self.yes_button.setEnabled(False)
        self.no_button.setEnabled(False)

def main():
    app = QApplication(sys.argv)

    window = KrillionOverlay()

    # sample data for testing
    window.display_results(
        "Name a chemical element",
        [
            "Hafnium",
            "Osmium",
            "Rhenium",
            "Scandium",
            "Ytterbium"
        ]
    )

    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
