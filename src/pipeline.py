from src.capture import capture_screen
from src.ocr import extract_question
from src.ai_client import generate_answers


def detect_question(region=None):
    # capture screen
    image_path = "krillion_capture.png"
    capture_screen(output_path=image_path, region=region)

    # extract question
    return extract_question(image_path)


def process_question(client, cache, tracker, region=None):
    # capture screen
    image_path = "krillion_capture.png"
    capture_screen(output_path=image_path, region=region)

    # extract question from screenshot
    question = extract_question(image_path)

    # skip if no question found
    if not question:
        return None, []

    # generate answers
    answers = generate_answers(
        client,
        question,
        cache,
        tracker
    )

    return question, answers
