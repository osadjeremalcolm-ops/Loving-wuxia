"""Paid self-repair on the patient's local clock, including during combat."""

from dataclasses import dataclass, replace
from fractions import Fraction

from .geography import label
from .integrity import _ASPECTS
from .intervals import Turning
from .training import _distinct
from .trauma import Brace, functions, overlaps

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
    mode: str = "complete"
    legacy: bool = False


class Regeneration:
    def __init__(self, session):
        self._session = session
        self._pulses = {}
        self._limbs = set()
        self._braces = {}
        self._disruptors = {}
        self._marks = {}
        self._stable = set()

    def _log(self, first, *event):
        self._session._journal[first:] = [["regeneration", *event]]

    def _record(self, first, *event):
        self._session._journal[first:] = [["trauma", *event]]

    def disruptive(self, art, *, counter, evidence, layers=tuple(_ASPECTS)):
        """A new wound from this method carries an obstruction to ordinary repair."""
        art, counter, evidence = map(label, (art, counter, evidence))
        c, layers = self._session, _distinct(layers)
        if (art in self._disruptors or art not in c.methods._methods
                or not layers or not set(layers) <= _ASPECTS.keys()):
            raise ValueError("choose a fresh measured method and affected layers")
        self._disruptors[art] = counter, layers
        self._record(len(c._journal), "disruptive", art, counter, evidence, layers)

    def _counter(self, body, incident, art="", gift=""):
        mark = self._marks.get((body, incident))
        if mark:
            counter, _ = self._disruptors[mark]
            powers = self._session.arts.ability(art).functions if art else ()
            if counter != gift and counter != art and counter not in powers:
                raise ValueError(f"{mark} obstructs repair until treated with {counter}")

    def _strain(self, body, incident, layer, evidence):
        """Revise the existing incident once. Its blocked functions stay local."""
        c = self._session
        key = body, incident
        injury = c.endurance.active(body)[incident]
        losses = c.integrity.losses(body, incident)
        blocked = injury.blocked
        if key in self._stable:
            self._stable.remove(key)
            evidence = "Stabilisation spent · " + evidence
        else:
            losses[layer] = min(100, losses[layer] + 3)
            c.integrity._losses[body][incident] = losses
            if layer == "physical" and losses[layer] >= 12:
                blocked = tuple(dict.fromkeys((*blocked, *functions(injury.site))))
        reason = "Impaired uses · " + ", ".join(blocked) if blocked else injury.function
        c.endurance.reassess(body, incident, replace(injury, sign=evidence, blocked=blocked,
                              function=reason), evidence=evidence)

    def trauma(self, impact, art):
        """Commit once inside a resolved attrition exchange, never during its preview."""
        body, incident = impact.body, impact.injury
        c = self._session
        losses = c.integrity.losses(body, incident)
        if not losses:
            return
        if art in self._disruptors and losses.keys() & set(self._disruptors[art][1]):
            self._marks[body, incident] = art
        # Charge only the most vulnerable common site, breaking ties in
        # favour of the newest injury. This lets repeated grazes build up.
        candidates = []
        for prior, injury in reversed(c.endurance.active(body).items()):
            if prior != incident and overlaps(injury.site, impact.zone):
                old = c.integrity.losses(body, prior)
                candidates.extend((old[k], k, prior) for k in sorted(old.keys() & losses.keys()))
        if candidates:
            _, layer, prior = max(candidates, key=lambda row: row[0])
            self._strain(body, prior, layer, "Struck again · " + incident)

    def _usable(self, body, brace):
        c = self._session
        past = c.endurance.history(body, brace.incident)
        remaining = c.integrity.assess(body)
        return (len(past) == brace.revision and len(c.people.body_history(body)) == brace.form
                and remaining.physical > 0
                and not any(k != brace.incident and set(brace.uses).intersection(w.blocked)
                            for k, w in c.endurance.active(body).items()))

    def force(self, encounter, body, incident, *, use, evidence):
        """Fund one otherwise blocked grip or step at the risk of further injury."""
        encounter, body, incident, use, evidence = map(label, (encounter, body, incident, use, evidence))
        c = self._session
        f = c.combat._live(encounter)
        wound = c.endurance.active(body)[incident]
        uses = tuple(u for u in functions(wound.site) if u in wound.blocked)
        brace = Brace(incident, uses, len(c.endurance.history(body, incident)),
                      len(c.people.body_history(body)))
        prior = self._braces.get((encounter, body))
        if (not f.attrition or c.turns.current() or f.positions[body].status != "engaged"
                or f.positions[body].bound_by or use not in uses or (body, incident) in self._limbs
                or not 0 < c.integrity.losses(body, incident).get("physical", 0) < 55
                or not self._usable(body, brace) or prior and self._usable(body, prior)):
            raise ValueError("identify one impaired, present limb before the exchange")
        rank = c.methods.profile(body).rank
        if rank < 1 or (rank > 16 and not f.authority):
            raise ValueError("establish a working support for the exertion")
        c.endurance.require(body, "combat", "exertion")
        if c.progression.sealed(c.people.owner(body), *uses):
            raise ValueError("a sealed use cannot be forced")
        costs = {"stamina": 2} if rank == 1 else {"qi": c.energy.cost(body, "defence")}
        first = len(c._journal)
        c.reserves.spend(body, costs, reason=evidence)
        self._braces[encounter, body] = brace
        self._record(first, "force", encounter, body, incident, use, evidence)
        return costs

    def check_use(self, fight, body, uses):
        """Scope the exception to the paid limb and this fight's movement checks."""
        c = self._session
        brace = self._braces.get((fight.key, body))
        if (brace and self._usable(body, brace) and
                not c.progression.sealed(c.people.owner(body), *brace.uses)):
            uses = tuple(u for u in uses if u not in brace.uses)
        c.endurance.require(body, *uses)

    def exert(self, encounter, body, move):
        """Consume once on a committed active exchange, including a miss."""
        from .combat_resolution import PASSIVE, required_uses
        if move.tactic in PASSIVE:
            return
        brace = self._braces.pop((encounter, body), None)
        if brace and self._usable(body, brace):
            hand = self._session.combat.get(encounter).positions[body].entrant.hand
            if set(brace.uses).intersection(required_uses(move, hand)):
                self._strain(body, brace.incident, "physical", "Forced exertion · " + move.intent)

    @property
    def active(self):
        return bool(self._pulses)

    def busy(self, body, incident=None):
        return any(p.body == body and (incident is None or incident == p.incident)
                   for p in self._pulses.values())

    def get(self, key):
        return self._pulses[label(key)]

    def brief(self, body):
        for incident in self._session.endurance.active(body):
            if mark := self._marks.get((body, incident)):
                yield f"{incident} · {mark} blocks repair · counter with {self._disruptors[mark][0]}"
            if (body, incident) in self._stable:
                yield f"{incident} · stabilised against one aggravation"
        for (fight, who), brace in self._braces.items():
            if (who == body and not self._session.combat.get(fight).closed
                    and self._usable(body, brace)):
                yield f"{brace.incident} · forced {', '.join(brace.uses)} for next action in {fight}"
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
                if pulse.mode != "complete":
                    mode = pulse.mode.capitalize()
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

    def _stamp(self, body, incident, art, expressions, uses, legacy):
        """Change of vessel, training, inheritance or another hit at the site interrupts."""
        c = self._session
        wound = c.endurance.history(body, incident)
        if wound[-1].injury is None:
            raise ValueError("the injury was already cleared")
        site = wound[-1].injury.site.casefold()
        hits = sum(1 for (b, _), records in c.endurance._injuries.items()
                   if b == body and (records[0].injury.site.casefold() == site if legacy
                                     else overlaps(records[0].injury.site, site)))
        gifts = tuple((k, len(c.gifts.history(k))) for k in c.gifts.held(body)
                      if set(expressions).intersection(c.gifts._available(k))) if expressions else ()
        learned = len(c.arts.history(c.people.owner(body), art)) if art else 0
        seals = sum(1 for effect in c.progression._influences.values()
                    if effect.person == c.people.owner(body) and effect.kind == "seal"
                    and not set(uses).isdisjoint(effect.functions))
        return (c.energy._stamp(body), len(wound), hits, learned, gifts, seals,
                c.integrity._requirements.get((body, incident)))

    def quote(self, body, incident, *, art="", gift="", layers=_FLESH, conditions=(),
              mode="complete", _legacy=False):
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
        if mode not in ("stabilise", "functional", "complete") or _legacy and mode != "complete":
            raise ValueError("choose stabilise, functional or complete repair")
        if mode != "stabilise" and not art:
            self._counter(body, incident, gift=gift)
        if mode == "stabilise" and (body, incident) in self._stable:
            raise ValueError("the injury has already been stabilised")
        rebuilding = (body, incident) in self._limbs and "physical" in losses
        need = c.integrity._requirements.get((body, incident))
        uses = ["regenerate"]
        expressions = ()
        if art:
            if art in c.integrity._refills:
                raise ValueError("use a restorative method for structural injury")
            c.expressions.require_context(body, art)
            a = c.arts.ability(art)
            c.integrity._suitable(body, incident, art, stabilising=mode == "stabilise")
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
        factor = {"complete": 1, "functional": Fraction(1, 2), "stabilise": Fraction(1, 4)}[mode]
        if mode == "functional":
            wound = c.endurance.active(body)[incident]
            restored = min(dict(repairs).get("physical", 0), max(1, (rank + 2) // 2))
            if (rebuilding or not restored or losses["physical"] - restored > 12
                    or not set(functions(wound.site)).intersection(wound.blocked)):
                raise ValueError("reduce the injury enough to recover its local function")
            repairs = (("physical", restored),)
        elif mode == "stabilise":
            repairs = ()
        costs = {pool: amount * factor}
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
        due = c.reading(world) + max(minimum, Fraction(seconds, 60) * (3 if deep else 1) * factor)
        stamp = self._stamp(body, incident, art, expressions, uses, _legacy)
        return Pulse(body, incident, tuple(costs.items()), repairs, world, due, c.now, art,
                     expressions, uses, stamp, rebuilding, mode, _legacy)

    def begin(self, key, body, incident, *, evidence, art="", gift="", layers=_FLESH, conditions=(),
              mode="complete", _legacy=False):
        """Pay one instalment. The next due turning offers a decision during an exchange."""
        c, key, evidence = self._session, label(key), label(evidence)
        if key in c.intervals._turnings or c.simulation._reserved(key) or key in c.arts._works:
            raise ValueError("select a fresh pulse key")
        layers, conditions = _distinct(layers), _distinct(conditions)
        p = self.quote(body, incident, art=art, gift=gift, layers=layers, conditions=conditions,
                       mode=mode, _legacy=_legacy)
        first = len(c._journal)
        if p.art:
            c.arts.invoke(key, p.art, p.body, target=p.body, result=evidence,
                          conditions=conditions, costs=dict(p.costs))
        else:
            c.reserves.spend(p.body, dict(p.costs), reason=evidence)
        c.intervals.schedule(key, Turning(p.world, p.due, evidence, "Is the repair still supported?"))
        self._pulses[key] = p
        args = key, p.body, p.incident, evidence, p.art, gift, layers, conditions
        if _legacy:
            self._log(first, "begin", *args)
        else:
            self._record(first, "mend", *args, mode)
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
        if self._stamp(p.body, p.incident, p.art, p.expressions, p.uses, p.legacy) != p.stamp:
            raise ValueError("the patient, support or wound changed during repair")
        first = len(c._journal)
        self._close(key, evidence)
        if p.mode == "stabilise":
            self._stable.add((p.body, p.incident))
        else:
            c.integrity._restore(p.body, p.incident, dict(p.repairs), evidence,
                                 functional=p.mode == "functional")
        self._log(first, "finish", key, evidence)
        return c.integrity.assess(p.body)

    def _replay(self, event):
        match event:
            case ["sever", body, incident, function, evidence, disabled]:
                self.sever(body, incident, function=function, evidence=evidence, disabled=disabled)
            case ["begin", key, body, incident, evidence, art, gift, layers, conditions]:
                self.begin(key, body, incident, evidence=evidence, art=art, gift=gift,
                           layers=layers, conditions=conditions, _legacy=True)
            case ["mend", key, body, incident, evidence, art, gift, layers, conditions, mode]:
                self.begin(key, body, incident, evidence=evidence, art=art, gift=gift,
                           layers=layers, conditions=conditions, mode=mode)
            case ["disruptive", art, counter, evidence, layers]:
                self.disruptive(art, counter=counter, evidence=evidence, layers=layers)
            case ["force", encounter, body, incident, use, evidence]:
                self.force(encounter, body, incident, use=use, evidence=evidence)
            case ["finish", key, evidence]:
                self.finish(key, evidence=evidence)
            case ["interrupt", key, reason]:
                self.interrupt(key, reason=reason)
            case _:
                raise ValueError("unknown regeneration event")
