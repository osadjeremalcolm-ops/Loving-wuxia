"""VII.23 and IX.2. Test one private interpretation against an experienced case."""

from dataclasses import KW_ONLY, dataclass, replace

from .background_careers import _course, _obstacle
from .background_news import _latest
from .geography import _fields, label
from .harvest import _count
from .routines import Routine


@dataclass(frozen=True, slots=True)
class Reflect:
    """The keeper specifies what this particular test could establish.

    Cite the latest incoming words on a subject or, without a subject,
    the latest guided exercise on this course. An explanation may be
    mistaken. Only a demonstrated transfer can remove the named difficulty.
    """

    course: str
    path: str
    observation: str
    interpretation: str
    minutes: int
    _: KW_ONLY
    subject: str = ""
    source: str = ""
    finding: str = "clue"
    scope: str = ""
    transfer: str = ""
    obstacle: str = ""
    within: int | None = None

    def __post_init__(self):
        _fields(self, required=("course", "path", "interpretation", "finding"))
        label(self.observation)  # Match received words verbatim.
        for name in ("subject", "source", "scope", "transfer", "obstacle"):
            if (value := getattr(self, name)) != "":
                object.__setattr__(self, name, label(value))
        _count(self.minutes)
        if self.within is not None:
            _count(self.within, zero=True)
        if self.finding not in ("clue", "mistaken", "partial", "understood"):
            raise ValueError("choose an inquiry finding")
        if bool(self.scope) != (self.finding in ("partial", "understood")):
            raise ValueError("only partial and understood findings need a demonstrated scope")
        if bool(self.transfer) != (self.finding == "understood"):
            raise ValueError("identify a different application for an understood principle")

    def validate(self, c, body, place):
        _course(c, body, self.course)
        c.paths.get(self.path)

    def _case(self, c, owner):
        course = c.training.get(self.course)
        if course.person != owner or not course.spent:
            return None
        if self.obstacle and self.obstacle not in course.blockers:
            return None
        if self.subject:
            index, report = _latest(c, owner, self.subject)
            if report is None:
                return None
            at, words, source = report.received, report.statement, report.source
            receipt = (owner, "account", self.subject, index)
        else:
            for index in range(len(course.history) - 1, -1, -1):
                work = course.history[index]
                if work.spent and work.guidance:
                    break
            else:
                return None
            at, words, source = work.when, work.work, work.guidance
            receipt = (owner, "lesson", self.course, index)
        if (words != self.observation or (self.source and source != self.source)
                or (self.within is not None and c.now - at > self.within)
                or receipt in c.cultivation._examined):
            return None
        return receipt, at, source

    def prompt(self, c, owner):
        case = self._case(c, owner)
        if case is None:
            return ""
        _, at, source = case
        return f"{owner} remembers “{self.observation}” from {source} at {at}."

    def blocked(self, c, body, place, protected):
        owner = c.people.owner(body)
        course = c.training.get(self.course)
        case = self._case(c, owner)
        if case is None:
            return "Need prior practice and a matching, unexamined case."
        _, observed, _ = case
        # A practitioner can investigate a specific obstruction while regular
        # rehearsal remains blocked. All other checks still apply.
        if self.obstacle:
            opened = next(o.when for o in course.obstacles
                          if o.name == self.obstacle and o.resolved is None)
            observed = max(observed, opened)
            course = replace(course, obstacles=())
        if issue := _obstacle(c, body, place, protected, course, "reflection",
                              self.minutes, self.path):
            return issue
        world = c.atlas.place(place).world
        since = max(observed, course.history[-1].when,
                    c.people.body_history(body)[-1].when, c.atlas.arrived(body),
                    c.history._segments[world][0][0])
        if (c.training.available(self.course) < self.minutes
                or c.reading(world) - c.history.reading_at(world, since) < self.minutes):
            return "The test needs unallocated local time after the observation and practice."
        return ""

    def apply(self, c, body, place, key, reason):
        self.validate(c, body, place)
        c.harvest._present(body, place)
        if issue := self.blocked(c, body, place, c.background.protected()):
            raise ValueError(issue)
        reason = label(reason)
        owner = c.people.owner(body)
        receipt, at, source = self._case(c, owner)
        world = c.atlas.place(place).world
        start = c.reading(world) - self.minutes
        c.calendar.add(f"background/reflection/{key}", Routine(
            world, f"Test an interpretation of {self.path}", start, self.minutes,
            place=place, participants=(owner,)))
        c.paths.examine(owner, self.path, self.observation, interpretation=self.interpretation,
                        conditions=f"{reason} Evidence from {source} at {at}.",
                        finding=self.finding, scope=self.scope, transfer=self.transfer,
                        course=self.course)
        c.training.record(self.course, self.interpretation, spent=self.minutes, conditions=reason,
                          retained=(self.scope,) if self.scope else ())
        c.cultivation._examined.add(receipt)
        outcome = f"{owner} tested {self.path} for {self.minutes} minutes ({self.finding})."
        if self.obstacle and self.finding == "understood":
            c.training.resolve(self.course, self.obstacle, reason=self.transfer)
            outcome += f" Resolved {self.obstacle}."
        return outcome


ACTIONS = (Reflect,)
