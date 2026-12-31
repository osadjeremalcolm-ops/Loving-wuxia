"""Directed passage schedules in exact campaign reference minutes."""

from dataclasses import dataclass
from fractions import Fraction
from typing import NamedTuple


def minutes(
    value: int | Fraction, name: str = "time", *, positive: bool = False
) -> Fraction:
    """Validate an elapsed time, optionally requiring a strictly positive value."""
    if isinstance(value, bool) or not isinstance(value, (int, Fraction)):
        raise TypeError(f"{name} must be an integer or Fraction")
    if value < 0 or (positive and value == 0):
        requirement = "positive" if positive else "nonnegative"
        raise ValueError(f"{name} must be {requirement}")
    return Fraction(value)


class PassagePreview(NamedTuple):
    """Earliest possible entry and arrival under the schedule alone."""

    entry: Fraction
    arrival: Fraction


@dataclass(frozen=True, slots=True)
class Passage:
    """One direction between worlds. A return needs its own Passage.

    Opening windows admit entry from the opening instant up to, but excluding,
    the closing instant. Transit may finish after closing. Without a period
    there is a single window, unbounded if opening_duration is omitted.
    Access, cargo fit and interruptions remain questions for the GM.
    """

    origin: str
    destination: str
    first_opening: int | Fraction = 0
    period: int | Fraction | None = None
    opening_duration: int | Fraction | None = None
    transit_duration: int | Fraction = 0
    payload_limit: str | None = None

    def __post_init__(self) -> None:
        for name in ("origin", "destination", "payload_limit"):
            value = getattr(self, name)
            if name == "payload_limit" and value is None:
                continue
            if not isinstance(value, str):
                raise TypeError(f"{name} must be text")
            if not value.strip():
                raise ValueError(f"{name} cannot be blank")
            object.__setattr__(self, name, value.strip())
        if self.origin == self.destination:
            raise ValueError("a passage requires two distinct worlds")

        minutes(self.first_opening, "first_opening")
        minutes(self.transit_duration, "transit_duration")
        if self.opening_duration is not None:
            minutes(self.opening_duration, "opening_duration", positive=True)
        if self.period is not None:
            minutes(self.period, "period", positive=True)
            if self.opening_duration is None or self.opening_duration > self.period:
                raise ValueError("a repeating window needs a duration within its period")

    def preview(self, at: int | Fraction) -> PassagePreview | None:
        """Preview travel at or after 'at'. A missed single window returns None."""
        entry = max(minutes(at, "at"), Fraction(self.first_opening))
        elapsed = entry - self.first_opening
        if self.opening_duration is not None:
            if self.period is None:
                if elapsed >= self.opening_duration:
                    return None
            else:
                phase = elapsed % self.period
                if phase >= self.opening_duration:
                    entry += self.period - phase
        return PassagePreview(entry, entry + self.transit_duration)
