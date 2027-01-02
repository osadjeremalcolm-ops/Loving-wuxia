"""One assessed exercise in an existing course. The crossing is a different question."""

from dataclasses import asdict, dataclass

from .background_careers import _course
from .cohorts import TALENT
from .endurance import Pace
from .geography import _fields, label
from .training import _distinct
from .roots import ROOT_GRADES
from .routines import Routine
from .rulings import Factor, _normal, odds
from .turn_checks import Attempt
from .turn_tasks import Practice, _attendance, _same


# Minutes, stamina, qi, preparation. Each approach ends in the same unaided test.
_METHODS = {"measured": (30, 2, 0, 2), "brisk": (15, 3, 0, 0), "pulse": (20, 1, 1, 3)}
_OPENING = {
    "settle": ("Steady the load before the first movement.",
               "The weight settles without a second adjustment.",
               "Find the point where the load stops tugging to one side."),
    "shift": ("Change direction without losing the return.",
              "You turn cleanly and the return keeps its rhythm.",
              "Let the weight arrive before beginning the turn."),
    "recover": ("Break the rhythm and recover without another cue.",
                "You miss a beat on purpose. The next one falls into place.",
                "Leave a space for the return instead of chasing the lost beat."),
}
_GATHER = "gather and retain qi"
_GRADES = tuple(grade for grade, _ in TALENT.shares)


@dataclass(frozen=True, slots=True)
class Exercise:
    """One public, feasible test selected by the keeper. Never use for routine practice."""

    course: str
    task: str
    site: str
    mode: str
    focus: str
    difficulty: int

    def __post_init__(self):
        if not isinstance(self.mode, str) or self.mode not in _METHODS:
            raise ValueError("choose measured, brisk or pulse practice")
        _fields(self, required=("course", "task", "site", "mode", "focus"))
        if self.focus not in ("cultivation", "comprehension", "dao"):
            raise ValueError("choose a relevant cultivation discipline")
        if type(self.difficulty) is not int or not 12 <= self.difficulty <= 17:
            raise ValueError("use a practice difficulty of 12–17 or frame a different test")

    @property
    def minutes(self):
        return _METHODS[self.mode][0]

    @property
    def uses(self):
        return ("qi", _GATHER) if self.mode == "pulse" else ()

    def paces(self, body):
        duration, stamina, qi, _ = _METHODS[self.mode]
        # Split the load over cycles so a brisk session is possible on a small outlet.
        draws = (("stamina", stamina), ("qi", qi))
        return tuple(Pace(body, name, duration // amount, draw=1,
                          uses=("practice", *self.uses)) for name, amount in draws if amount)

    def _words(self):
        if self.course == "foundation" and self.task in _OPENING:
            return _OPENING[self.task]
        return (f"Test {self.task}.", f"{self.task} holds through the change.",
                f"Isolate the first uneven return during {self.task}.")

    @property
    def description(self):
        _, stamina, qi, _ = _METHODS[self.mode]
        cost = f"{stamina} stamina" + (" and 1 qi" if qi else "")
        return f"{self._words()[0]} {self.mode.capitalize()} practice · {self.minutes} min · {cost}."

    @property
    def goal(self):
        return f"Demonstrate {self.task} in {self.course}"

    def bind(self, c, body):
        work = _course(c, body, self.course)
        owner = work.person
        if not work.remaining or self.task != work.remaining[0]:
            raise ValueError("select the next unfinished exercise")
        if c.progression.pending(owner):
            raise ValueError("resolve the outstanding crossing first")
        if not work.target and (self.course != "foundation" or c.progression.get(owner).rank):
            raise ValueError("choose a course for the next realm")
        return (body, owner, len(work.history), len(c.progression.history(owner)),
                len(c.people.body_history(body)), len(c.roots.history(body)),
                len(c.roots.appraisals(owner, self.focus)))

    def _practice(self):
        return Practice(self.course, self.task, self.minutes, self.description, site=self.site,
                        completed=(self.task,), uses=self.uses)

    def validate(self, c, body, binding, *, start):
        _same(self.bind(c, body), binding)
        self._practice().validate(c, body, (body, binding[1], self.course), start=start)
        world = c.atlas.place(self.site).world
        if self.uses:
            who = binding[1]
            if (_GATHER not in c.progression.get(who).functions
                    or _GATHER not in c.progression.available(who)
                    or c.history.reading_at(world, c.progression.available_since(who, _GATHER)) > start):
                raise ValueError("pulse practice needs your own unsealed qi cycle")
        remaining = start + self.minutes - c.reading(world)
        for pace in self.paces(body):
            pool, _ = c.endurance._supply(pace)
            if pool.amount < remaining * pace.draw / pace.per:
                raise ValueError(f"insufficient {pace.pool} for this exercise")

    def check(self, c, body, binding):
        self.validate(c, body, binding, start=c.reading(c.atlas.place(self.site).world))
        test = self.comparison(c, body)
        if (test.follows is not None and test.follows not in c.rulings._results
                and test.follows not in c.rulings._withdrawn):
            raise ValueError("settle the previous test before paying for another")
        return self.minutes

    def _terms(self, c, body, *, at_end):
        who = c.people.owner(body)
        _, draw, _, prep = _METHODS[self.mode]
        yield Factor("preparation", prep, f"{self.mode.capitalize()} rehearsal before the test.")
        stamina = c.reserves.get(body, "stamina")
        if (stamina.amount - (0 if at_end else draw)) * 4 <= stamina.capacity:
            yield Factor("circumstances", -2, "No more than a quarter of stamina left at the test.")
        appraisals = c.roots.appraisals(who, self.focus)
        aptitude = appraisals[-1].potential.aptitude if appraisals else None
        if aptitude in _GRADES:
            index = _GRADES.index(aptitude)
            bonus = sum(index >= level for level in (1, 3, 5))
            yield Factor("attribute", bonus, f"{self.focus.capitalize()} aptitude · {aptitude}.")
        # A change of footing alone has no spiritual intake to improve.
        if self.focus == "cultivation" and c.progression.get(who).rank and c.roots.history(body):
            grade = c.roots.root(body).grade
            index = ROOT_GRADES.index(grade)
            yield Factor("technique", int(index >= 2) + int(index >= 5),
                         f"{grade} root response during circulation.")
        gains = c.training.get(self.course).retained
        if self._correction(True) in gains:
            yield Factor("experience", 2, "You have isolated where the return fails.")
        elif self._correction(False) in gains:
            yield Factor("experience", 1, "You have met this loss of balance before.")

    def _correction(self, held):
        return self.task + (" · " + self._words()[2] if held else " · First loss of rhythm observed.")

    def comparison(self, c, body, *, at_end=False):
        """Keep the factors, difficulty and retry evidence out of player narration."""
        owner = c.people.owner(body)
        last = c.rulings._last.get((owner, _normal(self.goal)))
        _, success, cue = self._words()
        terms = tuple(self._terms(c, body, at_end=at_end))
        return Attempt(self.goal, success, site=self.site,
                       scale=c.training.get(self.course).goal,
                       stake="Demonstrate one exercise under a changed rhythm.",
                       danger="Lose the rhythm after spending the effort.",
                       partial="It holds for the first movement, then slips. " + cue,
                       failure="The return breaks down. Try the opening movement in isolation.",
                       difficulty=self.difficulty, obstacle="Sustain the change without a cue.",
                       terms=terms, follows=last,
                       changed=self.description + " A fresh rehearsal before testing." if last else None)

    def finish(self, c, body, event, binding, *, start, face=None):
        self.validate(c, body, binding, start=start)
        world = c.atlas.place(self.site).world
        key = c.turns.current()
        if (not key or c.turns.event(key) != event or c.turns._span != event
                or c.turns.pending(key)[0].action != self or c.turns.get(key).body != body):
            raise ValueError("complete the exercise through its paid turn")
        if (start + self.minutes != c.reading(world)
                or c.training.available(self.course) < self.minutes):
            raise ValueError("complete the work before testing it")
        visit = _attendance(c, event, Routine(world, self.description, start, self.minutes,
                                              place=self.site, participants=(binding[1],)))
        test = self.comparison(c, body, at_end=True)
        words, outcome, used = test.finish(c, body, event, test.bind(c, body), face=face)
        held = outcome == "success"
        c.training.record(self.course, self.task, spent=self.minutes, conditions=self.description,
                          completed=(self.task,) if held else (),
                          retained=() if held else (self._correction(outcome == "partial"),))
        c.calendar.add(*visit)
        c.cultivation._worked(self.course, body, self.site, held)
        c.cultivation._session_credit(body, self.course, held=held)
        work = c.training.get(self.course)
        if held:
            words += f" Demonstrated {len(work.completed)} of {len(work.steps)} exercises."
            if not work.remaining:
                words += " The exercise is complete. What holds away from the drill remains to be seen."
        return words, outcome, used

    def record(self):
        return asdict(self)

    @classmethod
    def read(cls, record):
        return cls(**record)


@dataclass(frozen=True, slots=True)
class Preparation:
    """Readiness for a particular directed examination, never a chance of ascent."""

    target: str
    achievement: str
    remaining: tuple[str, ...]
    blockers: tuple[str, ...]
    unmet: tuple[str, ...]
    unsupported: tuple[str, ...]
    pending: tuple[str, ...]

    @property
    def ready(self):
        return not (self.remaining or self.blockers or self.unmet or self.unsupported or self.pending)


class PracticeBalance:
    def __init__(self, session):
        self._session = session
        self._exams = {}

    def step(self, body, course="foundation", *, mode="measured", focus=None, difficulty=None,
             face=None):
        """Frame one uncertain exercise. The keeper controls custom courses and the die."""
        from .turns import Clause, Step
        c = self._session
        work = _course(c, body, course)
        if not work.remaining:
            raise ValueError("no remaining named exercise on this course")
        task = work.remaining[0]
        if course == "foundation":
            if work.steps != tuple(_OPENING) or work.person not in c.lives._openings:
                raise ValueError("select a disclosed opening exercise")
            if focus is None:
                focus = "comprehension" if task == "shift" else "cultivation"
            if difficulty is None:
                difficulty = 12 + work.steps.index(task)
        if focus is None or difficulty is None:
            raise ValueError("set the discipline and obstacle for this particular exercise")
        action = Exercise(course, task, c.atlas.position(body), mode, focus, difficulty)
        action.check(c, body, action.bind(c, body))
        return Step(Clause("act", action.description), action, face=face, paces=action.paces(body))

    def preview(self, body, course="foundation", **options):
        """Exact keeper-only odds for the exercise assuming conditions hold."""
        action = self.step(body, course, **options).action
        test = action.comparison(self._session, body)
        return odds(test.difficulty - sum(term.amount for term in test.terms))

    def briefing(self, body, course=None):
        """The player may see the terms of a drill. Keep its projected odds private."""
        c = self._session
        who = c.people.owner(body)
        lines = list(c.development.brief(body))
        if course is not None or "foundation" in c.training.courses(who):
            key = course or "foundation"
            work = _course(c, body, key)
            target = c.progression.get(who).next_realm
            if target and work.target == target.name:
                status = self.examine(key)
                if status.unmet:
                    lines.append("Standards still open · " + ", ".join(status.unmet))
                if status.ready:
                    lines.append("A directed examination can be proposed. " + status.achievement)
            if key == "foundation" and work.remaining:
                heading = True
                for mode in _METHODS:
                    try:
                        spread = self.preview(body, mode=mode)
                    except (KeyError, ValueError):
                        continue
                    if heading:
                        heading = False
                        lines.append("Exercise only · " + work.remaining[0] + " · out of 20 faces")
                    counts = spread.counts
                    lines.append(f"{mode.capitalize()} · {sum(counts[3:])} held · "
                                 f"{counts[2]} partial · {sum(counts[:2])} missed")
        return "\n".join(lines)

    def guide(self, body):
        c = self._session
        owner = c.people.owner(body)
        if owner not in c.lives._openings or "foundation" not in c.training.courses(owner):
            return
        work = c.training.get("foundation")
        if work.steps != tuple(_OPENING):
            return
        if not work.remaining:
            yield "Opening practice complete · seek a demonstration away from the drill."
            return
        for mode in _METHODS:
            try:
                step = self.step(body, mode=mode)
            except (KeyError, ValueError):
                continue
            yield f"practice --option {mode} · {step.clause.text}"

    def examine(self, course, *, requires=()):
        """Check all current standards for this course and any required lasting functions."""
        c = self._session
        course = label(course)
        work = c.training.get(course)
        state = c.progression.get(work.person)
        target = state.next_realm
        if not target or work.target != target.name:
            raise ValueError("choose a course aimed at the next realm")
        unmet = tuple(k for k, rows in c.standards._standards.items()
                      if rows[-1].course == course and not c.standards.report(k).met)
        usable = c.progression.available(work.person).intersection(state.functions)
        missing = tuple(k for k in _distinct(requires) if k not in usable)
        return Preparation(target.name, target.achievement, work.remaining, work.blockers,
                           unmet, missing, c.progression.pending(work.person))

    def offer(self, key, course, method, *, risk, requires=(), companions=()):
        """Open an optional directed test. The player still answers the proposal."""
        c = self._session
        key, course = label(key), label(course)
        requires, companions = _distinct(requires), _distinct(companions)
        if not self.examine(course, requires=requires).ready:
            raise ValueError("review the unfinished work, live conditions or pending attempt first")
        start = len(c._journal)
        trial = c.progression.offer(key, c.training.get(course).person, method, course=course,
                                    risk=risk, companions=companions)
        self._exams[key] = requires
        c._journal[start:] = [["examination", key, course, method, risk, requires, companions,
                               c._journal[start:]]]
        return trial

    def _deferred(self, key):
        """A refusal frees the pupil to practise again. A later answer can reopen the terms."""
        if key not in self._exams:
            return False
        c = self._session
        proposal = c.progression.attempt(key).proposal
        latest = {a.person: a.decision for a in c.social.answers(proposal)}
        return any(value in ("withdraw", "decline") for value in latest.values())

    def _confirm(self, key, body):
        if key not in self._exams:
            return
        c = self._session
        trial = c.progression.attempt(key)
        test = self.examine(trial.course, requires=self._exams[key])
        if test.remaining or test.blockers or test.unmet or test.unsupported:
            raise ValueError("the agreed examination no longer meets its conditions")
        # Older rulings established the person's functions alone. Preserve them on
        # replay, but check the executing vessel before a new success can spend qi.
        if self._exams[key] and not c.reserves._loading:
            c.endurance.require(body, *self._exams[key])

    def _replay(self, details):
        from .background import _wire
        key, course, method, risk, requires, companions, _ = details
        self.offer(key, course, method, risk=risk, requires=requires, companions=companions)
        if _wire(self._session._journal[-1][1:]) != _wire(details):
            raise ValueError("the examination differs from the agreement")
