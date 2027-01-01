"""Local checks turn a state of the world into just one person's evidence.

The keeper chooses a perceptible quantity, sign or posted condition. Only the
reading enters the observer's account. Its cause, the plans responsible and
any actual route chart must be discovered separately.
"""

from dataclasses import KW_ONLY, dataclass

from .background_gathering import _window
from .background_news import _check, _latest
from .geography import _fields
from .harvest import _count
from .routines import Routine


class _Inspection:
    __slots__ = ()

    def __post_init__(self):
        _fields(self, required=(*self._required, "subject", "source", "sense"))
        _count(self.minutes)

    def blocked(self, c, body, place, protected):
        owner = c.people.owner(body)
        if (owner in protected or not c.people.mind(owner).can_sense(body)
                or self.sense not in c.people.body(body).senses):
            return "This observation needs a willing observer with the appropriate sense."
        try:
            self.validate(c, body, place)
            words, since = self._reading(c, owner, place)
        except (KeyError, ValueError):
            return "No such local reading can be established."
        _, prior = _latest(c, owner, self.subject)
        if prior and (prior.source, prior.statement) == (self.source, words):
            return "This observer already has the same reading."
        return _window(c, body, place, protected, self.minutes, since, "observe", self.sense)

    def apply(self, c, body, place, key, reason):
        _check(self, c, body, place)
        owner, world = c.people.owner(body), c.atlas.place(place).world
        words, _ = self._reading(c, owner, place)
        c.calendar.add(f"background/inspection/{key}", Routine(
            world, self.source, c.reading(world) - self.minutes, self.minutes, place=place,
            participants=(owner,)))
        c.tell(owner, self.subject, self.source, words)
        return words


@dataclass(frozen=True, slots=True)
class CountYield(_Inspection):
    """Count only a documented grade still standing at the wild source."""

    site: str
    grade: str
    subject: str
    source: str
    _: KW_ONLY
    minutes: int = 1
    sense: str = "sight"
    _required = ("site", "grade")

    def validate(self, c, body, place):
        member = c.wilds.source(self.site).member
        if c.wilds.member(member).place != place:
            raise ValueError("count the yield at the actual site")

    def claims(self, c, body, place):
        return (f"read/wild/{self.site}",)

    def statement(self, n):
        return f"The tally for {self.grade} stands at {_count(n, zero=True)}."

    def _reading(self, c, owner, place):
        # Early reports of zero must not create a missing species out of thin air.
        if (self.site, self.grade) not in c.wilds._grade_since:
            raise ValueError("the grade has never been established here")
        remaining = c.wilds.history(self.site)[-1].available(self.grade)
        return self.statement(remaining), c.wilds._changed[self.site]


@dataclass(frozen=True, slots=True)
class CheckPassage(_Inspection):
    """Read the public status at the departure end, without acquiring a detailed map."""

    route: str
    subject: str
    source: str
    _: KW_ONLY
    minutes: int = 1
    sense: str = "sight"
    _required = ("route",)

    def validate(self, c, body, place):
        if c.atlas.route(self.route).origin != place:
            raise ValueError("inspect the route at its departure point")

    def claims(self, c, body, place):
        return (f"read/route/{self.route}",)

    @staticmethod
    def statement(closed, delay=0):
        if closed:
            return "The passage is closed."
        if delay:
            unit = "minute" if delay == 1 else "minutes"
            return f"The passage is open with a delay of {delay} {unit}."
        return "The passage is open."

    def _reading(self, c, owner, place):
        actual = c.atlas.conditions(self.route)
        since = c.history.reading_at(c.atlas.place(place).world, c.atlas._route_since[self.route])
        return self.statement(actual.closed, actual.delay), since


@dataclass(frozen=True, slots=True)
class VisitService(_Inspection):
    """Visit a demonstrated public service. Reveal availability alone."""

    site: str
    duty: str
    subject: str
    source: str
    _: KW_ONLY
    minutes: int = 1
    sense: str = "sight"
    _required = ("site", "duty")

    def validate(self, c, body, place):
        if c.districts.site(self.site).place != place:
            raise ValueError("go to the service site")

    def claims(self, c, body, place):
        yield f"read/site/{self.site}"
        yield f"read/duty/{place}/{self.duty}"
        current = c.districts._caretakers.get((self.site, self.duty))
        if current:
            yield f"read/person/{current[0].keeper}"

    def statement(self, available):
        status = "available" if available else "unavailable"
        return f"The service for {self.duty} is {status}."

    def _reading(self, c, owner, place):
        history = c.districts.history(self.site)
        if not any(self.duty in work.uses for work in history):
            raise ValueError("this service has yet to be demonstrated")
        last = history[-1]
        since = last.finished if last.finished is not None else last.started
        appointments = c.districts.succession(place, self.duty)
        if appointments:
            world = c.atlas.place(place).world
            since = max(since, c.history.reading_at(world, appointments[-1].when))
        return self.statement(c.districts.on_duty(self.site, self.duty) is not None), since


@dataclass(frozen=True, slots=True)
class ReadRuling(_Inspection):
    """An authorised clerk checks the closed record, then may carry the disposition."""

    polity: str
    motion: str
    subject: str
    source: str
    _: KW_ONLY
    minutes: int = 1
    sense: str = "sight"
    _required = ("polity", "motion")

    def validate(self, c, body, place):
        c.courts.get(self.polity)
        if c.institutions.get(self.polity).seat != place:
            raise ValueError("consult the record at this court's seat")

    def claims(self, c, body, place):
        return (f"read/motion/{self.motion}",)

    def _reading(self, c, owner, place):
        c.institutions.require(self.polity, owner, "procedure")
        row = c.courts.motion(self.motion)
        if row.polity != self.polity or row.closed is None:
            raise ValueError("no closed decision of this court")
        authority = min(role.since for role in c.institutions.roles(self.polity, owner)
                        if "procedure" in role.powers)
        since = max(row.closed, authority, c.institutions.history(self.polity)[-1].when)
        words = row.text if row.passed else row.fallback
        return words, c.history.reading_at(c.atlas.place(place).world, since)


ACTIONS = (CountYield, CheckPassage, VisitService, ReadRuling)
