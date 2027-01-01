"""A locally witnessed compact. Each member may refuse, withdraw or reconsider."""

from dataclasses import KW_ONLY, dataclass, replace
from fractions import Fraction

from .background_groups import _claims, _rolls, _sense
from .geography import _fields, label
from .harvest import _count


def _present(c, body, place):
    try:
        c.harvest._present(body, place)
        return bool(_sense(c, body))
    except (KeyError, ValueError):
        return False


@dataclass(frozen=True, slots=True)
class Compact:
    """The initiating leader signs. The receiving house keeps its own charter."""

    group: str
    name: str
    action: str
    terms: str
    _: KW_ONLY
    into: str = ""
    capacity: int | None = None

    def __post_init__(self):
        _fields(self, required=("group", "name", "action", "terms"))
        if self.action not in ("union", "expand", "dissolve"):
            raise ValueError("choose a change of charter")
        if self.action == "union":
            object.__setattr__(self, "into", label(self.into))
            if self.into == self.group:
                raise ValueError("choose a different receiving house")
        elif self.into != "":
            raise ValueError("only a union has a receiving house")
        if self.action == "expand":
            _count(self.capacity)
        elif self.capacity is not None:
            raise ValueError("change capacity in a separate compact")

    @property
    def groups(self):
        return (self.group, self.into) if self.into else (self.group,)

    @property
    def effect(self):
        if self.into:
            return f"Admit the members of {self.group} to {self.into} and dissolve {self.group}."
        if self.capacity:
            return f"Increase the membership limit of {self.group} to {self.capacity}."
        return f"Dissolve {self.group} and close its posts."

    @property
    def effects(self):
        return (self.effect,) if self.terms == self.effect else (self.effect, self.terms)

    def validate(self, c, body, place):
        for group in self.groups:
            if c.groups.seat(group) != place:
                raise ValueError("the parties need a common seat")
            if self.into and c.groups.spec(group).kind == "faction":
                raise ValueError("an internal faction cannot merge as a separate house")

    def claims(self, c, body, place):
        return tuple(claim for g in self.groups for claim in _claims(c, g))

    def reserved(self, c, protected):
        return any(protected.intersection(c.groups.members(group)) for group in self.groups)

    def _issue(self, c, place, protected):
        groups, book = c.groups, c.institutions
        if self.reserved(c, protected):
            return "A participant retains their own decision."
        for group in self.groups:
            if not groups.active(group) or groups.seat(group) != place:
                return "The parties no longer share an active seat."
            leader = groups.leader(group)
            if not leader or not book.has(group, leader, "reform"):
                return "Each party needs a leader authorised to amend the charter."
            members = groups.members(group)
            if (c.organisations._groups(group) or
                    any(r.until is None and r.person not in members for r in book.roll(group))):
                return "Every current post needs an active named signatory."
        if self.capacity:
            limit = groups.capacity(self.group)
            if limit is None or self.capacity <= limit:
                return "Choose a larger finite membership limit."
            return ""
        if groups.children(self.group):
            return "Resolve the house's internal factions first."
        for person in sorted(groups.members(self.group)):
            if issue := groups._can_leave(self.group, person):
                return issue
        if self.into:
            if not book.has(self.into, groups.leader(self.into), "appoint"):
                return "The receiving leader cannot appoint new members."
            arrivals = groups.members(self.group) - groups.members(self.into)
            limit = groups.capacity(self.into)
            if limit is not None and len(arrivals) + len(groups.members(self.into)) > limit:
                return "There are too few places for the whole union."
            for person in sorted(arrivals):
                if issue := groups._can_enter(self.into, person):
                    return issue
        return ""

    def blocked(self, c, body, place, protected):
        if not _present(c, body, place):
            return "The leader must be present to sign."
        if (self.group, self.name) in c.groups.unions._items:
            return "These terms have already been posted."
        if issue := self._issue(c, place, protected):
            return issue
        if c.people.owner(body) != c.groups.leader(self.group):
            return "Only the current leader can open a compact."
        return ""

    def apply(self, c, body, place, key, reason):
        if issue := self.blocked(c, body, place, c.background.protected()):
            raise ValueError(issue)
        leader = c.people.owner(body)
        parties = sorted(set().union(*(c.groups.members(g) for g in self.groups)))
        c.social.propose(key, leader, parties, self.terms, consequences=self.effect)
        c.social.answer(key, leader, "accept")
        c.groups.unions._items[self.group, self.name] = Accord(self, key, _rolls(c, self.groups))
        return f"{leader} signed {self.name}. {self.effect} Await the other signatures."


@dataclass(frozen=True, slots=True)
class Accord:
    compact: Compact
    proposal: str
    rolls: tuple
    signatures: int = 1
    sealed: Fraction | None = None


class Unions:
    """Private index rebuilt by replaying the actions that own the signatures."""

    def __init__(self, session):
        self._session = session
        self._items = {}

    def get(self, group, name):
        return self._items[label(group), label(name)]

    def pending(self, group, name):
        """People who have not yet assented, including those who refused."""
        c = self._session
        record = self.get(group, name)
        key = record.proposal
        answers = {r.person: r.decision for r in c.social.answers(key)[:record.signatures]}
        return tuple(p for p in c.social.proposal(key).participants if answers.get(p) != "accept")


@dataclass(frozen=True, slots=True)
class _Step:
    group: str
    name: str

    def __post_init__(self):
        _fields(self, required=("group", "name"))

    def validate(self, c, body, place):
        if c.groups.seat(self.group) != place:
            raise ValueError("use the seat of the compact")

    def claims(self, c, body, place):
        record = c.groups.unions._items.get((self.group, self.name))
        if record is None:
            return (f"group/{self.group}",)
        return record.compact.claims(c, body, place)

    def reserved(self, c, protected):
        record = c.groups.unions._items.get((self.group, self.name))
        return bool(record and record.compact.reserved(c, protected))

    def prompt(self, c, owner):
        record = c.groups.unions._items.get((self.group, self.name))
        if not record or record.sealed is not None:
            return ""
        if owner not in c.social.proposal(record.proposal).participants:
            return ""
        return f"The compact {self.name} is posted for signature at {c.groups.seat(self.group)}."

    def _issue(self, c, body, place, protected):
        if not _present(c, body, place):
            return "The member must witness the terms at the seat."
        record = c.groups.unions._items.get((self.group, self.name))
        if not record or record.sealed is not None:
            return "No such compact awaits signatures."
        if issue := record.compact._issue(c, place, protected):
            return issue
        if (_rolls(c, record.compact.groups) != record.rolls
                or len(c.social.answers(record.proposal)) != record.signatures):
            return "The rolls, charter or answers changed. Draw up fresh terms."
        if c.people.owner(body) not in c.social.proposal(record.proposal).participants:
            return "Only a party to this compact may sign it."
        return ""


@dataclass(frozen=True, slots=True)
class Ratify(_Step):
    """Read or hear the local terms, then make one personal choice."""

    decision: str
    _: KW_ONLY
    terms: str

    def __post_init__(self):
        super(Ratify, self).__post_init__()
        _fields(self, required=("terms", "decision"))
        if self.decision not in ("accept", "decline", "withdraw"):
            raise ValueError("give the member's decision")

    def blocked(self, c, body, place, protected):
        if issue := self._issue(c, body, place, protected):
            return issue
        record = c.groups.unions.get(self.group, self.name)
        if self.terms != record.compact.terms:
            return "The member must witness the exact terms."
        latest = next((r.decision for r in reversed(c.social.answers(record.proposal))
                       if r.person == c.people.owner(body)), None)
        if latest == self.decision or (self.decision == "withdraw" and latest != "accept"):
            return "No change of assent."
        return ""

    def apply(self, c, body, place, key, reason):
        if issue := self.blocked(c, body, place, c.background.protected()):
            raise ValueError(issue)
        record = c.groups.unions.get(self.group, self.name)
        c.people.perceive(body, _sense(c, body), record.proposal, self.name,
                          " ".join(record.compact.effects))
        owner = c.people.owner(body)
        c.social.answer(record.proposal, owner, self.decision)
        signed = replace(record, signatures=record.signatures + 1)
        c.groups.unions._items[self.group, self.name] = signed
        return f"{owner} answered {self.name} with {self.decision}."


@dataclass(frozen=True, slots=True)
class Seal(_Step):
    """The leader enacts the signed compact in a meeting of all its parties."""

    def claims(self, c, body, place):
        claims = super(Seal, self).claims(c, body, place)
        record = c.groups.unions._items.get((self.group, self.name))
        if record is None:
            return claims
        parties = c.social.proposal(record.proposal).participants
        return claims + tuple(f"person/{p}" for p in parties)

    def blocked(self, c, body, place, protected):
        if issue := self._issue(c, body, place, protected):
            return issue
        record = c.groups.unions.get(self.group, self.name)
        if (c.people.owner(body) != c.groups.leader(self.group)
                or not c.social.agreed(record.proposal)):
            return "The leader needs every member's current assent."
        world = c.atlas.place(place).world
        now = c.reading(world)
        for person in c.social.proposal(record.proposal).participants:
            mind = c.people.mind(person)
            if not any(_present(c, part.body, place) for part in mind.bodies):
                return "The signatories need to gather here."
            if any(book.busy(person, world, now, now + 1)
                   for book in (c.calendar, c.forces, c.rosters, c.districts)):
                return "A signatory has another obligation."
        return ""

    def apply(self, c, body, place, key, reason):
        if issue := self.blocked(c, body, place, c.background.protected()):
            raise ValueError(issue)
        groups, book = c.groups, c.institutions
        record = groups.unions.get(self.group, self.name)
        pact = record.compact

        def revise(group, action, related=None):
            by = groups.leader(group)
            book.revise(group, book.get(group), by=by, action=action,
                        reason=reason, effects=pact.effects, related=related)
            groups._record(group, action, by, reason, other=related or "", proposal=record.proposal)

        if pact.capacity:
            revise(self.group, "reform")
            groups._limits[self.group] = pact.capacity
        else:
            if pact.into:
                for person in sorted(groups.members(self.group) - groups.members(pact.into)):
                    groups._admit(pact.into, person, record.proposal, reason)
                revise(pact.into, "union", self.group)
            revise(self.group, "dissolve", pact.into or None)
        groups.unions._items[self.group, self.name] = replace(record, sealed=c.now)
        outcome = f"Sealed {self.name}. {pact.effect}"
        # All signatories witnessed this outcome here. The private ballots,
        # motives and information held by either house remain separate.
        for person in c.social.proposal(record.proposal).participants:
            c.tell(person, record.proposal, self.name, outcome)
        return outcome


ACTIONS = (Compact, Ratify, Seal)
