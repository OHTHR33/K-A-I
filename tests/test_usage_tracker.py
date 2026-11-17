
from unittest.mock import Mock
from src.usage_tracker import UsageTracker


def test_initial_state():
    tracker = UsageTracker(max_requests=2)

    assert tracker.requests == 0
    assert tracker.can_request() is True


def test_request_limit():
    tracker = UsageTracker(max_requests=2)

    response = Mock()
    response.usage = None

    tracker.record_request(response)
    tracker.record_request(response)

    assert tracker.requests == 2
    assert tracker.can_request() is False


def test_token_tracking():
    tracker = UsageTracker()

    response = Mock()
    response.usage.input_tokens = 100
    response.usage.output_tokens = 50

    tracker.record_request(response)

    assert tracker.input_tokens == 100
    assert tracker.output_tokens == 50
