"""A shared local spring, planted beds and individual animals on any estate."""

from dataclasses import asdict, dataclass, replace
from fractions import Fraction
import json
from random import Random

from .beasts import Beast
from .era_scale import DAY, YEAR
from .geography import _fields, _labels, label
from .harvest import Crop, _count
from .identity import Body, Person
from .lineages import Birth, LifeEvent
from .routes import minutes
from .routines import Routine
from .veins import Vein


@dataclass(frozen=True, slots=True)
class Spring:
    vein: str
    grade: int
    affinity: str
    condition: int

    def __post_init__(self):
        _fields(self, required=("vein", "affinity"))
        _count(self.grade)
        if _count(self.condition, zero=True) > 100:
            raise ValueError("condition is a percentage")


@dataclass(frozen=True, slots=True)
class Cultivar:
    """Time and shelf life are local minutes. The windows are quarters of a local year."""

    name: str
    unit: str
    duration: int
    per_plot: int
    qi: int = 0
    affinity: str = "neutral"
    shelf_life: int | None = None
    seasons: tuple[int, ...] = (1, 2, 3, 4)

    def __post_init__(self):
        _fields(self, required=("name", "unit", "affinity"))
        _count(self.duration)
        _count(self.per_plot)
        _count(self.qi, zero=True)
        if self.shelf_life is not None:
            _count(self.shelf_life)
        seasons = tuple(self.seasons)
        if not seasons or any(_count(n) > 4 for n in seasons):
            raise ValueError("choose a harvest season from 1 through 4")
        object.__setattr__(self, "seasons", seasons)


@dataclass(frozen=True, slots=True)
class Planting:
    estate: str
    holder: str
    variety: Cultivar
    plots: int
    seed: str
    planted: Fraction
    quality: int


@dataclass(frozen=True, slots=True)
class Produce:
    when: Fraction
    name: str
    lot: str
    quantity: int
    quality: int


@dataclass(frozen=True, slots=True)
class Herd:
    estate: str
    keeper: str
    species: str
    animals: tuple[str, ...]
    feed: str
    ration: int
    cycle: int
    product: str
    unit: str
    gestation: int
    maturity: int
    last: Fraction
    missed: int = 0


@dataclass(frozen=True, slots=True)
class Brood:
    herd: str
    parents: tuple[str, str]
    child: str
    name: str
    inherited_from: str
    due: Fraction
    evidence: str


class Husbandry:
    def __init__(self, session):
        self._c = session
        self._springs = {}
        self._base = {}
        self._draws = {}
        self._plots = {}
        self._herds = {}
        self._young = {}
        self._broods = {}
        self._produce = {}
        self._sittings = {}

    def _log(self, first, *data):
        journal = self._c._journal
        journal[first:] = [["husbandry", *data, journal[first:]]]

    def _site(self, estate):
        return self._c.estates.get(label(estate)).place

    def _clock(self, estate):
        return self._c.reading(self._c.atlas.place(self._site(estate)).world)

    def spring(self, estate):
        return self._springs.get(label(estate))

    def _require(self, estate):
        source = self.spring(estate)
        if source is None:
            raise ValueError("this estate has no registered spring")
        return source

    def link(self, estate, *, grade=1, affinity="neutral", condition=100, vein=None, reason):
        """Link a surveyed vein without granting a second pool or creating a prior delivery."""
        estate, reason = label(estate), label(reason)
        site, c = self._site(estate), self._c
        first = len(c._journal)
        key = estate + "/spring" if vein is None else label(vein)
        source = Spring(key, grade, affinity, condition)
        if estate in self._springs:
            raise ValueError("revise this estate's existing spring")
        existing = next((s for s in self._springs.values() if s.vein == key), None)
        if existing is not None and existing != source:
            raise ValueError("keep the shared spring's physical properties")
        if vein is None:
            # A newly surveyed spring has no stock beyond its measured reserve.
            size = 60 * grade
            base = Vein(0, size, grade, 2 * grade)
            c.atlas.add_vein(key, site, self._rates(base, source, grade))
        else:
            base = c.atlas.vein(key)
            if site != c.atlas._sites[key]:
                raise ValueError("the vein must be at the estate")
            if existing is None and condition != 100:
                raise ValueError("first link the surveyed rates, then record damage")
        self._base.setdefault(key, (base, grade))
        self._springs[estate] = source
        self._log(first, "link", estate, grade, source.affinity, condition, vein, reason)
        return source

    @staticmethod
    def _rates(base, source, grade, reserve=0):
        scale = Fraction(source.grade, grade)
        rate = scale * Fraction(source.condition, 100)
        capacity = base.capacity * scale
        return Vein(min(reserve, capacity), capacity, base.renewal * rate, base.outlet * rate)

    def revise(self, estate, *, condition, grade=None, affinity=None, reason):
        """Record a proven repair, access improvement, contamination or change of nature."""
        estate, reason = label(estate), label(reason)
        old, c = self._require(estate), self._c
        source = Spring(old.vein, old.grade if grade is None else grade,
                        old.affinity if affinity is None else affinity, condition)
        first = len(c._journal)
        base, initial = self._base[source.vein]
        rates = self._rates(base, source, initial, c.atlas.vein(source.vein).reserve)
        c.atlas.revise_vein(source.vein, rates, reason=reason)
        for holder, spring in self._springs.items():
            if spring.vein == source.vein:
                self._springs[holder] = source
        self._log(first, "revise", estate, condition, grade, affinity, reason)
        return source

    def branch(self, estate, kind):
        return f"estate/{len(estate)}/{estate}/{label(kind)}"

    def allocate(self, estate, rates, *, reason):
        """Replace this estate's demands only. Another tenant keeps their existing draw."""
        estate, reason = label(estate), label(reason)
        c, vein = self._c, self._require(estate).vein
        demands = c.atlas.demands(vein)
        for old in self._draws.get(estate, ()):
            demands.pop(self.branch(estate, old), None)
        if not isinstance(rates, dict):
            raise ValueError("give named branch rates")
        rates = {label(k): minutes(v) for k, v in rates.items()}
        for name, rate in rates.items():
            demands[self.branch(estate, name)] = rate
        first = len(c._journal)
        c.atlas.set_draw(vein, demands, reason=reason)
        self._draws[estate] = tuple(rates)
        self._log(first, "allocate", estate, rates, reason)

    def available(self, estate, kind, *, since=None):
        """Unspent delivery after a local reading, shared with wild blooms and reserves."""
        source = self.spring(estate)
        if not source:
            return Fraction()
        vein, branch = source.vein, self.branch(estate, kind)
        total = self._c.atlas.delivered(vein).get(branch, 0)
        return self._c.reserves._available(vein, branch, total, since=since)[0]

    def spend(self, estate, kind, amount, *, since=None, reason):
        estate, kind, reason = label(estate), label(kind), label(reason)
        amount = minutes(amount, positive=True)
        c = self._c
        vein, branch = self._require(estate).vein, self.branch(estate, kind)
        used, spans = c.reserves._available(vein, branch, amount, since=since)
        if used != amount:
            raise ValueError("insufficient fresh estate delivery")
        key = vein, branch
        c.ecology._spent[key] = spans
        c.reserves._claimed.pop(key, None)
        c.reserves._joined.add(key)
        self._log(len(c._journal), "spend", estate, kind, amount,
                  None if since is None else Fraction(since), reason)

    def chamber(self, estate, body, *, reason, duration=45):
        """Resolve a completed sitting, committing a distinct time slot and raw qi."""
        from .turn_tasks import _free
        c, site = self._c, self._site(estate)
        body, reason = label(body), label(reason)
        owner = c.people.owner(body)
        world, end = c.atlas.place(site).world, self._clock(estate)
        start = end - _count(duration)
        c.harvest._present(body, site)
        if duration < 15 or start < 0 or c.history.reading_at(world, c.atlas.arrived(body)) > start:
            raise ValueError("attend the chamber for at least fifteen minutes")
        _free(c, owner, world, start, end)
        pool = c.reserves.get(body, "qi")
        if pool.innate or pool.amount >= pool.capacity or c.progression.get(owner).rank < 3:
            raise ValueError("establish Qi Gathering and a receiving reserve")
        sessions = self._sittings.get(estate, ())
        if sum(t > start for t in sessions) >= c.estates.capacity(estate, "chamber"):
            raise ValueError("no chamber available for this interval")
        source = self._require(estate)
        quality = c.estates.quality(estate, "chamber")
        matched = (source.affinity != "neutral" and c.roots.history(body)
                   and source.affinity in c.roots.root(body).affinities)
        per = 1 if matched or quality >= 4 else 2
        rate_limit = c.spiritual_resources.chamber_limit(estate, body, start, duration, quality)
        gain = min(rate_limit, pool.capacity - pool.amount,
                   self.available(estate, "chamber", since=start) // per)
        if gain <= 0:
            raise ValueError("insufficient delivered qi or practice time")
        first = len(c._journal)
        lot = f"chamber/{estate}/{len(sessions)}"
        if (body, lot) in c.reserves._lots:
            raise ValueError("this sitting's intake is already recorded")
        c.calendar.add(lot, Routine(world, reason, start, duration, place=site,
                                    participants=(owner,)))
        c.reserves._draw(body, lot, source.vein, self.branch(estate, "chamber"),
                         gain * per, since=start)
        c.reserves.refine(body, lot, "qi", gain * per, method=reason, yielded=gain)
        self._sittings.setdefault(estate, []).append(end)
        self._log(first, "chamber", estate, body, reason, duration)
        return gain

    def seed(self, estate, steward, *, members, seed, kind, vein=None):
        """Open a mature estate with a finite reserve of propagation stock, once."""
        c = self._c
        if vein is not None and type(vein) is not bool:
            raise ValueError("use true, false or omit the vein choice")
        estate, kind = label(estate), label(kind)
        members = _count(members, zero=True)
        site = self._site(estate)
        slots = c.estates.capacity(estate, "garden")
        if slots and steward and kind != "founder":
            c.harvest._present(steward, site)
            c.harvest._new(estate + "/seed")
            if self.plots(estate) or estate + "/field" in self._plots:
                raise ValueError("opening beds are already occupied")
        size = max(1, len(str(members)))
        rng = Random(f"estate/{seed}/{estate}/growth")
        chance = min(90, size * 15) if kind in ("sect", "clan") else 0
        if vein or (vein is None and rng.randrange(100) < chance):
            source = self.link(estate, grade=rng.randint(1, size),
                               affinity=rng.choice(("Wood", "Water", "Earth", "Fire", "Metal")),
                               reason="The original district survey traces an accessible spring.")
            uses = {k: 1 for k in ("garden", "chamber", "furnace", "formation")
                    if c.estates.capacity(estate, k)}
            self.allocate(estate, uses, reason="Initial distribution agreed by the occupants.")
        else:
            source = self.spring(estate)
        if not slots or not steward or kind == "founder":
            return
        if source and kind in ("sect", "clan"):
            crop = Cultivar("Spirit reed", "stem", 7 * DAY, 3, qi=2, affinity=source.affinity,
                            shelf_life=14 * DAY)
        else:
            crop = Cultivar("Mustard greens", "bundle", 21 * DAY, 4, shelf_life=3 * DAY)
        key = estate + "/seed"
        c.harvest.reap(key, Crop(crop.name + " cuttings", "cutting", site, steward, slots, 3,
                                 "Prior season", steward, c.estates.get(estate).owner,
                                 "Kept for planting", "Propagation stock at the opening."))
        self.plant(estate + "/field", estate, steward, crop, plots=slots, seed=key,
                   reason="The next growing cycle begins with seed from the previous crop.")

    def plots(self, estate):
        return tuple(k for k, p in self._plots.items() if p.estate == estate)

    def yields(self, estate):
        return tuple(self._produce.get(label(estate), ()))

    def stock(self, estate):
        h, site = self._c.harvest, self._site(estate)
        return tuple(p.lot for p in self.yields(estate)
                     if p.lot and h.lot(p.lot).place == site and h.available(p.lot))

    def _stock(self, estate, steward, lot, count):
        site = self._site(estate)
        goods = self._c.harvest._check(lot, count)
        if goods.place != site or goods.holder != steward:
            raise ValueError("the estate worker must hold the stock on site")

    def _output(self, estate, steward, lot, name, unit, count, quality, life=None):
        c = self._c
        if count:
            owner = c.estates.get(estate).owner
            c.harvest.reap(lot, Crop(name, unit, self._site(estate), steward, 1, count,
                                     owner, steward, owner, "Estate account",
                                     f"Inspected work of quality {quality}", shelf_life=life,
                                     weight=1))
        result = Produce(c.now, name, lot if count else "", count, quality)
        self._produce.setdefault(estate, []).append(result)
        return result

    def plant(self, key, estate, steward, variety, *, seed, plots=1, reason):
        key, estate, steward, seed, reason = map(label, (key, estate, steward, seed, reason))
        c, plots = self._c, _count(plots)
        if not isinstance(variety, Cultivar) or key in self._plots:
            raise ValueError("give a cultivar and a free field")
        if variety.qi:
            self._require(estate)
        occupied = sum(self._plots[k].plots for k in self.plots(estate))
        if plots + occupied > c.estates.capacity(estate, "garden"):
            raise ValueError("insufficient free planting beds")
        self._stock(estate, steward, seed, plots)
        row = Planting(estate, steward, variety, plots, seed, self._clock(estate),
                       c.estates.quality(estate, "garden"))
        first = len(c._journal)
        c.harvest.use(seed, plots, reason=reason)
        self._plots[key] = row
        self._log(first, "plant", key, estate, steward, asdict(variety), seed, plots, reason)
        return row

    def pick(self, key, lot):
        """Settle one planted crop. A shortfall or frost can leave the whole crop barren."""
        key, lot = label(key), label(lot)
        c, row = self._c, self._plots[key]
        estate, crop = row.estate, row.variety
        now = self._clock(estate)
        if now < row.planted + crop.duration:
            raise ValueError("crop is still growing")
        c.harvest._new(lot)
        c.harvest._present(row.holder, self._site(estate))
        quality = min(row.quality, c.estates.quality(estate, "garden"))
        if quality and key in c.formations._crops:
            quality = min(5, quality + c.formations._crops[key])
        capacity = c.estates.capacity(estate, "garden")
        # Earlier plantings have first call on surviving beds.
        for other in self.plots(estate):
            if other == key:
                break
            capacity -= self._plots[other].plots
        beds = max(0, min(row.plots, capacity))
        yield_count = (beds * crop.per_plot * (7 + quality) + 5) // 10
        if 1 + int((now % YEAR) * 4 // YEAR) not in crop.seasons or not quality:
            yield_count = 0
        if crop.shelf_life and now >= row.planted + crop.duration + crop.shelf_life:
            yield_count = 0
        first = len(c._journal)
        if crop.qi:
            source = self._require(estate)
            matched = (crop.affinity == source.affinity or "neutral" in
                       (crop.affinity, source.affinity))
            cost = crop.qi * (1 if matched else 2)
            supply = self.available(estate, "garden", since=row.planted)
            yield_count = min(yield_count, supply // cost)
            if yield_count:
                self.spend(estate, "garden", yield_count * cost, since=row.planted,
                           reason="Irrigate " + key)
        result = self._output(estate, row.holder, lot, crop.name, crop.unit, yield_count,
                              quality, crop.shelf_life)
        del self._plots[key]
        c.formations._crops.pop(key, None)
        self._log(first, "pick", key, lot, asdict(result))
        return result

    def _next_lot(self, estate):
        # GM-assigned IDs and shipment keys share the same namespace.
        book = self._c.harvest
        n = len(self._produce.get(estate, ()))
        while (lot := f"{estate}/produce/{n}") in book._history or lot in book._shipments:
            n += 1
        return lot

    def work(self, estate, steward):
        """Harvest mature beds and tend herds once. No retroactive compounding."""
        c, estate, steward = self._c, label(estate), label(steward)
        c.harvest._present(steward, self._site(estate))
        now = self._clock(estate)
        notes = []
        for field in self.plots(estate):
            row = self._plots[field]
            if row.holder != steward or now < row.planted + row.variety.duration:
                continue
            result = self.pick(field, self._next_lot(estate))
            notes.append(f"{result.name} × {result.quantity}")
            free = c.estates.capacity(estate, "garden") - sum(
                self._plots[k].plots for k in self.plots(estate))
            seed = c.harvest.lot(row.seed)
            count = min(free, row.plots, c.harvest.available(row.seed))
            if count > 0 and seed.holder == steward and seed.place == self._site(estate):
                self.plant(field, estate, steward, row.variety, seed=row.seed, plots=count,
                           reason="Use reserved seed for the next crop.")
                if count < row.plots:
                    notes.append(f"Only {count} of {row.plots} beds replanted.")
            else:
                notes.append("Replanting awaits seed or space.")
        for name, herd in tuple(self._herds.items()):
            if (herd.estate == estate and herd.keeper == steward and now >= herd.last + herd.cycle):
                if c.background.protected().intersection(herd.animals):
                    notes.append(f"{name} awaits a personal decision.")
                    continue
                result = self.tend(name, self._next_lot(estate))
                notes.append(f"{result.name} × {result.quantity}" if result else
                             f"{name} needs feed, care, pasture or a birth review.")
        return ", ".join(notes) or "No crop or herd due."

    def herd(self, key):
        return self._herds[label(key)]

    def pending(self, key):
        return tuple(b for b in self._broods.values() if b.herd == key)

    def pasture_free(self, estate):
        occupied = sum(len(h.animals) + len(self.pending(k)) for k, h in self._herds.items()
                       if h.estate == estate)
        return self._c.estates.capacity(estate, "pasture") - occupied

    def house(self, key, estate, keeper, animals, *, feed, product, unit, reason,
              ration=1, cycle=DAY, gestation=30 * DAY, maturity=90 * DAY):
        """House existing individuals. The keeper attests the feed and product fit this species."""
        key, estate, keeper, feed, product, unit, reason = map(
            label, (key, estate, keeper, feed, product, unit, reason))
        c = self._c
        animals = _labels(animals)
        if key in self._herds or not animals or len(set(animals)) != len(animals):
            raise ValueError("give a new herd and distinct individuals")
        if len(animals) > self.pasture_free(estate):
            raise ValueError("insufficient free pasture")
        if any(set(h.animals).intersection(animals) for h in self._herds.values()):
            raise ValueError("already housed")
        species = c.beasts.get(animals[0]).species
        for animal in animals:
            c.harvest._present(animal, self._site(estate))
            if c.beasts.get(animal).species != species:
                raise ValueError("house each species separately")
        self._stock(estate, keeper, feed, _count(ration) * len(animals))
        row = Herd(estate, keeper, species, animals, feed, ration, _count(cycle),
                   product, unit, _count(gestation), _count(maturity), self._clock(estate))
        self._herds[key] = row
        for animal in animals:
            if c.beasts.get(animal).maturity == "young":
                self._young.setdefault(animal, 0)
        self._log(len(c._journal), "house", key, asdict(row), reason)
        return row

    def resupply(self, key, feed, *, reason):
        key, feed, reason = map(label, (key, feed, reason))
        herd = self.herd(key)
        self._stock(herd.estate, herd.keeper, feed, herd.ration * len(herd.animals))
        self._herds[key] = replace(herd, feed=feed)
        self._log(len(self._c._journal), "resupply", key, feed, reason)

    def release(self, key, animal, *, reason):
        """Remove a death, departure or transfer from the roster without changing the person."""
        key, animal, reason = map(label, (key, animal, reason))
        h = self.herd(key)
        if animal not in h.animals or any(animal in b.parents for b in self.pending(key)):
            raise ValueError("check the herd and resolve any pending birth first")
        remaining = tuple(a for a in h.animals if a != animal)
        if remaining:
            self._herds[key] = replace(h, animals=remaining)
        else:
            del self._herds[key]
        self._log(len(self._c._journal), "release", key, animal, reason)

    def resolve_brood(self, child, *, reason):
        """Record that this pregnancy will no longer be resolved in this pasture."""
        child, reason = label(child), label(reason)
        del self._broods[child]
        self._log(len(self._c._journal), "resolve_brood", child, reason)

    def _birth(self, brood):
        c = self._c
        site = self._site(self.herd(brood.herd).estate)
        parent = c.people.body(brood.inherited_from)
        birth = Birth(brood.child, Person(brood.name, homes=(site,)),
                      Body(parent.form, senses=parent.senses, needs=parent.needs), brood.parents)
        row = LifeEvent(site, birth, brood.evidence, False, ())
        birth.check(c.lineages, row)
        return row

    def breed(self, key, parents, child, *, name, inherited_from, evidence, agreement):
        key, child, name, source, evidence, agreement = map(
            label, (key, child, name, inherited_from, evidence, agreement))
        c, herd = self._c, self.herd(key)
        parents = _labels(parents)
        now = self._clock(herd.estate)
        if (len(parents) != 2 or len(set(parents)) != 2 or source not in parents
                or not set(parents).issubset(herd.animals) or child in self._broods
                or any(set(parents).intersection(p.parents) for p in self.pending(key))):
            raise ValueError("choose two available parents and a new offspring")
        if (self.pasture_free(herd.estate) < 1 or herd.missed or now >= herd.last + herd.cycle
                or any(c.beasts.get(p).maturity != "adult" for p in parents)):
            raise ValueError("need room, mature parents and regular care")
        for who in (*parents, herd.keeper):
            c.harvest._present(who, self._site(herd.estate))
        if not (set(parents).issubset(c.social.proposal(agreement).participants)
                and c.social.agreed(agreement)):
            raise ValueError("both parents must agree")
        brood = Brood(key, parents, child, name, source, now + herd.gestation, evidence)
        self._birth(brood)
        self._broods[child] = brood
        self._log(len(c._journal), "breed", asdict(brood), agreement)
        return brood

    def tend(self, key, lot):
        """One cycle only. Missed care depresses the next yield and delays growth."""
        key, lot = label(key), label(lot)
        c, h = self._c, self.herd(key)
        site, now = self._site(h.estate), self._clock(h.estate)
        cycles = (now - h.last) // h.cycle
        if cycles < 1:
            raise ValueError("next feeding is not due")
        c.harvest._new(lot)
        c.harvest._present(h.keeper, site)
        first = len(c._journal)
        count = len(h.animals) * h.ration
        try:
            self._stock(h.estate, h.keeper, h.feed, count)
            for who in h.animals:
                c.harvest._present(who, site)
                if c.beasts.get(who).species != h.species:
                    raise ValueError("species changed")
            if self.pasture_free(h.estate) < 0:
                raise ValueError("overcrowded pasture")
            # An identity may have entered play between a pregnancy and its due date.
            # All birth checks finish before feed is spent or any person is changed.
            due = [(b, self._birth(b)) for b in self.pending(key) if now >= b.due]
        except (KeyError, ValueError):
            self._herds[key] = replace(h, last=now, missed=h.missed + cycles)
            self._log(first, "tend", key, lot, None)
            return None
        quality = c.estates.quality(h.estate, "pasture")
        adults = sum(c.beasts.get(who).maturity == "adult" for who in h.animals)
        quantity = max(0, (adults * (2 + quality) + 2) // 5 - h.missed - (cycles - 1))
        c.harvest.use(h.feed, count, reason="Feeding " + key)
        for who in h.animals:
            if who in self._young:
                self._young[who] += h.cycle
                if self._young[who] >= h.maturity:
                    c.beasts.revise(who, replace(c.beasts.get(who), maturity="adult"),
                                    reason="Raised through fed cycles at " + site)
                    del self._young[who]
        animals = list(h.animals)
        for b, row in due:
            row.change.apply(c.lineages, row, None)
            source = c.beasts.get(b.inherited_from)
            c.beasts.identify(b.child, Beast(h.species, "young", "learning", "unassessed",
                               b.evidence, "find shelter", "separation", bloodline=source.bloodline,
                               territory=(site,)))
            animals.append(b.child)
            self._young[b.child] = 0
            del self._broods[b.child]
        result = self._output(h.estate, h.keeper, lot, h.product, h.unit, quantity, quality)
        self._herds[key] = replace(h, animals=tuple(animals), last=now, missed=0)
        self._log(first, "tend", key, lot, asdict(result))
        return result

    def _replay(self, event):
        c = self._c
        first = len(c._journal)
        match event:
            case ["link", estate, grade, affinity, condition, vein, reason, _]:
                self.link(estate, grade=grade, affinity=affinity, condition=condition,
                          vein=vein, reason=reason)
            case ["revise", estate, condition, grade, affinity, reason, _]:
                self.revise(estate, condition=condition, grade=grade, affinity=affinity,
                            reason=reason)
            case ["allocate", estate, dict() as rates, reason, _]:
                self.allocate(estate, {k: Fraction(v) for k, v in rates.items()}, reason=reason)
            case ["spend", estate, kind, amount, since, reason, _]:
                self.spend(estate, kind, Fraction(amount), reason=reason,
                           since=None if since is None else Fraction(since))
            case ["chamber", estate, body, reason, duration, _]:
                self.chamber(estate, body, reason=reason, duration=duration)
            case ["plant", key, estate, steward, dict() as variety, seed, plots, reason, _]:
                self.plant(key, estate, steward, Cultivar(**variety), seed=seed, plots=plots,
                           reason=reason)
            case ["pick", key, lot, _, _]:
                self.pick(key, lot)
            case ["house", key, dict() as herd, reason, _]:
                self.house(key, **{k: v for k, v in herd.items()
                                   if k not in ("species", "last", "missed")}, reason=reason)
            case ["resupply", key, feed, reason, _]:
                self.resupply(key, feed, reason=reason)
            case ["release", key, animal, reason, _]:
                self.release(key, animal, reason=reason)
            case ["resolve_brood", child, reason, _]:
                self.resolve_brood(child, reason=reason)
            case ["breed", dict() as b, agreement, _]:
                self.breed(b["herd"], b["parents"], b["child"], name=b["name"],
                           inherited_from=b["inherited_from"], evidence=b["evidence"],
                           agreement=agreement)
            case ["tend", key, lot, _, _]:
                self.tend(key, lot)
            case _:
                raise ValueError("unknown husbandry event")
        expected = json.dumps(c._journal[-1][1:], default=str, sort_keys=True)
        if len(c._journal) != first + 1 or expected != json.dumps(event, sort_keys=True):
            raise ValueError("invalid husbandry event")
