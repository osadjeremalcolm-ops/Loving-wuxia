"""Private spirit roots, personal prospects and fallible examinations (VI.5–6)."""

import json
from dataclasses import asdict, dataclass
from fractions import Fraction

from .geography import _labels, label
from .identity import _Record

ROOT_GRADES = ("Mortal", "Common", "Good", "Excellent", "Earth", "Heaven", "Saint",
               "Divine", "Immortal", "Primordial")
POTENTIAL_DOMAINS = ("overall", "cultivation", "comprehension", "combat", "profession",
                     "weapon", "dao", "leadership", "beast")


@dataclass(frozen=True, slots=True)
class SpiritRoot(_Record):
    affinities: tuple[str, ...]
    grade: str
    refinement: str
    expression: str
    scarcity: str = ""
    latent: str = ""
    concealed_by: str = ""
    responses: tuple[str, ...] = ()

    def __post_init__(self):
        _Record.__post_init__(self)
        if not self.affinities or self.grade not in ROOT_GRADES:
            raise ValueError("supply at least one affinity and an established grade")
        if self.latent and not self.concealed_by:
            raise ValueError("explain how the latent gift escaped notice")


@dataclass(frozen=True, slots=True)
class RootChange:
    when: Fraction
    root: SpiritRoot
    cause: str
    signs: str | None


@dataclass(frozen=True, slots=True)
class Potential(_Record):
    """A contextual judgement. Overall potential is a summary, never a multiplier."""
    aptitude: str
    practice: str
    capability: str
    conditions: str
    outlook: str


@dataclass(frozen=True, slots=True)
class Appraisal:
    when: Fraction
    potential: Potential
    reason: str


@dataclass(frozen=True, slots=True)
class RootTest(_Record):
    instrument: str
    stimulus: str
    scope: str
    limit: str

    def wording(self, body: str) -> str:
        fields = {"body": label(body), **asdict(self)}
        return "\n".join(f"{k.title()} · {json.dumps(v, ensure_ascii=False)}"
                         for k, v in fields.items())


@dataclass(frozen=True, slots=True)
class Examination:
    body: str
    person: str
    examiner: str
    test: RootTest
    proposal: str


@dataclass(frozen=True, slots=True)
class RootReport:
    when: Fraction
    place: str
    examination: Examination
    observation: str
    interpretation: str
    confidence: str


@dataclass(frozen=True, slots=True)
class ReportCopy:
    when: Fraction
    observer: str
    fields: tuple[str, ...]
    source: str
    statement: str


@dataclass(frozen=True, slots=True)
class RegisterEntry:
    when: Fraction
    report: str
    statement: str
    reason: str


class Roots:
    """Roots belong to bodies. Learning histories and decisions belong to people.

    A test can be arranged before the keeper has settled the true affinity.
    It never sets a grade, updates a register or teaches a technique.
    """

    def __init__(self, session):
        self._session = session
        self._roots: dict[str, list[RootChange]] = {}
        self._potential: dict[tuple[str, str], list[Appraisal]] = {}
        self._requests: dict[str, Examination] = {}
        self._reports: dict[str, RootReport] = {}
        self._copies: dict[str, list[ReportCopy]] = {}
        self._registers: dict[tuple[str, str], list[RegisterEntry]] = {}

    def _log(self, *event):
        self._session._journal.append(["root", *event])

    def set_root(self, body: str, root: SpiritRoot, *, cause: str, signs: str | None = None):
        """Record a genuine change with its cause and signs. A new opinion is a report."""
        body, cause = label(body), label(cause)
        self._session.people.owner(body)
        if not isinstance(root, SpiritRoot):
            raise TypeError("expected a SpiritRoot")
        if signs is not None:
            signs = label(signs)
        if body in self._roots and signs is None:
            raise ValueError("describe the signs of the transformation")
        item = RootChange(self._session.now, root, cause, signs)
        self._roots.setdefault(body, []).append(item)
        self._log("set", body, asdict(root), cause, signs)

    def root(self, body: str) -> SpiritRoot:
        body = label(body)
        self._session.people.owner(body)
        return self._roots[body][-1].root

    def responses(self, body: str) -> tuple[str, ...]:
        """Only the expressive properties actually established for this root."""
        body = label(body)
        self._session.people.owner(body)
        return self.root(body).responses if body in self._roots else ()

    def history(self, body: str) -> tuple[RootChange, ...]:
        body = label(body)
        self._session.people.body(body)
        return tuple(self._roots.get(body, ()))

    def _domain(self, person, domain):
        person, domain = label(person), label(domain).lower()
        self._session.people.person(person)
        if domain not in POTENTIAL_DOMAINS:
            raise ValueError("unknown potential domain")
        return person, domain

    def set_potential(self, person: str, domain: str, potential: Potential, *, reason: str):
        pair, reason = self._domain(person, domain), label(reason)
        if not isinstance(potential, Potential):
            raise TypeError("expected a Potential")
        entry = Appraisal(self._session.now, potential, reason)
        self._potential.setdefault(pair, []).append(entry)
        self._log("potential", *pair, asdict(potential), reason)

    def potential(self, person: str, domain: str) -> Potential:
        return self._potential[self._domain(person, domain)][-1].potential

    def appraisals(self, person: str, domain: str) -> tuple[Appraisal, ...]:
        return tuple(self._potential.get(self._domain(person, domain), ()))

    def offer(self, key: str, body: str, examiner: str, test: RootTest) -> Examination:
        return self._offer(key, body, examiner, test, replay=False)

    def _offer(self, key, body, examiner, test, *, replay):
        key, body, examiner = map(label, (key, body, examiner))
        if key in self._requests or not isinstance(test, RootTest):
            raise ValueError("use a fresh key and a RootTest")
        c = self._session
        person = c.people.owner(body)
        proposal = f"root/{key}"
        terms = test.wording(body)
        if replay:
            prior = c.social.proposal(proposal)
            if (prior.proposer != examiner or prior.participants != (person,) or
                    prior.terms != terms or prior.consequences is not None or
                    prior.when != c.now or c.social.answers(proposal)):
                raise ValueError("examination differs from the proposal")
        else:
            c.social.propose(proposal, examiner, (person,), terms)
        entry = Examination(body, person, examiner, test, proposal)
        self._requests[key] = entry
        self._log("offer", key, body, examiner, asdict(test))
        return entry

    def request(self, key: str) -> Examination:
        return self._requests[label(key)]

    def _pending(self, key):
        exam = self.request(key)
        if key in self._reports or self._session.people.owner(exam.body) != exam.person:
            raise ValueError("this examination is no longer open")
        return exam

    def answer(self, key: str, decision: str):
        exam = self._pending(label(key))
        self._session.social.answer(exam.proposal, exam.person, decision)

    def examine(self, key: str, observation: str, *, interpretation: str,
                confidence: str) -> RootReport:
        """Record a resolved, agreed examination in the presence of the examiner."""
        key, observation = label(key), label(observation)
        interpretation, confidence = label(interpretation), label(confidence)
        c, exam = self._session, self._pending(key)
        if not c.social.agreed(exam.proposal):
            raise ValueError("the person has not agreed to this test")
        site = c.atlas.position(exam.body)
        if not c.people._active(exam.person).mind.can_direct(exam.body):
            raise ValueError("the subject cannot participate through this body")
        if not any(c.atlas.position(b) == site for b in c.people._active(exam.examiner).mind.focus):
            raise ValueError("examiner must attend at the test site")
        report = RootReport(c.now, site, exam, observation, interpretation, confidence)
        self._reports[key] = report
        self._copies[key] = []
        self._log("examine", key, observation, interpretation, confidence)
        return report

    def report(self, key: str) -> RootReport:
        return self._reports[label(key)]

    def disclose(self, key: str, observer: str, *, source: str,
                 fields=("observation",)) -> ReportCopy:
        """Share only named fields. The test key and private truth stay with the keeper."""
        key, observer, source = map(label, (key, observer, source))
        report = self.report(key)
        c = self._session
        c.people._active(observer)
        names = tuple(dict.fromkeys(_labels(fields)))
        available = asdict(report.examination.test)
        available.update(observation=report.observation, interpretation=report.interpretation,
                         confidence=report.confidence)
        if not names or not set(names).issubset(available):
            raise ValueError("choose one or more report fields")
        text = "\n".join(f"{name.capitalize()} — {available[name]}" for name in names)
        copy = ReportCopy(c.now, observer, names, source, text)
        c._receive(observer, "examination", source, text)
        self._copies[key].append(copy)
        self._log("copy", key, observer, source, names)
        return copy

    def copies(self, key: str) -> tuple[ReportCopy, ...]:
        return tuple(self._copies[label(key)])

    def register(self, community: str, key: str, statement: str, *, reason: str) -> RegisterEntry:
        """File or correct the public wording, retaining the old entry and its readers."""
        community, key, statement, reason = map(label, (community, key, statement, reason))
        self._session.people.community(community)
        person = self.report(key).examination.person
        entry = RegisterEntry(self._session.now, key, statement, reason)
        self._registers.setdefault((community, person), []).append(entry)
        self._log("register", community, key, statement, reason)
        return entry

    def registered(self, community: str, person: str) -> tuple[RegisterEntry, ...]:
        community, person = label(community), label(person)
        self._session.people.community(community)
        self._session.people.person(person)
        return tuple(self._registers.get((community, person), ()))

    def read_register(self, community: str, person: str, observer: str, *, source: str):
        """Deliver only the current inscription. Chronicle.tell owns this event."""
        observer = label(observer)
        self._session.people._active(observer)
        entries = self.registered(community, person)
        if not entries:
            raise ValueError("no entry for this person")
        self._session.tell(observer, "register", source, entries[-1].statement)

    def _replay(self, event):
        match event:
            case ["set", body, dict() as data, cause, signs]:
                self.set_root(body, SpiritRoot(**data), cause=cause, signs=signs)
            case ["potential", person, domain, dict() as data, why]:
                self.set_potential(person, domain, Potential(**data), reason=why)
            case ["offer", key, body, examiner, dict() as data]:
                self._offer(key, body, examiner, RootTest(**data), replay=True)
            case ["examine", key, observation, meaning, confidence]:
                self.examine(key, observation, interpretation=meaning, confidence=confidence)
            case ["copy", key, observer, source, names]:
                self.disclose(key, observer, source=source, fields=names)
            case ["register", community, key, statement, why]:
                self.register(community, key, statement, reason=why)
            case _:
                raise ValueError("unknown root event")
