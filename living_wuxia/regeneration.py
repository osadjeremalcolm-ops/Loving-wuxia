"""Paid self-repair on the patient's local clock, including during combat."""

from dataclasses import dataclass, replace
from fractions import Fraction

from .geography import label
from .integrity import _ASPECTS
from .intervals import Turning
from .training import _distinct

# Local seconds for one pulse. The upper ranks still have to defend the body.
_SECONDS = (0, 3600, 1800, 900, 300, 120, 60, 30, 15, 8, 4, 2, 1)
_FLESH = ("physical", "vitality")


@dataclass(frozen=True, slots=True)
class Pulse:
    body: str
    incident: str
    costs: tuple
    repairs: tuple
    world: str
    due: Fraction
    when: Fraction
    art: str
    expressions: tuple
    uses: tuple
    stamp: tuple
    rebuilding: bool


class Regeneration:
    def __init__(self, session):
        self._session = session
        self._pulses = {}
        self._limbs = set()

    def _log(self, first, *event):
        self._session._journal[first:] = [["regeneration", *event]]

    @property
    def active(self):
        return bool(self._pulses)

    def busy(self, body, incident=None):
        return any(p.body == body and (incident is None or incident == p.incident)
                   for p in self._pulses.values())

    def get(self, key):
        return self._pulses[label(key)]

    def brief(self, body):
        if not self.busy(body):
            for incident in self._session.endurance.active(body):
                try:
                    offer = self.quote(body, incident)
                except (KeyError, ValueError):
                    continue
                duration = (offer.due - self._session.reading(offer.world)) * 60
                cost = ", ".join(f"{n} {pool}" for pool, n in offer.costs)
                yield f"Possible repair · {incident} · {duration}s · {cost}"
        for key, pulse in self._pulses.items():
            if pulse.body == body:
                mode = "Rebuilding" if pulse.rebuilding else "Regenerating"
                yield (f"{mode} · {pulse.incident} · {key} · review at local minute "
                       f"{pulse.due} · paid " + ", ".join(f"{n} {pool}" for pool, n in pulse.costs))

    def sever(self, body, incident, *, function, evidence, disabled=()):
        """Only the keeper can establish an actual loss of anatomy."""
        body, incident, function, evidence = map(label, (body, incident, function, evidence))
        c = self._session
        disabled = _distinct(disabled)
        prior = c.integrity._requirements.get((body, incident))
        if ((body, incident) in self._limbs or prior and prior != function
                or c.integrity.losses(body, incident).get("physical", 0) < 26):
            raise ValueError("identify a serious physical injury and its reconstruction function")
        wound = c.endurance.active(body)[incident]
        blocked = tuple(dict.fromkeys((*wound.blocked, *disabled)))
        if not blocked:
            raise ValueError("identify the lost bodily functions")
        first = len(c._journal)
        revised = replace(wound, sign=evidence, blocked=blocked,
                          function="Impaired uses · " + ", ".join(blocked))
        c.endurance.reassess(body, incident, revised, evidence=evidence)
        c.integrity.prescribe(body, incident, function=function, evidence=evidence)
        self._limbs.add((body, incident))
        self._log(first, "sever", body, incident, function, evidence, disabled)

    def _stamp(self, body, incident, art, expressions, uses):
        """Change of vessel, training, inheritance or another hit at the site interrupts."""
        c = self._session
        wound = c.endurance.history(body, incident)
        if wound[-1].injury is None:
            raise ValueError("the injury was already cleared")
        site = wound[-1].injury.site.casefold()
        hits = sum(1 for (b, _), records in c.endurance._injuries.items()
                   if b == body and records[0].injury.site.casefold() == site)
        gifts = tuple((k, len(c.gifts.history(k))) for k in c.gifts.held(body)
                      if set(expressions).intersection(c.gifts._available(k))) if expressions else ()
        learned = len(c.arts.history(c.people.owner(body), art)) if art else 0
        seals = sum(1 for effect in c.progression._influences.values()
                    if effect.person == c.people.owner(body) and effect.kind == "seal"
                    and not set(uses).isdisjoint(effect.functions))
        return (c.energy._stamp(body), len(wound), hits, learned, gifts, seals,
                c.integrity._requirements.get((body, incident)))

    def quote(self, body, incident, *, art="", gift="", layers=_FLESH, conditions=()):
        """Choose natural repair, a known art, or a currently expressed bodily gift."""
        c = self._session
        body, incident = c.reserves._body(body), label(incident)
        layers, conditions = _distinct(layers), _distinct(conditions)
        art = label(art) if art != "" else ""
        gift = label(gift) if gift != "" else ""
        if (art and gift) or not set(layers) <= _ASPECTS.keys():
            raise ValueError("choose one source and established layers")
        owner = c.people.owner(body)
        rank = c.progression.get(owner).rank
        site = c.atlas.position(body)
        c.harvest._present(body, site)
        if rank < 1 or not set(layers) <= c.integrity._available(body).keys():
            raise ValueError("the current body cannot support this repair")
        if self.busy(body) or any(c.arts.active(k) and (c.arts.get(k).body == body or
                (t.patient, t.incident) == (body, incident)) for k, t in c.integrity._care.items()):
            raise ValueError("finish or interrupt the current treatment")
        losses = c.integrity.losses(body, incident)
        rebuilding = (body, incident) in self._limbs and "physical" in losses
        need = c.integrity._requirements.get((body, incident))
        uses = ["regenerate"]
        expressions = ()
        if art:
            if art in c.integrity._refills:
                raise ValueError("use a restorative method for structural injury")
            c.expressions.require_context(body, art)
            a = c.arts.ability(art)
            c.integrity._suitable(body, incident, art)
            expressions = a.expressions
            uses.extend(("invoke", "concentration", art, a.action, *a.functions, *a.senses,
                         *a.traits, *a.expressions, *a.occupies))
        elif gift:
            if gift not in c.gifts.expressions(body) or need and need != gift:
                raise ValueError("the required regenerative gift is unavailable")
            expressions = (gift,)
            uses.append(gift)
        elif need or not set(layers) <= set(_FLESH):
            raise ValueError("identify a specialised method or live gift")
        else:
            uses.append("concentration")
        deep = rebuilding or bool(set(layers) - set(_FLESH))
        if rank == 1:
            pool, amount = "stamina", 1
        else:
            if not c.energy.tracked(body):
                raise ValueError("measure the body's refined qi before pricing regeneration")
            uses.extend(("circulate", *c.energy._bodies[body][1]))
            pool = "qi"
            amount = c.energy.cost(body, "signature" if deep else "defence")
        uses = tuple(dict.fromkeys(uses))
        c.endurance.require(body, *uses)
        if c.progression.sealed(owner, *uses):
            raise ValueError("the repair mechanism is sealed")
        # An established treatment keeps its own limits even during a fight.
        caps, minimum = c.integrity._remedies.get(art, (None, 0))
        repairs = tuple((k, min(losses[k], rank + 2, caps[k] if caps else 100))
                        for k in layers if k in losses and (not caps or k in caps))
        if not repairs:
            raise ValueError("target a measured injury with recoverable losses")
        costs = {pool: amount}
        if art:
            costs[pool] = max(amount, c.arts._charges[art].get(pool, 0))
            check = c.arts.assess(art, body, conditions=conditions, costs=costs)
            if not check.possible:
                raise ValueError(f"unavailable repair · {check.missing or check.occupied or check.shortage}")
            costs = dict(check.costs)
        else:
            c.reserves.check(body, costs)
        seconds = _SECONDS[rank] if rank <= 12 else Fraction(1, rank - 11)
        world = c.atlas.place(site).world
        due = c.reading(world) + max(minimum, Fraction(seconds, 60) * (3 if deep else 1))
        stamp = self._stamp(body, incident, art, expressions, uses)
        return Pulse(body, incident, tuple(costs.items()), repairs, world, due, c.now, art,
                     expressions, uses, stamp, rebuilding)

    def begin(self, key, body, incident, *, evidence, art="", gift="", layers=_FLESH, conditions=()):
        """Pay one instalment. The next due turning offers a decision during an exchange."""
        c, key, evidence = self._session, label(key), label(evidence)
        if key in c.intervals._turnings or c.simulation._reserved(key) or key in c.arts._works:
            raise ValueError("select a fresh pulse key")
        layers, conditions = _distinct(layers), _distinct(conditions)
        p = self.quote(body, incident, art=art, gift=gift, layers=layers, conditions=conditions)
        first = len(c._journal)
        if p.art:
            c.arts.invoke(key, p.art, p.body, target=p.body, result=evidence,
                          conditions=conditions, costs=dict(p.costs))
        else:
            c.reserves.spend(p.body, dict(p.costs), reason=evidence)
        c.intervals.schedule(key, Turning(p.world, p.due, evidence, "Is the repair still supported?"))
        self._pulses[key] = p
        self._log(first, "begin", key, p.body, p.incident, evidence, p.art, gift, layers, conditions)
        return p

    def _close(self, key, reason):
        c, p = self._session, self._pulses.pop(key)
        if p.art and c.arts.active(key):
            c.arts.end(key, reason=reason)
        at = c.intervals.next_at(key)
        if at is not None:
            if at > c.reading(p.world):
                c.intervals.withdraw(key, reason=reason)
            else:
                c.intervals.resolve(key, reason)

    def interrupt(self, key, *, reason):
        key, reason = label(key), label(reason)
        first = len(self._session._journal)
        self._close(key, reason)
        self._log(first, "interrupt", key, reason)

    def finish(self, key, *, evidence):
        """The completed pulse can clear only what was supported for its entire duration."""
        c, key, evidence = self._session, label(key), label(evidence)
        p = self.get(key)
        if c.reading(p.world) < p.due or c.intervals.next_at(key) != p.due:
            raise ValueError("settle a due regeneration pulse")
        c.harvest._present(p.body, c.atlas.position(p.body))
        if c.endurance.usable_since(p.body, *p.uses) > p.when:
            raise ValueError("the repair was interrupted")
        if p.art:
            ability = c.arts.ability(p.art)
            if not c.arts.active(key) or not c.integrity._intact(c.arts.get(key), ability):
                raise ValueError("the restorative technique is no longer sustained")
        if "circulate" in p.uses and not c.energy.profile(p.body).circulation:
            raise ValueError("circulation through the repair site has ceased")
        if self._stamp(p.body, p.incident, p.art, p.expressions, p.uses) != p.stamp:
            raise ValueError("the patient, support or wound changed during repair")
        first = len(c._journal)
        self._close(key, evidence)
        c.integrity._restore(p.body, p.incident, dict(p.repairs), evidence)
        self._log(first, "finish", key, evidence)
        return c.integrity.assess(p.body)

    def _replay(self, event):
        match event:
            case ["sever", body, incident, function, evidence, disabled]:
                self.sever(body, incident, function=function, evidence=evidence, disabled=disabled)
            case ["begin", key, body, incident, evidence, art, gift, layers, conditions]:
                self.begin(key, body, incident, evidence=evidence, art=art, gift=gift,
                           layers=layers, conditions=conditions)
            case ["finish", key, evidence]:
                self.finish(key, evidence=evidence)
            case ["interrupt", key, reason]:
                self.interrupt(key, reason=reason)
            case _:
                raise ValueError("unknown regeneration event")
