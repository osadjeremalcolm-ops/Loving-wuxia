"""Scale V. Interpret a census, follow named residents and look for real help.

Standards keeps the dated observations. Population owns the inclusion tree and
the optional martial overlap. Only the initiating event is journalled. On
replay a lasting change in Progression makes the same revisions exactly once.
"""

from dataclasses import dataclass, replace
from itertools import accumulate

from .census import Count
from .geography import label
from .realm_map import MARTIAL_SPLIT
from .realms import REALMS, realm


@dataclass(frozen=True, slots=True)
class Match:
    """Keeper view. Only the two counts describe the entire population."""

    at: Count
    qualified_population: Count
    residents: frozenset[str]
    present: frozenset[str]

    @property
    def visitors(self):
        return self.present - self.residents

    @property
    def away(self):
        return self.residents - self.present


def _bins(row):
    return (row.others, *(row.at(r.rank) for r in REALMS))


def _group(rank, martial):
    if martial:
        return "both" if rank else "martial only"
    return "cultivation only" if rank else "neither"


class Practitioners:
    def __init__(self, session):
        self._session = session
        self._observed = {}
        self._tracked = {}
        self._needs_survey = set()

    def _log(self, *fields):
        self._session._journal.append(["practitioners", *fields])

    def _current(self, key):
        """A fresh Scale V observation, superseded even by a same-day recount."""
        row = self._observed.get(key)
        if row is not None and row.census is self._session.censuses.latest(key):
            world = self._session.population._world(row.census)
            if self._session.interiors.active(world) and self._session.standards.current(key) is row:
                return row
        return None

    def current(self, series):
        row = self._current(label(series))
        if row is None:
            raise ValueError("classify this resident roll for the current census")
        return row

    def _inside(self, series, location):
        c = self._session
        area = c.censuses.latest(series).place
        if c.population.membership(series).parent is None:
            return c.atlas.place(location).world == c.atlas.place(area).world
        return c.atlas.contains(area, location)

    def _resident(self, series, person):
        people = self._session.people
        return (people.experience(person).state != "ended" and
                any(self._inside(series, home) for home in people.person(person).homes))

    def _practice(self, key, row, proposed=None):
        history = self._session.population.history(key, "practice")
        split = proposed if proposed and proposed.census is row.census else (
            history[-1] if history else None)
        if split and split.census is row.census:
            groups = dict(split.groups)
            if (groups.keys() != MARTIAL_SPLIT.keys() or split.units or
                    groups["both"] + groups["cultivation only"] != row.at_least(1).low):
                raise ValueError("reconcile martial overlap with the current cultivator count")
            return split
        return None

    def _validate_practice(self, entry):
        if entry.axis == "practice" and self._current(entry.census.series):
            self._check(self._active(), self._tracked, entry)

    def _check(self, rows, people, proposed=None):
        """Reserve nearest classified descendants, then names outside them."""
        c = self._session
        remaining = {key: [n.low for n in _bins(row)] for key, row in rows.items()}
        shares = {}
        for key, row in rows.items():
            split = self._practice(key, row, proposed)
            if split:
                shares[key] = dict(split.groups)
            for parent in c.population.path(key)[1:]:
                if parent in rows:
                    for rank, count in enumerate(_bins(row)):
                        remaining[parent][rank] -= count.high
                    break
        for key in shares:
            for parent in c.population.path(key)[1:]:
                if parent in shares:
                    split = self._practice(key, rows[key], proposed)
                    for name, number in split.groups:
                        shares[parent][name] -= number
                    break
        for person, (key, martial) in people.items():
            rank = c.progression.get(person).rank
            path = c.population.path(key)
            for parent in path:
                if parent in rows:
                    remaining[parent][rank] -= 1
                    break
            for parent in path:
                if parent in shares:
                    shares[parent][_group(rank, martial)] -= 1
                    break
        if (any(min(v) < 0 for v in remaining.values()) or
                any(min(v.values()) < 0 for v in shares.values())):
            raise ValueError("the enclosing roll cannot accommodate these residents")

    def _active(self):
        return {k: row for k in self._observed if (row := self._current(k)) is not None}

    def _observe(self, series, rows, source, split):
        c = self._session
        c.population.membership(series)
        row = c.standards._prepare_count(series, rows, source)
        c.population._live(row.census)
        self._check({**self._active(), series: row}, self._tracked, split)
        if split:
            c.population._store_partition(split)
        c.standards._store_count(row)
        self._observed[series] = row
        self._needs_survey.discard(series)
        return row

    def classify(self, series, counts, *, source, practice=None):
        """Record disjoint current ranks from Body Tempering upwards, padding zeros."""
        series, source = label(series), label(source)
        counts = tuple(Count(n).low for n in counts)
        cumulative = tuple(reversed(tuple(accumulate(reversed(counts)))))
        split = None if practice is None else self._session.population._prepare_partition(
            series, "practice", practice, source)
        row = self._observe(series, cumulative, source, split)
        self._log("classify", series, counts, source, dict(split.groups) if split else None)
        return row

    def carry(self, series, *, source):
        """Confirm an unchanged resident distribution after attendance changes."""
        series, source = label(series), label(source)
        c = self._session
        old = self._observed[series]
        later = c.censuses.history(series)[old.edition:]
        if (not later or series in self._needs_survey or
                c.standards.distributions(series)[-1] is not old):
            raise ValueError("use the latest survey or supply a fresh classification")
        for entry in later:
            if entry.change is None or any(getattr(entry.change, field).high for field in (
                    "births", "awakenings", "deaths", "settled", "left",
                    "administrative_added", "administrative_removed")):
                raise ValueError("the composition of the resident roll may have changed")
        split = self._practice(series, old)
        if split:
            split = c.population._prepare_partition(series, "practice", dict(split.groups), source)
        row = self._observe(series, old.cumulative, source, split)
        self._log("carry", series, source)
        return row

    def track(self, series, person, *, martial, source):
        """Identify one already counted resident whose lasting rank changes to follow."""
        series, person, source = map(label, (series, person, source))
        self.current(series)
        if type(martial) is not bool:
            raise TypeError("state whether the person also practises martial arts")
        if person in self._tracked or not self._resident(series, person):
            raise ValueError("choose one primary home for a living unassigned person")
        active = self._active()
        homes = self._session.people.person(person).homes
        if len(homes) == 1 and any(series in self._session.population.path(key)[1:]
                                   and self._inside(key, homes[0]) for key in active):
            raise ValueError("choose the more specific classified home")
        chosen = (series, martial)
        self._check(active, {**self._tracked, person: chosen})
        self._tracked[person] = chosen
        self._log("track", series, person, martial, source)

    def release(self, person, *, source):
        """Stop following the person, for instance before a permanent move."""
        person, source = label(person), label(source)
        del self._tracked[person]
        self._log("release", person, source)

    def _crossing(self, person, old, after):
        """Prepare all revisions before the breakthrough spends anything."""
        if old.rank == after.rank or person not in self._tracked:
            return ()
        series, martial = self._tracked[person]
        c = self._session
        if not c.interiors.active(c.population._world(c.censuses.latest(series))):
            return ()
        if not self._resident(series, person):
            raise ValueError("release the old residence before updating a moved person's rank")
        updates = []
        for key in c.population.path(series):
            if key not in self._observed:
                continue
            row = self._current(key)
            if row is None:
                updates.append((key, None, None))
                continue
            source = f"{person} · {after.reason}"
            bounds = tuple(n.low + int(after.rank >= i) - int(old.rank >= i)
                           for i, n in enumerate(row.cumulative, 1))
            revised = c.standards._prepare_count(key, bounds, source)
            split = None
            if bool(old.rank) != bool(after.rank):
                split = self._practice(key, row)
                if split:
                    groups = dict(split.groups)
                    groups[_group(old.rank, martial)] -= 1
                    groups[_group(after.rank, martial)] += 1
                    if min(groups.values()) < 0:
                        raise ValueError("verify the resident's martial status")
                    split = replace(split, groups=tuple(groups.items()), when=c.now, source=source)
            updates.append((key, revised, split))
        return updates

    def _apply(self, updates):
        for key, revised, split in updates:
            if revised is None:
                self._needs_survey.add(key)
                continue
            self._observed[key] = revised
            self._session.standards._store_count(revised)
            if split:
                self._session.population._store_partition(split)

    def weigh(self, who, series, *, field="attainment", depends=(), cultivators_only=False):
        """Prepare a dated, disjoint creation table. A roll never grants attainment."""
        if type(cultivators_only) is not bool:
            raise TypeError("choose the whole roll or just its cultivators")
        row = self.current(series)
        names = ("No cultivated realm", *(item.name for item in REALMS))
        weights = []
        for i, (name, count) in enumerate(zip(names, _bins(row))):
            if cultivators_only and i == 0:
                continue
            if count.low != count.high:
                raise ValueError("a complete draw requires an exact resident count")
            if count.low:
                weights.append((name, count.low))
        return self._session.lives.weigh(
            who, field, weights, basis=f"{row.census.boundary} · {row.source}",
            depends=depends, census=None if cultivators_only else row.census.series)

    def match(self, series, rank, skill, *, among, teaching=None, function=None):
        """Filter supplied contacts by sustained attainment and an available practice."""
        row = self.current(series)
        rank = realm(rank).rank
        c = self._session
        if among is None:
            raise ValueError("supply the actual pool of contacts")
        if function is not None:
            function = label(function)
        candidates = c.people.specialists(skill, teaching=teaching, available=True, among=among)
        qualified = set()
        for person in candidates:
            try:
                attainment = c.progression.get(person)
            except KeyError:
                continue
            if attainment.rank >= rank and (
                    function is None or function in c.progression.available(person)):
                qualified.add(person)
        key = row.census.series
        residents = frozenset(p for p in qualified if self._resident(key, p))
        present = frozenset(p for p in qualified if any(
            self._inside(key, c.atlas.position(part.body)) for part in c.people.mind(p).bodies))
        return Match(row.at(rank), row.at_least(rank), residents, present)

    def _replay(self, event):
        match event:
            case ["classify", key, list() as counts, source, practice]:
                self.classify(key, counts, source=source, practice=practice)
            case ["carry", key, source]:
                self.carry(key, source=source)
            case ["track", key, person, martial, source]:
                self.track(key, person, martial=martial, source=source)
            case ["release", person, source]:
                self.release(person, source=source)
            case _:
                raise ValueError("unknown practitioner event")
