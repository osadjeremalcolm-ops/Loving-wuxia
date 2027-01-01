"""Personal grounds for a choice, read from the actor's side of the story."""

from dataclasses import KW_ONLY, dataclass

from .geography import label
from .harvest import _count


def _text(item, *names, optional=()):
    for name in (*names, *optional):
        value = getattr(item, name)
        if type(value) is not str:
            raise ValueError(f"expected text for {name}")
        if name in optional and value == "":
            continue
        clean = label(value)
        # Speech can include deliberate spaces. Match those words verbatim.
        if name != "statement":
            object.__setattr__(item, name, clean)


@dataclass(frozen=True, slots=True)
class Heard:
    """Use the latest account of this subject, optionally from one source.

    Test the wording after choosing that account so an old rumour cannot
    outlive a correction. The age limit is inclusive in reference minutes.
    """

    subject: str
    _: KW_ONLY
    statement: str = ""
    source: str = ""
    within: int | None = None

    def __post_init__(self):
        _text(self, "subject", optional=("statement", "source"))
        if self.within is not None:
            _count(self.within, zero=True)

    def validate(self, c, owner):
        c.people.person(owner)

    def evidence(self, c, owner):
        c.people.person(owner)
        reports = c.scenes.received(owner, self.subject, source=self.source or None)
        report = reports[-1][1] if reports else None
        if report is None or (self.statement and report.statement != self.statement):
            return ""
        if self.within is not None and c.now - report.received > self.within:
            return ""
        return (f"At reference minute {report.received}, {owner} received "
                f"“{report.statement}” from {report.source}.")


@dataclass(frozen=True, slots=True)
class View:
    """Only this person's current view of one aspect of another person."""

    toward: str
    aspect: str
    value: str

    def __post_init__(self):
        _text(self, "toward", "aspect", "value")

    def validate(self, c, owner):
        c.social.standing(owner, self.toward)

    def evidence(self, c, owner):
        if c.social.standing(owner, self.toward).get(self.aspect) != self.value:
            return ""
        return f"{owner} regards {self.toward} as {self.value} in matters of {self.aspect}."


# Limit identity tests to lived experience and affiliations. Hidden lineage,
# spiritual origins and the keeper's development notes cannot supply knowledge.
_LIVED = ("homes", "communities", "households", "upbringing", "languages",
          "citizenship", "faiths", "occupations", "loyalties", "familiar_skills")


@dataclass(frozen=True, slots=True)
class Identity:
    """A single exact entry in the person's current record."""

    field: str
    value: str

    def __post_init__(self):
        _text(self, "field", "value")
        if self.field not in _LIVED:
            raise ValueError("choose a lived affiliation or experience")

    def validate(self, c, owner):
        c.people.person(owner)

    def evidence(self, c, owner):
        if self.value not in getattr(c.people.person(owner), self.field):
            return ""
        return f"{owner} counts {self.value} among their {self.field.replace('_', ' ')}."


@dataclass(frozen=True, slots=True)
class Interest:
    """What this person made of a prospect, even if it has since closed."""

    lead: str
    _: KW_ONLY
    intent: str = ""
    belief: str = ""

    def __post_init__(self):
        _text(self, "lead", optional=("intent", "belief"))

    def validate(self, c, owner):
        c.people.person(owner)
        c.leads.get(self.lead)

    def evidence(self, c, owner):
        # The leads service allows a keeper to omit the observer for a full list.
        c.people.person(owner)
        choices = c.leads.choices(self.lead, owner)
        if not choices:
            return ""
        choice = choices[-1]
        if ((self.intent and choice.intent != self.intent)
                or (self.belief and choice.belief != self.belief)):
            return ""
        return (f"At reference minute {choice.when}, {owner} took {choice.source}’s report "
                f"as “{choice.belief}” and intended “{choice.intent}”.")


@dataclass(frozen=True, slots=True)
class Crossing:
    """Only a resolved attempt of the actor can supply a crossing outcome."""

    outcome: str
    _: KW_ONLY
    course: str = ""

    def __post_init__(self):
        _text(self, "outcome", optional=("course",))
        if self.outcome not in ("success", "partial", "failure", "interrupted"):
            raise ValueError("choose a recognised crossing result")

    def validate(self, c, owner):
        c.people.person(owner)
        if self.course and c.training.get(self.course).person != owner:
            raise ValueError("use this person's own course")

    def evidence(self, c, owner):
        result = next((r for r in reversed(c.progression.results(owner))
                       if not self.course or r.attempt.course == self.course), None)
        if result is None or result.outcome != self.outcome:
            return ""
        return f"{owner} remembers {result.outcome} by {result.attempt.method} at {result.when}."


@dataclass(frozen=True, slots=True)
class Affiliation:
    """Rely only on one's own current position or a recorded personal departure."""

    group: str
    status: str = "member"

    def __post_init__(self):
        _text(self, "group", "status")
        if self.status not in ("member", "leader", "departed"):
            raise ValueError("choose a personal membership status")

    def validate(self, c, owner):
        c.groups.spec(self.group)
        c.people.person(owner)

    def evidence(self, c, owner):
        joined = owner in c.groups.members(self.group)
        if self.status == "departed":
            if not joined and any(x.actor == owner and x.action == "leave"
                                  for x in c.groups.history(self.group)):
                return f"{owner} left {self.group}."
        elif joined and (self.status == "member" or c.groups.leader(self.group) == owner):
            return f"{owner} serves as {self.status} in {self.group}."
        return ""


@dataclass(frozen=True, slots=True)
class Pursuing:
    """This NPC knows their own next step, a difficulty or a retained insight."""

    course: str
    _: KW_ONLY
    step: str = ""
    obstacle: str = ""
    gain: str = ""

    def __post_init__(self):
        _text(self, "course", optional=("step", "obstacle", "gain"))

    def validate(self, c, owner):
        item = c.training.get(self.course)
        c.people.person(owner)
        if not item.target or item.person != owner or self.step and self.step not in item.steps:
            raise ValueError("choose this person's own realm course and step")
        c.progression.get(owner)

    def evidence(self, c, owner):
        item = c.training.get(self.course)
        if (item.person != owner or c.progression.pending(owner)
                or item.target != getattr(c.progression.get(owner).next_realm, "name", None)
                or (self.step and self.step not in item.remaining)
                or (self.obstacle and self.obstacle not in item.blockers)
                or (self.gain and self.gain not in item.retained)):
            return ""
        detail = ", ".join(x for x in (self.step, self.obstacle, self.gain) if x)
        return f"{owner} pursues {item.target} through {item.goal}." + (f" At issue — {detail}." if detail else "")


CONDITIONS = (Heard, View, Identity, Interest, Crossing, Affiliation, Pursuing)
