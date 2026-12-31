"""Lived body years and private estimates of renewal. No estimate ends a life."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from fractions import Fraction
from typing import TYPE_CHECKING

from .geography import Number, label
from .routes import minutes

if TYPE_CHECKING:
    from .chronicle import Chronicle


@dataclass(frozen=True, slots=True)
class Renewal:
    """Total healthy years from birth, less a persistent loss in the same units.

    No total means open-ended, optionally conditional on a named support.
    An observed process of decline can give a separate horizon in years from
    this assessment, even for someone already beyond the natural estimate.
    """

    total: Number | None = None
    loss: Number = 0
    depends_on: str = ""
    decline: str = ""
    horizon: Number | None = None

    def __post_init__(self):
        for name in ("total", "loss", "horizon"):
            value = getattr(self, name)
            if name == "loss" or value is not None:
                object.__setattr__(self, name, minutes(value, name))
        for name in ("depends_on", "decline"):
            text = getattr(self, name)
            if not isinstance(text, str):
                raise TypeError("support and decline must be text")
            object.__setattr__(self, name, text.strip())
        if self.loss and (self.total is None or self.loss > self.total):
            raise ValueError("loss needs a sufficient finite lifetime estimate")
        if self.horizon is not None and not self.decline:
            raise ValueError("identify the process setting this horizon")


@dataclass(frozen=True, slots=True)
class Exposure:
    """Body minutes since registration and the current owner's separate People clock."""

    age: Fraction
    elapsed: Fraction
    year_minutes: Fraction
    registered: Fraction
    reason: str
    owner: str | None
    state: str
    clock_body: str | None
    mind_elapsed: Fraction | None
    mind_active: Fraction | None


@dataclass(frozen=True, slots=True)
class RenewalChange:
    when: Fraction
    age: Fraction
    renewal: Renewal
    reason: str
    restored: str | None = None
    cost: str | None = None


@dataclass(frozen=True, slots=True)
class Forecast:
    """Overrun measures years beyond the adjusted lifetime, independent of a horizon."""

    age: Fraction
    renewal: Renewal
    remaining: Fraction | None
    overrun: Fraction


@dataclass
class _Clock:
    registered: Fraction
    initial: Fraction
    year_minutes: Fraction
    reason: str
    elapsed: Fraction = Fraction()

    @property
    def age(self):
        return self.initial + self.elapsed / self.year_minutes


def _exact(value):
    if not isinstance(value, str):
        raise ValueError("expected an exact quantity")
    return Fraction(value)


def _renewal(data):
    fields = data.copy()
    for name in ("total", "loss", "horizon"):
        if name == "loss" or fields[name] is not None:
            fields[name] = _exact(fields[name])
    return Renewal(**fields)


class Longevity:
    def __init__(self, session: Chronicle):
        self._session = session
        self._clocks: dict[str, _Clock] = {}
        self._changes: dict[str, list[RenewalChange]] = {}

    def _log(self, *event):
        self._session._journal.append(["longevity", *event])

    def _living(self, body):
        body = label(body)
        people = self._session.people
        if people.experience(people.owner(body)).state == "ended":
            raise ValueError("this life has ended")
        return body

    def register(self, body: str, age: Number, *, year_minutes: Number = 365 * 24 * 60,
                 reason: str) -> Exposure:
        """Give the age at this instant. Keep one fixed measure of a year across worlds."""
        body, reason = self._living(body), label(reason)
        if body in self._clocks:
            raise ValueError("age already registered for this body")
        age = minutes(age, "age")
        year_minutes = minutes(year_minutes, "year length", positive=True)
        self._clocks[body] = _Clock(self._session.now, age, year_minutes, reason)
        self._changes[body] = []
        self._log("register", body, age, year_minutes, reason)
        return self.exposure(body)

    def _advance(self, elapsed: dict[str, Fraction]):
        """Chronicle owns the advance event. Resolve each location before applying any age."""
        atlas, people = self._session.atlas, self._session.people
        increments = []
        for body, clock in self._clocks.items():
            try:
                owner = people.owner(body)
            except KeyError:
                continue  # A lost secondary body retains its final age and history.
            if people.experience(owner).state != "ended":
                world = atlas.place(atlas.position(body)).world
                increments.append((clock, elapsed[world]))
        for clock, duration in increments:
            clock.elapsed += duration

    def exposure(self, body: str) -> Exposure:
        body = label(body)
        clock = self._clocks[body]
        fields = clock.age, clock.elapsed, clock.year_minutes, clock.registered, clock.reason
        people = self._session.people
        try:
            owner = people.owner(body)
        except KeyError:
            return Exposure(*fields, None, "lost", None, None, None)
        mind = people.experience(owner)
        return Exposure(*fields, owner, mind.state, mind.clock_body, mind.elapsed, mind.active)

    def history(self, body: str) -> tuple[RenewalChange, ...]:
        return tuple(self._changes[label(body)])

    def _record(self, body, renewal, reason, restored=None, cost=None):
        body = self._living(body)
        if not isinstance(renewal, Renewal):
            raise TypeError("expected a Renewal")
        entry = RenewalChange(self._session.now, self._clocks[body].age, renewal, reason,
                              restored, cost)
        self._changes[body].append(entry)
        if restored is None:
            self._log("revise", body, asdict(renewal), reason)
        else:
            self._log("rejuvenate", body, asdict(renewal), restored, cost)
        return entry

    def revise(self, body: str, renewal: Renewal, *, reason: str) -> RenewalChange:
        """Record a new prognosis independently of realms, form or public diagnosis."""
        return self._record(body, renewal, label(reason))

    def rejuvenate(self, body: str, renewal: Renewal, *, restored: str, cost: str) -> RenewalChange:
        """Document an actual restoration and price paid. Any reserve payment is separate."""
        return self._record(body, renewal, "Rejuvenation", label(restored), label(cost))

    def forecast(self, body: str) -> Forecast | None:
        """None before assessment. A forecast with no remaining limit is open-ended."""
        body = label(body)
        history = self._changes[body]
        if not history:
            return None
        entry = history[-1]
        age, renewal = self._clocks[body].age, entry.renewal
        remaining, overrun = None, Fraction()
        if renewal.total is not None:
            balance = renewal.total - renewal.loss - age
            remaining, overrun = max(Fraction(), balance), max(Fraction(), -balance)
        if renewal.horizon is not None:
            remaining = max(Fraction(), renewal.horizon - (age - entry.age))
        return Forecast(age, renewal, remaining, overrun)

    def _replay(self, event):
        match event:
            case ["register", body, age, year, reason]:
                self.register(body, _exact(age), year_minutes=_exact(year), reason=reason)
            case ["revise", body, dict() as data, reason]:
                self.revise(body, _renewal(data), reason=reason)
            case ["rejuvenate", body, dict() as data, restored, cost]:
                self.rejuvenate(body, _renewal(data), restored=restored, cost=cost)
            case _:
                raise ValueError("unknown longevity event")
