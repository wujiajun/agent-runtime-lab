"""Read a paginated source lazily, one page at a time, only as far as needed."""

from collections.abc import Callable, Iterator, Sequence

type FetchPage[T] = Callable[[int], Sequence[T]]


def iter_pages[T](fetch_page: FetchPage[T]) -> Iterator[Sequence[T]]:
    """Yield pages 1, 2, 3, ... and stop at the first empty page."""
    i = 1
    while True:
        page = fetch_page(i)
        if not page:
            return
        yield page
        i += 1


def iter_items[T](fetch_page: FetchPage[T]) -> Iterator[T]:
    """Yield every item of every page, in order."""
    for page in iter_pages(fetch_page):
        yield from page
