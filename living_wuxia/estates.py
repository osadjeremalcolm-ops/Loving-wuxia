"""Physical capacity for local households, enterprises, public works and schools.

A bank of similar installations is one record, regardless of population. Projects
commit ordinary district resources. Capacity is read at the time of use so that
a missed assessment, a broken kiln or the loss of a lease can matter immediately.
"""

from dataclasses import asdict, dataclass, replace
from random import Random

from .creation import POWER
from .districts import Stage, Works
from .era_scale import DAY
from .geography import label
from .harvest import _exact
from .rulings import Factor
from .standards import _count


MONTH = 30 * DAY
_CITY = {"yard": "yard", "kiln": "furnace", "field": "garden", "vault": "vault"}


@dataclass(frozen=True, slots=True)
class Installation:
    """One kind of facility, aggregated into parallel working slots at a site."""

    kind: str
    slots: int
    quality: int
    grade: int = 1
    condition: int = 100
    upkeep: int = 1

    def __post_init__(self):
        object.__setattr__(self, "kind", label(self.kind))
        _count(self.slots, positive=True)
        if _count(self.grade, positive=True) > len(POWER):
            raise ValueError("choose an existing creation grade")
        _count(self.upkeep)
        if _count(self.quality, positive=True) > 5 or _count(self.condition) > 100:
            raise ValueError("quality must be 1–5 and condition 0–100")

    @property
    def available(self):
        if not self.condition:
            return 0
        return max(1, self.slots * self.condition // 100)

    @property
    def effective(self):
        return (self.quality * self.condition + 99) // 100


@dataclass(frozen=True, slots=True)
class Estate:
    owner: str
    place: str
    kind: str
    custodian: str
    buildings: tuple[Installation, ...]


@dataclass(frozen=True, slots=True)
class ProjectEstimate:
    bundles: int
    work_minutes: int
    materials: int
    wages: int

    @property
    def total(self):
        return self.materials + self.wages


@dataclass(frozen=True, slots=True)
class EstateReport:
    owner: str
    place: str
    kind: str
    members: int
    facilities: tuple[Installation, ...]
    monthly: int
    arrears: int
    works: tuple[str, ...]

    def render(self):
        lines = [f"{self.kind} · {self.owner} · {self.place}",
                 f"Roll {self.members} · monthly maintenance {self.monthly} copper · due {self.arrears}"]
        for unit in self.facilities:
            lines.append(f"{unit.kind} · slots {unit.available}/{unit.slots} · grade {unit.grade}"
                         f" · working quality {unit.effective}/5 · condition {unit.condition}%")
        if self.works:
            lines.append("Under construction · " + ", ".join(self.works))
        return "\n".join(lines)


def _layout(kind, n, rng):
    """Local scenario assumptions. An established roll represents occupied seats too."""
    spare = max(1, n // 10)
    seats = n + spare
    if kind in ("sect", "clan"):
        if n < 2:
            return {}
        result = {"yard": seats, "dormitory": seats, "kitchen": seats, "library": max(1, n // 5),
                  "garden": max(2, n // 3)}
        for minimum, divisor, names in (
                (6, 6, ("chamber",)), (12, 12, ("pasture", "forge", "workshop")),
                (24, 24, ("furnace", "clinic")), (60, 60, ("vault", "formation"))):
            if n >= minimum:
                for name in names:
                    result[name] = max(2 if name == "pasture" else 1, n // divisor)
        return result
    if kind in ("home", "household"):
        return {"kitchen": seats, "dormitory": seats, "garden": max(2, n // 3)}
    if kind in ("civic", "public"):
        return {name: max(1, n // rng.randint(20, 100))
                for name in ("kitchen", "clinic", "workshop", "yard", "library")}
    if kind in ("founder", "city"):
        return {}
    return {"workshop": max(1, n // 3), "vault": max(1, n // 10)}


class Estates:
    def __init__(self, session):
        self._session = session
        self._sites = {}
        self._paid = {}        # (estate, kind) -> local minute of last covered anniversary
        self._projects = {}    # (estate, kind) -> works ID, intended replacement, lease revision
        self._adopted = set()
        self._damage = {}      # wear of older, lease-bound facilities by installation
        self._links = {}

    def _log(self, *fields):
        self._session._journal.append(["estate", *fields])

    def keys(self):
        return tuple(self._sites)

    def get(self, key):
        return self._sites[label(key)]

    def _now(self, key):
        return self._session.districts._local(self.get(key).place)

    def _active(self, key):
        c, site = self._session, self.get(key)
        world = c.atlas.place(site.place).world
        return (c.interiors.active(world) and (site.owner not in c.institutions._history
                or c.institutions.active(site.owner)))

    def can_spend(self, key, by):
        by = label(by)
        c, site = self._session, self.get(key)
        if not self._active(key):
            return False
        if site.owner in c.institutions._history:
            return by in c.institutions.members(site.owner) and c.institutions.has(site.owner, by, "spend")
        if "treasury" in c.households._rights.get(site.owner, {}):
            return c.households.can_act(site.owner, "treasury", by, place=site.place)
        if by in c.people._people and c.people.experience(by).state != "active":
            return False
        if site.owner in c.districts._funds:
            return c.districts.fund(site.owner).custodian == by
        return by == site.custodian

    def _permit(self, key, by):
        if not self.can_spend(key, by):
            raise ValueError("no current authority to spend for this estate")

    def establish(self, key, owner, place, *, kind="private", reason="Opening survey.",
                  buildings=(), custodian=None):
        """Record pre-existing assets once. Later construction uses begin and finish."""
        key, owner, place, kind, reason = map(label, (key, owner, place, kind, reason))
        c = self._session
        now = c.districts._local(place)
        if not c.interiors.active(c.atlas.place(place).world):
            raise ValueError("the site has been lost")
        if key in self._sites:
            raise ValueError("this estate already has a survey")
        if owner in c.institutions._history:
            if not c.institutions.active(owner):
                raise ValueError("a dissolved charter cannot commission a survey")
            if custodian is None:
                custodian = next((r.person for r in c.institutions.roll(owner)
                                  if r.until is None and c.institutions.has(owner, r.person, "spend")), owner)
        elif "treasury" in c.households._rights.get(owner, {}):
            custodian = c.households.holder(owner, "treasury")
        elif owner in c.districts._funds:
            custodian = c.districts.fund(owner).custodian
        if kind == "city":
            if (not any(owner in c.sects.schools(hub) for hub in c.sects.history())
                    or c.institutions.get(owner).seat != place
                    or any(s.owner == owner and s.kind == "city" for s in self._sites.values())):
                raise ValueError("survey one existing city charter at its leased compound")
        units = tuple(Installation(**b) if isinstance(b, dict) else b for b in buildings)
        if not all(isinstance(b, Installation) for b in units):
            raise ValueError("supply installations")
        kinds = {b.kind for b in units}
        if len(kinds) != len(units) or (kind == "city" and kinds.intersection(_CITY.values())):
            raise ValueError("count each bank of facilities once")
        steward = owner if custodian is None else label(custodian)
        estate = Estate(owner, place, kind, steward, units)
        self._sites[key] = estate
        for b in units:
            self._paid[key, b.kind] = now
        self._log("survey", key, owner, place, kind, reason, steward, [asdict(b) for b in units])
        return estate

    def seed(self, key, owner, place, *, members, seed, kind, reason="Local inventory.",
             custodian=None):
        """Generate an opening inventory and persist the results rather than a generator call."""
        n, kind = _count(members), label(kind)
        rng = Random(f"{seed}/estate/{key}")
        units = []
        for name, slots in _layout(kind, n, rng).items():
            scale = min(3, max(0, len(str(n)) - 1))
            quality = min(5, max(1, rng.randint(1, 3) + scale))
            grade = 1 + scale if kind in ("sect", "clan") else 1
            units.append(Installation(name, slots, quality, grade, upkeep=max(1, slots * grade // 10)))
        return self.establish(key, owner, place, kind=kind, reason=reason,
                              buildings=units, custodian=custodian)

    def _city_units(self, key):
        """City leases carry their own rent. Losing a strip also removes its fixtures."""
        from .sect_estate import facilities
        site = self.get(key)
        if site.kind == "city":
            for code in facilities(self._session, site.owner):
                kind = _CITY[code]
                revision = len(self._session.districts.history(site.owner + "/works/" + code))
                condition = self._damage.get((key, kind, revision), 100)
                yield Installation(kind, 2, 3, condition=condition, upkeep=0), revision

    def _periods(self, key, kind):
        return (self._now(key) - self._paid[key, kind]) // MONTH

    def due(self, key):
        return sum(self._periods(key, b.kind) * b.upkeep for b in self.get(key).buildings)

    def upkeep(self, key, *, by, supplier):
        key, by, supplier = map(label, (key, by, supplier))
        self._permit(key, by)
        amount = self.due(key)
        if not amount:
            raise ValueError("no maintenance assessment has fallen due")
        c = self._session
        before = len(c._journal)
        c.markets.pay(self.get(key).owner, supplier, amount, "Maintenance of " + key)
        for b in self.get(key).buildings:
            self._paid[key, b.kind] += self._periods(key, b.kind) * MONTH
        c._journal[before:] = [["estate", "upkeep", key, by, supplier, amount]]
        return amount

    def _units(self, key):
        live = self._active(key)
        for b in self.get(key).buildings:
            # The first assessment can be paid at the anniversary without any loss.
            overdue = max(0, self._periods(key, b.kind) - 1) if b.upkeep else 0
            condition = max(0, b.condition - 20 * overdue)
            if not live or (key, b.kind) in self._projects:
                condition = 0
            yield replace(b, condition=condition)
        if live:
            for b, revision in self._city_units(key):
                yield replace(b, condition=0) if (key, b.kind) in self._projects else b

    def _unit(self, key, kind):
        key, kind = label(key), label(kind)
        return next((b for b in self._units(key) if b.kind == kind), None)

    def stations(self, key, kind):
        """Working slots, effective workmanship and grade for each independent bank."""
        key, kind = label(key), label(kind)
        if (key, kind) in self._session.architecture._physical:
            return ()
        unit = self._unit(key, kind)
        original = ((unit.available, unit.effective, unit.grade),) if unit and unit.available else ()
        return original + tuple(self._session.architecture.banks(key, kind))

    def capacity(self, key, kind):
        return sum(n for n, _, _ in self.stations(key, kind))

    def quality(self, key, kind):
        return max((q for _, q, _ in self.stations(key, kind)), default=0)

    def grade(self, key, kind):
        return max((g for _, _, g in self.stations(key, kind)), default=0)

    def factor(self, key, kind, *, required_grade=1):
        required_grade = _count(required_grade, positive=True)
        quality = max((q for _, q, g in self.stations(key, kind) if g >= required_grade), default=0)
        if not quality:
            raise ValueError("no working installation with the required grade")
        unit = self._unit(key, kind)
        suffix = f" · {unit.condition}%" if unit and unit.effective == quality else ""
        return Factor("equipment", quality - 3, f"{key} · {kind}{suffix}")

    def report(self, key):
        key = label(key)
        site = self.get(key)
        members = (self._session.organisations.report(site.owner).direct
                   if site.owner in self._session.institutions._history else 0)
        buildings = []
        a = self._session.architecture
        for unit in self._units(key):
            if (key, unit.kind) in a._physical:
                wing = unit.kind.removeprefix("@wing/")
                if not a.status(wing).slots:
                    unit = replace(unit, condition=0)
            buildings.append(unit)
        return EstateReport(site.owner, site.place, site.kind, members, tuple(buildings),
                            sum(b.upkeep for b in site.buildings), self.due(key),
                            tuple(kind for owner, kind in self._projects if key == owner))

    def _replace(self, key, unit):
        site = self.get(key)
        rows = tuple(unit if b.kind == unit.kind else b for b in site.buildings)
        if unit not in rows:
            rows += (unit,)
        self._sites[key] = replace(site, buildings=rows)

    def wear(self, key, kind, amount, *, reason):
        key, kind, reason = map(label, (key, kind, reason))
        _count(amount, positive=True)
        if not self._unit(key, kind):
            raise ValueError("no such installation")
        for b, revision in self._city_units(key):
            if b.kind == kind:
                self._damage[key, kind, revision] = max(0, b.condition - amount)
                break
        else:
            original = next(b for b in self.get(key).buildings if b.kind == kind)
            self._replace(key, replace(original, condition=max(0, original.condition - amount)))
        self._log("wear", key, kind, amount, reason)
        return self._unit(key, kind)

    def link(self, key, opening, *, teachers, commuters=0, occupied=None, independent=None):
        """Pledge the shared premises to a published intake. Keep external provision separate."""
        key, opening = label(key), label(opening)
        c, site = self._session, self.get(key)
        if (not self._active(key) or c.admissions.school(opening) != site.owner
                or c.admissions.closure(opening)):
            raise ValueError("link an active local intake")
        if any(k == key and other != opening and not c.admissions.closure(other)
               for other, (k, *_) in self._links.items()):
            raise ValueError("the premises are already pledged to a different intake")
        if opening in self._links and self._links[opening][0] != key:
            raise ValueError("the intake already draws on other premises")
        if occupied is not None:
            _count(occupied)
        evidence = None
        if independent is not None:
            independent = label(independent)
            evidence = len(c.organisations.provisions(opening))
            if not evidence:
                raise ValueError("record the additional provision before certifying its source")
        self._links[opening] = (key, _count(teachers), _count(commuters), occupied, evidence)
        self._log("link", key, opening, teachers, commuters, occupied, independent)

    def intake(self, opening, used, promised, *, forecast=None):
        """Supply counts for Organisations.intake. No member is dismissed on a shortage."""
        if opening not in self._links:
            return {}
        key, teaching, commuters, residents, evidence = self._links[opening]
        changes = {}
        if forecast is not None:
            changes, travel, tutors = forecast
            if travel is not None:
                commuters = travel
            if tutors is not None:
                teaching = tutors

        def slots(kind):
            return changes[kind] if kind in changes else self.capacity(key, kind)

        if residents is None:
            members = self._session.organisations.report(self.get(key).owner).direct
            residents = max(0, members - used)
        beds = max(0, slots("dormitory") - residents)
        meals = max(0, slots("kitchen") - residents)
        campus = {"lodging": beds + commuters, "meals": meals,
                  "teaching": min(teaching, slots("yard"))}
        # A duplicate description must never keep a collapsed dormitory open.
        # Retain ordinary provision for missing facilities, e.g. a lone founder
        # with no buildings but a visiting teacher and a pupil living at home.
        if evidence == len(self._session.organisations.provisions(opening)):
            return {name: places + promised.get(name, 0) for name, places in campus.items()}
        for name, kind in (("lodging", "dormitory"), ("meals", "kitchen"), ("teaching", "yard")):
            if (kind not in changes and self._unit(key, kind) is None
                    and (key, kind) not in self._session.architecture._banks):
                campus[name] = max(campus[name], promised.get(name, 0))
        return campus

    def refresh(self, key):
        """Preview the live reports for all openings affected by work at a site."""
        self.get(key)
        return {o: self._session.organisations.intake(o)
                for o, (estate, *_) in self._links.items() if estate == key}

    def bundles(self, key, target, *, service=None):
        """Minimum stock units for the new capacity, after reuse of the existing works."""
        if not isinstance(target, Installation):
            raise ValueError("give a proposed installation")
        old = self._unit(key, target.kind)
        # One bundle serves ten ordinary seats or one specialist station.
        density = 10 if (service or target.kind) in ("yard", "dormitory", "kitchen", "pasture", "garden") else 1
        load = target.slots * 100
        if old and old.quality >= target.quality and old.grade >= target.grade:
            load -= min(old.slots, target.slots) * old.condition
        return max(1, (load + 100 * density - 1) // (100 * density))

    def estimate(self, key, target, market, *, material="tool", trade="smith"):
        """Quote locally valued bundles and worker time before agreeing a district stage."""
        economy = self._session.economy
        bundles = self.bundles(key, target)
        minutes = bundles * target.grade * 120 * (target.quality + 1)
        materials = bundles * economy.ask(market, material, quality=target.quality, grade=target.grade)
        return ProjectEstimate(bundles, minutes, materials, economy.wage(market, trade, minutes=minutes))

    def repair(self, key, kind, stage, *, by, reason):
        """Commission a like-for-like repair, including a currently held lease fixture."""
        unit = self._unit(key, kind)
        if not unit or unit.condition == 100:
            raise ValueError("choose an existing damaged installation")
        return self.begin(key, replace(unit, condition=100), stage, by=by, reason=reason)

    def begin(self, key, target, stage, *, by, reason, _wing=False):
        """Commit the actual construction fee, labour and supplies as a single operation."""
        key, by, reason = map(label, (key, by, reason))
        self._permit(key, by)
        c, site = self._session, self.get(key)
        if not isinstance(target, Installation) or not isinstance(stage, Stage):
            raise ValueError("give a proposed installation and district stage")
        if not _wing and (key, target.kind) in c.architecture._physical:
            raise ValueError("use the named construction plan")
        needed = self.bundles(key, target, service=_wing or None)
        if stage.duration < needed or sum(n for lot, n in stage.stock) < needed:
            raise ValueError(f"commit at least {needed} material units and one minute per unit")
        if (key, target.kind) in self._projects:
            raise ValueError("work is already in progress")
        revision = None
        if site.kind == "city" and target.kind in _CITY.values():
            revision = next((r for b, r in self._city_units(key)
                             if replace(b, condition=100) == target and b.condition < 100), None)
            if revision is None:
                raise ValueError("use the existing terrace charter to build on those plots")
        work = "estate/" + key + "/" + target.kind
        crew = c.services.quote(stage.crew)
        if crew.service.unit != "copper" or crew.total.denominator != 1:
            raise ValueError("give a whole copper bill for this contract")
        fee = int(crew.total)
        payee = crew.service.provider or stage.crew
        for lot, amount in stage.stock:
            stock = c.harvest._check(lot, amount)
            if c.people.owner(stock.holder) not in (by, payee, site.owner):
                raise ValueError("the commissioning party or builder must supply the materials")
        if stage.bills:
            # These public appropriations are already reserved by Districts.
            bills = [c.districts.bill(ref) for ref in stage.bills]
            if (c.markets.balance(site.owner) < fee
                    or any(b.fund != site.owner or b.recipient != payee or b.paid or b.terms
                    for b in bills) or sum(b.amount for b in bills) != fee):
                raise ValueError("match the reserved bills to this crew and fee")
        elif fee:
            c.markets._check(site.owner, payee, fee)
        before = len(c._journal)
        # A tentative proposal has no public effect if the district rejects the crew.
        fresh = work not in c.districts._sites
        if fresh:
            c.districts.propose(work, Works(site.place, target.kind, reason, site.owner,
                                           "Assess maintenance every thirty local days."))
        elif work not in self._adopted:
            raise ValueError("this project name is already in use")
        try:
            job = c.districts.begin(work, stage)
        except (KeyError, ValueError, TypeError):
            if fresh:
                del c.districts._sites[work], c.districts._work[work]
                del c._journal[before:]
            raise
        if stage.bills:
            for bill in stage.bills:
                c.districts.pay(bill, c.districts.bill(bill).amount, receipt=reason)
        elif fee:
            c.markets.pay(site.owner, payee, fee, reason)
        self._adopted.add(work)
        self._projects[key, target.kind] = work, target, revision
        c._journal[before:] = [["estate", "begin", key, asdict(target), asdict(stage), by, reason, fee]]
        return job

    def finish(self, key, kind, *, by, finding, interrupted=False, _wing=False):
        """An interrupted inspection preserves spent materials and the previous bank."""
        key, kind, by, finding = map(label, (key, kind, by, finding))
        self._permit(key, by)
        if not _wing and (key, kind) in self._session.architecture._physical:
            raise ValueError("inspect the named construction project")
        work, target, revision = self._projects[key, kind]
        if (not interrupted and revision is not None
                and not any(b.kind == kind and revision == r for b, r in self._city_units(key))):
            raise ValueError("the repaired lease fixture is no longer available")
        if (not interrupted and (key, kind) in self._paid and self._periods(key, kind)
                and next(b for b in self.get(key).buildings if b.kind == kind).upkeep):
            raise ValueError("clear existing maintenance charges before replacing the installation")
        c = self._session
        before = len(c._journal)
        record = c.districts.finish(work, finding, uses=() if interrupted else (kind,),
                                    interrupted=interrupted)
        if not interrupted and revision is not None:
            self._damage[key, kind, revision] = target.condition
        elif not interrupted:
            self._replace(key, target)
            self._paid[key, kind] = self._now(key)
        del self._projects[key, kind]
        c._journal[before:] = [["estate", "finish", key, kind, by, finding, interrupted]]
        return record

    def adopt(self, key, work, unit, *, by, reason):
        """Recognise an inspected local work, including a founder's newly repaired bay."""
        key, work, by, reason = map(label, (key, work, by, reason))
        self._permit(key, by)
        c, site = self._session, self.get(key)
        history = c.districts.history(work)
        if (not isinstance(unit, Installation) or self._unit(key, unit.kind)
                or (key, unit.kind) in self._projects or work in self._adopted
                or (site.kind == "city" and unit.kind in _CITY.values())
                or c.districts.site(work).place != site.place or not history
                or history[-1].finished is None or history[-1].interrupted):
            raise ValueError("use an unclaimed, completed project at these grounds")
        uses = history[-1].uses
        if unit.kind not in uses and not (unit.kind == "dormitory" and "shelter" in uses):
            raise ValueError("the inspection did not demonstrate this use")
        self._replace(key, unit)
        self._paid[key, unit.kind] = self._now(key)
        self._adopted.add(work)
        self._log("adopt", key, work, asdict(unit), by, reason)

    def _replay(self, event):
        match event:
            case ["survey", key, owner, place, kind, reason, steward, list() as rows]:
                self.establish(key, owner, place, kind=kind, reason=reason, custodian=steward,
                               buildings=rows)
            case ["begin", key, dict() as target, dict() as stage, by, reason, fee]:
                stage = Stage(**{**stage, "duration": _exact(stage["duration"])})
                self.begin(key, Installation(**target), stage, by=by, reason=reason)
                if self._session._journal[-1][-1] != _count(fee):
                    raise ValueError("construction bill changed")
            case ["finish", key, kind, by, finding, interrupted]:
                self.finish(key, kind, by=by, finding=finding, interrupted=interrupted)
            case ["adopt", key, work, dict() as unit, by, reason]:
                self.adopt(key, work, Installation(**unit), by=by, reason=reason)
            case ["upkeep", key, by, supplier, amount]:
                if self.upkeep(key, by=by, supplier=supplier) != _count(amount):
                    raise ValueError("maintenance bill changed")
            case ["wear", key, kind, amount, reason]:
                self.wear(key, kind, amount, reason=reason)
            case ["link", key, opening, teachers, commuters, occupied, independent]:
                self.link(key, opening, teachers=teachers, commuters=commuters,
                          occupied=occupied, independent=independent)
            case _:
                raise ValueError("unknown estate event")
