
import pytest

from app.graph import invoke_with_retry


class TemporaryFailureModel:

    def __init__(self):
        self.calls = 0

    def invoke(self, messages):

        self.calls += 1

        if self.calls == 1:
            raise TimeoutError("Temporary timeout")

        return "success"


class PermanentFailureModel:

    def __init__(self):
        self.calls = 0

    def invoke(self, messages):

        self.calls += 1

        raise ValueError("Permanent error")


def test_retry_succeeds_after_temporary_failure():

    model = TemporaryFailureModel()

    result = invoke_with_retry(
        model,
        ["test message"]
    )

    assert result == "success"
    assert model.calls == 2


def test_retry_stops_after_max_attempts():

    model = PermanentFailureModel()

    with pytest.raises(ValueError):
        invoke_with_retry(
            model,
            ["test message"]
        )

    assert model.calls == 1


def test_retry_does_not_continue_after_max_attempts():

    model = TemporaryFailureModel()

    # A model that always times out.
    class AlwaysTimeout:
        def __init__(self):
            self.calls = 0

        def invoke(self, messages):
            self.calls += 1
            raise TimeoutError("Still unavailable")

    model = AlwaysTimeout()

    with pytest.raises(TimeoutError):
        invoke_with_retry(
            model,
            ["test message"],
            max_attempts=2
        )

    assert model.calls == 2
