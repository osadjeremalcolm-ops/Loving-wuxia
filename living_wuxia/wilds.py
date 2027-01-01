"""XIII.2, 12–13. Local dependencies, consequences and wild yields before gathering."""

from dataclasses import asdict, dataclass, replace
from fractions import Fraction

from .channels import _number
from .geography import label
from .harvest import Crop, Lot, _count, _exact
from .identity import _Record
from .routes import minutes


@dataclass(frozen=True, slots=True)
class Ecology(_Record):
    """One part of a habitat. Name direct supports, including those outside it."""

    place: str
    role: str
    activity: str
    returns: str
    depends: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class Pressure:
    member: str
    local_start: Fraction
    cause: str
    sign: str
    via: str | None
    blocks: bool
    local_end: Fraction | None = None
    resolution: str = ""


@dataclass(frozen=True, slots=True)
class TreasureSource(_Record):
    member: str
    unit: str
    history: str
    maturity: str
    property: str
    keep: str
    claims: str
    needs: tuple[str, ...] = ()
    laws: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class YieldSeason:
    """Actual counts from one formation. A 'lot' in Harvest only begins on gathering."""

    local: Fraction
    evidence: str
    formed: int
    remaining: tuple[tuple[str, int], ...]
    gathered: tuple[str, ...] = ()
    lost: int = 0

    def available(self, grade):
        return dict(self.remaining).get(label(grade), 0)


class Wilds:
    def __init__(self, session):
        self._session = session
        self._members: dict[str, Ecology] = {}
        self._pressures: dict[str, Pressure] = {}
        # Keep the cost of ordinary checks local, even after many seasons.
        self._open: dict[str, dict[str, Fraction]] = {}
        self._last_end: dict[str, Fraction] = {}
        self._last_block: dict[str, Fraction] = {}
        self._sources: dict[str, TreasureSource] = {}
        self._intervals: dict[str, Fraction | None] = {}
        self._seasons: dict[str, list[YieldSeason]] = {}
        # Local dates of the latest change and of the last increase per grade.
        # Both indexes are reconstructed during replay, including older journals.
        self._changed: dict[str, Fraction] = {}
        self._grade_since: dict[tuple[str, str], Fraction] = {}

    def _log(self, *event):
        self._session._journal.append(["wild", *event])

    def member(self, key) -> Ecology:
        return self._members[label(key)]

    def _local(self, member):
        c = self._session
        world = c.atlas.place(self.member(member).place).world
        c.interiors._require(world)
        return c.reading(world)

    def add(self, key, member: Ecology):
        key = label(key)
        if key in self._members or not isinstance(member, Ecology):
            raise ValueError("identify a new part of the habitat")
        c = self._session
        c.interiors._require(c.atlas.place(member.place).world)
        for support in member.depends:
            self.member(support)
        self._members[key] = member
        self._open[key] = {}
        self._log("add", key, asdict(member))

    def dependants(self, key):
        key = label(key)
        self.member(key)
        return tuple(k for k, node in self._members.items() if key in node.depends)

    def pressure(self, key) -> Pressure:
        return self._pressures[label(key)]

    def active(self, member):
        member = label(member)
        now = self._local(member)
        return tuple(key for key, start in self._open[member].items() if start <= now)

    def disturb(self, key, member, cause, sign, *, delay=0, via=None, blocks=False) -> Pressure:
        """Schedule only an established consequence. Let the keeper decide which links matter."""
        key, member, cause, sign = map(label, (key, member, cause, sign))
        if key in self._pressures or type(blocks) is not bool:
            raise ValueError("supply a new disturbance and a boolean renewal decision")
        delay = minutes(delay)
        if via is not None:
            via = label(via)
            upstream = self.pressure(via).member
            if via not in self.active(upstream) or member not in self.dependants(upstream):
                raise ValueError("trace this effect to a current change in a direct support")
        entry = Pressure(member, self._local(member) + delay, cause, sign, via, blocks)
        self._pressures[key] = entry
        self._open[member][key] = entry.local_start
        self._log("disturb", key, member, cause, sign, delay, via, blocks)
        return entry

    def resolve(self, key, reason):
        """Avert a future change or end an existing one. Earlier damage remains on record."""
        key, reason = label(key), label(reason)
        p = self.pressure(key)
        if p.local_end is not None:
            raise ValueError("already resolved")
        end = self._local(p.member)
        self._pressures[key] = replace(p, local_end=end, resolution=reason)
        del self._open[p.member][key]
        if end >= p.local_start:
            self._last_end[p.member] = end
            if p.blocks:
                self._last_block[p.member] = end
        start = len(self._session._journal)
        self._log("resolve", key, reason)
        clock = self._session.ecology
        if key in clock._effects:
            clock._lift(key, reason)
            clock._log(start, "relief", key, reason)

    def source(self, key) -> TreasureSource:
        return self._sources[label(key)]

    def history(self, key) -> tuple[YieldSeason, ...]:
        return tuple(self._seasons[label(key)])

    def register(self, key, source: TreasureSource, *, renewal=None):
        """Describe an existing site. Omit renewal for the remains of a singular event."""
        key = label(key)
        if key in self._sources or not isinstance(source, TreasureSource):
            raise ValueError("identify a new source")
        self._local(source.member)
        if renewal is not None:
            renewal = minutes(renewal, positive=True)
        self._sources[key] = source
        self._intervals[key] = renewal
        self._seasons[key] = []
        self._log("register", key, asdict(source), renewal)

    def _formation(self, key, grade, quantity, evidence):
        key, grade, evidence = map(label, (key, grade, evidence))
        source = self.source(key)
        member = source.member
        now = self._local(member)
        if self._session.interiors.assess(self.member(member).place, needs=source.needs,
                                          laws=source.laws).missing:
            raise ValueError("the habitat lacks a condition needed for formation")
        history, interval = self._seasons[key], self._intervals[key]
        if history and (interval is None or any(n for _, n in history[-1].remaining)):
            raise ValueError("one formation only or unaccounted stock from the last yield")
        start = history[-1].local if history else None
        if any(self._pressures[k].blocks for k in self.active(member)):
            raise ValueError("a disturbance still prevents formation")
        if start is not None:
            start = max(start, self._last_block.get(member, start))
            if now < start + interval:
                raise ValueError("allow a full local renewal interval")
        return YieldSeason(now, evidence, _count(quantity, zero=True), ((grade, quantity),))

    def season(self, key, grade, quantity, *, evidence) -> YieldSeason:
        """First entry is the established standing yield. Later yields need recovery and evidence."""
        key, grade, evidence = map(label, (key, grade, evidence))
        item = self._formation(key, grade, quantity, evidence)
        self._seasons[key].append(item)
        self._changed[key] = self._grade_since[key, grade] = item.local
        self._log("season", key, grade, quantity, evidence)
        return item

    def _take(self, key, grade, quantity):
        self._local(self.source(key).member)
        entries = self._seasons[key]
        if not entries or entries[-1].available(grade) < _count(quantity):
            raise ValueError("insufficient wild stock of this grade")
        remaining = dict(entries[-1].remaining)
        remaining[grade] -= quantity
        return entries[-1], remaining

    def change(self, key, grade, quantity, *, reason, into=None):
        """Record weathering or other changes of condition. Omit into for an actual loss."""
        key, grade, reason = map(label, (key, grade, reason))
        entry, remaining = self._take(key, grade, quantity)
        lost = entry.lost
        if into is None:
            lost += quantity
        else:
            into = label(into)
            if into == grade:
                raise ValueError("specify a different condition")
            remaining[into] = remaining.get(into, 0) + quantity
        self._seasons[key][-1] = replace(entry, remaining=tuple(remaining.items()), lost=lost)
        self._changed[key] = self._local(self.source(key).member)
        if into is not None:
            self._grade_since[key, into] = self._changed[key]
        self._log("change", key, grade, quantity, reason, into)

    def gather(self, key, grade, lot, quantity, *, collector, method, owner,
               remains, shelf_life=None, weight=None) -> Lot:
        """Move the gathered units into Harvest once. The method need not respect a claim."""
        key, grade, lot, collector, method, owner, remains = map(
            label, (key, grade, lot, collector, method, owner, remains))
        entry, remaining = self._take(key, grade, quantity)
        source = self.source(key)
        crop = Crop(grade, source.unit, self.member(source.member).place, collector, 1, quantity,
                    key, method, owner, source.claims, remains, shelf_life=shelf_life, weight=weight)
        picked = self._session.harvest._reap(lot, crop)
        self._seasons[key][-1] = replace(entry, remaining=tuple(remaining.items()),
                                         gathered=entry.gathered + (lot,))
        self._changed[key] = self._local(source.member)
        event = ("gather", key, grade, lot, quantity, collector, method, owner, remains,
                 crop.shelf_life)
        if crop.weight is None:
            self._log(*event)
        else:
            self._session._journal.append(["wild_weight", *event, crop.weight])
        return picked

    def _replay(self, event):
        match event:
            case ["add", key, dict() as data]:
                self.add(key, Ecology(**data))
            case ["disturb", key, member, cause, sign, delay, via, blocks]:
                self.disturb(key, member, cause, sign, delay=_number(delay), via=via, blocks=blocks)
            case ["resolve", key, reason]:
                self.resolve(key, reason)
            case ["register", key, dict() as data, renewal]:
                self.register(key, TreasureSource(**data), renewal=_exact(renewal))
            case ["season", key, grade, quantity, evidence]:
                self.season(key, grade, quantity, evidence=evidence)
            case ["change", key, grade, quantity, reason, into]:
                self.change(key, grade, quantity, reason=reason, into=into)
            case ["gather", key, grade, lot, quantity, collector, method, owner, remains, life]:
                self.gather(key, grade, lot, quantity, collector=collector, method=method,
                            owner=owner, remains=remains, shelf_life=_exact(life))
            case ["gather", key, grade, lot, quantity, collector, method, owner, remains,
                  life, str() as weight]:
                self.gather(key, grade, lot, quantity, collector=collector, method=method,
                            owner=owner, remains=remains, shelf_life=_exact(life),
                            weight=_exact(weight))
            case _:
                raise ValueError("invalid wild event")
