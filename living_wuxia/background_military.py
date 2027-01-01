"""XIV.11–14. Follow a real detachment through a bounded field assignment.

The keeper supplies the arrivals and the findings for a particular question.
The commission, appointments, roll, available bodies, clocks and stores
determine whether the detachment can carry that assignment out.
"""

from dataclasses import KW_ONLY, dataclass, replace
from math import ceil

from .background_careers import _occupied
from .background_journey import Traverse
from .background_news import _latest
from .era_scale import DAY
from .forces import Standing
from .geography import _fields, label
from .harvest import _count
from .routines import Routine
from .training import _distinct


@dataclass(frozen=True, slots=True)
class _Detachment:
    """The commissioned leader is separate from the marks on the roll."""

    command: str
    institution: str
    marks: tuple[str, ...]

    def __post_init__(self):
        _fields(self, required=("command", "institution"))
        object.__setattr__(self, "marks", _distinct(self.marks))
        if not self.marks:
            raise ValueError("identify the people this order applies to")

    def validate(self, c, body, place):
        c.institutions.get(self.institution)
        owner = c.people.owner(body)
        if c.forces.command(self.command).leader != owner or owner in self.marks:
            raise ValueError("select this command's leader and a separate detachment")
        if any(m in c.people._bodies and c.people._owners.get(m) != m for m in self.marks):
            raise ValueError("use one primary mark per person, never a secondary body")

    def _named(self, c):
        return tuple(m for m in self.marks if m in c.people._people)

    def reserved(self, c, protected):
        return bool(protected.intersection(self.marks))

    def claims(self, c, body, place):
        return (f"command/{self.command}", *(f"mark/{m}" for m in self.marks),
                *(f"person/{m}" for m in self._named(c)))

    def _check(self, c, body, place, protected):
        self.validate(c, body, place)
        owner = c.people.owner(body)
        if owner in protected or self.reserved(c, protected):
            raise ValueError("A participant retains their decision.")
        if owner in c.forces._owners:
            raise ValueError("A person on an active roll cannot also serve as the separate leader.")
        power = f"command/{self.command}"
        c.institutions.require(self.institution, owner, power)
        since = min(r.since for r in c.institutions.roles(self.institution, owner)
                    if power in r.powers)
        duration = getattr(self, "minutes", 0)
        world = c.atlas.place(place).world
        start = c.reading(world) - duration
        uses = ("command",) if not duration else ("command", "field")
        for actor in (body, *self._named(c)):
            c.harvest._present(actor, place)
            person = c.people.owner(actor)
            if _occupied(c, person, place, duration):
                raise ValueError("A duty or recovery period overlaps this assignment.")
            activity = uses if actor == body else ("field",) if duration else ()
            since = max(since, c.atlas.arrived(actor), c.background._last_present.get(person, 0),
                        c.endurance.usable_since(actor, *activity))
        if start < c.history.reading_at(world, since):
            raise ValueError("The whole assignment needs present, available participants and authority.")
        return world, start

    def blocked(self, c, body, place, protected):
        try:
            self._prepare(c, body, place, protected)
        except KeyError:
            return "The expected roll, participant, agreement or supply is unavailable."
        except ValueError as exc:
            return str(exc)
        return ""

    def _present(self, c, place, *, ready):
        here = c.forces.present(self.command, place, ready=ready)
        if any(m not in here or c.forces._owners.get(m) != self.command for m in self.marks):
            raise ValueError("The assigned people must be on this roll and available here.")

    def _attendance(self, c):
        for person in self._named(c):
            c.background._last_present[person] = c.now


@dataclass(frozen=True, slots=True)
class Muster(_Detachment):
    """Enter an attested group of arrivals, up to the promised complement."""

    _: KW_ONLY
    agreement: str = ""

    def __post_init__(self):
        _Detachment.__post_init__(self)
        if self.agreement != "":
            _fields(self, required=("agreement",))

    def terms(self, c):
        line = c.forces.command(self.command)
        return (f"Serve {self.command!r} under {line.leader!r} for {line.purpose!r}. "
                f"Terms {line.terms!r}. Withdrawal {line.withdrawal!r}.")

    def _prepare(self, c, body, place, protected):
        self._check(c, body, place, protected)
        tally = c.forces.tally(self.command)
        roll = c.forces._rolls[self.command]
        if (tally.joined + len(self.marks) > tally.promised
                or any(m in c.forces._owners or m in roll for m in self.marks)):
            raise ValueError("Only new arrivals within the promised complement can join.")
        named = self._named(c)
        if named or self.agreement:
            offer = c.social.proposal(self.agreement)
            if (set(offer.participants) != {c.people.owner(body), *named}
                    or offer.terms != self.terms(c) or offer.consequences is not None
                    or not c.social.agreed(self.agreement)):
                raise ValueError("Named volunteers must agree to this service.")

    def apply(self, c, body, place, key, reason):
        self._prepare(c, body, place, c.background.protected())
        c.forces.muster(self.command, self.marks, place, reason=reason)
        for mark in self._named(c):
            c.forces._enlistments[self.command, mark] = self.agreement
        self._attendance(c)
        return f"{len(self.marks)} arrived for {self.command} at {place}. {reason}"


@dataclass(frozen=True, slots=True)
class StandDown(_Detachment):
    """Release people who are actually back at this post, retaining recorded injuries."""

    evidence: str

    def __post_init__(self):
        _Detachment.__post_init__(self)
        _fields(self, required=("evidence",))

    def _prepare(self, c, body, place, protected):
        self._check(c, body, place, protected)
        self._present(c, place, ready=False)
        for mark in self.marks:
            duty = c.forces.roll(self.command)[mark].unavailable
            if duty.startswith("post/") and mark in c.frontiers.staff(duty[5:]):
                raise ValueError("Relieve the guard at the post before discharging them.")

    def apply(self, c, body, place, key, reason):
        self._prepare(c, body, place, c.background.protected())
        rows = c.forces.roll(self.command)
        for mark in self.marks:
            c.forces.account(self.command, (mark,), replace(rows[mark], state="discharged"),
                             evidence=self.evidence)
        self._attendance(c)
        return f"Released {len(self.marks)} from {self.command} at {place}. {self.evidence}"


@dataclass(frozen=True, slots=True)
class _Assignment(_Detachment):
    _: KW_ONLY
    subject: str = ""
    source: str = ""
    statement: str = ""

    def __post_init__(self):
        _Detachment.__post_init__(self)
        _count(self.minutes)
        for name in ("subject", "source", "statement", "stock"):
            if getattr(self, name) != "":
                _fields(self, required=(name,))
        if (self.source or self.statement) and not self.subject:
            raise ValueError("specify the order's subject")

    def claims(self, c, body, place):
        claims = _Detachment.claims(self, c, body, place)
        return (*claims, f"lot/{self.stock}") if self.stock else claims

    def _report(self, c, owner):
        _, latest = _latest(c, owner, self.subject)
        if (latest and (not self.source or latest.source == self.source)
                and (not self.statement or latest.statement == self.statement)):
            return latest

    def prompt(self, c, owner):
        if not self.subject:
            return f"{owner} leads {self.command}."
        report = self._report(c, owner)
        return f"{report.source} reported {report.statement}" if report else ""

    def _assignment(self, c, body, place, protected):
        world, start = self._check(c, body, place, protected)
        self._present(c, place, ready=True)
        owner = c.people.owner(body)
        since = max(c.forces.trail(self.command, m)[-1].when for m in self.marks)
        for mark in self._named(c):
            pact = c.forces._enlistments[self.command, mark]
            if not c.social.agreed(pact):
                raise ValueError("A named participant withdrew consent.")
            since = max(since, c.social.answers(pact)[-1].when)
        if self.subject:
            report = self._report(c, owner)
            if report is None:
                raise ValueError("No matching order has reached the leader.")
            since = max(since, report.received)
        if c.history.reading_at(world, since) > start:
            raise ValueError("The order, assent and ready roll must precede the assignment.")

        # Coverage follows each person. A second leg on the same day need
        # not consume another full day's ration. New arrivals need their own.
        units, windows = 0, {}
        for mark in (owner, *self.marks):
            index = self.command, mark, world
            issued, end = c.forces._ration_windows.get(index, (start, start))
            if issued > start:
                raise ValueError("This ration issue came after the assignment began.")
            first = max(start, end)
            if first < c.reading(world):
                days = ceil((c.reading(world) - first) / DAY)
                units += days
                windows[index] = (start, first + days * DAY)
        if units:
            if not self.stock:
                raise ValueError("The detachment lacks provisions.")
            lot = c.harvest._check(self.stock, units)
            if (lot.holder != body or lot.place != place or lot.preparation is not None
                    or c.harvest.crop(lot.crop).unit != "daily portion"):
                raise ValueError("Use the leader's actual local daily portions.")
            since = c.harvest.history(self.stock)[-1].when
            if lot.store:
                since = max(since, c.harvest._unlocked.get(lot.store, since))
            if c.history.reading_at(world, since) > start:
                raise ValueError("The provisions were unavailable at departure.")
        return world, start, units, windows

    def _book(self, c, body, key, reason, prepared, title):
        world, start, units, windows = prepared
        c.calendar.add(f"background/field/{key}", Routine(
            world, title, start, self.minutes, participants=(c.people.owner(body), *self._named(c))))
        if units:
            c.harvest.use(self.stock, units, reason=reason)
            c.forces._ration_windows.update(windows)
        c.forces._field_supplied.update((self.command, mark, world) for mark in self.marks)
        self._attendance(c)


@dataclass(frozen=True, slots=True)
class March(_Assignment):
    """Settle a completed single leg for the leader and the selected marks."""

    route: str
    destination: str
    minutes: int
    stock: str = ""
    _: KW_ONLY
    mode: str = "walk"

    def __post_init__(self):
        _Assignment.__post_init__(self)
        _fields(self, required=("route", "destination", "mode"))

    def _traveller(self):
        return Traverse(self.route, self.destination, self.minutes, mode=self.mode,
                        load=1 + len(self.marks))

    def validate(self, c, body, place):
        _Detachment.validate(self, c, body, place)
        self._traveller().validate(c, body, place)

    def claims(self, c, body, place):
        return (*_Assignment.claims(self, c, body, place), f"route/{self.route}",
                *self._traveller().claims(c, body, place))

    def _prepare(self, c, body, place, protected):
        prepared = self._assignment(c, body, place, protected)
        traveller = self._traveller()
        leg, load = traveller._journey(c, body, place, protected)
        for mark in self._named(c):
            other, _ = replace(traveller, load=1)._journey(c, mark, place, protected)
            if other != leg:
                raise ValueError("All travellers must use the same departure.")
        return prepared, leg, load

    def apply(self, c, body, place, key, reason):
        prepared, leg, load = self._prepare(c, body, place, c.background.protected())
        self._book(c, body, key, reason, prepared, f"March by {self.route}")
        named = self._named(c)
        c.atlas._arrive(body, leg, load - len(named))
        for mark in named:
            c.atlas._arrive(mark, leg, 1)
        rows = c.forces.roll(self.command)
        for mark in self.marks:
            c.forces.account(self.command, (mark,), replace(rows[mark], place=self.destination),
                             evidence=reason)
        return (f"{self.command} brought {len(self.marks)} and their leader by {self.route} "
                f"to {self.destination} at {leg.arrival}. Issued {prepared[2]} portions.")


@dataclass(frozen=True, slots=True)
class FieldAction(_Assignment):
    """A keeper-adjudicated finding for one numbered turn of one objective."""

    objective: str
    minutes: int
    answer: str
    consequence: str
    _: KW_ONLY
    success: bool = True
    stock: str = ""
    turn: int = 1
    changes: tuple[tuple[str, str, str, str], ...] = ()
    review: bool = False

    def __post_init__(self):
        _Assignment.__post_init__(self)
        _fields(self, required=("objective", "answer", "consequence"))
        _count(self.turn)
        if type(self.success) is not bool or type(self.review) is not bool:
            raise TypeError("choose whether the goal was attained and whether to pause")
        changes = []
        for mark, state, injury, unavailable in self.changes:
            mark, state = label(mark), label(state)
            if state not in ("present", "captive", "dead", "missing", "defected", "dispersed"):
                raise ValueError("use a field finding or stand down separately")
            if mark not in self.marks or (state == "present" and not (injury or unavailable)):
                raise ValueError("identify an affected participant and the change")
            changes.append((mark, state, label(injury) if injury != "" else "",
                            label(unavailable) if unavailable != "" else ""))
        _distinct(row[0] for row in changes)
        object.__setattr__(self, "changes", tuple(changes))

    def validate(self, c, body, place):
        _Detachment.validate(self, c, body, place)
        task = c.forces.objective(self.objective)
        if self.command not in task.commands or task.place != place:
            raise ValueError("use the right command at the objective's actual site")
        if any(mark in c.people._people for mark, *_ in self.changes):
            raise ValueError("resolve named casualties through the person's own records")

    def reserved(self, c, protected):
        task = c.forces.objective(self.objective)
        return any(c.forces.command(command).leader in protected
                   or protected.intersection(c.forces.present(command, task.place))
                   for command in task.commands)

    def claims(self, c, body, place):
        parties = c.forces.objective(self.objective).commands
        return (*_Assignment.claims(self, c, body, place), f"objective/{self.objective}",
                *(f"command/{key}" for key in parties if key != self.command))

    def succeeds(self, c):
        return self.success

    def _prepare(self, c, body, place, protected):
        prepared = self._assignment(c, body, place, protected)
        turns = c.forces.history(self.objective)
        if self.turn != len(turns) + 1:
            raise ValueError("Reconsider the question after the previous finding.")
        since = turns[-1].when if turns else c.forces._asked_at[self.objective]
        if c.history.reading_at(prepared[0], since) > prepared[1]:
            raise ValueError("Allow a complete turn after the question was raised.")
        return prepared

    def apply(self, c, body, place, key, reason):
        prepared = self._prepare(c, body, place, c.background.protected())
        self._book(c, body, key, reason, prepared, self.objective)
        for mark, state, injury, unavailable in self.changes:
            old = c.forces.trail(self.command, mark)[-1].standing
            changed = Standing(state, "" if state == "missing" else place, injury or old.injury,
                               unavailable or old.unavailable)
            c.forces.account(self.command, (mark,), changed, evidence=self.answer)
        c.forces.assess(self.objective, self.answer, reason=reason, consequence=self.consequence)
        c.forces._operations[self.objective, self.turn] = self.institution, self.command, self.success
        c.tell(c.people.owner(body), f"field/{self.objective}", self.command, self.answer)
        return (f"{self.answer} {self.consequence} Issued {prepared[2]} portions.")


ACTIONS = (Muster, March, FieldAction, StandDown)
