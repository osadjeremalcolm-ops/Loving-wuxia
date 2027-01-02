"""Local allies, living formations, mounts, beast attacks and campaign objectives.

The keeper registers the scope of a demonstrated tactic. Each use checks the
people, terms and physical conditions again. An objective on the field roll is
independent of a personal hit or a domain's continuing existence.
"""

from dataclasses import asdict, dataclass, replace
from fractions import Fraction

from .channels import _costs, _number
from .geography import label
from .harvest import _count
from .hunts import Lure
from .musters import formation as check_formation, invoke_formation
from .routes import minutes
from .training import _distinct


@dataclass(frozen=True, slots=True)
class Support:
    force: int = 0
    guard: int = 0
    circumstances: int = 0
    reach: int = 0
    notes: tuple[str, ...] = ()
    costs: tuple[tuple[str, Fraction], ...] = ()
    participants: tuple[str, ...] = ()
    exposed: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class Assistance:
    when: Fraction
    body: str
    target: str
    site: str
    purpose: str
    support: Support
    result: str


@dataclass(frozen=True, slots=True)
class Wing:
    """Only ordinary roll marks act en masse. Named fighters resolve separately."""

    command: str
    order: str = "hold"
    morale: int = 0
    training: int = 0
    evidence: str = ""

    def __post_init__(self):
        object.__setattr__(self, "command", label(self.command))
        if self.order not in ("hold", "press", "flank", "screen", "withdraw"):
            raise ValueError("choose a field order")
        if any(type(x) is not int or abs(x) > 2 for x in (self.morale, self.training)):
            raise ValueError("rate morale and training from -2 to 2")
        if self.morale or self.training or self.evidence:
            label(self.evidence)


@dataclass(frozen=True, slots=True)
class Line:
    command: str
    ready: int
    engaged: int
    hurt: int
    supplied: int
    strength: int
    factors: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class Field:
    objective: str
    first: Line
    second: Line
    advantage: str
    finding: str = ""
    consequence: str = ""
    when: Fraction | None = None

    @property
    def commands(self):
        return self.first.command, self.second.command


def _bounded(n):
    return max(-4, min(n, 4))


def _charge(costs):
    paid = _costs(costs)
    if not paid or not all(paid.values()):
        raise ValueError("state a positive cost for every use")
    return paid


def _role(role):
    if role not in ("screen", "press", "flank"):
        raise ValueError("screen, press or flank")
    return role


def _present(c, body, site, *uses):
    c.harvest._present(body, site)
    c.endurance.require(body, *dict.fromkeys(("combat", *uses)))
    return c.people.owner(body)


def _on_duty(c, person, site):
    world = c.atlas.place(site).world
    return (c.forces._free(person) > c.now
            or c.forces._booked(person, world, c.now, c.now + Fraction(1, 60_000_000)))


class Battlefields:
    def __init__(self, session):
        self._session = session
        self._supports = {}
        self._assists = {}
        self._battles = {}
        self._occupied = {}
        self._consumed = set()

    def _new(self, key):
        key = label(key)
        if key in self._supports or key in self._assists or key in self._battles:
            raise ValueError("use a fresh battlefield key")
        return key

    def _register(self, kind, key, body, purpose, reason, data):
        key = self._new(key)
        body, purpose, reason = map(label, (body, purpose, reason))
        c = self._session
        person = c.people.owner(body)
        self._supports[key] = kind, body, person, purpose, data, reason
        c._journal.append(["battlefield", kind, key, body, purpose, reason, data])

    def _get(self, key, body, purpose, kinds):
        key = label(key)
        kind, actor, owner, goal, data, reason = self._supports[key]
        if (kind not in kinds or actor != body or self._session.people.owner(body) != owner
                or goal != purpose or key in self._consumed):
            raise ValueError("the current action is outside this support agreement")
        return kind, data, reason

    def _until(self, until):
        if minutes(until) <= self._session.now:
            raise ValueError("the commitment has expired")
        return Fraction(until)

    def pledge(self, body, ally, *, agreement, purpose, until, role, costs, reason):
        """Name the ally's body in allies. An agreement must remain in force."""
        c = self._session
        body, ally, agreement, purpose = map(label, (body, ally, agreement, purpose))
        pair = _distinct((c.people.owner(body), c.people.owner(ally)))
        if (not set(pair) <= set(c.social.proposal(agreement).participants)
                or not c.social.agreed(agreement)):
            raise ValueError("the two supporters must agree to these terms")
        data = dict(agreement=agreement, until=self._until(until), role=_role(role),
                    costs=_charge(costs), reason=label(reason))
        self._occupied[body, ally, purpose] = pair, data
        c._journal.append(["battlefield", "pledge", body, ally, purpose, data])

    def formation(self, key, body, *, purpose, objective, duties, function, until,
                  costs, reason, role="screen", minimum=1, estate="", draw=0, reach=0):
        """Register one line. Every subsequent exchange rechecks and pays every station."""
        c = self._session
        duty_map = {label(k): label(v) for k, v in dict(duties).items()}
        if len(duty_map) != len(duties) or c.people.owner(body) not in duty_map.values():
            raise ValueError("lead the formation from a named station")
        task = c.forces.objective(objective)
        rolls = {mark for command in task.commands for mark in c.forces.roll(command)}
        named = self._named()
        if any(mark not in rolls or named.get(mark, who) != who for mark, who in duty_map.items()):
            raise ValueError("use the same identities as the objective's existing muster")
        paid = _charge(costs)
        check_formation(c, objective, duty_map, needed=len(duty_map), function=function,
                        until=self._until(until), minimum=minimum, costs=paid)
        draw = minutes(draw)
        if bool(estate) != bool(draw):
            raise ValueError("give both the anchored formation and its per-use draw")
        if estate:
            if c.estates.get(estate).place != c.forces.objective(objective).place:
                raise ValueError("the installation must be at the objective")
        data = dict(objective=label(objective), duties=duty_map, function=label(function),
                    until=Fraction(until), costs=paid, role=_role(role), minimum=minimum,
                    estate=estate, draw=draw, reach=_count(reach, zero=True))
        self._register("formation", key, body, purpose, reason, data)

    def domain(self, key, body, *, purpose, working, costs, reason, role="screen",
               needs=(), laws=(), reach=0):
        """Use an existing working through the formation slot, including a projection."""
        c = self._session
        effect = c.arts.get(working)
        if effect.body != body or not c.arts.ability(effect.ability).area:
            raise ValueError("name an area working made by this body")
        data = dict(working=label(working), costs=_charge(costs), role=_role(role),
                    needs=_distinct(needs), laws=_distinct(laws), reach=_count(reach, zero=True))
        self._register("domain", key, body, purpose, reason, data)

    def mount(self, key, body, *, purpose, contact, lesson, costs, reason, until, reach=0):
        """A mutual cue authorises a single mounted manoeuvre through its deadline."""
        key, body, purpose, reason = map(label, (self._new(key), body, purpose, reason))
        c = self._session
        row = c.companions.response(contact)
        skill = c.beasts.lesson(lesson)
        if (row.partner != body or skill.pupil != row.identities[0] or not skill.reliable
                or row.action != skill.behaviour.action):
            raise ValueError("the rider needs an agreed and practised response")
        data = dict(contact=label(contact), lesson=label(lesson), costs=_charge(costs),
                    until=self._until(until), reach=_count(reach, zero=True))
        start = len(c._journal)
        c.companions.together(contact, row.action, sense=skill.behaviour.sense, result=reason)
        del c._journal[start:]
        self._register("mount", key, body, purpose, reason, data)

    def hunt(self, key, body, *, purpose, method, lures, reason, reach=0):
        """Identify a single release. Secondary cues grant no automatic hits."""
        method = label(method)
        lures = tuple(lures)
        if not lures or not all(isinstance(v, Lure) for v in lures):
            raise ValueError("supply real lures for this release")
        c = self._session
        c.hunts.check(body, method, lures)
        for obj in lures:
            if c.people.owner(obj.body) == c.people.owner(body):
                raise ValueError("the hunter is not its own prey")
        data = dict(method=method, lures=[asdict(v) for v in lures],
                    reach=_count(reach, zero=True))
        self._register("hunt", key, body, purpose, reason, data)

    def _line(self, d, body, site):
        c = self._session
        if c.forces.objective(d["objective"]).place != site:
            raise ValueError("the fight has moved away from the stations")
        participants = len(d["duties"])
        terms = dict(needed=participants, function=d["function"], until=d["until"],
                     minimum=d["minimum"], costs=d["costs"])
        plan = check_formation(c, d["objective"], d["duties"], **terms)
        if plan.blocked or plan.shortfall:
            raise ValueError("formation broken by " + ", ".join(k for k, _ in plan.blocked))
        bodies = tuple(c.forces.attending(p).body for p in plan.ready)
        for member, person in zip(bodies, plan.ready):
            if _present(c, member, site, d["function"]) != person:
                raise ValueError("a station has changed hands")
        if body not in bodies:
            raise ValueError("the leader has left this line")
        bonus = 1 + int(participants >= 3) + int(participants >= 10)
        if estate := d["estate"]:
            q = c.estates.quality(estate, "formation")
            if (not q or not c.estates.can_spend(estate, c.people.owner(body))
                    or c.husbandry.available(estate, "formation") < d["draw"]):
                raise ValueError("the array needs a working anchor, permission and delivered qi")
            bonus += int(q >= 4)
        return terms, bodies, bonus

    def _domain(self, d, body, site):
        c = self._session
        work = c.arts.get(d["working"])
        if (work.person != c.people.owner(body) or d["working"] not in c.arts.in_force(site)
                or c.inner_worlds.missing(work.ability) or c.dao.missing(body, work.ability)
                or c.interiors.assess(site, needs=d["needs"], laws=d["laws"]).missing):
            raise ValueError("the projected ground, connection or local law no longer holds")
        _present(c, body, site, "domain", work.ability)
        c.reserves.check(body, d["costs"])

    def _riding(self, d, body, site, conditions):
        c = self._session
        self._until(d["until"])
        row = c.companions.response(d["contact"])
        latest = next(k for k in reversed(c.companions._contacts)
                      if c.companions.response(k).identities == row.identities)
        if (latest != d["contact"] or row.place != site
                or c.companions._pair(row.beast, body, site, sense=row.sense) != row.identities
                or _on_duty(c, row.identities[0], site)
                or not c.people.mind(row.identities[0]).can_sense(row.beast)
                or c.beasts.missing(d["lesson"], row.beast, context=conditions)):
            raise ValueError("the mount has withdrawn or can no longer respond")
        c.endurance.require(body, "ride")
        _present(c, row.beast, site, "carry", row.action)
        c.reserves.check(row.beast, d["costs"])
        return row.beast

    def support(self, body, target, *, formation="", mount="", hunt="", allies=(), site,
                purpose, conditions=()):
        """Quote all tactical help without advancing time, claiming a result or spending."""
        if not (formation or mount or hunt or allies):
            return Support()
        c = self._session
        body, target, purpose, site = map(label, (body, target, purpose, site))
        conditions = _distinct(conditions)
        actor = _present(c, body, site, purpose)
        other = c.people.owner(target)
        if c.atlas.position(target) != site or actor == other:
            raise ValueError("identify the other party at the point of contact")
        helpers, charges, notes = [], {}, []
        roles = dict(press=0, screen=0, flank=0)
        distance = 0
        exposed = ()
        if formation:
            kind, d, why = self._get(formation, body, purpose, ("formation", "domain", "network"))
            if kind == "network":
                circuit = c.formations._support(d, body, site)
                value = circuit.strength
                helpers.extend(b for b in circuit.operators if b != body)
            elif kind == "formation":
                _, bodies, value = self._line(d, body, site)
                helpers.extend(b for b in bodies if b != body)
            else:
                self._domain(d, body, site)
                value = 2
            distance = d["reach"]
            if kind == "domain" and (field := c.expressions.field(d["working"])):
                count, distance = field
                value = min(3, count)
                notes.append(f"{count} anchors · radius {distance} m")
            roles[d["role"]] += value
            charges.update(d["costs"])
            notes.append(why)
        if mount:
            _, d, why = self._get(mount, body, purpose, ("mount",))
            helpers.append(self._riding(d, body, site, conditions))
            roles["flank"] += 1
            distance = max(distance, d["reach"])
            notes.append(why)
        if hunt:
            _, d, why = self._get(hunt, body, purpose, ("hunt",))
            lures = tuple(Lure(**v) for v in d["lures"])
            if target not in {l.body for l in lures}:
                raise ValueError("the attack must be aimed at a detected subject")
            _present(c, body, site, "hunt", d["method"])
            method = c.hunts.check(body, d["method"], lures)
            exposed = tuple(dict.fromkeys(obj.body for obj in lures if obj.body != target))
            charges[method.reserve] = charges.get(method.reserve, 0) + method.cost
            roles["press"] += 1
            distance = max(distance, d["reach"])
            notes.append(why)
        for ally in _distinct(allies):
            pair, d = self._occupied[body, ally, purpose]
            self._until(d["until"])
            person = _present(c, ally, site, "assist", purpose)
            if (pair != (actor, person) or not c.social.agreed(d["agreement"])
                    or _on_duty(c, person, site)):
                raise ValueError("ally unavailable or consent withdrawn")
            c.reserves.check(ally, d["costs"])
            helpers.append(ally)
            roles[d["role"]] += 1
            notes.append(d["reason"])
        # One identity cannot screen twice by occupying another body.
        _distinct((actor, other, *(c.people.owner(b) for b in helpers)))
        if charges:
            c.reserves.check(body, charges)
        return Support(_bounded(roles["press"]), _bounded(roles["screen"]),
                       _bounded(roles["flank"]), distance, tuple(notes), tuple(charges.items()),
                       tuple(helpers), exposed)

    def commit(self, key, body, target, *, formation="", mount="", hunt="", allies=(), site,
               purpose, conditions=(), result):
        if not (formation or mount or hunt or allies):
            return Support()
        c, key, result = self._session, self._new(key), label(result)
        body, target, site, purpose = map(label, (body, target, site, purpose))
        options = dict(formation=formation, mount=mount, hunt=hunt, allies=_distinct(allies),
                       site=site, purpose=purpose, conditions=_distinct(conditions))
        paid = self.support(body, target, **options)
        start = len(c._journal)
        if formation:
            kind, d, why = self._get(formation, body, purpose, ("formation", "domain", "network"))
            if kind == "network":
                c.formations._support(d, body, site, pay=True)
            elif kind == "formation":
                terms, _, _ = self._line(d, body, site)
                invoke_formation(c, d["objective"], d["duties"], **terms,
                                 answer=result, reason=why, consequence=purpose)
                if d["estate"]:
                    c.husbandry.spend(d["estate"], "formation", d["draw"], reason=why)
            else:
                c.reserves.spend(body, d["costs"], reason=why)
        if mount:
            _, d, _ = self._get(mount, body, purpose, ("mount",))
            animal = c.companions.response(d["contact"]).beast
            c.beasts.respond(d["lesson"], animal, context=options["conditions"],
                             attempted=True, outcome=result, costs=d["costs"])
            self._consumed.add(label(mount))
        if hunt:
            _, d, _ = self._get(hunt, body, purpose, ("hunt",))
            lures = tuple(Lure(**v) for v in d["lures"])
            outcomes = tuple(result if obj.body == target else "Secondary cue only." for obj in lures)
            c.hunts.strike(body, d["method"], lures, outcomes=outcomes)
            self._consumed.add(label(hunt))
        for ally in options["allies"]:
            _, d = self._occupied[body, ally, purpose]
            c.reserves.spend(ally, d["costs"], reason=d["reason"])
        self._assists[key] = Assistance(c.now, body, target, site, purpose, paid, result)
        c._journal[start:] = [["battlefield", "commit", key, body, target, options, result]]
        return paid

    def use(self, key):
        return self._assists[label(key)]

    def _named(self):
        c = self._session
        # Named combatants need personal decisions even when their roll marks
        # differ from their personal names. A registered line keeps that binding.
        named = {who: who for who in c.people._people}
        for kind, _, _, _, d, _ in self._supports.values():
            if kind == "formation":
                named.update(d["duties"])
        return named

    def _ordinary(self, command, site):
        c, named = self._session, self._named()
        return {m: row for m, row in c.forces.roll(command).items()
                if row.place == site and row.ready and m not in named}

    def _wing(self, task, wing, opponent, frontage):
        c, site = self._session, task.place
        command = wing.command
        if command not in task.commands:
            raise ValueError("use a command assigned to the objective")
        present = self._ordinary(command, site)
        ready = len(present)
        if not ready:
            raise ValueError("no unnamed ready troops at this objective")
        world = c.atlas.place(site).world
        supplied = sum(a <= c.reading(world) < b for mark in present
                       for a, b in (c.forces._ration_windows.get((command, mark, world), (0, 0)),))
        hurt = sum(bool(s.injury) for s in present.values())
        engaged = min(frontage, ready)
        flank = wing.order == "flank" and ready < frontage and opponent.order != "screen"
        screen = wing.order == "screen" and opponent.order == "flank"
        hold = wing.order == "hold" and engaged == frontage
        press = wing.order == "press" and opponent.order in ("screen", "withdraw")
        tactical = int(flank or screen or hold or press)
        supply = 1 if 4 * supplied >= 3 * ready else -1 if 2 * supplied < ready else 0
        wounds = -int(hurt * 4 >= ready)
        # Doubling engaged numbers earns one step. Never turn a named realm
        # into a fictitious troop count or attack with a promised population.
        strength = engaged.bit_length() + tactical + supply + wounds + wing.morale + wing.training
        factors = (f"Front {engaged}/{ready}", f"{wing.order} +{tactical}", f"Rations {supply:+}",
                   f"Wounds {wounds:+}", f"Morale {wing.morale:+}", f"Drill {wing.training:+}")
        if wing.evidence:
            factors += (wing.evidence,)
        return Line(command, ready, engaged, hurt, supplied, strength, factors)

    def field(self, objective, first, second, *, frontage):
        """Preview relative pressure at a crossing, breach, open field or retreat."""
        if (not isinstance(first, Wing) or not isinstance(second, Wing)
                or first.command == second.command):
            raise ValueError("deploy two opposing wings")
        c, objective = self._session, label(objective)
        task = c.forces.objective(objective)
        if not c.cosmos.supported(c.atlas.place(task.place).world):
            raise ValueError("the battlefield lacks support")
        _count(frontage)
        a = self._wing(task, first, second, frontage)
        b = self._wing(task, second, first, frontage)
        edge = a.command if a.strength > b.strength else b.command if b.strength > a.strength else ""
        return Field(objective, a, b, edge)

    def clash(self, key, objective, first, second, *, frontage, finding, reason, consequence,
              losses=()):
        """Apply a witnessed result to the existing objective and anonymous rolls.

        The keeper chooses the consequences, including the possibility that
        both sides accomplish their objectives. No narrated loss is a death
        unless the affected anonymous mark is actually accounted for here.
        """
        key, c = self._new(key), self._session
        field = self.field(objective, first, second, frontage=frontage)
        objective = field.objective
        finding, reason, consequence = map(label, (finding, reason, consequence))
        site = c.forces.objective(objective).place
        sides = {wing.command: self._ordinary(wing.command, site) for wing in (first, second)}
        for command in sides:
            if any(old.when == c.now and command in old.commands for old in self._battles.values()):
                raise ValueError("a command cannot fight two field turns in one instant")
        rows, charged = [], set()
        for command, mark, outcome in losses:
            if (mark not in sides.get(command, {}) or mark in charged or
                    outcome not in ("hurt", "dead", "dispersed", "captive", "missing")):
                raise ValueError("account once for an unnamed combatant on the active roll")
            prior = sides[command][mark]
            if outcome == "hurt":
                injury = " · ".join(x for x in (prior.injury, consequence) if x)
                after = replace(prior, injury=injury, unavailable=finding)
            else:
                after = replace(prior, state=outcome, place="" if outcome == "missing" else site)
            rows.append((command, mark, outcome, after))
            charged.add(mark)
        start = len(c._journal)
        for command, mark, _, after in rows:
            c.forces.account(command, (mark,), after, evidence=reason)
        edge = f"{first.command} {field.first.strength} against {second.command} {field.second.strength}"
        c.forces.assess(objective, finding, reason=f"{edge}. {reason}", consequence=consequence)
        report = replace(field, finding=finding, consequence=consequence, when=c.now)
        self._battles[key] = report
        c._journal[start:] = [["battlefield", "clash", key, objective, asdict(first), asdict(second),
                              frontage, finding, reason, consequence,
                              [row[:3] for row in rows]]]
        return report

    def report(self, key):
        return self._battles[label(key)]

    def _replay(self, event):
        def terms(fields):
            fields = dict(fields)
            for name in ("until", "draw"):
                if name in fields:
                    fields[name] = _number(fields[name])
            if "costs" in fields:
                if not isinstance(fields["costs"], dict):
                    raise ValueError("expected named reserve costs")
                fields["costs"] = {k: _number(v) for k, v in fields["costs"].items()}
            return fields

        match event:
            case ["pledge", body, ally, purpose, dict() as data]:
                self.pledge(body, ally, purpose=purpose, **terms(data))
            case ["hunt", key, body, purpose, why, dict() as data]:
                self.hunt(key, body, purpose=purpose, reason=why, method=data["method"],
                          lures=tuple(Lure(**v) for v in data["lures"]), reach=data["reach"])
            case [("formation" | "domain" | "mount") as kind, key, body, purpose, why, dict() as data]:
                getattr(self, kind)(key, body, purpose=purpose, reason=why, **terms(data))
            case ["commit", key, body, target, dict() as options, result]:
                if not any(options.get(k) for k in ("formation", "mount", "hunt", "allies")):
                    raise ValueError("empty support has no battlefield record")
                self.commit(key, body, target, **options, result=result)
            case ["clash", key, objective, dict() as left, dict() as right, frontage, finding, why,
                  consequence, losses]:
                self.clash(key, objective, Wing(**left), Wing(**right), frontage=frontage,
                           finding=finding, reason=why, consequence=consequence, losses=losses)
            case _:
                raise ValueError("unknown battlefield event")
