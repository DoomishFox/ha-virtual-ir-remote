"""Raw carrier frequency and alternating mark/space durations."""

from collections.abc import Sequence
from typing import Any, override

import voluptuous as vol
from infrared_protocols.commands import Command as InfraredCommand


class RawCommand(InfraredCommand):
    """Transmit signed mark/space durations in microseconds."""

    timings: tuple[int, ...]

    def __init__(self, *, frequency: int, timings: Sequence[int]) -> None:
        """Initialize a raw signal without adding gaps or repeat frames."""
        if type(frequency) is not int or frequency <= 0:
            raise ValueError("frequency must be a positive integer in Hertz")
        if not timings or any(
            type(duration) is not int
            or (duration <= 0 if index % 2 == 0 else duration >= 0)
            for index, duration in enumerate(timings)
        ):
            raise ValueError(
                "timings must alternate positive marks and negative spaces "
                "in integer microseconds, starting with a mark"
            )
        super().__init__(modulation=frequency)
        self.timings = tuple(timings)

    @override
    def get_raw_timings(self) -> list[int]:
        """Return the stored signed timings without conversion."""
        return list(self.timings)


BYTES_SCHEMA = vol.Schema(
    {
        vol.Required("frequency"): int,
        vol.Required("timings"): list,
    }
)


def create_command(fields: dict[str, Any]) -> InfraredCommand:
    """Validate raw signal fields and create a library-compatible command."""
    fields = BYTES_SCHEMA(fields)
    return RawCommand(frequency=fields["frequency"], timings=fields["timings"])
