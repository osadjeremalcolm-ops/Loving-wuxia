"""Physical endpoints, shared entry capacity and evidence on a directed Passage."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from fractions import Fraction
from typing import TYPE_CHECKING

from .geography import _fields, label
from .routes import PassagePreview, minutes

if TYPE_CHECKING:
    from .chronicle import Chronicle

_MESSAGES = {"signal", "sense", "voice", "dream"}
_EFFECTS = {"power", "injury"}


def _count(value):
    if type(value) is not int or value < 1:
        raise ValueError("gate use requires a positive whole count")
    return value


@dataclass(frozen=True, slots=True)
class Gate:
    """One or more allowed uses, sharing the same window and directional limit."""

    origin: str
    destination: str
    modes: tuple[str, ...]
    capacity: int | None = None
    unit: str | None = None
    bypass: str | None = None

    def __post_init__(self):
        _fields(self, required=("origin", "destination"), names=("modes",))
        modes = set(self.modes)
        if (not modes or len(modes) != len(self.modes)
                or modes - _MESSAGES - _EFFECTS - {"cargo", "body"}):
            raise ValueError("choose distinct gate modes")
        if self.capacity is not None:
            _count(self.capacity)
        if self.unit is not None:
            if "cargo" not in modes:
                raise ValueError("only cargo needs a unit")
            object.__setattr__(self, "unit", label(self.unit))
        if self.bypass is not None:
            object.__setattr__(self, "bypass", label(self.bypass))


@dataclass(frozen=True, slots=True)
class Crossing:
    mode: str
    units: int
    entry: Fraction
    arrival: Fraction
    departed_local: Fraction
    arrived_local: Fraction
    detail: str
    unit: str | None = None
    anchor: str | None = None
    exit_plan: str | None = None


@dataclass(frozen=True, slots=True)
class GateChange:
    when: Fraction
    opened: bool
    reason: str


class Gates:
    """Immediate departures. Preview the next opportunity and resolve any wait separately."""

    def __init__(self, session: Chronicle):
        self._session = session
        self._gates: dict[str, Gate] = {}
        self._changes: dict[str, list[GateChange]] = {}
        self._crossings: dict[str, list[Crossing]] = {}
        self._used: dict[str, tuple[Fraction, int]] = {}

    def _log(self, *event):
        self._session._journal.append(["gate", *event])

    def _active(self, key):
        if not self._session.architecture.open("gate", key):
            return False
        route = self._session.passage(key)
        if (key in self._gates and self.get(key).bypass is None
                and self._session._skips_layer(route)):
            return False
        return all(self._session.cosmos.supported(world)
                   for world in (route.origin, route.destination))

    def between(self, origin: str, destination: str) -> tuple[str, ...]:
        """Physical gates only. Preview each direction before relying on it."""
        return tuple(key for key in self._gates
                     if (route := self._session.passage(key)).origin == origin
                     and route.destination == destination)

    def open(self, key: str, gate: Gate, *, reason: str) -> None:
        key, reason = label(key), label(reason)
        if not isinstance(gate, Gate) or key in self._gates:
            raise ValueError("expected a new gate")
        c = self._session
        route = c.passage(key)
        if (c.atlas.place(gate.origin).world != route.origin
                or c.atlas.place(gate.destination).world != route.destination
                or not self._active(key)):
            raise ValueError("the gate needs live endpoints matching the passage")
        if c._skips_layer(route) and gate.bypass is None:
            raise ValueError("name the independent connection past the intervening world")
        self._gates[key] = gate
        self._changes[key] = [GateChange(c.now, True, reason)]
        self._crossings[key] = []
        self._log("open", key, asdict(gate), reason)

    def get(self, key: str) -> Gate:
        return self._gates[key]

    def changes(self, key: str) -> tuple[GateChange, ...]:
        return tuple(self._changes[key])

    def history(self, key: str) -> tuple[Crossing, ...]:
        return tuple(self._crossings[key])

    def _change(self, key, opened, reason):
        reason = label(reason)
        if self._changes[key][-1].opened == opened:
            raise ValueError("gate is already in this state")
        if opened and not self._active(key):
            raise ValueError("a gate cannot reopen into a destroyed world")
        if not opened:
            self._session.arts._cut(key, reason)
        self._changes[key].append(GateChange(self._session.now, opened, reason))
        self._log("reopen" if opened else "close", key, reason)

    def close(self, key: str, *, reason: str) -> None:
        self._change(key, False, reason)

    def reopen(self, key: str, *, reason: str) -> None:
        self._change(key, True, reason)

    def _used_at(self, key, entry):
        """At most the current opening can have been partially used."""
        route = self._session.passage(key)
        start = Fraction(route.first_opening)
        if route.period is not None:
            start += ((entry - start) // route.period) * route.period
        previous, count = self._used.get(key, (None, 0))
        return start, count if start == previous else 0

    def preview(self, key: str, mode: str, units: int = 1, *, unit=None,
                at=None) -> PassagePreview | None:
        gate, c = self.get(key), self._session
        _count(units)
        if unit is not None:
            unit = label(unit)
        if mode != "cargo" and unit is not None:
            raise ValueError("only cargo uses freight units")
        when = c.now if at is None else minutes(at)
        if when < c.now:
            raise ValueError("cannot book an earlier opening")
        if (mode not in gate.modes or not self._changes[key][-1].opened
                or not self._active(key)
                or (mode == "cargo" and gate.unit is not None and unit != gate.unit)
                or (gate.capacity is not None and units > gate.capacity)):
            return None
        route = c.passage(key)
        trip = route.preview(when)
        if trip is None or gate.capacity is None:
            return trip
        start, used = self._used_at(key, trip.entry)
        if units + used <= gate.capacity:
            return trip
        return None if route.period is None else route.preview(start + route.period)

    def _dispatch(self, key, mode, units, *, unit=None, detail="", anchor=None,
                  exit_plan=None, draw=None) -> PassagePreview:
        """Shared clock and capacity update. The calling event owns journal replay."""
        c = self._session
        trip = self.preview(key, mode, units, unit=unit)
        if trip is None or trip.entry != c.now:
            raise ValueError("no suitable opening for this crossing now")
        c.intervals.require_clear(trip.arrival - c.now)
        route = c.passage(key)
        start, used = self._used_at(key, trip.entry)
        departed = c.reading(route.origin)
        if draw is not None:
            body, pool = draw
            c.reserves._spend(body, {pool: units}, reason=detail)
        if trip.arrival > c.now:
            c._advance(trip.arrival - c.now)
        self._used[key] = start, used + units
        self._crossings[key].append(Crossing(mode, units, trip.entry, trip.arrival,
                                             departed, c.reading(route.destination),
                                             detail, unit, anchor, exit_plan))
        return trip

    def _sender(self, gate, body):
        c = self._session
        c.people.owner(body)
        c.people._check_travel(body)
        if c.atlas.position(body) != gate.origin:
            raise ValueError("sender must be at this end of the gate")

    def cross(self, key: str, body: str, *, anchor: str, exit_plan: str,
              reason: str) -> PassagePreview:
        """A directed crossing leaves the body on its source clock through transit."""
        anchor, exit_plan, reason = map(label, (anchor, exit_plan, reason))
        trip = self._cross(key, body, anchor, exit_plan)
        self._log("cross", key, body, anchor, exit_plan, reason)
        return trip

    def _cross(self, key, body, anchor, exit_plan):
        """The calling event records which authority permitted this journey."""
        gate = self.get(key)
        self._sender(gate, body)
        trip = self._dispatch(key, "body", 1, detail=body, anchor=anchor, exit_plan=exit_plan)
        self._session.atlas._locate(body, gate.destination)
        return trip

    def transfer(self, key: str, units: int, *, cargo: str, reason: str,
                 unit: str | None = None) -> PassagePreview:
        """GM-confirmed untracked goods. Use harvest.ship for counted lots."""
        cargo, reason = label(cargo), label(reason)
        if unit is not None:
            unit = label(unit)
        trip = self._dispatch(key, "cargo", units, unit=unit, detail=cargo)
        self._log("transfer", key, units, cargo, reason, unit)
        return trip

    def conduct(self, key: str, mode: str, units: int, *, effect: str,
                reason: str, draw: tuple[str, str] | None = None) -> PassagePreview:
        """Carry a resolved effect. Optionally debit one source unit per unit sent."""
        effect, reason = label(effect), label(reason)
        if mode not in _EFFECTS:
            raise ValueError("expected power or injury")
        if draw is not None:
            if mode != "power" or not isinstance(draw, (tuple, list)) or len(draw) != 2:
                raise ValueError("a power draw needs a source body and pool")
            draw = tuple(map(label, draw))
            self._sender(self.get(key), draw[0])
        trip = self._dispatch(key, mode, units, detail=effect, draw=draw)
        self._log("conduct", key, mode, units, effect, reason, draw)
        return trip

    def send(self, key: str, sender: str, recipient: str, statement: str, *,
             subject: str, source: str, sense: str, mode: str = "signal") -> PassagePreview:
        """Deliver only the evidence one receiving body actually perceived."""
        statement, subject, source, sense = map(label, (statement, subject, source, sense))
        if mode not in _MESSAGES:
            raise ValueError("this is not a communication mode")
        gate, c = self.get(key), self._session
        self._sender(gate, sender)
        observer = c.people.owner(recipient)
        if (c.atlas.position(recipient) != gate.destination
                or not c.people._active(observer).mind.can_sense(recipient)
                or sense not in c.people.body(recipient).senses):
            raise ValueError("recipient cannot perceive this message here")
        trip = self._dispatch(key, mode, 1, detail=subject)
        c._receive(observer, subject, source, statement)
        self._log("send", key, sender, recipient, statement, subject, source, sense, mode)
        return trip

    def _replay(self, event):
        match event:
            case ["open", key, dict() as fields, reason]:
                self.open(key, Gate(**fields), reason=reason)
            case ["close", key, reason]:
                self.close(key, reason=reason)
            case ["reopen", key, reason]:
                self.reopen(key, reason=reason)
            case ["cross", key, body, anchor, plan, reason]:
                self.cross(key, body, anchor=anchor, exit_plan=plan, reason=reason)
            case ["transfer", key, units, cargo, reason, unit]:
                self.transfer(key, units, cargo=cargo, reason=reason, unit=unit)
            case ["conduct", key, mode, units, effect, reason, draw]:
                self.conduct(key, mode, units, effect=effect, reason=reason, draw=draw)
            case ["send", key, sender, body, statement, subject, source, sense, mode]:
                self.send(key, sender, body, statement, subject=subject, source=source,
                          sense=sense, mode=mode)
            case _:
                raise ValueError("invalid gate event")
