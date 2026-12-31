"""Seasonal Inner World crops. Forecasts are private estimates, never inventory."""

from __future__ import annotations

from dataclasses import KW_ONLY, dataclass
from fractions import Fraction
from math import ceil
from typing import TYPE_CHECKING

from .geography import Number, _fields, label
from .harvest import Crop, Shipment, _count
from .routes import minutes

if TYPE_CHECKING:
    from .chronicle import Chronicle


@dataclass(frozen=True, slots=True)
class InnerFarm:
    """Use one stable key per planting. All dates and intervals here are local."""

    key: str
    crop: Crop
    season: Number
    residents: int
    seed: int
    _: KW_ONLY
    first_local: Number | None = None
    needs: tuple[str, ...] = ()
    laws: tuple[str, ...] = ()
    km2_per_bed: Number | None = None

    def __post_init__(self):
        _fields(self, required=("key",), names=("needs", "laws"))
        if not isinstance(self.crop, Crop):
            raise TypeError("expected a Crop")
        season = minutes(self.season, "season", positive=True)
        object.__setattr__(self, "season", season)
        first = season if self.first_local is None else minutes(self.first_local)
        object.__setattr__(self, "first_local", first)
        if self.km2_per_bed is not None:
            area = minutes(self.km2_per_bed, "area per bed", positive=True)
            object.__setattr__(self, "km2_per_bed", area)
        if _count(self.residents, zero=True) + _count(self.seed, zero=True) > self.crop.total:
            raise ValueError("local shares exceed the crop")

    @property
    def surplus(self) -> int:
        return self.crop.total - self.residents - self.seed


@dataclass(frozen=True, slots=True)
class Forecast:
    """New pickings only. Remaining includes unsent goods even if they spoil."""

    ratio: Fraction
    cycles: int
    gross: int
    residents: int
    seed: int
    openings: int
    exported: int

    @property
    def surplus(self) -> int:
        return self.gross - self.residents - self.seed

    @property
    def remaining(self) -> int:
        return self.surplus - self.exported


def _site(c, farm):
    place = farm.crop.place
    world = c.atlas.place(place).world
    c.interiors.get(world)
    if not c.cosmos.supported(world):
        raise ValueError("the farm lacks a living world")
    c.inner_worlds._check_farm(world, farm)
    missing = c.interiors.assess(place, needs=farm.needs, laws=farm.laws).missing
    if missing:
        raise ValueError(f"missing conditions for this crop: {missing}")
    return world


def _tightest(n, phase, rate, batch, capacity):
    """Minimum of batch * ceil(phase + i * rate) - i * capacity for 0 <= i < n.

    A full window admits everything ripe strictly before closing. Remove whole
    seasons per period. On each remaining plateau only the last opening can bind.
    Index those plateaus backwards, swapping seasons and openings. This Euclidean
    step avoids visiting a long sequence of nearly coincident calendars.
    """
    whole = int(rate)
    rate -= whole
    capacity -= whole * batch
    first = ceil(phase)
    if capacity <= 0:
        return first * batch
    last = ceil(phase + (n - 1) * rate)
    result = last * batch - (n - 1) * capacity
    if capacity >= batch or first == last:
        return result
    other = _tightest(last - first, (phase - last + 1) / rate, 1 / rate, capacity, batch)
    return min(result, (last - 1) * batch + other)


def _durable(c, gate, first, step, batch, end, entry):
    """Instant lifts. Each closing bounds supply plus all later freight space."""
    route, capacity = c.passage(gate), c.gates.get(gate).capacity
    trip = route.preview(max(entry, first))
    if trip is None or trip.entry > end:
        return 0
    start, used = c.gates._used_at(gate, trip.entry)
    last = (end - start) // route.period if route.period else 0
    cycles = 1 + (end - first) // step
    if route.opening_duration is not None:
        phase = (start + route.opening_duration - first) / step
        rate = (route.period or 0) / step
        cycles = min(cycles, ceil(phase + last * rate))
    if capacity is None:
        return cycles * batch
    result = min(cycles * batch, (last + 1) * capacity - used)
    if last:
        timing = _tightest(last, phase, rate, batch, capacity)
        result = min(result, timing + last * capacity)
    return result


def _loads(c, farm, gate, first, step, cycles, end, entry):
    """Oldest fresh lot first. Jump to ripenings or crossings, never tick minutes."""
    route, capacity = c.passage(gate), c.gates.get(gate).capacity
    life, transit = farm.crop.shelf_life, route.transit_duration
    if life is not None and life <= transit:
        return 0
    if life is not None:
        lifetime = c.reference_duration(route.origin, life - transit)
        if first + lifetime > end - transit:
            life = None
    batch = farm.surplus
    sent = consumed = 0
    window = None
    seen = {}
    idle = entry
    while consumed < cycles * batch:
        oldest = first + (consumed // batch) * step
        trip = route.preview(max(entry, oldest))
        if trip is None or trip.arrival > end:
            break
        start, prior = c.gates._used_at(gate, trip.entry)
        if start != window:
            window, used = start, prior
        if life is not None:
            expired = 1 + (trip.entry - first - lifetime) // step
            consumed = max(consumed, expired * batch)
        # Skip repeated loading patterns. With durable stock a growing queue
        # is equivalent only if the gate never had to wait for another picking.
        if oldest > entry:
            idle = trip.entry
        age = trip.entry - first - (consumed // batch) * step
        phase = trip.entry - start if route.period else 0
        state = (phase, used if capacity and route.period else 0, consumed % batch,
                 age if life is not None else age % step)
        if state in seen:
            at, old_age, taken, shipped, filled = seen[state]
            span = trip.entry - at
            if span and (age == old_age or life is None and age > old_age and at >= idle):
                repeats = (end - trip.arrival) // span
                if route.period is None:
                    if route.opening_duration is not None:
                        close = start + route.opening_duration
                        repeats = min(repeats, ceil((close - trip.entry) / span) - 1)
                    if capacity and used > filled:
                        repeats = min(repeats, (capacity - used - 1) // (used - filled))
                if repeats:
                    entry = trip.entry + repeats * span
                    consumed += repeats * (consumed - taken)
                    sent += repeats * (sent - shipped)
                    if route.period:
                        window += repeats * span
                    else:
                        used += repeats * (used - filled)
                    seen.clear()
                    continue
        seen[state] = trip.entry, age, consumed, sent, used
        ready = (1 + (trip.entry - first) // step) * batch - consumed
        if not ready:
            continue
        # Each real shipment has one source lot. Instant transfers may share a lift.
        if transit:
            ready = min(ready, batch - consumed % batch)
        load = ready if capacity is None else min(ready, capacity - used)
        consumed += load
        sent += load
        used += load
        entry = trip.arrival
        if used == capacity:
            if route.period is None:
                break
            entry = max(entry, start + route.period)
    return sent


def forecast(c: Chronicle, farm: InnerFarm, gate: str, exterior_minutes: Number) -> Forecast:
    """Estimate ripenings after now through the endpoint on the destination clock.

    Assume steady labour, conditions and rates. Count only fresh arrivals by the
    deadline, before loss or sale. No opening is booked and no old stock is sold.
    """
    gate = label(gate)
    world = _site(c, farm)
    route, link = c.passage(gate), c.gates.get(gate)
    if link.origin != farm.crop.place:
        raise ValueError("the farm must be at the departure gate")
    end = c.now + c.reference_duration(route.destination, exterior_minutes)
    local = c.reading(world)
    skipped = max(0, 1 + (local - farm.first_local) // farm.season)
    first = c.now + c.reference_duration(world, farm.first_local + skipped * farm.season - local)
    step = c.reference_duration(world, farm.season)
    cycles = max(0, 1 + (end - first) // step)
    trip = c.gates.preview(gate, "cargo", unit=farm.crop.unit)
    windows = sent = 0
    if trip and trip.arrival <= end:
        start, _ = c.gates._used_at(gate, trip.entry)
        windows = 1
        if route.period is not None:
            windows += (end - route.transit_duration - start) // route.period
        if cycles and farm.surplus:
            life = farm.crop.shelf_life
            durable = life is None or c.reference_duration(world, life) > end - first
            if not route.transit_duration and durable:
                sent = _durable(c, gate, first, step, farm.surplus, end, trip.entry)
            else:
                sent = _loads(c, farm, gate, first, step, cycles, end, trip.entry)
    return Forecast(c.ratio(route.destination, world), cycles, cycles * farm.crop.total,
                    cycles * farm.residents, cycles * farm.seed, windows, sent)


def pick(c: Chronicle, farm: InnerFarm, *, evidence: str, resident_keeper: str | None = None,
         seed_keeper: str | None = None) -> str:
    """Record a confirmed picking now, once. Return the surplus lot's key.

    Local shares remain separate physical lots. Keeping the same custodian
    changes neither ownership nor anybody's mind.
    """
    evidence = label(evidence)
    world = _site(c, farm)
    local = c.reading(world)
    if local < farm.first_local or (local - farm.first_local) % farm.season:
        raise ValueError("resolve this picking at a local ripening")
    harvest, crop = c.harvest, farm.crop
    source = f"{farm.key} @ {local}"
    shares = (("residents", farm.residents, resident_keeper), ("seed", farm.seed, seed_keeper))
    for purpose, quantity, keeper in shares:
        if quantity:
            harvest._new(f"{source} {purpose}")
            if keeper is not None:
                harvest._present(label(keeper), crop.place)
    harvest.reap(source, crop)
    for purpose, quantity, keeper in shares:
        if quantity:
            harvest.allocate(source, f"{source} {purpose}", quantity, holder=keeper or crop.holder,
                             reason=f"Reserved for {purpose}. {evidence}")
    c.interiors.record(world, crop.place, f"Picked {source}.", cause=evidence)
    return source


def export(c: Chronicle, farm: InnerFarm, source: str, shipment: str, quantity: int, *,
           gate: str, recipient: str, evidence: str, loss: int = 0) -> Shipment:
    """Dispatch a confirmed load now. Collection remains a separate action."""
    source = label(source)
    c.interiors.get(c.atlas.place(farm.crop.place).world)
    if (c.harvest.lot(source).crop != source or source.rpartition(" @ ")[0] != farm.key
            or c.harvest.crop(source) != farm.crop):
        raise ValueError("choose an original surplus lot from this farm")
    return c.harvest.ship(source, shipment, quantity, gate=gate, recipient=recipient,
                          loss=loss, reason=label(evidence))
