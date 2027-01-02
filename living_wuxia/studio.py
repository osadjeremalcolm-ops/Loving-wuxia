"""Free invention and keeper inspection across all creation disciplines.

A design may be as simple as a new fishing float. Use specialist services for
their native actions. Only novel operations need an extra mechanism here.
"""

from dataclasses import asdict, dataclass, replace
from fractions import Fraction
from math import ceil

from .creation import Design, Finish, Function, POWER
from .dao_scale import SAVING
from .energy_scale import energy_scale
from .fabrication import _attended, _reserve_time
from .geography import label
from .grades import SCARCITY, creation_guide, finish_factors, grade
from .rulings import Factor
from .standards import _count
from .training import _distinct


@dataclass(frozen=True, slots=True)
class Requirement:
    role: str
    units: int
    properties: tuple[str, ...] = ()
    material: str = ""

    def __post_init__(self):
        object.__setattr__(self, "role", label(self.role))
        _count(self.units, positive=True)
        object.__setattr__(self, "properties", _distinct(self.properties))
        if self.material != "":
            object.__setattr__(self, "material", label(self.material))


@dataclass(frozen=True, slots=True)
class Blueprint:
    grade: int
    realm: int
    parts: tuple[Requirement, ...]
    rarity: str = "Common"
    complexity: int = 1
    profession: str = ""
    path: str = ""
    stage: int = 0
    station: str = ""
    potential: int | None = None
    lineage: tuple[str, ...] = ()
    labour: int = 0
    costs: tuple[tuple[str, int], ...] = ()
    endurance: int = 100

    def __post_init__(self):
        creation_guide(self.grade, self.realm)
        if self.potential is not None and grade(self.potential).index < self.grade:
            raise ValueError("potential cannot fall below the proposed grade")
        if self.rarity not in SCARCITY or _count(self.complexity, positive=True) > 8:
            raise ValueError("choose a scarcity and complexity 1–8")
        _count(self.labour)
        _count(self.endurance, positive=True)
        if _count(self.stage) > 12 or bool(self.stage) != bool(self.path):
            raise ValueError("give the required path together with its comprehension")
        for attr in ("profession", "path", "station"):
            if getattr(self, attr) != "":
                object.__setattr__(self, attr, label(getattr(self, attr)))
        parts = tuple(self.parts)
        if not all(isinstance(p, Requirement) for p in parts):
            raise TypeError("expected material requirements")
        _distinct(p.role for p in parts)
        object.__setattr__(self, "parts", parts)
        object.__setattr__(self, "lineage", _distinct(self.lineage))
        costs = tuple((label(k), _count(v, positive=True)) for k, v in self.costs)
        _distinct(k for k, _ in costs)
        object.__setattr__(self, "costs", costs)


@dataclass(frozen=True, slots=True)
class Mechanism:
    """An authored operation with a reference output, bill, evidence and stopping rule."""
    function: Function
    grade: int
    realm: int
    output: int
    unit: str
    reserve: str = "qi"
    cost: int = 0
    wear: int = 1
    requires: tuple[str, ...] = ()
    path: str = ""
    stage: int = 0
    aids: tuple[str, ...] = ()
    minutes: int = 0
    full_only: bool = False
    tier: str = ""

    def __post_init__(self):
        if not isinstance(self.function, Function):
            raise TypeError("give the working, scope and failure of this function")
        creation_guide(self.grade, self.realm)
        for attr in ("unit", "reserve"):
            object.__setattr__(self, attr, label(getattr(self, attr)))
        if self.path != "":
            object.__setattr__(self, "path", label(self.path))
        if _count(self.stage) > 12 or bool(self.path) != bool(self.stage):
            raise ValueError("specify the operator's path and minimum comprehension")
        if self.tier != "":
            if self.cost or self.reserve != "qi" or self.realm == 1:
                raise ValueError("use a measured cost or one rated qi release")
            energy_scale(self.realm).cost(label(self.tier))
            object.__setattr__(self, "tier", label(self.tier))
        _count(self.output, positive=True)
        for n in (self.wear, self.cost, self.minutes):
            _count(n)
        for name in ("requires", "aids"):
            object.__setattr__(self, name, _distinct(getattr(self, name)))
        if bool(self.aids) != bool(self.minutes) or type(self.full_only) is not bool:
            raise ValueError("an operator aid needs a finite duration")


@dataclass(frozen=True, slots=True)
class Draft:
    spec: Blueprint
    estate: str
    place: str
    started: Fraction
    local: Fraction
    evidence: str
    bank: str
    slot: int
    workmanship: int
    wear: int = 0

    @property
    def duration(self):
        return self.spec.labour

    @property
    def ready(self):
        return self.local + self.duration


@dataclass(frozen=True, slots=True)
class Performance:
    output: Fraction
    unit: str
    cost: int
    reserve: str
    wear: int
    charges: int | None
    cautions: tuple[str, ...]
    factor: Factor


@dataclass(frozen=True, slots=True)
class Appraisal:
    kind: str
    key: str
    name: str
    grade: int
    quality: int | None
    state: str

    def compare(self, rank):
        if self.quality is None:
            raise ValueError("this work has no assessed quality yet")
        return creation_guide(self.grade, rank, self.quality)


class Studio:
    def __init__(self, session):
        self._c = session
        self._drafts = {}
        self._operations = {}
        self._receipts = {}
        self._history = {}

    def _log(self, first, action, key, *fields):
        self._c._journal[first:] = [["studio", action, key, *fields]]
        self._history.setdefault(key, []).append((self._c.now, action, fields[-1]))

    def history(self, key):
        return tuple(self._history.get(key, ()))

    def draft(self, key, maker, design, blueprint, *, estate="", collaborators=(), evidence):
        key, maker, evidence = map(label, (key, maker, evidence))
        c, spec = self._c, blueprint
        if not isinstance(spec, Blueprint) or not isinstance(design, Design):
            raise TypeError("supply the artisan's design and blueprint")
        place = c.atlas.position(maker)
        if spec.station or estate != "":
            estate = label(estate)
            if c.estates.get(estate).place != place:
                raise ValueError("begin at the intended workshop")
        if spec.path:
            c.paths.get(spec.path)
        for parent in spec.lineage:
            source = self.get(parent)
            if source.spec.potential and spec.grade > source.spec.potential:
                raise ValueError("a fundamentally different design needs an independent plan")
        local = c.districts._local(place)
        bank, slot, workmanship = "", 0, 0
        if spec.station:
            free = c.fabrication._free(estate, spec.station, grade(spec.grade).major)
            found = max(free, key=lambda row: (row[3], -row[4]), default=None)
            if not found:
                raise ValueError("no free station capable of the work")
            bank, slot, _, workmanship, _ = found
        if spec.labour:
            c.endurance.require(maker, "craft")
            _reserve_time(c, key, maker, place, spec.labour, dry=True)
        first = len(c._journal)
        work = c.creation.plan(key, maker, design, collaborators=collaborators)
        if spec.labour:
            _reserve_time(c, key, maker, place, spec.labour)
        self._drafts[key] = Draft(spec, estate, place, c.now, local, evidence, bank, slot, workmanship)
        self._log(first, "draft", key, maker, asdict(design), asdict(spec), estate,
                  work.collaborators, evidence)
        return self.get(key)

    def get(self, key):
        return self._drafts[label(key)]

    def shortage(self, key):
        """A unit serves exactly one structural role. Divided lots retain their crop."""
        c = self._c
        work = c.creation.get(key)
        result = {}
        for need in self.get(key).spec.parts:
            n = 0
            for piece in work.components:
                m = piece.material
                if m.placement != need.role or not set(need.properties) <= set(m.qualities):
                    continue
                if need.material and c.harvest.crop(c.harvest.lot(piece.lot).crop).name != need.material:
                    continue
                n += piece.quantity
            if n < need.units:
                result[need.role] = need.units - n
        return result

    def assess(self, key):
        c, d = self._c, self.get(key)
        s, w = d.spec, c.creation.get(key)
        missing = list(self.shortage(key))
        if w.finish or w.salvage:
            missing.append("already resolved")
        if c.districts._local(d.place) < d.ready:
            missing.append("labour")
        elif s.labour:
            try:
                _attended(c, key, w.maker, d)
                if c.endurance.usable_since(w.maker, "craft") > d.started:
                    missing.append("uninterrupted work")
            except ValueError:
                missing.append("attendance")
        if s.station and not any(bank == d.bank and d.slot < n and q >= d.workmanship
                                 and g >= grade(s.grade).major for bank, n, q, g in
                                 c.fabrication._banks(d.estate, s.station)):
            missing.append(s.station)
        team = (w.maker, *w.collaborators)
        for artisan in team:
            c.harvest._present(artisan, d.place)
        if s.profession:
            for artisan in team:
                who = c.people.owner(artisan)
                try:
                    practice = c.people.practice(who, s.profession)
                except KeyError:
                    continue
                if practice.qualified and set(practice.required_traits) <= c.dao.traits(artisan):
                    break
            else:
                missing.append(s.profession)
        if s.path and not any(c.dao.stage(c.people.owner(body), s.path) >= s.stage and
                              c.dao.pressure(c.people.owner(body), s.path) < 4 for body in team):
            missing.append(s.path)
        if s.costs:
            try:
                c.reserves.check(w.maker, dict(s.costs))
            except (KeyError, ValueError):
                missing.append("energy")
        return tuple(missing)

    def finish(self, key, *, quality, result, evidence, limits=(), signature=""):
        c, key = self._c, label(key)
        missing = self.assess(key)
        if missing:
            raise ValueError("unfinished obligations: " + ", ".join(missing))
        spec = self.get(key).spec
        finish_factors(quality)
        final = Finish(result, evidence, quality, POWER[grade(spec.grade).major - 1],
                       spec.rarity, limits, signature)
        first = len(c._journal)
        w = c.creation.finish(key, final, _studio=True)
        if spec.costs:
            c.reserves.spend(w.maker, dict(spec.costs), reason=evidence)
        self._log(first, "finish", key, quality, result, final.limits, signature, evidence)
        return w

    def remaining(self, key):
        d, w = self.get(key), self._c.creation.get(key)
        if not w.finish or not w.finish.quality:
            return 0
        return max(0, ceil(d.spec.endurance * finish_factors(w.finish.quality)[1]) - d.wear)

    def restore(self, key, actor, lot, units, *, role, evidence):
        key, actor, lot, role, evidence = map(label, (key, actor, lot, role, evidence))
        c, d = self._c, self.get(key)
        w = c.creation._done(key)
        part = next((p for p in d.spec.parts if p.role == role), None)
        stock = c.harvest.lot(lot)
        c.harvest._present(actor, stock.place)
        c.harvest._present(w.holder, stock.place)
        if (not d.wear or not part or stock.holder != actor or (part.material and
                c.harvest.crop(stock.crop).name != part.material)):
            raise ValueError("repair needs a damaged work and a matching local part")
        restored = min(d.wear, _count(units, positive=True) * max(1, d.spec.endurance //
                       sum(p.units for p in d.spec.parts)))
        first = len(c._journal)
        c.harvest._use(lot, units, evidence)
        self._drafts[key] = replace(d, wear=d.wear - restored)
        self._log(first, "restore", key, actor, lot, units, role, evidence)
        return restored

    def bind(self, key, mechanism, parts, *, charges=None, place=None, evidence):
        c, key, evidence = self._c, label(key), label(evidence)
        parts = _distinct(parts)
        if not isinstance(mechanism, Mechanism) or not parts:
            raise ValueError("give a working and its physical supports")
        if mechanism.path:
            c.paths.get(mechanism.path)
        if any(mechanism.grade > self.get(k).spec.grade for k in parts):
            raise ValueError("the function exceeds its supporting design")
        first = len(c._journal)
        link = c.creation.bind(key, mechanism.function, parts, charges=charges, place=place)
        self._operations[key] = mechanism
        self._log(first, "bind", key, asdict(mechanism), parts, charges, place, evidence)
        return link

    def preview(self, key, actor, *, percent=100, access=""):
        """Return a payable release. Do not grant permission, reveal secrets or spend."""
        c = self._c
        key, actor = label(key), label(actor)
        op, link = self._operations[key], c.creation.link(key)
        person = c.people.owner(actor)
        if _count(percent, positive=True) > 100 or (op.full_only and percent < 100):
            raise ValueError("unsupported release setting")
        if link.ended or link.charges == 0:
            raise ValueError("this function is exhausted or severed")
        site = c.creation._together(link.parts)
        c.harvest._present(actor, site)
        if any(c.creation.get(k).holder != actor for k in link.parts):
            label(access)
        if link.function.agreement and not c.social.agreed(link.function.agreement):
            raise ValueError("the linked agreement has lapsed")
        if link.place and not c.atlas.contains(link.place, site):
            raise ValueError("the function is out of reach")
        if not set(link.function.traits) <= c.dao.traits(actor):
            raise ValueError("incompatible operator")
        if op.requires and not set(op.requires) <= c.progression.available(person):
            raise ValueError("a required capability is absent or sealed")
        if person in c.progression._history and c.progression.sealed(person, key):
            raise ValueError("this operation is sealed")
        insight = c.dao.stage(person, op.path) if op.path else 0
        if op.path and (insight < op.stage or c.dao.pressure(person, op.path) >= 4):
            raise ValueError("the operator cannot express this Dao")
        if op.aids:
            c.progression.get(person)
        wear = ceil(Fraction(op.wear * percent, 100))
        quality, cautions = 5, []
        for k in link.parts:
            if self.remaining(k) < max(wear, 1):
                raise ValueError("an exhausted part needs repair")
            if not c.creation.proven(k):
                cautions.append(k)
            quality = min(quality, c.creation.get(k).finish.quality)
        output, _, cost = finish_factors(quality)
        raw = energy_scale(op.realm).cost(op.tier) if op.tier else op.cost
        bill = ceil(raw * cost * percent * (100 - SAVING[insight]) / 10000)
        if bill:
            c.reserves.check(actor, {op.reserve: bill})
        return Performance(op.output * output * percent / 100, op.unit, bill, op.reserve,
                           wear, link.charges, tuple(cautions),
                           Factor("equipment", quality - 3, link.function.effect))

    def use(self, key, actor, *, target, result, percent=100, access="", risked=False, success=True):
        c = self._c
        key, actor, target, result = map(label, (key, actor, target, result))
        report = self.preview(key, actor, percent=percent, access=access)
        if type(risked) is not bool or type(success) is not bool or (report.cautions and not risked):
            raise ValueError("resolve the prototype warning and give the outcome")
        op, link = self._operations[key], c.creation.link(key)
        receipt = f"studio/{len(key)}/{key}/{len(self._receipts.get(key, ()))}"
        if op.aids and success and receipt in c.progression._influences:
            raise ValueError("this reference is already in use")
        first = len(c._journal)
        c.creation.activate(key, actor, link.parts, target=target, result=result, access=access,
                            _studio=True)
        if report.cost:
            c.reserves.spend(actor, {report.reserve: report.cost}, reason=result)
        for k in link.parts:
            d = self.get(k)
            self._drafts[k] = replace(d, wear=d.wear + report.wear)
        if op.aids and success:
            c.progression.influence(receipt, c.people.owner(actor), "aid", op.aids,
                                    duration=op.minutes, source=key)
        if not success:
            report = replace(report, output=Fraction(), factor=Factor("equipment", 0, result))
        self._receipts.setdefault(key, []).append(report)
        self._log(first, "use", key, actor, target, percent, access, risked, success, result)
        return report

    def receipts(self, key):
        return tuple(self._receipts.get(key, ()))

    def inspect(self, kind, key):
        """Read live records. No duplicated copies, setters, transfers or automatic disclosures."""
        c = self._c
        kind, key = label(kind), label(key)
        match kind:
            case "invention":
                d, w = self.get(key), c.creation.get(key)
                state = "abandoned" if w.salvage else "draft"
                if w.finish:
                    state = "proven" if c.creation.proven(key) else "prototype"
                    if not self.remaining(key):
                        state = "broken"
                if key in c.formations._cores:
                    state = "incorporated into " + c.formations._cores[key]
                name, index, q = w.design.idea, d.spec.grade, w.finish.quality if w.finish else None
            case "path":
                p = c.pathcraft.get(key)
                name, index, q = p.name, p.grade, p.quality
                state = "demonstrated" if c.pathcraft.proof(key)[1] else "proposed"
            case "treasure":
                t = c.treasures.get(key)
                name, index, q = c.markets.ware(key).name, t.relic.grade, t.relic.quality
                state = "salvaged" if t.salvaged else f"{t.integrity}% integrity"
            case "batch":
                f = c.alchemy.formula(c.alchemy.firing(key).formula)
                job = c.fabrication.inspect(key)
                name, index, q, state = f.name, f.grade, job.quality or None, job.state
                if state == "finished":
                    b = c.creation.batch(key)
                    state = "expired" if b.expires <= c.reading(b.world) else f"{b.remaining} left"
            case "wing":
                p, s = c.architecture.get(key).plan, c.architecture.status(key)
                name, index, q = p.name, p.grade, p.quality
                state = ", ".join(s.faults) if s.faults else f"{s.slots} working"
            case "world":
                w = c.worldcraft.get(key)
                name, index, q = c.cosmos.get(key).profile.name, w.grade, w.quality
                state = "supported" if c.cosmos.supported(key) else "support lost"
            case "formation":
                a = c.formations.get(key)
                name, index, q, state = a.name, a.grade, a.quality, "active" if a.active else "idle"
            case "body":
                v = c.incarnations.get(key)
                name, index, q = key, v.design.grade, v.design.quality
                state = v.status
            case _:
                raise ValueError("choose invention, path, treasure, batch, wing, formation, world or body")
        return Appraisal(kind, key, name, index, q, state)

    def brief(self, subjects, *, observer=None):
        """Only explicit testimony is accessible from a character's perspective."""
        if observer is not None:
            return tuple(a for kind, key in subjects for a in
                         self._c.known(label(observer), self.subject(kind, key)))
        return tuple(self.inspect(kind, k) for kind, k in subjects)

    @staticmethod
    def subject(kind, key):
        return f"creation/{label(kind)}/{label(key)}"

    def disclose(self, kind, key, observer, *, source, statement):
        self.inspect(kind, key)
        self._c.tell(observer, self.subject(kind, key), source, statement)

    def quote(self, kind, key, market, product, *, replacement=0, freight=0):
        """Local comparison. Rarity and a buyer's need inform negotiation independently."""
        viewed = self.inspect(kind, key)
        g = grade(viewed.grade)
        if viewed.quality is None:
            raise ValueError("assess workmanship before quoting")
        return self._c.economy.quote(market, product, grade=g.major, division=g.division,
                                     quality=viewed.quality, replacement=replacement, freight=freight)

    def _replay(self, event):
        match event:
            case ["draft", key, maker, design, spec, estate, hands, e]:
                parts = tuple(Requirement(**row) for row in spec["parts"])
                self.draft(key, maker, Design(**design), Blueprint(**{**spec, "parts": parts}),
                           estate=estate, collaborators=hands, evidence=e)
            case ["finish", key, q, result, limits, signature, e]:
                self.finish(key, quality=q, result=result, limits=limits, signature=signature, evidence=e)
            case ["bind", key, op, parts, charges, place, e]:
                fn = Function(**op["function"])
                self.bind(key, Mechanism(**{**op, "function": fn}), parts, charges=charges, place=place,
                          evidence=e)
            case ["use", key, who, target, percent, access, risked, success, result]:
                self.use(key, who, target=target, percent=percent, access=access, risked=risked,
                         success=success, result=result)
            case ["restore", key, actor, lot, n, role, e]:
                self.restore(key, actor, lot, n, role=role, evidence=e)
            case _:
                raise ValueError("unknown studio event")
