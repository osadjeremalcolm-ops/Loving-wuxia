"""Creation of embodied arts and cultivation lineages. The keeper judges the evidence."""

from dataclasses import asdict, dataclass, replace
from fractions import Fraction as F
from math import ceil

from .arts import Ability
from .channels import _costs
from .combat_expression import Release
from .combat_methods import CombatMethod
from .geography import label
from .grades import finish_factors, grade as grade_record
from .martial import Art, MASTERY
from .protection import ProtectiveArt
from .realms import realm
from .training import _distinct


COMPLEXITY = ("simple", "structured", "intricate", "profound", "esoteric", "mystical",
              "transcendent", "origin")
STAGES = ("inspiration", "theory", "design", "prototype", "functional", "refined",
          "proven", "transmissible", "established", "evolving")
FIT = ("incompatible", "poor", "limited", "compatible", "excellent", "exceptional",
       "perfect resonance")
_FIT = (0, 40, 70, 100, 110, 120, 130)
_BANDS = ((5, 10), (10, 20), (15, 30), (25, 45), (40, 70), (60, 100), (80, 150),
          (120, 250), (200, 400), (300, 700), (500, 1500))
_FIELDS = {"dantian", "output", "circulation", "density", "renewal", "purity",
           "control", "absorption"}
_SCALING = {"fixed", "cultivation", "mastery", "dao", "evolution"}
_BRANCHES = {"modification", "refinement", "simplification", "expansion", "specialisation",
             "fusion", "derivation", "transformation", "transcendence"}


def _number(n, lower, upper):
    if type(n) is not int or not lower <= n <= upper:
        raise ValueError(f"expected an integer between {lower} and {upper}")
    return n


def specialisation(grade):
    """Suggested percentage improvement to one principal property, before quality and fit."""
    g = grade_record(grade)
    low, high = _BANDS[g.major - 1]
    return low + round(F((high - low) * (g.division - 1), 3))


@dataclass(frozen=True, slots=True)
class Chapter:
    """A surviving instruction for reaching and working at a particular realm."""

    rank: int
    exercise: str
    test: str
    risk: str
    requires: tuple[str, ...] = ()
    functions: tuple[str, ...] = ()
    techniques: tuple[str, ...] = ()

    def __post_init__(self):
        _number(self.rank, 1, 30)
        for field in ("exercise", "test", "risk"):
            object.__setattr__(self, field, label(getattr(self, field)))
        for field in ("requires", "functions", "techniques"):
            object.__setattr__(self, field, _distinct(getattr(self, field)))

    @property
    def achievement(self):
        return realm(self.rank).achievement


@dataclass(frozen=True, slots=True)
class PathDesign:
    key: str
    creator: str
    name: str
    grade: int
    tags: tuple[str, ...]
    evidence: str
    quality: int
    complexity: int
    origin: str
    parents: tuple[str, ...]
    affinities: tuple[str, ...]
    conflicts: tuple[str, ...]
    scaling: tuple[str, ...] = ()
    method: str = ""
    chapters: tuple[Chapter, ...] = ()
    reach: int = 0
    modifiers: tuple[tuple[str, int], ...] = ()
    route: str = ""
    path: str = ""
    stage: int = 0

    @property
    def kind(self):
        return "method" if self.chapters else "technique"

    def chapter(self, rank):
        for row in self.chapters:
            if row.rank == rank:
                return row
        raise ValueError("the required chapter is absent")


@dataclass(frozen=True, slots=True)
class PathFit:
    rating: str
    matches: tuple[str, ...]
    clashes: tuple[str, ...]
    missing: tuple[str, ...]
    factor: F


@dataclass(frozen=True, slots=True)
class Trial:
    person: str
    key: str
    chapter: int
    stage: str
    evidence: str
    success: bool
    when: F
    costs: tuple[tuple[str, F], ...]


@dataclass(frozen=True, slots=True)
class Inheritance:
    key: str
    teacher: str
    chapter: int
    accuracy: int
    evidence: str
    omission: str


class Pathcraft:
    def __init__(self, session):
        self._session = session
        self._designs = {}
        self._trials = {}
        self._lessons = {}
        self._taught = set()
        self._updated_at = {}
        self._copies = {}
        self._practice = {}
        self._running = {}
        self._switched = set()
        self._switched_at = {}
        self._attempts = {}

    def _log(self, start, op, *args, **options):
        self._session._journal[start:] = [["pathcraft", op, args, options]]

    def get(self, key):
        return self._designs[label(key)]

    def branches(self, key):
        key = self.get(key).key
        return tuple(k for k, d in self._designs.items() if key in d.parents)

    def _design(self, key, creator, name, grade, tags, evidence, quality, complexity,
                origin, parents, affinities, conflicts, **extras):
        c = self._session
        key, creator, name, evidence, origin = map(label, (key, creator, name, evidence, origin))
        c.people.person(creator)
        tags, parents, affinities, conflicts = map(_distinct, (tags, parents, affinities, conflicts))
        if (key in self._designs or key in c.arts._abilities or key in c.martial._arts
                or not tags or set(affinities) & set(conflicts)):
            raise ValueError("give a new version distinct tags and unambiguous affinities")
        if (origin in _BRANCHES and not parents or origin == "fusion" and len(parents) < 2
                or any(bool(self.get(k).chapters) != bool(extras.get("chapters")) for k in parents)):
            raise ValueError("identify the prior versions of this kind, including both fusion sources")
        return PathDesign(key, creator, name, grade_record(grade).index, tags, evidence,
                          _number(quality, 1, 5), _number(complexity, 1, 8), origin, parents,
                          affinities, conflicts, **extras)

    def technique(self, key, creator, ability, *, grade, tags, evidence, quality=3, complexity=2,
                  origin="invention", parents=(), affinities=(), conflicts=(), method="",
                  scaling=("cultivation", "mastery"), drill=None, costs=None, tier="ordinary",
                  rank=None, channels=(), seconds=0, combat=None, release=None, ward=None, dao=None):
        """Publish a design into the existing owners. It remains unlearned until demonstrated."""
        c = self._session
        if not isinstance(ability, Ability) or ability.technique:
            raise ValueError("supply a new Ability without a prior practice")
        if method:
            method = self.get(method).key
            if not self.get(method).chapters:
                raise ValueError("choose a cultivation method")
        scaling = _distinct(scaling)
        if (not scaling or set(scaling) - _SCALING or ("fixed" in scaling) != (rank is not None)
                or "fixed" in scaling and "cultivation" in scaling
                or "dao" in scaling and not ability.path or "evolution" in scaling and not parents):
            raise ValueError("identify an actual source for each scaling term")
        if (ward is not None and (combat or release or rank or channels or seconds or costs)
                or release and not combat or rank is not None and tier is None
                or tier is None and (channels or seconds)):
            raise ValueError("separate passive protection, measured costs and scaled releases")
        d = self._design(key, creator, ability.name, grade, tags, evidence, quality, complexity,
                         origin, parents, affinities, conflicts, scaling=scaling, method=method,
                         path=ability.path)
        key, evidence = d.key, d.evidence
        costs, channels = _costs(costs), _distinct(channels)
        if drill is None:
            drill = Art(ability.name, ability.subject, ability.burden, ability.action,
                        ability.growth, ability.effect, ability.resistance)
        parent = d.parents[0] if d.parents else None
        start = len(c._journal)
        # All registrations insert a fresh key. Undo only these records if a later
        # owner rejects its terms, e.g. an impossible tether or an unknown Dao.
        tables = (c.martial._arts, c.arts._abilities, c.arts._charges, c.arts._parents,
                  c.methods._methods, c.expressions._rules, c.energy._arts,
                  c.protection._definitions, c.dao._bindings)
        if any(key in table for table in tables):
            raise ValueError("this art is already registered")
        try:
            c.martial.teach(key, drill, origin=evidence, parent=parent)
            c.arts.define(key, replace(ability, technique=key), parent=parent, costs=costs)
            if combat is not None:
                c.methods.define(key, combat, evidence=evidence)
            if release is not None:
                c.expressions.bind(key, release, evidence=evidence)
            if ward is not None:
                if not isinstance(ward, ProtectiveArt):
                    raise ValueError("use a protective application")
                efficiency = min(300, max(1, round(ward.efficiency * finish_factors(quality)[0])))
                c.protection.define(key, replace(ward, efficiency=efficiency), evidence=evidence)
            elif tier is not None:
                c.energy.method(key, tier, rank=rank, path=channels, seconds=seconds, evidence=evidence)
            elif not any(costs.values()):
                raise ValueError("measure the cost of a custom release")
            if dao is not None:
                bound = c.dao.bind(key, ability.path, evidence=evidence, **dao)
                dao = asdict(bound)
                del dao["path"]
        except Exception:
            for table in tables:
                table.pop(key, None)
            del c._journal[start:]
            raise
        self._designs[key] = d
        self._log(start, "technique", key, d.creator, asdict(ability), grade=d.grade, tags=d.tags,
                  evidence=evidence, quality=quality, complexity=complexity, origin=d.origin,
                  parents=d.parents, affinities=d.affinities, conflicts=d.conflicts, method=method,
                  scaling=scaling, drill=asdict(drill), costs=costs, tier=tier, rank=rank,
                  channels=channels, seconds=c.energy._arts[key][4] if key in c.energy._arts else 0,
                  combat=asdict(combat) if combat else None, release=asdict(release) if release else None,
                  ward=asdict(ward) if ward else None, dao=dao)
        return d

    def method(self, key, creator, name, *, grade, tags, evidence, chapters, route,
               modifiers=None, focus="control", reach=None, quality=3, complexity=2,
               origin="invention", parents=(), affinities=(), conflicts=(), path="", stage=0,
               weights=None, drawbacks=None):
        """Record intact chapters separately from the furthest claimed continuation."""
        c = self._session
        chapters = tuple(chapters)
        if (not chapters or any(type(x) is not Chapter for x in chapters)
                or len({x.rank for x in chapters}) != len(chapters)):
            raise ValueError("identify each surviving chapter once")
        for row in chapters:
            for k in row.techniques:
                c.arts.ability(k)
        last = max(x.rank for x in chapters)
        reach = last if reach is None else _number(reach, last, 30)
        if modifiers is None:
            from .invention_balance import suggest_modifiers
            modifiers = suggest_modifiers(grade, {focus: 1} if weights is None else weights,
                                          drawbacks=drawbacks)
        elif weights is not None or drawbacks is not None:
            raise ValueError("choose explicit modifiers or a weighted distribution")
        if not modifiers or set(modifiers) - _FIELDS:
            raise ValueError("measure at least one energy property")
        boosts = tuple((k, _number(n, -99, 1500)) for k, n in modifiers.items())
        if path or stage:
            path = label(path)
            c.paths.get(path)
        d = self._design(key, creator, name, grade, tags, evidence, quality, complexity, origin,
                         parents, affinities, conflicts, chapters=chapters, reach=reach,
                         modifiers=boosts, route=label(route), path=path, stage=_number(stage, 0, 12))
        self._designs[d.key] = d
        self._log(len(c._journal), "method", d.key, d.creator, d.name, grade=d.grade,
                  tags=d.tags, evidence=d.evidence, chapters=tuple(map(asdict, chapters)),
                  route=d.route, modifiers=dict(boosts), reach=reach, quality=quality,
                  complexity=complexity, origin=d.origin, parents=d.parents,
                  affinities=d.affinities, conflicts=d.conflicts, path=path, stage=stage)
        return d

    def extend(self, key, parent, creator, *, evidence, chapters, name=None, **changes):
        """Publish a continuation, retaining old leaves and all unaltered technical terms."""
        old = self.get(parent)
        if not old.chapters:
            raise ValueError("only a method has chapters")
        new = tuple(chapters)
        if not new or any(type(r) is not Chapter for r in new):
            raise ValueError("identify the recovered or newly written instructions")
        terms = dict(grade=old.grade, tags=old.tags, quality=old.quality,
                     complexity=old.complexity, route=old.route, modifiers=dict(old.modifiers),
                     affinities=old.affinities, conflicts=old.conflicts, path=old.path,
                     stage=old.stage, reach=max(old.reach, max(r.rank for r in new)))
        if "weights" in changes or "drawbacks" in changes:
            del terms["modifiers"]
        terms.update(changes)
        return self.method(key, creator, name or old.name, evidence=evidence,
                           chapters=(*old.chapters, *new), parents=(old.key,), origin="expansion",
                           **terms)

    def fit(self, body, key):
        c, d = self._session, self.get(key)
        who = c.people.owner(body)
        present = set(c.dao.traits(body)) | set(c.gifts.expressions(body)) | set(c.roots.responses(body))
        present.update(c.people.body(body).conditions)
        hits = tuple(k for k in d.affinities if k in present)
        clashes = tuple(k for k in d.conflicts if k in present)
        missing = []
        if d.chapters:
            if d.path and (c.dao.stage(who, d.path) < d.stage or c.dao.pressure(who, d.path) >= 4):
                missing.append(d.path)
            if c.progression.sealed(who, key, d.route):
                missing.append(d.route)
        else:
            missing.extend(c.dao.missing(body, key))
            if d.method and d.method not in self.active(body):
                missing.append(d.method)
        score = 3 + len(hits) - 2 * len(clashes)
        if d.affinities and not hits:
            score -= 1
        i = 0 if missing else max(0, min(6, score))
        return PathFit(FIT[i], hits, clashes, tuple(missing), F(_FIT[i], 100))

    def history(self, key):
        return tuple(self._trials.get(self.get(key).key, ()))

    def proof(self, key):
        """Report intact, demonstrated and independently reproduced chapters without filling gaps."""
        d = self.get(key)
        achieved = [(who, n) for who, k, n in self._practice if k == d.key
                    and (not n or n <= self._session.progression.get(who).highest)]
        shown = {n for who, n in achieved}
        repeated = {n for who, n in achieved if who != d.creator}
        return d.reach, tuple(sorted(shown)), tuple(sorted(repeated))

    def _page(self, key, chapter):
        d = self.get(key)
        if d.chapters:
            d.chapter(_number(chapter, 1, 30))
        else:
            _number(chapter, 0, 0)
        return d

    def _source(self, person, d, chapter):
        if person == d.creator:
            return None
        lesson = self._lessons.get((person, d.key, chapter))
        if lesson is None:
            raise ValueError("trace the pupil's access to this version and chapter")
        return lesson

    def study_minutes(self, body, key, *, chapter=0):
        """GM planning estimate for a single trial, using the pupil's actual delivery and text."""
        c, d = self._session, self._page(key, chapter)
        who = c.people.owner(body)
        source = self._source(who, d, chapter)
        low = grade_record(d.grade).realms[0]
        gap = max(0, max(chapter, low) - c.progression.get(who).rank)
        accuracy = source.accuracy if source else 5
        fit = self.fit(body, key).factor
        if not fit:
            raise ValueError("resolve the incompatible method before practice")
        return ceil(F(5 * 2 ** (d.complexity - 1) * (4 + gap) * (10 - accuracy), 20) / fit)

    def course(self, course, person, key, *, chapter=0):
        d = self._page(key, chapter)
        return self._session.training.begin(course, person, f"{d.key} · {d.name} · {chapter}",
                                            target=chapter or None, steps=STAGES)

    def trial(self, body, key, stage, *, evidence, success=None, chapter=0, costs=None,
              course=None, spent=0, consequence=None):
        """Course experiments default to live resolution. Explicit outcomes attest observed work."""
        if success is None and course is not None:
            if costs is not None or spent or consequence:
                raise ValueError("live experiments calculate time and costs, attest observed outcomes explicitly")
            service = self._session.invention
            if service.plan(body, key, chapter=chapter).stage != stage:
                raise ValueError("use the next experimental stage")
            return service.attempt(f"experiment/{len(self._session._journal)}", body, key,
                                   course=course, evidence=evidence, chapter=chapter).trial
        if success is None:
            success = True
        c, d = self._session, self._page(key, chapter)
        body, stage, evidence = map(label, (body, stage, evidence))
        who = c.people.owner(body)
        self._source(who, d, chapter)
        if (type(success) is not bool or stage not in STAGES or not c.people._active(who).mind.can_direct(body)
                or (spent and not course)):
            raise ValueError("choose a directed trial and account for allocated practice")
        costs = _costs(costs)
        c.reserves.check(body, costs, consequence=consequence)
        start = len(c._journal)
        if course is not None:
            work = c.training.get(course)
            if work.person != who or work.goal != f"{d.key} · {d.name} · {chapter}" or work.blockers:
                raise ValueError("confirm the practitioner's unblocked course")
            entry = c.training.record(course, stage, spent=spent, conditions=evidence,
                                      completed=(stage,) if success and stage in work.remaining else (),
                                      interruption=None if success else evidence)
            spent = entry.spent
        if costs:
            c.reserves.spend(body, costs, reason=evidence, consequence=consequence)
        t = Trial(who, d.key, chapter, stage, evidence, success, c.now, tuple(costs.items()))
        self._trials.setdefault(d.key, []).append(t)
        self._log(start, "trial", body, d.key, stage, evidence=evidence, success=success,
                  chapter=chapter, costs=costs, course=course, spent=spent, consequence=consequence)
        return t

    def practice(self, body, key, *, evidence, chapter=0, level="Novice", witnesses=()):
        """A new design, a copied page and its reader's demonstrated mastery are distinct."""
        c, d = self._session, self._page(key, chapter)
        body, evidence = label(body), label(evidence)
        who = c.people.owner(body)
        lesson = self._source(who, d, chapter)
        if level not in MASTERY or not c.people._active(who).mind.can_direct(body):
            raise ValueError("give a recognised mastery and a directed body")
        if not self.fit(body, d.key).factor:
            raise ValueError("resolve the incompatible source before demonstrating it")
        if lesson and lesson.accuracy < 3 and MASTERY.index(level) > lesson.accuracy:
            raise ValueError("restore the missing instruction or develop a corrected branch")
        if not any(t.success and t.person == who and t.chapter == chapter
                   and STAGES.index(t.stage) >= STAGES.index("functional") for t in self.history(key)):
            raise ValueError("establish a functional trial of this chapter or technique first")
        witnesses = c.martial._witnesses(witnesses)
        start = len(c._journal)
        if d.chapters:
            row = d.chapter(chapter)
            if chapter > c.progression.get(who).rank + 1:
                raise ValueError("only the next crossing can be rehearsed beyond attainment")
            if set(row.requires) - c.progression.available(who) or set(row.techniques) - set(c.arts.repertoire(who)):
                raise ValueError("the chapter needs its prior functions and supporting techniques")
        else:
            c.martial.demonstrate(who, d.key, evidence, level=level, witnesses=witnesses)
            if d.key not in c.arts.repertoire(who):
                c.arts.learn(who, d.key, evidence=evidence)
        self._practice[who, d.key, chapter] = level
        self._updated_at[who, d.key, chapter] = c.now
        self._log(start, "practice", body, d.key, evidence=evidence, chapter=chapter,
                  level=level, witnesses=witnesses)

    def _lesson(self, teacher, key, chapter, evidence, accuracy, omission):
        d = self._page(key, chapter)
        teacher, evidence = label(teacher), label(evidence)
        level = self._practice.get((teacher, d.key, chapter))
        if not level or MASTERY.index(level) < 2:
            raise ValueError("a teacher must first show at least Skilled practice")
        if chapter and chapter > self._session.progression.get(teacher).highest:
            raise ValueError("rehearsal alone cannot transmit an unachieved crossing")
        accuracy = _number(accuracy, 1, 5)
        source = self._source(teacher, d, chapter)
        if source and accuracy > source.accuracy:
            raise ValueError("restore the text before transmitting clearer instructions")
        if accuracy < 5 or omission:
            omission = label(omission)
        return Inheritance(d.key, teacher, chapter, accuracy, evidence, omission)

    def teach(self, teacher, pupil, key, *, evidence, chapter=0, accuracy=5, omission=""):
        lesson = self._lesson(teacher, key, chapter, evidence, accuracy, omission)
        self._receive(pupil, lesson)
        self._taught.add((label(pupil), lesson.key, lesson.chapter))
        self._log(len(self._session._journal), "teach", teacher, pupil, key, evidence=evidence,
                  chapter=chapter, accuracy=accuracy, omission=omission)

    def copy(self, manual, teacher, key, *, evidence, chapter=0, accuracy=5, omission=""):
        manual = label(manual)
        if manual in self._copies:
            raise ValueError("give each physical copy a distinct identity")
        self._copies[manual] = self._lesson(teacher, key, chapter, evidence, accuracy, omission)
        self._log(len(self._session._journal), "copy", manual, teacher, key, evidence=evidence,
                  chapter=chapter, accuracy=accuracy, omission=omission)

    def _receive(self, pupil, lesson):
        pupil = label(pupil)
        self._session.people._active(pupil)
        if pupil == lesson.teacher:
            raise ValueError("choose another reader")
        self._lessons[pupil, lesson.key, lesson.chapter] = lesson
        self._updated_at[pupil, lesson.key, lesson.chapter] = self._session.now

    def study(self, pupil, manual, *, evidence):
        manual, evidence = label(manual), label(evidence)
        lesson = self._copies[manual]
        self._receive(pupil, lesson)
        self._taught.discard((label(pupil), lesson.key, lesson.chapter))
        self._log(len(self._session._journal), "study", pupil, manual, evidence=evidence)
        return lesson

    def active(self, body):
        """Check live seals, body, owner and retained access every time."""
        if body not in self._running:
            return ()
        c, (owner, slots) = self._session, self._running[body]
        if c.people.owner(body) != owner:
            return ()
        available = []
        for key, role, rank, factor in slots:
            d = self.get(key)
            if (c.progression.get(owner).rank >= rank and self.fit(body, key).factor
                    and not set(d.chapter(rank).requires) - c.progression.available(owner)):
                available.append(key)
            elif role == "primary":
                return ()
        return tuple(available)

    def switch(self, body, primary=None, *, evidence, auxiliary=(), parallel=(), integrated=(),
               bridge="", costs=None):
        """Reconfigure only method contributions. Established refinements remain in the body."""
        c, body, evidence = self._session, label(body), label(evidence)
        owner = c.people.owner(body)
        if not c.energy.tracked(body):
            raise ValueError("measure the existing constitution before changing circulation")
        c.endurance.require(body, "refine")
        rank = c.progression.get(owner).rank
        auxiliary, parallel, integrated = map(_distinct, (auxiliary, parallel, integrated))
        if primary is not None:
            primary = label(primary)
        elif auxiliary or parallel or integrated:
            raise ValueError("identify the primary practice")
        roles = ((primary, "primary"),) if primary else ()
        roles += tuple((k, role) for role, items in (("auxiliary", auxiliary), ("parallel", parallel),
                                                    ("integrated", integrated)) for k in items)
        _distinct(k for k, _ in roles)
        if body in self._running or integrated or bridge:
            bridge = label(bridge)
        slots, routes = [], set()
        for k, role in roles:
            d = self.get(k)
            if not d.chapters or d.route in routes and role != "integrated":
                raise ValueError("shared circulation requires an integrated bridge")
            fit = self.fit(body, k)
            if not fit.factor or any(
                    set(d.conflicts) & set(self.get(prev).tags)
                    or set(self.get(prev).conflicts) & set(d.tags) for prev, *_ in slots):
                raise ValueError("incompatible practice or sealed route")
            rows = [r.rank for r in d.chapters if r.rank <= rank
                    and (owner, k, r.rank) in self._practice]
            if not rows:
                raise ValueError("demonstrate a chapter within current attainment first")
            chapter = max(rows)
            if set(d.chapter(chapter).requires) - c.progression.available(owner):
                raise ValueError("restore the prerequisite functions")
            slots.append((k, role, chapter, fit.factor))
            routes.add(d.route)
        if not slots and body not in self._running:
            raise ValueError("no method to release")
        costs = _costs(costs)
        if rank >= 2:
            floor = c.energy.cost(body, "advanced" if bridge else "ordinary")
            costs["qi"] = max(costs.get("qi", 0), floor)
        else:
            costs["stamina"] = max(costs.get("stamina", 0), F(1))
        start = len(c._journal)
        c.reserves.spend(body, costs, reason=evidence)
        if slots:
            self._running[body] = owner, tuple(slots)
        else:
            del self._running[body]
        c.energy._resize(body, c.energy._bodies[body][0], rank, evidence)
        self._switched.add((owner, body))
        self._switched_at[body] = c.now
        self._log(start, "switch", body, primary, evidence=evidence, auxiliary=auxiliary,
                  parallel=parallel, integrated=integrated, bridge=bridge, costs=costs)
        return c.energy.profile(body)

    def _configure(self, body, base, *, structural=False):
        """One strongest contribution per property. Keep the deepest drawback as well."""
        if body not in self._running:
            return base
        active = None if structural else self.active(body)
        positive, negative = {}, {}
        for key, role, _, fit in self._running[body][1]:
            if active is not None and key not in active:
                continue
            d = self.get(key)
            share = {"primary": 1, "auxiliary": F(1, 2), "parallel": F(3, 4), "integrated": 1}[role]
            if active is not None:
                fit = min(fit, self.fit(body, key).factor)
            for k, n in d.modifiers:
                if n > 0:
                    gain = F(n, 100) * finish_factors(d.quality)[0] * share * fit
                    positive[k] = max(positive.get(k, 0), gain)
                else:
                    negative[k] = min(negative.get(k, 0), F(n, 100))
        changes = {}
        for k in sorted(positive.keys() | negative.keys()):
            value = getattr(base, k) * (1 + positive.get(k, 0)) * (1 + negative.get(k, 0))
            changes[k] = min(1, value) if k == "purity" else value
        return replace(base, **changes)

    def _crossing(self, body, key):
        c, d = self._session, self.get(key)
        owner = c.people.owner(body)
        target = c.progression.get(owner).next_realm
        if target is None:
            raise ValueError("no further crossing is defined")
        row = d.chapter(target.rank)
        if target.rank > 1 and key not in self.active(body):
            raise ValueError("the method must remain in circulation")
        if (not self.fit(body, key).factor or (owner, key, row.rank) not in self._practice
                or set(row.requires) - c.progression.available(owner)
                or set(row.techniques) - set(c.arts.repertoire(owner))):
            raise ValueError("rehearse the next chapter with all its supports")
        return row

    def offer(self, attempt, body, key, *, course=None, companions=()):
        """Use the ordinary consent, risk, evidence, payment and advancement owners."""
        attempt, body, key = map(label, (attempt, body, key))
        training = self._session.development
        if course is not None and label(course) in training._courses:
            foundation = training.get(course)
            if (foundation.body, foundation.method) != (body, key):
                raise ValueError("use this foundation's own body and cultivation method")
            return training.offer(attempt, course, companions=companions)
        return self._offer(attempt, body, key, course=course, companions=companions)

    def _offer(self, attempt, body, key, *, course, companions):
        c, d = self._session, self.get(key)
        row = self._crossing(body, key)
        companions = _distinct(companions)
        start = len(c._journal)
        result = c.progression.offer(attempt, c.people.owner(body),
                                     f"{d.name} · {row.exercise} · {row.test}",
                                     course=course, risk=row.risk, companions=companions)
        self._attempts[attempt] = body, key
        self._log(start, "offer", attempt, body, key, course=course, companions=companions)
        return result

    def _confirm(self, attempt, body, functions):
        if attempt not in self._attempts:
            return functions
        original, key = self._attempts[attempt]
        if original != body:
            raise ValueError("the rehearsal belongs to a different body")
        row = self._crossing(body, key)
        return tuple(dict.fromkeys((*functions, *row.functions)))

    def _missing(self, body, key):
        if key not in self._designs:
            return ()
        c = self._session
        fit = self.fit(body, key)
        if not fit.factor:
            return fit.missing or fit.clashes or ("incompatible art",)
        if (c.people.owner(body), key, 0) not in self._practice:
            return ("demonstrated application",)
        return ()

    def output(self, body, key):
        """Coefficient for the declared effect. Dao and martial controls remain with their owners."""
        c, d = self._session, self.get(key)
        if d.chapters:
            raise ValueError("use the active energy profile for a method")
        factor = finish_factors(d.quality)[0] * self.fit(body, key).factor
        if "mastery" in d.scaling:
            level = c.martial.mastery(c.people.owner(body), key)
            factor *= F((85, 90, 95, 100, 105, 110, 115, 120)[MASTERY.index(level)], 100) if level else 0
        if "evolution" in d.scaling:
            parents = [self.get(k).grade for k in d.parents]
            factor *= F(100 + min(15, max(0, d.grade - max(parents))), 100)
        return factor

    def _expense(self, body, key):
        if key not in self._designs:
            return F(1)
        d = self.get(key)
        fit = self.fit(body, key).factor
        if not fit:
            raise ValueError("incompatible technique")
        return finish_factors(d.quality)[2] / fit

    def _physical(self, body, key):
        """Realm I can rehearse the vital form of a scalable release using stamina."""
        c = self._session
        return (key in self._designs and key in c.energy._arts
                and c.energy._arts[key][1] is None and c.energy._arts[key][0] != "domain"
                and c.energy._rank(body) == 1)

    def _stamina(self, body, key):
        c = self._session
        tier = c.energy._arts[key][0]
        price = {"negligible": 1, "ordinary": 1, "advanced": 2, "defence": 3,
                 "major": 4, "signature": 6, "supreme": 8, "ultimate": 10,
                 "forbidden": 20, "projection": 5}
        return price[tier] * self._expense(body, key)

    def _combat(self, body, key, action, force, guard, activation):
        d, c = self.get(key), self._session
        factor = self.output(body, key)
        # Quantise on the existing small combat scale. Never multiply an entire
        # realm's baseline by a weapon or an art's workmanship.
        bonus = max(-3, min(3, round(5 * (factor - 1))))
        if action in ("guard", "parry", "evade"):
            guard += bonus
        else:
            force += bonus
        level = MASTERY.index(c.martial.mastery(c.people.owner(body), key))
        excess = max(0, d.complexity - 1 - level)
        gap = max(0, grade_record(d.grade).realms[0] - c.energy._rank(body))
        activation = ceil(activation * F(10 + excess + gap, 10))
        return force, guard, activation, f"{grade_record(d.grade).name} · output ×{factor}"

    def guidance(self, body):
        """Offer prompts without requiring a full repertoire."""
        c = self._session
        answers = {tag: key for key in c.arts.repertoire(c.people.owner(body))
                   if key in self._designs for tag in self.get(key).tags}
        if methods := self.active(body):
            answers["cultivation"] = methods[0]
        return c.guidance.review(body, answers=answers)

    def brief(self, body):
        c = self._session
        who = c.people.owner(body)
        for key, d in self._designs.items():
            if d.creator != who and not any(p == who and k == key for p, k, _ in self._lessons):
                continue
            scale = grade_record(d.grade)
            low, high = scale.realms
            fit = self.fit(body, key)
            yield (f"{d.name} · {scale.name} ({low}–{high}) · quality {d.quality} · "
                   f"{COMPLEXITY[d.complexity - 1]} · {fit.rating}")
            history = [t for t in self.history(key) if t.person == who]
            if not d.chapters:
                yield from c.invention.brief(body, key)
            else:
                for row in d.chapters:
                    if d.creator == who or (who, key, row.rank) in self._lessons:
                        yield f"Chapter {row.rank}"
                        yield from c.invention.brief(body, key, chapter=row.rank)
            if history:
                latest = history[-1]
                result = "shown" if latest.success else "setback"
                yield f"{latest.stage} · {result} · {latest.evidence}"
            if d.chapters:
                reach, shown, repeated = self.proof(key)
                yield f"Claims through {reach} · demonstrated {shown} · reproduced {repeated}"
                next_rank = c.progression.get(who).rank + 1
                if next_rank <= 30:
                    row = next((r for r in d.chapters if r.rank == next_rank), None)
                    yield (f"{row.exercise} · {row.test} · risk {row.risk}" if row else
                           f"Missing chapter {next_rank}")
            else:
                ability = c.arts.ability(key)
                view = c.arts.assess(key, body)
                yield (f"{ability.effect} · counter {ability.resistance} · "
                       f"{view.missing or view.shortage or view.occupied or view.costs or 'on impact'}")

    def _replay(self, event):
        op, args, options = event
        args, options = list(args), options.copy()
        if op == "technique":
            args[2] = Ability(**args[2])
            options["drill"] = Art(**options["drill"])
            if options["combat"]:
                values = options["combat"].copy()
                for name in ("reach", "area", "load"):
                    values[name] = F(values[name])
                options["combat"] = CombatMethod(**values)
            for k, cls in (("release", Release), ("ward", ProtectiveArt)):
                if options[k]:
                    options[k] = cls(**options[k])
        elif op == "method":
            options["chapters"] = tuple(Chapter(**row) for row in options["chapters"])
        elif op not in ("trial", "practice", "teach", "copy", "study", "switch", "offer"):
            raise ValueError("unknown pathcraft event")
        for k in ("spent", "seconds"):
            if k in options and options[k]:
                options[k] = F(options[k])
        if "costs" in options:
            options["costs"] = {k: F(n) for k, n in options["costs"].items()}
        getattr(self, op)(*args, **options)
