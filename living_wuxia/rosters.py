"""XI.4, XI.8 and XI.18. People, whole facilities and promises over local time."""

from dataclasses import asdict, dataclass, replace
from fractions import Fraction
from itertools import combinations

from .channels import _number
from .geography import Number, label
from .identity import _Record
from .routes import minutes
from .training import _distinct


@dataclass(frozen=True, slots=True)
class Facility(_Record):
    """A single bookable unit, such as one chamber or the only working forge."""

    place: str
    source: str
    features: tuple[str, ...] = ()
    hours: str = ""


@dataclass(frozen=True, slots=True)
class Shift:
    """One complete request. Duration includes any return or recovery before reuse.

    The keeper supplies an actual willing pool. With needs or named facilities
    the whole interval requires one compatible unit. A recipient can be absent
    when a room is reserved. A repair can occupy the unit without a recipient.
    """

    name: str
    place: str
    start: Number
    duration: Number
    skill: str = ""
    power: str = ""
    hands: int = 0
    willing: tuple[str, ...] = ()
    needs: tuple[str, ...] = ()
    facilities: tuple[str, ...] = ()
    recipient: str = ""
    offers: tuple[str, ...] = ()

    def __post_init__(self):
        for field in ("name", "place", "skill", "power", "recipient"):
            value = getattr(self, field)
            if field in ("name", "place") or value != "":
                object.__setattr__(self, field, label(value))
        for field in ("willing", "needs", "facilities", "offers"):
            object.__setattr__(self, field, _distinct(getattr(self, field)))
        object.__setattr__(self, "start", minutes(self.start))
        object.__setattr__(self, "duration", minutes(self.duration, positive=True))
        if type(self.hands) is not int or self.hands < 0:
            raise ValueError("use a whole number of hands")
        if self.hands:
            if not self.skill or not self.power:
                raise ValueError("a team needs a qualification and authority")
        elif self.skill or self.power or self.willing or self.offers or not self.unit:
            raise ValueError("a request needs a team or a facility")

    @property
    def end(self):
        return self.start + self.duration

    @property
    def unit(self):
        return bool(self.needs or self.facilities)


@dataclass(frozen=True, slots=True)
class Allocation:
    shift: Shift
    workers: tuple[str, ...] = ()
    facility: str = ""

    def __post_init__(self):
        if not isinstance(self.shift, Shift):
            raise TypeError("expected a Shift")
        object.__setattr__(self, "workers", _distinct(self.workers))
        if self.facility != "":
            object.__setattr__(self, "facility", label(self.facility))
        if len(self.workers) != self.shift.hands or bool(self.facility) != self.shift.unit:
            raise ValueError("cover the entire request")


@dataclass(frozen=True, slots=True)
class Coverage:
    allocations: tuple[Allocation, ...]
    missing: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class Booking:
    institution: str
    allocation: Allocation
    by: str
    when: Fraction
    reason: str
    released: Fraction | None = None
    released_by: str = ""
    release_reason: str = ""


def _best(group):
    """Exact maximum of complete requests in a connected block of intervals."""
    best, chosen, seen = (), [], {}

    def visit(i):
        nonlocal best
        if len(chosen) + len(group) - i <= len(best):
            return
        if i == len(group):
            best = tuple(chosen)
            return
        shift, hands, units = group[i]
        busy = [a for a in chosen if a.shift.end > shift.start]
        workers = {who: a.shift.end for a in busy for who in a.workers}
        rooms = {a.facility: a.shift.end for a in busy if a.facility}
        # Different pairings can leave exactly the same availability for later requests.
        state = (i, frozenset(workers.items()), frozenset(rooms.items()))
        if seen.get(state, -1) >= len(chosen):
            return
        seen[state] = len(chosen)
        free = [who for who in hands if who not in workers]
        for facility in (units if shift.unit else ("",)):
            if facility in rooms or shift.hands > len(free):
                continue
            for team in combinations(free, shift.hands):
                chosen.append(Allocation(shift, team, facility))
                visit(i + 1)
                chosen.pop()
                if len(best) == len(group):
                    return
        visit(i + 1)

    visit(0)
    return best


class Rosters:
    """Previews test current means. Only a keeper's explicit decision books a shift."""

    def __init__(self, session):
        self._session = session
        self._facilities: dict[str, tuple[str, Facility]] = {}
        self._bookings: dict[str, Booking] = {}

    def _log(self, *event):
        self._session._journal.append(["roster", *event])

    def _world(self, place):
        world = self._session.atlas.place(place).world
        self._session.interiors._require(world)
        return world

    def provide(self, key: str, institution: str, unit: Facility, *, by: str, reason: str):
        key, institution, by, reason = map(label, (key, institution, by, reason))
        if key in self._facilities or not isinstance(unit, Facility):
            raise ValueError("give each distinct facility its own key")
        self._session.institutions.require(institution, by, "allocate")
        world = self._world(unit.place)
        if unit.hours and self._session.calendar.routine(unit.hours).world != world:
            raise ValueError("opening and facility need the same clock")
        self._facilities[key] = (institution, unit)
        self._log("provide", key, institution, asdict(unit), by, reason)

    def facility(self, key: str) -> Facility:
        return self._facilities[label(key)][1]

    def _overlaps(self, world, first, last):
        c = self._session
        now = c.reading(world)
        for booking in self._bookings.values():
            if booking.released is not None:
                continue
            item = booking.allocation
            old = item.shift
            clock = c.atlas.place(old.place).world
            if clock == world:
                start, end = old.start, old.end
            else:
                # Compare remaining times at the current rates, even for a second body.
                offset, ratio = c.reading(clock), c.ratio(clock, world)
                start = now + (old.start - offset) * ratio
                end = now + (old.end - offset) * ratio
            if start < last and first < end:
                yield item

    def busy(self, person: str, world: str, start: Number, end: Number) -> bool:
        """Does any live booking overlap this interval on the given clock?"""
        person, world = label(person), label(world)
        self._session.people.person(person)
        start, end = minutes(start), minutes(end)
        if start >= end:
            raise ValueError("expected a positive interval")
        return any(person in a.workers for a in self._overlaps(world, start, end))

    def options(self, institution: str, shift: Shift):
        """Return eligible people and compatible units before any competing new bids."""
        institution = label(institution)
        if not isinstance(shift, Shift):
            raise TypeError("expected a Shift")
        c = self._session
        if not c.institutions.active(institution):
            raise ValueError("a dissolved institution cannot assign new work")
        world = self._world(shift.place)
        if shift.start < c.reading(world) or shift.name in self._bookings:
            raise ValueError("choose a new request in the present or future")
        if shift.recipient:
            c.people.person(shift.recipient)
        return self._options(institution, shift, world, shift.start)

    def staffed(self, key: str) -> bool:
        """Recheck the booked team and unit over the remaining local interval."""
        c = self._session
        booking = self.get(key)
        allocation = booking.allocation
        shift = allocation.shift
        world = c.atlas.place(shift.place).world
        first = max(shift.start, c.reading(world))
        if (booking.released is not None or not allocation.workers or first >= shift.end
                or not c.institutions.active(booking.institution) or not c.cosmos.supported(world)):
            return False
        hands, units = self._options(booking.institution, shift, world, first, current=allocation)
        return (set(allocation.workers).issubset(hands)
                and (not shift.unit or allocation.facility in units))

    def _options(self, institution, shift, world, first, *, current=None):
        c = self._session
        busy = tuple(a for a in self._overlaps(world, first, shift.end) if a is not current)
        hands = []
        volunteers = list(shift.willing)
        for key in shift.offers:
            proposal = c.social.proposal(key)
            if proposal.proposer not in proposal.participants:
                raise ValueError("a voluntary offer must include its proposer")
            if c.social.agreed(key):
                volunteers.append(proposal.proposer)
        for who in dict.fromkeys(volunteers):
            c.people.person(who)
            if (not c.institutions.has(institution, who, shift.power)
                    or any(who in a.workers for a in busy)
                    or any(owner.busy(who, world, first, shift.end)
                           for owner in (c.calendar, c.forces, c.districts))):
                continue
            try:
                practice = c.people.practice(who, shift.skill)
            except KeyError:
                continue
            if not practice.qualified or not practice.available:
                continue
            traits = set(practice.required_traits)
            for body in c.people.mind(who).focus:
                if (c.atlas.position(body) != shift.place
                        or not traits.issubset(c.people.body(body).traits)):
                    continue
                try:
                    c.endurance.require(body, shift.skill)
                except ValueError:
                    continue
                hands.append(who)
                break
        units = []
        if shift.unit:
            candidates = (current.facility,) if current else shift.facilities or self._facilities
            for key in candidates:
                owner, unit = self._facilities[key]
                if unit.hours:
                    window = c.calendar.next(unit.hours, first, place=shift.place)
                    if not window or window.start > first or window.end < shift.end:
                        continue
                if (owner == institution and unit.place == shift.place
                        and set(shift.needs).issubset(unit.features)
                        and all(key != a.facility for a in busy)):
                    units.append(key)
        return tuple(hands), tuple(units)

    def preview(self, institution: str, shifts) -> Coverage:
        """One local timetable. Return a possible allocation without moving or hiring anyone."""
        institution = label(institution)
        self._session.institutions.get(institution)
        rows = [(item, *self.options(institution, item)) for item in shifts]
        _distinct(s.name for s, _, _ in rows)
        if len({self._world(s.place) for s, _, _ in rows}) > 1:
            raise ValueError("compare requests on one local clock")
        rows.sort(key=lambda row: row[0].start)
        group, result, end = [], [], None
        for row in rows:
            shift = row[0]
            if group and shift.start >= end:
                result.extend(_best(group))
                group = []
            end = max(end, shift.end) if group else shift.end
            group.append(row)
        result.extend(_best(group))
        covered = {a.shift.name for a in result}
        return Coverage(tuple(result), tuple(s.name for s, _, _ in rows if s.name not in covered))

    def _require(self, institution, by, shift):
        if shift.hands:
            self._session.institutions.require(institution, by, "assign")
        if shift.unit:
            self._session.institutions.require(institution, by, "allocate")

    def book(self, institution: str, allocation: Allocation, *, by: str, reason: str) -> Booking:
        institution, by, reason = map(label, (institution, by, reason))
        if not isinstance(allocation, Allocation):
            raise TypeError("expected an Allocation")
        s = allocation.shift
        self._require(institution, by, s)
        hands, units = self.options(institution, s)
        if (not set(allocation.workers).issubset(hands)
                or (s.unit and allocation.facility not in units)):
            raise ValueError("this team or facility cannot meet the request")
        item = Booking(institution, allocation, by, self._session.now, reason)
        self._bookings[s.name] = item
        self._log("book", institution, asdict(s), allocation.workers, allocation.facility, by, reason)
        return item

    def get(self, key: str) -> Booking:
        return self._bookings[label(key)]

    def release(self, key: str, *, by: str, reason: str) -> Booking:
        key, by, reason = map(label, (key, by, reason))
        old = self.get(key)
        s = old.allocation.shift
        self._require(old.institution, by, s)
        if old.released is not None or self._session.reading(self._world(s.place)) >= s.end:
            raise ValueError("this booking has already ended")
        item = replace(old, released=self._session.now, released_by=by, release_reason=reason)
        self._bookings[key] = item
        self._log("release", key, by, reason)
        return item

    def _replay(self, event):
        match event:
            case ["provide", key, institution, dict() as data, by, reason]:
                self.provide(key, institution, Facility(**data), by=by, reason=reason)
            case ["book", institution, dict() as data, workers, facility, by, reason]:
                shift = Shift(**dict(data, start=_number(data["start"]),
                                     duration=_number(data["duration"])))
                self.book(institution, Allocation(shift, workers, facility), by=by, reason=reason)
            case ["release", key, by, reason]:
                self.release(key, by=by, reason=reason)
            case _:
                raise ValueError("invalid roster event")
