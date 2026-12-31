"""Aggregate counts for one boundary and one definition of residence.

Ranges are inclusive and independent. Reject a calculation if even one
combination of its bounds could produce an impossible census.
"""

from __future__ import annotations

from dataclasses import dataclass, fields


@dataclass(frozen=True, slots=True, init=False)
class Count:
    """A nonnegative integer or a range of possible integer counts."""

    low: int
    high: int

    def __init__(self, low: int, high: int | None = None):
        if high is None:
            high = low
        if type(low) is not int or type(high) is not int:
            raise TypeError("counts must be integers")
        if low < 0 or high < low:
            raise ValueError("counts require 0 <= low <= high")
        object.__setattr__(self, "low", low)
        object.__setattr__(self, "high", high)

    def __add__(self, other: Count) -> Count:
        if not isinstance(other, Count):
            return NotImplemented
        return Count(self.low + other.low, self.high + other.high)

    def __sub__(self, other: Count) -> Count:
        if not isinstance(other, Count):
            return NotImplemented
        return Count(self.low - other.high, self.high - other.low)


def _normalize(record: Census | Change) -> None:
    for field in fields(record):
        value = getattr(record, field.name)
        if not isinstance(value, Count):
            object.__setattr__(record, field.name, Count(value))


@dataclass(frozen=True, slots=True)
class Change:
    """Changes since the previous observation and the new date's visitor counts.

    Births and independent awakenings count distinct new residents. Settlements
    and permanent departures are separate from changes to the register itself.
    Of the removals, absent_removed were already away at the opening date.
    They leave both stocks once. Returns also come from the opening absences.
    """

    births: int | Count = 0
    deaths: int | Count = 0
    settled: int | Count = 0
    left: int | Count = 0
    awakenings: int | Count = 0
    returned: int | Count = 0
    newly_absent: int | Count = 0
    administrative_added: int | Count = 0
    administrative_removed: int | Count = 0
    overnight_guests: int | Count = 0
    day_visitors: int | Count = 0
    absent_removed: int | Count = 0

    def __post_init__(self) -> None:
        _normalize(self)
        losses = self.deaths + self.left + self.administrative_removed
        if self.absent_removed.high > losses.low:
            raise ValueError("absent removals must be a subset of resident losses")


@dataclass(frozen=True, slots=True)
class Census:
    """Usual residents include those away. Day visitors exclude overnight guests."""

    residents: int | Count
    absent: int | Count = 0
    overnight_guests: int | Count = 0
    day_visitors: int | Count = 0

    def __post_init__(self) -> None:
        _normalize(self)
        if self.absent.high > self.residents.low:
            raise ValueError("absences may exceed residents")

    @property
    def overnight(self) -> Count:
        return self.residents - self.absent + self.overnight_guests

    @property
    def midday(self) -> Count:
        return self.overnight + self.day_visitors

    def project(self, change: Change) -> Census:
        """Apply the period's events, then the change of register or boundary."""
        if not isinstance(change, Change):
            raise TypeError("expected a Change")
        if (change.returned + change.absent_removed).high > self.absent.low:
            raise ValueError("returns and absent removals may exceed opening absences")
        residents = (self.residents + change.births + change.awakenings + change.settled
                     - change.deaths - change.left)
        still_away = self.absent - change.returned - change.absent_removed
        if still_away.high > residents.low:
            raise ValueError("resident losses must account for those still away")
        residents = residents + change.administrative_added - change.administrative_removed
        return Census(residents, still_away + change.newly_absent,
                      change.overnight_guests, change.day_visitors)
