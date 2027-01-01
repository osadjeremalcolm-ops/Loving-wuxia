"""Settle an established stretch of fighting without simulating imaginary attacks."""

from dataclasses import dataclass, replace
from fractions import Fraction

from .combat_moves import Move
from .combat_resolution import _pace
from .endurance import Effort
from .geography import label
from .routes import minutes


@dataclass(frozen=True, slots=True)
class Stretch:
    encounter: str
    activity: str
    intensity: str
    requested: Fraction
    elapsed: Fraction
    effort: Effort
    stops: tuple[str, ...]


def _expires(c, fight, world, now, bodies):
    """All times are expressed on the battlefield's clock."""
    rates = c._rates()
    for key in c.arts.in_force(fight.site):
        w = c.arts.get(key)
        if w.closes is not None:
            yield now + (w.closes - c.now) * rates[world], "conduit " + key
        if w.until is not None:
            other = c.atlas.place(w.place).world
            yield now + (w.until - c.reading(other)) * rates[world] / rates[other], "working " + key
    for b in bodies:
        if ward := c.defences.active(fight.key, b):
            yield ward.until, b + " · " + ward.layer + " expires"
            if ward.function:
                end = c.progression.available_until(c.people.owner(b), ward.function)
                if end is not None:
                    yield now + (end - c.now) * rates[world], b + " · " + ward.function + " withdrawn"
        for dose in c.creation.servings(b, active=True):
            if dose.ends is not None:
                delay = (dose.ends - c.reading(dose.world)) * rates[world] / rates[dose.world]
                yield now + delay, b + " · " + dose.work + " expires"
        if b in c.energy._last:
            clock, at = c.energy._last[b]
            if at > c.reading(clock):
                yield now + (at - c.reading(clock)) * rates[world] / rates[clock], b + " · next release"
    for (b, art), (_, clock, at, *_) in c.energy._gathered.items():
        if b in bodies and c.energy._credit(b, art):
            yield now + (at - c.reading(clock)) * rates[world] / rates[clock], b + " · " + art + " dissipates"


def _costs(c, fight, bodies, intensity):
    for b in bodies:
        p = fight.positions[b]
        if p.bound_by or fight.owners[b] != c.people.owner(b):
            raise ValueError("resolve the binding or changed identity first")
        c.harvest._present(b, fight.site)
        profile = c.methods.profile(b)
        if profile.rank > 16 and not fight.authority:
            raise ValueError("establish the law or route sustaining the encounter")
        move = Move("Sustain the exchange", action="guard", intensity=intensity)
        pace = _pace(p.entrant, profile, move, embodied=True)
        if intensity == "prolonged":
            c.endurance.require(b, "exertion")
        yield pace
        if c.energy.tracked(b) and profile.rank >= 2:
            active = c.energy.battle(fight, b, move)
            if active is None:
                active = c.energy.exertion(b, "intense")
                if intensity == "prolonged":
                    active = replace(active, draw=active.draw / 10)
            yield active


def _reviews(c, paces, now, review_at):
    """First crossing of each requested fraction of a measured reserve, on local time."""
    remaining = {(p.body, p.pool): p for p in paces}
    for body, pool, percent in review_at:
        p = remaining.pop((label(body), label(pool)), None)
        if p is None or type(percent) is not int or not 0 < percent < 100:
            raise ValueError("choose each participating store once and an integer percentage from 1 to 99")
        store = c.reserves.get(body, pool)
        available = store.amount - store.capacity * percent / 100
        if available <= 0:
            raise ValueError(f"{body} already reached the {pool} review point")
        if pool == "qi" and c.renewal_flow.connected(body):
            seconds = c.renewal_flow.status(body).exhaustion(available, p.draw / (60 * p.per))
            if seconds is None:
                continue
            delay = seconds / 60
        elif p.draw > p.restore:
            delay = available * p.per / (p.draw - p.restore)
        else:
            continue
        yield now + delay, f"{body} · {pool} at {percent}%"


def sustain(c, key, encounter, duration, intensity, activity, review_at):
    """One campaign interval for every engaged body. Active preparations expire normally."""
    key, encounter, activity = map(label, (key, encounter, activity))
    duration = minutes(duration, "local minutes of fighting", positive=True)
    fight = c.combat._live(encounter)
    if not fight.enduring or c.turns.current() or c.intervals.current() or c.intervals.due():
        raise ValueError("use a current encounter between turns and settle open questions first")
    if fight.history and fight.history[-1].exposed:
        raise ValueError("resolve the previous exposure first")
    bodies = tuple(b for b, p in fight.positions.items() if p.status == "engaged")
    if len(bodies) < 2:
        raise ValueError("at least two participants must still be engaged")
    world = c.atlas.place(fight.site).world
    now = c.reading(world)
    ends = tuple(_expires(c, fight, world, now, bodies))
    paces, extra = c.sustained.stretch(fight, _costs(c, fight, bodies, intensity), now)
    ends = tuple(dict.fromkeys((*ends, *extra, *_reviews(c, paces, now, review_at))))
    cap = min((now + duration, *(t for t, _ in ends if t > now)))
    first = len(c._journal)
    c.intervals.begin(key, bodies[0], now + duration, activity=activity,
                      limits="Hold the established contest without deciding a new move.",
                      interrupt_for="A decision, lost support or exhausted reserve")
    effort = c.combat_balance.exert(key, *paces, reason=activity, until=cap)
    point = effort.boundary
    stops = (*point.due, *(reason for end, reason in ends if end == point.local),
             *(b + " · " + pool + " exhausted" for b, pool in effort.depleted))
    if not point.due:
        c.intervals.end("Reassess the contest" if stops else "Agreed interval completed")
    result = Stretch(encounter, activity, intensity, duration, point.local - now, effort, stops)
    c.combat._stretches[key] = result
    c.combat._fights[encounter] = replace(fight, revision=fight.revision + 1)
    event = ["enduring_fight", "sustain", key, encounter, str(duration),
             intensity, activity, str(result.elapsed), list(stops)]
    if review_at:
        event[:2] = ["combat_review", "review", review_at]
    c._journal[first:] = [event]
    return result
