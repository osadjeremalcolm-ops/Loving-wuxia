"""Cumulative trauma and paid restoration over the existing incident and reserve books.

Each reading is derived from injuries that are still open. Clearing one incident
elsewhere therefore clears just its contribution. There is no second pool to heal.
"""

from collections.abc import Mapping
from dataclasses import dataclass, replace
from fractions import Fraction

from .combat_methods import _activation
from .endurance import Injury
from .geography import label
from .reserves import _exact
from .routes import minutes
from .training import _distinct
from .trauma import functions


# Each score measures the condition of the named aspect, independently of rank.
# The threshold for an ordinary body to have each cultivated structure.
_ASPECTS = {"vitality": 0, "physical": 0, "meridians": 2, "spirit": 0,
            "foundation": 4, "inner_world": 6, "anchor": 17}
_DEPTH = {"graze": 3, "wound": 12, "serious": 26, "critical": 55}


@dataclass(frozen=True, slots=True)
class Reading:
    vitality: int
    physical: int
    meridians: int | None
    spirit: int
    foundation: int | None
    inner_world: int | None
    anchor: int | None
    stamina: Fraction | None
    qi: Fraction | None
    blocked: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class Effects:
    force: int = 0
    guard: int = 0
    spirit: int = 0
    speed: Fraction = Fraction(1)
    reaction: Fraction = Fraction(1)
    outlet: Fraction = Fraction(1)
    blocked: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class Treatment:
    patient: str
    incident: str
    due: Fraction
    revision: int
    owner: str
    patient_form: int
    healer_form: int
    lot: str


@dataclass(frozen=True, slots=True)
class Replenishment:
    pool: str
    amount: Fraction
    yielded: Fraction
    duration: Fraction


def _points(amounts):
    if not isinstance(amounts, Mapping) or not amounts or not amounts.keys() <= _ASPECTS.keys():
        raise ValueError("identify the affected aspects of this injury")
    if any(type(v) is not int or not 1 <= v <= 100 for v in amounts.values()):
        raise ValueError("use a whole number of points from one through a hundred")
    return dict(amounts)


def _restrictions(scores):
    """Cumulative restrictions are transient, never copied onto an unrelated wound."""
    blocked = []
    if scores["vitality"] <= 15 or not scores["physical"] or scores["spirit"] <= 10:
        blocked.append("combat")
    if scores["vitality"] <= 40 or scores["physical"] <= 40:
        blocked.append("exertion")
    if not scores["physical"]:
        blocked.extend(("step", "grip", "balance"))
    if scores["spirit"] <= 20:
        blocked.extend(("invoke", "concentration"))
    if min(scores.get("meridians", 100), scores.get("foundation", 100)) <= 15:
        blocked.extend(("invoke", "refine"))
    if min(scores.get("inner_world", 100), scores.get("anchor", 100)) <= 25:
        blocked.extend(("domain", "authority"))
    return tuple(dict.fromkeys(blocked))


def _effects(r):
    def loss(n):
        return 0 if n is None else 100 - n

    body, blood = loss(r.physical), loss(r.vitality)
    focus, channels = loss(r.spirit), loss(r.meridians)
    base, support = loss(r.foundation), loss(r.inner_world) + loss(r.anchor)
    return Effects(
        -min(7, (2 * body + blood + base) // 36),
        -min(7, (2 * body + blood + base) // 48),
        -min(9, (2 * focus + channels + base + support) // 36),
        Fraction(max(25, 100 - (body + blood) // 2), 100),
        Fraction(100 + (body + blood + 2 * focus) // 3, 100),
        Fraction(100 - max(channels, base), 100),
        r.blocked,
    )


def _damage(impact, available):
    """Respect the pathway and what can actually be harmed in the receiving form."""
    n = _DEPTH[impact.severity]
    half = (n + 1) // 2
    kind, site = impact.kind, impact.zone.casefold().replace("_", " ").replace("-", " ")
    if kind in ("spiritual", "mental", "dao", "causal", "meridian", "spatial", "internal"):
        for layer, names in (
            ("anchor", ("anchor", "existence", "world bond", "heaven thread")),
            ("inner_world", ("inner world", "world core", "world spirit", "inner sea")),
            ("foundation", ("foundation", "inner seed")),
            ("meridians", ("meridian", "channel")),
        ):
            if layer in available and any(name in site for name in names):
                return {layer: n, "spirit": half}
        if kind == "meridian" and "meridians" in available:
            return {"meridians": n, "vitality": half}
        if kind in ("mental", "spiritual", "meridian", "dao", "causal"):
            return {"spirit": n}
        if kind == "internal" and "meridians" in available:
            return {"meridians": half, "vitality": n, "physical": half}
        if kind == "spatial":
            return {"physical": n, "spirit": half}
    if kind == "poison":
        return {"vitality": n, "physical": half}
    return {"physical": n, "vitality": half}


class Integrity:
    def __init__(self, session):
        self._session = session
        self._losses = {}
        self._remedies = {}
        self._refills = {}
        self._supports = {}
        self._care = {}
        self._relief = {}
        self._requirements = {}

    def _log(self, first, *event):
        self._session._journal[first:] = [["integrity", *event]]

    def tracked(self, body):
        return body in self._losses or body in self._supports

    def _available(self, body):
        c = self._session
        owner = c.people.owner(body)
        try:
            rank = c.progression.get(owner).rank
        except KeyError:
            rank = 0
        return {k: 100 for k, floor in _ASPECTS.items()
                if rank >= floor or (k == "meridians" and c.channels._roads.get(body))}

    def assess(self, body):
        """Return current integrity percentages and exact stamina and qi fractions."""
        c, body = self._session, label(body)
        scores = self._available(body)
        losses = self._losses.get(body, {})
        active = c.endurance.active(body)
        for key in active:
            for layer, n in losses.get(key, {}).items():
                # A later regression cannot erase a surviving wound.
                scores[layer] = max(0, scores.get(layer, 100) - n)

        def ratio(pool):
            try:
                store = c.reserves.get(body, pool)
            except KeyError:
                return None
            return store.amount / store.capacity if store.capacity else None

        blocked = [u for injury in active.values() for u in injury.blocked]
        blocked.extend(_restrictions(scores))
        return Reading(*(scores.get(k) for k in _ASPECTS), ratio("stamina"), ratio("qi"),
                       tuple(dict.fromkeys(blocked)))

    def _record_relief(self, body, prior):
        """Preserve interruptions even if a cumulative threshold has since cleared."""
        for use in set(prior).difference(self.assess(body).blocked):
            self._relief[body, use] = self._session.now

    def _released_since(self, body, uses):
        return max((self._relief.get((body, use), Fraction()) for use in uses), default=Fraction())

    def _intact(self, w, ability):
        c = self._session
        if (w.ability not in c.arts.repertoire(w.person) or c.dao.missing(w.body, w.ability)
                or c.arts.history(w.person, w.ability)[-1].when > w.when
                or not set(ability.expressions) <= set(c.gifts.expressions(w.body))
                or c.inner_worlds.missing(w.ability)
                or ability.laws and c.interiors.assess(w.place, laws=ability.laws).missing_laws):
            return False
        if ability.functions:
            available = c.progression.available(w.person)
            if any(fn not in available or c.progression.available_since(w.person, fn) > w.when
                   for fn in ability.functions):
                return False
        return True

    def _support(self, body, reading):
        if body not in self._supports:
            return None
        c = self._session
        key, form = self._supports[body]
        w = c.arts.get(key)
        if (not c.arts.active(key) or c.people.owner(body) != w.person
                or len(c.people.body_history(body)) != form
                or c.atlas.position(body) != w.place or c.atlas.arrived(body) > w.when):
            return None
        art, method = c.arts.ability(w.ability), c.methods.get(w.ability)
        uses = ("invoke", "reinforce", w.ability, *method.channels, *art.functions,
                *art.traits, *art.senses, *art.expressions, *art.occupies)
        delay = _activation(method.activation, c.dao.profile(body, w.ability))
        if (set(reading.blocked).intersection(uses)
                or c.reading(c.atlas.place(w.place).world) < w.local + Fraction(delay, 60_000)
                or self._released_since(body, uses) > w.when
                or not self._intact(w, art)):
            return None
        return method

    def effects(self, body):
        r = self.assess(body)
        e = _effects(r)
        support = self._support(body, r)
        if support:
            return replace(e, force=e.force + support.force, guard=e.guard + support.guard)
        return e

    def reinforce(self, key, body, *, art, evidence, conditions=()):
        """Prepare one finite reinforcement from a measured combat method."""
        key, body, art, evidence = map(label, (key, body, art, evidence))
        c, conditions = self._session, _distinct(conditions)
        c.arts.ability(art)
        method = c.methods.get(art)
        if (method.duration <= method.activation or max(method.force, method.guard) <= 0
                or ("working", art) in c.methods._edges.get(body, {})):
            raise ValueError("establish one timed reinforcement with a distinct effect")
        if body in self._supports and c.arts.active(self._supports[body][0]):
            raise ValueError("end the current reinforcement first")
        use = c.methods.ready(body, "reinforce", art=art, conditions=conditions)
        if not any(n for _, n in use.costs):
            raise ValueError("reinforcement requires a paid use")
        first = len(c._journal)
        c.methods.commit(key, body, "reinforce", art=art, conditions=conditions,
                         target=body, result=evidence)
        self._supports[body] = key, len(c.people.body_history(body))
        self._log(first, "reinforce", key, body, art, evidence, conditions)
        return c.arts.get(key)

    def require(self, body, *uses):
        if self.tracked(body) and set(uses).intersection(self.assess(body).blocked):
            raise ValueError("accumulated trauma prevents this use")

    def check(self, body, costs):
        """Check the impaired outlet in addition to ordinary balance and release limits."""
        if self.tracked(body) and costs.get("qi", 0):
            outlet = self._session.reserves.get(body, "qi").outlet * _effects(self.assess(body)).outlet
            if costs["qi"] > outlet:
                raise ValueError("release exceeds the injured qi outlet")

    def brief(self, body):
        r = self.assess(body)
        yield "Integrity · " + " · ".join(f"{k.replace('_', ' ')} {getattr(r, k)}%"
                                         for k in _ASPECTS if getattr(r, k) is not None)
        if r.blocked:
            yield "Unavailable · " + ", ".join(r.blocked)
        e = _effects(r)
        if e.outlet != 1:
            yield f"Qi outlet · {100 * e.outlet}% of usual release"
        if body in self._supports:
            key, _ = self._supports[body]
            w = self._session.arts.get(key)
            if self._session.arts.active(key):
                state = "active" if self._support(body, r) else "unavailable"
                yield f"Reinforcement · {w.ability} · {state} · until local minute {w.until}"
        for incident in self._session.endurance.active(body):
            owner = self._session.people.owner(body)
            if scar := self._session.dao.obstruction(owner, incident):
                yield f"{incident} · cleanse Dao scar · severity {scar}"
            if needed := self._requirements.get((body, incident)):
                yield f"{incident} · repair requires {needed}"
        yield from self._session.regeneration.brief(body)
        for key, t in self._care.items():
            if t.patient == body and self._session.arts.active(key):
                yield f"{t.incident or t.lot} · {key} · review at local minute {t.due}"

    def losses(self, body, key):
        """Outstanding loads, detached from the ledger."""
        body, key = label(body), label(key)
        if key not in self._session.endurance.active(body):
            return {}
        return self._losses.get(body, {}).get(key, {}).copy()

    def measure(self, body, key, *, losses, evidence):
        """Add measured consequences to an existing unmeasured injury exactly once."""
        c, body, key, evidence = self._session, label(body), label(key), label(evidence)
        losses = _points(losses)
        if (key not in c.endurance.active(body) or key in self._losses.get(body, {})
                or not losses.keys() <= self._available(body).keys()):
            raise ValueError("assess an available aspect of a current unmeasured injury")
        self._losses.setdefault(body, {})[key] = losses
        self._log(len(c._journal), "measure", body, key, losses, evidence)
        return self.assess(body)

    def impair(self, impact):
        """Label an actual combat impact. Safe to call for absorbed and training hits."""
        if impact is None or not impact.injury:
            return
        if impact.severity not in _DEPTH:
            raise ValueError("identify the severity of an actual injury")
        evidence = f"{impact.severity} · {impact.kind} at {impact.zone}"
        incident = self._session.endurance.history(impact.body, impact.injury)[-1]
        if not incident.injury or incident.evidence != evidence or incident.injury.site != impact.zone:
            raise ValueError("the injury no longer matches the impact")
        losses = _damage(impact, self._available(impact.body))
        return self.measure(impact.body, impact.injury, losses=losses, evidence=evidence)

    def harm(self, body, key, *, losses, evidence, site, blocked=()):
        """An independently established event such as a broken world bond."""
        c, body, key, evidence = self._session, label(body), label(key), label(evidence)
        losses = _points(losses)
        if not losses.keys() <= self._available(body).keys():
            raise ValueError("this body lacks the affected structure")
        blocked = _distinct(blocked)
        function = "Impaired uses · " + ", ".join(blocked) if blocked else "Accumulating strain"
        injury = Injury(site, evidence, evidence, function, "Repeated harm can disable this use",
                        "Treat the affected structure", "Review before further use", blocked)
        first = len(c._journal)
        c.endurance.injure(body, key, injury, evidence=evidence)
        self._losses.setdefault(body, {})[key] = losses
        self._log(first, "harm", body, key, losses, evidence, injury.site, blocked)
        return self.assess(body)

    def prescribe(self, body, incident, *, function, evidence):
        """A specific loss can require more than a general remedy for its aspect."""
        body, incident, function, evidence = map(label, (body, incident, function, evidence))
        if not self.losses(body, incident):
            raise ValueError("identify a current measured injury")
        self._requirements[body, incident] = function
        self._log(len(self._session._journal), "prescribe", body, incident, function, evidence)

    def _suitable(self, patient, incident, art, *, stabilising=False):
        if not stabilising:
            self._session.regeneration._counter(patient, incident, art)
        requirement = self._requirements.get((patient, incident))
        if requirement and requirement not in self._session.arts.ability(art).functions:
            raise ValueError(f"this injury requires {requirement}")

    def _paid(self, art):
        c = self._session
        c.arts.ability(art)
        if art in self._remedies or art in self._refills or not any(c.arts._charges[art].values()):
            raise ValueError("give one treatment profile for a paid ability")

    def replenishment(self, art, pool, *, amount, yielded, duration, evidence):
        """One timed refinement from a real supply, including any loss to conversion."""
        art, pool, evidence = map(label, (art, pool, evidence))
        self._paid(art)
        amount = minutes(amount, "intake", positive=True)
        yielded = minutes(yielded, "yield", positive=True)
        duration = minutes(duration, "local refinement time", positive=True)
        if pool not in ("stamina", "qi") or yielded > amount:
            raise ValueError("refine at most the available input into stamina or qi")
        self._refills[art] = Replenishment(pool, amount, yielded, duration)
        self._log(len(self._session._journal), "replenishment", art, pool, amount, yielded,
                  duration, evidence)

    def _supply(self, patient, lot, source):
        c = self._session
        store = c.reserves.get(patient, source.pool)
        if store.innate or store.amount == store.capacity:
            raise ValueError("the receiving reserve must be replenishable and have room")
        if c.reserves.remaining(patient, lot) < source.amount:
            raise ValueError("insufficient intake remains for this refinement")
        if source.pool == "qi":
            c.endurance.require(patient, "refine")

    def remedy(self, art, *, repairs, duration, evidence):
        """Describe one paid application of a previously defined restorative ability."""
        c, art, evidence = self._session, label(art), label(evidence)
        repairs = _points(repairs)
        duration = minutes(duration, "local treatment time", positive=True)
        self._paid(art)
        self._remedies[art] = repairs, duration
        self._log(len(c._journal), "remedy", art, repairs, duration, evidence)

    def begin(self, key, healer, patient, incident="", *, art, evidence, conditions=(),
              lot="", consequence=None):
        """Pay once, then let the campaign clock handle interruptions and other events."""
        key, healer, patient, art, evidence = map(label, (key, healer, patient, art, evidence))
        c, conditions = self._session, _distinct(conditions)
        if consequence is not None:
            consequence = label(consequence)
        if art in self._refills and incident == "":
            lot = label(lot)
            self._supply(patient, lot, self._refills[art])
            duration = self._refills[art].duration
            revision = 0
        elif art in self._remedies and lot == "":
            incident = label(incident)
            repairs, duration = self._remedies[art]
            if not repairs.keys() & self.losses(patient, incident).keys():
                raise ValueError("the remedy cannot repair the remaining damage")
            self._suitable(patient, incident, art)
            revision = len(c.endurance.history(patient, incident))
        else:
            raise ValueError("match the restorative art to one injury or intake lot")
        c.reserves._body(patient)
        c.reserves._body(healer)
        site = c.atlas.position(patient)
        c.harvest._present(patient, site)
        c.harvest._present(healer, site)
        c.endurance.require(healer, *dict.fromkeys(("invoke", art)))
        for past, t in self._care.items():
            if c.arts.active(past) and (c.arts.get(past).body == healer
                                       or (t.patient, t.incident) == (patient, incident)):
                raise ValueError("finish or interrupt the current treatment")
        if c.regeneration.busy(patient, incident) or c.regeneration.busy(healer):
            raise ValueError("finish or interrupt the current regeneration")
        first = len(c._journal)
        w = c.arts.invoke(key, art, healer, target=patient, result=evidence,
                          conditions=conditions, consequence=consequence)
        care = Treatment(patient, incident, w.local + duration, revision, c.people.owner(patient),
                         len(c.people.body_history(patient)), len(c.people.body_history(healer)), lot)
        self._care[key] = care
        self._log(first, "begin", key, healer, patient, incident, art, evidence,
                  conditions, consequence, lot)
        return care

    def finish(self, key, *, evidence):
        """Recheck support and complete only the work the paid ability could perform."""
        c, key, evidence = self._session, label(key), label(evidence)
        t, w = self._care[key], c.arts.get(key)
        patient, incident = t.patient, t.incident
        if not c.arts.active(key):
            raise ValueError("this treatment ended or was interrupted")
        if c.reading(c.atlas.place(w.place).world) < t.due:
            raise ValueError("the treatment needs more local time")
        for body, owner, form in ((patient, t.owner, t.patient_form), (w.body, w.person, t.healer_form)):
            c.reserves._body(body)
            c.harvest._present(body, w.place)
            if (c.people.owner(body) != owner or len(c.people.body_history(body)) != form
                    or c.atlas.arrived(body) > w.when):
                raise ValueError("review the changed patient, practitioner or place")
        ability = c.arts.ability(w.ability)
        uses = tuple(dict.fromkeys(("invoke", w.ability, ability.action, *ability.functions,
                                    *ability.traits, *ability.senses, *ability.expressions,
                                    *ability.occupies)))
        if (c.endurance.usable_since(w.body, *uses) > w.when
                or not self._intact(w, ability)):
            raise ValueError("restore the practitioner's working conditions and reassess")
        if t.lot:
            source = self._refills[w.ability]
            self._supply(patient, t.lot, source)
            if source.pool == "qi" and c.endurance.usable_since(patient, "refine") > w.when:
                raise ValueError("the patient's refinement was interrupted")
            first = len(c._journal)
            c.reserves.refine(patient, t.lot, source.pool, source.amount,
                              method=evidence, yielded=source.yielded)
            c.arts.end(key, reason=evidence)
            self._log(first, "finish", key, evidence)
            return self.assess(patient)
        self._suitable(patient, incident, w.ability)
        history = c.endurance.history(patient, incident)
        if len(history) != t.revision or history[-1].injury is None:
            raise ValueError("the injury changed during treatment")
        repairs, _ = self._remedies[w.ability]
        first = len(c._journal)
        c.arts.end(key, reason=evidence)
        self._restore(patient, incident, repairs, evidence)
        self._log(first, "finish", key, evidence)
        return self.assess(patient)

    def _restore(self, patient, incident, repairs, evidence, *, functional=False):
        """A paid treatment or recovery pulse revises this one existing injury."""
        c = self._session
        prior = self.losses(patient, incident)
        remaining = {k: n - repairs.get(k, 0) for k, n in prior.items() if n > repairs.get(k, 0)}
        wound = None
        if remaining:
            old = c.endurance.history(patient, incident)[-1].injury
            cleared = prior.keys() - remaining.keys()
            restored = set(functions(old.site)) if functional else set()
            if "physical" in cleared:
                restored.update(("grip", "left grip", "right grip", "step", "balance"))
            if "meridians" in cleared:
                restored.update(("invoke", "refine"))
            if "spirit" in cleared:
                restored.add("concentration")
            blocked = tuple(u for u in old.blocked if u not in restored)
            function = "Still impaired · " + ", ".join(blocked or tuple(remaining))
            wound = replace(old, blocked=blocked, function=function, sign=evidence)
        old_uses = self.assess(patient).blocked if remaining else ()
        c.endurance.reassess(patient, incident, wound, evidence=evidence)
        self._losses[patient][incident] = remaining
        c.regeneration._marks.pop((patient, incident), None)
        if not remaining:
            c.regeneration._stable.discard((patient, incident))
        if old_uses:
            self._record_relief(patient, old_uses)

    def _replay(self, event):
        match event:
            case ["measure", body, key, losses, evidence]:
                self.measure(body, key, losses=losses, evidence=evidence)
            case ["harm", body, key, losses, evidence, site, blocked]:
                self.harm(body, key, losses=losses, evidence=evidence, site=site, blocked=blocked)
            case ["prescribe", body, incident, function, evidence]:
                self.prescribe(body, incident, function=function, evidence=evidence)
            case ["remedy", art, repairs, duration, evidence]:
                self.remedy(art, repairs=repairs, duration=_exact(duration), evidence=evidence)
            case ["reinforce", key, body, art, evidence, conditions]:
                self.reinforce(key, body, art=art, evidence=evidence, conditions=conditions)
            case ["replenishment", art, pool, amount, yielded, duration, evidence]:
                self.replenishment(art, pool, amount=_exact(amount), yielded=_exact(yielded),
                                   duration=_exact(duration), evidence=evidence)
            case ["begin", key, healer, patient, incident, art, evidence, conditions, consequence, lot]:
                self.begin(key, healer, patient, incident, art=art, evidence=evidence,
                           conditions=conditions, consequence=consequence, lot=lot)
            case ["finish", key, evidence]:
                self.finish(key, evidence=evidence)
            case _:
                raise ValueError("unknown integrity event")
