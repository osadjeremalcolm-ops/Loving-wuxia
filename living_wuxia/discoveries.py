"""VIII.15. What can be repeated here, and what has actually been seen?"""

from dataclasses import asdict, dataclass
from fractions import Fraction

from .geography import _labels, label
from .identity import _Record


@dataclass(frozen=True, slots=True)
class Discovery(_Record):
    """One reproducible effect, including the use of a finished product.

    Conditions and laws belong to the habitat. Materials name things the
    keeper establishes are on hand. A compact, when required, names the
    social proposal whose participants must cooperate here in person.
    """
    name: str
    place: str
    originator: str
    observation: str
    method: str
    materials: tuple[str, ...] = ()
    conditions: tuple[str, ...] = ()
    laws: tuple[str, ...] = ()
    skill: str = ""
    compact: str = ""


@dataclass(frozen=True, slots=True)
class Origin:
    discovery: Discovery
    parent: str | None
    when: Fraction
    local: Fraction


@dataclass(frozen=True, slots=True)
class Requirements:
    missing_materials: tuple[str, ...]
    missing_conditions: tuple[str, ...]
    missing_laws: tuple[str, ...]
    missing_skill: tuple[str, ...]
    missing_traits: tuple[str, ...]
    missing_compact: tuple[str, ...]

    @property
    def missing(self) -> tuple[str, ...]:
        return (self.missing_materials + self.missing_conditions + self.missing_laws
                + self.missing_skill + self.missing_traits + self.missing_compact)

    @property
    def possible(self) -> bool:
        return not self.missing


@dataclass(frozen=True, slots=True)
class Trial:
    when: Fraction
    local: Fraction
    place: str
    body: str | None
    materials: tuple[str, ...]
    requirements: Requirements
    success: bool
    outcome: str
    evidence: str


class Discoveries:
    """Private history. Parentage conveys provenance, never automatic prerequisites.

    Using a purchased pigment has its own entry, distinct from growing its
    source. Teaching, recognition, possession and payment remain independent.
    """

    def __init__(self, session):
        self._session = session
        self._origins: dict[str, Origin] = {}
        self._trials: dict[str, list[Trial]] = {}

    def record(self, key: str, discovery: Discovery, *, parent: str | None = None) -> Origin:
        """Date the registration. The originating person may be long dead."""
        key = label(key)
        if key in self._origins:
            raise ValueError("discovery already recorded")
        if not isinstance(discovery, Discovery):
            raise TypeError("expected a Discovery")
        c = self._session
        world = c.atlas.place(discovery.place).world
        c.people.person(discovery.originator)
        if discovery.compact:
            c.social.proposal(discovery.compact)
        if parent is not None:
            parent = label(parent)
            self.get(parent)
        item = Origin(discovery, parent, c.now, c.reading(world))
        self._origins[key] = item
        self._trials[key] = []
        c._journal.append(["discovery", "record", key, asdict(discovery), parent])
        return item

    def get(self, key: str) -> Origin:
        return self._origins[label(key)]

    def lineage(self, key: str) -> tuple[str, ...]:
        branch = []
        key = label(key)
        while key is not None:
            branch.append(key)
            key = self.get(key).parent
        return tuple(reversed(branch))

    def assess(self, key: str, place: str, *, body=None, materials=()) -> Requirements:
        """Check the actual site and directed form. Natural effects need no worker."""
        d = self.get(key).discovery
        c = self._session
        place = label(place)
        site = c.interiors.assess(place, needs=d.conditions, laws=d.laws)
        supplies = set(_labels(materials))
        person = None
        if body is not None:
            body = label(body)
            person = c.people.owner(body)
            if c.atlas.position(body) != place or not c.people._active(person).mind.can_direct(body):
                raise ValueError("expected an active, directed body at the trial site")
        skill = traits = compact = ()
        if d.skill:
            if person not in c.people.specialists(d.skill):
                skill = (d.skill,)
            else:
                needed = c.people.practice(person, d.skill).required_traits
                traits = tuple(t for t in needed if t not in c.people.body(body).traits)
        if d.compact:
            group = c.social.proposal(d.compact).participants
            if (person not in group or not c.social.agreed(d.compact)
                    or any(c.people.experience(who).state != "active" or
                           not any(c.atlas.position(b) == place for b in c.people.mind(who).focus)
                           for who in group)):
                compact = (d.compact,)
        return Requirements(tuple(m for m in d.materials if m not in supplies),
                            site.missing_conditions, site.missing_laws, skill, traits, compact)

    def trial(self, key: str, place: str, *, success: bool, outcome: str, evidence: str,
              body=None, materials=()) -> Trial:
        """Preserve the check at this instant, even for a failed or spoiled sample.

        This records evidence only. Debit any counted lot through harvest.use
        separately and disclose observations to the people who received them.
        """
        key, place, outcome, evidence = map(label, (key, place, outcome, evidence))
        if type(success) is not bool:
            raise TypeError("expected a success decision")
        if body is not None:
            body = label(body)
        materials = tuple(dict.fromkeys(_labels(materials)))
        check = self.assess(key, place, body=body, materials=materials)
        if success and not check.possible:
            raise ValueError("missing discovery prerequisites")
        c = self._session
        item = Trial(c.now, c.reading(c.atlas.place(place).world), place, body,
                     materials, check, success, outcome, evidence)
        self._trials[key].append(item)
        c._journal.append(["discovery", "trial", key, place, body, materials,
                           success, outcome, evidence])
        return item

    def trials(self, key: str) -> tuple[Trial, ...]:
        return tuple(self._trials[label(key)])

    def _replay(self, event):
        match event:
            case ["record", key, dict() as data, parent]:
                self.record(key, Discovery(**data), parent=parent)
            case ["trial", key, place, body, materials, success, outcome, evidence]:
                self.trial(key, place, body=body, materials=materials, success=success,
                           outcome=outcome, evidence=evidence)
            case _:
                raise ValueError("unknown discovery event")
