import pytest
from src.capture import capture_region

def test_negative_width():
    with pytest.raises(ValueError):
        capture_region(100, 100, -800, 200)

def test_zero_height():
    with pytest.raises(ValueError):
        capture_region(100, 100, 800, 0)

def test_string_coordinates():
    with pytest.raises(TypeError):
        capture_region("100", 100, 800, 200)

def test_decimal_width():
    with pytest.raises(TypeError):
        capture_region(100, 100, 800.5, 200)

def test_boolean_coordinates():
    with pytest.raises(TypeError):
        capture_region(True, 100, 800, 200)

        