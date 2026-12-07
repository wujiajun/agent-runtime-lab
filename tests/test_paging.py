from collections.abc import Sequence
from itertools import islice

from agent_runtime_lab.paging import iter_items, iter_pages


class FakeApi:
    """Serves fixed pages, numbered from 1, and records every page requested."""

    def __init__(self, *pages: Sequence[str]) -> None:
        self.pages = pages
        self.requested: list[int] = []

    def fetch(self, page: int) -> Sequence[str]:
        self.requested.append(page)
        if page > len(self.pages):
            return []
        return self.pages[page - 1]


def test_pages_are_yielded_until_an_empty_page() -> None:
    api = FakeApi(["a", "b"], ["c"])
    assert list(iter_pages(api.fetch)) == [["a", "b"], ["c"]]
    assert api.requested == [1, 2, 3]


def test_items_are_flattened_across_pages() -> None:
    api = FakeApi(["a", "b"], ["c"])
    assert list(iter_items(api.fetch)) == ["a", "b", "c"]


def test_an_empty_source_yields_nothing() -> None:
    api = FakeApi()
    assert list(iter_items(api.fetch)) == []
    assert api.requested == [1]


def test_nothing_is_fetched_until_iteration_starts() -> None:
    api = FakeApi(["a", "b"], ["c"])
    items = iter_items(api.fetch)
    assert api.requested == []
    assert next(items) == "a"
    assert api.requested == [1]


def test_only_the_pages_needed_are_fetched() -> None:
    api = FakeApi(["a", "b"], ["c", "d"], ["e"])
    assert list(islice(iter_items(api.fetch), 3)) == ["a", "b", "c"]
    assert api.requested == [1, 2]


def test_a_generator_can_be_consumed_only_once() -> None:
    api = FakeApi(["a", "b"])
    items = iter_items(api.fetch)
    assert list(items) == ["a", "b"]
    assert list(items) == []
