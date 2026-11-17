from unittest.mock import Mock, patch
from src.pipeline import process_question


@patch("src.pipeline.generate_answers")
@patch("src.pipeline.extract_question")
@patch("src.pipeline.capture_screen")
def test_pipeline_success(mock_capture, mock_ocr, mock_ai):
    # fake ocr and ai responses
    mock_ocr.return_value = "Name a chemical element"
    mock_ai.return_value = ["Hafnium", "Osmium"]

    client = Mock()
    cache = {}
    tracker = Mock()

    question, answers = process_question(
        client, cache, tracker
    )

    assert question == "Name a chemical element"
    assert answers == ["Hafnium", "Osmium"]

    mock_capture.assert_called_once()
    mock_ocr.assert_called_once()
    mock_ai.assert_called_once_with(
        client, question, cache, tracker
    )


@patch("src.pipeline.generate_answers")
@patch("src.pipeline.extract_question")
@patch("src.pipeline.capture_screen")
def test_pipeline_no_question(mock_capture, mock_ocr, mock_ai):
    # simulate no question detected
    mock_ocr.return_value = None

    client = Mock()
    cache = {}
    tracker = Mock()

    question, answers = process_question(
        client, cache, tracker
    )

    assert question is None
    assert answers == []

    # no question means no api call
    mock_ai.assert_not_called()
