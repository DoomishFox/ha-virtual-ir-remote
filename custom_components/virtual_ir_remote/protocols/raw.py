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
        frame_gap: int = 500000000,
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
        self.frame_gap = frame_gap

    @override
    def get_raw_timings(self) -> list[int]:
        """Return the stored signed timings without conversion."""
        timings = list(self.timings)
        for _ in range(self.repeat_count):
            # if a trialing LOW exists add the frame_gap
            frame_gap = self.frame_gap if timings[-1] > 0 else timings.pop() - self.frame_gap
            timings.extend((frame_gap))
            timings.extend(self.timings)
        return timings


BYTES_SCHEMA = vol.Schema(
    {
        vol.Required("frequency"): int,
        vol.Required("timings"): list,
        vol.Optional("num_repeats", default=0): cv.positive_int,
        vol.Optional("delay_secs", default=0.5): cv.positive_float,
    }
)


def create_command(fields: dict[str, Any]) -> InfraredCommand:
    """Validate raw signal fields and create a library-compatible command."""
    fields = BYTES_SCHEMA(fields)
    return RawCommand(
        modulation=fields["frequency"],
        timings=fields["timings"],
        repeat_count=fields["num_repeats"],
        frame_gap=fields["delay_secs"] * 1000000
    )
