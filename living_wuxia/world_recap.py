"""A keeper's ledger of delegated work and a listener's separate account.

Both views are derived. Reading either changes no clocks, knowledge, decisions
or saved files. Minute bounds include both ends. A mark instead cuts after the
last entry recorded so far, including when two decisions share a minute.
"""

from bisect import bisect_left, bisect_right
from dataclasses import dataclass
from fractions import Fraction

from . import background as bg
from .geography import label
from .routes import minutes


@dataclass(frozen=True, slots=True)
class Mark:
    """A position in one history. Reuse on the same branch, including after a reload."""

    when: Fraction
    position: int
    observer: str | None


@dataclass(frozen=True, slots=True)
class Entry:
    decision: bg.Decision
    world: str
    place: str
    owner: str | None
    participants: tuple[str, ...]
    aim: str
    system: str
    causes: tuple[str, ...]
    credited: bool


@dataclass(frozen=True, slots=True)
class Activity:
    """Totals within this slice. Credit means progress on the preferred action."""

    key: str
    revision: int
    system: str
    owner: str | None
    place: str
    first: Fraction
    last: Fraction
    attempts: int
    actions: int
    credits: int
    reviews: int


@dataclass(frozen=True, slots=True)
class Recap:
    start: Fraction
    end: Fraction
    entries: tuple[Entry, ...]
    groups: tuple[Activity, ...]
    pending: tuple[str, ...]

    def by_system(self):
        """Group work by field without changing the chronology in entries."""
        fields = {}
        for row in self.groups:
            fields.setdefault(row.system, []).append(row)
        return {name: tuple(rows) for name, rows in fields.items()}


_SYSTEMS = {
    kind: name
    for name, kinds in (
        ("cultivation", (*bg.CAREERS, *bg._PRACTICE)),
        ("observation", bg.OBSERVERS),
        ("water", bg.WATER),
        ("society", (bg.Invite, *bg.NEWS, *bg._ENCOUNTERS)),
        ("organisations", bg._COLLECTIVE),
        ("exploration", bg._ADVENTURES),
        ("commerce", (*bg.TRADE, *bg._COMMERCE)),
        ("statecraft", (*bg.CONFLICTS, *bg._POLITICS)),
        ("ecology", (*bg._WILD, bg.Disturbance, bg.Recover, bg.Bloom, bg.Weathering)),
        ("families", (*bg._LINEAGE, bg.Birth, bg.Development, bg.Passing)),
    )
    for kind in kinds
}


def _groups(entries):
    buckets = {}
    for entry in entries:
        d = entry.decision
        buckets.setdefault((d.key, d.revision, entry.system), []).append(entry)
    for (key, revision, system), rows in buckets.items():
        first = rows[0]
        yield Activity(key, revision, system, first.owner, first.place, first.decision.when,
                       rows[-1].decision.when, len(rows),
                       sum(row.decision.choice.action is not None for row in rows),
                       sum(row.credited for row in rows),
                       sum(row.decision.review is not None for row in rows))


def _bounds(since, until, observer, size, now):
    def bound(value, default):
        if isinstance(value, Mark):
            if (observer != value.observer or type(value.position) is not int
                    or not 0 <= value.position <= size):
                raise ValueError("use a mark from this history and viewpoint")
            return minutes(value.when), value.position
        return (default if value is None else minutes(value)), None

    start, left = bound(since, Fraction())
    end, right = bound(until, now)
    if start > end or end > now or (left is not None and right is not None and left > right):
        raise ValueError("choose an ordered interval of recorded time")
    return start, end, left, right


class WorldRecap:
    def __init__(self, session):
        self._session = session
        self._through = 0
        self._counts = {}
        self._entries = []
        self._positions = []
        self._answers = {}

    def mark(self, observer=None):
        """Use a separate mark for each listener. Private work leaves no trace in theirs."""
        c = self._session
        if observer is None:
            return Mark(c.now, len(c._journal), None)
        observer = label(observer)
        return Mark(c.now, len(c._accounts.get(observer, ())), observer)

    def observer(self, person, since=None, *, until=None):
        """Only incoming accounts, in receipt order. No plans, private causes or own speech."""
        c, person = self._session, label(person)
        receipts = c._accounts.get(person, ())
        start, end, left, right = _bounds(since, until, person, len(receipts), c.now)
        if left is None:
            left = bisect_left(receipts, start, key=lambda a: a.received)
        if right is None:
            right = bisect_right(receipts, end, key=lambda a: a.received)
        own = c.scenes._outgoing.get(person, ())
        return tuple(receipts[i] for i in range(left, right) if i not in own)

    def _entry(self, key, index):
        c = self._session
        decisions = c.background._decisions[key]
        d = decisions[index]
        previous = decisions[index - 1] if index else None
        base = previous.successes if previous and previous.revision == d.revision else 0
        owner, participants = None, ()
        world = c.intervals.get(key).world
        if key in c.background._plans:
            revision = c.background._plans[key][d.revision - 1]
            owner, plan = revision.owner, revision.ambition
            place, aim = plan.place, plan.aim
            if reflections := c.personality._history.get(key):
                aim = reflections[index].aim or aim
            action = d.choice.action or plan.options[0]
            contact = revision.contacts[d.choice.index] if d.choice.index is not None else None
            if isinstance(d.choice.action, bg.Scout):
                contact = c.groups.invitation(d.event).listener
            elif isinstance(d.choice.action, bg.Shop):
                # The cheapest stall can differ from the planned preference.
                # Check the completed sale, never the competing sellers' claims.
                sales = c.commerce._sales.get(action.market, ())
                start = bisect_left(sales, d.when, key=lambda sale: sale.when)
                end = bisect_right(sales, d.when, key=lambda sale: sale.when)
                contact = next((s.seller for s in sales[start:end] if s.share == d.event), None)
            participants = (owner, contact) if contact else (owner,)
        elif key in c.lineages._plans:
            row = c.lineages.get(key)
            place, aim, action = row.place, row.reason, row.change
            participants = (action.person, *getattr(action, "parents", ()))
        else:
            row = c.ecology.get(key)
            place, aim, action = c.wilds.member(row.member).place, row.reason, row.change
        return Entry(d, world, place, owner, participants, aim, _SYSTEMS.get(type(action), "world"),
                     c.simulation.cause(key), d.successes > base)

    def _refresh(self):
        """Index new decisions in actual execution order, including manually ordered ties."""
        journal = self._session._journal
        while self._through < len(journal):
            event = journal[self._through]
            if event[:2] == ["background", "act"]:
                key = event[2]
                # A keeper may resolve a missed appointment by hand. Its occurrence
                # number need not be the index of an autonomous decision.
                index = self._counts.get(key, 0)
                self._entries.append(self._entry(key, index))
                self._positions.append(self._through + 1)
                self._counts[key] = index + 1
            elif event[:2] == ["requests", "reply"] and event[2]["decision"] != "ask":
                self._answers[event[2]["review"]] = self._through + 1
            elif event[:2] == ["interval", "resolve"] and event[2].startswith("review/"):
                self._answers[event[2]] = self._through + 1
            self._through += 1

    def keeper(self, since=None, *, until=None, participant=None, place=None, system=None):
        """Private decisions at the planned site, optionally restricted to named parties.

        Participants include the actor, a chosen option's bound contact, the actual
        recruit or seller and subjects of life events. Unchosen contacts are omitted.
        Pending lists unanswered reviews raised by these decisions as of the cut.
        """
        c = self._session
        start, end, left, right = _bounds(since, until, None, len(c._journal), c.now)
        if participant is not None:
            participant = label(participant)
        if place is not None:
            place = label(place)
            c.atlas.place(place)
        if system is not None:
            system = label(system)
        self._refresh()
        lo = (bisect_right(self._positions, left) if left is not None else
              bisect_left(self._entries, start, key=lambda e: e.decision.when))
        hi = (bisect_right(self._positions, right) if right is not None else
              bisect_right(self._entries, end, key=lambda e: e.decision.when))
        rows = tuple(row for row in self._entries[lo:hi]
                     if (participant is None or participant in row.participants)
                     and (place is None or place == row.place)
                     and (system is None or system == row.system))
        pending = []
        for row in rows:
            review = row.decision.review
            if not review:
                continue
            answered = self._answers.get(review)
            if (answered is None or (right is not None and answered > right)
                    or c.intervals.history(review)[0].when > end):
                pending.append(review)
        return Recap(start, end, rows, tuple(_groups(rows)), tuple(pending))
