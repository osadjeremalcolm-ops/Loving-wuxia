"""Shared cultivation energy. The reserve book alone owns the spendable balance."""

from dataclasses import asdict, dataclass, replace
from fractions import Fraction

from .energy_scale import energy_scale, CONTINUOUS
from .geography import label
from .reserves import Reserve
from .roots import ROOT_GRADES
from .routes import minutes
from .training import _distinct


def _ratio(value, name="ratio"):
    if isinstance(value, str):
        value = Fraction(value)
    return minutes(value, name, positive=True)


@dataclass(frozen=True, slots=True)
class Constitution:
    """Individual measurements relative to the healthy, middle-stage reference."""

    dantian: Fraction = 1
    density: Fraction = 1
    purity: Fraction = 1
    control: Fraction = 1
    output: Fraction = 1
    circulation: Fraction = 1
    absorption: Fraction = 1
    renewal: Fraction = 1
    quality_shift: int = 0

    def __post_init__(self):
        for k in asdict(self):
            if k != "quality_shift":
                object.__setattr__(self, k, _ratio(getattr(self, k), k))
        if (self.purity > 1 or type(self.quality_shift) is not int
                or not -29 <= self.quality_shift <= 29):
            raise ValueError("purity is a proportion and quality shifts are whole grades")


@dataclass(frozen=True, slots=True)
class EnergyProfile:
    rank: int
    amount: Fraction
    capacity: Fraction
    outlet: Fraction
    circulation: Fraction
    quality: int
    purity: Fraction
    density: Fraction
    control: Fraction
    absorption_per_second: Fraction
    regeneration_per_second: Fraction
    centre: str

    @property
    def usable(self):
        return min(self.amount, self.outlet, self.circulation)


@dataclass(frozen=True, slots=True)
class Price:
    tier: str
    rank: int
    base: Fraction
    total: Fraction
    gathered: Fraction
    force: int
    path: tuple[str, ...]

    @property
    def due(self):
        return max(0, self.total - self.gathered)


class Energy:
    def __init__(self, session):
        self._session = session
        self._bodies = {}
        self._gifts = {}
        self._arts = {}
        self._fields = {}
        self._gathered = {}
        self._last = {}
        self._ages = {}
        self._burned = {}

    def _log(self, first, *args):
        self._session._journal[first:] = [["energy", *args]]

    def tracked(self, body):
        return body in self._bodies

    def _rank(self, body):
        c = self._session
        return c.incarnations.rank(body, c.progression.get(c.people.owner(body)).rank)

    def adopt(self, body, *, evidence, constitution=None, centre="lower field", full=True,
              path=()):
        """Adopt once. A measured reserve always keeps its actual balance and unit."""
        c = self._session
        body, evidence, centre = label(body), label(evidence), label(centre)
        c.reserves._body(body)
        rank, path = self._rank(body), _distinct(path)
        if self.tracked(body) or type(full) is not bool:
            raise ValueError("establish an unmeasured body once")
        if constitution is None:
            constitution = Constitution()
        if type(constitution) is not Constitution:
            raise TypeError("use individual measurements")
        self._validate_path(body, path)
        s = energy_scale(rank)
        if (body, "qi") in c.reserves._history:
            pool = c.reserves.get(body, "qi")
            if not s.capacity or pool.innate:
                raise ValueError("use a circulating, non-innate cultivation reserve")
            centre = pool.centre or centre
            # Existing capacities are measured, including any prior individual variation.
            constitution = replace(constitution, dantian=pool.capacity / s.capacity / constitution.density,
                                   output=pool.outlet / s.outlet) if pool.capacity and pool.outlet else constitution
        first = len(c._journal)
        if s.capacity and (body, "qi") not in c.reserves._history:
            factors = c.cultivation._config(body, constitution)
            limit = s.capacity * factors.dantian * factors.density
            outlet = min(limit, s.outlet * factors.output)
            c.reserves.set(body, "qi", Reserve(limit if full else 0, limit, outlet, centre=centre),
                           reason=evidence)
        self._bodies[body] = constitution, path, centre, evidence
        self._life(body, rank)
        self._log(first, "adopt", body, evidence, asdict(constitution), centre, full, path)
        return self.profile(body)

    def _life(self, body, rank):
        """Follow the human comparison only until an individual prognosis replaces it."""
        from .lifetime_scale import assess_lifetime, life_scale
        c = self._session
        if (body not in c.longevity._clocks or c.people.body(body).form != "Human"
                or len(c.longevity.history(body)) != self._ages.get(body, 0)
                or c.people.experience(c.people.owner(body)).state == "ended"):
            return
        scale = life_scale(rank)
        span = scale.lifespan
        total = Fraction(sum(span), 2) if isinstance(span, tuple) else None
        # Sacrificed years stay lost across finite crossings. While ordinary ageing
        # is suspended, retain that debt for a possible return to a mortal body.
        loss = None
        if body in self._burned:
            from .lifetime_scale import YEAR
            years = self._burned[body] * c.longevity.exposure(body).year_minutes / YEAR
            loss = min(total, years) if total is not None else 0
        assess_lifetime(c, body, total, loss=loss, depends_on="" if total else span,
                        reason="Healthy human comparison at " + scale.name)
        self._ages[body] = len(c.longevity.history(body))

    def _validate_path(self, body, path):
        prior = None
        for key in path:
            channel = self._session.channels.get(body, key)
            if prior is not None and prior != channel.start:
                raise ValueError("the circulation path is disconnected")
            prior = channel.end

    def _modifiers(self, body, baseline):
        """Activate only supported affinities, physical expressions and retained functions."""
        c = self._session
        if body not in self._gifts:
            return baseline
        available = {"gift": c.gifts.expressions(body), "trait": c.dao.traits(body),
                     "root": c.roots.responses(body), "function": c.progression.available(c.people.owner(body))}
        for (source, name), (boost, _) in self._gifts[body].items():
            if name not in available[source]:
                continue
            try:
                c.endurance.require(body, name)
            except ValueError:
                continue
            baseline = replace(baseline, **{k: getattr(baseline, k) * v for k, v in boost.items()})
        return baseline

    def adapt(self, body, source, name, *, evidence, **boost):
        """A live inheritance can improve, replace or impair a particular capability."""
        body, name, evidence = map(label, (body, name, evidence))
        if (not self.tracked(body) or source not in ("gift", "trait", "root", "function")
                or not boost or set(boost) - {"control", "absorption", "renewal", "circulation"}):
            raise ValueError("choose a live source and its measured effects")
        boost = {k: _ratio(v) for k, v in boost.items()}
        self._gifts.setdefault(body, {})[source, name] = (boost, evidence)
        self._log(len(self._session._journal), "adapt", body, source, name, evidence, boost)

    def profile(self, body):
        c, body = self._session, label(body)
        rank = self._rank(body)
        s = energy_scale(rank)
        pool = c.reserves.get(body, "qi") if (body, "qi") in c.reserves._history else Reserve(0, 0, 0)
        cfg, path = self._bodies[body][:2] if self.tracked(body) else (Constitution(), ())
        cfg = self._modifiers(body, c.pathcraft._configure(body, c.cultivation._config(body, cfg)))
        quality = min(30, max(1, rank + cfg.quality_shift)) if rank >= 2 else 0
        uptake = cfg.absorption
        if self.tracked(body) and c.roots.history(body):
            # The actual root determines uptake. An appraisal is only someone's testimony.
            root = c.roots.root(body)
            if root.responses:
                uptake *= Fraction((8, 10, 11, 12, 14, 16, 18, 20, 22, 25)[ROOT_GRADES.index(root.grade)], 10)
        flow = s.outlet * cfg.circulation
        damaged = Fraction(1)
        if c.integrity.tracked(body):
            r = c.integrity.assess(body)
            damaged = Fraction(min(n for n in (r.meridians, r.foundation, 100) if n is not None), 100)
        if path:
            traits = c.dao.traits(body)
            prior = None
            for key in path:
                road = c.channels.get(body, key)
                if (road.opening != "independent" or prior and prior != road.start
                        or not set(road.traits) <= traits
                        or not set(road.responses) <= set(c.roots.responses(body))
                        or not set(road.gifts) <= c.gifts.expressions(body)):
                    flow = 0
                    break
                prior, flow = road.end, min(flow, road.limit)
        if not self.tracked(body):
            flow = pool.outlet
        outlet = pool.outlet
        native = c.instinct.limit(body)
        if native is not None:
            outlet = min(outlet, native)
        if body in c.pathcraft._running:
            outlet = min(outlet, s.outlet * cfg.output)
        return EnergyProfile(rank, pool.amount, pool.capacity, outlet * damaged, flow * damaged,
                             quality, cfg.purity, cfg.density, cfg.control,
                             s.absorption_per_second * uptake * damaged,
                             s.regeneration_per_second * cfg.renewal * damaged, pool.centre)

    def check(self, body, costs):
        if self.tracked(body) and (amount := costs.get("qi", 0)):
            p = self.profile(body)
            self._session.endurance.require(body, "circulate", *self._bodies[body][1])
            if self._session.progression.sealed(self._session.people.owner(body), "circulate"):
                raise ValueError("the circulation function is sealed")
            if amount > p.outlet or amount > p.circulation:
                raise ValueError("the required current exceeds the live qi outlet or circulation")

    def _resize(self, body, cfg, rank, evidence):
        c = self._session
        s = energy_scale(rank)
        if (body, "qi") not in c.reserves._history and not s.capacity:
            return
        centre = self._bodies[body][2]
        old = (c.reserves.get(body, "qi") if (body, "qi") in c.reserves._history
               else Reserve(0, 0, 0, centre=centre))
        cfg = c.pathcraft._configure(body, c.cultivation._config(body, cfg), structural=True)
        limit = s.capacity * cfg.dantian * cfg.density
        if old.amount > limit:
            c.reserves._sustain(body, "qi", old.amount - limit, 0, evidence, None)
        pool = replace(old, capacity=limit, outlet=min(limit, s.outlet * cfg.output),
                       amount=min(limit, old.amount))
        c.reserves.set(body, "qi", pool, reason=evidence)

    def _crossing(self, person, old, after):
        """New space is empty. Regression dissipates only the unsupportable surplus."""
        if old.rank == after.rank:
            return
        c = self._session
        first = len(c._journal)
        c.cultivation._on_rank(person, old, after)
        for body, (cfg, _, _, _) in self._bodies.items():
            if c.people._owners.get(body) == person:
                self._resize(body, cfg, c.incarnations.rank(body, after.rank), after.reason)
                self._life(body, after.rank)
        del c._journal[first:]

    def transform(self, body, constitution, *, qi, function, evidence):
        """Pay to change an existing structure through a demonstrated art of refinement."""
        c, body, function, evidence = self._session, label(body), label(function), label(evidence)
        cfg, path, centre, _ = self._bodies[body]
        if (type(constitution) is not Constitution or function not in
                c.progression.available(c.people.owner(body)) or constitution == cfg):
            raise ValueError("establish the retained transformation function and a changed structure")
        c.endurance.require(body, "refine", function)
        qi = minutes(qi, "refinement price", positive=True)
        price = energy_scale(self._rank(body)).ordinary
        if qi < price:
            raise ValueError("the transformation needs at least one ordinary release")
        first = len(c._journal)
        c.reserves.spend(body, {"qi": qi}, reason=evidence)
        self._resize(body, constitution, self._rank(body), evidence)
        self._bodies[body] = constitution, path, centre, evidence
        self._log(first, "transform", body, asdict(constitution), qi, function, evidence)
        return self.profile(body)

    def cost(self, body, tier, *, rank=None, factor=1):
        """Scale by the undertaking and the user's control, never their bank balance."""
        p = self.profile(body)
        s = energy_scale(p.rank if rank is None else rank)
        if p.rank < 2 or not s.capacity or s.rank > p.rank:
            raise ValueError("the requested grade exceeds the available cultivation")
        return s.cost(tier) * _ratio(factor) / (p.control * p.purity)

    def breakthrough(self, body):
        return self.cost(body, "breakthrough") if self._rank(body) >= 2 else Fraction()

    def brief(self, body):
        p = self.profile(body)
        if not p.quality:
            yield "Body Tempering · vital effort only" if p.rank else "No circulating qi"
            return
        def display(n):
            return f"{int(n):,}" if n == int(n) else str(n)
        yield (f"Qi · {display(p.amount)}/{display(p.capacity)} · outlet {display(p.outlet)}"
               f" · circulation {display(p.circulation)}")
        yield f"Quality {p.quality} · purity {p.purity} · control {p.control} · density {p.density}"
        yield (f"Per second · renewal {p.regeneration_per_second} · "
               f"absorption {p.absorption_per_second} · before source limits")

        yield from self._session.renewal_flow.brief(body)
        c = self._session
        for art in c.arts.repertoire(c.people.owner(body)):
            if not self.scaled(body, art):
                continue
            name = c.arts.ability(art).name
            try:
                price = self.price(body, art)
            except (KeyError, ValueError) as exc:
                yield f"{name} · review {exc}"
            else:
                shortage = max(0, price.due - p.usable)
                yield (f"{name} · {price.tier} · {display(price.due)} qi due"
                       + (f" · gather or supply {display(shortage)}" if shortage else ""))

    def method(self, art, tier, *, evidence, rank=None, factor=1, path=(), seconds=0):
        """Give a learned art an energetic scale, independently of its application conditions."""
        c, art, evidence = self._session, label(art), label(evidence)
        ability = c.arts.ability(art)
        factor, path = _ratio(factor), _distinct(path)
        seconds = minutes(seconds, "prepaid domain duration")
        if (art in self._arts or tier in CONTINUOUS or tier in ("creation", "breakthrough")
                or bool(seconds) != (tier == "domain") or seconds and not ability.area):
            raise ValueError("choose a fresh release, with finite paid time for a domain")
        s = energy_scale(2 if rank is None else rank)
        if not s.capacity or not s.cost(tier):
            raise ValueError("use a refined-energy grade")
        if path:
            for key in path:
                label(key)
        grade = None if rank is None else s.rank
        self._arts[art] = tier, grade, factor, path, seconds, evidence
        self._log(len(c._journal), "method", art, tier, grade, factor, path, seconds, evidence)

    def scaled(self, body, art):
        """A measured price wins. Unpriced supernatural combat arts use a reference cost."""
        if art in self._arts:
            return not self._session.pathcraft._physical(body, art)
        c = self._session
        if (art in c.pathcraft._designs or not self.tracked(body) or art not in c.arts._charges or art not in c.methods._methods
                or "qi" in c.arts._charges[art] or self._rank(body) < 2):
            return False
        method = c.methods.get(art)
        rule = c.expressions._rules.get(art)
        return (method.kind in ("spiritual", "meridian", "elemental", "spatial", "dao", "causal")
                or bool(method.area) or bool(rule and rule[0].ranged))

    def grade(self, art, default):
        return self._arts[art][1] if art in self._arts and self._arts[art][1] else default

    def _stamp(self, body):
        c = self._session
        return c.methods._form(body), c.atlas.position(body), c.atlas.arrived(body)

    def _credit(self, body, art):
        c = self._session
        row = self._gathered.get((body, art))
        if row and self._stamp(body) == row[0] and c.reading(row[1]) < row[2]:
            learned = c.arts.history(c.people.owner(body), art)
            if learned and len(learned) == row[4]:
                return row[3]
        return Fraction()

    def price(self, body, art, *, conditions=()):
        """Reference grade, actual footprint, maintained time and already escrowed qi."""
        from .reach import reach
        c = self._session
        if not self.scaled(body, label(art)):
            raise ValueError("the application has no established energy tier")
        tier, rank, factor, path, seconds, _ = self._arts.get(
            art, ("ordinary", None, Fraction(1), (), Fraction(), "Reference release"))
        if not self.tracked(body):
            raise ValueError("adopt the body's energy measurements before scaling an art")
        p = self.profile(body)
        grade = p.rank if rank is None else rank
        if tier == "domain" and grade < 11:
            raise ValueError("a true domain requires Domain Formation")
        cost = self.cost(body, tier, rank=grade, factor=factor)
        spec = reach(grade)
        terms = c.methods.get(art)
        release = c.expressions._rules.get(art)
        radius = 0 if release and release[0].shape == "focus" else terms.area
        # Pay for a larger footprint even when the target stands within arm's length.
        footprint = max(Fraction(1), Fraction(radius, spec.impact_m[0]) ** 2)
        reach_factor = (max(1, Fraction(terms.reach, spec.attack_m[1]))
                        if spec.attack_m and spec.attack_m[1] else 1)
        if seconds:
            cost += seconds * self.cost(body, "upkeep", rank=grade, factor=factor)
        # Refine the variable work once. A measured offering is still due in
        # full and prepayment is still actual qi. Keep the undiscounted base so
        # sustained upkeep inherits the same ratio through total / base.
        saving = c.dao.profile(body, art).saving
        total = max(cost * footprint * reach_factor * Fraction(100 - saving, 100)
                    * c.pathcraft._expense(body, art),
                    c.arts._charges[art].get("qi", 0))
        bonus = {"advanced": 1, "defence": 2, "major": 2, "signature": 3,
                 "supreme": 4, "ultimate": 5,
                 "forbidden": 6}.get(tier, 0)
        concentration = int(p.density >= 2) - int(p.density < 1) - int(p.purity < Fraction(3, 4))
        force = (3 * (grade - p.rank) + bonus + concentration
                 + max(-3, min(3, p.quality - p.rank)))
        if path:
            traits = c.dao.traits(body)
            self._validate_path(body, path)
            for key in path:
                road = c.channels.get(body, key)
                if (road.opening != "independent" or not set(road.requires) <= set(conditions)
                        or not set(road.traits) <= traits
                        or not set(road.gifts) <= c.gifts.expressions(body)
                        or not set(road.responses) <= set(c.roots.responses(body))):
                    raise ValueError("the chosen meridian path is unavailable")
                c.endurance.require(body, key)
        return Price(tier, grade, cost, total, self._credit(body, art), force, path)

    def _flow(self, body, path, n):
        if path and n > min(self._session.channels.get(body, k).limit for k in path):
            raise ValueError("the required release exceeds a meridian's flow")

    def _settled(self, body):
        if body in self._last:
            world, moment = self._last[body]
            if self._session.reading(world) < moment:
                raise ValueError("allow the next circulation cycle")

    def charge(self, body, art, costs, conditions):
        """Reconcile a prepaid cast with the ordinary Arts owner before payment."""
        self._settled(body)
        view = self.price(body, art, conditions=conditions)
        explicit = costs.get("qi", 0) if costs else 0
        self._flow(body, view.path, max(view.due, explicit))
        return max(view.due, explicit)

    def gather(self, body, art, qi, *, evidence, conditions=()):
        """Stage a large release over distinct local seconds. No refund on interruption."""
        c, evidence = self._session, label(evidence)
        qi, conditions = minutes(qi, "stored charge", positive=True), _distinct(conditions)
        p = self.price(body, art, conditions=conditions)
        if c.dao.missing(body, art):
            raise ValueError("restore the Dao support before gathering")
        stamp = self._stamp(body)
        who = c.people.owner(body)
        if art not in c.arts.repertoire(who) or qi > p.due:
            raise ValueError("gather only the remaining cost of a known art")
        c.endurance.require(body, "invoke", "concentration", art)
        self._flow(body, p.path, qi)
        world = c.atlas.place(stamp[1]).world
        now = c.reading(world)
        self._settled(body)
        first = len(c._journal)
        c.protection.check_release(body, {"qi": qi})
        c.reserves.spend(body, {"qi": qi}, reason=evidence)
        c.protection._released(body, {"qi": qi})
        self._last[body] = world, now + Fraction(1, 60)
        self._gathered[body, art] = (stamp, world, now + 1, p.gathered + qi,
                                     len(c.arts.history(who, art)))
        self._log(first, "gather", body, art, qi, evidence, conditions)
        return p.gathered + qi

    def duration(self, art, duration):
        if art in self._arts and (seconds := self._arts[art][4]):
            if duration is not None and duration * 60 > seconds:
                raise ValueError("the domain would outlast its paid support")
            return seconds / 60 if duration is None else duration
        return duration

    def consume(self, body, art):
        self._gathered.pop((body, art), None)

    def exertion(self, body, *activities):
        """One gross Pace for every simultaneous continuous demand on this body."""
        from .endurance import Pace
        activities = _distinct(activities or ("intense",))
        if self._rank(body) == 1 and activities == ("intense",):
            pool = self._session.reserves.get(body, "stamina")
            return Pace(body, "stamina", Fraction(1, 60), draw=pool.capacity / 600, uses=("combat",))
        if set(activities) - set(CONTINUOUS):
            raise ValueError("choose a continuous expenditure")
        amount = sum(self.cost(body, k) for k in activities)
        self.check(body, {"qi": amount})
        return Pace(body, "qi", Fraction(1, 60), draw=amount, uses=("circulate", *activities))

    def stance(self, encounter, body, *activities, evidence):
        """Keep a chosen circulation for successive exchanges until released or interrupted."""
        f = self._session.combat._live(encounter)
        body, evidence = label(body), label(evidence)
        if (not f.cultivated or body not in f.positions or not self.tracked(body)
                or self._rank(body) < 2):
            raise ValueError("choose a measured participant in a new encounter")
        if activities:
            self.exertion(body, *activities)
        self._fields[encounter, body] = activities
        self._log(len(self._session._journal), "stance", encounter, body, activities, evidence)

    def battle(self, fight, body, move):
        if not fight.cultivated or not self.tracked(body) or self._rank(body) < 2:
            return None
        activities = self._fields.get((fight.key, body), ())
        if not activities and move.art and self.scaled(body, move.art):
            activities = ("intense",)
        if activities:
            return self.exertion(body, *activities)

    def endurance(self, body, *activities, recovery=False):
        """Project local seconds. A connected, finite stock runs out before innate supply."""
        c = self._session
        pace = self.exertion(body, *activities)
        pool = c.reserves.get(body, pace.pool)
        if pace.pool != "qi" or not recovery or not c.renewal_flow.connected(body):
            return pool.amount / pace.draw
        supply = c.renewal_flow.status(body)
        return supply.exhaustion(pool.amount, pace.draw)

    def _replay(self, event):
        match event:
            case ["adopt", body, evidence, cfg, centre, full, path]:
                self.adopt(body, evidence=evidence, constitution=Constitution(**cfg), centre=centre,
                           full=full, path=path)
            case ["adapt", body, source, name, why, boost]:
                self.adapt(body, source, name, evidence=why, **boost)
            case ["transform", body, cfg, qi, function, why]:
                self.transform(body, Constitution(**cfg), qi=_ratio(qi), function=function, evidence=why)
            case ["stance", encounter, body, activities, why]:
                self.stance(encounter, body, *activities, evidence=why)
            case ["method", art, tier, rank, factor, path, seconds, why]:
                self.method(art, tier, evidence=why, rank=rank, factor=_ratio(factor), path=path,
                            seconds=Fraction(seconds))
            case ["gather", body, art, qi, why, conditions]:
                self.gather(body, art, _ratio(qi), evidence=why, conditions=conditions)
            case _:
                raise ValueError("unknown energy event")
