"""Single sittings that convert a body's finite raw intake into spendable qi."""

from dataclasses import dataclass
from fractions import Fraction
from math import ceil

from .geography import label
from .method_support import assess_method
from .pathcraft import STAGES
from .reserves import ReserveChange
from .routes import minutes as duration
from .routines import Routine


@dataclass(frozen=True, slots=True)
class Refinement:
    method: str
    chapter: int
    amount: Fraction
    yielded: Fraction
    minutes: int
    raw_per_second: Fraction
    conversion: Fraction
    notes: tuple[str, ...]


def _check_window(c, body, minutes, since):
    world = c.atlas.place(c.atlas.position(body)).world
    if c.reading(world) - c.history.reading_at(world, since) < minutes:
        raise ValueError("allow a full uninterrupted sitting under the current conditions")


def check_work(c, body, course, minutes):
    """Check the just-completed local window and the mind's shared active time budget."""
    minutes = duration(minutes, "active minutes", positive=True)
    body, course = label(body), label(course)
    who, work = c.people.owner(body), c.training.get(course)
    if c.turns.current() or c.intervals.current() or c.intervals.due():
        raise ValueError("finish the pending decision before settling practice")
    if work.person != who or work.blockers:
        raise ValueError("choose the practitioner's own unblocked course")
    if c.training.available(course) < minutes:
        raise ValueError("insufficient unallocated active minutes")
    site = c.atlas.position(body)
    c.harvest._present(body, site)
    world = c.atlas.place(site).world
    now = c.reading(world)
    since = max(work._start()[0], c.people.active_since(who, body=body),
                c.people.body_history(body)[-1].when, c.progression.get(who).when,
                c.atlas.arrived(body), c.pathcraft._switched_at.get(body, 0),
                *(o.resolved for o in work.obstacles),
                *(s.when for s in work.setbacks))
    _check_window(c, body, minutes, since)
    if any(book.busy(who, world, now - minutes, now)
           for book in (c.calendar, c.rosters, c.districts, c.forces)):
        raise ValueError("the sitting overlaps a duty or another activity")


def _available_since(c, body, lot, key, chapter):
    """The same input and same absorption window cannot support two recovery services."""
    if c.renewal_flow.connected(body):
        raise ValueError("disconnect continuous recovery before a separate sitting")
    for k, t in c.integrity._care.items():
        if t.patient == body and t.lot and c.arts.active(k):
            if t.lot == lot or c.integrity._refills[c.arts.get(k).ability].pool == "qi":
                raise ValueError("complete the existing treatment before refining")
    return max(c.reserves.received(body, lot), c.renewal_flow.last_disconnect(body),
               route_since(c, body, key, chapter, ("refine", "circulate", "absorb")))


def route_since(c, body, key, chapter, uses):
    """Start of continuous support for this particular method and exercise."""
    who = c.people.owner(body)
    d = c.pathcraft.get(key)
    page = d.chapter(chapter)
    uses = {*uses, d.key, d.route, *page.requires, *page.techniques}
    uses.update(c.arts.ability(k).action for k in page.techniques)
    if d.path:
        uses.add(d.path)
    since = max(c.endurance.usable_since(body, *sorted(uses)), c.atlas.arrived(body),
                c.pathcraft._switched_at.get(body, 0),
                c.pathcraft._updated_at.get((who, key, chapter), 0),
                *(c.progression.available_since(who, k) for k in page.requires))
    for art in page.techniques:
        changes = c.arts.history(who, art)
        if (not changes or not changes[-1].available or c.dao.missing(body, art)
                or c.pathcraft._missing(body, art)):
            raise ValueError("restore the chapter's supporting technique")
        since = max(since, changes[-1].when)
    for effect in c.progression._influences.values():
        if effect.kind == "seal" and effect.person == who and uses.intersection(effect.functions):
            if c.progression._live(effect):
                raise ValueError("the method route is sealed")
            end = effect.ended if effect.ended is not None else c.progression._until(effect)
            if end is not None:
                since = max(since, end)
    return since


def quote(c, body, lot, amount) -> Refinement:
    """A preview reserves no material or time. Use the actual physical rate only once."""
    body, lot = label(body), label(lot)
    amount = duration(amount, "raw qi", positive=True)
    if not c.energy.tracked(body) or c.energy._rank(body) < 2:
        raise ValueError("establish qi circulation before refining")
    support = assess_method(c, body)
    if support is None:
        raise ValueError("activate a compatible primary method")
    pool = c.reserves.get(body, "qi")
    if pool.innate or c.reserves.remaining(body, lot) < amount:
        raise ValueError("use available raw input and a non-innate qi reserve")
    _available_since(c, body, lot, support.key, support.chapter)
    profile = c.energy.profile(body)
    rate = min(profile.absorption_per_second, profile.circulation)
    if rate <= 0:
        raise ValueError("restore absorption and circulation before refining")
    # One part lost for three useful parts at ordinary proficiency. Better instruction
    # reduces loss, but never creates energy or bypasses the practitioner's purity.
    useful = 3 * support.efficiency
    conversion = profile.purity * useful / (1 + useful)
    yielded = amount * conversion
    if yielded > pool.capacity - pool.amount:
        raise ValueError("reduce the batch to fit the remaining qi capacity")
    return Refinement(support.key, support.chapter, amount, yielded, ceil(amount / (60 * rate)),
                      rate, conversion, (f"Raw intake · {c.reserves.source(body, lot).source}",
                                         f"Refining loss · {amount - yielded} qi"))


def refine(c, body, lot, amount, *, course, evidence) -> ReserveChange:
    """Settle one continuous bout after normal play has supplied the time."""
    body, lot, course, evidence = map(label, (body, lot, course, evidence))
    plan = quote(c, body, lot, amount)
    d = c.pathcraft.get(plan.method)
    work = c.training.get(course)
    if work.goal != f"{d.key} · {d.name} · {plan.chapter}" or work.steps != STAGES:
        raise ValueError("use the practice course for this method and active chapter")
    check_work(c, body, course, plan.minutes)
    _check_window(c, body, plan.minutes, _available_since(c, body, lot, d.key, plan.chapter))
    site = c.atlas.position(body)
    world = c.atlas.place(site).world
    title = f"Refine qi · {d.name} · {plan.chapter}"
    sitting = Routine(world, title, c.reading(world) - plan.minutes, plan.minutes,
                      place=site, participants=(work.person,))
    c.calendar.add(f"refine/{body}/{course}/{len(work.history)}", sitting)
    c.training.record(course, title, spent=plan.minutes, conditions=evidence)
    return c.reserves.refine(body, lot, "qi", plan.amount, method=title, yielded=plan.yielded)
