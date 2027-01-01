"""XI.1–4, XI.6 and XI.11–14. Public claims, actual powers and changing rolls."""

from dataclasses import asdict, dataclass, replace
from fractions import Fraction

from .geography import label
from .identity import _Record
from .training import _distinct

STANDINGS = ("Mortal Sect", "Minor Sect", "Major Sect", "Great Sect", "Peak Sect",
             "Ancient Sect", "Sacred Sect", "Saint Sect", "Immortal Sect", "Transcendent Sect")


@dataclass(frozen=True, slots=True)
class Institution(_Record):
    name: str
    form: str
    seat: str
    purpose: str
    support: str
    dependants: str
    custom: str
    teaching: str = ""
    constraints: str = ""
    origins: str = ""
    community: str = ""


@dataclass(frozen=True, slots=True)
class Charter:
    when: Fraction
    profile: Institution
    action: str
    by: str
    reason: str
    effects: tuple[str, ...]
    related: str | None


@dataclass(frozen=True, slots=True)
class Role:
    since: Fraction
    person: str
    role: str
    by: str
    reason: str
    powers: tuple[str, ...]
    duties: tuple[str, ...]
    agreement: str | None
    until: Fraction | None = None
    ended_by: str = ""
    cause: str = ""
    surviving: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class AssessmentOfStanding:
    when: Fraction
    local: Fraction
    seat: str
    standing: str
    evaluator: str
    field: str
    evidence: tuple[str, ...]
    kind: str
    effects: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class Decision:
    when: Fraction
    institution: str
    by: str
    power: str
    question: str
    procedure: str
    result: str
    reason: str
    evidence: tuple[str, ...]
    private: str
    implementation: str
    carried_out: Fraction | None = None
    by_whom: str = ""
    outcome: str = ""


class Institutions:
    """The keeper records an actual appointment or judgement after resolving the encounter."""

    def __init__(self, session):
        self._session = session
        self._history: dict[str, list[Charter]] = {}
        self._rolls: dict[str, list[Role]] = {}
        self._opinions: dict[str, list[AssessmentOfStanding]] = {}
        self._decisions: dict[str, Decision] = {}

    def _log(self, *event):
        self._session._journal.append(["institution", *event])

    def _profile(self, profile):
        if not isinstance(profile, Institution):
            raise TypeError("supply an Institution")
        c = self._session
        c.interiors._require(c.atlas.place(profile.seat).world)
        if profile.community:
            c.people.community(profile.community)

    def found(self, key: str, profile: Institution, *, founder: str, reason: str,
              powers=()) -> Charter:
        key, founder, reason = map(label, (key, founder, reason))
        if key in self._history:
            raise ValueError("use a fresh institution key")
        self._profile(profile)
        self._session.people._active(founder)
        powers = _distinct(powers)
        now = self._session.now
        entry = Charter(now, profile, "found", founder, reason, (), None)
        self._history[key] = [entry]
        self._rolls[key] = [Role(now, founder, "founder", founder, reason, powers, (), None)]
        self._opinions[key] = []
        self._log("found", key, asdict(profile), founder, reason, powers)
        return entry

    def get(self, key: str) -> Institution:
        return self._history[label(key)][-1].profile

    def history(self, key: str) -> tuple[Charter, ...]:
        return tuple(self._history[label(key)])

    def active(self, key: str) -> bool:
        return self._history[label(key)][-1].action != "dissolve"

    def roll(self, key: str) -> tuple[Role, ...]:
        """Historical posts include leavers and the names of the dead."""
        return tuple(self._rolls[label(key)])

    def roles(self, key: str, person: str) -> tuple[Role, ...]:
        """Unrevoked roles. Acting still requires an active holder."""
        person = label(person)
        self._session.people.person(person)
        return tuple(r for r in self.roll(key) if r.person == person and r.until is None)

    def members(self, key: str, role=None) -> frozenset[str]:
        if role is not None:
            role = label(role)
        return frozenset(r.person for r in self.roll(key)
                         if r.until is None and (role is None or r.role == role)
                         and self._session.people.experience(r.person).state != "ended")

    def has(self, key: str, person: str, power: str) -> bool:
        key, person, power = map(label, (key, person, power))
        groups = self._session.groups
        if key in groups._formed and groups.spec(key).kind == "faction":
            # A post inside a school depends on still belonging to the school.
            if person not in groups.members(key):
                return False
        return (self.active(key) and self._session.people.experience(person).state == "active"
                and any(power in r.powers for r in self.roles(key, person)))

    def require(self, key: str, person: str, power: str) -> None:
        if not self.has(key, person, power):
            raise ValueError("no current authority for this act")

    def _grant(self, key: str, person: str, role: str, *, by: str, reason: str,
               powers=(), duties=(), agreement=None, commit=True) -> Role:
        """An appointment can be part of one admission event with its own replay."""
        key, person, role, by, reason = map(label, (key, person, role, by, reason))
        self.require(key, by, "appoint")
        c = self._session
        c.people._active(person)
        if any(r.role == role for r in self.roles(key, person)):
            raise ValueError("this person already occupies this role")
        if agreement is not None:
            agreement = label(agreement)
            if person not in c.social.proposal(agreement).participants or not c.social.agreed(agreement):
                raise ValueError("the agreement must include the new holder and have assent")
        entry = Role(c.now, person, role, by, reason, _distinct(powers), _distinct(duties), agreement)
        if commit:
            self._rolls[key].append(entry)
        return entry

    def grant(self, key: str, person: str, role: str, *, by: str, reason: str,
              powers=(), duties=(), agreement=None) -> Role:
        if self._session.admissions.managed(label(key), label(role)):
            raise ValueError("use the published opening for this role")
        entry = self._grant(key, person, role, by=by, reason=reason, powers=powers,
                            duties=duties, agreement=agreement)
        self._log("grant", label(key), entry.person, entry.role, entry.by, entry.reason,
                  entry.powers, entry.duties, entry.agreement)
        return entry

    def _seat_leader(self, key, person, *, by, reason):
        """The founding agreement or council result owns this change and its replay.

        Authority comes from that mandate even when the previous leader died.
        Preserve ordinary memberships, unrelated appointments and their duties.
        """
        key, person, by, reason = map(label, (key, person, by, reason))
        c = self._session
        c.people._active(person)
        c.people._active(by)
        if (not self.active(key) or person not in self.members(key) or by not in self.members(key)
                or c.admissions.managed(key, "leader")):
            raise ValueError("the council cannot fill this office")
        roll = self._rolls[key]
        old = [(i, r) for i, r in enumerate(roll) if r.role == "leader" and r.until is None]
        if len(old) > 1:
            raise ValueError("resolve incompatible claims to the office first")
        if old and old[0][1].person == person:
            return old[0][1]
        entry = Role(c.now, person, "leader", by, reason, _distinct(c.groups.powers), (), None)
        if old:
            index, post = old[0]
            roll[index] = replace(post, until=c.now, ended_by=by, cause=reason)
            c.organisations._departure(key, post.person)
        roll.append(entry)
        return entry

    def leave(self, key: str, person: str, role: str, *, by: str, reason: str, surviving=()) -> Role:
        """Resignation or removal of a specific post. Vows and learned arts have their own owners."""
        key, person, role, by, reason = map(label, (key, person, role, by, reason))
        if by != person:
            self.require(key, by, "dismiss")
        else:
            self._session.people._active(person)
        history = self._rolls[key]
        for i, old in enumerate(history):
            if old.person == person and old.role == role and old.until is None:
                entry = replace(old, until=self._session.now, ended_by=by, cause=reason,
                                surviving=_distinct(surviving))
                history[i] = entry
                self._session.organisations._departure(key, person)
                self._log("leave", key, person, role, by, reason, entry.surviving)
                return entry
        raise ValueError("no current role to end")

    def revise(self, key: str, profile: Institution, *, by: str, action: str, reason: str,
               effects, related=None) -> Charter:
        """Record a change after actual transfers. Never copy a person or holding to a branch."""
        key, by, action, reason = map(label, (key, by, action, reason))
        self.require(key, by, "reform")
        self._profile(profile)
        effects = _distinct(effects)
        if action not in ("reform", "union", "schism", "disperse", "dissolve") or not effects:
            raise ValueError("identify the change and its consequences")
        if related is not None:
            related = label(related)
            if related == key or not self.active(related):
                raise ValueError("name a distinct surviving institution")
        if action in ("schism", "union") and related is None:
            raise ValueError("identify the actual other institution")
        now = self._session.now
        entry = Charter(now, profile, action, by, reason, effects, related)
        if action == "dissolve":
            self._rolls[key] = [r if r.until is not None else
                                replace(r, until=now, ended_by=by, cause=reason)
                                for r in self._rolls[key]]
        self._history[key].append(entry)
        self._log("revise", key, asdict(profile), by, action, reason, effects, related)
        return entry

    def assess(self, key: str, standing: str, *, evaluator: str, field: str, evidence,
               kind="assessment", effects=()) -> AssessmentOfStanding:
        """Preserve how each evaluator reached a claim, even when it is wrong."""
        key, standing, evaluator, field, kind = map(label, (key, standing, evaluator, field, kind))
        evidence, effects = _distinct(evidence), _distinct(effects)
        if standing not in STANDINGS or not evidence:
            raise ValueError("name a standing from section 19 and its grounds")
        place = self.get(key).seat
        c = self._session
        entry = AssessmentOfStanding(c.now, c.reading(c.atlas.place(place).world), place,
                                     standing, evaluator, field, evidence, kind, effects)
        self._opinions[key].append(entry)
        self._log("assess", key, standing, evaluator, field, evidence, kind, effects)
        return entry

    def standings(self, key: str) -> tuple[AssessmentOfStanding, ...]:
        return tuple(self._opinions[label(key)])

    def decide(self, name: str, key: str, *, by: str, power: str, question: str,
               procedure: str, result: str, reason: str, evidence=(), private="",
               implementation="") -> Decision:
        """An authorised decision can await a different hand before anything changes."""
        name, key, by, power, question, procedure, result, reason = map(
            label, (name, key, by, power, question, procedure, result, reason))
        self.require(key, by, power)
        if name in self._decisions:
            raise ValueError("decision already recorded")
        private = label(private) if private != "" else ""
        implementation = label(implementation) if implementation != "" else ""
        item = Decision(self._session.now, key, by, power, question, procedure, result,
                        reason, _distinct(evidence), private, implementation)
        self._decisions[name] = item
        self._log("decide", name, key, by, power, question, procedure, result, reason,
                  item.evidence, private, implementation)
        return item

    def decision(self, name: str) -> Decision:
        return self._decisions[label(name)]

    def implement(self, name: str, *, by: str, outcome: str) -> Decision:
        name, by, outcome = map(label, (name, by, outcome))
        old = self.decision(name)
        if not old.implementation or old.carried_out is not None:
            raise ValueError("no outstanding instruction")
        self.require(old.institution, by, old.implementation)
        entry = replace(old, carried_out=self._session.now, by_whom=by, outcome=outcome)
        self._decisions[name] = entry
        self._log("implement", name, by, outcome)
        return entry

    def _replay(self, event):
        match event:
            case ["found", key, dict() as profile, founder, reason, powers]:
                self.found(key, Institution(**profile), founder=founder, reason=reason, powers=powers)
            case ["grant", key, who, role, by, why, powers, duties, agreement]:
                self.grant(key, who, role, by=by, reason=why, powers=powers,
                           duties=duties, agreement=agreement)
            case ["leave", key, who, role, by, why, surviving]:
                self.leave(key, who, role, by=by, reason=why, surviving=surviving)
            case ["revise", key, dict() as profile, by, action, why, effects, related]:
                self.revise(key, Institution(**profile), by=by, action=action, reason=why,
                            effects=effects, related=related)
            case ["assess", key, standing, evaluator, field, evidence, kind, effects]:
                self.assess(key, standing, evaluator=evaluator, field=field, evidence=evidence,
                            kind=kind, effects=effects)
            case ["decide", name, key, by, power, question, procedure, result, reason, evidence,
                  private, implementation]:
                self.decide(name, key, by=by, power=power, question=question, procedure=procedure,
                            result=result, reason=reason, evidence=evidence, private=private,
                            implementation=implementation)
            case ["implement", name, by, outcome]:
                self.implement(name, by=by, outcome=outcome)
            case _:
                raise ValueError("invalid institution event")
