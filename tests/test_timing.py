import pytest

from agent_runtime_lab.timing import Clock, Timer, timed


def fake_clock(*readings: float) -> Clock:
    """A clock that returns the given readings in order, one per call."""
    return iter(readings).__next__


def test_timer_measures_the_body() -> None:
    with Timer(clock=fake_clock(10.0, 12.5)) as timer:
        pass
    assert timer.elapsed == 2.5


def test_elapsed_is_none_until_the_block_ends() -> None:
    with Timer(clock=fake_clock(10.0, 12.5)) as timer:
        assert timer.elapsed is None
    assert timer.elapsed == 2.5


def test_timer_records_and_does_not_swallow_an_exception() -> None:
    timer = Timer(clock=fake_clock(1.0, 4.0))
    with pytest.raises(ValueError, match="boom"), timer:
        raise ValueError("boom")
    assert timer.elapsed == 3.0


def test_timer_works_with_the_real_clock() -> None:
    with Timer() as timer:
        pass
    assert timer.elapsed is not None
    assert timer.elapsed >= 0


def test_timed_stores_the_duration_under_its_label() -> None:
    durations: dict[str, float] = {}
    with timed("llm_call", durations, clock=fake_clock(5.0, 5.75)):
        pass
    assert durations == {"llm_call": 0.75}


def test_timed_records_and_does_not_swallow_an_exception() -> None:
    durations: dict[str, float] = {}
    with (
        pytest.raises(ValueError, match="tool failed"),
        timed("tool_call", durations, clock=fake_clock(1.0, 3.0)),
    ):
        raise ValueError("tool failed")
    assert durations == {"tool_call": 2.0}
