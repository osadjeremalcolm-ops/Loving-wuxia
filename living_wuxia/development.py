"""Evidence of cultivation under a living method. A pressure test cannot award a realm."""

from dataclasses import asdict, dataclass, replace
from fractions import Fraction as F
from math import ceil

from . import method_refining
from .geography import label
from .method_support import MethodSupport, assess_method
from .progression import Demonstration
from .routines import Routine
from .routes import minutes
from .rulings import Factor, _normal, odds
from .training import _distinct
from .turn_checks import Attempt


STEPS = ("stable return", "recovery under strain", "independent repetition")


@dataclass(frozen=True, slots=True)
class Foundation:
    body: str
    owner: str
    revision: int
    method: str
    chapter: int
    depth: int
    progress: F = F(0)
    proofs: tuple[Demonstration, ...] = ()


@dataclass(frozen=True, slots=True)
class Exercise:
    support: MethodSupport
    step: str
    minutes: int
    rate: F
    inherited: bool
    question: str


@dataclass(frozen=True, slots=True)
class Pressure:
    difficulty: int
    terms: tuple[Factor, ...]
    pool: str
    cost: F
    question: str

    @property
    def threshold(self):
        return self.difficulty - sum(f.amount for f in self.terms)

    @property
    def chance(self):
        return odds(self.threshold).full


@dataclass(frozen=True, slots=True)
class TestResult:
    plan: Pressure
    result: str
    face: int | None
    when: F


class Development:
    """Private guidance and recorded practice. Only Progression changes attainment."""

    def __init__(self, session):
        self._c = session
        self._courses = {}
        self._offers = {}
        self._tests = {}

    def _log(self, start, *row):
        self._c._journal[start:] = [["development", *row]]

    def support(self, body):
        return assess_method(self._c, body)

    def quote(self, body, lot, amount):
        return method_refining.quote(self._c, body, lot, amount)

    def refine(self, body, lot, amount, *, course, evidence):
        start = len(self._c._journal)
        result = method_refining.refine(self._c, body, lot, amount, course=course, evidence=evidence)
        self._c.cultivation._session_credit(body, course, held=True)
        self._log(start, "refine", body, lot, str(F(amount)), course, evidence, str(result.delta))
        return result

    def begin(self, course, body, *, goal, depth=3):
        """Choose how much to consolidate before seeking a demonstration."""
        c = self._c
        course, body, goal = map(label, (course, body, goal))
        s = self.support(body)
        if not s or type(depth) is not int or not 1 <= depth <= len(STEPS):
            raise ValueError("choose an active practice and one to three foundation exercises")
        owner = c.people.owner(body)
        target = c.progression.get(owner).next_realm
        row = Foundation(body, owner, len(c.progression.history(owner)), s.key, s.chapter, depth)
        start = len(c._journal)
        c.training.begin(course, owner, goal, steps=STEPS[:depth], target=target.rank if target else None)
        self._courses[course] = row
        self._log(start, "begin", course, body, goal, depth)
        return row

    def get(self, course):
        return self._courses[label(course)]

    def _live(self, course):
        c, row = self._c, self.get(course)
        work, s = c.training.get(course), self.support(row.body)
        if (not s or (row.method, row.chapter) != (s.key, s.chapter)
                or row.owner != c.people.owner(row.body)
                or row.revision != len(c.progression.history(row.owner))):
            raise ValueError("restore this practitioner's method, chapter and attainment")
        if work.blockers or work.completed != STEPS[:len(row.proofs)]:
            raise ValueError("resolve outstanding obstacles or reassess the lost foundation")
        return row, s

    def carried(self, body):
        """Only a full foundation supporting the present ascent helps the following realm."""
        c = self._c
        if not self._offers:
            return False
        state = c.progression.get(c.people.owner(body))
        return any((r := c.progression._results.get(key)) is not None
                   and r.after is state and r.body == body and r.outcome == "success"
                   and self.get(course).depth == len(STEPS) for key, course in self._offers.items())

    def exercise(self, course):
        row, s = self._live(course)
        c = self._c
        state = c.progression.get(row.owner)
        stage = len(row.proofs)
        if stage == row.depth:
            raise ValueError("all selected foundation exercises have been demonstrated")
        if s.borrowed and stage == 2:
            raise ValueError("repeat without borrowed functions")
        inherited = self.carried(row.body)
        # Local minutes for one concrete test, never the time to attain a whole realm.
        load = 120 * (1 + (state.rank - 1) // 4) * (1 + stage)
        rate = s.efficiency * (F(11, 10) if inherited else 1) / load
        return Exercise(s, STEPS[stage], ceil((1 - row.progress) / rate), rate, inherited,
                        state.current.question)

    def practise(self, course, duration, *, evidence, proof=None):
        """Close a real stretch of work. Only a demonstrated result completes an exercise."""
        c, course, evidence = self._c, label(course), label(evidence)
        row, q = self.get(course), self.exercise(course)
        body, who = row.body, row.owner
        duration = minutes(duration, "practice", positive=True)
        if duration > q.minutes:
            raise ValueError("stop at the next exercise decision")
        progress = min(F(1), row.progress + duration * q.rate)
        if proof is not None:
            if (progress < 1 or not isinstance(proof, Demonstration) or not proof.lasting
                    or any(_normal(old.observation) == _normal(proof.observation) for old in row.proofs)):
                raise ValueError("demonstrate a new durable result after sufficient work")
            if q.step == STEPS[-1] and proof.basis != "independent":
                raise ValueError("the final repetition must stand independently")
        method_refining.check_work(c, body, course, duration)
        rank = c.energy._rank(body)
        uses = ("practice", "circulate" if rank > 1 else "refine")
        since = method_refining.route_since(c, body, row.method, row.chapter, uses)
        method_refining._check_window(c, body, duration, since)
        # An unproven exercise needs a fresh observation. A full sitting never banks
        # excess effort for a later question, even if the first demonstration failed.
        gain = progress - row.progress
        if not proof and progress == 1:
            progress = F(9, 10)
        if rank == 1:
            costs = {"stamina": 2 * gain}
        else:
            costs = {"qi": c.energy.cost(body, "major", factor=gain)}
        c.reserves.check(body, costs)
        site = c.atlas.position(body)
        world = c.atlas.place(site).world
        routine = Routine(world, q.step, c.reading(world) - duration, duration,
                          place=site, participants=(who,))
        start = len(c._journal)
        c.calendar.add(f"foundation/{course}/{len(c.training.history(course))}", routine)
        c.training.record(course, q.step, spent=duration, conditions=evidence,
                          completed=(q.step,) if proof else (), retained=(proof.retained,) if proof else ())
        c.reserves.spend(body, costs, reason=evidence)
        updated = replace(row, progress=F(0) if proof else progress,
                          proofs=row.proofs + ((proof,) if proof else ()))
        self._courses[course] = updated
        c.cultivation._session_credit(body, course, held=not q.support.borrowed)
        self._log(start, "practise", course, str(duration), evidence, asdict(proof) if proof else None,
                  str(updated.progress), {k: str(n) for k, n in costs.items()})
        return updated

    def _requirements(self, course):
        c = self._c
        row, support = self._live(course)
        target = c.progression.get(row.owner).next_realm
        if not target:
            raise ValueError("there is no further realm on this scale")
        if (not support.next_ready or support.borrowed or len(row.proofs) != row.depth
                or c.energy._rank(row.body) != target.rank - 1):
            raise ValueError("finish the foundation and rehearse the accessible chapter with lasting support")
        d = c.pathcraft.get(row.method)
        needed = (*d.chapter(row.chapter).requires, *d.chapter(target.rank).requires)
        method_refining.route_since(c, row.body, row.method, target.rank, ("practice", "refine"))
        return row, support, target, tuple(dict.fromkeys(needed))

    def offer(self, key, course, *, companions=()):
        """Use the ordinary risk, standards, chapter and consent machinery together."""
        c = self._c
        key, course, companions = label(key), label(course), _distinct(companions)
        row, _, _, needs = self._requirements(course)
        if not c.balance.examine(course, requires=needs).ready:
            raise ValueError("review unmet standards or an existing attempt")
        start = len(c._journal)
        trial = c.pathcraft._offer(key, row.body, row.method, course=course, companions=companions)
        c.balance._exams[key] = needs
        self._offers[key] = course
        self._log(start, "offer", key, course, companions)
        return trial

    def pressure(self, course, *, circumstances=0, reason=""):
        """Estimate a particular obstacle. No age, years of study or automatic realm credit."""
        row, s, target, _ = self._requirements(course)
        c = self._c
        if type(circumstances) is not int or abs(circumstances) > 4:
            raise ValueError("bound the circumstances to four points either way")
        terms = [Factor("preparation", row.depth, "Foundation exercises demonstrated"),
                 Factor("technique", max(-2, min(2, round(5 * (s.efficiency - 1)))),
                        "Suitability of the active chapter")]
        if circumstances or reason != "":
            terms.append(Factor("circumstances", circumstances, label(reason)))
        difficulty = 12 + (target.rank - 1) // 6 + (5 - s.next_accuracy)
        # Control and purity enter once through Energy. Consolidation reduces wasted effort.
        pool = "stamina" if target.rank == 2 else "qi"
        base = F(3) if pool == "stamina" else c.energy.breakthrough(row.body)
        return Pressure(difficulty, tuple(terms), pool, base * F(21 - row.depth, 20), target.question)

    def test(self, key, *, conditions, circumstances=0, reason="", face=None, changed="",
             settled=None, basis=""):
        """Commit the pressure and its cost once. The keeper still reviews the evidence."""
        c = self._c
        key, conditions = label(key), label(conditions)
        if key in self._tests:
            raise ValueError("this attempt has already faced the pressure")
        trial = c.progression._pending(key)
        course = self._offers[key]
        row = self.get(course)
        body, who = row.body, row.owner
        if c.turns.current() or c.intervals.current() or c.intervals.due():
            raise ValueError("finish pending actions and decisions first")
        if not c.social.agreed(trial.proposal):
            raise ValueError("obtain everyone's agreement first")
        for person in c.social.proposal(trial.proposal).participants:
            c.people._active(person)
        if not c.people.mind(who).can_direct(body) or c.progression.pending(who) != (key,):
            raise ValueError("resolve competing attempts and restore direction first")
        q = self.pressure(course, circumstances=circumstances, reason=reason)
        c.balance._confirm(key, body)
        method_refining.route_since(c, body, row.method, row.chapter, ("practice", "refine"))
        costs = {q.pool: q.cost}
        c.reserves.check(body, costs)
        goal = f"Hold the crossing · {row.revision} · {trial.target}"
        previous = c.rulings._last.get((who, _normal(goal)))
        if previous:
            changed = label(changed)
        elif changed != "":
            raise ValueError("a first attempt needs no retry explanation")
        retry = dict(follows=previous, changed=changed or None)
        if settled is not None:
            if type(settled) is not bool:
                raise ValueError("a settled question needs a clear result")
            action = Attempt(goal, conditions, basis=label(basis), possible=settled, **retry)
        else:
            if basis != "" or q.threshold > 20:
                raise ValueError("review an impossible obstacle or document a settled result")
            action = Attempt(goal, conditions, scale=q.question, stake=trial.method,
                             danger=trial.risk, partial="The change depends on continued support.",
                             failure="The return breaks under pressure.", terms=q.terms,
                             difficulty=q.difficulty, obstacle="Sustain the change outside the exercise",
                             **retry)
        start = len(c._journal)
        _, result, die = action.finish(c, body, f"pressure/{key}", action.bind(c, body), face=face)
        c.reserves.spend(body, costs, reason=conditions)
        self._tests[key] = TestResult(q, result, die, c.now)
        self._log(start, "test", key, conditions, circumstances, reason, die, changed,
                  settled, basis, result, str(q.cost))
        return self._tests[key]

    def result(self, key):
        return self._tests[label(key)]

    def _prepaid(self, key, body, outcome):
        """The ordinary progression owner records these costs without a second debit."""
        if key not in self._offers:
            return None
        course = self._offers[key]
        if self.get(course).body != body:
            raise ValueError("the same vessel must demonstrate the crossing")
        check = self._tests.get(key)
        if not check:
            if outcome == "interrupted":
                return {}
            raise ValueError("test the agreed pressure before adjudicating the crossing")
        if outcome == "success":
            if check.result != "success":
                raise ValueError("the test did not hold")
            self._requirements(course)
        if outcome == "partial" and check.result not in ("success", "partial"):
            raise ValueError("this test left no partial advance")
        return {check.plan.pool: check.plan.cost}

    def practice_record(self, body):
        """Player-safe progress, excluding private evidence, predictions and teacher details."""
        c = self._c
        owner = c.people.owner(body)
        for key, record in reversed(self._courses.items()):
            if record.body != body or record.owner != owner or not c.training.history(key):
                continue
            try:
                self._live(key)
            except ValueError:
                continue
            work = c.training.get(key)
            yield "Exercises shown", f"{len(record.proofs)} of {record.depth}"
            yield "Active practice", f"{work.spent} min"
            if len(record.proofs) < record.depth:
                yield "Next exercise", STEPS[len(record.proofs)]
            break
        if self.carried(body):
            yield "Retained foundation", "Independent repetition"

    def brief(self, body):
        """Keeper only. Distinguish the active method from missing or inaccessible pages."""
        yield from self._c.cultivation.brief(body)
        c, s = self._c, self.support(body)
        if not s:
            return
        yield from s.notes
        yield f"Practice rate · {100 * s.efficiency}% of a standard exercise"
        if self.carried(body):
            yield "Independent foundation from the last crossing · 10% faster practice"
        if c.energy._rank(body) >= 2:
            profile = c.energy.profile(body)
            yield f"Absorption ceiling · {min(profile.circulation, profile.absorption_per_second)} qi/s"
        for course, row in self._courses.items():
            if row.body != body or row.method != s.key or row.owner != c.people.owner(body):
                continue
            try:
                self._live(course)
                if len(row.proofs) < row.depth:
                    q = self.exercise(course)
                    yield f"{course} · {q.step} · {q.minutes} active minutes to the next review"
                elif s.next_ready:
                    test = self.pressure(course)
                    yield f"{course} · {test.cost} {test.pool} · pressure alone {100 * test.chance}%"
            except ValueError:
                continue

    def _replay(self, event):
        match event:
            case ["begin", course, body, goal, depth]:
                self.begin(course, body, goal=goal, depth=depth)
            case ["practise", course, duration, evidence, proof, _, _]:
                self.practise(course, F(duration), evidence=evidence,
                              proof=Demonstration(**proof) if proof is not None else None)
            case ["refine", body, lot, amount, course, evidence, _]:
                self.refine(body, lot, F(amount), course=course, evidence=evidence)
            case ["offer", key, course, companions]:
                self.offer(key, course, companions=companions)
            case ["test", key, conditions, circumstances, reason, face, changed, settled, basis, _, _]:
                if settled is None and face is None:
                    raise ValueError("the test requires the original die face")
                self.test(key, conditions=conditions, circumstances=circumstances, reason=reason,
                          face=face, changed=changed, settled=settled, basis=basis)
            case _:
                raise ValueError("unknown development event")
        from .background import _wire
        if _wire(self._c._journal[-1][1:]) != _wire(event):
            raise ValueError("the development record differs from the measured result")
