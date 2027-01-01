"""XIV.10–14 and XIV.17–18. Private rolls, mixed outcomes and exceptional service."""

from dataclasses import asdict, dataclass, replace
from fractions import Fraction

from .channels import _number
from .era_scale import DAY
from .geography import earliest, label
from .harvest import _count
from .identity import _Record
from .routes import minutes
from .training import _distinct


@dataclass(frozen=True, slots=True)
class Command(_Record):
    leader: str
    purpose: str
    terms: str
    withdrawal: str
    condition: str
    support: str
    private_aim: str = ""


@dataclass(frozen=True, slots=True)
class Standing(_Record):
    """The current roll. Injury can coexist with service or captivity."""

    state: str
    place: str = ""
    injury: str = ""
    unavailable: str = ""

    def __post_init__(self):
        _Record.__post_init__(self)
        if self.state not in ("present", "captive", "missing", "dead", "dispersed",
                              "defected", "discharged"):
            raise ValueError("specify one whereabouts")
        if ((self.state == "present" and not self.place)
                or (self.state == "missing" and self.place)):
            raise ValueError("locate those present and leave missing people unlocated")

    @property
    def ready(self):
        return self.state == "present" and not self.unavailable


@dataclass(frozen=True, slots=True)
class RollEntry:
    when: Fraction
    standing: Standing
    evidence: str


@dataclass(frozen=True, slots=True)
class Tally:
    promised: int
    joined: int
    present: int
    ready: int
    hurt_here: int
    captive: int
    hurt_captive: int
    missing: int
    dead: int
    dispersed: int
    defected: int
    discharged: int


@dataclass(frozen=True, slots=True)
class Objective(_Record):
    place: str
    question: str
    commands: tuple[str, ...]
    constraint: str


@dataclass(frozen=True, slots=True)
class Turn:
    when: Fraction
    answer: str
    reason: str
    consequence: str


@dataclass(frozen=True, slots=True)
class FieldDuty:
    body: str
    place: str
    feat: str
    authority: str
    since: Fraction
    until: Fraction
    recovery: Fraction
    released: str = ""


@dataclass(frozen=True, slots=True)
class Deployment:
    """An estimate in campaign minutes. It grants neither access nor aid."""

    packed: Fraction
    departure: Fraction
    arrival: Fraction
    ready: Fraction
    gap: Fraction


class Forces:
    """Use one stable roll mark per individual. Rolls never add to a population census."""

    def __init__(self, session):
        self._session = session
        self._commands = {}
        self._rolls = {}
        self._owners = {}
        self._objectives = {}
        self._turns = {}
        self._duties = {}
        # Derived on replay of actual issues, musters and field decisions.
        self._ration_windows = {}
        self._field_supplied = set()
        self._enlistments = {}
        self._asked_at = {}
        self._operations = {}

    def _log(self, *event):
        self._session._journal.append(["force", *event])

    def commission(self, key, command: Command, *, promised):
        key = label(key)
        if key in self._commands or not isinstance(command, Command):
            raise ValueError("use a new command and describe its purpose")
        self._commands[key] = (command, _count(promised, zero=True))
        self._rolls[key] = {}
        self._log("commission", key, asdict(command), promised)

    def command(self, key):
        return self._commands[label(key)][0]

    def roll(self, key):
        return {mark: entries[-1].standing for mark, entries in self._rolls[label(key)].items()}

    def trail(self, key, mark):
        """Each finding in order, including the first arrival and any later return."""
        return tuple(self._rolls[label(key)][label(mark)])

    def muster(self, key, marks, place, *, reason):
        key, place, reason = map(label, (key, place, reason))
        marks = _distinct(marks)
        roll = self._rolls[key]
        self._session.atlas.place(place)
        if not marks or any(m in self._owners or m in roll for m in marks):
            raise ValueError("enter new people once, revise earlier entries instead")
        row = RollEntry(self._session.now, Standing("present", place), reason)
        roll.update({mark: [row] for mark in marks})
        self._owners.update(dict.fromkeys(marks, key))
        self._log("muster", key, marks, place, reason)

    def account(self, key, marks, standing: Standing, *, evidence):
        """Replace a whole entry, carrying forward any injury that persists."""
        key, evidence = label(key), label(evidence)
        marks = _distinct(marks)
        roll = self._rolls[key]
        if not marks or not isinstance(standing, Standing):
            raise ValueError("specify one new status for actual members")
        if standing.place:
            self._session.atlas.place(standing.place)
        for mark in marks:
            if roll[mark][-1].standing.state == "dead" or self._owners.get(mark, key) != key:
                raise ValueError("this roll can no longer call that person")
        entry = RollEntry(self._session.now, standing, evidence)
        for mark in marks:
            if standing.state in ("discharged", "defected"):
                self._owners.pop(mark, None)
            else:
                self._owners[mark] = key
            roll[mark].append(entry)
        self._log("account", key, marks, asdict(standing), evidence)

    def tally(self, key) -> Tally:
        key = label(key)
        rows = self.roll(key).values()
        here = [r for r in rows if r.state == "present"]
        held = [r for r in rows if r.state == "captive"]
        return Tally(self._commands[key][1], len(rows), len(here), sum(r.ready for r in here),
                     sum(bool(r.injury) for r in here), len(held), sum(bool(r.injury) for r in held),
                     *(sum(r.state == state for r in rows)
                       for state in ("missing", "dead", "dispersed", "defected", "discharged")))

    def present(self, key, place, *, ready=False):
        place = label(place)
        self._session.atlas.place(place)
        if type(ready) is not bool:
            raise TypeError("specify whether to count only those ready")
        return frozenset(mark for mark, row in self.roll(key).items()
                         if row.state == "present" and row.place == place and (not ready or row.ready))

    def portions(self, key, stock, *, others=0, unit="daily portion"):
        """Today's mouths and full rations at the actual store, assuming no future losses."""
        h = self._session.harvest
        lot = h.lot(stock)
        if h.crop(lot.crop).unit != label(unit) or lot.preparation is not None:
            raise ValueError("select ordinary supplies measured in individual days")
        mouths = len(self.present(key, lot.place)) + _count(others, zero=True)
        if not mouths:
            raise ValueError("nobody here to provision")
        return mouths, h.available(stock) // mouths

    def issue(self, key, stock, days, *, others=0, unit="daily portion", reason):
        """Hand out whole daily portions now. The issue does not advance the clock."""
        key, stock, unit, reason = map(label, (key, stock, unit, reason))
        mouths, available = self.portions(key, stock, others=others, unit=unit)
        if _count(days) > available:
            raise ValueError("not enough accessible portions here")
        lot = self._session.harvest._use(stock, days * mouths, reason)
        world = self._session.atlas.place(lot.place).world
        start = self._session.reading(world)
        for mark in self.present(key, lot.place):
            self._ration_windows[key, mark, world] = (start, start + days * DAY)
            self._field_supplied.discard((key, mark, world))
        self._log("issue", key, stock, days, others, unit, reason)
        return lot

    def field_supplied(self, key, mark, world):
        """Has an assignment already provided for this person on this clock?"""
        index = label(key), label(mark), label(world)
        return (index in self._field_supplied
                and self._session.reading(world) < self._ration_windows[index][1])

    def ask(self, key, objective: Objective):
        key = label(key)
        if key in self._objectives or not isinstance(objective, Objective) or not objective.commands:
            raise ValueError("identify a new question and the commands involved")
        self._session.atlas.place(objective.place)
        for command in objective.commands:
            self.command(command)
        self._objectives[key] = objective
        self._turns[key] = []
        self._asked_at[key] = self._session.now
        self._log("ask", key, asdict(objective))

    def objective(self, key):
        return self._objectives[label(key)]

    def assess(self, key, answer, *, reason, consequence) -> Turn:
        """Record what the keeper resolved. Reports to participants are separate events."""
        key, answer, reason, consequence = map(label, (key, answer, reason, consequence))
        turn = self._assess(key, answer, reason, consequence)
        self._log("assess", key, answer, reason, consequence)
        return turn

    def _assess(self, key, answer, reason, consequence):
        turn = Turn(self._session.now, answer, reason, consequence)
        self._turns[key].append(turn)
        return turn

    def history(self, key):
        return tuple(self._turns[label(key)])

    def duties(self, person):
        return tuple(self._duties.get(label(person), ()))

    def attending(self, person) -> FieldDuty | None:
        """A commitment can survive absence. Check the acting body before relying on it."""
        person = label(person)
        c, duties = self._session, self.duties(person)
        if not duties or c.now >= duties[-1].until:
            return None
        duty = duties[-1]
        try:
            present = (c.people.owner(duty.body) == person
                       and c.people.experience(person).state == "active"
                       and c.atlas.position(duty.body) == duty.place
                       and c.people.mind(person).can_direct(duty.body)
                       and c.interiors.active(c.atlas.place(duty.place).world))
        except KeyError:
            return None
        return duty if present else None

    def _free(self, person):
        duties = self.duties(person)
        return duties[-1].until + duties[-1].recovery if duties else self._session.now

    def busy(self, person, world, start, end):
        """Check an interval on the caller's clock against service and recovery."""
        c = self._session
        person, world = label(person), label(world)
        c.people.person(person)
        start, end = minutes(start), minutes(end)
        if start >= end:
            raise ValueError("expected a positive interval")
        now = c.reading(world)
        tick = c.reference_duration(world, 1)
        first, last = c.now + (start - now) * tick, c.now + (end - now) * tick
        return any(max(first, d.since) < min(last, d.until + d.recovery)
                   for d in self.duties(person))

    def _booked(self, person, world, start, end):
        c = self._session
        now = c.reading(world)
        tick = c.reference_duration(world, 1)
        first, last = now + (start - c.now) / tick, now + (end - c.now) / tick
        return first < last and any(owner.busy(person, world, first, last)
                                    for owner in (c.calendar, c.rosters, c.districts))

    def engage(self, body, feat, *, authority, until, willing, recovery=0) -> FieldDuty:
        """Commit the acting person at their current site, including necessary recovery."""
        body, feat, authority = map(label, (body, feat, authority))
        c = self._session
        owner = c.people.owner(body)
        c.people._check_travel(body)
        place = c.atlas.position(body)
        world = c.atlas.place(place).world
        c.interiors._require(world)
        until, recovery = minutes(until), minutes(recovery)
        if (willing is not True or until <= c.now or self._free(owner) > c.now
                or self._booked(owner, world, c.now, until + recovery)):
            raise ValueError("service needs willing, available time")
        duty = FieldDuty(body, place, feat, authority, c.now, until, recovery)
        self._duties.setdefault(owner, []).append(duty)
        self._log("engage", body, feat, authority, until, willing, recovery)
        return duty

    def release(self, person, *, by, reason):
        person, by, reason = map(label, (person, by, reason))
        now = self._session.now
        duties = self._duties.get(person)
        if not duties or duties[-1].authority != by or duties[-1].until <= now:
            raise ValueError("no current duty under this authority")
        duties[-1] = replace(duties[-1], until=now, released=reason)
        self._log("release", person, by, reason)

    def forecast(self, body, route, *, request, pack, deploy, needed, tags=(), load=1,
                 speeds=None, through=None) -> Deployment | None:
        """One directed leg under current conditions. Input times use the reference clock."""
        body, route = label(body), label(route)
        request, pack, deploy, needed = map(minutes, (request, pack, deploy, needed))
        if through is not None:
            through = minutes(through)
        c = self._session
        owner = c.people.owner(body)
        c.people._check_travel(body)
        atlas = c.atlas
        road = atlas.route(route)
        if atlas.position(body) != road.origin:
            raise ValueError("departure must be from the person's actual position")
        world = atlas.place(road.origin).world
        c.interiors._require(world)
        packed = max(c.now, request, self._free(owner)) + pack
        local_now = c.reading(world)
        local_start = local_now + (packed - c.now) / c.reference_duration(world, 1)
        trip = earliest(world, road.origin, road.destination, local_start,
                        [(route, road, atlas.conditions(route))], modes=(road.mode,),
                        tags=_distinct(tags) + c.people.body(body).travel_tags, load=load,
                        limits=atlas.budgets(body), speeds=speeds)
        if trip is None:
            return None
        departure = c.now + c.reference_duration(world, trip.legs[0].departure - local_now)
        arrival = c.now + c.reference_duration(world, trip.arrival - local_now)
        ready = arrival + deploy
        if self._booked(owner, world, packed - pack, max(ready, through or ready)):
            return None
        return Deployment(packed, departure, arrival, ready, max(Fraction(), ready - needed))

    def _replay(self, event):
        match event:
            case ["commission", key, dict() as command, promised]:
                self.commission(key, Command(**command), promised=promised)
            case ["muster", key, marks, place, reason]:
                self.muster(key, marks, place, reason=reason)
            case ["account", key, marks, dict() as row, why]:
                self.account(key, marks, Standing(**row), evidence=why)
            case ["issue", key, stock, days, others, unit, reason]:
                self.issue(key, stock, days, others=others, unit=unit, reason=reason)
            case ["ask", key, dict() as objective]:
                self.ask(key, Objective(**objective))
            case ["assess", key, answer, reason, consequence]:
                self.assess(key, answer, reason=reason, consequence=consequence)
            case ["engage", body, feat, authority, until, willing, recovery]:
                self.engage(body, feat, authority=authority, until=_number(until),
                            willing=willing, recovery=_number(recovery))
            case ["release", person, by, reason]:
                self.release(person, by=by, reason=reason)
            case _:
                raise ValueError("invalid force event")
