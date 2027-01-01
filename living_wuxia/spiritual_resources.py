"""Measured spirit stones, actual trading receipts and fuel-backed estate production.

One stone keeps the charge in its own market ware. Its assay fixes the amount
per unit, never a second balance. Estate branches share the ordinary vein.
"""

from dataclasses import dataclass, replace
from fractions import Fraction
from math import ceil

from .creation import POWER
from .energy_scale import CONTINUOUS, energy_scale
from .geography import label
from .harvest import _count
from .realms import realm
from .veins import Vein


@dataclass(frozen=True, slots=True)
class Standard:
    rank: int
    grade: int
    unit: int
    renewal_per_minute: Fraction


@dataclass(frozen=True, slots=True)
class Assay:
    standard: Standard
    purity: int
    evidence: str

    @property
    def usable(self):
        return Fraction(self.standard.unit * self.purity, 100)


def standard(rank):
    """Base qi per measured unit. Ten units hold a tenth of a typical store from II."""
    rank = realm(rank).rank
    s = energy_scale(rank)
    grade = 1 + (rank - 1) * (len(POWER) - 1) // 29
    return Standard(rank, grade, max(1, s.capacity // 100),
                    max(Fraction(1), s.absorption_per_second * 60))


def _expense(rank, kind, seconds):
    cost = energy_scale(rank).cost(label(kind))
    if not cost or (kind in CONTINUOUS) != (seconds is not None):
        raise ValueError("choose a qi expense and a duration for continuous use only")
    return cost if seconds is None else cost * _count(seconds)


@dataclass(frozen=True, slots=True)
class Load:
    rank: int
    kind: str
    seconds: int | None
    capacity: int
    per_use: Fraction
    evidence: str


@dataclass(frozen=True, slots=True)
class Recharge:
    units: int
    activations: int
    committed: Fraction
    lost: Fraction


class SpiritualResources:
    def __init__(self, session):
        self._session = session
        self._assays = {}
        self._springs = {}
        self._loads = {}

    def _log(self, first, *event):
        self._session._journal[first:] = [["spiritual_resource", *event]]

    def assay(self, ware, rank, *, purity=100, evidence):
        """Calibrate an empty shell. Existing energy cannot be promoted by relabelling."""
        c, ware, evidence = self._session, label(ware), label(evidence)
        item = c.markets.ware(ware)
        stone = item.stone
        if stone is None or ware in self._assays or c.markets.listing(ware) or c.keeping.current(ware):
            raise ValueError("assay an unencumbered spirit stone once")
        c.markets._held(ware, item.holder)
        scale = standard(rank)
        if stone.charge and (scale.unit != 1 or stone.unit != "base qi"):
            raise ValueError("use an empty stone or a one-to-one base qi assay")
        if _count(purity) > 100:
            raise ValueError("purity must be a percentage")
        row = Assay(scale, purity, evidence)
        self._assays[ware] = row
        self._log(len(c._journal), "assay", ware, scale.rank, purity, evidence)
        return row

    def get(self, ware):
        return self._assays[label(ware)]

    def remaining(self, ware):
        """Recoverable raw intake before personal absorption and refinement losses."""
        return self.get(ware).usable * self._session.markets.ware(ware).stone.charge

    def _held(self, ware, body):
        c = self._session
        item = c.markets._held(ware, body)
        c.harvest._present(body, item.place)
        if (c.markets.listing(ware) or c.keeping.current(ware)
                or c.people.owner(body) != item.owner):
            raise ValueError("the holder needs unencumbered title")
        c.endurance.require(body, "stone")
        return item

    def charge(self, ware, body, units, *, evidence, estate=None):
        """Bind paid qi to a stone. Lower-quality workshops consume more of their delivery."""
        c, evidence = self._session, label(evidence)
        s, item = self.get(ware).standard, self._held(ware, body)
        charge = item.stone.charge + _count(units)
        if charge > item.stone.capacity:
            raise ValueError("the stone cannot contain this charge")
        cost = s.unit * units
        first = len(c._journal)
        if estate is None:
            c.endurance.require(body, "refine")
            profile = c.energy.profile(body)
            if profile.quality < s.rank:
                raise ValueError("the current lacks the required energy quality")
            c.reserves.spend(body, {"qi": cost}, reason=evidence)
        else:
            estate = label(estate)
            c.estates._permit(estate, item.owner)
            if c.estates.get(estate).place != item.place:
                raise ValueError("bring the stone to the workshop")
            c.estates.factor(estate, "workshop", required_grade=s.grade)
            quality = c.estates.quality(estate, "workshop")
            self.require_source(estate, s.rank)
            cost = ceil(Fraction(cost * 5, quality))
            c.husbandry.spend(estate, "workshop", cost, reason=evidence)
        # Retain custody and ownership history. Only the charge changes.
        c.markets._goods[ware] = replace(item, stone=replace(item.stone, charge=charge))
        self._log(first, "charge", ware, body, units, evidence, estate)
        return cost

    def intake(self, ware, body, units, lot, *, evidence):
        """Crack measured units into a new unrefined lot. Only refinement credits the body."""
        c, lot, evidence = self._session, label(lot), label(evidence)
        row, item = self.get(ware), self._held(ware, body)
        c.reserves._body(body)
        if (body, lot) in c.reserves._lots or _count(units) > item.stone.charge:
            raise ValueError("use a fresh lot and a charge the stone still holds")
        amount = row.usable * units
        first = len(c._journal)
        c.markets.drain(ware, body, units, evidence)
        raw = c.reserves.intake(body, lot, amount, source=f"{ware} · {evidence}")
        self._log(first, "intake", ware, body, units, lot, evidence)
        return raw

    def replacement(self, market, amount, *, local_rank=3):
        """Copper comparison for delivered qi against the local ten-unit stone."""
        benchmark = standard(local_rank)
        base = self._session.economy.quote(market, "stone").unit
        return ceil(Fraction(11 * base * _count(amount), 120 * benchmark.unit))

    def quote(self, market, ware, *, character, sound=True, local_rank=3, freight=0):
        """Value a particular stone in local copper against a ten-unit reference stone."""
        c, row = self._session, self.get(ware)
        item = c.markets.ware(ware)
        if item.place != c.economy.get(market).place or type(sound) is not bool:
            raise ValueError("assess the stone at its actual market")
        if label(character) != item.stone.character or not sound:
            return 0
        benchmark = standard(local_rank)
        base = c.economy.quote(market, "stone").unit
        shell = c.economy.quote(market, "stone", grade=row.standard.grade).local
        # One twelfth of a standard lamp stone's price is the reusable shell.
        energy = self.remaining(ware) / (10 * benchmark.unit)
        return ceil((shell + 11 * base * energy) / 12) + _count(freight, zero=True)

    def buy(self, market, ware, buyer, *, character, limit, evidence, local_rank=3,
            freight=0, price=None):
        """Record one negotiated direct handover. Listed goods retain the broker's rules."""
        c, buyer, evidence = self._session, label(buyer), label(evidence)
        estimate = self.quote(market, ware, character=character, local_rank=local_rank,
                              freight=freight)
        amount = estimate if price is None else _count(price)
        item = c.markets.ware(ware)
        if not estimate or amount > _count(limit) or c.markets.listing(ware):
            raise ValueError("the stone or the direct sale terms are unsuitable")
        first = len(c._journal)
        c.markets.sell(ware, item.holder, buyer, amount, evidence)
        c.economy.record(market, "stone", 1, amount, buyer=c.people.owner(buyer),
                         seller=item.owner, reason=evidence)
        self._log(first, "buy", market, ware, buyer, character, limit, evidence,
                  local_rank, freight, price)
        return amount

    def survey(self, estate, rank, *, evidence, affinity="neutral"):
        """Survey a single new spring with zero opening deliveries. Allocate draws separately."""
        c = self._session
        estate, evidence, affinity = map(label, (estate, evidence, affinity))
        if c.husbandry.spring(estate) or not c.estates._active(estate):
            raise ValueError("survey an active estate without an existing spring")
        s = standard(rank)
        site, vein = c.estates.get(estate).place, estate + "/spring"
        rate = s.renewal_per_minute
        first = len(c._journal)
        c.atlas.add_vein(vein, site, Vein(0, 60 * rate, rate, 2 * rate))
        source = c.husbandry.link(estate, grade=s.grade, affinity=affinity, vein=vein,
                                   reason=evidence)
        self._springs[vein] = s
        self._log(first, "survey", estate, s.rank, evidence, affinity)
        return source

    def certify(self, estate, rank, *, evidence):
        """Test an existing vein without increasing its stock, outlet or rate."""
        c, estate, evidence = self._session, label(estate), label(evidence)
        source, s = c.husbandry._require(estate), standard(rank)
        vein = c.atlas.vein(source.vein)
        if (source.vein in self._springs or not c.estates._active(estate)
                or source.grade < s.grade or min(vein.renewal, vein.outlet) < s.renewal_per_minute):
            raise ValueError("test an unassayed, sufficiently rich and productive spring")
        self._springs[source.vein] = s
        self._log(len(c._journal), "certify", estate, s.rank, evidence)
        return s

    def require_source(self, estate, rank):
        """A shared spring keeps the same assay in every connected estate."""
        source = self._session.husbandry._require(estate)
        s, required = self._springs.get(source.vein), standard(rank)
        if (not s or s.rank < required.rank or source.grade < required.grade
                or not source.condition):
            raise ValueError("the spring cannot supply this concentration")

    def chamber_limit(self, estate, body, start, duration, quality):
        """A graded chamber shares time and throughput with other absorption methods."""
        c = self._session
        source = c.husbandry._require(estate)
        if source.vein not in self._springs:
            return duration * (quality + 2) // 45
        world = c.atlas.place(c.estates.get(estate).place).world
        flow = c.renewal_flow
        since = max(flow.last_disconnect(body), c.atlas.arrived(body))
        if flow.connected(body) or c.history.reading_at(world, since) > start:
            raise ValueError("finish the earlier absorption before beginning a chamber sitting")
        since = max(c.endurance.usable_since(body, "refine", "circulate"), c.atlas.arrived(body))
        if c.history.reading_at(world, since) > start:
            raise ValueError("maintain the ability to refine through the sitting")
        profile = c.energy.profile(body)
        limit = min(profile.absorption_per_second, profile.circulation) * 60
        grade = min(source.grade, c.estates.grade(estate, "chamber"))
        rank = self._springs[source.vein].rank
        while rank > 1 and standard(rank).grade > grade:
            rank -= 1
        rated = standard(rank).renewal_per_minute
        return min(rated, limit) * duration * Fraction(quality, 5)

    def provision(self, estate, branch, rank, *, kind="ordinary", seconds=None):
        """How many whole releases or full intervals fit in the unspent deliveries?"""
        self.require_source(estate, rank)
        return self._session.husbandry.available(estate, branch) // _expense(rank, kind, seconds)

    def _supports(self, key, s):
        c, link = self._session, self._session.creation.link(key)
        if link.ended or link.charges is None:
            raise ValueError("recharge an existing, finite function")
        for part in link.parts:
            work = c.creation.get(part)
            grade = work.finish.power
            if grade in POWER and POWER.index(grade) + 1 < s.grade:
                raise ValueError("the support cannot contain this grade")
            job = c.fabrication._jobs.get(part)
            if job and job.recipe.rank > s.rank:
                raise ValueError("respect the maker's minimum rank")
        return link

    def tune(self, key, rank, *, kind="ordinary", seconds=None, evidence):
        """Record one activation price without restoring an existing charge."""
        c, key, evidence = self._session, label(key), label(evidence)
        s = standard(rank)
        link = self._supports(key, s)
        if key in self._loads:
            raise ValueError("the cost of this function has already been established")
        cap = link.charges + len(c.creation.uses(key))
        row = Load(s.rank, kind, seconds, cap, _expense(s.rank, kind, seconds), evidence)
        self._loads[key] = row
        self._log(len(c._journal), "tune", key, s.rank, kind, seconds, evidence)
        return row

    def refill_cost(self, ware, key, activations):
        """Whole stone units only. Show any discarded energy before the decision."""
        row, source = self._loads[label(key)], self.get(ware)
        link = self._supports(key, standard(row.rank))
        if source.standard.rank < row.rank or link.charges + _count(activations) > row.capacity:
            raise ValueError("match the required concentration and remaining room")
        amount = row.per_use * activations
        units = ceil(amount / source.usable)
        return Recharge(units, activations, amount, source.standard.unit * units - amount)

    def refill(self, ware, body, key, activations, *, evidence):
        """Restore actual charges on an owned device. This does not repair its condition."""
        c, key, evidence = self._session, label(key), label(evidence)
        plan = self.refill_cost(ware, key, activations)
        item = self._held(ware, body)
        link = c.creation.link(key)
        if link.place and not c.atlas.contains(link.place, item.place):
            raise ValueError("return the device to its seat")
        if link.function.agreement and not c.social.agreed(link.function.agreement):
            raise ValueError("the holders' agreement has lapsed")
        for part in link.parts:
            if c.creation.get(part).holder != body:
                raise ValueError("assemble all parts in the current holder's hands")
            if part in c.creation._marketed:
                self._held(part, body)
        first = len(c._journal)
        c.markets.drain(ware, body, plan.units, evidence)
        changes = link.changes + ((c.now, evidence),)
        c.creation._links[key] = replace(link, charges=link.charges + activations, changes=changes)
        self._log(first, "refill", ware, body, key, activations, evidence)
        return plan

    def pill(self, rank, name, effect, *, shares=1, **terms):
        """Fabrication owns all material, skill, quality, dose and expiry decisions."""
        from .fabrication import Recipe
        s = standard(rank)
        potency = s.unit * _count(shares)
        return Recipe("pill", name, effect, rank=s.rank, grade=s.grade, potency=potency,
                      fuel=2 * potency, infused=True, **terms)

    def _replay(self, event):
        match event:
            case ["assay", key, rank, purity, why]:
                self.assay(key, rank, purity=purity, evidence=why)
            case ["charge", key, body, count, why, estate]:
                self.charge(key, body, count, evidence=why, estate=estate)
            case ["intake", key, body, count, lot, why]:
                self.intake(key, body, count, lot, evidence=why)
            case ["buy", market, key, buyer, character, limit, why, rank, freight, price]:
                self.buy(market, key, buyer, character=character, limit=limit,
                         evidence=why, local_rank=rank, freight=freight, price=price)
            case ["survey", site, rank, why, affinity]:
                self.survey(site, rank, evidence=why, affinity=affinity)
            case ["certify", site, rank, why]:
                self.certify(site, rank, evidence=why)
            case ["tune", key, rank, kind, seconds, why]:
                self.tune(key, rank, kind=kind, seconds=seconds, evidence=why)
            case ["refill", key, body, target, n, why]:
                self.refill(key, body, target, n, evidence=why)
            case ["brew", *details]:
                self._session.fabrication._replay(["begin", *details], infused=True)
            case _:
                raise ValueError("unknown spiritual resource event")
