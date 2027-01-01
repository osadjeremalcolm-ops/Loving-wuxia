"""XVI.4 · Retrieve a short history from a single witness's delivered accounts."""

from __future__ import annotations

from bisect import bisect_left
from dataclasses import dataclass
from heapq import merge
from itertools import groupby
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


def _intersection(left, right):
    """Probe the shorter posting list. A familiar subject can span many years."""
    if len(left) > len(right):
        left, right = right, left
    for pos in left:
        i = bisect_left(right, pos)
        if i < len(right) and right[i] == pos:
            yield pos


def _select(groups, limit):
    if not groups:
        return (), 0
    if len(groups) == 1:
        group, = groups
        return group[-limit:], max(0, len(group) - limit)
    # Reserve one place per subject where possible. A busy conversation
    # about a sword should not erase the older promise to its smith.
    newest = {group[-1] for group in groups}
    selected = set(sorted(newest)[-limit:])
    count = 0
    for pos, _ in groupby(merge(*(reversed(group) for group in groups), reverse=True)):
        count += 1
        if len(selected) < limit:
            selected.add(pos)
    return sorted(selected), count - len(selected)


def recall(c, observer, subjects=(), *, limit=6, partner=None):
    """Return selected receipts in delivery order, even within the same minute.

    Empty subjects recall recent accounts across all topics. A partner filter
    selects only speech independently recognised by the observer. A familiar
    voice label, another listener's recognition and the keeper's casting notes
    supply no such evidence.
    """
    observer, subjects, limit = label(observer), _distinct(subjects), _count(limit)
    accounts = c._accounts.get(observer, ())
    topics = c.scenes._topics.get(observer, {})
    groups = [topics[s] for s in subjects if s in topics]
    if partner is not None:
        heard = c.scenes._recognised.get((observer, label(partner)), ())
        groups = [tuple(_intersection(group, heard)) for group in groups] if subjects else [heard]
    elif not subjects:
        groups = [range(len(accounts))]
    positions, omitted = _select([g for g in groups if g], limit)
    own = c.scenes._outgoing.get(observer, ())
    return Recall(tuple(Recollection(accounts[i], i in own) for i in positions), omitted)
