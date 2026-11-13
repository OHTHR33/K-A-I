from src.ocr import extract_question


def test_short_question():
    result = extract_question("captures/small.png")

    assert result == "Name a chemical element"

def test_medium_question():
    result = extract_question("captures/medium.png")

    assert result == "Name a way a batter can reach first base"

def test_large_question():
    result = extract_question("captures/large.png")

    assert result == "Name a type of calculator (a kind, not a specific model)"