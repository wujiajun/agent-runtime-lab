from agent_runtime_lab.domain import find_order_id


def test_finds_an_order_id_in_a_sentence() -> None:
    assert find_order_id("Where is my order ORD-1001?") == "ORD-1001"


def test_finds_a_different_order_id() -> None:
    assert find_order_id("Status of ORD-2002 please") == "ORD-2002"


def test_lower_case_order_id_is_normalized() -> None:
    assert find_order_id("my order is ord-1001") == "ORD-1001"


def test_returns_none_when_no_order_id_mentioned() -> None:
    assert find_order_id("I want a refund") is None
