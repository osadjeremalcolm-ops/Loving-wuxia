"""IX.5–9. Repertoires, real uses and sustained effects on local clocks."""

from dataclasses import asdict, dataclass, replace
from fractions import Fraction

from .channels import _costs, _number
from .geography import _labels, label
from .identity import _Record
from .routes import minutes


@dataclass(frozen=True, slots=True)
class Ability(_Record):
    """A single application. Different uses can descend from the same principle."""

    name: str
    origin: str
    action: str
    subject: str
    effect: str
    burden: str
    continuance: str
    resistance: str
    growth: str
    requires: tuple[str, ...] = ()
    functions: tuple[str, ...] = ()
    traits: tuple[str, ...] = ()
    senses: tuple[str, ...] = ()
    focus: bool = False
    expressions: tuple[str, ...] = ()
    occupies: tuple[str, ...] = ()
    laws: tuple[str, ...] = ()
    establishes: tuple[str, ...] = ()
    area: bool = False
    path: str = ""
    technique: str = ""
    compact: str = ""
    conduit: str = ""


@dataclass(frozen=True, slots=True)
class RepertoireChange:
    when: Fraction
    available: bool
    evidence: str


@dataclass(frozen=True, slots=True)
class Readiness:
    """An assessment is private. A justified attempt can still go wrong."""

    missing: tuple[str, ...]
    occupied: tuple[str, ...]
    costs: tuple[tuple[str, Fraction], ...]
    shortage: str
    bodily_conditions: tuple[str, ...]

    @property
    def possible(self):
        return not (self.missing or self.occupied or self.shortage)


@dataclass(frozen=True, slots=True)
class Working:
    """Reference dates for events. Expiry follows the place of the working."""

    ability: str
    person: str
    body: str
    place: str
    target: str
    result: str
    when: Fraction
    local: Fraction
    until: Fraction | None
    costs: tuple[tuple[str, Fraction], ...]
    closes: Fraction | None = None
    ended: Fraction | None = None
    reason: str = ""
    remains: str = ""


class Arts:
    def __init__(self, session):
        self._session = session
        self._abilities: dict[str, Ability] = {}
        self._parents: dict[str, str | None] = {}
        self._charges: dict[str, dict[str, Fraction]] = {}
        self._changes: dict[tuple[str, str], list[RepertoireChange]] = {}
        self._works: dict[str, Working] = {}
        self._standing: set[str] = set()
        self._historical = False

    def _log(self, *event):
        family = "art_check" if event[0] == "invoke_checked" else "art"
        self._session._journal.append([family, *event])

    def define(self, key: str, ability: Ability, *, parent=None, costs=None):
        """Minimum activation costs are binding even when the user omits them."""
        key, c = label(key), self._session
        if key in self._abilities or not isinstance(ability, Ability):
            raise ValueError("use a fresh key and an Ability")
        if parent is not None:
            parent = label(parent)
            self.ability(parent)
        if ability.path:
            c.paths.get(ability.path)
        if ability.technique:
            c.martial.teaching(ability.technique)
        if ability.compact:
            c.social.proposal(ability.compact)
        if ability.conduit:
            gate = c.gates.get(ability.conduit)
            if "power" not in gate.modes or c.passage(ability.conduit).transit_duration:
                raise ValueError("a direct tether requires an instantaneous power connection")
        charges = _costs(costs)
        self._abilities[key], self._parents[key], self._charges[key] = ability, parent, charges
        self._log("define", key, asdict(ability), parent, charges)

    def ability(self, key: str) -> Ability:
        return self._abilities[label(key)]

    def lineage(self, key: str) -> tuple[str, ...]:
        key = label(key)
        branch = []
        while key is not None:
            branch.append(key)
            key = self._parents[key]
        return tuple(reversed(branch))

    def history(self, person: str, key: str) -> tuple[RepertoireChange, ...]:
        self.ability(key)
        self._session.people.person(label(person))
        return tuple(self._changes.get((label(person), label(key)), ()))

    def repertoire(self, person: str) -> tuple[str, ...]:
        person = label(person)
        self._session.people.person(person)
        return tuple(key for (who, key), entries in self._changes.items()
                     if who == person and entries[-1].available)

    def _change(self, person, key, available, evidence):
        person, key, evidence = map(label, (person, key, evidence))
        self.ability(key)
        if available == (key in self.repertoire(person)):
            raise ValueError("this change would repeat the present state")
        entry = RepertoireChange(self._session.now, available, evidence)
        self._changes.setdefault((person, key), []).append(entry)
        self._log("learn" if available else "retire", person, key, evidence)
        return entry

    def learn(self, person: str, key: str, *, evidence: str) -> RepertoireChange:
        return self._change(person, key, True, evidence)

    def retire(self, person: str, key: str, *, reason: str) -> RepertoireChange:
        """A change of principle can cost someone a use. Existing works have their own ends."""
        return self._change(person, key, False, reason)

    def get(self, key: str) -> Working:
        return self._works[label(key)]

    def _live(self, key, *, check_conduit=True):
        work = self._works[key]
        c = self._session
        world = c.atlas.place(work.place).world
        conduit = self.ability(work.ability).conduit
        return (work.ended is None and c.interiors.active(world)
                and (not check_conduit or not conduit or c.gates._active(conduit))
                and (work.closes is None or c.now < work.closes)
                and (work.until is None or c.reading(world) < work.until))

    def active(self, key: str) -> bool:
        return self._live(label(key))

    def _current(self):
        """Discard expired indices, retaining the entire private working history."""
        for key in tuple(self._standing):
            if self._live(key):
                yield key, self._works[key]
            else:
                self._standing.discard(key)

    def in_force(self, place: str) -> tuple[str, ...]:
        atlas = self._session.atlas
        place = label(place)
        atlas.place(place)
        return tuple(sorted(k for k, w in self._current()
                            if self._session.dao.permits(w)
                            and (w.place == place or (self.ability(w.ability).area
                                                      and atlas.contains(w.place, place)))))

    def laws(self, place: str) -> frozenset[str]:
        return frozenset(rule for k in self.in_force(place)
                         for rule in self.ability(self.get(k).ability).establishes)

    def _participating(self, person):
        p = self._session.people
        return p.experience(person).state == "active" and bool(p.mind(person).focus)

    def assess(self, key: str, body: str, *, conditions=(), costs=None,
               consequence=None) -> Readiness:
        """Scene evidence cannot substitute for a missing body, gift, agreement or law."""
        return self._assess(key, body, conditions=conditions, costs=costs, consequence=consequence)

    def _assess(self, key, body, *, conditions=(), costs=None, consequence=None, rehearsal=False):
        """An unlearned rehearsal checks the same body and site. It cannot invoke the art."""
        key, body = label(key), label(body)
        a, c = self.ability(key), self._session
        p = c.people
        who, form, site = p.owner(body), p.body(body), c.atlas.position(body)
        missing = []
        if not p._active(who).mind.can_direct(body):
            missing.append("directed attention")
        if not rehearsal and key not in self.repertoire(who):
            missing.append("learned use")
        missing.extend(c.dao.missing(body, key))
        if not rehearsal:
            missing.extend(c.pathcraft._missing(body, key))
        if not self._historical:
            # Match named functions on the measured and direct paths. A wounded
            # hand need not prevent a technique performed through a different limb.
            uses = ["invoke", key, a.action, *a.functions, *a.senses, *a.traits,
                    *a.expressions, *a.occupies]
            if a.technique:
                form_art = c.martial.teaching(a.technique).art
                uses.extend((a.technique, *form_art.traits, *form_art.senses))
            blocked = {u for injury in c.endurance.active(body).values() for u in injury.blocked}
            if c.integrity.tracked(body):
                blocked.update(c.integrity.effects(body).blocked)
            missing.extend(name for name in uses if name in blocked)
        context = _labels(conditions)
        traits = c.dao.traits(body, key)
        senses = c.dao.senses(body, key)
        for required, present in ((a.requires, context), (a.traits, traits),
                                  (a.senses, senses), (a.expressions, c.gifts.expressions(body))):
            missing.extend(item for item in required if item not in present)
        if a.functions:
            try:
                functions = c.progression.available(who) | c.cultivation.functions(body)
            except KeyError:
                functions = ()
            missing.extend(item for item in a.functions if item not in functions)
        if a.technique:
            if not rehearsal and c.martial.mastery(who, a.technique) is None:
                missing.append(a.technique)
            if p.mind(who).can_direct(body):
                check = c.martial.assess(body, a.technique, conditions=context)
                missing.extend(check.missing_traits + check.missing_senses +
                               check.missing_conditions + check.missing_supports)
        if a.compact:
            partners = c.social.proposal(a.compact).participants
            if (who not in partners or not c.social.agreed(a.compact)
                    or not all(self._participating(partner) for partner in partners)):
                missing.append(a.compact)
        if a.conduit:
            missing.extend(c.inner_worlds.missing(key))
            trip = c.gates.preview(a.conduit, "power")
            if (c.gates.get(a.conduit).destination != site or trip is None
                    or trip.entry != c.now):
                missing.append(a.conduit)
        missing.extend(c.interiors.assess(site, laws=a.laws).missing_laws)
        busy = {slot for _, work in self._current() if work.body == body
                for slot in self.ability(work.ability).occupies}
        occupied = tuple(slot for slot in a.occupies if slot in busy)
        charges = {**self._charges[key], **_costs(costs)}
        shortage = ""
        if c.pathcraft._physical(body, key) and not missing:
            charges["stamina"] = max(charges.get("stamina", 0), c.pathcraft._stamina(body, key))
        scaled = c.energy.scaled(body, key)
        if scaled:
            try:
                charges["qi"] = c.energy.charge(body, key, costs, context)
            except (KeyError, ValueError) as exc:
                shortage = str(exc)
        if any(charges[name] < floor for name, floor in self._charges[key].items()
               if name != "qi" or not scaled):
            shortage = "less than the established cost"
        else:
            try:
                c.reserves.check(body, charges, consequence=consequence)
            except (KeyError, ValueError) as exc:
                shortage = str(exc)
        return Readiness(tuple(dict.fromkeys(missing)), occupied, tuple(charges.items()),
                         shortage, form.conditions)

    def invoke(self, use: str, key: str, body: str, *, target: str, result: str,
               conditions=(), costs=None, duration=None, consequence=None) -> Working:
        """Record one resolved attempt at this site. Zero duration leaves only the deed."""
        use, key, body, target, result = map(label, (use, key, body, target, result))
        self._session.expressions.require_context(body, key)
        if use in self._works:
            raise ValueError("duplicate use")
        if duration is not None:
            duration = minutes(duration)
        if consequence is not None:
            consequence = label(consequence)
        duration = self._session.energy.duration(key, duration)
        context = _labels(conditions)
        check = self.assess(key, body, conditions=context, costs=costs, consequence=consequence)
        if not check.possible:
            raise ValueError(f"unavailable working: {check.missing or check.occupied or check.shortage}")
        c = self._session
        paid = dict(check.costs)
        c.protection.check_release(body, paid)
        site = c.atlas.position(body)
        local = c.reading(c.atlas.place(site).world)
        end = None if duration is None else local + duration
        conduit = self.ability(key).conduit
        closes = None
        if conduit:
            route = c.passage(conduit)
            if route.opening_duration is not None:
                start, _ = c.gates._used_at(conduit, c.now)
                closes = start + route.opening_duration
            c.gates._dispatch(conduit, "power", 1, detail=use)
        item = Working(key, c.people.owner(body), body, site, target, result, c.now, local,
                       end, check.costs, closes)
        if paid:
            c.reserves._spend(body, paid, reason=result, consequence=consequence)
            c.protection._released(body, paid)
        c.energy.consume(body, key)
        self._works[use] = item
        if duration != 0:
            self._standing.add(use)
        checked = not self._historical and self._session.endurance.active(body)
        action = "invoke_checked" if checked else "invoke"
        self._log(action, use, key, body, target, result, context, paid, duration, consequence)
        return item

    def _finish(self, key, reason, remains=""):
        ended = replace(self._works[key], ended=self._session.now, reason=reason, remains=remains)
        self._works[key] = ended
        self._standing.discard(key)
        return ended

    def end(self, key: str, *, reason: str, remains: str = "") -> Working:
        key, reason = label(key), label(reason)
        if remains != "":
            remains = label(remains)
        if not self.active(key):
            raise ValueError("the working has already ended")
        entry = self._finish(key, reason, remains)
        self._log("end", key, reason, remains)
        return entry

    def _attention_changed(self, person):
        """Called by the owning People event, including a split or lost channel."""
        p = self._session.people
        for key, work in self._current():
            a = self.ability(work.ability)
            if (a.focus and work.person == person and
                    (p.experience(person).state != "active" or work.body not in p.mind(person).focus)):
                self._finish(key, "The controlling attention broke.")
            elif (a.compact and person in self._session.social.proposal(a.compact).participants
                  and not self._participating(person)):
                self._finish(key, "A partner could no longer participate.")

    def _cut(self, conduit, reason):
        for key, work in self._current():
            if self.ability(work.ability).conduit == conduit:
                self._finish(key, reason)

    def _lost_connections(self, reason):
        """A world change can break a tether. Restoring the road cannot recast it."""
        for key in tuple(self._standing):
            work = self._works[key]
            gate = self.ability(work.ability).conduit
            if (gate and (not self._session.gates._active(gate)
                          or self._session.inner_worlds.missing(work.ability))
                    and self._live(key, check_conduit=False)):
                self._finish(key, reason)

    def _withdrawn(self, compact):
        for key, work in self._current():
            if self.ability(work.ability).compact == compact:
                self._finish(key, "A participant withdrew agreement.")

    def _replay(self, event):
        match event:
            case ["define", key, dict() as data, parent, dict() as costs]:
                self.define(key, Ability(**data), parent=parent,
                            costs={k: _number(v) for k, v in costs.items()})
            case ["learn", who, key, why]:
                self.learn(who, key, evidence=why)
            case ["retire", who, key, why]:
                self.retire(who, key, reason=why)
            case ["invoke" | "invoke_checked", use, key, body, target, result, conditions, dict() as costs,
                  duration, consequence]:
                # Preserve older deeds, even when newer rules would forbid a repeat.
                self._historical = event[0] == "invoke"
                try:
                    self.invoke(use, key, body, target=target, result=result, conditions=conditions,
                                costs={k: _number(v) for k, v in costs.items()},
                                duration=None if duration is None else _number(duration),
                                consequence=consequence)
                finally:
                    self._historical = False
            case ["end", key, reason, remains]:
                self.end(key, reason=reason, remains=remains)
            case _:
                raise ValueError("invalid working event")
