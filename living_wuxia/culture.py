"""Local conventions, household obligations, names and rites.

A community is an existing People record. Its members need not share all its
beliefs, and a visitor can hold a key or carry out a duty.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from fractions import Fraction
from typing import TYPE_CHECKING

from .geography import _labels, label

if TYPE_CHECKING:
    from .chronicle import Chronicle


@dataclass(frozen=True, slots=True)
class Custom:
    community: str
    kind: str
    description: str
    holder: str | None = None
    materials: tuple[str, ...] = ()

    def __post_init__(self):
        for field in ("community", "kind", "description"):
            object.__setattr__(self, field, label(getattr(self, field)))
        if self.holder is not None:
            object.__setattr__(self, "holder", label(self.holder))
        object.__setattr__(self, "materials", tuple(dict.fromkeys(_labels(self.materials))))


@dataclass(frozen=True, slots=True)
class Tradition:
    when: Fraction
    custom: Custom
    source: str


@dataclass(frozen=True, slots=True)
class Duty:
    when: Fraction
    person: str
    active: bool
    reason: str


@dataclass(frozen=True, slots=True)
class Address:
    when: Fraction
    name: str
    source: str
    permitted: bool | None


@dataclass(frozen=True, slots=True)
class Rite:
    when: Fraction
    tradition: Tradition
    place: str
    participants: tuple[str, ...]
    supplied: tuple[str, ...]
    intention: str
    observed: str

    @property
    def missing(self) -> tuple[str, ...]:
        return tuple(x for x in self.tradition.custom.materials if x not in self.supplied)


class Culture:
    def __init__(self, session: Chronicle):
        self._session = session
        self._traditions: dict[str, list[Tradition]] = {}
        self._roles: dict[tuple[str, str], list[Duty]] = {}
        self._names: dict[tuple[str, str, str], list[Address]] = {}
        self._rites: dict[str, Rite] = {}

    def _log(self, *event):
        self._session._journal.append(["culture", *event])

    def _inherit(self, original: str, new: str) -> None:
        """A new person remembers the names and contexts without the original's leave."""
        self._names.update({
            (new, person, context): [Address(a.when, a.name, a.source, None) for a in entries]
            for (observer, person, context), entries in self._names.items() if observer == original
        })

    def _person(self, key):
        key = label(key)
        self._session.people.person(key)
        return key

    def record(self, key: str, custom: Custom, *, source: str) -> None:
        """A new version keeps its community and retains the earlier context."""
        key, source = label(key), label(source)
        if not isinstance(custom, Custom):
            raise TypeError("expected a Custom")
        self._session.people.community(custom.community)
        if custom.holder is not None:
            self._person(custom.holder)
        if key in self._traditions and self.tradition(key).custom.community != custom.community:
            raise ValueError("use a separate key for another community's tradition")
        self._traditions.setdefault(key, []).append(Tradition(self._session.now, custom, source))
        self._log("record", key, asdict(custom), source)

    def tradition(self, key: str) -> Tradition:
        return self._traditions[key][-1]

    def history(self, key: str) -> tuple[Tradition, ...]:
        return tuple(self._traditions[key])

    def learn(self, observer: str, key: str, source: str, statement: str) -> None:
        """Keep local knowledge, incomplete teaching and hearsay distinct from GM notes."""
        self.tradition(key)
        observer = self._person(observer)
        self._session.people._active(observer)
        self._session.tell(observer, f"custom/{key}", source, statement)

    def _role(self, community, role):
        community = label(community)
        self._session.people.community(community)
        return community, label(role)

    def assign(self, community: str, role: str, person: str, *, active: bool, reason: str):
        """Change one circle only. Residence, authority and practical care are distinct."""
        pair = self._role(community, role)
        person, reason = self._person(person), label(reason)
        if type(active) is not bool:
            raise TypeError("active must be boolean")
        entry = Duty(self._session.now, person, active, reason)
        self._roles.setdefault(pair, []).append(entry)
        self._log("role", *pair, person, active, reason)

    def duties(self, community: str, role: str) -> tuple[Duty, ...]:
        return tuple(self._roles.get(self._role(community, role), ()))

    def circle(self, community: str, role: str) -> frozenset[str]:
        current = {d.person: d.active for d in self.duties(community, role)}
        return frozenset(k for k, active in current.items() if active)

    def introduce(self, observer: str, person: str, context: str, name: str, *,
                  source: str, permitted: bool | None = None):
        """Knowing an address and having leave to use it are different facts."""
        observer, person = self._person(observer), self._person(person)
        self._session.people._active(observer)
        context, name, source = map(label, (context, name, source))
        if permitted is not None and type(permitted) is not bool:
            raise TypeError("permission must be boolean or unknown")
        entry = Address(self._session.now, name, source, permitted)
        self._names.setdefault((observer, person, context), []).append(entry)
        self._session._receive(observer, "address", source, name)
        self._log("name", observer, person, context, name, source, permitted)

    def addresses(self, observer: str, person: str, context: str) -> tuple[Address, ...]:
        pair = self._person(observer), self._person(person), label(context)
        return tuple(self._names.get(pair, ()))

    def hold_rite(self, key: str, tradition: str, place: str, *, participants, supplied,
                  intention: str, observed: str) -> Rite:
        """Record one attempt, including an incomplete or interrupted one.

        The keeper determines a participant's reach and whether a supernatural
        event happened. The ritual does not publish the outcome to anyone.
        """
        key, tradition, place = map(label, (key, tradition, place))
        if key in self._rites:
            raise ValueError("rite already recorded")
        custom = self.tradition(tradition)
        self._session.atlas.place(place)
        participants = tuple(dict.fromkeys(self._person(p) for p in _labels(participants)))
        supplied = tuple(dict.fromkeys(_labels(supplied)))
        intention, observed = label(intention), label(observed)
        entry = Rite(self._session.now, custom, place, participants, supplied, intention, observed)
        self._rites[key] = entry
        self._log("rite", key, tradition, place, participants, supplied, intention, observed)
        return entry

    def rite(self, key: str) -> Rite:
        return self._rites[key]

    def _replay(self, event):
        match event:
            case ["record", key, dict() as data, source]:
                self.record(key, Custom(**data), source=source)
            case ["role", community, role, who, active, why]:
                self.assign(community, role, who, active=active, reason=why)
            case ["name", observer, person, context, name, source, permitted]:
                self.introduce(observer, person, context, name, source=source, permitted=permitted)
            case ["rite", key, custom, place, participants, supplies, intention, observed]:
                self.hold_rite(key, custom, place, participants=participants, supplied=supplies,
                               intention=intention, observed=observed)
            case _:
                raise ValueError("unknown culture event")
