import pytest

from agent_runtime_lab.cli.replies import add_note, join_lines, render


def test_render_fills_named_fields() -> None:
    line = render("Order {order_id} is {status}", order_id="ORD-1001", status="paid")
    assert line == "Order ORD-1001 is paid"


def test_render_accepts_a_field_named_template() -> None:
    assert render("Template {template}", template="T-1") == "Template T-1"


def test_render_template_cannot_be_passed_by_keyword() -> None:
    with pytest.raises(TypeError):
        render(template="Order {order_id}", order_id="ORD-1001")  # pyright: ignore[reportCallIssue]


def test_join_lines_takes_any_number_of_lines() -> None:
    assert join_lines("a", "b", "c") == "a\nb\nc"
    assert join_lines() == ""


def test_join_lines_separator_is_keyword_only() -> None:
    assert join_lines("a", "b", sep=" | ") == "a | b"


def test_join_lines_accepts_an_unpacked_list() -> None:
    lines = ["a", "b"]
    assert join_lines(*lines) == "a\nb"


def test_add_note_without_a_list_starts_fresh_each_call() -> None:
    first = add_note("refund requested")
    second = add_note("address changed")
    assert first == ["refund requested"]
    assert second == ["address changed"]


def test_add_note_appends_to_the_given_list() -> None:
    notes = ["created"]
    result = add_note("paid", notes)
    assert result is notes
    assert notes == ["created", "paid"]
