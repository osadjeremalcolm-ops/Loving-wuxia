"""XV.1–5. Local fieldwork against the evidence that remains at the end of a search."""

from dataclasses import KW_ONLY, dataclass

from .background_careers import _occupied
from .background_news import _latest
from .geography import _fields, label
from .harvest import _count
from .routines import Routine
from .training import _distinct


@dataclass(frozen=True, slots=True)
class Search:
    """The keeper names the ground covered, including possible future signs.

    A repeated plan needs a different approach or a fresh account. The arrival
    of a hidden trace can change what a search finds, never who wants to look.
    """

    subject: str
    method: str
    minutes: int
    senses: tuple[str, ...]
    examined: tuple[str, ...] = ()
    _: KW_ONLY
    context: tuple[str, ...] = ()
    after: str = ""
    source: str = ""
    statement: str = ""
    pool: str = ""
    cost: int = 0

    def __post_init__(self):
        _fields(self, required=("subject", "method"))
        for name in ("senses", "examined", "context"):
            object.__setattr__(self, name, _distinct(getattr(self, name)))
        for name in ("after", "source", "pool"):
            if (value := getattr(self, name)) != "":
                object.__setattr__(self, name, label(value))
        if self.statement != "":
            label(self.statement)  # Preserve the original words exactly.
        if not self.senses:
            raise ValueError("identify a sense the searcher can use")
        if (self.source or self.statement) and not self.after:
            raise ValueError("identify the subject of the triggering account")
        _count(self.minutes)
        _count(self.cost, zero=True)
        if bool(self.pool) != bool(self.cost):
            raise ValueError("name a reserve and its cost together")

    def validate(self, c, body, place):
        if self.pool and c.reserves.get(body, self.pool).innate:
            raise ValueError("deliberate loss of innate essence requires a separate ruling")
        for key in self.examined:
            if key in c.traces._marks and c.traces.get(key).site != place:
                raise ValueError("limit the search to local ground")

    def _visits(self, c, owner):
        return c.traces.visits(owner, self.subject)

    def _start(self, c, owner, place):
        """Earliest start based on this person's experience. No peek at the ground."""
        prior = next((row for row in reversed(self._visits(c, owner))
                      if row.site == place and row.method == self.method
                      and set(row.senses) == set(self.senses)
                      and set(row.context) == set(self.context)), None)
        if not self.after:
            return 0 if prior is None else None
        _, report = _latest(c, owner, self.after)
        if (not report or (self.source and self.source != report.source)
                or (self.statement and self.statement != report.statement)
                or (prior and report.received <= prior.when)):
            return None
        return report.received

    def prompt(self, c, owner):
        for body in c.people.mind(owner).focus:
            since = self._start(c, owner, c.atlas.position(body))
            if since is not None:
                if self.after:
                    return f"{owner} received an account of {self.after} at {since}."
                return f"{owner} wants to try {self.method}."
        return ""

    def blocked(self, c, body, place, protected):
        owner = c.people.owner(body)
        if owner in protected:
            return "This person decides where to look."
        since = self._start(c, owner, place)
        if since is None:
            return "Need a fresh lead or another method of examination."
        if (not c.people.mind(owner).can_sense(body)
                or not set(self.senses) <= set(c.people.body(body).senses)):
            return "The searcher cannot use these senses."
        try:
            c.harvest._present(body, place)
            uses = dict.fromkeys(("search", self.method, *self.senses))
            capable = c.endurance.usable_since(body, *uses)
            if self.pool:
                c.reserves.check(body, {self.pool: self.cost})
        except ValueError as exc:
            return str(exc)
        world = c.atlas.place(place).world
        since = max(since, c.atlas.arrived(body), capable)
        if c.reading(world) - c.history.reading_at(world, since) < self.minutes:
            return "Too little time here for a complete search."
        if _occupied(c, owner, place, self.minutes):
            return "Another duty overlaps the search."
        return ""

    def _observe(self, c, body, examined):
        visit = c.traces.search(body, self.subject, method=self.method, senses=self.senses,
                                examined=examined, context=self.context)
        return f"Found {len(visit.found)} perceptible signs."

    def apply(self, c, body, place, key, reason):
        if issue := self.blocked(c, body, place, c.background.protected()):
            raise ValueError(issue)
        key, reason = label(key), label(reason)
        owner = c.people.owner(body)
        world = c.atlas.place(place).world
        # A prospective sign may never have appeared. Its absence reveals no
        # private cause and saves the searcher neither time nor energy.
        examined = tuple(k for k in self.examined
                         if k in c.traces._marks and c.traces.get(k).site == place)
        # The scheduled minute is the END of the bout. The calendar owns its
        # debit. Asking traces.search to advance the clock too would pay twice.
        c.calendar.add(f"background/search/{key}", Routine(
            world, self.method, c.reading(world) - self.minutes, self.minutes,
            place=place, participants=(owner,)))
        if self.pool:
            c.reserves.spend(body, {self.pool: self.cost}, reason=reason)
        result = self._observe(c, body, examined)
        return f"{owner} spent {self.minutes} minutes on {self.method}. {result}"


@dataclass(frozen=True, slots=True, kw_only=True)
class Survey(Search):
    """Test a particular local question. Wider reach needs its own live demonstration."""

    kind: str
    target: str
    extent: str
    basis: str
    decisive: bool = False

    def __post_init__(self):
        super(Survey, self).__post_init__()
        _fields(self, required=("kind", "target", "extent", "basis"))
        if type(self.decisive) is not bool:
            raise TypeError("decide whether the method settles the question")

    def validate(self, c, body, place):
        super(Survey, self).validate(c, body, place)
        c.surveys._where(self.kind, self.target)

    def _visits(self, c, owner):
        return tuple(row.search for row in c.surveys.findings(owner, self.subject)
                     if (row.kind, row.target, row.extent) == (self.kind, self.target, self.extent))

    def claims(self, c, body, place):
        if self.kind == "body":
            who = c.people._owners.get(self.target)
            return (f"person/{who}",) if who else ()
        return (f"{self.kind}/{self.target}",) if self.kind in ("ware", "lot") else ()

    def blocked(self, c, body, place, protected):
        if issue := super(Survey, self).blocked(c, body, place, protected):
            return issue
        try:
            c.surveys._where(self.kind, self.target)
        except (KeyError, ValueError):
            return "The original question needs review."
        return ""

    def _observe(self, c, body, examined):
        row = c.surveys.examine(body, self.subject, kind=self.kind, target=self.target,
                                extent=self.extent, method=self.method, senses=self.senses,
                                basis=self.basis, decisive=self.decisive,
                                examined=examined, context=self.context)
        return f"{self.extent} — {self.subject} {row.result}."


ACTIONS = (Search, Survey)
