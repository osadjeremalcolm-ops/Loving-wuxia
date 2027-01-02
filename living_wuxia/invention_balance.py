"""Private comparison of a design's promises before mastery, personal fit or a roll."""

from collections.abc import Mapping
from dataclasses import dataclass

from .grades import finish_factors
from .reach import reach


@dataclass(frozen=True, slots=True)
class DesignBalance:
    cost: int
    budget: int
    credit: int
    unit: str
    excess: int
    notes: tuple[str, ...]


def _budget(grade, loss):
    from .pathcraft import specialisation

    base = specialisation(grade)
    # Half the percentage sacrificed, capped at a quarter of the grade allowance.
    credit = base * min(loss, 50) // 200
    return base + credit, credit


def suggest_modifiers(grade, weights, *, drawbacks=None):
    """Divide a single grade allowance. Drawbacks are signed percentage changes."""
    from .pathcraft import _FIELDS

    drawbacks = {} if drawbacks is None else drawbacks
    if (not isinstance(weights, Mapping) or not isinstance(drawbacks, Mapping)
            or not weights or (set(weights) | set(drawbacks)) - _FIELDS
            or set(weights) & set(drawbacks)
            or any(type(v) is not int or v < 1 for v in weights.values())
            or any(type(v) is not int or not -99 <= v < 0 for v in drawbacks.values())):
        raise ValueError("use positive integer weights and separate negative percentages")
    budget, _ = _budget(grade, -sum(drawbacks.values()))
    if len(weights) > budget:
        raise ValueError("the grade cannot give every requested property a whole percent")
    # Largest remainders, with stable ties. Redistribute any share outside the
    # method owner's 1..1500 range before rounding the remaining proportions.
    left = min(budget, len(weights) * 1500)
    terms = dict(drawbacks)
    pending = set(weights)
    while pending:
        total = sum(weights[k] for k in pending)
        shares = {k: divmod(left * weights[k], total) for k in pending}
        fixed = {k: 1500 for k, (n, _) in shares.items() if n >= 1500}
        if not fixed:
            fixed = {k: 1 for k, (n, _) in shares.items() if not n}
        if fixed:
            terms.update(fixed)
            left -= sum(fixed.values())
            pending.difference_update(fixed)
            continue
        extra = left - sum(n for n, _ in shares.values())
        for i, k in enumerate(sorted(pending, key=lambda k: (-shares[k][1], k))):
            terms[k] = shares[k][0] + int(i < extra)
        break
    return dict(sorted(terms.items()))


def _ward_cost(ward, quality):
    # Pathcraft already applied finish to efficiency during registration.
    reference = round(100 * finish_factors(quality)[0])
    efficiency = max(0, (ward.efficiency * 100 + reference // 2) // reference - 100)
    return ((ward.limit * ward.percent + 199) // 200
            + len(ward.kinds) - 1 + len(ward.affinity)
            + (efficiency + 24) // 25 + (ward.conversion + 24) // 25
            + int(ward.mode == "deflect") + int(ward.reach_m > 0))


def _technique(c, d, notes, rank):
    """Review the declared application. Live costs still belong to energy and protection."""
    ward = c.protection._definitions.get(d.key)
    if ward:
        notes.append(f"Intercept up to {ward.limit} across {len(ward.kinds)} damage kinds")
        cost = _ward_cost(ward, d.quality)
        distance, area = ward.reach_m, 0
    else:
        ability, m = c.arts.ability(d.key), c.methods.get(d.key)
        release = c.expressions._rules.get(d.key)
        rule = release[0] if release else None
        distance, area = m.reach, 0 if rule and rule.shape == "focus" else m.area
        cost = max(0, m.force) + max(0, m.guard) + max(0, len(m.actions) - 1)
        cost += len(ability.establishes) + int(ability.area) + len(m.counters)
        if rule:
            cost += int(bool(rule.working)) + (rule.gain if rule.produces else 0)
        energy = c.energy._arts.get(d.key)
        if energy and energy[0] == "domain":
            cost += 3
            notes.append(f"Domain Formation · prepay {energy[4]} seconds of upkeep")
        if d.key in c.methods._methods:
            notes.append(f"Force {m.force:+d} · guard {m.guard:+d} · reach {distance} m")
        else:
            notes.append("Verify the stated effect and its limits in a practical trial")
    if app := c.dao.application(d.key):
        cost += app.strike + app.guard + app.repair + int(app.scar)
    # Fixed releases retain the reach of their qi rank. Later realms with
    # contextual authority need evidence of the connection.
    if rank is None:
        attained = c.progression._history.get(d.creator)
        rank = attained[-1].rank if attained else 0
    rank = c.energy.grade(d.key, rank)
    if rank and (distance or area):
        band = reach(rank)
        if distance and not band.attack_m:
            notes.append(band.guidance)
        elif distance and distance > (band.attack_m[1] or band.impact_m[1]):
            notes.append(band.guidance)
            cost += 2
        if area > band.impact_m[1]:
            notes.append(f"Area exceeds the realm's broad release of {band.impact_m[1]} m")
            cost += 2
    return max(1, cost)


def assess_design(c, d, *, rank=None):
    """Use the creator's realm unless rehearsing at a pupil's present attainment."""
    if rank is not None and (type(rank) is not int or not 0 <= rank <= 30):
        raise ValueError("use an established cultivation rank")
    if c.pathcraft.get(d.key) != d:
        raise ValueError("use the registered design and its own terms")
    notes = []
    if d.chapters:
        budget, credit = _budget(d.grade, sum(-v for _, v in d.modifiers if v < 0))
        cost = sum(v for _, v in d.modifiers if v > 0)
        unit = "percentage points"
        if credit:
            notes.append(f"Drawbacks justify {credit} extra percentage points")
        if dict(d.modifiers).get("purity", 0) > 0:
            notes.append("Purity stops at 100% even with unused potential")
    else:
        # The combat owner measures individual bonuses on a small (-6 to +6)
        # scale. A high grade can afford several functions, never a realm multiplier.
        cost = _technique(c, d, notes, rank)
        budget, credit, unit = 2 + (d.grade - 1) // 6, 0, "points"
    notes.append(f"Proposed effects use {cost} of {budget} {unit}")
    extra = max(0, cost - budget)
    if extra:
        notes.append(f"Reduce combined effects by {extra} {unit} or justify the excess")
    excess = min(12, (10 * extra + budget - 1) // budget)
    return DesignBalance(cost, budget, credit, unit, excess, tuple(notes))
