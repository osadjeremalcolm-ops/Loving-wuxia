"""Paid work, functional objects and instruction at any registered premises.

A keeper supplies a plausible design, the craftsperson's demonstrated skill and
the local circumstances. Facilities, time, supplies and effects are checked here.
The original Creation, Markets, Arts and Legacies books own the finished goods.
"""

from dataclasses import asdict, dataclass, replace
from fractions import Fraction
from math import ceil

from .arts import Ability
from .creation import POWER, QUALITY, Design, Finish, Function, Material, Preparation
from .endurance import Injury
from .geography import _fields, label
from .harvest import _count
from .legacies import Legacy
from .martial import Art
from .routines import Routine
from .rulings import Factor
from .training import _distinct


_BENCH = {"pill": "furnace", "weapon": "forge", "armour": "forge", "tool": "workshop",
          "manual": "library", "technique": "library"}
_LEAF = "working instructions"


def _range(number, low, high):
    if type(number) is not int or not low <= number <= high:
        raise ValueError(f"expected an integer between {low} and {high}")
    return number


@dataclass(frozen=True, slots=True)
class Recipe:
    kind: str
    name: str
    effect: str
    minutes: int = 60
    difficulty: int = 2
    grade: int = 1
    potency: int = 2
    pool: str = "qi"
    action: str | None = None
    limitation: str = "A controlled exercise in stable conditions."
    shelf_life: int = 30 * 1440
    duration: int = 60
    accuracy: int = 3
    skill: str = ""
    parent: str = ""
    traits: tuple[str, ...] = ()
    conflicts: tuple[str, ...] = ()
    fuel: int = 0
    release: int = 0
    rank: int = 0
    functions: tuple[str, ...] = ()
    infused: bool = False
    dao: str = ""

    def __post_init__(self):
        if self.action is None:
            default = {"weapon": "strike", "armour": "guard"}.get(self.kind, "practise")
            object.__setattr__(self, "action", default)
        _fields(self, required=("kind", "name", "effect", "pool", "action", "limitation"),
                names=("traits", "conflicts"))
        if self.kind not in _BENCH or set(self.traits) & set(self.conflicts):
            raise ValueError("choose a known craft and compatible requirements")
        for attr in ("skill", "parent", "dao"):
            if getattr(self, attr) != "":
                object.__setattr__(self, attr, label(getattr(self, attr)))
        if self.parent and self.kind not in ("manual", "technique"):
            raise ValueError("only a teaching can build upon an earlier art")
        object.__setattr__(self, "functions", _distinct(self.functions))
        if self.functions and self.kind not in ("manual", "technique"):
            raise ValueError("only a teaching can require cultivation functions")
        for n in (self.minutes, self.shelf_life, self.duration, self.potency):
            _count(n)
        for n in (self.fuel, self.release):
            _count(n, zero=True)
        _range(self.accuracy, 1, 5)
        _range(self.difficulty, 1, 5)
        _range(self.grade, 1, len(POWER))
        _range(self.rank, 0, 30)
        if type(self.infused) is not bool:
            raise ValueError("declare whether the spring supplies the pill's qi")
        if self.infused:
            from .spiritual_resources import standard
            scale = standard(self.rank)
            if (self.kind != "pill" or self.pool != "qi" or self.grade < scale.grade
                    or self.potency % scale.unit or self.fuel < 2 * self.potency):
                raise ValueError("match the assay, furnace grade and fuel per input dose")

    @property
    def bench(self):
        return _BENCH[self.kind]


@dataclass(frozen=True, slots=True)
class Craft:
    estate: str
    maker: str
    owner: str
    recipe: Recipe
    place: str
    started: Fraction
    local: Fraction
    duration: int
    bench_quality: int
    quality: int
    yield_count: int
    potency: int
    evidence: str
    state: str = "working"
    dao_bonus: int = 0


@dataclass(frozen=True, slots=True)
class Lesson:
    source: str
    pupil: str
    started: Fraction
    local: Fraction
    duration: int
    place: str
    resolved: bool = False


def _reserve_time(c, key, body, place, span, *, dry=False):
    who = c.people.owner(body)
    c.harvest._present(body, place)
    world = c.atlas.place(place).world
    start = c.reading(world)
    if any(book.busy(who, world, start, start + span)
           for book in (c.calendar, c.rosters, c.districts, c.forces)):
        raise ValueError("the worker is already committed")
    if "craft/" + key in c.calendar._versions:
        raise ValueError("the work interval already exists")
    if dry:
        return start
    c.calendar.add("craft/" + key, Routine(world, "Workshop duty", start, span,
                                            place=place, participants=(who,)))
    return start


def _attended(c, key, body, row):
    who = c.people.owner(body)
    c.harvest._present(body, row.place)
    if max(c.atlas.arrived(body), c.people.active_since(who, body=body)) > row.started:
        raise ValueError("the participant left or lost attention")
    rule = c.calendar.next("craft/" + key, at=row.local)
    end = row.local + row.duration
    if not rule or rule.start != row.local or rule.end < end or c.reading(rule.routine.world) < end:
        raise ValueError("the reserved work time has not been fulfilled")


class Fabrication:
    def __init__(self, session):
        self._session = session
        self._jobs = {}
        self._lessons = {}
        self._toxins = set()
        self._commissioned = {}

    def _log(self, start, *event):
        # Re-run the whole decision at load, including all dependent ledger postings.
        self._session._journal[start:] = [["fabrication", *event]]

    def inspect(self, key):
        return self._jobs[label(key)]

    def payee(self, key, holder):
        """The original commissioning estate takes first-sale proceeds only."""
        c = self._session
        if key in self._commissioned:
            site = self._commissioned[key]
            if not c.estates._active(site):
                raise ValueError("settle the defunct dispensary's rights first")
            return c.estates.get(site).owner
        return c.people.owner(holder)

    def _vacant(self, estate, bench):
        slots = self._session.estates.capacity(estate, bench)
        return slots - sum(job.estate == estate and job.recipe.bench == bench
                           and job.state == "working" for job in self._jobs.values())

    def begin(self, key, estate, maker, recipe, *, inputs, skill, evidence, material=3,
              control=0, heat=0, wage=0, by=None, tool=None, commission=False):
        """Commit a single station, money and the exact lots now. First lot limits dose count."""
        key, estate, maker, evidence = map(label, (key, estate, maker, evidence))
        c, r = self._session, recipe
        if not isinstance(r, Recipe) or key in self._jobs or key in self._lessons:
            raise ValueError("start a fresh project with a recipe")
        if not isinstance(inputs, dict) or not inputs:
            raise ValueError("specify actual material lots")
        lots = tuple((label(name), _count(n)) for name, n in inputs.items())
        _distinct(name for name, _ in lots)
        account = c.estates.get(estate)
        owner, place = c.people.owner(maker), account.place
        c.endurance.require(maker, "craft", r.bench)
        c.harvest._present(maker, place)
        if r.skill:
            practice = c.people.practice(owner, r.skill)
            if not practice.qualified or not set(practice.required_traits) <= c.dao.traits(maker):
                raise ValueError("the named qualification is unavailable")
        if r.rank and c.progression.get(owner).rank < r.rank:
            raise ValueError("the method exceeds current cultivation")
        if r.infused:
            c.spiritual_resources.require_source(estate, r.rank)
        if r.parent and c.martial.mastery(owner, r.parent) is None:
            raise ValueError("learn the parent art before developing its branch")
        station = c.estates.quality(estate, r.bench)
        if station < 1 or self._vacant(estate, r.bench) < 1:
            raise ValueError("no free working station at these premises")
        if r.grade > c.estates.grade(estate, r.bench):
            raise ValueError("the station cannot contain this grade of work")
        if key in c.creation._works:
            raise ValueError("the project already exists")
        collaborators = []
        # A divided or transported harvest retains its crop id. Technique cannot
        # relabel a bad picking as the highest grade of material.
        known = {p.lot: p.quality for site in c.estates.keys()
                 for p in c.husbandry.yields(site) if p.lot}
        _range(material, 1, 5)
        for lot, units in lots:
            supply = c.harvest._check(lot, units)
            material = min(material, known.get(supply.crop, material))
            if supply.place != place:
                raise ValueError("bring the stock to the workplace")
            if supply.holder != maker and supply.holder not in collaborators:
                collaborators.append(supply.holder)
        by = owner if by is None else label(by)
        if type(commission) is not bool or (commission and (not wage or r.kind != "pill")):
            raise ValueError("this mandate is for a paid dispensary run")
        if _count(wage, zero=True):
            if not c.estates.can_spend(estate, by):
                raise ValueError("the proprietor must authorise the wage")
            c.markets._check(account.owner, owner, wage)
        _range(skill, 1, 5)
        _range(control, -2, 2)
        _range(heat, -2, 2)
        if heat and r.bench not in ("furnace", "forge"):
            raise ValueError("heat applies only to a furnace or forge")
        bonus = 0
        if tool is not None:
            tool = label(tool)
            if self.inspect(tool).recipe.kind != "tool":
                raise ValueError("use an actual working tool")
            bonus = self.factor(tool, maker, r.bench).amount
        # A hostile flame can spoil even sound material. A more exacting
        # design also takes longer. One batch uses one firing per five units.
        insight = c.dao_world.craft(maker, r.dao, estate, r.bench) if r.dao else 0
        score = skill + material + station + control + heat + bonus + insight - 2 * (r.difficulty - 2)
        quality = max(0, min(5, score // 3))
        units = lots[0][1] if r.kind == "pill" else 1
        turns = (units + 4) // 5
        duration = max(1, ceil(Fraction(r.minutes * turns *
                              (16 + r.difficulty - 2 - 2 * station - skill + 3), 10)))
        quantity = (units * min(5, quality + 2) // 5 if quality else 0)
        if quality:
            quantity = max(1, quantity)
        potency = max(1, r.potency * quality // 3) if quality else 0
        job = Craft(estate, maker, owner, r, place, c.now, c.reading(c.atlas.place(place).world),
                    duration, station, quality, quantity, potency, evidence, dao_bonus=insight)
        design = Design(r.name, account.owner, (r.effect,), r.action, r.bench, rights=evidence)
        component = Material(f"Material quality {material}", evidence, r.limitation, r.name,
                             "Spent in the attempt.")
        first = len(c._journal)
        _reserve_time(c, key, maker, place, duration)
        c.creation.plan(key, maker, design, collaborators=collaborators)
        for lot, n in lots:
            c.creation.apply(key, lot, n, component)
        if wage:
            c.markets.pay(account.owner, owner, wage, evidence)
        if tool:
            self.use(tool, maker, r.bench, target=key, result=evidence)
        self._jobs[key] = job
        if commission:
            self._commissioned[key] = estate
        fields = asdict(r)
        if not r.functions:
            fields.pop("functions")  # Keep earlier workshop journals byte-identical.
        if not r.infused:
            fields.pop("infused")
        if not r.dao:
            fields.pop("dao")
        event = (key, estate, maker, fields, lots, skill, evidence, material,
                 control, heat, wage, by, tool, commission)
        if r.infused:
            c.spiritual_resources._log(first, "brew", *event)
        else:
            self._log(first, "begin", *event)
        return job

    def _publish(self, key, job):
        c, r = self._session, job.recipe
        c.legacies.preserve(key, Legacy(r.name, job.owner, job.evidence, "Teach the method",
                            "Admitted readers", "Physical copy", "Keep dry", (_LEAF,)),
                            place=job.place, ware=key)
        c.legacies.access(key, job.owner, _LEAF, granted=True, reason=job.evidence, by=job.owner)
        c.martial.teach(key, Art(r.name, r.effect, r.action, r.action, "Repeat under observation",
                                 r.effect, r.limitation, traits=r.traits),
                        origin=job.evidence, parent=r.parent or None)
        ability = Ability(r.name, job.evidence, r.action, "A declared target", r.effect,
                          f"{r.release} {r.pool}", "One application", r.limitation,
                          "Correct the observed form", technique=key, functions=r.functions,
                          path=r.dao)
        c.arts.define(key, ability, costs={r.pool: r.release} if r.release else None)

    def finish(self, key):
        key = label(key)
        c, job = self._session, self.inspect(key)
        r, q = job.recipe, job.quality
        if job.state != "working":
            raise ValueError("already resolved")
        _attended(c, key, job.maker, job)
        work = c.creation._open(key)
        if c.endurance.usable_since(job.maker, "craft", r.bench) > job.started:
            raise ValueError("work was interrupted by injury or a change of form")
        if (c.estates.quality(job.estate, r.bench) < job.bench_quality
                or c.estates.grade(job.estate, r.bench) < r.grade):
            raise ValueError("restore the original working conditions or abandon the attempt")
        if r.dao and c.dao_world.craft(job.maker, r.dao, job.estate, r.bench) < job.dao_bonus:
            raise ValueError("restore the Dao support used in the design or abandon the attempt")
        if r.skill and r.dao:
            practice = c.people.practice(job.owner, r.skill)
            if not practice.qualified or not set(practice.required_traits) <= c.dao.traits(job.maker):
                raise ValueError("restore the maker's qualification before finishing")
        if q and r.kind != "pill" and any(key in index for index in (
                c.markets._goods, c.creation._links, c.legacies._sources,
                c.martial._arts, c.arts._abilities)):
            raise ValueError("the intended object or teaching name is already registered")
        first = len(c._journal)
        if r.fuel:
            fuel = r.fuel
            if r.infused:
                c.spiritual_resources.require_source(job.estate, r.rank)
                fuel *= work.components[0].quantity
            c.husbandry.spend(job.estate, r.bench, fuel, since=job.local, reason=job.evidence)
        c.estates.wear(job.estate, r.bench, 1, reason=r.name)
        if not q:
            c.creation.abandon(key, "Spoiled attempt. No viable material remains.")
        else:
            c.creation.finish(key, Finish(r.name, job.evidence, q, POWER[r.grade - 1],
                                           limits=(r.limitation,)))
            if r.kind == "pill":
                profile = Preparation(QUALITY[q - 1], str(job.potency), r.effect, job.evidence,
                                      r.limitation, "Channel irritation", "Seal and keep dry",
                                      "Overlapping doses burden the channels", r.traits, r.conflicts)
                c.creation.prepare(key, profile, work.components[0].lot, job.yield_count,
                                   shelf_life=r.shelf_life, duration=r.duration,
                                   losses="Residue retained by the furnace")
            else:
                c.creation.offer(key, r.name, QUALITY[q - 1], reason=job.evidence)
                if r.kind in ("weapon", "armour", "tool"):
                    power = Function(r.name, r.action, r.effect, "Declared target", "Within reach",
                                     "One use", "Withdraw", "Finite working edge",
                                     r.limitation, r.traits)
                    c.creation.bind(key, power, (key,), charges=3 * q * r.grade)
                else:
                    self._publish(key, job)
        self._jobs[key] = replace(job, state="finished" if q else "failed")
        self._log(first, "finish", key)
        return self.inspect(key)

    def abandon(self, key, *, reason):
        key, reason = label(key), label(reason)
        c, job = self._session, self.inspect(key)
        if job.state != "working":
            raise ValueError("already resolved")
        first = len(c._journal)
        c.creation.abandon(key, reason)
        if c.calendar.active("craft/" + key):
            c.calendar.finish("craft/" + key, reason=reason)
        self._jobs[key] = replace(job, state="abandoned")
        self._log(first, "abandon", key, reason)

    def _ready(self, key, *kinds):
        job = self.inspect(key)
        if job.state != "finished" or (kinds and job.recipe.kind not in kinds):
            raise ValueError("provide the appropriate finished work")
        return job

    def dose(self, key, body, *, risked=False):
        """Consume one serving. Poor purity, repeats and incompatible use can injure."""
        key, body = label(key), label(body)
        c, job = self._session, self._ready(key, "pill")
        r = job.recipe
        c.reserves._body(body)
        if c.reserves.get(body, r.pool).innate:
            raise ValueError("a tonic cannot replenish innate essence")
        if r.infused:
            c.endurance.require(body, "refine", "circulate")
            profile = c.energy.profile(body)
            if job.potency > min(profile.outlet, profile.circulation):
                raise ValueError("the current body cannot conduct that dose")
        toxic = bool(c.creation.concerns(key, body)) or job.quality == 1
        if toxic and not risked:
            raise ValueError("a hazardous dose requires an explicit risk decision")
        injury_key = f"dose/{key}/{c.creation.batch(key).remaining}"
        if toxic and (body, injury_key) in c.endurance._injuries:
            raise ValueError("this exposure already has an assessment")
        first = len(c._journal)
        dose = c.creation.serve(key, body, risked=risked,
                                outcome="Channel irritation" if toxic else r.effect)
        if toxic:
            injury = Injury("Channels", "Ragged breathing", r.name, "Refining is unsafe",
                            "Further doses worsen the injury", "Rest and treatment",
                            "Reassess before refining", blocked=("refine",))
            c.endurance.injure(body, injury_key, injury, evidence=dose.outcome)
            self._toxins.add(dose)
        else:
            c.reserves.recover(body, r.pool, job.potency, reason=r.name)
        self._log(first, "dose", key, body, risked)
        return dose

    def factor(self, key, body, action):
        """Preview one relevant Section 39 term. Use spends the equipment charge."""
        key, body, action = map(label, (key, body, action))
        c, job = self._session, self._ready(key, "weapon", "tool", "pill")
        r = job.recipe
        if action != r.action:
            raise ValueError("the function does not support this action")
        if r.kind == "pill":
            active = [s for s in c.creation.servings(body, active=True) if s.work == key]
            if not active:
                raise ValueError("no active dose")
            bad = any(s in self._toxins for s in active)
            return Factor("circumstances", -2 if bad else min(2, job.quality - 2),
                          active[-1].outcome)
        if r.kind == "weapon":
            return Factor("equipment", c.armaments.ready(body, action, weapon=key).equipment,
                          r.effect)
        work, link = c.creation._done(key), c.creation.link(key)
        if work.holder != body or link.ended or link.parts != (key,) or not link.charges:
            raise ValueError("this implement is not in working order or in hand")
        traits = c.dao.traits(body)
        if not set(r.traits) <= traits or traits.intersection(r.conflicts):
            raise ValueError("this body cannot use the implement")
        c.endurance.require(body, action)
        if r.release:
            c.reserves.check(body, {r.pool: r.release})
        return Factor("equipment", (work.finish.quality or 3) - 3, r.effect)

    def use(self, key, body, action, *, target, result):
        key, body, action, target, result = map(label, (key, body, action, target, result))
        c, r = self._session, self._ready(key, "weapon", "tool").recipe
        term = self.factor(key, body, action)
        first = len(c._journal)
        c.creation.activate(key, body, (key,), target=target, result=result)
        if r.release:
            c.reserves.spend(body, {r.pool: r.release}, reason=r.name)
        self._log(first, "use", key, body, action, target, result)
        return term

    def sell(self, key, buyer, market, *, reason, price=None, replacement=0, freight=0):
        """Sell the whole remaining lot for a positive unit quote in local copper."""
        key, buyer, market, reason = map(label, (key, buyer, market, reason))
        c, job = self._session, self._ready(key)
        r = job.recipe
        product = r.kind
        work = c.creation._done(key)
        seller, payer = self.payee(key, work.holder), c.people.owner(buyer)
        c.harvest._present(work.holder, c.economy.get(market).place)
        quality = work.finish.quality or 3
        if product in ("weapon", "armour"):
            gear = c.armaments.profile(key)
            if price is None and (not gear.condition or not c.armaments.charges(key)):
                raise ValueError("agree an explicit salvage price for exhausted gear")
            quality = max(1, gear.effective)
        if r.infused:
            fuel = r.fuel * work.components[0].quantity
            cost = c.spiritual_resources.replacement(market, fuel)
            replacement = max(_count(replacement, zero=True), ceil(Fraction(cost, job.yield_count)))
        quote = c.economy.ask(market, product, quality=quality, grade=r.grade,
                              replacement=replacement, freight=freight)
        units = c.creation.batch(key).remaining if product == "pill" else 1
        total = units * (quote if price is None else _count(price))
        if product == "pill":
            c.creation.sell_batch(key, buyer, total, reason)
        else:
            if c.markets.listing(key) or c.markets.ware(key).owner != seller:
                raise ValueError("settle the existing consignment before a direct sale")
            c.markets.sell(key, work.holder, buyer, total, reason)
        c.economy.record(market, product, units, total, buyer=payer, seller=seller, reason=reason)
        if product in ("manual", "technique"):
            c.legacies.access(key, payer, _LEAF, granted=True, reason=reason, by=seller)
        return total

    def study(self, key, source, pupil, *, observation, meaning, sense="sight", fee=0):
        """Read the physical copy and reserve a session. Permission is per reader."""
        key, source, pupil, observation, meaning, sense = map(
            label, (key, source, pupil, observation, meaning, sense))
        c, job = self._session, self._ready(source, "manual", "technique")
        if key in self._jobs or key in self._lessons:
            raise ValueError("name a new lesson")
        place, r = c.legacies.place(source), job.recipe
        who = c.people.owner(pupil)
        c.endurance.require(pupil, "study", r.action)
        if r.rank and c.progression.get(who).rank < r.rank:
            raise ValueError("this lesson exceeds current cultivation")
        if r.parent and c.martial.mastery(who, r.parent) is None:
            raise ValueError("learn the parent practice first")
        if _count(fee, zero=True):
            c.markets._check(who, job.owner, fee)
        span = max(1, ceil(Fraction(r.minutes * (12 - r.accuracy - job.quality), 6)))
        start = _reserve_time(c, key, pupil, place, span, dry=True)
        first = len(c._journal)
        c.legacies.study(source, pupil, _LEAF, sense=sense, observation=observation, meaning=meaning)
        if r.dao:
            c.paths.examine(who, r.dao, observation, interpretation=meaning,
                            conditions=f"Read {source} at {place} by {sense}")
        _reserve_time(c, key, pupil, place, span)
        if fee:
            c.markets.pay(who, job.owner, fee, f"Instruction in {r.name}")
        self._lessons[key] = Lesson(source, pupil, c.now, start, span, place)
        self._log(first, "study", key, source, pupil, observation, meaning, sense, fee)
        return self._lessons[key]

    def demonstrate(self, key, *, evidence, succeeded, correction=""):
        key, evidence = label(key), label(evidence)
        c, lesson = self._session, self._lessons[key]
        if lesson.resolved or type(succeeded) is not bool:
            raise ValueError("resolve an untested lesson once")
        if correction != "":
            correction = label(correction)
        source, pupil = lesson.source, lesson.pupil
        _attended(c, key, pupil, lesson)
        who, job = c.people.owner(pupil), self.inspect(source)
        r = job.recipe
        if c.endurance.usable_since(pupil, "study", r.action) > lesson.started:
            raise ValueError("the pupil's practice was interrupted")
        if succeeded:
            if min(r.accuracy, job.quality) < 3 and not correction:
                raise ValueError("explain how the faulty instructions were corrected")
            if not c.martial.assess(pupil, source).possible or (
                    set(r.conflicts) & c.dao.traits(pupil)):
                raise ValueError("the lesson is incompatible with this form")
        first = len(c._journal)
        novice = succeeded and c.martial.mastery(who, source) is None
        result = c.martial.demonstrate(who, source, " ".join((evidence, correction)).strip(),
                                        level="Novice" if novice else None)
        if succeeded and source not in c.arts.repertoire(who):
            c.arts.learn(who, source, evidence=evidence)
        self._lessons[key] = replace(lesson, resolved=True)
        self._log(first, "demonstrate", key, evidence, succeeded, correction)
        return result

    def _replay(self, event, *, infused=False):
        match event:
            case ["begin", key, estate, maker, dict() as recipe, lots, skill, evidence,
                  material, control, heat, wage, by, tool, commission]:
                if recipe.get("infused", False) is not infused:
                    raise ValueError("use the journal for the actual type of firing")
                inputs = dict(lots)
                if len(inputs) != len(lots):
                    raise ValueError("duplicate material")
                self.begin(key, estate, maker, Recipe(**recipe), inputs=inputs, skill=skill,
                           evidence=evidence, material=material, control=control, heat=heat,
                           wage=wage, by=by, tool=tool, commission=commission)
            case ["finish", key]:
                self.finish(key)
            case ["abandon", key, reason]:
                self.abandon(key, reason=reason)
            case ["dose", key, body, risked]:
                self.dose(key, body, risked=risked)
            case ["use", key, body, action, target, result]:
                self.use(key, body, action, target=target, result=result)
            case ["study", key, source, pupil, observation, meaning, sense, fee]:
                self.study(key, source, pupil, observation=observation, meaning=meaning,
                           sense=sense, fee=fee)
            case ["demonstrate", key, evidence, succeeded, correction]:
                self.demonstrate(key, evidence=evidence, succeeded=succeeded, correction=correction)
            case _:
                raise ValueError("unknown fabrication event")
