"""Private comparison of two live methods. No mutation or random draws here."""

from dataclasses import dataclass, replace
from fractions import Fraction
from math import isqrt

from .armaments import ArmamentReadiness
from .combat_expression import Charge
from .combat_methods import CombatProfile, CombatUse, SPIRIT
from .combat_world import Support
from .combat_moves import CLOSE, MS, US, response
from .endurance import Pace
from .rulings import Factor, odds
from .tempo import tempo

PASSIVE = ("surrender", "yield", "hold")
MYSTIC = SPIRIT
HARD = ("attack", "bind", "disarm", "break", "interrupt")


def _clamp(n, lo, hi):
    return min(hi, max(lo, n))


def _distance(x, y):
    square = x * x + y * y
    return 1 + isqrt(square - 1) if square else 0


def separation(first, other):
    return _distance(first.at_mm - other.at_mm, first.altitude_mm - other.altitude_mm)


def _support(move, place, conditions):
    return dict(formation=move.formation, hunt=move.hunt, mount=move.mount,
                allies=move.allies, site=place, purpose=move.action, conditions=conditions)


def _zone(incoming):
    return incoming.zone if incoming.tactic in CLOSE + ("counter",) else "no incoming strike"


def _gear(fighter, move, incoming):
    return dict(weapon=move.weapon, pill=move.pill, armour=fighter.armour,
                zone=_zone(incoming), kind=incoming.kind)


@dataclass(frozen=True)
class Side:
    body: str
    profile: CombatProfile
    method: CombatUse
    equipment: ArmamentReadiness
    aid: Support
    conditions: tuple[str, ...]
    costs: tuple
    pace: Pace | None
    ready_us: Fraction
    armour: str
    kind: str
    charge: Charge | None = None
    qi_pace: Pace | None = None
    buffer: int = 0
    ward: int = 0
    extra_output: tuple = ()

    @property
    def reach(self):
        return max(self.method.reach, self.equipment.reach, self.aid.reach) * 1000

    @property
    def force(self):
        return max(0, self.base_force + self.method.force + self.equipment.force + self.aid.force)

    @property
    def base_force(self):
        return self.profile.spirit if self.kind in MYSTIC else self.profile.force

    def defence(self, kind):
        return max(0, self.profile.resistance(kind) + self.method.guard + self.aid.guard)

    def commit(self, c, key, site, target, move, incoming, contact, armour_contact, result, *, opponent=None):
        c.battlefields.commit(key, self.body, target, **_support(move, site, self.conditions),
                              result=result)
        if move.art:
            with c.expressions.committing(self.body, move.art, self.charge):
                c.methods.commit(key, self.body, move.action, art=move.art, conditions=self.conditions,
                                 target=target, result=result)
            if self.extra_output:
                c.reserves.spend(self.body, dict(self.extra_output), reason="Extra output · " + move.art)
            if self.charge and self.charge.costs:
                c.reserves.spend(self.body, dict(self.charge.costs), reason=move.intent)
        if move.weapon or move.pill or self.armour:
            loads = None
            if opponent and move.tactic != "touch" and incoming.tactic != "touch":
                # The weapon carries its own force into a collision. Only the
                # armour facing a landed strike takes the penetrating load.
                support = 2 * self.buffer
                edge = max(self.force, opponent.equipment.protection + opponent.base_force)
                loads = (max(0, edge - support),
                         max(0, opponent.force + opponent.equipment.penetration - support))
            c.armaments.commit(self.body, move.action, target=target, result=result,
                               weapon=move.weapon, pill=move.pill, armour=self.armour,
                               zone=_zone(incoming), kind=incoming.kind, contact=contact,
                               armour_contact=armour_contact, loads=loads)
        if self.costs:
            # Invocation already metered the art. Equipment, projection and extra
            # output share the same burst, including on a miss.
            other = dict(self.costs)
            if move.art and key in c.arts._works:
                for pool, paid in c.arts.get(key).costs:
                    other[pool] = max(0, other.get(pool, 0) - paid)
            c.protection._released(self.body, other)


def _pace(fighter, profile, move, *, embodied=False):
    if move.tactic in PASSIVE:
        return None
    if profile.stamina is None:
        if move.hunt:
            return None  # A hunting creature can have only its own method reserve.
        raise ValueError("establish the participant's stamina before fighting")
    if fighter.benchmark:
        minutes = fighter.benchmark
    elif profile.rank:
        bounds = getattr(tempo(profile.rank), move.intensity + "_minutes")
        if bounds:
            minutes = bounds[0]
        elif embodied:
            # Comparison for sustaining this one body on its own clock. Higher laws
            # and a person's actual demonstrated benchmark remain independent.
            from .energy_scale import energy_scale
            scale = energy_scale(profile.rank)
            if move.intensity == "prolonged" and profile.rank <= 13:
                minutes = (30, 60, 180)[profile.rank - 11] * 1440
            else:
                minutes = scale.capacity / scale.intense_per_second / 60
                if move.intensity == "prolonged":
                    minutes *= 10
        else:
            raise ValueError("establish a local endurance benchmark for this fighter")
    else:
        minutes = 3 if move.intensity == "intense" else 15
    if not profile.capacity:
        raise ValueError("no stamina capacity")
    rate = profile.capacity * Fraction(3 + move.commitment, 4) / minutes
    return Pace(fighter.body, "stamina", Fraction(1, 4), draw=rate / 4,
                uses=tuple(dict.fromkeys(("combat", move.action, *move.uses))))


def readable_move(c, fight, entrant, other, move, distance):
    if move.concealed or not entrant.alert or entrant.facing not in ("", other):
        return False
    return (distance <= fight.ground.visibility_mm
            or fight.advanced and c.expressions.perception(entrant.body, distance) == "detail")


def required_uses(move, hand):
    uses = ["combat", move.action, *move.uses]
    if move.commitment == 2 or move.intensity == "prolonged":
        uses.append("exertion")
    if move.weapon or (not move.art and not move.hunt and move.kind not in MYSTIC
                       and move.action in ("strike", "parry", "counter", "grapple", "punch")
                       and move.tactic in ("attack", "parry", "counter", "touch", "bind", "disarm")):
        uses.extend(("grip", hand + " grip"))
    if move.action == "kick" or move.advance_mm or move.tactic in ("evade", "withdraw", "retreat"):
        uses.extend(("step", "balance"))
    if move.art:
        uses.extend(("invoke", "concentration", move.art))
    return tuple(dict.fromkeys(uses))


def prepare(c, fight, pos, target, move, incoming, start, *, responding=False):
    f = pos.entrant
    body = f.body
    c.harvest._present(body, fight.site)
    if pos.status != "engaged" or c.people.owner(body) != fight.owners[body]:
        raise ValueError("reassess this combatant's presence and identity")
    if move.weapon and move.weapon in pos.lost:
        raise ValueError("recover the disarmed weapon first")
    if pos.bound_by and move.tactic not in ("hold", "yield", "surrender", "escape"):
        raise ValueError("escape the binding before acting freely")
    if move.tactic not in PASSIVE:
        c.regeneration.check_use(fight, body, required_uses(move, f.hand))
    profile = c.methods.profile(body, legacy=not fight.cultivated)
    if fight.enduring and move.tactic not in PASSIVE:
        profile = c.last_resort.enhance(fight, body, profile)
    qi_pace = c.energy.battle(fight, body, move) if move.tactic not in PASSIVE else None
    buffer = 0
    if qi_pace:
        c.endurance._supply(qi_pace)
        if "reinforcement" in qi_pace.uses:
            profile = replace(profile, force=profile.force + 1, guard=profile.guard + 2)
            # A passive art replaces the stance's repeated impact buffer. The
            # strength and guard from physically reinforcing the body remain.
            if fight.enduring and not (fight.attrition and c.protection.replaces(body, incoming.kind)):
                buffer = min(5, 1 + profile.rank // 5)
        if "movement" in qi_pace.uses:
            profile = replace(profile, speed=profile.speed * Fraction(3, 2))
    if fight.advanced and move.tactic not in PASSIVE and move.kind in ("dao", "causal", "spatial"):
        c.endurance.require(body, "authority")
    if profile.rank > 16 and not fight.authority:
        raise ValueError("identify what law or connection makes this encounter possible")
    if (move.kind in MYSTIC or move.kind in ("poison", "elemental")) and (
            move.tactic in ("attack", "counter") and not (
                move.art or move.weapon or move.hunt or move.formation or move.evidence)):
        raise ValueError("identify a source capable of delivering this effect")
    if any(v.startswith("against/") for v in (*move.conditions, *fight.ground.conditions)):
        raise ValueError("counters require a readable opposing method")
    distance = separation(f, fight.positions[target].entrant)
    readable = readable_move(c, fight, f, target, incoming, distance)
    against = ("against/" + incoming.kind,) if readable else ()
    if incoming.art and readable:
        against += ("against/" + incoming.art,)
    conditions = tuple(dict.fromkeys((*fight.ground.conditions, *move.conditions, *against)))
    method = (CombatUse(guard=c.dao.profile(body, None).guard) if move.tactic == "hold" else
              c.methods.ready(body, move.action, art=move.art, conditions=conditions))
    if method.kind and method.kind != move.kind:
        raise ValueError("use the registered effect of the technique")
    if move.tactic in CLOSE + ("counter",) and move.kind in ("dao", "causal", "spatial"):
        if not fight.authority:
            raise ValueError("name the law or connection carrying the attack")
    gear = c.armaments.ready(body, move.action, **_gear(f, move, incoming))
    if gear.scar_path:
        if method.scar_path and method.scar_path != gear.scar_path:
            raise ValueError("choose one foreign intent for this wound")
        method = replace(method, scar_path=gear.scar_path)
    aid = c.battlefields.support(body, target, **_support(move, fight.site, conditions))
    charge = None
    if fight.advanced and move.art:
        method, charge = c.expressions.prepare(fight, body, move.art, profile, method)
    extra_output = ()
    if fight.attrition and move.art:
        method, gear, extra_output = c.sustained.release(fight, body, move.art, method, gear, conditions)
    costs = {}
    extra = charge.costs if charge else ()
    for pool, cost in (*gear.costs, *method.costs, *aid.costs, *extra, *extra_output):
        costs[pool] = costs.get(pool, 0) + cost
    c.reserves.check(body, costs)
    pace = _pace(f, profile, move, embodied=fight.enduring)
    if pace:
        c.endurance._supply(pace)
    delay = max(Fraction(), (pos.ready_at - start) * US)
    if move.tactic not in PASSIVE:
        delay += (gear.delay + method.activation) * 1000
        delay += Fraction(1000 * move.advance_mm, profile.speed)
        delay += profile.reaction_us * (1 if responding else 2)
    return Side(body, profile, method, gear, aid, conditions, tuple(sorted(costs.items())),
                pace, delay, f.armour, move.kind, charge, qi_pace, buffer,
                c.defences._available(fight, body, incoming.kind) if fight.enduring else 0,
                extra_output)


@dataclass(frozen=True)
class Forecast:
    world: str
    attack: Side
    defence: Side
    duration: Fraction
    distance_mm: int
    gap_mm: int
    lead_us: Fraction
    terms: tuple
    resistance: tuple
    certain: bool | None
    reason: str
    counter: bool
    exposed: tuple[str, ...]
    structure: int = 0
    counter_exposed: tuple[str, ...] = ()
    maintained: tuple = ()

    @property
    def threshold(self):
        return 11 + sum(f.amount for f in self.resistance) - sum(f.amount for f in self.terms)

    @property
    def chances(self):
        return odds(self.threshold) if self.certain is None else None

    @property
    def paces(self):
        return tuple(p for s in (self.attack, self.defence) for p in (s.pace, s.qi_pace) if p) + self.maintained

    def render(self):
        lines = [f"Distance {self.distance_mm} → {self.gap_mm} mm · time {self.duration} min",
                 f"Response margin {self.lead_us} µs · {self.reason}"]
        for s, terms in ((self.attack, self.terms), (self.defence, self.resistance)):
            lines.append(f"{s.body} · reach {s.reach} mm · release {dict(s.costs)}")
            if s.qi_pace:
                lines.append(f"Qi per second · {s.qi_pace.draw} · interval {s.qi_pace.draw * self.duration * 60}")
            if s.buffer or s.ward:
                lines.append(f"Impact protection · reinforcement {s.buffer} · ward up to {s.ward}")
            lines.extend((*s.method.notes, *s.equipment.notes, *s.aid.notes))
            lines.extend(f"{term.term} {term.amount:+d} · {term.reason}" for term in terms)
        if self.chances:
            lines.append(f"Full success {self.chances.full} · including partial "
                         f"{self.chances.at_least_partial}")
        if self.structure:
            lines.append(f"Structural resistance · {self.structure}")
        if self.counter_exposed:
            lines.append("Inside the counter · " + ", ".join(self.counter_exposed))
        if self.exposed:
            lines.append("Also inside the effect · " + ", ".join(self.exposed))
        return "\n".join(lines)


def _terms(pos, side, move, adjustment, role, *, advantage=0, learned=0, insight=""):
    p = side.profile
    fatigue = 0
    if p.capacity and p.stamina * 4 < p.capacity:
        fatigue = -2 if p.stamina * 10 < p.capacity else -1
    context = (pos.entrant.poise + move.edge + side.equipment.circumstances
               + side.aid.circumstances + adjustment + fatigue)
    basis = move.evidence or "footing, readiness and timing"
    if insight:
        basis += " · " + insight
    return tuple(Factor(name, n, f"{role} · {why}") for name, n, why in (
        ("attribute", _clamp(advantage, -2, 3), "relevant capability"),
        ("skill", p.skill, "demonstrated training"),
        ("technique", side.method.technique, "applicable mastery and counter"),
        ("equipment", side.equipment.equipment, "working implement"),
        ("experience", p.experience, "recorded field experience"),
        ("preparation", learned, "recognised an observed pattern"),
        ("circumstances", _clamp(context, -4, 4), basis)
    ) if n)


def evaluate(c, fight, action, start, now, world):
    a, d = action.actor, action.target
    p, q = fight.positions[a], fight.positions[d]
    m, r = action.move, action.reply
    left, right = p.entrant, q.entrant
    if left.team and left.team == right.team:
        raise ValueError("establish opposing sides before contesting the same objective")
    if m.tactic == "surrender" or r.tactic == "yield":
        # A concession ends the contest before either release.
        idle = response("hold")
        one = prepare(c, fight, p, d, idle, idle, start)
        two = prepare(c, fight, q, a, idle, idle, start)
        gap = separation(left, right)
        return Forecast(world, one, two, Fraction(action.elapsed_ms or 1, MS), gap, gap,
                        Fraction(), (), (), True, "Voluntary concession", False, ())
    atk = prepare(c, fight, p, d, m, r, start)
    defence = prepare(c, fight, q, a, r, m, start, responding=True)
    participants = (a, d, *atk.aid.participants, *defence.aid.participants)
    if len(set(participants)) != len(participants):
        raise ValueError("a participant cannot serve twice in an exchange")
    for helper in participants[2:]:
        other = fight.positions.get(helper)
        if other and (other.status != "engaged" or other.bound_by):
            raise ValueError("a supporting participant is no longer free to act")
    distance = separation(left, right)
    if (m.tactic in CLOSE and distance > fight.ground.visibility_mm and not m.evidence
            and not (fight.advanced and c.expressions.perception(a, distance) == "detail")):
        raise ValueError("identify how the target was located beyond visibility")
    if m.tactic in ("advance", "withdraw") and not m.advance_mm:
        raise ValueError("specify the distance to cover")
    if m.tactic == "disarm" and not r.weapon:
        raise ValueError("identify the weapon actually presented")
    if m.tactic == "escape" and p.bound_by != d:
        raise ValueError("name the holder of this binding")
    if m.tactic == "interrupt":
        work = c.arts.get(m.working)
        if work.body != d or not c.arts.active(m.working):
            raise ValueError("that working is no longer open to interruption")
    structure = 0
    if m.tactic == "break":
        if fight.sparring:
            raise ValueError("a practice exchange cannot damage an installation")
        if (c.estates.get(m.estate).place != fight.site or not c.estates.capacity(m.estate, m.facility)):
            raise ValueError("name an operating installation at this site")
        structure = max(0, 3 * (c.estates.grade(m.estate, m.facility) - 1)
                        + c.estates.quality(m.estate, m.facility) - atk.equipment.penetration)
    if m.tactic == "rescue":
        friend = fight.positions[m.rescue]
        if m.rescue in (a, d) or friend.status != "engaged" or friend.bound_by not in ("", d):
            raise ValueError("name another present combatant in this opponent's reach")
        c.harvest._present(m.rescue, fight.site)
        if separation(right, friend.entrant) > atk.reach:
            raise ValueError("the companion is outside the rescue area")
    travel = abs(right.at_mm - left.at_mm)
    direction = -1 if m.tactic == "withdraw" else 1
    if m.advance_mm > travel and direction > 0:
        raise ValueError("movement would pass the opponent. Establish a new line first")
    gap = _distance(travel - direction * m.advance_mm, right.altitude_mm - left.altitude_mm)
    if fight.advanced:
        if m.art and m.tactic in CLOSE:
            c.expressions.geometry(a, m.art, gap, atk.method.area)
        if r.art and r.tactic == "counter":
            c.expressions.geometry(d, r.art, gap, defence.method.area)
    if fight.advanced and (m.formation or r.formation):
        atk, defence = (c.expressions.contest(atk, m, defence, r, gap, enduring=fight.enduring),
                        c.expressions.contest(defence, r, atk, m, gap, enduring=fight.enduring))
    if m.tactic in CLOSE and gap > atk.reach:
        raise ValueError("the method cannot reach. Close distance or use another method")
    response_us = defence.ready_us
    if (not right.alert or (right.facing and right.facing != a)
            or distance > fight.ground.visibility_mm and not (
                fight.advanced and c.expressions.perception(d, distance))):
        response_us += defence.profile.reaction_us
    if m.concealed:
        response_us += defence.profile.reaction_us
    contact_us = atk.ready_us + (atk.charge.flight(gap) if atk.charge else 0)
    if defence.charge and r.tactic == "counter":
        response_us += defence.charge.flight(gap)
    lead = contact_us + action.warning_ms * 1000 - response_us
    duration = max(Fraction(0 if fight.cultivated else 1), contact_us, response_us) / US
    if action.elapsed_ms:
        if action.elapsed_ms * 1000 < duration * US:
            raise ValueError("allow time for the actual commitments")
        duration = Fraction(action.elapsed_ms, MS)
    if m.formation or r.formation:
        c.formations._geometry((m, r), left, right, start + duration)
    maintained = ()
    if fight.attrition:
        atk, defence, maintained = c.sustained.exchange(fight, atk, defence, start, duration, now)
    # Supplying a longer narrative duration cannot put a late counter ahead of contact.
    for side in (atk, defence):
        if side.costs:
            c.protection.check_release(side.body, dict(side.costs), at=start + duration)
        if side.qi_pace:
            seconds = max(Fraction(), start + duration - now) * 60
            draw = seconds * side.qi_pace.draw
            restoration = c.renewal_flow.recovery(side.body, seconds, drawn=draw)
            if c.reserves.get(side.body, "qi").amount + restoration < draw + dict(side.costs).get("qi", 0):
                raise ValueError("insufficient qi for both the interval and the release")
        if side.pace:
            available = side.profile.stamina - dict(side.costs).get("stamina", 0)
            required = max(0, start + duration - now) * side.pace.draw / side.pace.per
            if available < required:
                raise ValueError("insufficient stamina for both the interval and the release")
    timing = 2 if lead < 0 else -1 if lead > atk.profile.reaction_us * 3 else 0
    atk_edge = timing + q.opening - p.opening + m.commitment - 1
    if m.advance_mm:
        atk_edge += fight.ground.footing
        if fight.advanced:
            atk_edge -= c.expressions.footing(fight, left)
    defence_edge = right.cover
    if r.tactic in ("evade", "retreat"):
        defence_edge += fight.ground.footing
        if fight.advanced:
            defence_edge -= c.expressions.footing(fight, right)
        if not m.advance_mm and distance + r.advance_mm > atk.reach:
            defence_edge += 1
    if r.tactic == "counter":
        defence_edge -= 1
    if m.tactic == "feint" and r.tactic in ("parry", "counter"):
        atk_edge += 1
    if m.tactic in HARD:
        advantage = atk.base_force - defence.profile.resistance(m.kind)
    else:
        advantage = (atk.profile.rank - defence.profile.rank) * 2
    # Count the strongest relevant insight on each side once within the
    # ordinary circumstances bound. A strong heart only wards the mind or soul.
    edge = c.dao.edge(a, m.art or None, d, r.art or None)
    heart = c.dao.profile(d, r.art or None).heart if m.kind in ("mental", "spiritual") else 0
    atk_edge += max(0, edge)
    defence_edge += max(heart, -edge, 0)
    pattern = c.combat.recognition(fight, d, a, m)
    terms = _terms(p, atk, m, atk_edge, "acting", advantage=advantage,
                   insight="Dao comprehension" if edge > 0 else "")
    insight = ("Dao Heart" if heart and heart >= -edge else "Dao comprehension" if edge < 0 else "")
    opposing = _terms(q, defence, r, defence_edge, "answering", learned=pattern, insight=insight)
    threshold = 11 + sum(f.amount for f in opposing) - sum(f.amount for f in terms)
    sure, why = None, "One opposed comparison"
    if structure > atk.force + 2:
        sure, why = False, "The intact structure resists this method"
    elif m.tactic in HARD and defence.defence(m.kind) - atk.force >= 7:
        sure, why = False, "The proposed effect cannot overcome the demonstrated resistance"
    elif (lead >= 0 and r.tactic in ("evade", "retreat") and r.advance_mm
          and m.tactic in CLOSE and not atk.method.area
          and _distance(travel - m.advance_mm + r.advance_mm,
                        right.altitude_mm - left.altitude_mm) > atk.reach):
        sure, why = False, "The defender gets clear before the blow reaches them"
    elif (fight.advanced and m.tactic in HARD and r.tactic in ("guard", "parry")
          and atk.force - defence.defence(m.kind) - defence.equipment.protection >= 9
          and not defence.method.technique and not defence.aid.guard):
        sure, why = True, "This direct block cannot withstand the difference in force"
    elif r.tactic == "hold":
        sure, why = True, "No active resistance to contact"
    elif lead < 0 and r.tactic not in ("guard",):
        sure, why = True, "The response arrives after contact"
    elif threshold > 30 or threshold <= -8:
        sure, why = threshold <= -8, "Every possible face has the same effect"
    counter = (r.tactic == "counter" and lead >= 0 and gap <= defence.reach
               and atk.defence(r.kind) - defence.force < 7)
    counter_exposed = ()
    if counter and (defence.method.area or defence.aid.exposed):
        centre = left
        if fight.enduring and m.advance_mm and m.tactic != 'withdraw':
            sign = 1 if left.at_mm <= right.at_mm else -1
            centre = replace(left, at_mm=left.at_mm + sign * direction * m.advance_mm)
        counter_exposed = tuple(k for k, other in fight.positions.items()
                                if k not in (a, d) and other.status == "engaged"
                                and (k in defence.aid.exposed or defence.method.area
                                     and separation(centre, other.entrant) <= defence.method.area * 1000))
    exposed = ()
    if atk.method.area and m.tactic in ("attack", "break"):
        exposed = tuple(k for k, other in fight.positions.items()
                        if k not in (a, d) and other.status == "engaged"
                        and separation(right, other.entrant) <= atk.method.area * 1000)
    if m.tactic == "attack":
        exposed = tuple(dict.fromkeys((*exposed, *(b for b in atk.aid.exposed
                        if b in fight.positions and b not in (a, d)
                        and fight.positions[b].status == "engaged"))))
    return Forecast(world, atk, defence, duration, distance, gap, lead, terms, opposing,
                    sure, why, counter, exposed, structure, counter_exposed, maintained)
