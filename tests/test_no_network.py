import socket

import pytest


def test_a_real_connection_fails_loudly() -> None:
    # socket.create_connection(...) to a real host must raise RuntimeError.
    with pytest.raises(RuntimeError, match="must not use the network"):
        socket.create_connection(("example.com", 80))
