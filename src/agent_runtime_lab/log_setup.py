"""Logging set-up for the application: one handler, one format, secrets redacted."""

import logging
from collections.abc import Iterable
from typing import Final, TextIO

LOG_FORMAT: Final = "%(asctime)s %(levelname)s %(name)s %(message)s"
HANDLER_NAME: Final = "agent_runtime_lab"
REDACTED: Final = "***"


class RedactSecrets(logging.Filter):
    """Replace every known secret in a record's message with ``***``."""

    def __init__(self, secrets: Iterable[str]) -> None:
        super().__init__()
        self._secrets = tuple(s for s in secrets if s)

    def filter(self, record: logging.LogRecord) -> bool:
        message = record.getMessage()

        for secret in self._secrets:
            message = message.replace(secret, REDACTED)

        record.msg = message
        record.args = None
        return True


def configure_logging(
    level: str = "INFO",
    *,
    secrets: Iterable[str] = (),
    stream: TextIO | None = None,
) -> None:
    """Send every record at ``level`` or above to ``stream``, with secrets hidden.

    Call it once at start-up; calling it again replaces its own handler.
    """
    root = logging.getLogger()
    handlers_copy = list(root.handlers)
    for handler in handlers_copy:
        if handler.name == HANDLER_NAME:
            root.removeHandler(handler)

    stream_handler = logging.StreamHandler(stream)
    stream_handler.name = HANDLER_NAME
    stream_handler.setFormatter(logging.Formatter(LOG_FORMAT))
    stream_handler.addFilter(RedactSecrets(secrets))
    root.addHandler(stream_handler)
    root.setLevel(level)
