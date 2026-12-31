"""A spirit vein shared by branches drawing continuously in local time."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from fractions import Fraction
from types import MappingProxyType
from typing import NamedTuple

from .routes import minutes

Number = int | Fraction


class VeinFlow(NamedTuple):
    """Final state, branch totals, lost overflow and first shortfall offset."""

    vein: Vein
    delivered: Mapping[str, Fraction]
    overflow: Fraction
    shortage_at: Fraction | None


@dataclass(frozen=True, slots=True)
class Vein:
    """Renewal enters continuously. All branches share one outlet per local minute."""

    reserve: Number
    capacity: Number
    renewal: Number
    outlet: Number

    def __post_init__(self) -> None:
        for field in ("reserve", "capacity", "renewal", "outlet"):
            object.__setattr__(self, field, minutes(getattr(self, field), field))
        if self.reserve > self.capacity:
            raise ValueError("reserve exceeds capacity")

    def advance(self, duration: Number, demands: Mapping[str, Number]) -> VeinFlow:
        """Serve constant branch rates proportionally for a local interval.

        A shortfall starts at zero if the outlet is too narrow, or at depletion
        if renewal then falls short. Depletion exactly at the end is fully served.
        With no shortfall, shortage_at is None.
        """
        span = minutes(duration, "duration")
        if not isinstance(demands, Mapping):
            raise TypeError("demands must be a mapping")
        rates = {}
        for name, rate in demands.items():
            if not isinstance(name, str):
                raise TypeError("branch name must be text")
            if not name.strip():
                raise ValueError("branch name cannot be blank")
            rates[name] = minutes(rate, "demand")

        requested = sum(rates.values(), Fraction())
        # With constant rates, storage can only fill or drain, never both.
        available = self.reserve + span * self.renewal
        served = min(available, span * min(self.outlet, requested))
        remaining = available - served
        stored = min(remaining, self.capacity)
        vein = Vein(stored, self.capacity, self.renewal, self.outlet)

        shortage_at = None
        if served < span * requested:
            if requested > self.outlet:
                shortage_at = Fraction()
            else:
                shortage_at = self.reserve / (requested - self.renewal)

        share = served / requested if requested else Fraction()
        delivered = {name: rate * share for name, rate in rates.items()}
        return VeinFlow(vein, MappingProxyType(delivered), remaining - stored, shortage_at)
