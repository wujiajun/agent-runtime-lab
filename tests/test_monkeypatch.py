import time

import pytest

from agent_runtime_lab.timing import Timer


def test_monkeypatch_replaces_an_attribute_and_undoes_it(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    original = time.perf_counter
    monkeypatch.setattr(time, "perf_counter", lambda: 42.0)
    assert time.perf_counter() == 42.0
    monkeypatch.undo()
    assert time.perf_counter is original


def test_a_default_argument_is_not_reached_by_monkeypatch(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    readings = iter([10.0, 12.5])
    monkeypatch.setattr(time, "perf_counter", readings.__next__)
    with Timer() as timer:
        pass
    assert timer.elapsed != 2.5
    assert next(readings) == 10.0
