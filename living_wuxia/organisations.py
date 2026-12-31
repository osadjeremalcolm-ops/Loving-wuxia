"""Scale VIII. Unnamed direct members, primary affiliations and supported places.

A person with a face has ordinary Phase XI roles. Everyone else on the direct
roll belongs to one disjoint group. Neither a territorial census nor a treaty
adds members. A post or an assessment never supplies an individual ability.
"""

from collections import Counter
from collections.abc import Mapping
from dataclasses import asdict, dataclass
from fractions import Fraction

from .channels import _number
from .geography import label
from .musters import invoke_formation
from .organisation_scale import sect_bands
from .realms import REALMS, realm
from .standards import _count


@dataclass(frozen=True, slots=True)
class MemberGroup:
    """One principal assignment and current realm. Zero denotes conventional personnel."""

    role: str
    rank: int
    people: int
    station: str

    def __post_init__(self):
        object.__setattr__(self, "role", label(self.role))
        object.__setattr__(self, "station", label(self.station))
        _count(self.people, positive=True)
        if _count(self.rank):
            realm(self.rank)

    @property
    def key(self):
        return self.role, self.rank, self.station


@dataclass(frozen=True, slots=True)
class RegisterEntry:
    when: Fraction
    groups: tuple[MemberGroup, ...]
    reason: str


@dataclass(frozen=True, slots=True)
class Membership:
    when: Fraction
    named: frozenset[str]
    groups: tuple[MemberGroup, ...]
    ranks: tuple[int, ...]
    unknown: frozenset[str]

    @property
    def direct(self):
        return sum(self.ranks) + len(self.unknown)

    @property
    def conventional(self):
        return self.ranks[0]

    @property
    def cultivators(self):
        return sum(self.ranks[1:])

    @property
    def strongest(self):
        return max((rank for rank, n in enumerate(self.ranks) if n), default=None)

    @property
    def comparisons(self):
        """Comparable rolls only. A member might be elsewhere or unable to act."""
        return sect_bands(self.direct, strongest=None if self.unknown else self.strongest)


@dataclass(frozen=True, slots=True)
class IntakeSupport:
    when: Fraction
    beds: int
    commuters: int
    meals: int
    teaching: int
    bookings: tuple[tuple[str, int], ...]
    evidence: str


@dataclass(frozen=True, slots=True)
class IntakeReport:
    occupied: int
    published: int
    supported: int
    unavailable: tuple[str, ...]
    limits: tuple[str, ...]
    closed: bool

    @property
    def vacancies(self):
        return 0 if self.closed else max(0, self.supported - self.occupied)

    @property
    def shortfall(self):
        return max(0, self.occupied - self.supported)


class Organisations:
    def __init__(self, session):
        self._session = session
        self._rolls: dict[str, list[RegisterEntry]] = {}
        self._provision: dict[str, list[IntakeSupport]] = {}
        self._primary = {}

    def _log(self, *event):
        self._session._journal.append(["organisation", *event])

    def _active(self, school):
        if not self._session.institutions.active(school):
            raise ValueError("the institution has dissolved")

    def history(self, school):
        return tuple(self._rolls[label(school)])

    def _groups(self, school):
        rows = self._rolls.get(school)
        if rows and self._session.institutions.active(school):
            return rows[-1].groups
        return ()

    def report(self, school):
        school = label(school)
        c = self._session
        people = c.institutions.members(school)
        groups = self._groups(school)
        counts = [0] * (len(REALMS) + 1)
        for group in groups:
            counts[group.rank] += group.people
        unknown = set()
        for person in people:
            try:
                rank = c.progression.get(person).rank
            except KeyError:
                unknown.add(person)
            else:
                counts[rank] += 1
        return Membership(c.now, people, groups, tuple(counts), frozenset(unknown))

    def occupied(self, school, role):
        """Retain named seats until formally released, consistent with XI.5."""
        school, role = label(school), label(role)
        unnamed = sum(g.people for g in self._groups(school) if g.role == role)
        return unnamed + sum(r.until is None and r.role == role
                             for r in self._session.institutions.roll(school))

    def _entry(self, school, groups, reason):
        entry = RegisterEntry(self._session.now, tuple(groups), reason)
        self._rolls.setdefault(school, []).append(entry)
        return entry

    def _aggregate(self, groups):
        if isinstance(groups, (str, bytes, Mapping)):
            raise TypeError("supply a sequence of membership groups")
        counts = Counter()
        for group in groups:
            if not isinstance(group, MemberGroup):
                raise TypeError("expected a MemberGroup")
            self._session.atlas.place(group.station)
            counts[group.key] += group.people
        return counts

    @staticmethod
    def _rows(counts):
        return tuple(MemberGroup(role, rank, n, station)
                     for (role, rank, station), n in counts.items() if n)

    def census(self, school, groups, *, source):
        """Open a roll beside its existing named holders. Never copy the latter."""
        school, source = label(school), label(source)
        self._active(school)
        if school in self._rolls:
            raise ValueError("record later changes against the opening roll")
        rows = self._rows(self._aggregate(groups))
        entry = self._entry(school, rows, source)
        self._log("census", school, [asdict(row) for row in rows], source)
        return entry

    def _propose(self, school, remove, add):
        self._active(school)
        counts = self._aggregate(self._rolls[school][-1].groups)
        counts.subtract(remove)
        if any(n < 0 for n in counts.values()):
            raise ValueError("the specified members are not on this roll")
        counts.update(add)
        growth = Counter()
        for (role, rank, place), n in add.items():
            growth[role] += n
        for (role, rank, place), n in remove.items():
            growth[role] -= n
        admissions = self._session.admissions
        for role, n in growth.items():
            if n > 0:
                opening = admissions.current_opening(school, role)
                if opening is not None and n > admissions.vacancies(opening):
                    raise ValueError("the additional members exceed the supported places")
        return self._rows(counts)

    def change(self, school, *, remove=(), add=(), evidence):
        """Record resolved admissions, departures, postings or promotions together."""
        school, evidence = label(school), label(evidence)
        old, new = self._aggregate(remove), self._aggregate(add)
        if old == new:
            raise ValueError("identify what changed on the roll")
        rows = self._propose(school, old, new)
        entry = self._entry(school, rows, evidence)
        self._log("change", school, [asdict(g) for g in self._rows(old)],
                  [asdict(g) for g in self._rows(new)], evidence)
        return entry

    def transfer(self, school, destination, groups, *, evidence):
        """Shift allegiance in a schism or union. Neither people nor posts move site."""
        school, destination, evidence = map(label, (school, destination, evidence))
        counts = self._aggregate(groups)
        if school == destination or not counts:
            raise ValueError("transfer members between different rolls")
        before = self._propose(school, counts, {})
        after = self._propose(destination, {}, counts)
        self._entry(school, before, evidence)
        self._entry(destination, after, evidence)
        self._log("transfer", school, destination, [asdict(g) for g in self._rows(counts)], evidence)

    def identify(self, school, group, person, *, by, evidence):
        """Give an existing holder a face without filling another seat or granting powers."""
        school, person, by, evidence = map(label, (school, person, by, evidence))
        c = self._session
        counts = self._aggregate((group,))
        if group.people != 1 or group.rank != c.progression.get(person).rank:
            raise ValueError("identify one holder at their established rank")
        if c.institutions.roles(school, person):
            raise ValueError("this member already has a name on the roll")
        rows = self._propose(school, counts, {})
        role = c.institutions._grant(school, person, group.role, by=by, reason=evidence)
        self._entry(school, rows, evidence)
        self._log("identify", school, asdict(group), person, by, evidence)
        return role

    def affiliate(self, person, school, *, evidence):
        """Select the primary tie for demographic purposes only. None clears it."""
        person, evidence = label(person), label(evidence)
        self._session.people.person(person)
        if school is not None:
            school = label(school)
            self._active(school)
            if person not in self._session.institutions.members(school):
                raise ValueError("establish membership before selecting the primary tie")
        self._primary[person] = school
        self._log("affiliate", person, school, evidence)

    def primary(self, person):
        person = label(person)
        school = self._primary.get(person)
        if school is not None and person in self._session.institutions.members(school):
            return school
        return None

    def _departure(self, school, person):
        if (self._primary.get(person) == school
                and not self._session.institutions.roles(school, person)):
            del self._primary[person]

    def support(self, opening, *, beds, meals, teaching, evidence, commuters=0, bookings=None):
        """Measure this opening's own provision. Additional classes use XI bookings."""
        opening, evidence = label(opening), label(evidence)
        c = self._session
        school = c.admissions.school(opening)
        self._active(school)
        if c.admissions.closure(opening):
            raise ValueError("this opening has closed")
        if bookings is None:
            bookings = {}
        if not isinstance(bookings, Mapping):
            raise TypeError("supply places per booking")
        linked = {}
        for name, n in bookings.items():
            name = label(name)
            course = c.rosters.get(name)
            if course.institution != school or not course.allocation.workers or name in linked:
                raise ValueError("link a staffed class of this institution once")
            if any(name in dict(items[-1].bookings) and not c.admissions.closure(other)
                   for other, items in self._provision.items() if other != opening):
                raise ValueError("these places are already promised elsewhere")
            linked[name] = _count(n, positive=True)
        terms = IntakeSupport(c.now, _count(beds), _count(commuters), _count(meals),
                              _count(teaching), tuple(linked.items()), evidence)
        self._provision.setdefault(opening, []).append(terms)
        self._log("support", opening, beds, meals, teaching, commuters, linked, evidence)
        return terms

    def provisions(self, opening):
        return tuple(self._provision.get(label(opening), ()))

    def _staffed(self, name):
        c = self._session
        booking = c.rosters.get(name)
        shift = booking.allocation.shift
        world = c.atlas.place(shift.place).world
        if booking.released is not None or c.reading(world) >= shift.end or not c.cosmos.supported(world):
            return False
        for person in booking.allocation.workers:
            skill = c.people.practice(person, shift.skill)
            if not (skill.qualified and skill.available
                    and c.institutions.has(booking.institution, person, shift.power)):
                return False
            if not any(c.atlas.position(b) == shift.place and
                       set(skill.required_traits).issubset(c.people.body(b).traits)
                       for b in c.people.mind(person).focus):
                return False
        return True

    def intake(self, opening):
        """A shortfall raises a problem for the school. It never dismisses a pupil."""
        opening = label(opening)
        c = self._session
        school, post = c.admissions.school(opening), c.admissions.opening(opening)
        used = self.occupied(school, post.role)
        limits = {"published": post.capacity}
        unavailable = []
        if opening in self._provision:
            plan = self._provision[opening][-1]
            teaching = plan.teaching
            for name, places in plan.bookings:
                if self._staffed(name):
                    teaching += places
                else:
                    unavailable.append(name)
            limits.update(lodging=plan.beds + plan.commuters, meals=plan.meals, teaching=teaching)
        closed = bool(c.admissions.closure(opening)) or not c.institutions.active(school)
        capacity = min(limits.values())
        return IntakeReport(used, post.capacity, capacity, tuple(unavailable),
                            tuple(name for name, value in limits.items() if value == capacity), closed)

    def _replay(self, event):
        def groups(data):
            return tuple(MemberGroup(**row) for row in data)

        match event:
            case ["census", school, list() as rows, source]:
                self.census(school, groups(rows), source=source)
            case ["change", school, list() as old, list() as new, evidence]:
                self.change(school, remove=groups(old), add=groups(new), evidence=evidence)
            case ["transfer", school, destination, list() as rows, evidence]:
                self.transfer(school, destination, groups(rows), evidence=evidence)
            case ["identify", school, dict() as group, person, by, evidence]:
                self.identify(school, MemberGroup(**group), person, by=by, evidence=evidence)
            case ["affiliate", person, school, evidence]:
                self.affiliate(person, school, evidence=evidence)
            case ["support", key, beds, meals, teaching, commuters, dict() as bookings, evidence]:
                self.support(key, beds=beds, meals=meals, teaching=teaching,
                             commuters=commuters, bookings=bookings, evidence=evidence)
            case ["formation", objective, dict() as duties, needed, function, until,
                  minimum, dict() as costs, answer, reason, consequence]:
                invoke_formation(self._session, objective, duties, needed=needed, function=function,
                                 until=_number(until), minimum=minimum, answer=answer, reason=reason,
                                 costs={k: _number(v) for k, v in costs.items()},
                                 consequence=consequence)
            case _:
                raise ValueError("unknown organisation event")
