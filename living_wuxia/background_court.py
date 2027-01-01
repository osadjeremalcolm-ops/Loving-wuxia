"""XIV.4, 15–16. Independent chambers, dissent, succession and personal warrants."""

from dataclasses import KW_ONLY, dataclass

from .background_conflicts import Petition
from .background_news import _check, _latest
from .geography import _fields
from .harvest import _count


class _AtCourt:
    __slots__ = ()

    def validate(self, c, body, place):
        c.courts.get(self.polity)
        if c.institutions.get(self.polity).seat != place:
            raise ValueError("use the current seat of this court")

    def _authority(self, c, body, place, protected, power):
        owner = c.people.owner(body)
        if c.institutions.get(self.polity).seat != place:
            return "The court has moved."
        if owner in protected or not c.institutions.has(self.polity, owner, power):
            return "The person must decide or the office lacks this power."
        return ""


@dataclass(frozen=True, slots=True)
class TableMotion:
    """A named sitting with independently scheduled ballots. Petition still pauses for review."""

    polity: str
    motion: str
    scope: str
    text: str
    fallback: str

    def __post_init__(self):
        _fields(self, required=("polity", "motion", "scope", "text", "fallback"))

    def _petition(self):
        return Petition(self.polity, self.scope, self.text, self.fallback)

    def validate(self, c, body, place):
        self._petition().validate(c, body, place)

    def claims(self, c, body, place):
        return (*self._petition().claims(c, body, place), f"motion/{self.motion}")

    def blocked(self, c, body, place, protected):
        if self.motion in c.courts._motions:
            return "This sitting already has a record."
        return self._petition().blocked(c, body, place, protected)

    def apply(self, c, body, place, key, reason):
        _check(self, c, body, place)
        return self._petition().apply(c, body, place, self.motion, reason)


class _Sitting(_AtCourt):
    __slots__ = ()

    def claims(self, c, body, place):
        return (f"motion/{self.motion}",)

    def _open(self, c):
        row = c.courts._motions.get(self.motion)
        if row and row.closed is None and (row.polity, row.text) == (self.polity, self.text):
            return row
        return None

    def prompt(self, c, owner):
        return self.text if self._open(c) else ""


@dataclass(frozen=True, slots=True)
class Ballot(_Sitting):
    """Vote only on the specified text. Reconsidering a vote preserves its history."""

    polity: str
    motion: str
    seal: str
    choice: str
    text: str

    def __post_init__(self):
        _fields(self, required=("polity", "motion", "seal", "choice", "text"))
        if self.choice not in ("yes", "no", "abstain"):
            raise ValueError("choose an assent, a refusal or an abstention")

    def _last(self, c):
        row = self._open(c)
        if row:
            return next((v for v in reversed(row.votes) if v.seal == self.seal), None)
        return None

    def reserved(self, c, protected):
        last = self._last(c)
        return bool(last and last.by in protected)

    def blocked(self, c, body, place, protected):
        if issue := self._authority(c, body, place, protected, self.seal):
            return issue
        motion = self._open(c)
        if not motion or self.seal not in motion.procedure.seals:
            return "No sitting for this chamber on these terms."
        owner = c.people.owner(body)
        if any(v.by == owner and v.seal != self.seal for v in motion.votes):
            return "One delegate cannot speak for two chambers."
        last = self._last(c)
        if last and (last.by in protected or last.choice == self.choice):
            return "The chamber has already spoken or its delegate retains the decision."
        return ""

    def apply(self, c, body, place, key, reason):
        _check(self, c, body, place)
        c.courts.vote(self.motion, self.seal, self.choice, by=c.people.owner(body), reason=reason)
        return f"{self.seal} voted {self.choice} on {self.motion}."


@dataclass(frozen=True, slots=True)
class CountVotes(_Sitting):
    """Close under the original rule. The chair learns what passed, or the fallback."""

    polity: str
    motion: str
    text: str
    _: KW_ONLY
    wait_for_all: bool = False

    def __post_init__(self):
        _fields(self, required=("polity", "motion", "text"))
        if type(self.wait_for_all) is not bool:
            raise TypeError("state whether every chamber must speak first")

    def claims(self, c, body, place):
        yield f"motion/{self.motion}"
        if row := self._open(c):
            yield f"court/{self.polity}/{row.scope}"

    def blocked(self, c, body, place, protected):
        if issue := self._authority(c, body, place, protected, "procedure"):
            return issue
        motion = self._open(c)
        if not motion:
            return "No open sitting on these terms."
        silent = set(motion.procedure.seals).difference(v.seal for v in motion.votes)
        if silent and self.wait_for_all:
            return "One or more chambers have yet to speak."
        return ""

    def apply(self, c, body, place, key, reason):
        _check(self, c, body, place)
        owner = c.people.owner(body)
        result = c.courts.close(self.motion, by=owner, reason=reason)
        statement = result.text if result.passed else result.fallback
        c.tell(owner, f"ruling/{self.motion}", self.polity, statement)
        return (f"{len(result.assents)} assents. The threshold was {result.procedure.threshold}. "
                f"{statement}")


@dataclass(frozen=True, slots=True)
class TakeSide:
    """Act on a personal grievance or a named report. Only a participant can withdraw."""

    movement: str
    stance: str
    interest: str
    action: str
    _: KW_ONLY
    subject: str = ""
    statement: str = ""

    def __post_init__(self):
        _fields(self, required=("movement", "stance", "interest", "action"))
        if self.stance not in ("join", "oppose", "withdraw"):
            raise ValueError("choose a position on the movement")
        if (self.subject, self.statement) != ("", ""):
            _fields(self, required=("subject", "statement"))

    def validate(self, c, body, place):
        c.courts.movement(self.movement)

    def claims(self, c, body, place):
        return (f"stance/{self.movement}/{c.people.owner(body)}",)

    def prompt(self, c, owner):
        if not self.subject:
            return self.interest
        _, report = _latest(c, owner, self.subject)
        return self.statement if report and report.statement == self.statement else ""

    def blocked(self, c, body, place, protected):
        owner = c.people.owner(body)
        if owner in protected or not self.prompt(c, owner):
            return "The person retains this choice or lacks the report."
        movement = c.courts.movement(self.movement)
        previous = next((p for p in reversed(movement.history) if p.person == owner), None)
        if self.stance == "withdraw" and owner not in movement.participants:
            return "Only a participant can withdraw."
        if previous and previous.stance == self.stance:
            return "This position is already on record."
        return ""

    def apply(self, c, body, place, key, reason):
        _check(self, c, body, place)
        c.courts.participate(self.movement, c.people.owner(body), self.stance,
                             interest=self.interest, action=self.action)
        return self.action


@dataclass(frozen=True, slots=True)
class Recognise(_AtCourt):
    """Acknowledge an existing crown holder or a genuine vacancy, once per transition."""

    polity: str
    holder: str | None
    reigns: int

    def __post_init__(self):
        _fields(self, required=("polity",))
        if self.holder is not None:
            _fields(self, required=("holder",))
        _count(self.reigns, zero=True)

    def validate(self, c, body, place):
        super(Recognise, self).validate(c, body, place)
        if self.holder is not None:
            c.people.person(self.holder)

    def claims(self, c, body, place):
        return (f"crown/{self.polity}",)

    def reserved(self, c, protected):
        line = c.courts.reigns(self.polity)
        return self.holder in protected or bool(line and line[-1].holder in protected)

    def blocked(self, c, body, place, protected):
        if issue := self._authority(c, body, place, protected, "recognise"):
            return issue
        line = c.courts.reigns(self.polity)
        if len(line) != self.reigns or self.reserved(c, protected):
            return "The succession has changed or needs a personal ruling."
        old = line[-1].holder if line else None
        if old == self.holder:
            return "The reign would not change."
        if old and c.people.experience(old).state != "ended" and any(
                "crown" in r.powers for r in c.institutions.roles(self.polity, old)):
            return "The previous holder still has the crown."
        if self.holder and not c.institutions.has(self.polity, self.holder, "crown"):
            return "The proposed successor does not hold the office."
        return ""

    def apply(self, c, body, place, key, reason):
        _check(self, c, body, place)
        c.courts.recognise(self.polity, self.holder, by=c.people.owner(body), reason=reason)
        return f"{self.polity} recognised {self.holder or 'a vacancy'}."


class _Royal(_AtCourt):
    __slots__ = ()

    def claims(self, c, body, place):
        return f"crown/{self.polity}", f"letter/{self.edition}"

    def _issue(self, c, body, place, protected):
        if issue := self._authority(c, body, place, protected, "crown"):
            return issue
        line = c.courts.reigns(self.polity)
        if not line or line[-1].holder != c.people.owner(body):
            return "The speaker has no recognised reign."
        return ""


@dataclass(frozen=True, slots=True)
class WriteWarrant(_Royal):
    polity: str
    edition: str
    subject: str
    statement: str

    def __post_init__(self):
        _fields(self, required=("polity", "edition", "subject", "statement"))

    def blocked(self, c, body, place, protected):
        if issue := self._issue(c, body, place, protected):
            return issue
        if self.edition in c.letters._editions or c.people.owner(body) != body:
            return "Use an original paper held by the writer's primary body."
        try:
            c.letters._meeting(body, place, writer=body)
        except (ValueError, KeyError):
            return "The holder cannot write here."
        return ""

    def apply(self, c, body, place, key, reason):
        _check(self, c, body, place)
        c.letters.write(self.edition, body, self.subject, self.statement, source=self.polity,
                        place=place)
        c.courts.issue(self.polity, self.edition)
        return f"{self.polity} issued {self.edition}. It remains with {body}."


@dataclass(frozen=True, slots=True)
class ShowLetter:
    """The actual carrier shows one edition. Delivering it does not transfer custody."""

    edition: str
    guest: str

    def __post_init__(self):
        _fields(self, required=("edition", "guest"))

    def validate(self, c, body, place):
        if body != c.people.owner(body) or body == c.people.owner(self.guest):
            raise ValueError("use a primary carrier and another reader")

    def claims(self, c, body, place):
        return f"letter/{self.edition}", f"person/{c.people.owner(self.guest)}"

    def blocked(self, c, body, place, protected):
        reader = c.people.owner(self.guest)
        if body in protected or reader in protected:
            return "Reserve the reading for the participants."
        try:
            if c.letters.carrier(self.edition) != body or reader in c.letters.recipients(self.edition):
                return "The carrier lacks the original or has already shown this reader."
            if c.atlas.position(self.guest) != place or not c.people.mind(reader).can_sense(self.guest):
                return "The intended reader must be here."
            c.letters._meeting(body, place, readers=(reader,))
        except (KeyError, ValueError):
            return "No such paper or opportunity to read it here."
        return ""

    def reserved(self, c, protected):
        return c.people._owners.get(self.guest) in protected

    def apply(self, c, body, place, key, reason):
        _check(self, c, body, place)
        c.letters.deliver(self.edition, (c.people.owner(self.guest),), place=place)
        return f"Showed {self.edition} to {self.guest}."


@dataclass(frozen=True, slots=True)
class ReviewWarrant(_Royal):
    polity: str
    edition: str
    decision: str

    def __post_init__(self):
        _fields(self, required=("polity", "edition", "decision"))
        if self.decision not in ("confirm", "cancel"):
            raise ValueError("choose confirmation or cancellation")

    def blocked(self, c, body, place, protected):
        if issue := self._issue(c, body, place, protected):
            return issue
        try:
            if (c.courts.warrant(self.edition).polity != self.polity
                    or c.courts.status(self.edition) != "suspended"
                    or c.people.owner(body) not in c.letters.recipients(self.edition)):
                return "The successor must have seen this court's suspended paper."
        except KeyError:
            return "No such warrant."
        return ""

    def apply(self, c, body, place, key, reason):
        _check(self, c, body, place)
        owner = c.people.owner(body)
        c.courts.review(self.edition, self.decision, by=owner, reason=reason)
        c.tell(owner, f"review/{self.edition}", self.polity, self.decision)
        return f"{self.decision} {self.edition}."


@dataclass(frozen=True, slots=True)
class BeginWarrant:
    """Check both the public power to begin and the recipient's actual knowledge."""

    polity: str
    edition: str
    action: str

    def __post_init__(self):
        _fields(self, required=("polity", "edition", "action"))

    def validate(self, c, body, place):
        c.courts.get(self.polity)

    def claims(self, c, body, place):
        return f"letter/{self.edition}", f"crown/{self.polity}"

    def prompt(self, c, owner):
        if self.edition not in c.letters._editions or owner not in c.letters.recipients(self.edition):
            return ""
        paper = c.letters.edition(self.edition)
        _, latest = _latest(c, owner, paper.subject)
        if not latest or latest.statement != paper.statement:
            return ""
        return paper.statement

    def blocked(self, c, body, place, protected):
        owner = c.people.owner(body)
        if owner in protected or not self.prompt(c, owner):
            return "No current instruction received by this officer."
        if (self.edition not in c.courts._warrants
                or c.courts.warrant(self.edition).polity != self.polity
                or not c.institutions.has(self.polity, owner, "begin")
                or c.courts.status(self.edition) != "current"):
            return "The officer cannot start under this authority."
        decisions = c.courts.warrant(self.edition).decisions
        if decisions:
            _, report = _latest(c, owner, f"review/{self.edition}")
            if not report or report.received < decisions[-1].when or report.statement != "confirm":
                return "Confirmation has not reached this officer."
        return ""

    def apply(self, c, body, place, key, reason):
        _check(self, c, body, place)
        c.courts.rely(self.edition, c.people.owner(body), self.action, begin=True)
        return self.action


ACTIONS = (TableMotion, Ballot, CountVotes, TakeSide, Recognise, WriteWarrant, ShowLetter,
           ReviewWarrant, BeginWarrant)
