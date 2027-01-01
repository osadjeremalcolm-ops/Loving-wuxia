"""XI.1, XI.10 and XI.14. Voluntary associations use the institution's real roll.

Preparing a charter creates no institution. Two people still have to meet and
agree. Political records are private and are rebuilt by the actions that made
them, including a refused invitation and a voluntary departure.
"""

from dataclasses import asdict, dataclass
from fractions import Fraction

from .geography import label
from .group_aims import Aims
from .group_council import Council
from .group_union import Unions
from .harvest import _count
from .institutions import Institution


@dataclass(frozen=True, slots=True)
class Prospect:
    profile: Institution
    kind: str
    origin: str
    capacity: int | None


@dataclass(frozen=True, slots=True)
class Invitation:
    key: str
    group: str
    speaker: str
    listener: str
    body: str
    terms: str
    mandate: tuple


@dataclass(frozen=True, slots=True)
class Change:
    when: Fraction
    action: str
    actor: str
    other: str
    reason: str
    proposal: str


class Groups:
    """Keeper queries. Rank, lineage and shared knowledge have their own owners."""

    powers = ("appoint", "reform", "dismiss")

    def __init__(self, c):
        self._session = c
        self._specs = {}
        self._limits = {}
        self._history = {}
        self._formed = set()
        self._offers = {}
        self._latest = {}
        self._answered = set()
        self.council = Council(c)
        self.aims = Aims(c)
        self.unions = Unions(c)

    def prepare(self, key, profile, *, kind="circle", origin="", capacity=None):
        """Describe what the founders could establish, with no implicit signatories."""
        c = self._session
        key, kind = label(key), label(kind)
        if key in self._specs or key in c.institutions._history:
            raise ValueError("choose an unused group key")
        if type(profile) is not Institution:
            raise TypeError("give the group a charter")
        c.institutions._profile(profile)
        if capacity is not None and _count(capacity) < 2:
            raise ValueError("leave room for both founders")
        if kind in ("faction", "splinter"):
            origin = label(origin)
            if origin not in self._specs and (kind != "faction" or origin not in c.institutions._history):
                raise ValueError("identify the parent school or its proposed charter")
            if origin in self._specs and self.spec(origin).kind == "faction":
                raise ValueError("name the parent institution rather than a faction")
        elif kind not in ("circle", "society") or origin != "":
            raise ValueError("choose a circle, society, internal faction or splinter")
        spec = Prospect(profile, kind, origin, capacity)
        self._specs[key] = spec
        self._limits[key] = capacity
        self._history[key] = []
        c._journal.append(["groups", "prepare", key, asdict(spec)])
        return spec

    def spec(self, key):
        return self._specs[label(key)]

    def capacity(self, key):
        return self._limits[label(key)]

    def seat(self, key):
        key = label(key)
        if key in self._formed:
            return self._session.institutions.get(key).seat
        return self.spec(key).profile.seat

    def active(self, key):
        key = label(key)
        if key not in self._formed or not self._session.institutions.active(key):
            return False
        spec = self.spec(key)
        return spec.kind != "faction" or self._session.institutions.active(spec.origin)

    def children(self, key):
        return tuple(k for k, s in self._specs.items()
                     if s.kind == "faction" and s.origin == key and self.active(k))

    def history(self, key):
        return tuple(self._history[label(key)])

    def _record(self, key, action, actor, reason, *, other="", proposal=""):
        self._history[key].append(Change(self._session.now, action, actor, other, reason, proposal))

    def _roll(self, key):
        c = self._session
        if key not in c.institutions._history or not c.institutions.active(key):
            return frozenset()
        return frozenset(p for p in c.institutions.members(key)
                         if c.people.experience(p).state == "active")

    def members(self, key):
        if not self.active(key):
            return frozenset()
        spec = self.spec(key)
        current = self._roll(key)
        return current & self._roll(spec.origin) if spec.kind == "faction" else current

    def leader(self, key):
        if not self.active(key):
            return None
        officers = self._session.institutions.members(key, "leader") & self.members(key)
        return next(iter(officers)) if len(officers) == 1 else None

    def affiliations(self, person):
        person = self._session.social._person(person)
        return tuple(k for k in self._specs if person in self.members(k))

    def _can_enter(self, key, person):
        c = self._session
        spec = self.spec(key)
        if c.people.experience(person).state != "active":
            return "A new member must be able to choose."
        if spec.kind == "faction" and person not in self._roll(spec.origin):
            return "Only members of the parent institution can join this faction."
        if key not in self._formed:
            if key in c.institutions._history:
                return "Another charter already uses this name."
            return ""
        if not self.active(key):
            return "The association has closed."
        if person in c.institutions.members(key):
            return "This person already has a place."
        if c.admissions.managed(key, "member"):
            return "Use the published admission process."
        if self.capacity(key) is not None and c.organisations.report(key).direct >= self.capacity(key):
            return "All supported places are taken."
        return ""

    def _can_leave(self, key, person):
        if person not in self.members(key):
            return "Only a current member can resign."
        if any(person in self.members(k) for k in self.children(key)):
            return "Resolve this person's faction commitments first."
        roles = self._session.institutions.roles(key, person)
        if any(r.role not in ("member", "founder", "leader") or r.duties
               or (r.role != "leader" and r.powers)
               or (r.role == "leader" and r.powers != self.powers) for r in roles):
            return "Resolve separate appointments and duties before resigning."
        return ""

    def _leave(self, key, person, reason):
        c = self._session
        if issue := self._can_leave(key, person):
            raise ValueError(issue)
        for role in c.institutions.roles(key, person):
            c.institutions.leave(key, person, role.role, by=person, reason=reason)
        self._record(key, "leave", person, reason)

    def _admit(self, key, person, agreement, reason):
        c = self._session
        if issue := self._can_enter(key, person):
            raise ValueError(issue)
        leader = self.leader(key)
        c.institutions.grant(key, person, "member", by=leader, reason=reason,
                             agreement=agreement)
        self._record(key, "join", person, reason, other=leader, proposal=agreement)

    def _mandate(self, key, sender, recipient):
        """An intervening leadership change invalidates even a returning leader's old offer."""
        c, spec = self._session, self.spec(key)

        def posts(org, person):
            if org not in c.institutions._history:
                return ()
            return tuple(i for i, r in enumerate(c.institutions.roll(org))
                         if r.person == person and r.until is None)

        mandate = (len(c.institutions.history(key)), posts(key, sender)) if key in self._formed else ()
        if spec.kind == "faction" or (spec.kind == "splinter" and not mandate):
            mandate += (posts(spec.origin, sender), posts(spec.origin, recipient))
        return mandate

    def _eligible(self, key, sender, recipient):
        c, spec = self._session, self.spec(key)
        if issue := self._can_enter(key, recipient):
            return issue
        if key in self._formed:
            if self.leader(key) != sender or not c.institutions.has(key, sender, "appoint"):
                return "Only the current authorised leader can offer a place."
            return ""
        if issue := self._can_enter(key, sender):
            return issue
        if spec.kind == "splinter":
            if self.seat(spec.origin) != self.seat(key):
                return "Sign the resignations at the parent group's seat."
            for person in (sender, recipient):
                if issue := self._can_leave(spec.origin, person):
                    return issue
            if not (self.members(spec.origin) - {sender, recipient}):
                return "A split requires a surviving parent group."
        return ""

    def invitation(self, key):
        return self._offers[label(key)]

    def latest(self, key, sender, recipient):
        return self._latest.get((key, sender, recipient))

    def _invite(self, event, key, body, guest, terms):
        c = self._session
        sender, recipient = c.people.owner(body), c.people.owner(guest)
        invite = Invitation(event, key, sender, recipient, body, terms,
                            self._mandate(key, sender, recipient))
        self._offers[event] = invite
        self._latest[key, sender, recipient] = invite
        self._record(key, "invite", sender, terms, other=recipient, proposal=event)

    def _accept(self, invite, reason, leave):
        c = self._session
        key, founder, who = invite.group, invite.speaker, invite.listener
        spec = self.spec(key)
        if leave:
            self._leave(leave, who, reason)
        if key not in self._formed:
            if spec.kind == "splinter":
                for person in (founder, who):
                    self._leave(spec.origin, person, reason)
            c.institutions.found(key, spec.profile, founder=founder, reason=reason)
            self._formed.add(key)
            c.institutions._seat_leader(key, founder, by=founder, reason=reason)
            self._record(key, "found", founder, reason, other=who, proposal=invite.key)
            if spec.kind == "splinter":
                c.institutions.revise(key, spec.profile, by=founder, action="schism",
                                      reason=reason, related=spec.origin,
                                      effects=(f"{founder} and {who} resigned from {spec.origin}.",))
        self._admit(key, who, invite.key, reason)

    def _replay(self, details):
        match details:
            case ["prepare", key, dict() as spec]:
                self.prepare(key, **{**spec, "profile": Institution(**spec["profile"])})
            case _:
                raise ValueError("unknown group preparation")
        if self._session._journal[-1][1:] != details:
            raise ValueError("the proposed charter changed")
