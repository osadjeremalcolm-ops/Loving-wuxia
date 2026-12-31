"""Scale IV. Link disjoint usual-residence counts without copying their residents.

The census book owns every observation. A link declares inclusion, never an
arrival. Visitor counts are local. Settlement transfers and population events
update only the affected resident rolls at a single instant.
"""

from collections.abc import Mapping
from dataclasses import dataclass, replace
from fractions import Fraction

from .census import Change, Count
from .demography import settlement_bands, polity_bands
from .geography import label
from .register import CensusRecord
from .routes import minutes


@dataclass(frozen=True, slots=True)
class Membership:
    series: str
    parent: str | None
    settlements: int | None
    when: Fraction
    source: str


@dataclass(frozen=True, slots=True)
class PopulationReport:
    record: CensusRecord
    children: tuple[str, ...]
    unassigned: Count
    settlements: int | None
    unnamed_settlements: int | None

    @property
    def residents(self) -> Count:
        return self.record.totals.residents

    @property
    def settlement_sizes(self):
        return settlement_bands(self.residents)

    @property
    def remaining_average(self):
        n = self.unnamed_settlements
        if not n:
            return None
        return Fraction(self.unassigned.low, n), Fraction(self.unassigned.high, n)

    def polity_sizes(self, area_km2=None):
        return polity_bands(self.residents, area_km2)

    def density(self, area_km2, upper_km2=None):
        """Plausible persons/km² across a measured area interval."""
        low = minutes(area_km2, "area in km²", positive=True)
        high = low if upper_km2 is None else minutes(upper_km2, "upper area in km²", positive=True)
        if high < low:
            raise ValueError("area bounds reversed")
        return self.residents.low / high, self.residents.high / low


@dataclass(frozen=True, slots=True)
class Demand:
    people: Count
    capacity: int
    shortfall: Count
    spare: Count


@dataclass(frozen=True, slots=True)
class Breakdown:
    """A complete, dated partition along one axis, independent of other axes."""

    census: CensusRecord
    edition: int
    when: Fraction
    axis: str
    groups: tuple[tuple[str, int], ...]
    units: tuple[tuple[str, int], ...]
    source: str


def _items(mapping):
    if not isinstance(mapping, Mapping):
        raise TypeError("supply a mapping of named integer counts")
    values = tuple((label(name), Count(n).low) for name, n in mapping.items())
    if not values or len(dict(values)) != len(values):
        raise ValueError("supply a distinct name for each category")
    return values


class Population:
    def __init__(self, session):
        self._session = session
        self._links: dict[str, Membership] = {}
        self._children: dict[str, list[str]] = {}
        self._roots: dict[str, str] = {}
        self._boundaries: set[tuple[str, str]] = set()
        self._regional: dict[str, str] = {}
        self._partitions: dict[tuple[str, str], list[Breakdown]] = {}

    def _log(self, *fields):
        self._session._journal.append(["population", *fields])

    def _record(self, series):
        return self._session.censuses.latest(series)

    def _world(self, record):
        return self._session.atlas.place(record.place).world

    def _live(self, record):
        world = self._world(record)
        if not self._session.interiors.active(world):
            raise ValueError("the population record is historical")
        return world

    def link(self, series, parent=None, *, settlements=None, regional=False, source):
        """Declare a series a disjoint part of its parent, already counted there."""
        series, source = label(series), label(source)
        record = self._record(series)
        world = self._live(record)
        if series in self._links:
            raise ValueError("this series already has a place in the count")
        if (record.place, record.boundary) in self._boundaries:
            raise ValueError("the same local boundary is already included")
        if type(regional) is not bool:
            raise TypeError("supply a boolean regional binding")
        if regional:
            if record.place in self._regional or self._session.regions.get(record.place).tier != parent:
                raise ValueError("link one regional surface census to the current tier")
        if settlements is not None and (type(settlements) is not int or settlements < 1):
            raise ValueError("supply a positive number of settlements")
        if parent is not None:
            parent = label(parent)
            report = self.report(parent)
            if self._world(report.record) != world:
                raise ValueError("keep independent worlds on separate rolls")
            if record.totals.residents.high > report.unassigned.low:
                raise ValueError("these residents cannot all fit in the parent total")
            if report.unnamed_settlements is not None:
                if settlements is None or settlements > report.unnamed_settlements:
                    raise ValueError("account for the remaining settlement sites")
                if settlements == report.unnamed_settlements and record.totals.residents != report.unassigned:
                    raise ValueError("the final sites must account for the remaining residents")
        elif world in self._roots:
            raise ValueError("a world can have only one primary resident count")
        entry = Membership(series, parent, settlements, self._session.now, source)
        self._links[series] = entry
        self._boundaries.add((record.place, record.boundary))
        if regional:
            self._regional[record.place] = series
        self._children[series] = []
        if parent is None:
            self._roots[world] = series
        else:
            self._children[parent].append(series)
        self._log("link", series, parent, settlements, regional, source)
        return entry

    def root(self, world):
        return self._roots[label(world)]

    def membership(self, series):
        return self._links[label(series)]

    def path(self, series):
        """Local series first, world last."""
        result = []
        key = label(series)
        while key is not None:
            result.append(key)
            key = self._links[key].parent
        return tuple(result)

    def report(self, series):
        entry = self.membership(series)
        record = self._record(entry.series)
        children = tuple(self._children[entry.series])
        available = entry.settlements
        if available is not None:
            available -= sum(self._links[k].settlements for k in children)
        included = sum((self._record(k).totals.residents for k in children), Count(0))
        return PopulationReport(record, children, record.totals.residents - included,
                                entry.settlements, available)

    def demand(self, series, *, basis, capacity):
        """One unit per person if everyone in the selected count participates."""
        totals = self._record(series).totals
        if basis not in ("residents", "overnight", "midday"):
            raise ValueError("choose residents, overnight or midday")
        people = getattr(totals, basis)
        cap = Count(capacity).low
        return Demand(people, cap,
                      Count(max(0, people.low - cap), max(0, people.high - cap)),
                      Count(max(0, cap - people.high), max(0, cap - people.low)))

    def _validate(self, proposed):
        # No mutation until all affected parent and child counts can coexist.
        touched = set(proposed)
        touched.update(self._links[k].parent for k in proposed)
        for parent in touched - {None}:
            total = proposed.get(parent) or self._record(parent)
            members = self._children[parent]
            reserved = sum(((proposed.get(k) or self._record(k)).totals.residents
                            for k in members), Count(0))
            if reserved.high > total.totals.residents.low:
                raise ValueError("resident counts exceed an enclosing boundary")
            sites = self._links[parent].settlements
            if (sites is not None and sum(self._links[k].settlements for k in members) == sites
                    and reserved != total.totals.residents):
                raise ValueError("apply this change to the affected settlement first")

    def _project(self, key, change, source):
        previous = self._record(key)
        clock = self._session.reading(self._world(previous))
        return replace(previous, when=self._session.now, local_time=clock,
                       totals=previous.totals.project(change), source=source, change=change)

    def _carry(self, key, source, *, guests=0, **flows):
        totals = self._record(key).totals
        change = Change(overnight_guests=totals.overnight_guests - Count(guests),
                        day_visitors=totals.day_visitors, **flows)
        return self._project(key, change, source)

    def _cascade(self, entry):
        """Called by CensusBook. Recounts and boundary corrections stay local."""
        key = entry.series
        if key not in self._links:
            return ()
        previous = self._record(key)
        self._live(previous)
        if (previous.place, previous.boundary, previous.meaning) != (
                entry.place, entry.boundary, entry.meaning):
            raise ValueError("a changed population boundary needs a distinct series")
        proposed = {key: entry}
        change = entry.change
        if change is not None:
            flows = {name: getattr(change, name) for name in
                     ("births", "awakenings", "deaths", "settled", "left")}
            if any(count.high for count in flows.values()):
                for ancestor in self.path(key)[1:]:
                    proposed[ancestor] = self._carry(ancestor, entry.source, **flows)
        self._validate(proposed)
        del proposed[key]
        return tuple(proposed.values())

    def _retier(self, place, tier, reason):
        """A regional correction changes classification without moving anyone."""
        key = self._regional.get(place)
        if key is None or self._links[key].parent == tier:
            return
        old = self._links[key].parent
        if (tier not in self._links or self._links[tier].parent != self._links[old].parent or
                self._links[tier].settlements is not None):
            raise ValueError("a change of habitat needs a new resident survey")
        n = self._record(key).totals.residents
        if n.low != n.high:
            raise ValueError("establish the regional count before reclassification")
        losing = self._carry(old, reason, administrative_removed=n)
        gaining = self._carry(tier, reason, administrative_added=n)
        # Both tier totals and their named shares change by precisely the same
        # quantity. Their common parent and both unassigned shares stay intact.
        self._children[old].remove(key)
        self._children[tier].append(key)
        self._links[key] = replace(self._links[key], parent=tier,
                                   when=self._session.now, source=reason)
        self._session.censuses._store(losing, gaining)

    def move(self, origin, destination, residents, *, source, already_away=0, from_guests=0):
        """Change usual residence after relocation. Never teleport people or cargo."""
        origin, destination, source = map(label, (origin, destination, source))
        amount = Count(residents).low
        away = Count(already_away).low
        guests = Count(from_guests).low
        if guests > amount:
            raise ValueError("only members of this group can leave the guest register")
        left, right = self.path(origin), self.path(destination)
        if not amount or left[-1] != right[-1] or origin in right or destination in left:
            raise ValueError("select distinct branches of one resident count and a positive group")
        self._live(self._record(origin))
        shared = set(left).intersection(right)
        proposed = {}
        for key in left:
            if key in shared:
                break
            proposed[key] = self._carry(key, source, left=amount,
                                        absent_removed=away if key == origin else 0)
        for key in right:
            if key in shared:
                break
            proposed[key] = self._carry(key, source, settled=amount,
                                        guests=guests if key == destination else 0)
        self._validate(proposed)
        self._session.censuses._store(*proposed.values())
        self._log("move", origin, destination, amount, away, guests, source)
        return tuple(proposed.values())

    def partition(self, series, axis, groups, *, source, units=None):
        """Record a complete resident distribution. No invented local ratios."""
        entry = self._prepare_partition(series, axis, groups, source, units)
        self._session.practitioners._validate_practice(entry)
        self._store_partition(entry)
        self._log("partition", entry.census.series, entry.axis, dict(entry.groups),
                  dict(entry.units) if entry.units else None, entry.source)
        return entry

    def _prepare_partition(self, series, axis, groups, source, units=None):
        series, axis, source = map(label, (series, axis, source))
        records = self._session.censuses.history(series)
        record = self._record(series)
        self._live(record)
        values = _items(groups)
        if Count(sum(n for _, n in values)) != record.totals.residents:
            raise ValueError("the partition must equal one exact resident total")
        counts = () if units is None else _items(units)
        if any(name not in dict(values) or n < 1 for name, n in counts):
            raise ValueError("supply positive unit counts for known groups")
        return Breakdown(record, len(records), self._session.now, axis, values, counts, source)

    def _store_partition(self, entry):
        self._partitions.setdefault((entry.census.series, entry.axis), []).append(entry)

    def history(self, series, axis):
        return tuple(self._partitions.get((label(series), label(axis)), ()))

    def current(self, series, axis):
        rows = self.history(series, axis)
        if not rows or rows[-1].edition != len(self._session.censuses.history(series)):
            raise ValueError("establish the breakdown for the latest census")
        return rows[-1]

    def weigh(self, who, series, axis, *, field, depends=()):
        """Use an explicitly chosen population in the existing character creator."""
        row = self.current(series, axis)
        positive = tuple((k, n) for k, n in row.groups if n)
        return self._session.lives.weigh(who, field, positive, basis=row.source,
                                         depends=depends, census=row.census.series)

    def _replay(self, event):
        match event:
            case ["link", key, parent, sites, regional, source]:
                self.link(key, parent, settlements=sites, regional=regional, source=source)
            case ["move", origin, destination, number, away, guests, source]:
                self.move(origin, destination, number, already_away=away, from_guests=guests,
                          source=source)
            case ["partition", key, axis, dict() as groups, units, source]:
                self.partition(key, axis, groups, units=units, source=source)
            case _:
                raise ValueError("unknown population event")
