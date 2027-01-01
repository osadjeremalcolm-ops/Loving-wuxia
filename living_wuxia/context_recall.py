"""XVI.4 · Retrieve a short history from a single witness's delivered accounts."""

from __future__ import annotations

from dataclasses import dataclass
from heapq import merge
from itertools import groupby, islice
from typing import TYPE_CHECKING

from .geography import label
from .harvest import _count
from .training import _distinct

if TYPE_CHECKING:
    from .chronicle import Account


@dataclass(frozen=True, slots=True)
class Recollection:
    account: Account
    outgoing: bool

    def render(self):
        source = "Own words" if self.outgoing else self.account.source
        return f"{source} — {self.account.statement}"


@dataclass(frozen=True, slots=True)
class Recall:
    entries: tuple[Recollection, ...]
    omitted: int

    def lines(self):
        rows = tuple(entry.render() for entry in self.entries)
        if not self.omitted:
            return rows
        noun = "account" if self.omitted == 1 else "accounts"
        return (*rows, f"{self.omitted} more {noun} in memory.")

    def render(self):
        return "\n".join(self.lines())


class Topics(dict):
    """Posting lists for one witness, or one witness and a recognised speaker.

    The overlap tallies let us count a report once even when it mentions
    several requested subjects. Ordinary single-subject reports need no tally.
    """

    __slots__ = ("latest", "overlaps")

    def __init__(self):
        super().__init__()
        self.latest = ()
        self.overlaps = {}

    def add(self, position, topics):
        self.latest = topics
        for topic in topics:
            self.setdefault(topic, []).append(position)
            if len(topics) > 1:
                counts = self.overlaps.setdefault(topic, {})
                counts[topics] = counts.get(topics, 0) + 1

    def copy(self):
        other = Topics()
        other.latest = self.latest
        other.update((k, items.copy()) for k, items in self.items())
        other.overlaps = {k: counts.copy() for k, counts in self.overlaps.items()}
        return other

    def select(self, subjects, limit):
        present = [s for s in subjects if s in self]
        if not present:
            return (), 0
        if len(present) == 1:
            postings = self[present[0]]
            return postings[-limit:], max(0, len(postings) - limit)
        # Count the busiest subject in full. Add only reports not already
        # counted, looking at combinations within the remaining subjects.
        present.sort(key=lambda s: len(self[s]), reverse=True)
        previous = set()
        total = 0
        for s in present:
            total += len(self[s])
            if previous and s in self.overlaps:
                total -= sum(n for tags, n in self.overlaps[s].items()
                             if not previous.isdisjoint(tags))
            previous.add(s)
        # Keep a place for each topic's last report before filling the tail.
        selected = set(sorted({self[s][-1] for s in present})[-limit:])
        if len(selected) < limit:
            for pos in _newest(self, present):
                selected.add(pos)
                if len(selected) == limit:
                    break
        return sorted(selected), total - len(selected)


def _newest(index, subjects):
    groups = (reversed(index[s]) for s in subjects if s in index)
    for position, _ in groupby(merge(*groups, reverse=True)):
        yield position


def recent(index, subjects, limit):
    """A portrayal takes the latest entries in delivery order, without topic quotas."""
    if len(subjects) == 1:
        group = index.get(subjects[0], ())
        return group if limit is None else group[-limit:]
    return reversed(tuple(islice(_newest(index, subjects), limit)))


def recall(c, observer, subjects=(), *, limit=6, partner=None):
    """Return selected receipts in delivery order, even within the same minute.

    Empty subjects recall recent accounts across all topics. A partner filter
    selects only speech independently recognised by the observer. A familiar
    voice label, another listener's recognition and the keeper's casting notes
    supply no such evidence.
    """
    observer, subjects, limit = label(observer), _distinct(subjects), _count(limit)
    accounts = c._accounts.get(observer, ())
    scenes = c.scenes
    if partner is None:
        index = scenes._topics.get(observer)
        all_positions = range(len(accounts))
    else:
        key = observer, label(partner)
        index = scenes._recognised_topics.get(key)
        all_positions = scenes._recognised.get(key, ())
    if not subjects:
        positions, omitted = all_positions[-limit:], max(0, len(all_positions) - limit)
    elif index:
        positions, omitted = index.select(subjects, limit)
    else:
        positions, omitted = (), 0
    own = c.scenes._outgoing.get(observer, ())
    return Recall(tuple(Recollection(accounts[i], i in own) for i in positions), omitted)
