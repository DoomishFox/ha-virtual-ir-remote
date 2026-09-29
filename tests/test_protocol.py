"""Tests for Virtual IR command protocols."""

import pytest
from custom_components.virtual_ir_remote.protocols.nec48 import NEC48Command
from custom_components.virtual_ir_remote.protocols import create_command


def test_protocol_factory() -> None:
    """Test a configured protocol creates its InfraredCommand type."""
    command = create_command(
        {"protocol": "nec48", "bytes": {"address": 1, "command": [3, 3]}}
    )

    assert isinstance(command, NEC48Command)


def test_protocol_factory_rejects_unknown_protocol() -> None:
    """Test the protocol factory rejects an unknown protocol."""
    with pytest.raises(ValueError, match="Unsupported IR protocol"):
        create_command({"protocol": "unknown", "bytes": {}})


@pytest.mark.parametrize(
    "definition",
    [
        None,
        [],
        "nec48",
        {},
        {"protocol": "nec48"},
        {"protocol": [], "bytes": {}},
        {"protocol": "nec48", "bytes": []},
    ],
)
def test_invalid_command_envelope(definition) -> None:
    """Invalid editor input produces a consistent validation exception."""
    with pytest.raises(ValueError):
        create_command(definition)


def test_protocol_dispatch_does_not_assume_nec48_fields(monkeypatch) -> None:
    """Other protocols can define different field names and value types."""
    from custom_components.virtual_ir_remote.protocols import PROTOCOLS

    received = []
    expected = NEC48Command(address=1, command=[3, 3])

    def factory(fields):
        received.append(fields)
        return expected

    monkeypatch.setitem(PROTOCOLS, "test_protocol", factory)
    fields = {"frame": [1, 2, 3], "mode": 4}
    assert create_command({"protocol": "test_protocol", "bytes": fields}) is expected
    assert received == [fields]
