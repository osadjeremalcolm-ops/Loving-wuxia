"""XIII.2, 12–13. Local ecological changes without a fictitious actor or a global tick.

The keeper specifies which links can carry a disturbance. Only a live upstream
change can cross a link, and the receiving habitat owns the delay and recovery.
"""

from dataclasses import KW_ONLY, asdict, dataclass
from fractions import Fraction
import json

from .geography import Environment, _fields, label
from .harvest import _count, _exact
from .intervals import Turning
from .training import _distinct


@dataclass(frozen=True, slots=True)
class Disturbance:
    """One episode of weather, damage or other pressure, optionally affecting travel."""

    member: str
    sign: str
    _: KW_ONLY
    blocks: bool = True
    duration: int | None = None
    routes: tuple[str, ...] = ()
    closed: bool = False
    delay: int = 0

    def __post_init__(self):
        _fields(self, required=("member", "sign"))
        if type(self.blocks) is not bool or type(self.closed) is not bool:
            raise TypeError("state whether renewal and passage are blocked")
        if self.duration is not None:
            _count(self.duration)
        _count(self.delay, zero=True)
        object.__setattr__(self, "routes", _distinct(self.routes))
        if bool(self.routes) != bool(self.closed or self.delay) or (self.closed and self.delay):
            raise ValueError("specify the affected routes and either closure or delay")

    def validate(self, c):
        place = c.wilds.member(self.member).place
        for route in self.routes:
            leg = c.atlas.route(route)
            if place not in (leg.origin, leg.destination):
                raise ValueError("the route must touch the affected site")
        return self.member

    def claims(self, c):
        return tuple(f"route/{route}" for route in self.routes)

    def blocked(self, clock, row, event):
        c = clock._session
        if event in c.wilds._pressures or f"weather/{event}" in c.atlas._effects:
            return "This episode identifier is already in use."
        if row.via:
            support = c.wilds.pressure(row.via).member
            if row.via not in c.wilds.active(support):
                return "The upstream disturbance ended before the effect reached this site."
        if self.duration and f"recovery/{event}" in c.intervals._turnings:
            return "The recovery date already has a record."
        self.validate(c)
        return ""

    def apply(self, clock, row, event):
        c = clock._session
        p = c.wilds.disturb(event, self.member, row.reason, self.sign, via=row.via,
                            blocks=self.blocks)
        if self.routes:
            place = c.wilds.member(self.member).place
            effect = Environment(place, "Habitat", self.sign, row.reason, self.routes,
                                 closed=self.closed, delay=self.delay)
            c.atlas.set_environment(f"weather/{event}", effect, reason=row.reason)
            clock._effects[event] = effect
        if self.duration:
            clock._schedule(f"recovery/{event}", Recover(self.member, event),
                            first=p.local_start + self.duration, reason=f"End of {row.reason}")
        return self.sign


@dataclass(frozen=True, slots=True)
class Recover:
    """Resolve only the specified pressure. Losses and downstream changes have their own records."""

    member: str
    pressure: str

    def __post_init__(self):
        _fields(self, required=("member", "pressure"))

    def validate(self, c):
        c.wilds.member(self.member)
        return self.member

    def claims(self, c):
        effect = c.ecology._effects.get(self.pressure)
        return tuple(f"route/{r}" for r in effect.routes) if effect else ()

    def blocked(self, clock, row, event):
        if self.pressure not in clock._session.wilds.active(self.member):
            return "This disturbance is absent or already resolved."
        return ""

    def apply(self, clock, row, event):
        clock._session.wilds.resolve(self.pressure, row.reason)
        return f"Relieved {self.pressure}. {row.reason}"


@dataclass(frozen=True, slots=True)
class Bloom:
    """A finite formation, optionally limited by flow actually delivered to a branch."""

    source: str
    grade: str
    quantity: int
    _: KW_ONLY
    vein: str = ""
    branch: str = ""
    per_unit: int = 0

    def __post_init__(self):
        _fields(self, required=("source", "grade"))
        _count(self.quantity)
        _count(self.per_unit, zero=True)
        if (self.vein, self.branch, self.per_unit) != ("", "", 0):
            _fields(self, required=("vein", "branch"))
            _count(self.per_unit)

    def validate(self, c):
        member = c.wilds.source(self.source).member
        if self.vein:
            c.atlas.vein(self.vein)
            if c.atlas._sites[self.vein] != c.wilds.member(member).place:
                raise ValueError("name a local vein")
        return member

    def claims(self, c):
        claims = [f"wild/{self.source}"]
        if self.vein:
            claims.append(f"draw/{len(self.vein)}/{self.vein}/{self.branch}")
        return tuple(claims)

    def _yield(self, clock, row):
        if not self.vein:
            return self.quantity, 0
        # Historical decisions saw the old, separate books until an explicit
        # join. A preview of the next decision sees both, without writing.
        reserves = clock._session.reserves
        previous = None if reserves._loading else reserves._merge(self.vein, self.branch)
        return clock._allocation(self.vein, self.branch, row.baseline, self.quantity,
                                 per_unit=self.per_unit, previous=previous)

    def blocked(self, clock, row, event):
        units, _ = self._yield(clock, row)
        if not units:
            return "The branch has yet to receive enough qi for one unit."
        clock._session.wilds._formation(self.source, self.grade, units, row.reason)
        return ""

    def apply(self, clock, row, event):
        units, spent = self._yield(clock, row)
        clock._session.wilds.season(self.source, self.grade, units, evidence=row.reason)
        if self.vein:
            key = self.vein, self.branch
            clock._spent[key] = spent
            if key in clock._session.reserves._claimed:
                clock._session.reserves._legacy_claim(key)
        return f"{units} {self.grade} formed at {self.source}."


@dataclass(frozen=True, slots=True)
class Weathering:
    """Change grade or lose the remaining wild stock. Gathered lots are outside this book."""

    source: str
    grade: str
    _: KW_ONLY
    into: str = ""
    amount: int | None = None
    age: int = 0
    pressure: str = ""
    undisturbed: bool = False

    def __post_init__(self):
        _fields(self, required=("source", "grade"))
        for name in ("into", "pressure"):
            if getattr(self, name) != "":
                _fields(self, required=(name,))
        if self.amount is not None:
            _count(self.amount)
        _count(self.age, zero=True)
        if type(self.undisturbed) is not bool:
            raise TypeError("state whether a quiet period is required")
        if self.into == self.grade or self.pressure and self.undisturbed:
            raise ValueError("use distinct grades and consistent conditions")

    def validate(self, c):
        return c.wilds.source(self.source).member

    def claims(self, c):
        return (f"wild/{self.source}",)

    def _units(self, c):
        seasons = c.wilds.history(self.source)
        remaining = seasons[-1].available(self.grade) if seasons else 0
        return min(self.amount, remaining) if self.amount else remaining

    def blocked(self, clock, row, event):
        wilds = clock._session.wilds
        if not self._units(clock._session):
            return "There is no wild stock left in that grade."
        now = wilds._local(row.member)
        if now - wilds._grade_since[self.source, self.grade] < self.age:
            return "The grade has not had enough local time."
        if self.pressure and self.pressure not in wilds.active(row.member):
            return "The expected disturbance is absent."
        if self.undisturbed and (wilds.active(row.member)
                                 or wilds._last_end.get(row.member, 0) > now - self.age):
            return "Allow a full quiet interval before this change."
        return ""

    def apply(self, clock, row, event):
        c = clock._session
        n = self._units(c)
        c.wilds.change(self.source, self.grade, n, reason=row.reason, into=self.into or None)
        return f"{n} {self.grade} at {self.source} became {self.into or 'lost'}."


CHANGES = (Disturbance, Recover, Bloom, Weathering)
_CHANGES = {kind.__name__: kind for kind in CHANGES}


@dataclass(frozen=True, slots=True)
class Process:
    member: str
    change: Disturbance | Recover | Bloom | Weathering
    reason: str
    review: bool
    via: str | None
    baseline: Fraction


@dataclass(frozen=True, slots=True)
class Dependency:
    support: str
    change: Disturbance
    lag: int
    reason: str


class EcologyClock:
    """A dated process shares an interval, priority rulings and replay with the character plans."""

    def __init__(self, session):
        self._session = session
        self._plans = {}
        self._links = {}
        self._sent = set()
        self._spent = {}
        self._watered = set()
        self._effects = {}

    def _allocation(self, vein, branch, baseline, quantity, *, per_unit=None, previous=None):
        """Preview a single spend against the branch, by bloom or practitioner."""
        # A late registration may use new flow before an older bloom is due.
        # Keep earlier, unspent deliveries available to that older bloom.
        spent = self._spent.get((vein, branch), ()) if previous is None else previous
        delivered = self._session.atlas.delivered(vein).get(branch, 0)
        cursor, gaps = baseline, []
        for lo, hi in spent:
            if cursor < lo:
                gaps.append((cursor, lo))
            cursor = max(cursor, hi)
        if cursor < delivered:
            gaps.append((cursor, delivered))
        available = sum(hi - lo for lo, hi in gaps)
        if per_unit is None:
            units = remaining = min(quantity, available)
        else:
            units = min(quantity, available // per_unit)
            remaining = per_unit * units
        used = list(spent)
        for lo, hi in gaps:
            if not remaining:
                break
            take = min(remaining, hi - lo)
            used.append((lo, lo + take))
            remaining -= take
        # Adjacent draws coalesce, so ordinary recurring yields need one span.
        merged = []
        for lo, hi in sorted(used):
            if merged and merged[-1][1] == lo:
                merged[-1] = (merged[-1][0], hi)
            else:
                merged.append((lo, hi))
        return units, tuple(merged)

    def _log(self, start, *data):
        journal = self._session._journal
        journal[start:] = [["ecology", *data, journal[start:]]]

    def _schedule(self, key, change, *, first, reason, period=None, through=None, review=False,
                  via=None):
        c = self._session
        member = change.validate(c)
        world = c.atlas.place(c.wilds.member(member).place).world
        turning = Turning(world, first, reason, "What changes here?", period, through)
        baseline = Fraction()
        if isinstance(change, Bloom) and change.vein:
            baseline = c.atlas.delivered(change.vein).get(change.branch, Fraction())
        c.intervals.schedule(key, turning)
        if isinstance(change, Bloom) and change.vein:
            self._watered.add((change.vein, change.branch))
        self._plans[key] = Process(member, change, reason, review, via, baseline)
        c.background._decisions[key] = []
        return turning

    def schedule(self, key, change, *, first, reason, period=None, through=None, review=False):
        """Register a local change. An optional review pauses after an actual effect."""
        key, reason = label(key), label(reason)
        if type(change) not in CHANGES or type(review) is not bool:
            raise TypeError("give a supported ecological process and a boolean review choice")
        start = len(self._session._journal)
        turn = self._schedule(key, change, first=first, reason=reason, period=period,
                              through=through, review=review)
        self._log(start, "schedule", key, type(change).__name__, asdict(change), turn.at,
                  reason, turn.period, turn.through, review)
        return turn

    def get(self, key):
        return self._plans[label(key)]

    def connect(self, key, support, change, *, lag, reason):
        """Make one established link reactive, once per distinct episode in the support."""
        key, support, reason = map(label, (key, support, reason))
        c = self._session
        _count(lag, zero=True)
        if key in self._links or type(change) is not Disturbance:
            raise ValueError("use a new name and a downstream disturbance")
        if change.validate(c) not in c.wilds.dependants(support):
            raise ValueError("only a direct support can transmit this effect")
        self._links[key] = Dependency(support, change, lag, reason)
        self._log(len(c._journal), "connect", key, support, asdict(change), lag, reason)

    def _world(self, member):
        c = self._session
        return c.atlas.place(c.wilds.member(member).place).world

    def _delay(self, cap):
        """An already scheduled upstream sign may appear between two appointments."""
        if not self._links:
            return cap
        c = self._session
        supports = {link.support for link in self._links.values()}
        for support in supports:
            world = self._world(support)
            if not c.interiors.active(world):
                continue
            now = c.reading(world)
            for start in c.wilds._open[support].values():
                if start > now:
                    cap = min(cap, c.reference_duration(world, start - now))
        return cap

    def refresh(self):
        """Schedule the first exposure only. Averted effects remain in the history."""
        c = self._session
        todo = []
        for name, link in self._links.items():
            world = self._world(link.change.member)
            if not c.interiors.active(world) or not c.interiors.active(self._world(link.support)):
                continue
            for via in c.wilds.active(link.support):
                if (name, via) not in self._sent:
                    key = f"spread/{len(name)}/{name}/{via}"
                    if key in c.intervals._turnings:
                        raise ValueError("a turning already uses this dependency key")
                    todo.append((key, name, via, link, c.reading(world) + link.lag))
        if not todo:
            return False
        start = len(c._journal)
        for key, name, via, link, at in todo:
            self._schedule(key, link.change, first=at, reason=link.reason, via=via)
            self._sent.add((name, via))
        self._log(start, "spread", tuple(k for k, *_ in todo))
        return True

    def _preview(self, key, event):
        c, row = self._session, self.get(key)
        action = row.change
        mode = "read/" if isinstance(action, (Bloom, Weathering)) else ""
        claims = {f"{mode}habitat/{row.member}", *action.claims(c)}
        if row.via:
            claims.add(f"read/habitat/{c.wilds.pressure(row.via).member}")
        try:
            c.wilds._local(row.member)
            reason = action.blocked(self, row, event)
        except (KeyError, ValueError) as exc:
            reason = str(exc)
        return reason, tuple(sorted(claims))

    def _lift(self, pressure, reason):
        effect = self._effects.pop(pressure, None)
        c, key = self._session, f"weather/{pressure}"
        if effect and c.atlas._effects.get(key) == effect:
            c.atlas.set_environment(key, None, reason=reason)

    def _replay(self, details):
        c = self._session
        start = len(c._journal)
        match details:
            case ["schedule", key, kind, dict() as data, first, reason, period, through, review, _]:
                self.schedule(key, _CHANGES[kind](**data), first=_exact(first), reason=reason,
                              period=_exact(period), through=_exact(through), review=review)
            case ["connect", key, support, dict() as data, lag, reason, _]:
                self.connect(key, support, Disturbance(**data), lag=lag, reason=reason)
            case ["spread", _, _]:
                self.refresh()
            case ["relief", key, reason, _]:
                c.wilds.resolve(key, reason)
            case _:
                raise ValueError("unknown ecological record")
        if (len(c._journal) != start + 1 or
                json.loads(json.dumps(c._journal[-1][1:], default=str)) != details):
            raise ValueError("the recorded causes or dates of the change differ")
