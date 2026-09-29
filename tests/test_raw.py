"""Raw signal validation and infrared-protocols compatibility."""

import pytest
from infrared_protocols.commands import Command as InfraredCommand

from custom_components.virtual_ir_remote.protocols import create_command
from custom_components.virtual_ir_remote.protocols.raw import RawCommand


@pytest.mark.parametrize("timings", [[504], [504, -3432], [504, -3432, 502, -483, 500]])
def test_raw_timings(timings) -> None:
    """Preserve signed durations exactly as entered."""
    command = create_command(
        {"protocol": "raw", "bytes": {"frequency": 40000, "timings": timings}}
    )
    assert isinstance(command, InfraredCommand)
    assert isinstance(command, RawCommand)
    assert command.modulation == 40000
    assert command.repeat_count == 0
    expected = list(timings)
    assert command.get_raw_timings() == expected
    # Neither caller-owned input nor a returned list can alter the command.
    timings[0] = 1
    command.get_raw_timings()[0] = 2
    assert command.get_raw_timings() == expected


@pytest.mark.parametrize(
    "changes",
    [
        {"frequency": 0},
        {"frequency": -38000},
        {"frequency": True},
        {"frequency": 38000.0},
        {"frequency": "38000"},
        {"frequency": None},
        {"timings": []},
        {"timings": "9000 4500"},
        {"timings": [9000, 4500]},
        {"timings": [-9000, 4500]},
        {"timings": [9000, -4500, -562]},
        {"timings": [9000, 0]},
        {"timings": [0]},
        {"timings": [True]},
        {"timings": [562.5]},
        {"timings": ["562"]},
        {"timings": [None]},
        {"timings": [[562]]},
        {"duty_cycle": 0.33},
        {"address": 1},
    ],
)
def test_raw_invalid_fields(changes) -> None:
    """Reject malformed raw signals rather than coercing them."""
    fields = {"frequency": 38000, "timings": [9000, -4500, 562]} | changes
    with pytest.raises(ValueError):
        create_command({"protocol": "raw", "bytes": fields})


@pytest.mark.parametrize("missing", ["frequency", "timings"])
def test_raw_required_fields(missing) -> None:
    """Require both carrier frequency and durations."""
    fields = {"frequency": 38000, "timings": [9000, -4500, 562]}
    del fields[missing]
    with pytest.raises(ValueError):
        create_command({"protocol": "raw", "bytes": fields})
