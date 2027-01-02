"""Martial practice, introductions and obligations in a named local society."""

from dataclasses import asdict, dataclass
from fractions import Fraction

from .geography import _labels, label
from .identity import _Record

MASTERY = ("Novice", "Familiar", "Skilled", "Expert", "Mastered", "Perfected",
           "Grandmaster", "Transcendent")


@dataclass(frozen=True, slots=True)
class Art(_Record):
    """One distinct practice. Register a demanding extension as a separate branch."""

    name: str
    purpose: str
    force: str
    movement: str
    drill: str
    strength: str
    limitation: str
    traits: tuple[str, ...] = ()
    senses: tuple[str, ...] = ()
    requires: tuple[str, ...] = ()
    supports: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class Teaching:
    art: Art
    parent: str | None
    origin: str
    when: Fraction


@dataclass(frozen=True, slots=True)
class Evidence:
    when: Fraction
    level: str | None
    observation: str
    witnesses: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class Application:
    """A private check of prerequisites. Meeting them never awards a success."""

    level: str | None
    missing_traits: tuple[str, ...]
    missing_senses: tuple[str, ...]
    missing_conditions: tuple[str, ...]
    missing_supports: tuple[str, ...]
    bodily_conditions: tuple[str, ...]

    @property
    def possible(self) -> bool:
        return not (self.missing_traits or self.missing_senses or
                    self.missing_conditions or self.missing_supports)


@dataclass(frozen=True, slots=True)
class Recognition:
    when: Fraction
    accepted: bool
    source: str
    reason: str
    sponsor: str | None


@dataclass(frozen=True, slots=True)
class Obligation:
    when: Fraction
    cause: str
    witnesses: tuple[str, ...]
    limits: str
    fulfilment: str


@dataclass(frozen=True, slots=True)
class Position:
    when: Fraction
    person: str
    understanding: str
    reason: str


class Martial:
    def __init__(self, session):
        self._session = session
        self._arts: dict[str, Teaching] = {}
        self._evidence: dict[tuple[str, str], list[Evidence]] = {}
        self._rolls: dict[tuple[str, str, str], list[Recognition]] = {}
        self._obligations: dict[str, Obligation] = {}
        self._positions: dict[str, list[Position]] = {}

    def _log(self, *event):
        self._session._journal.append(["martial", *event])

    def _person(self, person):
        person = label(person)
        self._session.people.person(person)
        return person

    def _witnesses(self, keys):
        return tuple(dict.fromkeys(self._person(k) for k in _labels(keys)))

    def teach(self, key: str, art: Art, *, origin: str, parent: str | None = None):
        """Register a practice or a variation. No pupil learns it on registration."""
        key, origin = label(key), label(origin)
        if not isinstance(art, Art):
            raise TypeError("expected an Art")
        if key in self._arts:
            raise ValueError("art already exists")
        if parent is not None:
            parent = label(parent)
            self.teaching(parent)
        self._arts[key] = Teaching(art, parent, origin, self._session.now)
        self._log("art", key, asdict(art), origin, parent)

    def teaching(self, key: str) -> Teaching:
        return self._arts[key]

    def lineage(self, key: str) -> tuple[str, ...]:
        branch = []
        while key is not None:
            branch.append(key)
            key = self.teaching(key).parent
        return tuple(reversed(branch))

    def demonstrate(self, who: str, key: str, observation: str, *,
                    level: str | None = None, witnesses=()) -> Evidence:
        """Preserve failed trials and corrections even when mastery is unchanged."""
        who, key, observation = self._person(who), label(key), label(observation)
        self.teaching(key)
        if level is not None and level not in MASTERY:
            raise ValueError("unknown technique mastery")
        witnesses = self._witnesses(witnesses)
        item = Evidence(self._session.now, level, observation, witnesses)
        self._evidence.setdefault((who, key), []).append(item)
        self._log("evidence", who, key, observation, level, witnesses)
        return item

    def evidence(self, who: str, key: str) -> tuple[Evidence, ...]:
        self.teaching(key)
        return tuple(self._evidence.get((self._person(who), key), ()))

    def mastery(self, who: str, key: str) -> str | None:
        return next((e.level for e in reversed(self.evidence(who, key)) if e.level), None)

    def assess(self, body: str, key: str, *, conditions=()) -> Application:
        """Every requirement and at least one listed support must be present.

        Input describes what the GM has established in this scene. Only the
        current form supplies senses and bodily traits. A title supplies none.
        """
        people = self._session.people
        owner = people.owner(body)
        if not people._active(owner).mind.can_direct(body):
            raise ValueError("body cannot be directed")
        form = people.body(body)
        traits = self._session.dao.traits(body)
        senses = self._session.dao.senses(body)
        art = self.teaching(key).art
        context = set(_labels(conditions))
        return Application(
            self.mastery(owner, key),
            tuple(x for x in art.traits if x not in traits),
            tuple(x for x in art.senses if x not in senses),
            tuple(x for x in art.requires if x not in context),
            () if context.intersection(art.supports) else art.supports,
            form.conditions,
        )

    def recognise(self, community: str, person: str, scope: str, *, accepted: bool,
                  source: str, reason: str, sponsor: str | None = None):
        """Record an introduction, office, epithet or exclusion in one circle."""
        community, scope, source, reason = map(label, (community, scope, source, reason))
        self._session.people.community(community)
        person = self._person(person)
        if type(accepted) is not bool:
            raise TypeError("expected a recognition decision")
        if sponsor is not None:
            sponsor = self._person(sponsor)
        record = Recognition(self._session.now, accepted, source, reason, sponsor)
        self._rolls.setdefault((community, person, scope), []).append(record)
        self._log("recognise", community, person, scope, accepted, source, reason, sponsor)

    def recognition(self, community: str, person: str, scope: str) -> tuple[Recognition, ...]:
        return tuple(self._rolls.get((community, person, scope), ()))

    def recognised(self, community: str, scope: str) -> frozenset[str]:
        self._session.people.community(community)
        return frozenset(who for (group, who, kind), records in self._rolls.items()
                         if group == community and kind == scope and records[-1].accepted)

    def obligation(self, proposal: str, *, cause: str, limits: str, fulfilment: str,
                   witnesses=()):
        """Annotate the exact words already put forward through Social.propose."""
        self._session.social.proposal(proposal)
        if proposal in self._obligations:
            raise ValueError("obligation already documented")
        cause, limits, fulfilment = map(label, (cause, limits, fulfilment))
        witnesses = self._witnesses(witnesses)
        self._obligations[proposal] = Obligation(self._session.now, cause, witnesses,
                                                 limits, fulfilment)
        self._positions[proposal] = []
        self._log("obligation", proposal, cause, limits, fulfilment, witnesses)

    def terms(self, proposal: str) -> Obligation:
        return self._obligations[proposal]

    def interpret(self, proposal: str, person: str, understanding: str, *, reason: str):
        """A party, mediator or witness can disagree without changing the agreement."""
        person, understanding, reason = self._person(person), label(understanding), label(reason)
        self._positions[proposal].append(Position(self._session.now, person, understanding, reason))
        self._log("interpret", proposal, person, understanding, reason)

    def positions(self, proposal: str) -> tuple[Position, ...]:
        return tuple(self._positions[proposal])

    def _replay(self, event):
        match event:
            case ["art", key, dict() as data, origin, parent]:
                self.teach(key, Art(**data), origin=origin, parent=parent)
            case ["evidence", who, key, text, level, witnesses]:
                self.demonstrate(who, key, text, level=level, witnesses=witnesses)
            case ["recognise", group, who, scope, decision, source, reason, sponsor]:
                self.recognise(group, who, scope, accepted=decision, source=source,
                               reason=reason, sponsor=sponsor)
            case ["obligation", key, cause, limits, fulfilment, witnesses]:
                self.obligation(key, cause=cause, limits=limits, fulfilment=fulfilment,
                                witnesses=witnesses)
            case ["interpret", key, who, meaning, reason]:
                self.interpret(key, who, meaning, reason=reason)
            case _:
                raise ValueError("unknown martial event")
