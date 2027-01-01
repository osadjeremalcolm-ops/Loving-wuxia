"""XV.2–4 and 11. A need can change or disappear while its story is on the road."""

from dataclasses import asdict, dataclass
from fractions import Fraction

from .geography import label
from .harvest import _count, _exact
from .identity import _Record
from .routes import minutes


@dataclass(frozen=True, slots=True)
class Opportunity(_Record):
    place: str
    source: str
    cause: str
    purpose: str
    obstacle: str
    subject: str
    agreement: str = ""


@dataclass(frozen=True, slots=True)
class Prospect:
    when: Fraction
    local: Fraction
    offer: Opportunity
    opens: Fraction
    closes: Fraction | None
    places: int | None
    previous: str | None


@dataclass(frozen=True, slots=True)
class Interest:
    when: Fraction
    observer: str
    received: Fraction
    source: str
    statement: str
    intent: str
    belief: str


@dataclass(frozen=True, slots=True)
class Encounter:
    when: Fraction
    local: Fraction
    body: str
    observer: str
    approach: str
    outcome: str
    accepted: bool
    state: str


@dataclass(frozen=True, slots=True)
class Closure:
    when: Fraction
    local: Fraction
    cause: str


class Leads:
    """GM-only opportunities. No one hears, accepts or receives a reward by registration."""

    def __init__(self, session):
        self._session = session
        self._offers: dict[str, Prospect] = {}
        self._choices: dict[str, list[Interest]] = {}
        self._meetings: dict[str, list[Encounter]] = {}
        self._closed: dict[str, Closure] = {}

    def _log(self, *event):
        self._session._journal.append(["lead", *event])

    def _now(self, offer):
        c = self._session
        return c.reading(c.atlas.place(offer.place).world)

    def offer(self, key, need: Opportunity, *, opens=None, closes=None, places=None,
              previous=None) -> Prospect:
        key = label(key)
        if key in self._offers or key in self._session.adventures._waiting or not isinstance(need, Opportunity):
            raise ValueError("use a new key for a changed opportunity")
        if previous is not None:
            previous = label(previous)
            self.get(previous)
        if need.agreement:
            self._session.social.proposal(need.agreement)
        now = self._now(need)
        opens = now if opens is None else minutes(opens)
        if closes is not None and (closes := minutes(closes)) <= opens:
            raise ValueError("empty opening interval")
        if places is not None:
            _count(places)
        row = Prospect(self._session.now, now, need, opens, closes, places, previous)
        self._offers[key] = row
        self._choices[key], self._meetings[key] = [], []
        self._log("offer", key, asdict(need), opens, closes, places, previous)
        return row

    def get(self, key) -> Prospect:
        return self._offers[label(key)]

    def lineage(self, key):
        branch = []
        key = label(key)
        while key is not None:
            branch.append(key)
            key = self.get(key).previous
        return tuple(reversed(branch))

    def interest(self, key, observer, *, index, belief, intent) -> Interest:
        """Index the observer's actual account under the neutral subject, starting at zero."""
        key, observer, belief, intent = map(label, (key, observer, belief, intent))
        c = self._session
        c.people._active(observer)
        reports = c.known(observer, self.get(key).offer.subject)
        if _count(index, zero=True) >= len(reports):
            raise ValueError("this observer has not received the cited report")
        report = reports[index]
        row = Interest(c.now, observer, report.received, report.source, report.statement,
                       intent, belief)
        self._choices[key].append(row)
        self._log("interest", key, observer, index, belief, intent)
        return row

    def choices(self, key, observer=None):
        observer = None if observer is None else label(observer)
        return tuple(i for i in self._choices[label(key)]
                     if observer is None or i.observer == observer)

    def meetings(self, key):
        return tuple(self._meetings[label(key)])

    def accepted(self, key):
        return frozenset(m.observer for m in self.meetings(key) if m.accepted)

    def state(self, key) -> str:
        key = label(key)
        p = self.get(key)
        if key in self._closed:
            return "closed"
        if p.places is not None and len(self.accepted(key)) >= p.places:
            return "filled"
        now = self._now(p.offer)
        if p.closes is not None and now >= p.closes:
            return "expired"
        return "early" if now < p.opens else "open"

    def encounter(self, key, body, *, approach, outcome, accepted=False) -> Encounter:
        """Record a resolved local event, including a chance encounter or a late arrival."""
        key, body, approach, outcome = map(label, (key, body, approach, outcome))
        if type(accepted) is not bool:
            raise TypeError("specify whether this person took a place")
        c, need, state = self._session, self.get(key).offer, self.state(key)
        c.harvest._present(body, need.place)
        who = c.people.owner(body)
        if accepted:
            if state != "open" or who in self.accepted(key):
                raise ValueError("no available place for this person")
            if need.agreement and (not c.social.agreed(need.agreement)
                                   or who not in c.social.proposal(need.agreement).participants):
                raise ValueError("the arrangement needs the participants' agreement")
        row = Encounter(c.now, self._now(need), body, who, approach, outcome, accepted, state)
        self._meetings[key].append(row)
        self._log("encounter", key, body, approach, outcome, accepted)
        return row

    def close(self, key, *, cause) -> Closure:
        key, cause = label(key), label(cause)
        if self.state(key) not in ("open", "early"):
            raise ValueError("this opening has already ended")
        row = Closure(self._session.now, self._now(self.get(key).offer), cause)
        self._closed[key] = row
        self._log("close", key, cause)
        return row

    def closure(self, key):
        self.get(key)
        return self._closed.get(label(key))

    def _replay(self, event):
        match event:
            case ["offer", key, dict() as need, start, end, count, previous]:
                self.offer(key, Opportunity(**need), opens=_exact(start), closes=_exact(end),
                           places=count, previous=previous)
            case ["interest", key, who, index, belief, intent]:
                self.interest(key, who, index=index, belief=belief, intent=intent)
            case ["encounter", key, body, approach, outcome, accepted]:
                self.encounter(key, body, approach=approach, outcome=outcome, accepted=accepted)
            case ["close", key, cause]:
                self.close(key, cause=cause)
            case _:
                raise ValueError("unknown lead event")
