"""XIII.14–17. The individuals exposed to a hunt and what the district can prove."""

from dataclasses import asdict, dataclass, replace
from fractions import Fraction

from .channels import _number
from .geography import _fields, label
from .harvest import _count
from .identity import _Record
from .routes import minutes
from .training import _distinct


@dataclass(frozen=True, slots=True)
class Haunt:
    when: Fraction
    local: Fraction
    area: str
    tenure: str
    habits: tuple[str, ...]
    seeking: bool
    reason: str


@dataclass(frozen=True, slots=True)
class Sighting:
    when: Fraction
    local: Fraction
    place: str
    animal: str
    witness: str
    sense: str
    sign: str


@dataclass(frozen=True, slots=True)
class Pursuit:
    """An individual's technique. Costs apply to the whole release."""

    sense: str
    cue: str
    count: int
    reserve: str
    cost: Fraction
    action: str
    withdrawal: str
    needs: tuple[str, ...] = ()
    blocked_by: tuple[str, ...] = ()
    traits: tuple[str, ...] = ()

    def __post_init__(self):
        _fields(self, required=("sense", "cue", "reserve", "action", "withdrawal"),
                names=("needs", "blocked_by", "traits"))
        _count(self.count)
        object.__setattr__(self, "cost", minutes(self.cost, positive=True))


@dataclass(frozen=True, slots=True)
class Lure(_Record):
    """A visible or detectable subject and the body at its position."""

    subject: str
    body: str
    cues: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class Strike:
    when: Fraction
    place: str
    animal: str
    method: Pursuit
    lures: tuple[Lure, ...]
    outcomes: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class Bounty:
    sponsor: str
    area: str
    species: str
    reward: int
    terms: str
    individual: str | None = None
    tenure: str | None = None

    def __post_init__(self):
        _fields(self, required=("sponsor", "area", "species", "terms"))
        _count(self.reward)
        for field in ("individual", "tenure"):
            if getattr(self, field) is not None:
                object.__setattr__(self, field, label(getattr(self, field)))


@dataclass(frozen=True, slots=True)
class Remains:
    when: Fraction
    place: str
    condition: str
    claims: str
    expires: Fraction | None
    lost: str = ""


@dataclass(frozen=True, slots=True)
class Trophy:
    when: Fraction
    animal: str
    species: str
    hunter: str
    place: str
    tenure: str
    evidence: str
    bounty: str | None = None
    paid: Fraction | None = None
    judgement: str = ""


class Hunts:
    """Private records of named beasts. Never add sightings to a census."""

    def __init__(self, session):
        self._session = session
        self._haunts: dict[str, list[Haunt]] = {}
        self._sightings: list[Sighting] = []
        self._methods: dict[tuple[str, str], Pursuit] = {}
        self._strikes: list[Strike] = []
        self._bounties: dict[str, Bounty] = {}
        self._trophies: dict[str, Trophy] = {}
        self._remains: dict[str, Remains] = {}

    def _log(self, *event):
        self._session._journal.append(["hunt", *event])

    def _local(self, area):
        c = self._session
        world = c.atlas.place(area).world
        c.interiors._require(world)
        return c.reading(world)

    def _site(self, animal):
        c = self._session
        c.beasts.get(animal)
        if c.people.experience(animal).state == "ended":
            raise ValueError("this life has ended")
        place = c.atlas.position(animal)
        self._local(place)
        return place

    def track(self, animal, area, tenure, *, habits=(), seeking=False, reason) -> Haunt:
        """Record a new range, behaviour or decision. Departure need not imply death."""
        animal, area, tenure, reason = map(label, (animal, area, tenure, reason))
        if type(seeking) is not bool or not self._session.atlas.contains(area, self._site(animal)):
            raise ValueError("identify the actual district and whether the animal is hunting")
        entry = Haunt(self._session.now, self._local(area), area, tenure, _distinct(habits),
                      seeking, reason)
        self._haunts.setdefault(animal, []).append(entry)
        self._log("track", animal, area, tenure, entry.habits, seeking, reason)
        return entry

    def history(self, animal):
        return tuple(self._haunts[label(animal)])

    def living(self, area, *, species=None, tenure=None, habit=None, maturity=None, present=False):
        """Last affiliation and physical presence are independent. Include sleepers."""
        area = label(area)
        c = self._session
        c.atlas.place(area)
        if type(present) is not bool:
            raise TypeError("present must be boolean")
        return frozenset(who for who, entries in self._haunts.items()
                         if (row := entries[-1]).area == area
                         and c.people.experience(who).state != "ended"
                         and (species is None or c.beasts.get(who).species == species)
                         and (maturity is None or c.beasts.get(who).maturity == maturity)
                         and (tenure is None or row.tenure == tenure)
                         and (habit is None or habit in row.habits)
                         and (not present or c.atlas.contains(area, c.atlas.position(who))))

    def _observer(self, animal, witness, sense):
        c = self._session
        site = self._site(animal)
        viewer = c.people.owner(witness)
        if (c.atlas.position(witness) != site or sense not in c.people.body(witness).senses
                or not c.people._active(viewer).mind.can_sense(witness)):
            raise ValueError("the witness cannot sense this sign here")
        return viewer, site

    def observe(self, animal, witness, sense, *, subject, source, sign) -> Sighting:
        """Public account contains the perceived sign, never the keeper's identification."""
        animal, witness, sense, subject, source, sign = map(
            label, (animal, witness, sense, subject, source, sign))
        c = self._session
        viewer, site = self._observer(animal, witness, sense)
        sight = Sighting(c.now, self._local(site), site, animal, witness, sense, sign)
        self._sightings.append(sight)
        c._receive(viewer, subject, source, sign)
        self._log("observe", animal, witness, sense, subject, source, sign)
        return sight

    def sightings(self, animal):
        animal = label(animal)
        return tuple(s for s in self._sightings if s.animal == animal)

    def method(self, animal, key, technique: Pursuit):
        animal, key = label(animal), label(key)
        self._site(animal)
        if not isinstance(technique, Pursuit):
            raise TypeError("identify a hunting method")
        self._session.reserves.get(animal, technique.reserve)
        self._methods[animal, key] = technique
        self._log("method", animal, key, asdict(technique))

    def check(self, animal, key, lures, *, consequence=None) -> Pursuit:
        """Inspect the current opportunity without deciding to strike."""
        animal, key = label(animal), label(key)
        site = self._site(animal)
        method = self._methods[animal, key]
        c, state = self._session, self.history(animal)[-1]
        c.people._check_travel(animal)
        body = c.people.body(animal)
        if (not state.seeking or not c.atlas.contains(state.area, site)
                or method.sense not in body.senses or not c.people.mind(animal).can_sense(animal)
                or not set(method.traits).issubset(body.traits)):
            raise ValueError("the hunter lacks motive, position or ability")
        conditions = {e.kind for e in c.atlas.environments(site).values()}
        if c.interiors.assess(site, needs=method.needs).missing or conditions.intersection(
                method.blocked_by):
            raise ValueError("the necessary local conditions do not hold")
        if (not isinstance(lures, (tuple, list)) or len(lures) != method.count
                or not all(isinstance(obj, Lure) for obj in lures)):
            raise ValueError("identify each detectable subject")
        _distinct(obj.subject for obj in lures)
        for obj in lures:
            c.people.owner(obj.body)
            if c.atlas.position(obj.body) != site or method.cue not in obj.cues:
                raise ValueError("the required cue is missing at the site")
        c.reserves.check(animal, {method.reserve: method.cost}, consequence=consequence)
        return method

    def strike(self, animal, key, lures, *, outcomes, consequence=None) -> Strike:
        """One adjudicated outcome per subject. Spending occurs even on a failed catch."""
        animal, key = label(animal), label(key)
        method = self.check(animal, key, lures, consequence=consequence)
        if not isinstance(outcomes, (list, tuple)) or len(outcomes) != len(lures):
            raise ValueError("describe what happens to each subject")
        c = self._session
        entry = Strike(c.now, c.atlas.position(animal), animal, method, tuple(lures),
                       tuple(map(label, outcomes)))
        c.reserves._spend(animal, {method.reserve: method.cost}, reason=method.action,
                          consequence=consequence)
        self._strikes.append(entry)
        self._log("strike", animal, key, tuple(map(asdict, lures)), entry.outcomes, consequence)
        return entry

    def strikes(self, animal):
        animal = label(animal)
        return tuple(s for s in self._strikes if s.animal == animal)

    def post(self, key, notice: Bounty):
        key = label(key)
        if key in self._bounties or not isinstance(notice, Bounty):
            raise ValueError("use a fresh notice")
        self._local(notice.area)
        self._session.beasts.species(notice.species)
        if notice.individual and self._session.beasts.get(notice.individual).species != notice.species:
            raise ValueError("the named animal belongs to a different species")
        self._bounties[key] = notice
        self._log("post", key, asdict(notice))

    def notice(self, key):
        return self._bounties[label(key)]

    def _death(self, animal):
        c = self._session
        event = c._journal[-1]
        trace = c.souls.trace_for(animal)
        death = (event[:3] == ["soul", "die", trace] and c.souls.get(trace).person == animal
                 if trace else event[:4] == ["people", "state", animal, "ended"])
        if not death:
            raise ValueError("establish physical evidence when the animal is taken")

    def leave(self, animal, *, condition, claims, life=None) -> Remains:
        """Ground a later recovery without creating a second life, soul or treasure."""
        animal, condition, claims = map(label, (animal, condition, claims))
        site = self._session.atlas.position(animal)
        self.history(animal)
        self._death(animal)
        if animal in self._remains or animal in self._trophies:
            raise ValueError("already accounted for")
        if life is not None:
            life = minutes(life, positive=True)
        expires = None if life is None else self._local(site) + life
        row = Remains(self._session.now, site, condition, claims, expires)
        self._remains[animal] = row
        self._log("leave", animal, condition, claims, life)
        return row

    def remains(self, animal) -> Remains:
        return self._remains[label(animal)]

    def _recoverable(self, animal):
        row = self.remains(animal)
        if (row.lost or animal in self._trophies or
                row.expires is not None and self._local(row.place) >= row.expires):
            raise ValueError("the proof is no longer available here")
        return row

    def lose(self, animal, *, reason):
        animal, reason = label(animal), label(reason)
        self._remains[animal] = replace(self._recoverable(animal), lost=reason)
        self._log("lose", animal, reason)

    def _proof(self, animal, hunter, evidence):
        c = self._session
        site = c.atlas.position(animal)
        if animal in self._remains:
            site = self._recoverable(animal).place
        else:
            self._death(animal)
        c.harvest._present(hunter, site)
        who = c.people.owner(hunter)
        state = self.history(animal)[-1]
        if (animal in self._trophies or c.people.experience(animal).state != "ended"
                or not c.atlas.contains(state.area, site)):
            raise ValueError("no new local proof")
        return Trophy(c.now, animal, c.beasts.get(animal).species, who, site, state.tenure, evidence)

    def collect(self, animal, hunter, *, evidence) -> Trophy:
        """Ground a single proof in the death or in the remains left there."""
        animal, hunter, evidence = map(label, (animal, hunter, evidence))
        trophy = self._proof(animal, hunter, evidence)
        self._trophies[animal] = trophy
        self._log("collect", animal, hunter, evidence)
        return trophy

    def trophy(self, animal):
        return self._trophies[label(animal)]

    def _payable(self, key, animal):
        notice, trophy = self.notice(key), self.trophy(animal)
        c = self._session
        if (trophy.bounty or not c.atlas.contains(notice.area, trophy.place)
                or notice.species != trophy.species
                or notice.tenure and notice.tenure != trophy.tenure
                or notice.individual and notice.individual != animal):
            raise ValueError("the proof has been used or falls outside the notice")
        return notice, trophy

    def pay(self, key, animal, *, judgement) -> Trophy:
        """The keeper resolves proof, authority and delivery before releasing any funds."""
        key, animal, judgement = map(label, (key, animal, judgement))
        c = self._session
        notice, trophy = self._payable(key, animal)
        paid = replace(trophy, bounty=key, paid=c.now, judgement=judgement)
        c.markets._pay(notice.sponsor, trophy.hunter, notice.reward, judgement)
        self._trophies[animal] = paid
        self._log("pay", key, animal, judgement)
        return paid

    def _replay(self, event):
        match event:
            case ["track", animal, area, tenure, habits, seeking, reason]:
                self.track(animal, area, tenure, habits=habits, seeking=seeking, reason=reason)
            case ["observe", animal, witness, sense, subject, source, sign]:
                self.observe(animal, witness, sense, subject=subject, source=source, sign=sign)
            case ["method", animal, key, dict() as data]:
                self.method(animal, key, Pursuit(**{**data, "cost": _number(data["cost"])}))
            case ["strike", animal, key, list() as lures, outcomes, consequence]:
                self.strike(animal, key, [Lure(**v) for v in lures], outcomes=outcomes,
                            consequence=consequence)
            case ["post", key, dict() as data]:
                self.post(key, Bounty(**data))
            case ["leave", animal, condition, claims, life]:
                self.leave(animal, condition=condition, claims=claims,
                           life=None if life is None else _number(life))
            case ["lose", animal, why]:
                self.lose(animal, reason=why)
            case ["collect", animal, hunter, evidence]:
                self.collect(animal, hunter, evidence=evidence)
            case ["pay", key, animal, judgement]:
                self.pay(key, animal, judgement=judgement)
            case _:
                raise ValueError("invalid hunt event")
