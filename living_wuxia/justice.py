"""XIV.5 and 15. One incident can generate several independent proceedings.

Each court takes its own evidence. A new hearing can alter the amount due.
Prior transfers remain real even if a judge later orders the money back.
"""

from dataclasses import asdict, dataclass
from fractions import Fraction

from .geography import label
from .harvest import _count
from .identity import _Record
from .training import _distinct


@dataclass(frozen=True, slots=True)
class Suit(_Record):
    incident: str
    place: str
    forum: str
    claimant: str
    respondent: str
    rule: str
    standard: str
    petition: str
    defence: str
    appeal: str = ""
    power: str = "judge"
    enforcement: str = "execute"


@dataclass(frozen=True, slots=True)
class Exhibit:
    when: Fraction
    forum: str
    heard: Fraction
    recipient: str
    subject: str
    source: str
    statement: str
    question: str
    limits: str
    admitted: bool


@dataclass(frozen=True, slots=True)
class Verdict:
    when: Fraction
    forum: str
    by: str
    based_on: tuple[str, ...]
    finding: str
    reason: str
    award: int
    order: str


@dataclass(frozen=True, slots=True)
class Execution:
    when: Fraction
    verdict: int
    by: str
    result: str
    paid: int      # Net toward the claimant, negative for a refund
    performed: bool


class Justice:
    def __init__(self, session):
        self._session = session
        self._suits: dict[str, Suit] = {}
        self._files: dict[str, dict[str, Exhibit]] = {}
        self._decisions: dict[str, list[Verdict]] = {}
        self._appeals: dict[str, tuple[Fraction, str, str]] = {}
        self._execution: dict[str, list[Execution]] = {}

    def _log(self, *event):
        self._session._journal.append(["justice", *event])

    def file(self, key, suit: Suit) -> Suit:
        key = label(key)
        if key in self._suits or not isinstance(suit, Suit) or suit.claimant == suit.respondent:
            raise ValueError("use a fresh key and distinct parties")
        c = self._session
        c.atlas.place(suit.place)
        if not c.institutions.active(suit.forum):
            raise ValueError("the forum must be able to hear the case")
        if suit.appeal:
            c.institutions.get(suit.appeal)
        self._suits[key] = suit
        self._files[key] = {}
        self._decisions[key] = []
        self._execution[key] = []
        self._log("file", key, asdict(suit))
        return suit

    def get(self, key) -> Suit:
        return self._suits[label(key)]

    def related(self, incident) -> tuple[str, ...]:
        incident = label(incident)
        return tuple(k for k, s in self._suits.items() if s.incident == incident)

    def decisions(self, key) -> tuple[Verdict, ...]:
        return tuple(self._decisions[label(key)])

    def petition(self, key):
        self.get(key)
        return self._appeals.get(label(key))

    def _hearing(self, key):
        suit = self.get(key)
        if len(self._decisions[key]) > int(key in self._appeals):
            raise ValueError("the hearing has ended")
        return suit.appeal if key in self._appeals else suit.forum

    def _check_exhibit(self, key, name, recipient):
        forum = self._hearing(key)
        if name in self._files[key]:
            raise ValueError("use a new exhibit")
        self._session.institutions.require(forum, recipient, self.get(key).power)
        return forum

    def enter(self, key, name, *, recipient, subject, index, question, limits, admitted) -> Exhibit:
        """Index one particular account under its neutral subject, starting at zero."""
        key, name, recipient, subject, question, limits = map(
            label, (key, name, recipient, subject, question, limits))
        forum = self._check_exhibit(key, name, recipient)
        if type(admitted) is not bool:
            raise ValueError("decide admissibility")
        c = self._session
        accounts = c.known(recipient, subject)
        if _count(index, zero=True) >= len(accounts):
            raise ValueError("bring that account before this judge first")
        a = accounts[index]
        exhibit = Exhibit(c.now, forum, a.received, recipient, subject, a.source,
                          a.statement, question, limits, admitted)
        self._files[key][name] = exhibit
        self._log("enter", key, name, recipient, subject, index, question, limits, admitted)
        return exhibit

    def exhibit(self, key, name) -> Exhibit:
        return self._files[label(key)][label(name)]

    def decide(self, key, *, by, finding, reason, based_on=(), award=0, order="") -> Verdict:
        """The award is the new total. The order is any outstanding action in kind."""
        key, by, finding, reason = map(label, (key, by, finding, reason))
        forum, basis = self._hearing(key), _distinct(based_on)
        self._session.institutions.require(forum, by, self.get(key).power)
        for item in basis:
            proof = self.exhibit(key, item)
            if not proof.admitted or proof.forum != forum or proof.recipient != by:
                raise ValueError("hear and admit the evidence in this forum first")
        entry = Verdict(self._session.now, forum, by, basis, finding, reason,
                        _count(award, zero=True), label(order) if order != "" else "")
        self._decisions[key].append(entry)
        self._log("decide", key, by, finding, reason, basis, award, entry.order)
        return entry

    def appeal(self, key, *, by, grounds):
        """Use when review is granted with a stay, including after partial execution."""
        key, by, grounds = map(label, (key, by, grounds))
        s = self.get(key)
        if (not s.appeal or by not in (s.claimant, s.respondent) or not self._decisions[key]
                or key in self._appeals or not self._session.institutions.active(s.appeal)):
            raise ValueError("no such avenue of appeal")
        self._appeals[key] = (self._session.now, by, grounds)
        self._log("appeal", key, by, grounds)

    def actions(self, key) -> tuple[Execution, ...]:
        return tuple(self._execution[label(key)])

    def due(self, key) -> int | None:
        """None while undecided or stayed. A negative amount means restitution is due."""
        key = label(key)
        decisions = self.decisions(key)
        if len(decisions) <= int(key in self._appeals):
            return None
        return decisions[-1].award - sum(e.paid for e in self.actions(key))

    def outstanding(self, key) -> str | None:
        if self.due(key) is None:
            return None
        decisions = self.decisions(key)
        if any(e.verdict == len(decisions) and e.performed for e in self.actions(key)):
            return None
        return decisions[-1].order or None

    def execute(self, key, *, by, result, amount=0, performed=False) -> Execution:
        """Record an actual attempt, including a fruitless visit. Amount is unsigned."""
        key, by, result = map(label, (key, by, result))
        suit, due = self.get(key), self.due(key)
        if due is None or _count(amount, zero=True) > abs(due):
            raise ValueError("no enforceable award for this amount")
        task = self.outstanding(key)
        if type(performed) is not bool or ((performed or not due) and not task):
            raise ValueError("no outstanding act in kind")
        c, decisions = self._session, self.decisions(key)
        c.institutions.require(decisions[-1].forum, by, suit.enforcement)
        payer, recipient = suit.respondent, suit.claimant
        if due < 0:
            payer, recipient = recipient, payer
        if amount:
            c.markets._pay(payer, recipient, amount, result)
        entry = Execution(c.now, len(decisions), by, result, amount if due >= 0 else -amount,
                          performed)
        self._execution[key].append(entry)
        self._log("execute", key, by, result, amount, performed)
        return entry

    def _replay(self, event):
        match event:
            case ["file", key, dict() as suit]:
                self.file(key, Suit(**suit))
            case ["enter", key, name, who, subject, i, question, limits, accepted]:
                self.enter(key, name, recipient=who, subject=subject, index=i, question=question,
                           limits=limits, admitted=accepted)
            case ["decide", key, who, finding, reason, items, award, order]:
                self.decide(key, by=who, finding=finding, reason=reason, based_on=items,
                            award=award, order=order)
            case ["appeal", key, who, grounds]:
                self.appeal(key, by=who, grounds=grounds)
            case ["execute", key, who, result, amount, done]:
                self.execute(key, by=who, result=result, amount=amount, performed=done)
            case _:
                raise ValueError("unknown judicial event")
