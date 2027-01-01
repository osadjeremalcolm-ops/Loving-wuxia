"""XI.12–13 and XVI. A private family tree, distinct from a house's recognition.

Time alone never creates a partner, a child, a bloodline or a death. A keeper
can date established events, with live checks at the relevant local instant.
"""

from collections import deque
from dataclasses import KW_ONLY, asdict, dataclass, replace
from fractions import Fraction
import json
from secrets import randbelow

from .census import Change
from .era_scale import YEAR
from .geography import _fields, label
from .gifts import Gift
from .harvest import _count, _exact
from .identity import Body, Person
from .intervals import Turning
from .training import _distinct


def _record(row, field, kind):
    value = getattr(row, field)
    if type(value) is dict:
        value = kind(**value)
        object.__setattr__(row, field, value)
    if type(value) is not kind:
        raise TypeError(f"expected a {kind.__name__}")


def _optional(row, *fields):
    for field in fields:
        if getattr(row, field) != "":
            _fields(row, required=(field,))


@dataclass(frozen=True, slots=True)
class BloodTransmission:
    """An individual potential manifestation with a fixed one-based ticket.

    Give a new instance, its actual ancestral source and the keeper's own
    sampling weights. Different branches can express the same origin differently.
    """

    key: str
    ancestor: str
    source: str
    gift: Gift
    _: KW_ONLY
    share: int = 1
    total: int = 1
    ticket: int | None = None

    def __post_init__(self):
        _fields(self, required=("key", "ancestor", "source"))
        _record(self, "gift", Gift)
        _count(self.share, zero=True)
        _count(self.total)
        if self.ticket is None:
            # Draw once when the finding is prepared. Reloads use the recorded ticket.
            object.__setattr__(self, "ticket", 1 if self.total == 1 else 1 + randbelow(self.total))
        if max(self.share, _count(self.ticket)) > self.total:
            raise ValueError("the share and ticket must fit the family table")
        if self.key == self.source:
            raise ValueError("the descendant needs a separate gift")

    @property
    def carried(self):
        return self.ticket <= self.share

    def _draw(self, c, child, reason):
        field = f"descent/{self.key}"
        weights = (("carried", self.share), ("absent", self.total - self.share))
        c.lives.weigh(child, field, [(k, n) for k, n in weights if n],
                      basis=f"{self.ancestor} · {self.source} · {reason}")
        c.lives.draw(child, field, ticket=self.ticket)


@dataclass(frozen=True, slots=True)
class BloodlineMember:
    person: str
    distance: int
    key: str
    state: str
    living: bool
    expressions: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class Descent:
    when: Fraction
    person: str
    parents: tuple[str, ...]
    reason: str
    blood: tuple[BloodTransmission, ...]
    born: bool


def _family(person, parents, blood):
    parents = _distinct(parents)
    if not parents or person in parents:
        raise ValueError("give distinct parents other than the descendant")
    blood = tuple(BloodTransmission(**x) if type(x) is dict else x for x in blood)
    if any(type(x) is not BloodTransmission for x in blood):
        raise TypeError("supply individual transmission findings")
    _distinct(x.key for x in blood)
    _distinct(x.source for x in blood)
    return parents, blood


def _census(c, row, person, series, *, birth):
    """Preview the ordinary population cascade, preserving visitors and absences."""
    if not series:
        return None
    current = c.censuses.latest(series)
    profile = row.change.profile if birth else c.people.person(person)
    if (not c.atlas.contains(current.place, row.place)
            or not any(c.atlas.contains(current.place, home) for home in profile.homes)):
        raise ValueError("the event needs a resident of this census area")
    totals = current.totals
    change = Change(births=int(birth), deaths=int(not birth), overnight_guests=totals.overnight_guests,
                    day_visitors=totals.day_visitors)
    c.population._cascade(c.population._project(series, change, row.reason))
    return change


@dataclass(frozen=True, slots=True)
class Birth:
    """One established birth. This never implies a wedding, adoption or a public record."""

    person: str
    profile: Person
    body: Body
    parents: tuple[str, ...]
    _: KW_ONLY
    blood: tuple[BloodTransmission, ...] = ()
    series: str = ""
    year_minutes: int = YEAR

    def __post_init__(self):
        _fields(self, required=("person",))
        _optional(self, "series")
        _record(self, "profile", Person)
        _record(self, "body", Body)
        _count(self.year_minutes)
        parents, blood = _family(self.person, self.parents, self.blood)
        object.__setattr__(self, "parents", parents)
        object.__setattr__(self, "blood", blood)

    def claims(self):
        yield f"account/{self.person}"
        for person in self.parents:
            yield f"read/person/{person}"
        for potential in self.blood:
            yield f"read/gift/{potential.source}"
            yield f"gift/{potential.key}"

    def check(self, book, row):
        c, who = book._session, self.person
        if (who in c.people._bodies or who in c.lives._concept or who in c.atlas._positions
                or c.atlas.budgets(who) or who in c.longevity._clocks
                or who in c.markets._cash or who in c.institutions._history
                or who in c.districts._funds or who in c.courts._polities
                or who in c.people._communities
                or any(ware.owner == who for ware in c.markets._goods.values())):
            raise ValueError("the new life needs an unused identity")
        c._inherit_memories(None, who)
        if set(self.parents).intersection(c.background.protected()):
            raise ValueError("a protected person's parentage requires a personal ruling")
        for home in self.profile.homes:
            c.atlas.place(home)
        book._check(who, self.parents, self.blood)
        return _census(c, row, who, self.series, birth=True)

    def apply(self, book, row, event):
        c, who = book._session, self.person
        change = self.check(book, row)
        c.lives.begin(who, f"Births at {row.place}", concept=row.reason)
        c.lives.choose(who, "name", self.profile.name, reason=row.reason)
        for potential in self.blood:
            potential._draw(c, who, row.reason)
        c.lives.enter(who, self.profile, self.body, place=row.place, reason=row.reason)
        c.longevity.register(who, 0, year_minutes=self.year_minutes, reason=row.reason)
        book._enter(who, self.parents, self.blood, row.reason, born=True)
        if change:
            c.censuses.project(self.series, change, source=row.reason)
        return f"{self.profile.name} was born at {row.place}."


@dataclass(frozen=True, slots=True)
class Development:
    """A documented change in life stage, with a minimum age and a prior state."""

    person: str
    before: str
    after: str
    years: int

    def __post_init__(self):
        _fields(self, required=("person", "before", "after"))
        _count(self.years)
        if self.before == self.after:
            raise ValueError("name the changed stage")

    def claims(self):
        return ()

    def check(self, book, row):
        c = book._session
        if c.people.person(self.person).development != self.before:
            raise ValueError("the previous life stage no longer matches")
        if c.longevity.exposure(self.person).age < self.years:
            raise ValueError("this body has not lived long enough")

    def apply(self, book, row, event):
        c = book._session
        profile = replace(c.people.person(self.person), development=self.after)
        c.people.revise_person(self.person, profile, reason=row.reason)
        c.background._last_present[self.person] = c.now
        return f"{profile.name} entered a new stage. {self.after}"


@dataclass(frozen=True, slots=True)
class Passing:
    """An adjudicated death, never an automatic consequence of a lifespan forecast."""

    person: str
    trace: str
    remains: str
    _: KW_ONLY
    series: str = ""
    continuation: str = ""
    window: int = 0

    def __post_init__(self):
        _fields(self, required=("person", "trace", "remains"))
        _optional(self, "series", "continuation")
        if _count(self.window, zero=True) and not self.continuation:
            raise ValueError("a return window needs a continuing subject")

    def claims(self):
        return (f"soul/{self.trace}",)

    def check(self, book, row):
        c = book._session
        trace = c.souls.get(self.trace)
        if (trace.person != self.person or trace.state != "embodied"
                or len(c.people.mind(self.person).bodies) != 1):
            raise ValueError("resolve this individual's actual vessels and soul first")
        return _census(c, row, self.person, self.series, birth=False)

    def apply(self, book, row, event):
        c = book._session
        change = self.check(book, row)
        c.souls.die(self.trace, cause=row.reason, remains=self.remains,
                    continuation=self.continuation or None, window=self.window or None)
        if change:
            c.censuses.project(self.series, change, source=row.reason)
        return f"{self.person} died. Their household interests await separate rulings."


CHANGES = (Birth, Development, Passing)
_TYPES = {kind.__name__: kind for kind in CHANGES}


@dataclass(frozen=True, slots=True)
class LifeEvent:
    place: str
    change: Birth | Development | Passing
    reason: str
    review: bool
    requires: tuple[str, ...]


class Lineages:
    def __init__(self, session):
        self._session = session
        self._plans = {}
        self._births = {}
        self._descent = {}
        self._children = {}
        self._sources = {}
        self._attempts = set()
        self._branches = {}

    def _log(self, start, *data):
        journal = self._session._journal
        journal[start:] = [["lineage", *data, journal[start:]]]

    def descent(self, person):
        return self._descent[label(person)]

    def _walk(self, who, *, down):
        """Minimum known distance, counting a shared ancestor just once."""
        who = label(who)
        self._session.people.person(who)
        found, pending = {}, deque([(who, 0)])
        while pending:
            current, depth = pending.popleft()
            if down:
                neighbours = self._children.get(current, ())
            else:
                entry = self._descent.get(current)
                neighbours = entry.parents if entry else ()
            for relative in neighbours:
                if relative not in found:
                    found[relative] = depth + 1
                    pending.append((relative, depth + 1))
        return found

    def ancestors(self, person):
        return self._walk(person, down=False)

    def descendants(self, person, *, living=False):
        rows = self._walk(person, down=True)
        if not living:
            return rows
        return {k: n for k, n in rows.items() if self._session.people.experience(k).state != "ended"}

    def source(self, key):
        """The original finding survives dormancy, awakening or a later transfer."""
        return self._sources[label(key)]

    def bloodline(self, source, *, living=False):
        """Follow recorded transmissions, never assume results for untested relatives."""
        c, source = self._session, label(source)
        founder = c.gifts.history(source)[0].owner
        distances = self.descendants(founder)
        queue = deque([(founder, source, True)])
        rows = []
        while queue:
            who, key, carried = queue.popleft()
            alive = c.people.experience(who).state != "ended"
            if carried:
                queue.extend(self._branches.get(key, ()))
            if living and not alive:
                continue
            effects = ()
            if not carried:
                state = "absent"
            elif not alive:
                state = "ended"
            elif c.gifts.holder(key) != who or c.people._owners.get(who) != who:
                state = "separated"
            elif c.gifts.get(key).dormant:
                state = "dormant"
            elif not set(c.gifts.get(key).traits) <= set(c.people.body(who).traits):
                state = "incompatible"
            else:
                state, effects = "expressed", c.gifts.get(key).expressions
            rows.append(BloodlineMember(who, distances.get(who, 0), key, state, alive, effects))
        return tuple(sorted(rows, key=lambda r: r.distance))

    def _check(self, who, parents, blood):
        c = self._session
        if who in self._descent:
            raise ValueError("this descent is already established")
        ancestors = set(parents)
        for parent in parents:
            ancestors.update(self.ancestors(parent))
        if who in ancestors:
            raise ValueError("descent cannot form a cycle")
        for result in blood:
            if result.key in self._sources or result.key in c.gifts._history:
                raise ValueError("this manifestation already has a history")
            original = c.gifts.history(result.source)[0]
            if (result.ancestor not in ancestors or original.owner != result.ancestor
                    or original.action != "grant"):
                raise ValueError("trace the original gift to an established ancestor")

    def _enter(self, who, parents, blood, reason, *, born):
        c = self._session
        entry = Descent(c.now, who, parents, reason, blood, born)
        self._descent[who] = entry
        for parent in parents:
            self._children.setdefault(parent, []).append(who)
        for finding in blood:
            if finding.carried:
                c.gifts.grant(finding.key, who, finding.gift, reason=reason)
            self._sources[finding.key] = finding
            self._branches.setdefault(finding.source, []).append((who, finding.key, finding.carried))
        return entry

    def record(self, person, parents, *, reason, blood=()):
        """Establish the descent of a life already in play, including a dead ancestor."""
        who, reason = map(label, (person, reason))
        c = self._session
        if c.people.owner(who) != who:
            raise ValueError("name the person by their primary body")
        parents, blood = _family(who, parents, blood)
        self._check(who, parents, blood)
        start = len(c._journal)
        row = self._enter(who, parents, blood, reason, born=False)
        self._log(start, "record", who, parents, reason, tuple(asdict(x) for x in blood))
        return row

    def schedule(self, key, change, *, place, first, reason, review=False):
        key, place, reason = map(label, (key, place, reason))
        if type(change) not in CHANGES or type(review) is not bool:
            raise TypeError("give a life event and a boolean review choice")
        c = self._session
        world = c.atlas.place(place).world
        c.interiors._require(world)
        # Bind a future life to the exact birth that made it eligible. A
        # cancelled birth must never hand its milestones to a reused name.
        people = change.parents if isinstance(change, Birth) else (change.person,)
        required = []
        for who in people:
            if who not in c.people._people:
                birth = self._births.get(who)
                if not birth or c.intervals.next_at(birth) is None:
                    raise ValueError("establish the person or schedule their birth first")
                required.append(birth)
        turning = Turning(world, first, reason, "How does this change the family?")
        start = len(c._journal)
        c.intervals.schedule(key, turning)
        self._plans[key] = LifeEvent(place, change, reason, review, tuple(required))
        if isinstance(change, Birth):
            self._births[change.person] = key
        c.background._decisions[key] = []
        self._log(start, "schedule", key, type(change).__name__, asdict(change), place,
                  turning.at, reason, review)
        return turning

    def get(self, key):
        return self._plans[label(key)]

    def _preview(self, key, event):
        row, c = self.get(key), self._session
        change = row.change
        who = change.person
        claims = {f"person/{who}", *change.claims()}
        if series := getattr(change, "series", ""):
            claims.add(f"census/{series}")
        try:
            c.interiors._require(c.atlas.place(row.place).world)
            for birth in row.requires:
                decisions = c.background.history(birth)
                if not decisions or not decisions[0].successes:
                    raise ValueError("the required birth never took place")
            if who in c.background.protected():
                raise ValueError("this life remains under personal control")
            if not isinstance(change, Birth):
                if (c.people.owner(who) != who or c.people.experience(who).state == "ended"
                        or c.atlas.position(who) != row.place):
                    raise ValueError("the named life is absent or has ended")
            change.check(self, row)
        except (ValueError, KeyError) as exc:
            return str(exc), tuple(sorted(claims))
        return "", tuple(sorted(claims))

    def _replay(self, details):
        c = self._session
        start = len(c._journal)
        match details:
            case ["record", who, parents, reason, list() as items, _]:
                self.record(who, parents, reason=reason, blood=tuple(BloodTransmission(**x) for x in items))
            case ["schedule", key, kind, dict() as data, place, first, reason, review, _]:
                self.schedule(key, _TYPES[kind](**data), place=place, first=_exact(first),
                              reason=reason, review=review)
            case _:
                raise ValueError("unknown family event")
        if (len(c._journal) != start + 1 or
                json.loads(json.dumps(c._journal[-1][1:], default=str)) != details):
            raise ValueError("the recorded lineage or date does not match")
