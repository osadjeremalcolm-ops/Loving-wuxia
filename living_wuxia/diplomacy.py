"""XIV.3, 8–10 and 14. One compact per independently negotiable undertaking.

The keeper classifies the actual case. Eligibility says what the text covers.
Travel, exchange, supernatural enforcement and public knowledge have other owners.
"""

from dataclasses import asdict, dataclass
from fractions import Fraction

from .geography import label
from .harvest import _exact
from .identity import _Record
from .routes import PassagePreview, minutes
from .training import _distinct


@dataclass(frozen=True, slots=True)
class Mandate(_Record):
    """A seat in talks. Anyone with the named live office power can sign for it."""

    party: str
    power: str
    position: str
    interest: str
    concession: str
    motion: str = ""       # Optional approval of this exact text by this polity


@dataclass(frozen=True, slots=True)
class Compact(_Record):
    wording: str
    places: tuple[str, ...]
    covers: tuple[str, ...]
    proof: str
    remedy: str
    exceptions: tuple[str, ...] = ()
    requires: tuple[str, ...] = ()
    channel: str = ""     # A named Phase VIII gate, if the compact specifies one


@dataclass(frozen=True, slots=True)
class Signature:
    when: Fraction
    party: str
    by: str
    basis: str


@dataclass(frozen=True, slots=True)
class Treaty:
    text: Compact
    seats: tuple[Mandate, ...]
    opens: Fraction
    closes: Fraction | None


@dataclass(frozen=True, slots=True)
class Inspection:
    when: Fraction
    party: str
    witness: str
    evidence: str
    finding: str
    response: str


@dataclass(frozen=True, slots=True)
class WarAim(_Record):
    public: str
    sought: str
    acceptable: str
    feared: str
    backers: tuple[str, ...]
    contribution: str
    exit: str


@dataclass(frozen=True, slots=True)
class Alignment:
    when: Fraction
    aim: WarAim
    cause: str
    settled: str = ""


@dataclass(frozen=True, slots=True)
class Briefing:
    """The decision maker may have no idea how many editions share one origin."""

    when: Fraction
    subject: str
    editions: tuple[str, ...]
    origins: tuple[str, ...]
    credibility: str
    action: str


class Diplomacy:
    def __init__(self, session):
        self._session = session
        self._drafts: dict[str, Treaty] = {}
        self._drafted_at: dict[str, Fraction] = {}
        self._motions: dict[str, str] = {}
        self._seals: dict[str, dict[str, Signature]] = {}
        self._inspections: dict[str, list[Inspection]] = {}
        self._ended: dict[str, Signature] = {}
        self._aims: dict[tuple[str, str], list[Alignment]] = {}
        self._briefings: dict[str, list[Briefing]] = {}

    def _log(self, *event):
        self._session._journal.append(["diplomacy", *event])

    def brief(self, who, subject, editions, *, credibility, action) -> Briefing:
        """Freeze the reports used at a decision. A correction starts a new reading."""
        who, subject, credibility, action = map(label, (who, subject, credibility, action))
        papers, letters = _distinct(editions), self._session.letters
        self._session.people._active(who)
        if not papers:
            raise ValueError("cite the reports used")
        roots = []
        for paper in papers:
            if who not in letters.recipients(paper) or letters.edition(paper).subject != subject:
                raise ValueError("use reports on this subject delivered to this observer")
            line = letters.lineage(paper)
            origin = next((p for p in reversed(line) if letters.edition(p).correction), line[0])
            if origin not in roots:
                roots.append(origin)
        result = Briefing(self._session.now, subject, papers, tuple(roots), credibility, action)
        self._briefings.setdefault(who, []).append(result)
        self._log("brief", who, subject, papers, credibility, action)
        return result

    def briefings(self, who) -> tuple[Briefing, ...]:
        return tuple(self._briefings.get(label(who), ()))

    def _terms(self, key, text: Compact, seats, *, opens=None, closes=None) -> Treaty:
        key, seats = label(key), tuple(seats)
        if key in self._drafts or not isinstance(text, Compact) or not text.places or not text.covers:
            raise ValueError("use a fresh key and specify where and to whom the terms apply")
        if not all(isinstance(s, Mandate) for s in seats) or len(seats) < 2:
            raise ValueError("supply mandates from at least two parties")
        _distinct(s.party for s in seats)
        c = self._session
        for s in seats:
            c.institutions.get(s.party)
            if s.motion:
                motion = c.courts.motion(s.motion)
                if (s.motion in self._motions or motion.polity != s.party
                        or motion.text != text.wording or motion.closed is not None):
                    raise ValueError("bind a fresh open motion to these exact terms before closure")
        for place in text.places:
            c.atlas.place(place)
        if text.channel and c.gates.get(text.channel).origin not in text.places:
            raise ValueError("include the point of departure in the grant")
        if set(text.requires).intersection(text.exceptions):
            raise ValueError("a condition cannot also exclude the case")
        start = c.now if opens is None else minutes(opens)
        end = None if closes is None else minutes(closes)
        if end is not None and end <= max(c.now, start):
            raise ValueError("allow some time to perform the agreement")
        return Treaty(text, seats, start, end)

    def draft(self, key, text: Compact, seats, *, opens=None, closes=None) -> Treaty:
        key = label(key)
        treaty = self._terms(key, text, seats, opens=opens, closes=closes)
        self._drafts[key] = treaty
        self._drafted_at[key] = self._session.now
        seats, start, end = treaty.seats, treaty.opens, treaty.closes
        for s in seats:
            if s.motion:
                self._motions[s.motion] = key
        self._seals[key] = {}
        self._inspections[key] = []
        self._log("draft", key, asdict(text), [asdict(s) for s in seats], start, end)
        return treaty

    def get(self, key) -> Treaty:
        return self._drafts[label(key)]

    def pending(self, key) -> tuple[str, ...]:
        key = label(key)
        return tuple(s.party for s in self.get(key).seats if s.party not in self._seals[key])

    def signatures(self, key) -> tuple[Signature, ...]:
        return tuple(self._seals[label(key)].values())

    def state(self, key) -> str:
        key = label(key)
        treaty, now = self.get(key), self._session.now
        if key in self._ended:
            return "ended"
        if treaty.closes is not None and now >= treaty.closes:
            return "expired"
        if self.pending(key):
            return "unsigned"
        return "waiting" if now < treaty.opens else "in force"

    def _seat(self, key, party):
        for seat in self.get(key).seats:
            if seat.party == party:
                return seat
        raise ValueError("this party has no seat")

    def _signatory(self, key, party, by):
        if self.state(key) != "unsigned" or party not in self.pending(key):
            raise ValueError("no signature outstanding here")
        c, seat = self._session, self._seat(key, party)
        c.institutions.require(party, by, seat.power)
        if seat.motion:
            motion = c.courts.motion(seat.motion)
            if not motion.passed or self._motions[seat.motion] != key:
                raise ValueError("this wording still needs the party's approval")

    def sign(self, key, party, *, by, basis) -> Signature:
        key, party, by, basis = map(label, (key, party, by, basis))
        self._signatory(key, party, by)
        sig = Signature(self._session.now, party, by, basis)
        self._seals[key][party] = sig
        self._log("sign", key, party, by, basis)
        return sig

    def between(self, *parties) -> tuple[str, ...]:
        """Live agreements including all named parties, even during a conflict."""
        names = set(_distinct(parties))
        return tuple(k for k, seals in self._seals.items()
                     if names <= seals.keys() and self.state(k) == "in force")

    def covers(self, key, place, subject, *, conditions=()) -> bool:
        """One item or person at a time, with facts established by the keeper."""
        place, subject = label(place), label(subject)
        self._session.atlas.place(place)
        text = self.get(key).text
        facts = set(_distinct(conditions))
        return (self.state(key) == "in force" and place in text.places
                and subject in text.covers and set(text.requires) <= facts
                and facts.isdisjoint(text.exceptions))

    def freight(self, key, subject, units, *, conditions=(), unit=None) -> PassagePreview | None:
        """Under a live cargo grant, can this load enter before the right expires?"""
        treaty = self.get(key)
        channel = treaty.text.channel
        if not channel:
            raise ValueError("this agreement names no gate")
        gates = self._session.gates
        if not self.covers(key, gates.get(channel).origin, subject, conditions=conditions):
            return None
        trip = gates.preview(channel, "cargo", units, unit=unit)
        if trip and (treaty.closes is None or trip.entry < treaty.closes):
            return trip
        return None

    def inspect(self, key, party, *, witness, evidence, finding, response) -> Inspection:
        """A later hearing can concern an expired compact. It cannot cause a transfer."""
        key, party, witness, evidence, finding, response = map(
            label, (key, party, witness, evidence, finding, response))
        self._seat(key, party)
        if self.pending(key) or self._session.now < self.get(key).opens:
            raise ValueError("no undertaking to inspect yet")
        self._session.people._active(witness)
        entry = Inspection(self._session.now, party, witness, evidence, finding, response)
        self._inspections[key].append(entry)
        self._log("inspect", key, party, witness, evidence, finding, response)
        return entry

    def record(self, key) -> tuple[Inspection, ...]:
        return tuple(self._inspections[label(key)])

    def end(self, key, party, *, by, basis) -> Signature:
        """Record an effective termination after the keeper resolves the exit terms."""
        key, party, by, basis = map(label, (key, party, by, basis))
        if self.state(key) != "in force":
            raise ValueError("expected a live agreement")
        self._session.institutions.require(party, by, self._seat(key, party).power)
        entry = Signature(self._session.now, party, by, basis)
        self._ended[key] = entry
        self._log("end", key, party, by, basis)
        return entry

    def termination(self, key) -> Signature | None:
        self.get(key)
        return self._ended.get(label(key))

    def commit(self, dispute, party, aim: WarAim, *, cause) -> Alignment:
        """A keeper records what actually moved one belligerent, including a revised aim."""
        dispute, party, cause = map(label, (dispute, party, cause))
        if not isinstance(aim, WarAim) or not self._session.institutions.active(party):
            raise ValueError("record a present party and its aims")
        change = Alignment(self._session.now, aim, cause)
        self._aims.setdefault((dispute, party), []).append(change)
        self._log("commit", dispute, party, asdict(aim), cause)
        return change

    def history(self, dispute, party) -> tuple[Alignment, ...]:
        return tuple(self._aims.get((label(dispute), label(party)), ()))

    def engaged(self, dispute) -> tuple[str, ...]:
        dispute = label(dispute)
        return tuple(p for (war, p), events in self._aims.items()
                     if war == dispute and not events[-1].settled)

    def withdraw(self, dispute, party, *, cause, agreement=None) -> Alignment:
        dispute, party, cause = map(label, (dispute, party, cause))
        if party not in self.engaged(dispute):
            raise ValueError("this party is outside the conflict")
        if agreement is not None:
            agreement = label(agreement)
            if agreement not in self.between(party):
                raise ValueError("only an active agreement binding this party can be cited")
        history = self._aims[dispute, party]
        entry = Alignment(self._session.now, history[-1].aim, cause, agreement or "unilateral")
        history.append(entry)
        self._log("withdraw", dispute, party, cause, agreement)
        return entry

    def _replay(self, event):
        match event:
            case ["brief", who, subject, papers, credibility, action]:
                self.brief(who, subject, papers, credibility=credibility, action=action)
            case ["draft", k, dict() as text, list() as seats, start, end]:
                self.draft(k, Compact(**text), [Mandate(**s) for s in seats],
                           opens=_exact(start), closes=_exact(end))
            case ["sign", k, party, who, basis]:
                self.sign(k, party, by=who, basis=basis)
            case ["inspect", k, party, who, proof, finding, response]:
                self.inspect(k, party, witness=who, evidence=proof, finding=finding,
                             response=response)
            case ["end", k, party, who, basis]:
                self.end(k, party, by=who, basis=basis)
            case ["commit", d, p, dict() as aim, cause]:
                self.commit(d, p, WarAim(**aim), cause=cause)
            case ["withdraw", d, p, cause, agreement]:
                self.withdraw(d, p, cause=cause, agreement=agreement)
            case _:
                raise ValueError("unknown diplomatic event")
