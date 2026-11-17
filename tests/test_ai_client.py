from src.ai_client import validate_answers
from src.ai_client import get_cached_answers
from unittest.mock import Mock
from src.ai_client import generate_answers
from unittest.mock import Mock
import pytest
from src.ai_client import (validate_answers, get_cached_answers, generate_answers)
from src.usage_tracker import UsageTracker


def test_valid_answers():
    data = {
        "answers": ["Hafnium", "Osmium", "Rhenium"]
    }

    assert validate_answers(data) == [
        "Hafnium", "Osmium", "Rhenium"
    ]


def test_duplicate_answers():
    data = {
        "answers": ["Hafnium", "hafnium", "Osmium"]
    }

    assert validate_answers(data) == [
        "Hafnium", "Osmium"
    ]


def test_invalid_answers():
    data = {
        "answers": ["Hafnium", "", None, 123]
    }

    assert validate_answers(data) == ["Hafnium"]


def test_missing_answers():
    assert validate_answers({}) == []


# --------------

def test_cache_hit():
    cache = {
        "name a chemical element": ["Hafnium", "Osmium"]
    }

    result = get_cached_answers("Name a chemical element", cache)

    assert result == ["Hafnium", "Osmium"]
    


def test_cache_normalisation():
    cache = {
        "name a chemical element": ["Hafnium", "Osmium"]
    }

    result = get_cached_answers(
        "  NAME   A CHEMICAL ELEMENT  ",
        cache
    )

    assert result == ["Hafnium", "Osmium"]


def test_cache_miss():
    cache = {}

    result = get_cached_answers("Name a chemical element", cache)

    assert result is None

def test_generate_answers_uses_cache():
    # create a fake api client
    client = Mock()

    cache = {
        "name a chemical element": ["Hafnium", "Osmium"]
    }

    tracker = UsageTracker(max_requests=20)

    answers = generate_answers(
        client,
        "Name a chemical element",
        cache,
        tracker
    )

    assert answers == ["Hafnium", "Osmium"]

    # check api was not called
    client.responses.create.assert_not_called()

    # check no requests were counted
    assert tracker.requests == 0


def test_generate_answers_saves_cache():
    # create a fake api response
    client = Mock()
    client.responses.create.return_value.output_text = (
        '{"answers": ["Hafnium", "Osmium", "Rhenium"]}'
    )
    client.responses.create.return_value.usage = None

    cache = {}
    tracker = UsageTracker(max_requests=20)

    answers = generate_answers(
        client,
        "Name a chemical element",
        cache,
        tracker
    )

    assert answers == ["Hafnium", "Osmium", "Rhenium"]
    assert cache["name a chemical element"] == answers

    # check api was called once
    client.responses.create.assert_called_once()

    # check request was counted
    assert tracker.requests == 1


def test_generate_answers_request_limit():
    # create a fake api client
    client = Mock()

    cache = {}
    tracker = UsageTracker(max_requests=0)

    # check limit blocks new requests
    with pytest.raises(RuntimeError, match="API request limit reached"):
        generate_answers(
            client,
            "Name a chemical element",
            cache,
            tracker
        )

    # api should not be called
    client.responses.create.assert_not_called()


def test_generate_answers_cache_after_limit():
    # create a fake api client
    client = Mock()

    cache = {
        "name a chemical element": ["Hafnium", "Osmium"]
    }

    tracker = UsageTracker(max_requests=0)

    # cached answers should still work
    answers = generate_answers(
        client,
        "Name a chemical element",
        cache,
        tracker
    )

    assert answers == ["Hafnium", "Osmium"]

    # api should not be called
    client.responses.create.assert_not_called()
    assert tracker.requests == 0

