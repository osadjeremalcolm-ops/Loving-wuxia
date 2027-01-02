"""Live experiments for methods and techniques. Evidence, practice and mastery stay separate."""

from dataclasses import dataclass
from fractions import Fraction as F
from math import ceil

from .cohorts import TALENT
from .geography import label
from .grades import grade
from .invention_balance import DesignBalance, assess_design
from .martial import MASTERY
from .pathcraft import STAGES, Trial
from .rulings import Factor, _normal, odds
from .training import _distinct
from .turn_checks import Attempt


@dataclass(frozen=True, slots=True)
class Plan:
    stage: str
    originality: str
    sources: tuple[str, ...]
    balance: DesignBalance
    minutes: int
    costs: tuple[tuple[str, F], ...]
    difficulty: int
    terms: tuple[Factor, ...]
    blockers: tuple[str, ...]

    @property
    def threshold(self):
        return self.difficulty - sum(term.amount for term in self.terms)

    @property
    def chance(self):
        return F(0) if self.blockers else odds(self.threshold).full


@dataclass(frozen=True, slots=True)
class Experiment:
    plan: Plan
    trial: Trial
    outcome: str
    face: int | None
    changed: str
    insight: str
    justification: str


def _signature(c, d, chapter):
    """A conservative comparison of declared mechanics, never a judgement of literary novelty."""
    if d.chapters:
        row = d.chapter(chapter)
        return (_normal(d.route), _normal(row.exercise), sorted(d.modifiers), d.path, d.stage,
                sorted(d.affinities), sorted(d.conflicts), sorted(row.requires),
                sorted(row.functions), sorted(row.techniques))
    a = c.arts.ability(d.key)
    return (_normal(a.action), _normal(a.subject), _normal(a.effect), d.method, d.path,
            a.focus, a.area, sorted(a.requires), sorted(a.functions), sorted(a.occupies),
            sorted(a.traits), sorted(a.expressions), sorted(a.senses), sorted(a.establishes),
            sorted(a.laws), a.compact, a.conduit, sorted(d.scaling), sorted(d.affinities),
            sorted(d.conflicts), c.methods.get(d.key), c.protection._definitions.get(d.key),
            c.energy._arts.get(d.key, ())[:5], c.arts._charges[d.key], c.dao.application(d.key))


def _origins(c, who, d, chapter, lesson):
    """Only this person's known pages count. A renamed copy confers no invention credit."""
    p = c.pathcraft
    if lesson:
        return "transmission", (d.key,), 0
    incoming = set(d.parents)
    known_pages = {}
    for learner, source, page in p._lessons:
        if learner == who:
            known_pages.setdefault(source, []).append(page)
    prior, duplicate = [], None
    signature = _signature(c, d, chapter)
    for key, other in p._designs.items():
        if key == d.key or other.kind != d.kind:
            continue
        known = known_pages.get(key, ())
        if who == other.creator:
            known = [r.rank for r in other.chapters] or [0]
        if (chapter in known and (who, key, chapter) in p._practice
                and d.quality <= other.quality and d.grade <= other.grade
                and _signature(c, other, chapter) == signature):
            duplicate = key
        if key in incoming:
            if not known:
                raise ValueError("establish access to each source before adapting it")
            # Reuse of another chapter can inform an extension but never proves this one.
            level = max((MASTERY.index(p._practice[who, key, n]) + 1 for n in known
                         if (who, key, n) in p._practice), default=0)
            prior.append((key, level))
    if duplicate:
        return "same design", (duplicate,), 0
    if not prior:
        return "independent", (), 0
    kind = "synthesis" if len(prior) > 1 else "adaptation"
    return kind, tuple(k for k, _ in prior), min(2, (min(n for _, n in prior) + 1) // 2)


def _factors(c, who, d, fit, skill, experience, circumstances, reason, insight):
    entries = c.roots.appraisals(who, "comprehension")
    ranks = tuple(k for k, _ in TALENT.shares)
    talent = entries[-1].potential.aptitude if entries else None
    if talent in ranks:
        yield Factor("attribute", sum(ranks.index(talent) >= i for i in (1, 3, 5)),
                     f"Comprehension aptitude · {talent}")
    dao = c.dao.stage(who, d.path) if d.path else 0
    if dao or skill:
        yield Factor("skill", min(4, skill + (dao + 2) // 3),
                     f"Demonstrated sources {skill} · relevant Dao stage {dao}")
    if fit.factor != 1:
        yield Factor("technique", max(-2, min(2, round(5 * (fit.factor - 1)))),
                     f"Personal fit · {fit.rating}")
    if experience:
        yield Factor("experience", experience, "Observations from earlier experiments")
    if insight:
        yield Factor("preparation", 3, f"Breakthrough · {insight}")
    if circumstances or reason:
        yield Factor("circumstances", circumstances, label(reason))


def _rehearsal(c, body, d, chapter, stage, rank, conditions):
    """Rehearse under the real bodily restrictions. No free cast or actual effect."""
    who = c.people.owner(body)
    missing, costs = [], {}
    if d.chapters:
        row = d.chapter(chapter)
        if chapter > rank + 1:
            missing.append("only the next crossing can be rehearsed")
        missing.extend(k for k in row.requires if k not in c.progression.available(who))
        missing.extend(k for k in row.techniques if k not in c.arts.repertoire(who))
    else:
        if c.progression.sealed(who, d.key, c.arts.ability(d.key).action, "invoke"):
            missing.append("sealed technique")
        readiness = c.arts._assess(d.key, body, conditions=conditions, rehearsal=True)
        missing.extend(readiness.missing + readiness.occupied)
        ward = c.protection._definitions.get(d.key)
        if ward and rank < ward.minimum_rank:
            missing.append("insufficient attainment for the ward")
        if readiness.shortage:
            missing.append(readiness.shortage)
        if c.energy._credit(body, d.key):
            missing.append("settle the prepared release before testing")
        costs.update(readiness.costs)
    # Even a passive ward needs a test impulse. Never charge it for standing ready.
    if rank > 1:
        tier = "advanced" if stage == "prototype" else "defence"
        floor = c.energy.cost(body, tier, factor=F(d.complexity + 3, 4))
        costs["qi"] = max(costs.get("qi", 0), floor)
    else:
        costs["stamina"] = max(costs.get("stamina", 0), F(1 + d.complexity // 2))
    try:
        c.reserves.check(body, costs)
    except (ValueError, KeyError) as exc:
        missing.append(str(exc))
    return costs, missing


class Invention:
    """Private projections and paid trials. Never award mastery or advance a clock here."""

    def __init__(self, session):
        self._session = session
        self._results = {}

    def get(self, event):
        return self._results[label(event)]

    def plan(self, body, key, *, chapter=0, conditions=(), circumstances=0, reason="",
             insight="", justification=""):
        """Recalculate against the person, chapter, version, present body and working conditions."""
        c, body = self._session, label(body)
        p = c.pathcraft
        d = p._page(key, chapter)
        who = c.people.owner(body)
        lesson = p._source(who, d, chapter)
        conditions = _distinct(conditions)
        if type(circumstances) is not int or abs(circumstances) > 4:
            raise ValueError("circumstances must be an integer from -4 to 4")
        reason, insight, justification = (label(v) if v != "" else ""
                                          for v in (reason, insight, justification))
        if not c.people._active(who).mind.can_direct(body):
            raise ValueError("direct the practising body")
        c.endurance.require(body, "refine" if d.chapters else "invoke")
        fit = p.fit(body, d.key)
        if not fit.factor:
            raise ValueError(f"resolve the incompatible foundation · {fit.missing or fit.clashes}")
        rank = c.energy._rank(body)
        power = grade(d.grade)
        origin, sources, skill = _origins(c, who, d, chapter, lesson)
        balance = assess_design(c, d, rank=rank)
        prior = [t for t in p.history(d.key) if t.person == who and t.chapter == chapter]
        proven = any(t.success and STAGES.index(t.stage) >= STAGES.index("functional") for t in prior)
        built = any(t.success and t.stage == "prototype" for t in prior)
        stage = "proven" if proven else (
            "functional" if built or lesson or insight or origin == "same design" else "prototype")
        failures = [t for t in prior if t.stage == stage and not t.success]
        partial = any(r.trial in failures and r.outcome == "partial" for r in self._results.values())
        experience = min(2, len(failures) + int(partial))
        terms = tuple(_factors(c, who, d, fit, skill, experience, circumstances, reason, insight))
        low, high = power.realms
        gap = max(0, low - rank, chapter - rank)
        surplus = min(4, max(0, rank - high))
        novelty = {"transmission": 0, "same design": 0, "adaptation": 1,
                   "independent": 2, "synthesis": 3}[origin]
        # A speculative parent cannot halve the work of an original invention.
        if origin == "adaptation" and not skill:
            novelty = 2
        demand = 0 if proven else novelty
        difficulty = (6 + d.complexity + demand + (power.major - 1) // 3 + int(power.division == 4)
                      + int(stage != "prototype") + max(0, d.quality - 3)
                      + (5 - lesson.accuracy if lesson else 0) + 2 * gap - surplus + balance.excess)
        # Study is one drill. Original research adds iterations, especially at high grades.
        work = F(p.study_minutes(body, key, chapter=chapter))
        if demand:
            work *= F((power.major + d.complexity) ** 2 * demand, 4)
            work *= F(3 if d.chapters else 2, 2)
            if stage == "prototype":
                work /= 2
        work *= F(10 + balance.excess + max(0, d.quality - 3), 10 + 2 * (skill + experience + surplus))
        if insight:
            work /= 4
        costs, blockers = _rehearsal(c, body, d, chapter, stage, rank, conditions)
        if balance.excess and not justification and not lesson and not proven:
            blockers.append("reduce the proposed effects or justify the excess")
        if difficulty - sum(t.amount for t in terms) > 20:
            blockers.append("no full success possible under these conditions")
        return Plan(stage, origin, sources, balance, max(1, ceil(work)), tuple(costs.items()),
                    difficulty, terms, tuple(dict.fromkeys(blockers)))

    def brief(self, body, key, *, chapter=0, **context):
        """Keeper only. Include the specific reason a trial cannot currently be attempted."""
        try:
            q = self.plan(body, key, chapter=chapter, **context)
        except (KeyError, ValueError) as exc:
            yield f"Research unavailable · {exc}"
            return
        yield (f"{q.originality} · {q.stage} · {q.minutes} active minutes · "
               + ", ".join(f"{n} {pool}" for pool, n in q.costs))
        yield from q.balance.notes
        if q.blockers:
            yield "Resolve first · " + " · ".join(q.blockers)
        else:
            yield f"Full success · {q.chance * 100}%"

    def attempt(self, event, body, key, *, course, evidence, chapter=0, conditions=(),
                circumstances=0, reason="", changed="", insight="", justification="", face=None):
        """Resolve one fresh experiment against work already done, with no free rerolls."""
        event, body, key, course, evidence = map(label, (event, body, key, course, evidence))
        c = self._session
        if c.turns.current() or c.intervals.current() or c.intervals.due():
            raise ValueError("finish the pending action or world decision before settling research")
        conditions = _distinct(conditions)
        options = dict(chapter=chapter, conditions=conditions, circumstances=circumstances,
                       reason=reason, insight=insight, justification=justification)
        plan = self.plan(body, key, **options)
        if plan.blockers:
            raise ValueError(" · ".join(plan.blockers))
        d, who = c.pathcraft.get(key), c.people.owner(body)
        work = c.training.get(course)
        if (work.person != who or work.goal != f"{d.key} · {d.name} · {chapter}"
                or work.blockers or work.steps != STAGES):
            raise ValueError("use the unblocked course for this person and chapter")
        if c.training.available(course) < plan.minutes:
            raise ValueError(f"the trial requires {plan.minutes} unallocated active minutes")
        goal = f"Experiment · {key} · {chapter} · {plan.stage}"
        last = c.rulings._last.get((who, _normal(goal)))
        if last:
            changed = label(changed)
            if any(_normal(r.changed) == _normal(changed) for r in self._results.values()
                   if (r.trial.person, r.trial.key, r.trial.chapter, r.trial.stage)
                   == (who, key, chapter, plan.stage)):
                raise ValueError("describe a new correction or different test")
        elif changed != "":
            raise ValueError("only a retry needs a correction")
        retry = dict(follows=last, changed=changed or None)
        if plan.threshold <= 1:
            action = Attempt(goal, evidence, basis="The conditions settle every possible result", **retry)
        else:
            action = Attempt(goal, evidence, scale=f"{grade(d.grade).name} · {d.name}",
                             stake=f"Demonstrate the {plan.stage} under the declared conditions",
                             danger="Spend the time and reserves without proving the design",
                             partial="The principle holds briefly. Isolate the instability.",
                             failure="The test fails. Change the approach before trying again.",
                             obstacle=f"Reproduce {d.name} · complexity {d.complexity}",
                             terms=plan.terms, difficulty=plan.difficulty, **retry)
        start = len(c._journal)
        words, result, die = action.finish(c, body, event, action.bind(c, body), face=face)
        note = evidence if result == "success" else f"{evidence} · {words}"
        trial = c.pathcraft.trial(body, key, plan.stage, chapter=chapter, evidence=note,
                                  success=result == "success", costs=dict(plan.costs),
                                  course=course, spent=plan.minutes)
        row = Experiment(plan, trial, result, die, changed, insight, justification)
        self._results[event] = row
        c._journal[start:] = [["invention", event, body, key, dict(
            options, course=course, evidence=evidence, changed=changed, face=die),
            plan.stage, plan.minutes, result]]
        return row

    def _replay(self, details):
        event, body, key, options, stage, minutes, outcome = details
        if options["face"] is None:
            forecast = {k: options[k] for k in ("chapter", "conditions", "circumstances",
                                                "reason", "insight", "justification")}
            if self.plan(body, key, **forecast).threshold > 1:
                raise ValueError("an uncertain experiment requires its recorded face")
        row = self.attempt(event, body, key, **options)
        if (row.plan.stage, row.plan.minutes, row.outcome) != (stage, minutes, outcome):
            raise ValueError("the experiment disagrees with the recorded result")
