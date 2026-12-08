import io
import logging
import re
from collections.abc import Iterator
from decimal import Decimal

import pytest

from agent_runtime_lab.adapters.in_memory import InMemoryOrderLookup
from agent_runtime_lab.application.refunds import RefundRequest, decide_refund
from agent_runtime_lab.domain import OrderStatus
from agent_runtime_lab.log_setup import HANDLER_NAME, configure_logging

SECRET = "test-key-123"
REQUEST = RefundRequest(
    order_id="ORD-1001",
    amount=Decimal("10.50"),
    currency="CAD",
    reason="Arrived damaged",
)
LINE = re.compile(
    r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},\d{3} INFO agent_runtime_lab\.demo hello$"
)


@pytest.fixture(autouse=True)
def restore_root_logger() -> Iterator[None]:
    """Undo whatever configure_logging did to the root logger."""
    root = logging.getLogger()
    level = root.level
    yield
    for handler in list(root.handlers):
        if handler.name == HANDLER_NAME:
            root.removeHandler(handler)
    root.setLevel(level)


def test_a_line_has_time_level_logger_and_message() -> None:
    stream = io.StringIO()
    configure_logging(stream=stream)
    logging.getLogger("agent_runtime_lab.demo").info("hello")
    assert LINE.match(stream.getvalue().rstrip("\n"))


def test_records_below_the_level_are_dropped() -> None:
    stream = io.StringIO()
    configure_logging("WARNING", stream=stream)
    logger = logging.getLogger("agent_runtime_lab.demo")
    logger.info("dropped")
    logger.warning("kept")
    assert "dropped" not in stream.getvalue()
    assert "kept" in stream.getvalue()


def test_configuring_twice_does_not_duplicate_lines() -> None:
    stream = io.StringIO()
    configure_logging(stream=stream)
    configure_logging(stream=stream)
    logging.getLogger("agent_runtime_lab.demo").info("once")
    assert stream.getvalue().count("once") == 1


def test_secrets_are_redacted_from_any_logger() -> None:
    stream = io.StringIO()
    configure_logging(secrets=[SECRET], stream=stream)
    logging.getLogger("some_http_library").warning("Authorization: Bearer %s", SECRET)
    assert SECRET not in stream.getvalue()
    assert "Authorization: Bearer ***" in stream.getvalue()


def test_an_empty_secret_redacts_nothing() -> None:
    stream = io.StringIO()
    configure_logging(secrets=[""], stream=stream)
    logging.getLogger("agent_runtime_lab.demo").info("hello")
    assert "***" not in stream.getvalue()


def test_an_unknown_level_is_rejected() -> None:
    with pytest.raises(ValueError, match="VERBOSE"):
        configure_logging("VERBOSE", stream=io.StringIO())


def test_the_refund_decision_is_logged(
    caplog: pytest.LogCaptureFixture, statuses: dict[str, OrderStatus]
) -> None:
    caplog.set_level(logging.INFO, logger="agent_runtime_lab")
    decide_refund(REQUEST, orders=InMemoryOrderLookup(statuses))
    assert [(r.name, r.levelno, r.getMessage()) for r in caplog.records] == [
        (
            "agent_runtime_lab.application.refunds",
            logging.INFO,
            "Refund decided: order_id=ORD-1001 status=paid allowed=True",
        )
    ]


def test_the_message_is_formatted_lazily(
    caplog: pytest.LogCaptureFixture, statuses: dict[str, OrderStatus]
) -> None:
    caplog.set_level(logging.INFO, logger="agent_runtime_lab")
    decide_refund(REQUEST, orders=InMemoryOrderLookup(statuses))
    (record,) = caplog.records
    assert record.msg == "Refund decided: order_id=%s status=%s allowed=%s"
    assert record.args == ("ORD-1001", OrderStatus.PAID, True)
