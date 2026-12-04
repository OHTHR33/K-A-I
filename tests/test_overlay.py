
from src.overlay import KrillionOverlay


def test_display_results(qapp):
    # create overlay
    window = KrillionOverlay()

    # display sample results
    window.display_results(
        "Name a chemical element",
        ["Hafnium", "Osmium"]
    )

    # check question
    assert window.question_label.text() == "Name a chemical element"

    # check answers
    assert window.answer_labels[0].text() == "1. Hafnium"
    assert window.answer_labels[1].text() == "2. Osmium"
    assert window.answer_labels[2].text() == "3. —"

    # check status
    assert window.status_label.text() == "Status: Answers ready"
