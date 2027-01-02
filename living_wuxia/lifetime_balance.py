"""Keeper comparisons for VII.23–28 and S9.8–10. No advancement or mortality rolls."""

from dataclasses import dataclass
from fractions import Fraction
from typing import NamedTuple

from .cultivation_history import CultivationHistory, recorded_history
from .era_scale import YEAR
from .geography import label
from .lifetime_scale import AttainmentAges, LIFE_SCALES, LifeReport, LifeScale, assess_lifetime, life_report
from .progression import Attainment, Breakthrough
from .roots import Potential
from .routes import minutes
from .training import Undertaking


class ReviewDue(NamedTuple):
    practitioner: bool
    genius: bool
    prodigy: bool


@dataclass(frozen=True, slots=True)
class PaceComparison:
    """Cumulative years from here, projected ages, and review of today's prognosis."""

    rank: int
    returning: bool
    years: AttainmentAges | None
    ages: AttainmentAges | None
    reference_years: AttainmentAges | None
    review_due: ReviewDue | None


def _project(state, life, rate, first):
    if first is not None and state.rank:
        raise ValueError("only specify a first interval before Body Tempering")
    if state.rank:
        anchor = LIFE_SCALES[state.rank].attainment
    else:
        # S9.10 gives ages at first success, not how long these people actually trained.
        delay = (LIFE_SCALES[1].progression[0] if first is None else
                 minutes(first, "years until the first crossing"))
        anchor = tuple(age - delay for age in LIFE_SCALES[1].attainment)
    for stage in LIFE_SCALES[state.rank + 1:]:
        returning = stage.rank <= state.highest
        if stage.attainment is None:
            yield PaceComparison(stage.rank, returning, None, None, None, None)
            continue
        years = AttainmentAges(*(age - start for age, start in zip(stage.attainment, anchor)))
        ages = AttainmentAges(*(life.age + span for span in years))
        reference = AttainmentAges(*(span * rate for span in years))
        # The forecast already accounts for persistent losses and any process of decline.
        horizon = life.reference_remaining
        review = None if horizon is None else ReviewDue(*(t >= horizon for t in reference))
        yield PaceComparison(stage.rank, returning, years, ages, reference, review)


def _duration(years):
    whole, rest = divmod(years * YEAR, YEAR)
    days, remainder = divmod(rest, 1440)
    return " ".join(v for v in (
        f"{whole:,} y" if whole else "", f"{days} d" if days else "",
        f"{remainder} min" if remainder else "") if v) or "0 y"


def _work_span(scale):
    span = scale.progression
    if isinstance(span, str):
        return span
    if scale.rank == 1:
        return f"{span[0] * 365} days to {span[1]:,} years"
    return f"{span[0]:,} to {span[1]:,} years"


def _course(key, work, target):
    relation = work.target or "no assigned realm"
    if work.target and (not target or work.target != target.name):
        relation += " (outside the next crossing)"
    yield f"Course · {key} · {work.goal} · {relation}"
    yield f"Recorded work · {work.spent} active minutes"
    if work.steps:
        yield f"Demonstrated · {len(work.completed)} of {len(work.steps)} exercises"
    if work.remaining:
        yield "Still to demonstrate · " + ", ".join(work.remaining)
    if work.retained:
        yield "Retained · " + ", ".join(work.retained)
    for obstacle in work.obstacles:
        if obstacle.resolved is None:
            yield f"Obstacle · {obstacle.name} · {obstacle.cause}"
    if work.setbacks:
        loss = work.setbacks[-1]
        yield f"Last setback · {loss.cause} · " + ", ".join((*loss.steps, *loss.gains))


@dataclass(frozen=True, slots=True)
class CareerReview:
    body: str
    state: Attainment
    reversals: tuple[Attainment, ...]
    courses: tuple[tuple[str, Undertaking], ...]
    attempts: tuple[Breakthrough, ...]
    pending: tuple[str, ...]
    aptitude: Potential | None
    life: LifeReport | None
    reference_per_year: Fraction
    path: tuple[PaceComparison, ...]
    background: CultivationHistory | None = None

    @property
    def target(self) -> LifeScale | None:
        if self.state.next_realm:
            return LIFE_SCALES[self.state.rank + 1]
        return None

    def _clocks(self):
        life = self.life
        if life is None:
            yield "Body age unrecorded. No personal age projection."
            return
        yield f"Body age · {_duration(life.age)} · 365-day years"
        if self.state.rank:
            ages = LIFE_SCALES[self.state.rank].attainment
            yield (f"Examples at the current crossing · practitioner {ages.practitioner:,} · "
                   f"genius {ages.genius:,} · prodigy {ages.prodigy:,} years")
        yield (f"Mind since entry · {_duration(life.mind_years)} lived · "
               f"{_duration(life.active_years)} active")
        yield f"At this location · {_duration(self.reference_per_year)} of reference time per body year"
        low, high = life.scale.review_band
        start, end = life.review_in
        if isinstance(life.scale.lifespan, tuple):
            yield f"Human lifespan comparison · {low:,}–{high:,} years from birth"
        else:
            yield f"Continuity review · {low:,}–{high:,} years from birth · {life.scale.lifespan}"
        if not end:
            yield "Past the comparison. Establish what sustained this body or its successor."
        elif not start:
            yield f"Inside the review band · {_duration(end)} to the upper comparison"
        else:
            yield f"Time to the review band · {_duration(start)} of body time"
        if life.forecast is None:
            yield "No individual estimate of renewal."
        else:
            if life.reference_remaining is None:
                yield "Open estimate of renewal."
            else:
                remaining = life.reference_remaining / self.reference_per_year
                yield (f"Review horizon · {_duration(remaining)} of body time · "
                       f"{_duration(life.reference_remaining)} of reference time")
                if not remaining:
                    yield "Reassess now. The estimate cannot end a life."
            renewal = life.forecast.renewal
            if renewal.depends_on:
                yield "Continued renewal depends on · " + renewal.depends_on
            if renewal.decline:
                yield "Decline · " + renewal.decline
        if self.path and self.path[0].ages:
            if not self.state.rank:
                yield "Illustration only · 180 days to Body Tempering, then compare Meridian Opening."
            yield "If the intervals between past examples repeated from today"
            row = self.path[0 if self.state.rank else 1]
            if not self.state.rank and self.path[0].review_due and self.path[0].review_due[0]:
                yield "Review by the first crossing in this example."
            for i, name in enumerate(("Practitioner", "Genius", "Prodigy")):
                flag = " · review by then" if row.review_due and row.review_due[i] else ""
                yield (f"{name} · age {_duration(row.ages[i])} after {_duration(row.years[i])} "
                       f"({_duration(row.reference_years[i])} reference){flag}")

    def render(self):
        state = self.state
        name = state.current.name if state.current else "Before Body Tempering"
        lines = [f"Keeper · {self.body} · {name} · rank {state.rank} · highest {state.highest}",
                 "Basis · " + state.basis]
        if self.background:
            lines.append(self.background.render())
        if self.reversals:
            last = self.reversals[-1]
            lines.append(f"Last {last.change} · rank {last.rank} · {last.reason}")
        target = self.target
        if target:
            kind = "Return" if target.rank <= state.highest else "Next"
            lines.extend((f"{kind} · {target.name} · {target.obstacle}",
                          state.next_realm.question,
                          f"Illustrative work · {_work_span(target)}"))
        else:
            lines.append("Summit · no further rank. What survives when the founding hand withdraws?")
        lines.extend(self._clocks())
        if self.aptitude:
            lines.append(f"Cultivation aptitude · {self.aptitude.aptitude} · {self.aptitude.outlook}")
        for key, work in self.courses:
            lines.extend(_course(key, work, target))
        if self.attempts:
            last = self.attempts[-1]
            lines.append(f"Last of {len(self.attempts)} attempts · {last.outcome} · {last.changes}")
        if self.pending:
            lines.append("Awaiting a ruling · " + ", ".join(self.pending))
        lines.append("Judge the demonstrated change. Examples set no deadline or chance of success.")
        return "\n".join(lines)


class LifetimeBalance:
    def __init__(self, session):
        self._session = session

    def _context(self, body):
        c, body = self._session, label(body)
        try:
            who = c.people.owner(body)
        except KeyError:
            raise ValueError("choose a surviving body") from None
        if c.people.experience(who).state == "ended":
            raise ValueError("choose a surviving practitioner")
        try:
            state = c.progression.get(who)
        except KeyError:
            raise ValueError("establish this person's current attainment first") from None
        world = c.atlas.place(c.atlas.position(body)).world
        rate = c.reference_duration(world, YEAR) / YEAR
        try:
            c.longevity.exposure(body)
        except KeyError:
            life = None
        else:
            life = life_report(c, body)
        return who, state, life, rate

    def adopt(self, body, *, reason, point="middle", depends_on=None):
        """Turn a reviewed comparison into a personal forecast on the body's clock.

        Reassessment is deliberate at each crossing. A decline and its remaining
        time carry over. A paid rejuvenation still belongs to Longevity itself.
        """
        _, _, life, _ = self._context(body)
        if life is None:
            raise ValueError("register the body's lived age before assessing renewal")
        scale = life.scale
        if isinstance(scale.lifespan, tuple):
            low, high = scale.lifespan
            ages = {"low": low, "middle": Fraction(low + high, 2), "high": high}
            if point not in ages:
                raise ValueError("choose a low, middle or high lifespan comparison")
            total = ages[point]
        else:
            # The attained condition, not a charted anniversary, sustains this life.
            if point != "middle" or depends_on is None:
                raise ValueError("identify what the open-ended renewal depends on")
            depends_on = label(depends_on)
            total = None
        return assess_lifetime(self._session, body, total, reason=reason, depends_on=depends_on)

    def background(self, body):
        """Keeper only. Body age here belongs to the recorded opening, even after a transfer."""
        who, _, _, _ = self._context(body)
        return recorded_history(self._session, who)

    def project(self, body, *, first=None):
        """Compare future intervals at the current clock rate and renewal assessment.

        The first interval before Body Tempering defaults to the 180-day illustration
        in S9.9. Supply any nonnegative number of 365-day body years, including zero.
        Later gaps come from successive ages in each S9.10 column. Neither today's
        tenure nor course minutes establish how much of a future interval remains.
        """
        _, state, life, rate = self._context(body)
        if life is None:
            raise ValueError("register the body's lived age to compare future ages")
        return tuple(_project(state, life, rate, first))

    def review(self, body, course=None):
        """Keeper only. The next crossing stays distinct from untargeted or later work."""
        c, body = self._session, label(body)
        who, state, life, rate = self._context(body)
        keys = c.training.courses(who)
        attempts = c.progression.results(who)
        if course is not None:
            course = label(course)
            if course not in keys:
                raise ValueError("choose this practitioner's course")
            keys = (course,)
            attempts = tuple(r for r in attempts if r.attempt.course == course)
        work = tuple((key, c.training.get(key)) for key in keys)
        reversals = tuple(item for item in c.progression.history(who)
                          if item.change in ("regression", "relinquishment"))
        appraisals = c.roots.appraisals(who, "cultivation")
        aptitude = appraisals[-1].potential if appraisals else None
        path = tuple(_project(state, life, rate, None)) if life else ()
        return CareerReview(body, state, reversals, work, attempts, c.progression.pending(who),
                            aptitude, life, rate, path, recorded_history(c, who))
