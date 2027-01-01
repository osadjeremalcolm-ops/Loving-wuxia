"""XV.6–8 and 11. Separate permission, sensory evidence and later interpretations.

The school, market, body and proposed compact keep their own records. The
keeper decides what was revealed, how much someone grasped and what was tried.
"""

from dataclasses import asdict, dataclass
from fractions import Fraction

from .geography import label
from .harvest import _count
from .identity import _Record


@dataclass(frozen=True, slots=True)
class Legacy(_Record):
    name: str
    giver: str
    competence: str
    motive: str
    intended: str
    recognition: str
    preservation: str
    parts: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class Bequest:
    when: Fraction
    legacy: Legacy
    place: str                    # Original seat. A travelling source can move.
    ware: str | None
    instructor: str | None        # A living source's particular body
    agreement: str | None
    uses: int | None              # Total exposures of this source, across all parts


@dataclass(frozen=True, slots=True)
class Admission:
    when: Fraction
    granted: bool
    by: str | None
    reason: str
    token: str | None


@dataclass(frozen=True, slots=True)
class Glimpse:
    when: Fraction
    place: str
    body: str
    part: str
    sense: str
    observation: str
    meaning: str | None


@dataclass(frozen=True, slots=True)
class Gloss:
    when: Fraction
    glimpse: int
    reason: str
    meaning: str | None


@dataclass(frozen=True, slots=True)
class Excerpt:
    """One custodian's reading at the time of transcription, even if later retracted."""

    source: str
    part: str
    author: str
    glimpse: int
    text: str
    house: str
    branch: str


@dataclass(frozen=True, slots=True)
class Reconstruction:
    when: Fraction
    person: str
    sources: tuple[tuple[str, str], ...]
    gap: str
    solution: str
    limit: str
    claim: str


class Legacies:
    def __init__(self, session):
        self._session = session
        self._sources: dict[str, Bequest] = {}
        self._permissions: dict[tuple[str, str, str], list[Admission]] = {}
        self._samples: dict[tuple[str, str], list[Glimpse]] = {}
        self._glosses: dict[tuple[str, str], list[Gloss]] = {}
        self._remaining: dict[str, int | None] = {}
        self._lost: dict[tuple[str, str], tuple[Fraction, str]] = {}
        self._versions: dict[str, Reconstruction] = {}
        # Rebuilt by the corresponding transcription decisions on replay.
        self._excerpts: dict[str, Excerpt] = {}

    def _log(self, *event):
        self._session._journal.append(["legacy", *event])

    def preserve(self, key: str, legacy: Legacy, *, place: str, ware=None, instructor=None,
                 agreement=None, uses=None) -> Bequest:
        """One site, travelling object or instructor. Keep separately limited sources distinct."""
        key, place = label(key), label(place)
        if key in self._sources or not isinstance(legacy, Legacy) or not legacy.parts:
            raise ValueError("identify a fresh source with at least one surviving part")
        c = self._session
        c.interiors._require(c.atlas.place(place).world)
        if ware is not None:
            ware = label(ware)
            if (instructor is not None or c.markets.ware(ware).place != place
                    or any(s.ware == ware for s in self._sources.values())):
                raise ValueError("register one original ware at its location")
        if instructor is not None:
            instructor = label(instructor)
            c.harvest._present(instructor, place)
        if agreement is not None:
            agreement = label(agreement)
            proposal = c.social.proposal(agreement)
            if instructor and c.people.owner(instructor) not in proposal.participants:
                raise ValueError("include the living teacher in the agreement")
        if uses is not None:
            _count(uses)
        entry = Bequest(c.now, legacy, place, ware, instructor, agreement, uses)
        self._sources[key] = entry
        self._remaining[key] = uses
        self._log("preserve", key, asdict(legacy), place, ware, instructor, agreement, uses)
        return entry

    def get(self, key) -> Bequest:
        return self._sources[label(key)]

    def excerpt(self, key) -> Excerpt:
        return self._excerpts[label(key)]

    def transmission(self, key) -> tuple[Excerpt, ...]:
        """Read the chain of surviving versions from the earliest copy forward."""
        key = label(key)
        self.get(key)
        rows = []
        while key in self._excerpts:
            rows.append(self.excerpt(key))
            key = rows[-1].source
        return tuple(reversed(rows))

    def remaining(self, key) -> int | None:
        return self._remaining[label(key)]

    def place(self, key) -> str:
        s, c = self.get(key), self._session
        if s.ware:
            return c.markets.ware(s.ware).place
        if s.instructor:
            return c.atlas.position(s.instructor)
        return s.place

    def _part(self, key, part):
        if part not in self.get(key).legacy.parts:
            raise ValueError("no such part of the source")

    def loss(self, key, part):
        key, part = label(key), label(part)
        self._part(key, part)
        return self._lost.get((key, part))

    def lose(self, key, part, *, reason):
        """Only this original is damaged. Other people's memories survive."""
        key, part, reason = map(label, (key, part, reason))
        if self.loss(key, part):
            raise ValueError("this part was already lost")
        self._lost[key, part] = (self._session.now, reason)
        self._log("lose", key, part, reason)

    def decisions(self, key, person, part) -> tuple[Admission, ...]:
        key, person, part = map(label, (key, person, part))
        self._part(key, part)
        return tuple(self._permissions.get((key, person, part), ()))

    def access(self, key, person, part, *, granted, reason, by=None, token=None) -> Admission:
        """Record a resolved trial or a ruling. A carried token need only work once."""
        key, person, part, reason = map(label, (key, person, part, reason))
        c = self._session
        self._part(key, part)
        c.people.person(person)
        if type(granted) is not bool:
            raise ValueError("record whether access was granted")
        if by is not None:
            by = label(by)
            c.people._active(by)
        if token is not None:
            token = label(token)
            item = c.markets.ware(token)
            if c.people.owner(item.holder) != person or item.place != self.place(key):
                raise ValueError("bring the token to this source")
            c.markets._held(token, item.holder)
        decision = Admission(c.now, granted, by, reason, token)
        self._permissions.setdefault((key, person, part), []).append(decision)
        self._log("access", key, person, part, granted, reason, by, token)
        return decision

    def admitted(self, key, person, part) -> bool:
        rulings = self.decisions(key, person, part)
        return bool(rulings and rulings[-1].granted)

    def study(self, key, body, part, *, sense, observation, meaning=None) -> Glimpse:
        """One exposure. The account contains only the observation, never a secret profile."""
        key, body, part, sense, observation = map(label, (key, body, part, sense, observation))
        if meaning is not None:
            meaning = label(meaning)
        c, s = self._session, self.get(key)
        person, place = c.people.owner(body), self.place(key)
        if not self.admitted(key, person, part):
            raise ValueError("establish how this person gained access to this part")
        if self.loss(key, part) or self.remaining(key) == 0:
            raise ValueError("this source no longer supplies that impression")
        c.harvest._present(body, place)
        if sense not in c.people.body(body).senses or not c.people.mind(person).can_sense(body):
            raise ValueError("the current body cannot perceive the lesson in that way")
        if s.ware:
            c.markets._held(s.ware, c.markets.ware(s.ware).holder)
        if s.instructor:
            c.harvest._present(s.instructor, place)
        if s.agreement:
            parties = c.social.proposal(s.agreement).participants
            if (person not in parties or not c.social.agreed(s.agreement)
                    or s.instructor and c.people.owner(s.instructor) not in parties):
                raise ValueError("the parties have not accepted these terms")
        sample = Glimpse(c.now, place, body, part, sense, observation, meaning)
        self._samples.setdefault((key, person), []).append(sample)
        if s.uses is not None:
            self._remaining[key] -= 1
        c._receive(person, key, sense, observation)
        self._log("study", key, body, part, sense, observation, meaning)
        return sample

    def glimpses(self, key, person) -> tuple[Glimpse, ...]:
        self.get(key)
        return tuple(self._samples.get((label(key), label(person)), ()))

    def reflect(self, key, person, index, *, reason, meaning) -> Gloss:
        """Reinterpret a prior impression or withdraw a reading. No fresh exposure."""
        key, person, reason = map(label, (key, person, reason))
        self._session.people._active(person)
        if _count(index, zero=True) >= len(self.glimpses(key, person)):
            raise ValueError("use a particular impression acquired by this person")
        if meaning is not None:
            meaning = label(meaning)
        entry = Gloss(self._session.now, index, reason, meaning)
        self._glosses.setdefault((key, person), []).append(entry)
        self._log("reflect", key, person, index, reason, meaning)
        return entry

    def glosses(self, key, person) -> tuple[Gloss, ...]:
        self.get(key)
        return tuple(self._glosses.get((label(key), label(person)), ()))

    def understood(self, key, person) -> frozenset[str]:
        latest = {g.glimpse: g.meaning for g in self.glosses(key, person)}
        return frozenset(g.part for i, g in enumerate(self.glimpses(key, person))
                         if latest.get(i, g.meaning))

    def reconstruct(self, discovery, *, sources, gap, solution, limit, claim) -> Reconstruction:
        """Attach provenance to a tested or untested proposal in the discovery book."""
        discovery, gap, solution, limit, claim = map(label, (discovery, gap, solution, limit, claim))
        c = self._session
        person = c.discoveries.get(discovery).discovery.originator
        c.people._active(person)
        links = []
        for pair in sources:
            if not isinstance(pair, (tuple, list)) or len(pair) != 2:
                raise ValueError("cite each source and part")
            key, part = map(label, pair)
            if part not in self.understood(key, person):
                raise ValueError("the originator needs a reading of the cited part")
            links.append((key, part))
        if not links or len(set(links)) != len(links) or discovery in self._versions:
            raise ValueError("provide distinct sources for one new reconstruction")
        item = Reconstruction(c.now, person, tuple(links), gap, solution, limit, claim)
        self._versions[discovery] = item
        self._log("reconstruct", discovery, item.sources, gap, solution, limit, claim)
        return item

    def version(self, discovery) -> Reconstruction:
        return self._versions[label(discovery)]

    def tests(self, discovery):
        self.version(discovery)
        return self._session.discoveries.trials(label(discovery))

    def _replay(self, event):
        match event:
            case ["preserve", k, dict() as source, site, ware, teacher, agreement, uses]:
                self.preserve(k, Legacy(**source), place=site, ware=ware, instructor=teacher,
                              agreement=agreement, uses=uses)
            case ["access", k, who, part, granted, reason, by, token]:
                self.access(k, who, part, granted=granted, reason=reason, by=by, token=token)
            case ["study", k, body, part, sense, note, meaning]:
                self.study(k, body, part, sense=sense, observation=note, meaning=meaning)
            case ["reflect", k, person, index, reason, meaning]:
                self.reflect(k, person, index, reason=reason, meaning=meaning)
            case ["lose", k, part, reason]:
                self.lose(k, part, reason=reason)
            case ["reconstruct", k, sources, gap, solution, limit, claim]:
                self.reconstruct(k, sources=sources, gap=gap, solution=solution, limit=limit,
                                 claim=claim)
            case _:
                raise ValueError("unknown legacy event")
