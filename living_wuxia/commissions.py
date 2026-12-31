"""XI.8–9. The terms, work, reports and reckoning of a field assignment."""

from dataclasses import asdict, dataclass, replace
from fractions import Fraction

from .geography import label
from .identity import _Record
from .training import _distinct


@dataclass(frozen=True, slots=True)
class Commission(_Record):
    client: str
    place: str
    request: str
    affected: str
    provision: str
    conduct: str
    risk: str
    fulfilment: str
    discoveries: str = ""

    def terms(self) -> str:
        details = (self.client, self.place, self.request, self.affected, self.provision,
                   self.conduct, self.risk, self.fulfilment, self.discoveries)
        return "\n".join(v for v in details if v)


@dataclass(frozen=True, slots=True)
class Warrant:
    when: Fraction
    brief: Commission
    by: str
    agreement: str | None
    duty: str | None
    reason: str


@dataclass(frozen=True, slots=True)
class FieldRecord:
    when: Fraction
    place: str
    event: str
    witnesses: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class Dispatch:
    when: Fraction
    sender: str
    recipient: str
    via: str
    account: str


@dataclass(frozen=True, slots=True)
class Assignment:
    school: str
    party: tuple[str, ...]
    warrants: tuple[Warrant, ...]
    work: tuple[FieldRecord, ...] = ()
    reports: tuple[Dispatch, ...] = ()
    outcome: str = ""
    judgement: str = ""
    verified: tuple[str, ...] = ()
    settled: Fraction | None = None
    judged_by: str = ""


class Commissions:
    """An authorised assignment starts with an accepted offer or a specific existing duty."""

    def __init__(self, session):
        self._session = session
        self._jobs: dict[str, Assignment] = {}
        self._used: set[str] = set()

    def _log(self, *event):
        self._session._journal.append(["commission", *event])

    def get(self, key: str) -> Assignment:
        return self._jobs[label(key)]

    def _pending(self, key):
        job = self.get(key)
        if job.outcome:
            raise ValueError("this assignment was closed")
        return job

    def _warrant(self, school, party, brief, by, reason, agreement, duty):
        c = self._session
        c.institutions.require(school, by, "assign")
        if not isinstance(brief, Commission) or not party:
            raise ValueError("supply the brief and its party")
        if (agreement is None) == (duty is None):
            raise ValueError("identify accepted terms or a specific shared duty")
        c.people.person(brief.client)
        c.interiors._require(c.atlas.place(brief.place).world)
        for who in party:
            c.people._active(who)
        if agreement is not None:
            agreement = label(agreement)
            p = c.social.proposal(agreement)
            if (agreement in self._used or p.terms != brief.terms() or not c.social.agreed(agreement)
                    or not set((*party, brief.client)).issubset(p.participants)):
                raise ValueError("obtain assent to these exact terms from client and party")
        else:
            duty = label(duty)
            for who in party:
                if not any(duty in role.duties for role in c.institutions.roles(school, who)):
                    raise ValueError("the assigned duty must already bind every participant")
        item = Warrant(c.now, brief, by, agreement, duty, reason)
        if agreement:
            self._used.add(agreement)
        return item

    def assign(self, key: str, school: str, party, brief: Commission, *, by: str, reason: str,
               agreement=None, duty=None) -> Assignment:
        key, school, by, reason = map(label, (key, school, by, reason))
        party = _distinct(party)
        if key in self._jobs:
            raise ValueError("assignment already exists")
        w = self._warrant(school, party, brief, by, reason, agreement, duty)
        job = Assignment(school, party, (w,))
        self._jobs[key] = job
        self._log("assign", key, school, party, asdict(brief), by, reason, w.agreement, w.duty)
        return job

    def amend(self, key: str, brief: Commission, *, by: str, agreement: str, reason: str):
        """A broader scope needs fresh assent. The earlier undertaking remains readable."""
        key, by, reason = map(label, (key, by, reason))
        job = self._pending(key)
        if not isinstance(brief, Commission) or brief.client != job.warrants[-1].brief.client:
            raise ValueError("a different client requires a separate commission")
        w = self._warrant(job.school, job.party, brief, by, reason, agreement, None)
        self._jobs[key] = replace(job, warrants=(*job.warrants, w))
        self._log("amend", key, asdict(brief), by, w.agreement, reason)
        return w

    def record(self, key: str, place: str, event: str, *, witnesses=()) -> FieldRecord:
        """Record an event where it happened. Disclose any particular sensory detail separately."""
        key, place, event = map(label, (key, place, event))
        job = self._pending(key)
        c = self._session
        c.interiors._require(c.atlas.place(place).world)
        witnesses = _distinct(witnesses)
        for body in witnesses:
            who = c.people.owner(body)
            if (not c.atlas.contains(place, c.atlas.position(body))
                    or not c.people._active(who).mind.can_sense(body)):
                raise ValueError("the witness needs a sensing body here")
        item = FieldRecord(c.now, place, event, witnesses)
        self._jobs[key] = replace(job, work=(*job.work, item))
        self._log("record", key, place, event, witnesses)
        return item

    def report(self, key: str, sender: str, recipient: str, *, via: str, account: str) -> Dispatch:
        """Log an account on actual receipt. A later correction can arrive after the ruling."""
        key, sender, recipient, via, account = map(label, (key, sender, recipient, via, account))
        job = self.get(key)
        c = self._session
        c.people.person(sender)
        c.people._active(recipient)
        item = Dispatch(c.now, sender, recipient, via, account)
        self._jobs[key] = replace(job, reports=(*job.reports, item))
        c._receive(recipient, key, via, account)
        self._log("report", key, sender, recipient, via, account)
        return item

    def close(self, key: str, *, by: str, outcome: str, judgement: str, verified=()):
        key, by, outcome, judgement = map(label, (key, by, outcome, judgement))
        job = self._pending(key)
        c = self._session
        c.institutions.require(job.school, by, "review")
        item = replace(job, outcome=outcome, judgement=judgement, verified=_distinct(verified),
                       settled=c.now, judged_by=by)
        self._jobs[key] = item
        self._log("close", key, by, outcome, judgement, item.verified)
        return item

    def _replay(self, event):
        match event:
            case ["assign", key, school, party, dict() as data, by, reason, agreement, duty]:
                self.assign(key, school, party, Commission(**data), by=by, reason=reason,
                            agreement=agreement, duty=duty)
            case ["amend", key, dict() as data, by, agreement, reason]:
                self.amend(key, Commission(**data), by=by, agreement=agreement, reason=reason)
            case ["record", key, place, event, witnesses]:
                self.record(key, place, event, witnesses=witnesses)
            case ["report", key, sender, recipient, via, account]:
                self.report(key, sender, recipient, via=via, account=account)
            case ["close", key, by, outcome, judgement, verified]:
                self.close(key, by=by, outcome=outcome, judgement=judgement, verified=verified)
            case _:
                raise ValueError("invalid commission event")
