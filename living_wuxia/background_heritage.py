"""XI.12–13 and XV.6–8. House custody, personal readings and later copies."""

from dataclasses import KW_ONLY, dataclass

from .background_inheritance import Study, _book, _window
from .background_news import _check
from .background_social import _Pair
from .geography import _fields
from .harvest import _count
from .legacies import Excerpt, Legacy


def _authority(house, legacy):
    return f"read/right/{len(house)}/{house}/legacy/{legacy}"


def _part(key, part):
    return f"legacy-part/{len(key)}/{key}/{part}"


def _source(c, legacy, part=None, *, copy=False):
    """A named planned transcription can fail. An arbitrary unknown source cannot be used."""
    if legacy in c.legacies._sources:
        if copy:
            c.legacies.excerpt(legacy)
        if part:
            c.legacies._part(legacy, part)
        return
    for history in c.background._plans.values():
        for action in history[-1].ambition.options:
            if (isinstance(action, PreservePart) and action.copy == legacy
                    and (not part or action.part == part)):
                return
    raise ValueError("name a surviving legacy or a planned transcription of this part")


def _custody(c, house, legacy, part, body, place, protected, *, memory=False):
    who = c.people.owner(body)
    if who in protected:
        raise ValueError("The custodian retains this decision.")
    c.harvest._present(body, place)
    c.legacies._part(legacy, part)
    excerpt = c.legacies._excerpts.get(legacy)
    if excerpt and excerpt.branch != house:
        raise ValueError("The copy was entrusted to another branch.")
    if not c.households.can_act(house, f"legacy/{legacy}", who, place=place):
        raise ValueError("The acting member no longer holds this archive.")
    # The source can be lost or far away when someone writes from memory.
    if memory:
        return
    source = c.legacies.get(legacy)
    if c.legacies.place(legacy) != place:
        raise ValueError("The original is elsewhere.")
    if source.instructor and source.instructor != body:
        raise ValueError("Only the living instructor may offer this lesson.")
    if source.ware:
        c.markets._held(source.ware, body)


@dataclass(frozen=True, slots=True)
class GrantPart(_Pair):
    """Admit a visitor on all named grounds, or revoke an existing permission."""

    house: str
    legacy: str
    part: str
    guest: str
    _: KW_ONLY
    granted: bool = True
    relative: str = ""
    relation: str = ""
    right: str = ""
    skill: str = ""
    expression: str = ""
    token: str = ""

    def __post_init__(self):
        _fields(self, required=("house", "legacy", "part", "guest"))
        for name in ("relative", "relation", "right", "skill", "expression", "token"):
            if getattr(self, name) != "":
                _fields(self, required=(name,))
        if type(self.granted) is not bool:
            raise TypeError("choose whether to grant access")
        if bool(self.relative) != bool(self.relation):
            raise ValueError("specify the person and the precise recognised tie")
        if self.granted != any((self.relative, self.right, self.skill, self.expression, self.token)):
            raise ValueError("give credentials for a grant and omit them for a revocation")

    def validate(self, c, body, place):
        _Pair.validate(self, c, body, place)
        c.people.community(self.house)
        _source(c, self.legacy, self.part)
        if self.relative:
            c.people.person(self.relative)
            if self.relative == c.people.owner(self.guest):
                raise ValueError("give a tie to a different person")

    def reserved(self, c, protected):
        return c.people._owners.get(self.guest) in protected

    def claims(self, c, body, place):
        yield from _Pair.claims(self, c, body, place)
        yield _authority(self.house, self.legacy)
        yield f"read/{_part(self.legacy, self.part)}"
        yield f"read/legacy/{self.legacy}"
        home = f"{len(self.house)}/{self.house}"
        if self.right:
            yield f"read/right/{home}/{self.right}"
        if self.relative:
            yield f"read/kin/{home}/{self.relative}"
            yield f"read/kin/{home}/{c.people.owner(self.guest)}"
        if self.token:
            yield f"read/ware/{self.token}"

    def blocked(self, c, body, place, protected):
        if issue := self._available(c, body, place, protected, talk=False, attending=True):
            return issue
        visitor = c.people.owner(self.guest)
        try:
            _custody(c, self.house, self.legacy, self.part, body, place, protected)
            if c.legacies.admitted(self.legacy, visitor, self.part) == self.granted:
                return "The requested access is already in effect."
            if not self.granted:
                return ""
            if c.legacies.loss(self.legacy, self.part) or c.legacies.remaining(self.legacy) == 0:
                return "No exposure remains for this part."
            if self.relative:
                ties = c.households.kin_history(self.house, visitor, self.relative, self.relation)
                if not ties or not ties[-1].accepted:
                    return "The claimed relationship lacks current recognition."
            if self.right and not c.households.can_act(self.house, self.right, visitor, place=place):
                return "The visitor lacks the required household right."
            if self.skill:
                practice = c.people.practice(visitor, self.skill)
                if not practice.qualified or not set(practice.required_traits).issubset(
                        c.people.body(self.guest).traits):
                    return "The visitor lacks the qualification in this form."
            if self.expression and self.expression not in c.gifts.expressions(self.guest):
                return "This body cannot manifest the required expression."
            if self.token:
                c.markets._held(self.token, self.guest)
        except (KeyError, ValueError):
            return "Check the custodian, archive and visitor's evidence here."
        return ""

    def apply(self, c, body, place, key, reason):
        self._check(c, body, place)
        visitor, owner = c.people.owner(self.guest), c.people.owner(body)
        c.legacies.access(self.legacy, visitor, self.part, granted=self.granted, by=owner,
                          reason=reason, token=self.token or None)
        state = "granted" if self.granted else "revoked"
        return f"{owner} {state} access to {self.part} of {self.legacy} for {visitor}."


@dataclass(frozen=True, slots=True)
class PreservePart:
    """Write a finite site inscription from a particular reading, including a mistaken one."""

    house: str
    legacy: str
    part: str
    copy: str
    minutes: int
    _: KW_ONLY
    uses: int = 1
    branch: str = ""
    glimpse: int | None = None

    def __post_init__(self):
        _fields(self, required=("house", "legacy", "part", "copy"))
        if self.branch != "":
            _fields(self, required=("branch",))
        if self.copy == self.legacy:
            raise ValueError("give the new inscription its own key")
        _count(self.minutes)
        _count(self.uses)
        if self.glimpse is not None:
            _count(self.glimpse, zero=True)

    def validate(self, c, body, place):
        c.people.community(self.house)
        c.people.community(self.branch or self.house)
        _source(c, self.legacy, self.part)

    def claims(self, c, body, place):
        return _authority(self.house, self.legacy), f"legacy/{self.copy}"

    def _reading(self, c, owner):
        samples = c.legacies.glimpses(self.legacy, owner)
        for i in reversed(range(len(samples))):
            if (self.glimpse is not None and i != self.glimpse) or samples[i].part != self.part:
                continue
            glosses = c.legacies.glosses(self.legacy, owner)
            reading = next((g for g in reversed(glosses) if g.glimpse == i), samples[i])
            if reading.meaning:
                return i, reading
            break
        raise ValueError("This reading is absent or has been withdrawn.")

    def blocked(self, c, body, place, protected):
        if self.copy in c.legacies._sources:
            return "The proposed copy already exists."
        owner = c.people.owner(body)
        try:
            _custody(c, self.house, self.legacy, self.part, body, place, protected, memory=True)
            _, reading = self._reading(c, owner)
            since = max(reading.when, c.background._last_present.get(owner, 0))
            for row in reversed(c.households.divisions(self.house)):
                if f"legacy/{self.legacy}" in dict(row.changes):
                    since = max(since, row.when)
                    break
            return _window(c, body, place, protected, self.minutes, since, "inscribe", self.part)
        except (KeyError, ValueError):
            return "The custodian needs a current personal reading and the authority to copy it."

    def apply(self, c, body, place, key, reason):
        self.validate(c, body, place)
        _check(self, c, body, place)
        author, branch = c.people.owner(body), self.branch or self.house
        index, reading = self._reading(c, author)
        record = Excerpt(self.legacy, self.part, author, index, reading.meaning, self.house, branch)
        source = Legacy(f"{self.part} from {self.legacy}", author, reading.meaning, reason, branch,
                        "The custodian rules on access", "A finite inscription", (self.part,))
        _book(c, key, place, self.minutes, f"Inscribe {self.part} from memory", body)
        c.legacies.preserve(self.copy, source, place=place, uses=self.uses)
        c.legacies._excerpts[self.copy] = record
        return f"{author} inscribed a reading of {self.part} for {branch} as {self.copy}."


@dataclass(frozen=True, slots=True)
class ReadCopy:
    """Transmit exactly what the copyist wrote, as evidence awaiting interpretation."""

    legacy: str
    minutes: int

    def __post_init__(self):
        _fields(self, required=("legacy",))
        _count(self.minutes)

    def validate(self, c, body, place):
        _source(c, self.legacy, copy=True)

    def claims(self, c, body, place):
        if self.legacy in c.legacies._excerpts:
            # A denied reader cannot contest the last use. The existing Study
            # action already handles permission, depletion and repeat visits.
            study = self._study(c)
            if claims := study.claims(c, body, place):
                yield from claims
                yield f"read/{_part(self.legacy, study.part)}"

    def _study(self, c):
        copy = c.legacies.excerpt(self.legacy)
        return Study(self.legacy, copy.part, "sight", copy.text, self.minutes)

    def prompt(self, c, owner):
        if self.legacy not in c.legacies._excerpts:
            return ""
        return self._study(c).prompt(c, owner)

    def blocked(self, c, body, place, protected):
        if self.legacy not in c.legacies._excerpts:
            return "The promised copy has yet to be made."
        world = c.atlas.place(place).world
        since = c.background._last_present.get(c.people.owner(body))
        if (since is not None and since >= c.history._segments[world][0][0]
                and c.reading(world) - c.history.reading_at(world, since) < self.minutes):
            return "Allow the full sitting after the previous activity."
        return self._study(c).blocked(c, body, place, protected)

    def apply(self, c, body, place, key, reason):
        _check(self, c, body, place)
        return self._study(c).apply(c, body, place, key, reason)


@dataclass(frozen=True, slots=True)
class LosePart:
    """A present custodian records the loss of a particular physical original."""

    house: str
    legacy: str
    part: str
    cause: str

    def __post_init__(self):
        _fields(self, required=("house", "legacy", "part", "cause"))

    def validate(self, c, body, place):
        c.people.community(self.house)
        _source(c, self.legacy, self.part)

    def claims(self, c, body, place):
        yield _authority(self.house, self.legacy)
        yield _part(self.legacy, self.part)
        if self.legacy in c.legacies._sources:
            ware = c.legacies.get(self.legacy).ware
            if ware:
                yield f"ware/{ware}"

    def blocked(self, c, body, place, protected):
        try:
            _custody(c, self.house, self.legacy, self.part, body, place, protected)
            source = c.legacies.get(self.legacy)
            if (source.instructor or
                    source.ware and c.markets.ware(source.ware).owner != c.people.owner(body)):
                return "An instructor or another person's property is outside this ruling."
            if c.legacies.loss(self.legacy, self.part):
                return "This part has already been lost."
        except (KeyError, ValueError):
            return "The appointed custodian must be here with this source."
        return ""

    def apply(self, c, body, place, key, reason):
        _check(self, c, body, place)
        c.legacies.lose(self.legacy, self.part, reason=self.cause)
        return self.cause


ACTIONS = (GrantPart, PreservePart, ReadCopy, LosePart)
