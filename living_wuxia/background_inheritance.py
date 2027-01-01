"""XV.6–8. Read one surviving part, then reconsider a remembered impression."""

from dataclasses import KW_ONLY, dataclass

from .background_careers import _occupied
from .geography import _fields, label
from .harvest import _count
from .routines import Routine


def _window(c, body, place, protected, minutes, since, *uses):
    """The whole sitting must fit after permission or the remembered event."""
    who = c.people.owner(body)
    if who in protected:
        return "This person retains their decision."
    try:
        c.harvest._present(body, place)
        capable = c.endurance.usable_since(body, *dict.fromkeys(uses))
    except ValueError as exc:
        return str(exc)
    world = c.atlas.place(place).world
    earliest = max(since, c.atlas.arrived(body), capable, c.history._segments[world][0][0])
    if (c.people.experience(who).active < minutes
            or c.reading(world) - c.history.reading_at(world, earliest) < minutes):
        return f"Need {minutes} active local minutes under these conditions."
    if _occupied(c, who, place, minutes):
        return "The sitting overlaps another duty or recovery period."
    return ""


def _book(c, key, place, minutes, title, *bodies):
    world = c.atlas.place(place).world
    c.calendar.add(f"background/inheritance/{label(key)}", Routine(
        world, title, c.reading(world) - minutes, minutes, place=place,
        participants=tuple(c.people.owner(b) for b in bodies if b)))


@dataclass(frozen=True, slots=True)
class Study:
    """One keeper-established impression, without an automatic interpretation.

    A live instructor or another person's carried original requires that
    person's participation as tutor. An optional lead reserves this exposure
    for a person who actually took a place.
    """

    legacy: str
    part: str
    sense: str
    observation: str
    minutes: int
    _: KW_ONLY
    tutor: str = ""
    lead: str = ""

    def __post_init__(self):
        _fields(self, required=("legacy", "part", "sense", "observation"))
        _count(self.minutes)
        for field in ("tutor", "lead"):
            if getattr(self, field) != "":
                _fields(self, required=(field,))

    def validate(self, c, body, place):
        c.legacies._part(self.legacy, self.part)
        source = c.legacies.get(self.legacy)
        if source.instructor and self.tutor != source.instructor:
            raise ValueError("name the living instructor who holds this inheritance")
        if self.tutor:
            if not (source.instructor or source.ware):
                raise ValueError("this site has no instructor or carried original")
            if c.people.owner(self.tutor) == c.people.owner(body):
                raise ValueError("choose a separate willing instructor or holder")
        if self.lead:
            c.adventures.offer(self.lead)

    def _admission(self, c, owner):
        grants = c.legacies.decisions(self.legacy, owner, self.part)
        if not grants or not grants[-1].granted:
            return None
        if any((g.part, g.sense, g.observation) == (self.part, self.sense, self.observation)
               for g in c.legacies.glimpses(self.legacy, owner)):
            return None
        if self.lead and (c.adventures.state(self.lead) == "latent"
                          or owner not in c.leads.accepted(self.lead)):
            return None
        return grants[-1]

    def prompt(self, c, owner):
        if self._admission(c, owner):
            return f"{owner} has permission to examine {self.part} of {self.legacy}."
        return ""

    def reserved(self, c, protected):
        return self.tutor != "" and c.people._owners.get(self.tutor) in protected

    def claims(self, c, body, place):
        # Admission at this very instant cannot fund a completed sitting.
        # A latent or exhausted source creates no contest between readers.
        if (not self._admission(c, c.people.owner(body)) or c.legacies.loss(self.legacy, self.part)
                or c.legacies.remaining(self.legacy) == 0):
            return ()
        source = c.legacies.get(self.legacy)
        claims = [f"lead/{self.lead}"] if self.lead else []
        if source.uses is not None:
            claims.append(f"legacy/{self.legacy}")
        if source.ware:
            claims.append(f"ware/{source.ware}")
        if self.tutor:
            claims.append(f"person/{c.people.owner(self.tutor)}")
        return tuple(claims)

    def blocked(self, c, body, place, protected):
        owner = c.people.owner(body)
        grant = self._admission(c, owner)
        if not grant:
            return "A fresh impression needs permission and any required place."
        source = c.legacies.get(self.legacy)
        if c.legacies.loss(self.legacy, self.part) or c.legacies.remaining(self.legacy) == 0:
            return "This source can no longer give that impression."
        if (self.sense not in c.people.body(body).senses
                or not c.people.mind(owner).can_sense(body)):
            return "The reader cannot perceive this impression."
        if source.ware and c.markets.ware(source.ware).holder != (self.tutor or body):
            return "The original is in other hands."
        try:
            if c.legacies.place(self.legacy) != place:
                return "The source is elsewhere."
            teacher = c.people.owner(self.tutor) if self.tutor else None
        except KeyError:
            return "The source has lost its instructor or holder."
        since = grant.when
        if source.ware:
            since = max(since, c.markets.custody_since(source.ware))
        if self.lead:
            entry = next(m for m in c.leads.meetings(self.lead)
                         if m.observer == owner and m.accepted)
            since = max(since, entry.when)
        if source.agreement:
            parties = c.social.proposal(source.agreement).participants
            if owner not in parties or not c.social.agreed(source.agreement):
                return "The exact terms must still be agreed."
            since = max(since, c.social.answers(source.agreement)[-1].when)
        else:
            parties = ()
        if teacher:
            if teacher != grant.by and teacher not in parties:
                return "The instructor or holder must consent to this reading."
            if source.instructor and source.agreement and teacher not in parties:
                return "The current instructor must be party to the agreement."
            if issue := _window(c, self.tutor, place, protected, self.minutes, since,
                                "teach" if source.instructor else "present", self.part):
                return issue
        return _window(c, body, place, protected, self.minutes, since, "study", self.sense, self.part)

    def apply(self, c, body, place, key, reason):
        self.validate(c, body, place)
        if issue := self.blocked(c, body, place, c.background.protected()):
            raise ValueError(issue)
        _book(c, key, place, self.minutes, f"Study {self.part} of {self.legacy}", body, self.tutor)
        c.legacies.study(self.legacy, body, self.part, sense=self.sense, observation=self.observation)
        return f"{body} studied {self.part} of {self.legacy} for {self.minutes} minutes."


@dataclass(frozen=True, slots=True)
class Interpret:
    """A personal reading, revision or withdrawal of a particular impression.

    An empty previous meaning asks for the first interpretation. An empty
    new meaning retracts a previous reading. Revisiting an old conclusion
    after withdrawing it requires a fresh judgement by the keeper.
    """

    legacy: str
    part: str
    observation: str
    meaning: str
    minutes: int
    _: KW_ONLY
    previous: str = ""

    def __post_init__(self):
        _fields(self, required=("legacy", "part", "observation"))
        _count(self.minutes)
        for field in ("meaning", "previous"):
            if getattr(self, field) != "":
                _fields(self, required=(field,))
        if self.previous == self.meaning:
            raise ValueError("describe a change in understanding")

    def validate(self, c, body, place):
        c.legacies._part(self.legacy, self.part)

    def _memory(self, c, owner):
        impressions = c.legacies.glimpses(self.legacy, owner)
        for i in reversed(range(len(impressions))):
            g = impressions[i]
            if (g.part, g.observation) != (self.part, self.observation):
                continue
            glosses = [r for r in c.legacies.glosses(self.legacy, owner) if r.glimpse == i]
            latest = glosses[-1] if glosses else g
            if (latest.meaning or "") != self.previous or (glosses and not self.previous):
                return None
            if self.meaning and any(r.meaning == self.meaning for r in (g, *glosses)):
                return None
            return i, latest.when
        return None

    def prompt(self, c, owner):
        if self._memory(c, owner):
            return f"{owner} remembers “{self.observation}”."
        return ""

    def blocked(self, c, body, place, protected):
        memory = self._memory(c, c.people.owner(body))
        if memory is None:
            return "Need a personal impression with the expected previous interpretation."
        return _window(c, body, place, protected, self.minutes, memory[1], "interpret", self.part)

    def apply(self, c, body, place, key, reason):
        self.validate(c, body, place)
        if issue := self.blocked(c, body, place, c.background.protected()):
            raise ValueError(issue)
        owner, reason = c.people.owner(body), label(reason)
        index, _ = self._memory(c, owner)
        _book(c, key, place, self.minutes, f"Reconsider {self.part} of {self.legacy}", body)
        c.legacies.reflect(self.legacy, owner, index, reason=reason, meaning=self.meaning or None)
        verb = "interpreted" if self.meaning else "withdrew a reading of"
        return f"{owner} {verb} {self.part} of {self.legacy} after {self.minutes} minutes."


ACTIONS = (Study, Interpret)
