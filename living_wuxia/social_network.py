"""Keeper-only inspection of existing opinions and household recognition.

The graph is rebuilt from recorded views for each query. A path can suggest
whom to ask for an introduction. It conveys no trust, knowledge or consent.
"""

from collections import deque
from dataclasses import dataclass

from .geography import label
from .harvest import _count
from .households import Kinship
from .social import ChangeOfView


@dataclass(frozen=True, slots=True)
class Perspective:
    who: str
    toward: str
    history: tuple[ChangeOfView, ...]

    @property
    def standing(self) -> dict[str, str]:
        """Latest opinion on each aspect at the time of inspection."""
        return {entry.aspect: entry.view for entry in self.history}


@dataclass(frozen=True, slots=True)
class Pair:
    outward: Perspective
    inward: Perspective
    kin: tuple[Kinship, ...]

    @property
    def last_initiators(self) -> tuple[str, ...]:
        """Latest named initiator(s) of a change in either direction.

        The social book preserves ordering within each direction. Opposite
        directions at the same reference minute can have different initiators.
        """
        last = []
        for side in (self.outward, self.inward):
            entry = next((e for e in reversed(side.history) if e.initiated_by), None)
            if entry:
                last.append(entry)
        when = max((e.when for e in last), default=None)
        return tuple(sorted({e.initiated_by for e in last if e.when == when}))

    @property
    def last_initiator(self) -> str | None:
        """A single credited initiator when the records establish one."""
        names = self.last_initiators
        return names[0] if len(names) == 1 else None


@dataclass(frozen=True, slots=True)
class Link:
    who: str
    toward: str
    evidence: tuple[ChangeOfView, ...]
    reverse: tuple[ChangeOfView, ...]


@dataclass(frozen=True, slots=True)
class Route:
    links: tuple[Link, ...]

    @property
    def people(self) -> tuple[str, ...]:
        return (self.links[0].who, *(link.toward for link in self.links))


class SocialNetwork:
    """Read private ties without issuing news or changing anyone's opinion."""

    def __init__(self, session):
        self._session = session

    def pair(self, first, second, *, house=None) -> Pair:
        """Read both histories. Select a house for its current recognised ties only."""
        c = self._session
        first, second = c.social._pair(first, second)
        kin = ()
        if house is not None:
            kin = tuple(k for k in c.households.kin(house, first)
                        if second in (k.person, k.relative))
        return Pair(Perspective(first, second, c.social.history(first, second)),
                    Perspective(second, first, c.social.history(second, first)), kin)

    def _graph(self, aspect=None, view=None, mutual=False, active_only=False, incoming=False):
        if any(type(flag) is not bool for flag in (mutual, active_only, incoming)):
            raise ValueError("choose boolean contact filters")
        aspect = None if aspect is None else label(aspect)
        view = None if view is None else label(view)
        c = self._session
        matches = {}
        # Scan only recorded pairs, never the population or all possible pairs.
        for pair, history in c.social._views.items():
            if active_only and any(c.people.experience(p).state != "active" for p in pair):
                continue
            latest = {e.aspect: e for e in history if aspect is None or e.aspect == aspect}
            matches[pair] = {a: e for a, e in latest.items() if view is None or e.view == view}

        graph = {}
        for (who, toward), direct in matches.items():
            reverse = matches.get((toward, who), {})
            aspects = sorted(direct.keys() & reverse.keys() if mutual else direct)
            if not aspects:
                continue
            link = Link(who, toward, tuple(direct[a] for a in aspects),
                        tuple(reverse[a] for a in aspects) if mutual else ())
            origin, end = (toward, who) if incoming else (who, toward)
            graph.setdefault(origin, {})[end] = link
        return graph

    def contacts(self, person, *, aspect=None, view=None, mutual=False, incoming=False,
                 active_only=False) -> tuple[str, ...]:
        """Return sorted IDs with matching current views from this person or toward them.

        Mutual requires both directions to match on the same aspect. Specify a
        view to require agreement about its value. Active filters life state
        only. Distance, availability and willingness remain separate questions.
        """
        person = self._session.social._person(person)
        graph = self._graph(aspect, view, mutual, active_only, incoming)
        return tuple(sorted(graph.get(person, ())))

    def common(self, first, second, *, aspect=None, view=None, mutual=False, incoming=False,
               active_only=False) -> tuple[str, ...]:
        """Intersect the two people's contacts under the same directional filters."""
        first, second = self._session.social._pair(first, second)
        graph = self._graph(aspect, view, mutual, active_only, incoming)
        return tuple(sorted(set(graph.get(first, ())).intersection(graph.get(second, ()))))

    def route(self, first, second, *, max_hops, aspect=None, view=None, mutual=False,
              active_only=True) -> Route | None:
        """Find one shortest directed path of at most max_hops links, or None.

        Use the same filters as contacts, defaulting to active people here.
        Ties use person IDs for reproducibility. Inspect each link's current
        evidence and, when mutual is required, its matching reverse evidence.
        """
        first, second = self._session.social._pair(first, second)
        limit = _count(max_hops)
        graph = self._graph(aspect, view, mutual, active_only)
        queue = deque([(first, 0)])
        reached = {first: None}
        while queue:
            who, depth = queue.popleft()
            if depth == limit:
                continue
            for other in sorted(graph.get(who, ())):
                if other in reached:
                    continue
                reached[other] = graph[who][other]
                if other == second:
                    path = []
                    while other != first:
                        path.append(reached[other])
                        other = path[-1].who
                    return Route(tuple(reversed(path)))
                queue.append((other, depth + 1))
        return None
