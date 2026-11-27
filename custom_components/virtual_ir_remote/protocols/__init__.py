"""Validate command envelopes and dispatch to protocol-specific factories."""

from collections.abc import Callable
from typing import Any, Final

import voluptuous as vol
import homeassistant.helpers.config_validation as cv
from infrared_protocols.commands import Command as InfraredCommand

from . import nec48, raw

DATA_SCHEMA = vol.Schema(
    {
        vol.Optional("num_repeats", default=0): cv.positive_int,
        vol.Optional("delay_secs", default=0.5): cv.positive_float,
    }
)

COMMAND_SCHEMA = vol.Schema(
    {
        vol.Required("protocol"): str,
        vol.Required("bytes"): dict,
        vol.Optional("data", default={}): DATA_SCHEMA,
    }
)

PROTOCOLS: Final[dict[str, Callable[[dict[str, Any]], InfraredCommand]]] = {
    "nec48": nec48.create_command,
    "raw": raw.create_command,
}


def create_command(definition: Any) -> InfraredCommand:
    """Create a command, reporting invalid definitions as ValueError."""
    try:
        definition = COMMAND_SCHEMA(definition)
        protocol = definition["protocol"]
        try:
            factory = PROTOCOLS[protocol]
        except KeyError as err:
            raise ValueError(f"Unsupported IR protocol: {protocol}") from err
        return factory(definition["bytes"], definition["data"])
    except vol.Invalid as err:
        raise ValueError(f"Invalid IR command: {err}") from err
