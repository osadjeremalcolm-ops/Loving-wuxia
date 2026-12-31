"""XIV.1–4, 15–16. Powers attach to offices. Knowledge travels with witnesses."""

from dataclasses import asdict, dataclass, replace
from fractions import Fraction

from .geography import label
from .harvest import _count
from .identity import _Record
from .training import _distinct


@dataclass(frozen=True, slots=True)
class Polity(_Record):
    """Add political relationships to the institution that already keeps the rolls."""
    recognition: str
    reach: str
    weakness: str
    succession: str


@dataclass(frozen=True, slots=True)
class Reign:
    when: Fraction
    holder: str | None
    by: str
    reason: str


@dataclass(frozen=True, slots=True)
class Procedure:
    when: Fraction
    seals: tuple[str, ...]
    threshold: int
    by: str
    reason: str


@dataclass(frozen=True, slots=True)
class Vote:
    when: Fraction
    seal: str
    choice: str
    by: str
    reason: str


@dataclass(frozen=True, slots=True)
class Motion:
    when: Fraction
    polity: str
    scope: str
    text: str
    by: str
    fallback: str
    procedure: Procedure
    votes: tuple[Vote, ...] = ()
    closed: Fraction | None = None
    chair: str = ""
    finding: str = ""

    @property
    def assents(self) -> frozenset[str]:
        latest = {v.seal: v.choice for v in self.votes}
        return frozenset(key for key, answer in latest.items() if answer == "yes")

    @property
    def needed(self) -> int:
        return max(0, self.procedure.threshold - len(self.assents))

    @property
    def passed(self) -> bool:
        return self.closed is not None and self.needed == 0


@dataclass(frozen=True, slots=True)
class Participation:
    when: Fraction
    person: str
    stance: str
    interest: str
    action: str


@dataclass(frozen=True, slots=True)
class Movement:
    polity: str
    burden: str
    history: tuple[Participation, ...] = ()

    @property
    def participants(self) -> frozenset[str]:
        latest = {p.person: p.stance for p in self.history}
        return frozenset(person for person, stance in latest.items() if stance == "join")


@dataclass(frozen=True, slots=True)
class Act:
    when: Fraction
    by: str
    basis: str
    status: str


@dataclass(frozen=True, slots=True)
class RoyalWarrant:
    """The letter owns the exact text, authorship, custody and list of readers."""
    polity: str
    edition: str
    reign: int
    decisions: tuple[Act, ...] = ()
    reliance: tuple[Act, ...] = ()
    begun: Act | None = None


class Courts:
    """The keeper resolves who has persuaded whom and what the evidence proves."""

    def __init__(self, session):
        self._session = session
        self._polities: dict[str, Polity] = {}
        self._reigns: dict[str, list[Reign]] = {}
        self._procedures: dict[tuple[str, str], list[Procedure]] = {}
        self._motions: dict[str, Motion] = {}
        self._movements: dict[str, Movement] = {}
        self._warrants: dict[str, RoyalWarrant] = {}

    def _log(self, *event):
        self._session._journal.append(["court", *event])

    def charter(self, key: str, polity: Polity) -> Polity:
        key = label(key)
        if key in self._polities or not isinstance(polity, Polity):
            raise ValueError("supply a new political charter")
        if not self._session.institutions.active(key):
            raise ValueError("this institution has dissolved")
        self._polities[key] = polity
        self._reigns[key] = []
        self._log("charter", key, asdict(polity))
        return polity

    def get(self, key: str) -> Polity:
        return self._polities[label(key)]

    def reigns(self, key: str) -> tuple[Reign, ...]:
        return tuple(self._reigns[label(key)])

    def recognise(self, key: str, holder: str | None, *, by: str, reason: str) -> Reign:
        """The holder already has the office. Record a vacancy with None."""
        key, by, reason = map(label, (key, by, reason))
        line = self._reigns[key]
        self._session.institutions.require(key, by, "recognise")
        if holder is not None:
            holder = label(holder)
            self._session.institutions.require(key, holder, "crown")
        if line and line[-1].holder == holder:
            raise ValueError("no change of reign")
        current = Reign(self._session.now, holder, by, reason)
        line.append(current)
        self._log("recognise", key, holder, by, reason)
        return current

    def _sovereign(self, key: str, by: str) -> int:
        self._session.institutions.require(key, by, "crown")
        line = self._reigns[key]
        if not line or line[-1].holder != by:
            raise ValueError("the claimant has no recognised reign")
        return len(line)

    def issue(self, polity: str, edition: str) -> RoyalWarrant:
        """Register a fresh personal warrant at issue. Ordinary purchases stand apart."""
        polity, edition = map(label, (polity, edition))
        c = self._session
        paper = c.letters.edition(edition)
        if (edition in self._warrants or paper.issued.when != c.now or
                paper.previous is not None or c.letters.deliveries(edition)):
            raise ValueError("register the original on issue, before anyone acts")
        term = self._sovereign(polity, paper.author)
        item = RoyalWarrant(polity, edition, term)
        self._warrants[edition] = item
        self._log("issue", polity, edition)
        return item

    def warrant(self, edition: str) -> RoyalWarrant:
        return self._warrants[label(edition)]

    def status(self, edition: str) -> str:
        """Private current law for a warrant that lapses at succession unless begun."""
        item = self.warrant(edition)
        if item.begun:
            return "begun"
        if item.decisions and item.decisions[-1].status == "cancel":
            return "cancelled"
        line = self._reigns[item.polity]
        holder = line[-1].holder
        c = self._session
        if (item.reign != len(line) or holder is None or
                c.people.experience(holder).state == "ended" or
                not c.institutions.active(item.polity) or
                not any("crown" in r.powers for r in c.institutions.roles(item.polity, holder))):
            return "suspended"
        return "current"

    def review(self, edition: str, decision: str, *, by: str, reason: str) -> Act:
        edition, decision, by, reason = map(label, (edition, decision, by, reason))
        old = self.warrant(edition)
        term = self._sovereign(old.polity, by)
        if (decision not in ("confirm", "cancel") or self.status(edition) != "suspended"):
            raise ValueError("a suspended warrant needs a confirmation or cancellation")
        act = Act(self._session.now, by, reason, decision)
        self._warrants[edition] = replace(old, reign=term, decisions=old.decisions + (act,))
        self._log("review", edition, decision, by, reason)
        return act

    def rely(self, edition: str, by: str, action: str, *, begin=False) -> Act:
        """Private conduct may create claims even while a public start is barred."""
        edition, by, action = map(label, (edition, by, action))
        item = self.warrant(edition)
        c = self._session
        c.people._active(by)
        if type(begin) is not bool or by not in c.letters.recipients(edition):
            raise ValueError("establish receipt of the warrant first")
        act = Act(c.now, by, action, self.status(edition))
        if begin:
            c.institutions.require(item.polity, by, "begin")
            if act.status != "current":
                raise ValueError("there is no authority to initiate this work")
            new = replace(item, begun=act)
        else:
            new = replace(item, reliance=item.reliance + (act,))
        self._warrants[edition] = new
        self._log("rely", edition, by, action, begin)
        return act

    def procedure(self, polity: str, scope: str, seals, *, by: str, reason: str,
                  threshold: int | None = None) -> Procedure:
        """Record a constitution or its amendment. A pending motion keeps its own rule."""
        polity, scope, by, reason = map(label, (polity, scope, by, reason))
        self.get(polity)
        self._session.institutions.require(polity, by, "procedure")
        seals = _distinct(seals)
        threshold = len(seals) if threshold is None else threshold
        if _count(threshold) > len(seals):
            raise ValueError("more assents required than seats")
        rule = Procedure(self._session.now, seals, threshold, by, reason)
        self._procedures.setdefault((polity, scope), []).append(rule)
        self._log("procedure", polity, scope, seals, by, reason, threshold)
        return rule

    def procedures(self, polity: str, scope: str) -> tuple[Procedure, ...]:
        return tuple(self._procedures[label(polity), label(scope)])

    def move(self, key: str, polity: str, scope: str, text: str, *, by: str,
             fallback: str) -> Motion:
        key, polity, scope, text, by, fallback = map(label, (key, polity, scope, text, by, fallback))
        self._session.institutions.require(polity, by, "table")
        if key in self._motions:
            raise ValueError("use a fresh motion for a change of terms")
        rule = self.procedures(polity, scope)[-1]
        motion = Motion(self._session.now, polity, scope, text, by, fallback, rule)
        self._motions[key] = motion
        self._log("move", key, polity, scope, text, by, fallback)
        return motion

    def motion(self, key: str) -> Motion:
        return self._motions[label(key)]

    def vote(self, key: str, seal: str, choice: str, *, by: str, reason: str) -> Motion:
        key, seal, choice, by, reason = map(label, (key, seal, choice, by, reason))
        old = self.motion(key)
        self._session.institutions.require(old.polity, by, seal)
        if (seal not in old.procedure.seals or choice not in ("yes", "no", "abstain")
                or old.closed is not None):
            raise ValueError("the sitting cannot take this vote")
        if any(v.by == by and v.seal != seal for v in old.votes):
            raise ValueError("one delegate cannot represent two chambers in this sitting")
        ballot = Vote(self._session.now, seal, choice, by, reason)
        new = replace(old, votes=old.votes + (ballot,))
        self._motions[key] = new
        self._log("vote", key, seal, choice, by, reason)
        return new

    def close(self, key: str, *, by: str, reason: str) -> Motion:
        """Only assent counts when the sitting closes. Silence can defeat a measure."""
        key, by, reason = map(label, (key, by, reason))
        old = self.motion(key)
        self._session.institutions.require(old.polity, by, "procedure")
        if old.closed is not None:
            raise ValueError("the sitting has closed")
        new = replace(old, closed=self._session.now, chair=by, finding=reason)
        self._motions[key] = new
        self._log("close", key, by, reason)
        return new

    def organise(self, key: str, polity: str, burden: str) -> Movement:
        key, polity, burden = map(label, (key, polity, burden))
        if key in self._movements:
            raise ValueError("movement already recorded")
        self.get(polity)
        item = Movement(polity, burden)
        self._movements[key] = item
        self._log("organise", key, polity, burden)
        return item

    def movement(self, key: str) -> Movement:
        return self._movements[label(key)]

    def participate(self, key: str, person: str, stance: str, *, interest: str,
                    action: str) -> Movement:
        key, person, stance, interest, action = map(label, (key, person, stance, interest, action))
        self._session.people._active(person)
        old = self.movement(key)
        if (stance not in ("join", "oppose", "withdraw") or
                (stance == "withdraw" and person not in old.participants)):
            raise ValueError("only current participants can withdraw")
        item = Participation(self._session.now, person, stance, interest, action)
        new = replace(old, history=old.history + (item,))
        self._movements[key] = new
        self._log("participate", key, person, stance, interest, action)
        return new

    def _replay(self, event):
        match event:
            case ["charter", key, dict() as fields]:
                self.charter(key, Polity(**fields))
            case ["recognise", key, who, by, reason]:
                self.recognise(key, who, by=by, reason=reason)
            case ["issue", polity, paper]:
                self.issue(polity, paper)
            case ["review", paper, decision, by, reason]:
                self.review(paper, decision, by=by, reason=reason)
            case ["rely", paper, by, action, begin]:
                self.rely(paper, by, action, begin=begin)
            case ["procedure", polity, scope, seals, by, reason, threshold]:
                self.procedure(polity, scope, seals, by=by, reason=reason, threshold=threshold)
            case ["move", key, polity, scope, text, by, fallback]:
                self.move(key, polity, scope, text, by=by, fallback=fallback)
            case ["vote", key, seal, answer, by, reason]:
                self.vote(key, seal, answer, by=by, reason=reason)
            case ["close", key, by, reason]:
                self.close(key, by=by, reason=reason)
            case ["organise", key, polity, burden]:
                self.organise(key, polity, burden)
            case ["participate", key, who, stance, interest, action]:
                self.participate(key, who, stance, interest=interest, action=action)
            case _:
                raise ValueError("unknown court event")
