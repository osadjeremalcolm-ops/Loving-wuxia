"""XIV.8–10. A draft, authority to sign and news of ratification travel separately."""

from dataclasses import KW_ONLY, dataclass
from fractions import Fraction

from .background_news import _check, _latest
from .background_social import _Pair
from .diplomacy import Compact, Mandate, WarAim
from .geography import _fields
from .harvest import _count
from .motives import Heard
from .routes import minutes
from .training import _distinct


def _record(cls, row):
    """The plan journal serialises the text, seats and aims as nested records."""
    if isinstance(row, dict):
        row = cls(**row)
    if type(row) is not cls:
        raise ValueError(f"expected {cls.__name__}")
    return row


def knows_accord(c, owner, treaty):
    """A party may depend on a live treaty only after hearing the signed text."""
    _, receipt = _latest(c, owner, f"accord/{treaty}")
    d = c.diplomacy
    return bool(receipt and treaty in d._drafts and d.state(treaty) == "in force"
                and receipt.statement == d.get(treaty).text.wording
                and receipt.received >= d.signatures(treaty)[-1].when)


@dataclass(frozen=True, slots=True)
class Negotiate(_Pair):
    """The first two delegates meet. Every seat, including theirs, remains unsigned."""

    treaty: str
    guest: str
    text: Compact
    seats: tuple[Mandate, ...]
    _: KW_ONLY
    opens: Fraction | None = None
    closes: Fraction | None = None

    def __post_init__(self):
        _fields(self, required=("treaty", "guest"))
        object.__setattr__(self, "text", _record(Compact, self.text))
        object.__setattr__(self, "seats", tuple(_record(Mandate, m) for m in self.seats))
        if len(self.seats) < 2 or not self.text.places or not self.text.covers:
            raise ValueError("specify parties, places and scope")
        _distinct(m.party for m in self.seats)
        for name in ("opens", "closes"):
            value = getattr(self, name)
            if value is not None:
                object.__setattr__(self, name, minutes(Fraction(value) if isinstance(value, str) else value))
        if self.closes is not None and self.closes <= (self.opens or 0):
            raise ValueError("allow some time for the agreement")

    def validate(self, c, body, place):
        _Pair.validate(self, c, body, place)
        for seat in self.seats:
            c.institutions.get(seat.party)
        for site in self.text.places:
            c.atlas.place(site)

    def claims(self, c, body, place):
        return (*_Pair.claims(self, c, body, place), f"treaty/{self.treaty}",
                *(f"group/{s.party}" for s in self.seats),
                *(f"motion/{s.motion}" for s in self.seats if s.motion))

    def reserved(self, c, protected):
        return c.people._owners.get(self.guest) in protected

    def blocked(self, c, body, place, protected):
        if issue := self._available(c, body, place, protected, talk=True, attending=True):
            return issue
        for delegate, seat in zip((body, self.guest), self.seats):
            if not c.institutions.has(seat.party, c.people.owner(delegate), seat.power):
                return "One of the negotiators lacks a current mandate."
        if any(not c.institutions.active(m.party) for m in self.seats):
            return "A seat has lost its institution."
        try:
            c.diplomacy._terms(self.treaty, self.text, self.seats, opens=self.opens, closes=self.closes)
        except (KeyError, ValueError):
            return "Check the outstanding motions, scope, dates and name of this draft."
        return ""

    def apply(self, c, body, place, key, reason):
        self._check(c, body, place)
        c.scenes.unused(key)
        c.diplomacy.draft(self.treaty, self.text, self.seats, opens=self.opens, closes=self.closes)
        topic = f"treaty/{self.treaty}"
        c.scenes.say(key, body, topic, self.text.wording, source=self.seats[0].party, to=(self.guest,))
        c.tell(c.people.owner(body), topic, "Copy of the draft", self.text.wording)
        return f"The draft of {self.treaty} has gone to the two delegates. Every seal is outstanding."


class _Seat:
    __slots__ = ()

    def validate(self, c, body, place):
        c.institutions.get(self.party)
        if self.treaty in c.diplomacy._drafts:
            c.diplomacy._seat(self.treaty, self.party)

    def claims(self, c, body, place):
        yield f"treaty/{self.treaty}"
        yield f"group/{self.party}"
        if self.treaty in c.diplomacy._drafts:
            for seat in c.diplomacy.get(self.treaty).seats:
                if seat.party == self.party and seat.motion:
                    yield f"motion/{seat.motion}"


@dataclass(frozen=True, slots=True)
class SignTreaty(_Seat):
    treaty: str
    party: str
    wording: str
    basis: str

    def __post_init__(self):
        _fields(self, required=("treaty", "party", "wording", "basis"))

    def prompt(self, c, owner):
        d = c.diplomacy
        if (self.treaty not in d._drafts or d.state(self.treaty) != "unsigned"
                or self.party not in d.pending(self.treaty)
                or d.get(self.treaty).text.wording != self.wording):
            return ""
        seat = d._seat(self.treaty, self.party)
        if seat.motion:
            motion = c.courts.motion(seat.motion)
            if not motion.passed:
                return ""
            # The chair witnessed the count. Another delegate needs a copy,
            # including anyone posted away from the court when the vote closed.
            if motion.chair != owner:
                _, ruling = _latest(c, owner, f"ruling/{seat.motion}")
                if (not ruling or ruling.statement != motion.text
                        or ruling.received < motion.closed):
                    return ""
        topic = f"treaty/{self.treaty}"
        _, report = _latest(c, owner, topic)
        if not report or report.received < d._drafted_at[self.treaty]:
            return ""
        return Heard(topic, statement=self.wording).evidence(c, owner)

    def blocked(self, c, body, place, protected):
        owner = c.people.owner(body)
        if owner in protected or not self.prompt(c, owner):
            return "This delegate needs the current wording and an outstanding signature."
        if any(row.by == owner for row in c.diplomacy.signatures(self.treaty)):
            return "A different delegate must speak for the other party."
        try:
            c.diplomacy._signatory(self.treaty, self.party, owner)
        except (KeyError, ValueError):
            return "This signature requires a live mandate and any required vote."
        return ""

    def apply(self, c, body, place, key, reason):
        _check(self, c, body, place)
        owner = c.people.owner(body)
        c.diplomacy.sign(self.treaty, self.party, by=owner, basis=self.basis)
        if not c.diplomacy.pending(self.treaty):
            # Earlier signatories need a courier or an actual conversation.
            c.tell(owner, f"accord/{self.treaty}", self.party, self.wording)
        return f"{owner} signed {self.treaty} for {self.party}."


class _Implementation(_Seat):
    __slots__ = ()

    def prompt(self, c, owner):
        if not knows_accord(c, owner, self.treaty):
            return ""
        return Heard(self.subject, statement=self.evidence).evidence(c, owner)

    def blocked(self, c, body, place, protected):
        owner = c.people.owner(body)
        if owner in protected or not self.prompt(c, owner):
            return "Need news of ratification and the evidence behind this response."
        try:
            seat = c.diplomacy._seat(self.treaty, self.party)
            c.institutions.require(self.party, owner, seat.power)
        except (KeyError, ValueError):
            return "Only a currently authorised party can act on the undertaking."
        return ""


@dataclass(frozen=True, slots=True)
class InspectTreaty(_Implementation):
    """The delegate records one local finding. Remedy and enforcement remain separate."""

    treaty: str
    party: str
    subject: str
    evidence: str
    finding: str
    response: str

    def __post_init__(self):
        _fields(self, required=("treaty", "party", "subject", "evidence", "finding", "response"))

    def blocked(self, c, body, place, protected):
        if issue := _Implementation.blocked(self, c, body, place, protected):
            return issue
        if place not in c.diplomacy.get(self.treaty).text.places:
            return "Inspect a place covered by this undertaking."
        if any(row.party == self.party and row.evidence == self.evidence
               and row.witness == c.people.owner(body) for row in c.diplomacy.record(self.treaty)):
            return "This witness has already recorded this evidence."
        return ""

    def apply(self, c, body, place, key, reason):
        _check(self, c, body, place)
        owner = c.people.owner(body)
        c.diplomacy.inspect(self.treaty, self.party, witness=owner, evidence=self.evidence,
                            finding=self.finding, response=self.response)
        c.tell(owner, f"inspection/{self.treaty}", self.party, self.finding)
        return f"At {place}, {owner} recorded the finding “{self.finding}”."


@dataclass(frozen=True, slots=True)
class EndTreaty(_Implementation):
    """Use only for an exit the keeper has ruled effective on the stated evidence."""

    treaty: str
    party: str
    subject: str
    evidence: str
    basis: str

    def __post_init__(self):
        _fields(self, required=("treaty", "party", "subject", "evidence", "basis"))

    def apply(self, c, body, place, key, reason):
        _check(self, c, body, place)
        owner = c.people.owner(body)
        c.diplomacy.end(self.treaty, self.party, by=owner, basis=self.basis)
        c.tell(owner, f"termination/{self.treaty}", self.party, self.basis)
        return f"{owner} ended {self.treaty} for {self.party}."


def _current(c, owner, subject, editions):
    """Compare the newest received account with actual deliveries to this reader."""
    _, latest = _latest(c, owner, subject)
    if latest is None:
        return False
    matched = False
    for key in editions:
        try:
            paper = c.letters.edition(key)
        except KeyError:
            return False
        if paper.subject != subject or owner not in c.letters.recipients(key):
            return False
        if (paper.source, paper.statement) == (latest.source, latest.statement):
            matched |= any(owner in row.recipients and row.when == latest.received
                           for row in c.letters.deliveries(key))
    return matched


@dataclass(frozen=True, slots=True)
class WeighReports:
    """An interpretation of the papers this person received, including any correction."""

    subject: str
    editions: tuple[str, ...]
    credibility: str
    action: str

    def __post_init__(self):
        _fields(self, required=("subject", "credibility", "action"))
        object.__setattr__(self, "editions", _distinct(self.editions))
        if not self.editions:
            raise ValueError("cite the reports")

    def validate(self, c, body, place):
        c.people.owner(body)

    def prompt(self, c, owner):
        if not _current(c, owner, self.subject, self.editions):
            return ""
        return Heard(self.subject).evidence(c, owner)

    def blocked(self, c, body, place, protected):
        owner = c.people.owner(body)
        if owner in protected or not self.prompt(c, owner):
            return "The reader needs these reports including the latest account."
        latest = next((r for r in reversed(c.diplomacy.briefings(owner))
                       if r.subject == self.subject), None)
        if latest and (latest.editions, latest.credibility, latest.action) == (
                self.editions, self.credibility, self.action):
            return "These reports have already been weighed to this effect."
        return ""

    def apply(self, c, body, place, key, reason):
        _check(self, c, body, place)
        owner = c.people.owner(body)
        c.diplomacy.brief(owner, self.subject, self.editions, credibility=self.credibility,
                          action=self.action)
        c.tell(owner, f"briefing/{self.subject}", owner, self.action)
        return f"{owner} assessed the reports on {self.subject}."


class _Policy:
    __slots__ = ()

    def validate(self, c, body, place):
        c.institutions.get(self.party)

    def claims(self, c, body, place):
        return f"dispute/{self.dispute}", f"group/{self.party}"

    def prompt(self, c, owner):
        if len(c.diplomacy.history(self.dispute, self.party)) != self.revision:
            return ""
        if self.subject.startswith("briefing/"):
            subject = self.subject.removeprefix("briefing/")
            row = next((r for r in reversed(c.diplomacy.briefings(owner))
                        if r.subject == subject), None)
            if not row or row.action != self.evidence or not _current(c, owner, subject, row.editions):
                return ""
        return Heard(self.subject, statement=self.evidence).evidence(c, owner)

    def blocked(self, c, body, place, protected):
        owner = c.people.owner(body)
        if owner in protected or not c.institutions.has(self.party, owner, self.power):
            return "A current office holder must make the choice for this party."
        if not self.prompt(c, owner):
            return "Check the received evidence and current alignment."
        return ""


@dataclass(frozen=True, slots=True)
class CommitAim(_Policy):
    """Enter or revise one party's aims. Allies still choose for themselves."""

    dispute: str
    party: str
    aim: WarAim
    subject: str
    evidence: str
    _: KW_ONLY
    power: str = "war"
    revision: int = 0

    def __post_init__(self):
        _fields(self, required=("dispute", "party", "subject", "evidence", "power"))
        object.__setattr__(self, "aim", _record(WarAim, self.aim))
        _count(self.revision, zero=True)

    def blocked(self, c, body, place, protected):
        if issue := _Policy.blocked(self, c, body, place, protected):
            return issue
        history = c.diplomacy.history(self.dispute, self.party)
        if history and not history[-1].settled and history[-1].aim == self.aim:
            return "This party already has these aims."
        return ""

    def apply(self, c, body, place, key, reason):
        _check(self, c, body, place)
        c.diplomacy.commit(self.dispute, self.party, self.aim, cause=self.evidence)
        return f"{self.party} committed to {self.aim.public} in {self.dispute}."


@dataclass(frozen=True, slots=True)
class WithdrawAim(_Policy):
    """Withdraw just one party, citing a live settlement or a unilateral decision."""

    dispute: str
    party: str
    subject: str
    evidence: str
    _: KW_ONLY
    power: str = "war"
    agreement: str = ""
    revision: int = 1

    def __post_init__(self):
        _fields(self, required=("dispute", "party", "subject", "evidence", "power"))
        if self.agreement != "":
            _fields(self, required=("agreement",))
        _count(self.revision)

    def claims(self, c, body, place):
        claims = _Policy.claims(self, c, body, place)
        return (*claims, f"treaty/{self.agreement}") if self.agreement else claims

    def prompt(self, c, owner):
        if self.agreement and not knows_accord(c, owner, self.agreement):
            return ""
        return _Policy.prompt(self, c, owner)

    def blocked(self, c, body, place, protected):
        if issue := _Policy.blocked(self, c, body, place, protected):
            return issue
        if self.party not in c.diplomacy.engaged(self.dispute):
            return "This party has already withdrawn."
        if self.agreement and self.agreement not in c.diplomacy.between(self.party):
            return "The settlement must bind this party."
        return ""

    def apply(self, c, body, place, key, reason):
        _check(self, c, body, place)
        c.diplomacy.withdraw(self.dispute, self.party, cause=self.evidence,
                             agreement=self.agreement or None)
        return f"{self.party} withdrew from {self.dispute}."


ACTIONS = (Negotiate, SignTreaty, InspectTreaty, EndTreaty, WeighReports, CommitAim, WithdrawAim)
