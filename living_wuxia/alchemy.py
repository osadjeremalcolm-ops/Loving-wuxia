"""Measured preparations. Harvest owns the stock, Fabrication the station, Creation the doses.

Effects use the recipient's live books. A delayed release is a GM decision at
the applicable instant, so that an interruption cannot silently be skipped.
"""

from dataclasses import asdict, dataclass, replace
from fractions import Fraction
from math import ceil

from .creation import Serving
from .energy_scale import energy_scale
from .fabrication import Recipe, _range
from .geography import label
from .grades import grade
from .harvest import _count
from .integrity import _ASPECTS
from .rulings import Factor
from .spiritual_resources import standard
from .training import _distinct


def _names(record, *keys):
    for name in keys:
        object.__setattr__(record, name, label(getattr(record, name)))


@dataclass(frozen=True, slots=True)
class Ingredient:
    """One appraisal of an actual crop. Split and shipped lots keep this origin."""
    grade: int
    properties: tuple[str, ...]
    quality: int = 3
    purity: int = 9500
    years: int = 0
    maturity: int = 100
    taint: str = ""

    def __post_init__(self):
        grade(self.grade)
        object.__setattr__(self, "properties", _distinct(self.properties))
        if not self.properties:
            raise ValueError("establish an ingredient property")
        _range(self.quality, 1, 5)
        _range(self.purity, 0, 10_000)
        _range(self.maturity, 0, 100)
        _count(self.years, zero=True)
        if self.taint != "":
            _names(self, "taint")


@dataclass(frozen=True, slots=True)
class Portion:
    """Units per serving. Grade zero means match the formula at full grade."""
    role: str
    property: str
    units: int = 1
    grade: int = 0
    years: int = 0
    maturity: int = 0

    def __post_init__(self):
        _names(self, "role", "property")
        _count(self.units)
        _range(self.grade, 0, 44)
        _count(self.years, zero=True)
        _range(self.maturity, 0, 100)


@dataclass(frozen=True, slots=True)
class Formula:
    """Carrier is open vocabulary. Operation selects a checked mechanical effect."""
    name: str
    kind: str
    grade: int
    realm: int
    parts: tuple[Portion, ...]
    operation: str
    target: str
    amount: int = 1
    action: str = "practise"
    group: str = ""
    incompatible: tuple[str, ...] = ()
    traits: tuple[str, ...] = ()
    conflicts: tuple[str, ...] = ()
    counter: str = ""
    resist: str = ""
    sign: str = "A hint of light under the tongue"
    adverse: str = "The channels rasp"
    storage: str = "Seal and keep dry"
    minutes: int = 60
    difficulty: int = 2
    skill: str = ""
    dao: str = ""
    flame: str = ""
    station: str = "furnace"
    purity: int = 10_000
    onset: int = 0
    duration: int = 60
    shelf_life: int = 43_200
    mature_after: int = 0
    residue: int = 0
    veins: int = 1
    interval: int = 1
    threshold: int = 0
    cloud: str = ""
    tribulation: str = ""
    parent: str = ""

    def __post_init__(self):
        _names(self, "name", "kind", "target", "action", "sign", "adverse", "storage")
        for field in ("counter", "group", "resist", "skill", "dao", "flame", "cloud",
                      "tribulation", "parent"):
            if getattr(self, field) != "":
                _names(self, field)
        for field in ("traits", "conflicts", "incompatible"):
            object.__setattr__(self, field, _distinct(getattr(self, field)))
        object.__setattr__(self, "parts", tuple(self.parts))
        if not self.parts or not all(isinstance(p, Portion) for p in self.parts):
            raise ValueError("each ingredient needs a role and a ratio")
        _distinct(p.role for p in self.parts)
        if self.station not in ("furnace", "kitchen", "clinic", "workshop"):
            raise ValueError("choose an appropriate preparation station")
        band = grade(self.grade)
        _range(self.realm, 1, 30)
        if all((p.grade or self.grade) < self.grade for p in self.parts):
            raise ValueError("the principal ingredient must carry the formula grade")
        if set(self.traits) & set(self.conflicts):
            raise ValueError("contradictory compatibility")
        for n in (self.minutes, self.duration, self.shelf_life, self.interval, self.amount):
            _count(n)
        for n in (self.onset, self.mature_after, self.residue):
            _count(n, zero=True)
        _range(self.purity, 0, 10_000)
        _range(self.veins, 1, 9)
        _range(self.difficulty, 1, 5)
        _range(self.threshold, 0, 100)
        if self.mature_after >= self.shelf_life or (self.veins - 1) * self.interval >= self.duration:
            raise ValueError("the preparation expires before it can complete")
        op = self.operation
        if op == "restore":
            if self.target not in ("qi", "stamina"):
                raise ValueError("restore circulating qi or stamina")
            if self.target == "qi":
                _range(self.amount, 10, 10_000)  # basis points of the named realm
                if self.realm == 1 or band.major < standard(self.realm).grade:
                    raise ValueError("use stamina at I and a sufficient grade for higher qi")
        elif op == "repair":
            if self.target not in _ASPECTS:
                raise ValueError("specify the actual injured structure")
            _range(self.amount, 1, 100)
        elif op not in ("cultivation", "breakthrough", "enhancement", "longevity",
                        "poison", "antidote", "treasure", "aid"):
            raise ValueError("unknown medicinal operation")
        if self.veins > 1 and op not in ("restore", "repair"):
            raise ValueError("only a divisible recovery can be split between releases")
        if self.threshold and op != "restore":
            raise ValueError("a reserve threshold requires a recovery")

    @property
    def family(self):
        return self.group or f"{self.operation}/{self.target}"


@dataclass(frozen=True, slots=True)
class Firing:
    formula: str
    portions: int
    purity: int
    taints: tuple[str, ...]
    evidence: str

    @property
    def band(self):
        return next(name for floor, name in ((10_000, "flawless"), (9800, "crystalline"),
                    (9500, "clear"), (9000, "clean"), (8000, "clouded"),
                    (6000, "impure"), (0, "corrupt")) if self.purity >= floor)


@dataclass(frozen=True, slots=True)
class Dose:
    key: str
    serving: Serving
    incident: str
    warnings: tuple[str, ...]
    released: int
    due: Fraction
    delivered: Fraction = Fraction()
    result: str = ""
    spent: bool = False


class Alchemy:
    def __init__(self, session):
        self._c = session
        self._ingredients = {}
        self._recipes = {}
        self._firings = {}
        self._doses = {}
        self._influences = set()
        self._once = set()

    def _log(self, start, *event):
        self._c._journal[start:] = [["alchemy", *event]]

    def __contains__(self, key):
        return key in self._firings

    def ingredient(self, lot):
        return self._ingredients[self._c.harvest.lot(lot).crop][0]

    def appraise(self, lot, profile, *, evidence):
        lot, evidence = label(lot), label(evidence)
        crop = self._c.harvest._check(lot, 1).crop
        if crop in self._ingredients or not isinstance(profile, Ingredient):
            raise ValueError("appraise the whole picking once")
        self._ingredients[crop] = profile, evidence
        self._log(len(self._c._journal), "appraise", lot, asdict(profile), evidence)
        return profile

    def formula(self, key):
        return self._recipes[label(key)][0]

    def define(self, key, formula, *, evidence):
        key, evidence = label(key), label(evidence)
        if key in self._recipes or not isinstance(formula, Formula):
            raise ValueError("give this formula a new name")
        if formula.parent:
            self.formula(formula.parent)
        self._recipes[key] = formula, evidence
        self._log(len(self._c._journal), "define", key, asdict(formula), evidence)
        return formula

    def firing(self, key):
        return self._firings[label(key)]

    def _recipe(self, key):
        return self.formula(self.firing(key).formula)

    def brew(self, key, formula, estate, maker, *, lots, skill, evidence, portions=None,
             heat=0, control=0, flame="", tool=None, wage=0, by=None, commission=False,
             survived="", soul_fire="", cultivate=False, permission=""):
        """Assign one physical lot per role. Leave every unused unit in the store."""
        c = self._c
        key, formula, estate, maker, evidence = map(label, (key, formula, estate, maker, evidence))
        f = self.formula(formula)
        if key in self or not isinstance(lots, dict) or set(lots) != {p.role for p in f.parts}:
            raise ValueError("use a fresh batch and assign every role")
        if flame != "":
            flame = label(flame)
        if survived != "":
            survived = label(survived)
        c.flames.match(soul_fire, f.flame, flame)
        if f.tribulation and not survived:
            raise ValueError("establish the required flame and survival of the trial")
        names = _distinct(lots[p.role] for p in f.parts)
        stocks = []
        for p, lot in zip(f.parts, names):
            a = self.ingredient(lot)
            if (a.grade < (p.grade or f.grade) or p.property not in a.properties
                    or a.years < p.years or a.maturity < p.maturity):
                raise ValueError(f"unsuitable {p.role} from {lot}")
            stocks.append(a)
        limit = min(c.harvest.available(lot) // p.units for p, lot in zip(f.parts, names))
        count = limit if portions is None else _count(portions)
        if not count or count > limit:
            raise ValueError("insufficient stock for these proportions")
        inputs = {lot: p.units * count for p, lot in zip(f.parts, names)}
        purity = min(f.purity, sum(p.units * a.purity for p, a in zip(f.parts, stocks))
                     // sum(p.units for p in f.parts))
        taints = tuple(sorted({a.taint for a in stocks if a.taint}))
        q = min(a.quality for a in stocks)
        qi = f.operation == "restore" and f.target == "qi"
        strength = (ceil(Fraction(energy_scale(f.realm).capacity * f.amount, 10_000))
                    if qi else f.amount)
        r = Recipe("pill", f.name, f.sign, minutes=f.minutes, difficulty=f.difficulty,
                   grade=grade(f.grade).major, potency=strength, action=f.action,
                   pool=f.target if f.operation == "restore" else "stamina", duration=f.duration,
                   shelf_life=f.shelf_life, rank=f.realm, skill=f.skill, dao=f.dao,
                   traits=f.traits, conflicts=f.conflicts, infused=qi,
                   station=f.station, infusion_bps=f.amount if qi else 0,
                   fuel=2 * strength if qi else 0)
        start = len(c._journal)
        self._firings[key] = Firing(formula, count, purity, taints, evidence)
        try:
            job = c.fabrication.begin(key, estate, maker, r, inputs=inputs, skill=skill,
                    material=q, control=control, heat=heat, tool=tool, wage=wage, by=by,
                    commission=commission, evidence=evidence, soul_fire=soul_fire,
                    cultivate=cultivate, permission=permission)
        except Exception:
            del self._firings[key]
            raise
        terms = dict(lots=lots.copy(), skill=skill, evidence=evidence, portions=portions,
                     control=control, heat=heat, flame=flame, tool=tool, wage=wage, by=by,
                     commission=commission, survived=survived)
        if soul_fire or cultivate:
            terms.update(soul_fire=soul_fire, cultivate=cultivate, permission=permission)
        self._log(start, "brew", key, formula, estate, maker, terms)
        return job

    def _prepare(self, key, profile):
        row, f = self.firing(key), self._recipe(key)
        return replace(profile, purity=f"{row.band} · {row.purity}/10000", adverse=f.adverse,
                       storage=f.storage, repeated=f.family), f.onset

    def overlap(self, key, other):
        """Legacy preparations keep their recorded interaction policy."""
        if key not in self and other not in self:
            return True
        if key not in self or other not in self:
            old, new = (other, key) if key in self else (key, other)
            job = self._c.fabrication._jobs.get(old)
            return not job or job.recipe.action == self._recipe(new).action
        a, b = self._recipe(key), self._recipe(other)
        return (a.family == b.family or b.family in a.incompatible or a.family in b.incompatible)

    def live(self, effect):
        """A borrowed medicinal function expires on its original local clock."""
        source = effect.source
        if source not in self._influences or self._c.progression.effect(source) is not effect:
            return True
        s = self.dose(source).serving
        return self._c.reading(s.world) < s.ends

    def until(self, effect):
        """Project an outstanding loan or locate a spent one across past rate changes."""
        source = effect.source
        if source not in self._influences or self._c.progression.effect(source) is not effect:
            return effect.until
        s = self.dose(source).serving
        for start, local, rate in reversed(self._c.history._segments[s.world]):
            if local <= s.ends:
                return start + (s.ends - local) / rate
        raise ValueError("the preparation predates its world")

    def dose(self, key):
        return self._doses[label(key)]

    def residue(self, body):
        total = 0
        for d in self._doses.values():
            s = d.serving
            elapsed = self._c.reading(s.world) - s.ends
            if s.body == body:
                f, row = self._recipe(s.work), self.firing(s.work)
                if elapsed < f.residue:
                    total += 10_000 - row.purity
        return total

    def concerns(self, key, body):
        c, f, row = self._c, self._recipe(key), self.firing(key)
        warnings = list(c.creation.concerns(key, body))
        work = c.creation.get(key)
        if c.reading(work.finished_in) < work.finished_at + f.mature_after:
            raise ValueError("allow the preparation to mature")
        if c.progression.get(c.people.owner(body)).rank < f.realm and f.operation != "poison":
            warnings.append("recipient below working realm")
        if c.fabrication.inspect(key).quality == 1 or row.purity < 6000:
            warnings.append("unstable preparation")
        if self.residue(body) + 10_000 - row.purity > 5000:
            warnings.append("accumulated residue")
        warnings.extend(row.taints)
        return tuple(warnings)

    def _power(self, key):
        job = self._c.fabrication.inspect(key)
        # Fabrication already applied station, flame, Dao and workmanship once.
        return max(1, job.potency * self.firing(key).purity // 10_000)

    def _validate(self, dose):
        """Check an exact target before spending a serving and again before each release."""
        c, s = self._c, dose.serving
        body, incident = c.reserves._body(s.body), dose.incident
        person = c.people.owner(body)
        f = self._recipe(s.work)
        op = f.operation
        if dose.warnings or op == "poison":
            if (body, dose.key) in c.endurance._injuries:
                raise ValueError("this exposure already exists")
        if dose.warnings:
            return
        if op == "restore":
            pool = c.reserves.get(body, f.target)
            if pool.innate:
                raise ValueError("innate essence cannot be replenished here")
            if f.target == "qi":
                c.endurance.require(body, "refine", "circulate")
                if c.progression.sealed(person, "refine", "circulate"):
                    raise ValueError("a seal blocks absorption")
                profile = c.energy.profile(body)
                if self._power(s.work) > min(profile.outlet, profile.circulation) * f.veins:
                    raise ValueError("the recipient cannot conduct a release of this strength")
        if op in ("repair", "antidote"):
            if not incident:
                raise ValueError("identify the affected incident")
            losses = c.integrity.losses(body, incident)
            if op == "antidote":
                exposure = self._doses.get(incident)
                other = self._recipe(exposure.serving.work) if exposure else None
                if (not other or exposure.serving.body != body or exposure.warnings
                        or other.operation != "poison" or other.target != f.target
                        or other.grade > f.grade or not losses.get("spirit")
                        or incident not in self._influences):
                    raise ValueError("match the agent, victim and antidote grade")
            elif f.target not in losses:
                raise ValueError("the selected incident has no such injury")
            requirement = c.integrity._requirements.get((body, incident))
            if requirement and requirement != f.counter:
                raise ValueError(f"this injury requires {requirement}")
            c.regeneration._counter(body, incident, gift=f.counter)
        if op in ("enhancement", "longevity"):
            if (body, op, f.target) in self._once:
                raise ValueError("this organism has exhausted that lasting benefit")
            if op == "longevity":
                forecast = c.longevity.forecast(body)
                if not forecast or forecast.renewal.total is None:
                    raise ValueError("establish a finite prognosis")
            elif f.target in c.progression.get(person).functions:
                raise ValueError("this function is already established")
        if dose.key in c.progression._influences:
            raise ValueError("the dose identifier is already in use")

    def _ready(self, dose):
        s, c = dose.serving, self._c
        now = c.reading(s.world)
        if dose.spent or not dose.due <= now < s.ends:
            return False
        f = self._recipe(s.work)
        if f.threshold and not dose.warnings:
            pool = c.reserves.get(s.body, f.target)
            if 100 * pool.amount > f.threshold * pool.capacity:
                return False
        return True

    def _release(self, dose, evidence):
        s, c = dose.serving, self._c
        f, body, key = self._recipe(s.work), s.body, dose.key
        person = c.people.owner(body)
        op, target, power = f.operation, f.target, self._power(s.work)
        amount = Fraction()
        result, spent = f.sign, dose.released + 1 == f.veins
        if dose.warnings:
            c.integrity.harm(body, key, losses={"vitality": 5}, evidence=f.adverse,
                             site="Channels", blocked=("refine",))
            result, spent = f.adverse, True
        elif op == "restore":
            change = c.reserves.recover(body, target, Fraction(power, f.veins), reason=evidence)
            amount = change.delta
            result = f"{amount} {target} recovered"
        elif op in ("repair", "antidote"):
            aspect = target if op == "repair" else "spirit"
            remaining = c.integrity.losses(body, dose.incident)[aspect]
            # Allocate a finite integer budget without rounding every pulse up.
            share = power * (dose.released + 1) // f.veins - power * dose.released // f.veins
            amount = min(remaining, share)
            if amount:
                c.integrity._restore(body, dose.incident, {aspect: amount}, evidence)
            if amount == remaining:
                spent = True
                if op == "antidote":
                    effect = c.progression.effect(dose.incident)
                    if c.progression._live(effect):
                        c.progression.end(dose.incident, reason=evidence)
            result = f"{amount} {aspect} restored on {dose.incident}"
        elif op == "longevity":
            old = c.longevity.forecast(body).renewal
            amount = min(power, old.total / 10)
            c.longevity.rejuvenate(body, replace(old, total=old.total + amount),
                                   restored=evidence, cost=f.name)
            self._once.add((body, op, target))
            result = f"Healthy horizon extended by {amount} years"
        elif op == "enhancement":
            old = c.progression.get(person)
            c.progression.change(person, "adaptation", basis=f.name, reason=evidence,
                                 functions=(*old.functions, target))
            self._once.add((body, op, target))
            result = f"Retained {target}"
        elif op == "poison" and f.resist and f.resist in c.dao.traits(body):
            result = "Resisted"
        elif op in ("cultivation", "breakthrough", "treasure", "poison"):
            harmful = op == "poison"
            if harmful:
                amount = min(100, power)
                c.integrity.harm(body, key, losses={"spirit": amount},
                                 evidence=evidence, site=f.sign)
            function = f.action if harmful else target
            c.progression.influence(key, person, "seal" if harmful else "aid",
                                    (function,), source=key)
            result = f"{'Sealed' if harmful else 'Borrowed'} {function}"
        return replace(dose, released=dose.released + 1, delivered=dose.delivered + amount,
                       due=c.reading(s.world) + f.interval, result=result, spent=spent)

    def use(self, key, body, *, evidence, incident="", risked=False):
        """Spend one serving now. Resolve the first eligible release immediately."""
        key, body, evidence = map(label, (key, body, evidence))
        if incident != "":
            incident = label(incident)
        c = self._c
        c.fabrication._ready(key, "pill")
        warnings = self.concerns(key, body)
        if type(risked) is not bool or (warnings and not risked):
            raise ValueError("confirm the risk first · " + ", ".join(warnings))
        batch = c.creation.batch(key)
        begins = c.reading(batch.world) + batch.onset
        serving = Serving(key, body, c.now, batch.world, begins, begins + batch.duration,
                          warnings, evidence)
        index = len(self._doses) + 1
        while (f"medicine/{index}" in self._doses or f"medicine/{index}" in c.progression._influences
               or (body, f"medicine/{index}") in c.endurance._injuries):
            index += 1
        dose = Dose(f"medicine/{index}", serving, incident, warnings, 0, begins)
        self._validate(dose)
        first = len(c._journal)
        if self._ready(dose):
            dose = self._release(dose, evidence)
        receipt = c.creation.serve(key, body, risked=risked, outcome=evidence, _measured=True)
        dose = replace(dose, serving=receipt)
        self._doses[dose.key] = dose
        if dose.key in c.progression._influences:
            self._influences.add(dose.key)
        self._log(first, "use", key, body, evidence, incident, risked)
        return dose

    def pending(self, body):
        return tuple(d for d in self._doses.values()
                     if d.serving.body == body and self._ready(d))

    def settle(self, dose, *, evidence):
        """One actual intervention per interval. A missed window cannot bank extra pulses."""
        dose, evidence = label(dose), label(evidence)
        d = self.dose(dose)
        if not self._ready(d):
            raise ValueError("no eligible release")
        self._validate(d)
        first = len(self._c._journal)
        result = self._doses[dose] = self._release(d, evidence)
        if dose in self._c.progression._influences:
            self._influences.add(dose)
        self._log(first, "settle", dose, evidence)
        return result

    def factor(self, key, body, action):
        """Only an explicit aid contributes a check modifier. Other effects pay out once."""
        f, c = self._recipe(key), self._c
        if f.operation != "aid" or f.action != action:
            raise ValueError("this preparation offers no such check bonus")
        live = [d for d in self._doses.values() if d.serving.work == key and
                d.serving.body == body and d.released and c.reading(d.serving.world) < d.serving.ends]
        if not live:
            raise ValueError("no active medicinal aid")
        return Factor("circumstances", -2 if any(d.warnings for d in live)
                      else min(2, self._power(key)), f.sign)

    def value(self, key, quote):
        """Apply division and purity once to an existing local major-grade quote."""
        g = grade(self._recipe(key).grade)
        fine = g.market_factor / 2 ** (g.major - 1)
        return max(1, ceil(quote * fine * self.firing(key).purity / 10_000))

    def brief(self, key, body=None):
        """Private keeper view. Only a witnessed sign belongs in the narrated scene."""
        c, f, row = self._c, self._recipe(key), self.firing(key)
        job = c.fabrication.inspect(key)
        yield f"{f.name} · {f.kind} · {grade(f.grade).name} · realm {f.realm}"
        yield f"{job.state} · Q{job.quality} · {row.band} {row.purity / 100:.2f}% · {f.sign}"
        if f.cloud:
            yield f"Cloud · {f.cloud}"
        if job.state == "finished":
            b = c.creation.batch(key)
            yield (f"{b.remaining}/{b.yield_count} · {b.world} before {b.expires} · {f.storage}"
                   f" · onset {f.onset} · duration {f.duration} · {f.veins} release(s)")
            if body:
                try:
                    yield from self.concerns(key, body)
                except ValueError as exc:
                    yield str(exc)
                for d in self.pending(body):
                    if d.serving.work == key:
                        yield f"{d.key} ready · {f.operation} {f.target} · {d.incident}"

    def _replay(self, event):
        match event:
            case ["appraise", lot, dict() as fields, evidence]:
                self.appraise(lot, Ingredient(**fields), evidence=evidence)
            case ["define", key, dict() as fields, evidence]:
                parts = tuple(Portion(**p) for p in fields["parts"])
                self.define(key, Formula(**{**fields, "parts": parts}), evidence=evidence)
            case ["brew", key, name, estate, maker, dict() as terms]:
                self.brew(key, name, estate, maker, **terms)
            case ["use", key, body, evidence, incident, risked]:
                self.use(key, body, evidence=evidence, incident=incident, risked=risked)
            case ["settle", dose, evidence]:
                self.settle(dose, evidence=evidence)
            case _:
                raise ValueError("unknown alchemy event")
