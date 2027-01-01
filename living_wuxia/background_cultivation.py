"""Completed exercises, individually authorised crossings and voluntary news."""

from dataclasses import dataclass

from .background_careers import Rehearse, SeekBreakthrough, _course
from .background_social import _Pair
from .geography import _fields, label
from .standards import Repetition


@dataclass(frozen=True, slots=True, kw_only=True)
class Drill(Rehearse):
    """One observed return attached to a real practice bout and a current standard."""

    standard: str
    rhythm: str
    held: bool

    def __post_init__(self):
        super(Drill, self).__post_init__()
        _fields(self, required=("standard", "rhythm"))
        if type(self.held) is not bool or self.step and not self.held:
            raise ValueError("a missed return cannot certify a completed step")

    def validate(self, c, body, place):
        super(Drill, self).validate(c, body, place)
        test = c.standards.history(self.standard)[-1]
        if test.course != self.course or test.kind != "returns":
            raise ValueError("use the return test on this course")

    def apply(self, c, body, place, key, reason):
        self.validate(c, body, place)
        report = super(Drill, self).apply(c, body, place, key, reason)
        test = c.standards.history(self.standard)[-1]
        prior = c.standards.series(self.course, test.measure)
        carried = bool(prior and prior[-1].work_number + 1 == len(c.training.history(self.course)))
        c.standards.observe(self.course, test.measure, (Repetition(self.rhythm, self.held),),
                            source=key, continue_run=carried)
        state = "held" if self.held else "broke"
        return f"{report} The return {state} at {self.rhythm}."


@dataclass(frozen=True, slots=True)
class Cross:
    """Choose the attempt. Only one matching ruling may settle it in the background."""

    trial: str

    def __post_init__(self):
        _fields(self, required=("trial",))

    def validate(self, c, body, place):
        t = c.cultivation.trial(self.trial)
        if (t.body, t.place) != (body, place):
            raise ValueError("use the body and site specified for this attempt")
        SeekBreakthrough(t.course, t.method, t.risk).validate(c, body, place)

    def prompt(self, c, owner):
        t = c.cultivation.trial(self.trial)
        item = c.training.get(t.course)
        if item.person != owner or item.remaining or item.blockers or not item.spent:
            return ""
        if item.target != getattr(c.progression.get(owner).next_realm, "name", None):
            return ""
        if c.progression.pending(owner):
            return ""
        return f"{owner} has practised for {item.target} and knows the risk of {t.risk}."

    def blocked(self, c, body, place, protected):
        t = c.cultivation.trial(self.trial)
        if (t.body, t.place) != (body, place):
            return "This method needs the original body and site."
        request = SeekBreakthrough(t.course, t.method, t.risk)
        if issue := request.blocked(c, body, place, protected):
            return issue
        person = c.people.owner(body)
        for name in t.standards:
            if not c.standards.report(name).met:
                return f"Still needs {name}."
        if not set(t.needs).issubset(c.progression.available(person)):
            return "A required function is missing or sealed."
        try:
            c.endurance.require(body, *dict.fromkeys(("crossing", t.method, *t.needs)))
            if t.cost:
                c.reserves.check(body, {t.pool: t.cost})
            c.cultivation._check_population(t, c.cultivation._match(t))
        except ValueError as exc:
            return str(exc)
        return ""

    def finding(self, c):
        return c.cultivation._match(c.cultivation.trial(self.trial))

    def apply(self, c, body, place, key, reason):
        self.validate(c, body, place)
        c.harvest._present(body, place)
        if issue := self.blocked(c, body, place, c.background.protected()):
            raise ValueError(issue)
        t = c.cultivation.trial(self.trial)
        finding = self.finding(c)
        if finding and finding.injury and (body, key) in c.endurance._injuries:
            raise ValueError("a condition already uses this attempt's key")
        request = SeekBreakthrough(t.course, t.method, t.risk)
        opened = request.apply(c, body, place, key, reason)
        if finding is None:
            return opened
        result = c.cultivation._resolve(key, t, finding)
        target = c.training.get(t.course).target
        return f"{target} by {t.method} — {result.outcome}. {result.changes}"


@dataclass(frozen=True, slots=True)
class Announce(_Pair):
    """An NPC elects to tell one rival about a completed crossing in their own words."""

    guest: str
    course: str
    words: str
    source: str

    def __post_init__(self):
        _fields(self, required=("guest", "course", "source"))
        label(self.words)

    def validate(self, c, body, place):
        super(Announce, self).validate(c, body, place)
        if not _course(c, body, self.course).target:
            raise ValueError("the announcement needs a target realm")

    def _news(self, c, owner):
        listener = c.people._owners.get(self.guest)
        if not listener or listener == owner:
            return None
        history = c.progression.results(owner)
        for i in range(len(history) - 1, -1, -1):
            r = history[i]
            if r.attempt.course == self.course and r.outcome == "success":
                item = (owner, listener, i)
                return None if item in c.cultivation._shared else item
        return None

    def prompt(self, c, owner):
        return f"{owner} remembers the crossing on {self.course}." if self._news(c, owner) else ""

    def blocked(self, c, body, place, protected):
        if issue := self._available(c, body, place, protected, talk=True):
            return issue
        if not self._news(c, c.people.owner(body)):
            return "There is no new crossing to describe."
        return ""

    def apply(self, c, body, place, key, reason):
        self._check(c, body, place)
        item = self._news(c, c.people.owner(body))
        c.scenes.say(key, body, f"crossing/{self.course}", self.words, source=self.source,
                     to=(self.guest,), recognised_by=(item[1],))
        c.cultivation._shared.add(item)
        return f"{item[0]} told {item[1]} about the crossing on {self.course}."


ACTIONS = (Drill, Cross, Announce)
