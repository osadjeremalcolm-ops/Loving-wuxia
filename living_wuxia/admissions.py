"""XI.5–6 and XI.15. A local qualification, an invitation and a post have separate lives."""

from dataclasses import asdict, dataclass
from fractions import Fraction

from .geography import _fields, label
from .identity import _Record
from .training import _distinct


@dataclass(frozen=True, slots=True)
class Standard(_Record):
    """What must be shown and what forms of evidence this institution will hear."""

    title: str
    criteria: tuple[str, ...]
    evidence: str

    def __post_init__(self):
        _Record.__post_init__(self)
        if not self.criteria:
            raise ValueError("name the work being examined")


@dataclass(frozen=True, slots=True)
class Finding:
    when: Fraction
    examiner: str
    evidence: str
    witnesses: tuple[str, ...]
    credited: tuple[str, ...]
    reopened: tuple[str, ...]
    missing: tuple[str, ...]
    reason: str
    private: str | None


@dataclass(frozen=True, slots=True)
class Opening:
    """Capacity is the total complement of this role, including existing holders."""

    role: str
    capacity: int
    route: str
    terms: str
    duties: tuple[str, ...]
    occasion: str
    requires: tuple[str, ...] = ()
    powers: tuple[str, ...] = ()

    def __post_init__(self):
        _fields(self, required=("role", "route", "terms", "occasion"))
        for field in ("duties", "requires", "powers"):
            object.__setattr__(self, field, _distinct(getattr(self, field)))
        if type(self.capacity) is not int or self.capacity < 1:
            raise ValueError("give the number of funded or supported places")


@dataclass(frozen=True, slots=True)
class AdmissionOffer:
    when: Fraction
    opening: str
    candidate: str
    proposal: str


@dataclass(frozen=True, slots=True)
class Selection:
    when: Fraction
    by: str
    outcome: str
    reason: str
    private: str | None
    witnesses: tuple[str, ...]


class Admissions:
    """Keeper records. Disclosure of a result or a private motive is a separate act."""

    def __init__(self, session):
        self._session = session
        self._standards: dict[str, tuple[str, Standard]] = {}
        self._findings: dict[tuple[str, str], list[Finding]] = {}
        self._openings: dict[str, tuple[str, Opening]] = {}
        self._closed: dict[str, tuple[Fraction, str, str]] = {}
        self._offers: dict[str, AdmissionOffer] = {}
        self._selections: dict[str, list[Selection]] = {}

    def _log(self, *event):
        self._session._journal.append(["admission", *event])

    def _people(self, witnesses):
        names = _distinct(witnesses)
        for person in names:
            self._session.people.person(person)
        return names

    def publish(self, key: str, school: str, standard: Standard, *, by: str) -> None:
        key, school, by = map(label, (key, school, by))
        if key in self._standards or not isinstance(standard, Standard):
            raise ValueError("use a fresh standard")
        self._session.institutions.require(school, by, "examine")
        self._standards[key] = (school, standard)
        self._log("publish", key, school, asdict(standard), by)

    def standard(self, key: str) -> Standard:
        return self._standards[label(key)][1]

    def findings(self, key: str, candidate: str) -> tuple[Finding, ...]:
        key, candidate = label(key), label(candidate)
        self.standard(key)
        self._session.people.person(candidate)
        return tuple(self._findings.get((key, candidate), ()))

    def missing(self, key: str, candidate: str) -> tuple[str, ...]:
        old = self.findings(key, candidate)
        return old[-1].missing if old else self.standard(key).criteria

    def qualified(self, key: str, candidate: str) -> bool:
        return not self.missing(key, candidate)

    def assess(self, key: str, candidate: str, *, by: str, evidence: str, reason: str,
               credit=(), reopen=(), witnesses=(), private=None) -> Finding:
        """Hear evidence, including earlier testimony. Reopen only particular settled work."""
        key, candidate, by, evidence, reason = map(label, (key, candidate, by, evidence, reason))
        school, standard = self._standards[key]
        c = self._session
        c.institutions.require(school, by, "examine")
        credit, reopen, witnesses = _distinct(credit), _distinct(reopen), self._people(witnesses)
        if private is not None:
            private = label(private)
        missing = set(self.missing(key, candidate))
        if not set(credit) <= missing or not set(reopen) <= set(standard.criteria) - missing:
            raise ValueError("credit outstanding work and reopen only previous findings")
        remaining = (missing - set(credit)) | set(reopen)
        entry = Finding(c.now, by, evidence, witnesses, credit, reopen,
                        tuple(x for x in standard.criteria if x in remaining), reason, private)
        self._findings.setdefault((key, candidate), []).append(entry)
        self._log("assess", key, candidate, by, evidence, reason, credit, reopen, witnesses, private)
        return entry

    def open(self, key: str, school: str, opening: Opening, *, by: str) -> None:
        key, school, by = map(label, (key, school, by))
        if key in self._openings or not isinstance(opening, Opening):
            raise ValueError("use a fresh opening")
        self._session.institutions.require(school, by, "appoint")
        for test in opening.requires:
            self.standard(test)
        if self.managed(school, opening.role):
            raise ValueError("the same seats already have terms")
        self._openings[key] = (school, opening)
        self._log("open", key, school, asdict(opening), by)

    def opening(self, key: str) -> Opening:
        return self._openings[label(key)][1]

    def managed(self, school: str, role: str) -> bool:
        school, role = label(school), label(role)
        return any(org == school and post.role == role and key not in self._closed
                   for key, (org, post) in self._openings.items())

    def close(self, key: str, *, by: str, reason: str) -> None:
        """End recruitment under these terms. Leave existing appointments undisturbed."""
        key, by, reason = map(label, (key, by, reason))
        self._session.institutions.require(self._openings[key][0], by, "appoint")
        if key in self._closed:
            raise ValueError("this opening is closed")
        self._closed[key] = (self._session.now, by, reason)
        self._log("close", key, by, reason)

    def closure(self, key: str) -> tuple[Fraction, str, str] | None:
        self.opening(key)
        return self._closed.get(label(key))

    def vacancies(self, key: str) -> int:
        school, opening = self._openings[label(key)]
        i = self._session.institutions
        if self.closure(key) or not i.active(school):
            return 0
        # A missing holder may return. Release their seat explicitly through the roll.
        occupied = sum(r.role == opening.role and r.until is None for r in i.roll(school))
        return max(0, opening.capacity - occupied)

    def offer(self, key: str) -> AdmissionOffer:
        return self._offers[label(key)]

    def invite(self, key: str, opening: str, candidate: str, *, by: str,
               sponsors=()) -> AdmissionOffer:
        """A conditional offer holds no place. The parties answer through Social."""
        return self._invite(key, opening, candidate, by, sponsors, replay=False)

    def _invite(self, key, opening, candidate, by, sponsors, *, replay):
        key, opening, candidate, by = map(label, (key, opening, candidate, by))
        school, post = self._openings[opening]
        c = self._session
        c.institutions.require(school, by, "appoint")
        c.people._active(candidate)
        sponsors = self._people(sponsors)
        if opening in self._closed or key in self._offers or candidate in sponsors:
            raise ValueError("use a fresh invitation and distinct parties")
        parties = (candidate, *sponsors)
        terms = [c.institutions.get(school).name, post.role, post.route, post.terms, post.occasion]
        terms.extend(self.standard(k).title for k in post.requires)
        words = "\n".join([*terms, *post.duties, *post.powers])
        proposal = f"admission/{key}"
        if replay:
            original = c.social.proposal(proposal)
            if (original.when != c.now or original.proposer != by or original.participants != parties
                    or original.terms != words or original.consequences is not None
                    or c.social.answers(proposal)):
                raise ValueError("the offer must match its original parties and terms")
        else:
            c.social.propose(proposal, by, parties, words)
        offer = AdmissionOffer(c.now, opening, candidate, proposal)
        self._offers[key] = offer
        self._selections[key] = []
        self._log("invite", key, opening, candidate, by, sponsors)
        return offer

    def selections(self, key: str) -> tuple[Selection, ...]:
        return tuple(self._selections[label(key)])

    def decide(self, key: str, outcome: str, *, by: str, reason: str,
               witnesses=(), private=None) -> Selection:
        """Check the actual opening at appointment. A refusal preserves all qualifications."""
        key, by, reason = map(label, (key, by, reason))
        if outcome not in ("appoint", "defer", "refuse"):
            raise ValueError("choose a decision")
        offer = self.offer(key)
        school, post = self._openings[offer.opening]
        c = self._session
        c.institutions.require(school, by, "appoint")
        earlier = self._selections[key]
        if earlier and earlier[-1].outcome != "defer":
            raise ValueError("this invitation has already been resolved")
        witnesses = self._people(witnesses)
        if private is not None:
            private = label(private)
        entry = Selection(c.now, by, outcome, reason, private, witnesses)
        if outcome == "appoint":
            c.people._active(offer.candidate)
            if not self.vacancies(offer.opening):
                raise ValueError("no remaining place")
            if any(self.missing(k, offer.candidate) for k in post.requires):
                raise ValueError("outstanding qualifications")
            c.institutions._grant(school, offer.candidate, post.role, by=by, reason=reason,
                                  powers=post.powers, duties=post.duties, agreement=offer.proposal)
        earlier.append(entry)
        self._log("decide", key, outcome, by, reason, witnesses, private)
        return entry

    def _replay(self, event):
        match event:
            case ["publish", key, school, dict() as data, by]:
                self.publish(key, school, Standard(**data), by=by)
            case ["assess", key, person, by, evidence, reason, credit, reopen, witnesses, private]:
                self.assess(key, person, by=by, evidence=evidence, reason=reason, credit=credit,
                            reopen=reopen, witnesses=witnesses, private=private)
            case ["open", key, school, dict() as data, by]:
                self.open(key, school, Opening(**data), by=by)
            case ["close", key, by, reason]:
                self.close(key, by=by, reason=reason)
            case ["invite", key, opening, person, by, sponsors]:
                self._invite(key, opening, person, by, sponsors, replay=True)
            case ["decide", key, outcome, by, reason, witnesses, private]:
                self.decide(key, outcome, by=by, reason=reason, witnesses=witnesses, private=private)
            case _:
                raise ValueError("unknown admission event")
