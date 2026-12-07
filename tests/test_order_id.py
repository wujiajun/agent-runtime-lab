import pytest

from agent_runtime_lab.domain import find_order_id


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        pytest.param("Where is my order ORD-1001?", "ORD-1001", id="in-a-question"),
        pytest.param("Status of ORD-2002 please", "ORD-2002", id="another-id"),
        pytest.param("my order is ord-1001", "ORD-1001", id="lower-case"),
        pytest.param("I want a refund", None, id="no-id"),
    ],
)
def test_find_order_id(text: str, expected: str | None) -> None:
    assert find_order_id(text) == expected
