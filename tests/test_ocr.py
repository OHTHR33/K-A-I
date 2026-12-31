from pathlib import Path

from src.ocr import extract_question, identify_question_block


# get the test images folder
FIXTURES = Path(__file__).resolve().parent / "fixtures"


def test_short_question():
    result = extract_question(FIXTURES / "small.png")

    assert result == "Name a chemical element"

def test_medium_question():
    result = extract_question(FIXTURES / "medium.png")

    assert result == "Name a way a batter can reach first base"

def test_large_question():
    result = extract_question(FIXTURES / "large.png")

    assert result == "Name a type of calculator (a kind, not a specific model)"

def test_blank_image():
    result = extract_question(FIXTURES / "blank.png")

    assert result is None

def test_header_without_question():
    result = extract_question(FIXTURES / "header_only.png")

    assert result is None

def test_footer_without_question():
    result = extract_question(FIXTURES / "footer_only.png")

    assert result is None



def test_question_split_across_blocks():
    blocks = {
        1: [
            {"text": "PROMPT", "height": 9, "top": 20},
            {"text": "4", "height": 9, "top": 20},
        ],
        2: [
            {"text": "Name", "height": 23, "top": 51},
            {"text": "a", "height": 16, "top": 58},
            {"text": "fictional", "height": 23, "top": 51},
            {"text": "character", "height": 23, "top": 51},
        ],
        3: [
            {"text": "from", "height": 23, "top": 90},
            {"text": "a", "height": 16, "top": 97},
            {"text": "film", "height": 23, "top": 90},
        ],
        4: [
            {"text": "rarer", "height": 8, "top": 140},
            {"text": "deeper", "height": 8, "top": 140},
        ],
    }

    # Ultimately, both question blocks must be selected
    result = identify_question_block(blocks)

    assert result == [2, 3]


def test_unwanted_large_text():
    blocks = {
        1: [
            {"text": "PROMPT", "height": 9, "top": 20},
            {"text": "3", "height": 9, "top": 20},
            {"text": "OF", "height": 9, "top": 20},
            {"text": "7", "height": 9, "top": 20}
        ],
        2: [
            {"text": "Name", "height": 23, "top": 51},
            {"text": "a", "height": 16, "top": 58},
            {"text": "country", "height": 23, "top": 51},
            {"text": "in", "height": 23, "top": 51},
            {"text": "Europe", "height": 23, "top": 51}
        ],
        3: [
            {"text": "rarer", "height": 8, "top": 100},
            {"text": "answers", "height": 8, "top": 100},
            {"text": "sink", "height": 8, "top": 100},
            {"text": "deeper", "height": 8, "top": 100}
        ],
        4: [
            {"text": "ROUND", "height": 26, "top": 180},
            {"text": "COMPLETE", "height": 26, "top": 180}
        ]
    }

    result = identify_question_block(blocks)

    assert result == [2]


def test_question_missing_header():
    result = extract_question(FIXTURES / "president.png")

    assert result == (
        "Name a U.S. president who served in the military "
        "(militia, reserves and home guards count)"
    )