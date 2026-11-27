"""Raw carrier frequency and alternating mark/space durations."""

from collections.abc import Sequence
from typing import Any, override

import voluptuous as vol
import homeassistant.helpers.config_validation as cv
from infrared_protocols.commands import Command as InfraredCommand


class RawCommand(InfraredCommand):
    """Transmit signed mark/space durations in microseconds."""

    timings: tuple[int, ...]
    frame_gap: int

    def __init__(
        self,
        *,
        timings: Sequence[int],
        modulation: int = 38000,
        repeat_count: int = 0,
        delay_seconds: float = 0.5,
    ) -> None:
        """Initialize a raw signal without adding gaps or repeat frames."""
        if type(modulation) is not int or modulation <= 0:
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
        super().__init__(modulation=modulation, repeat_count=repeat_count)
        self.timings = tuple(timings)
        self.frame_gap = delay_seconds * 1000000

    @override
    def get_raw_timings(self) -> list[int]:
        """Return the stored signed timings without conversion."""
        timings = list(self.timings)
        for _ in range(self.repeat_count):
            timings.extend((timings.pop() - self.frame_gap)) # add to trailing LOW
            timings.extend(self.timings)
        return timings


BYTES_SCHEMA = vol.Schema(
    {
        vol.Required("frequency"): cv.positive_int,
        vol.Required("timings"): list,
    }
)


def create_command(fields: dict[str, Any], options: dict[str, Any]) -> InfraredCommand:
    """Validate raw signal fields and create a library-compatible command."""
    fields = BYTES_SCHEMA(fields)
    return RawCommand(
        modulation=fields["frequency"],
        timings=fields["timings"],
        repeat_count=options["num_repeats"],
        delay_seconds=options["delay_secs"]
    )
