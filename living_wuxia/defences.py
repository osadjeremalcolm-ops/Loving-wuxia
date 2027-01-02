"""Finite defences over an existing body, its own clock and a particular encounter."""

from dataclasses import dataclass, replace
from fractions import Fraction

from .geography import label

_PHYSICAL = ("blunt", "pierce", "slash")
_LAYERS = {"brace": (1, _PHYSICAL),
           "mantle": (2, (*_PHYSICAL, "internal", "elemental", "meridian")),
           "spirit": (3, ("mental", "spiritual", "meridian", "dao")),
           "domain": (11, ("elemental", "spatial", "dao", "spiritual")),
           "anchor": (17, ("causal", "dao", "spatial", "spiritual", "mental"))}


@dataclass(frozen=True, slots=True)
class Ward:
    layer: str
    pool: str
    price: Fraction
    remaining: int
    limit: int
    until: Fraction
    stamp: tuple
    working: str
    function: str
    evidence: str


class Defences:
    """One prepaid protection per combatant. No hidden spending on the player's behalf."""

    def __init__(self, session):
        self._session = session
        self._wards = {}
        self._ready = {}

    def _stamp(self, body):
        c = self._session
        return c.methods._form(body), c.atlas.position(body), c.atlas.arrived(body)

    def _support(self, body, layer, working, function):
        c = self._session
        if layer == "brace":
            c.endurance.require(body, "balance", "combat")
        else:
            c.endurance.require(body, "circulate", "reinforce")
            if c.progression.sealed(c.people.owner(body), "circulate"):
                raise ValueError("the ward has lost its circulation")
        if working:
            w = c.arts.get(working)
            field = c.expressions.field(working)
            if (not field or not field[0] or w.body != body or w.place != c.atlas.position(body)
                    or w.person != c.people.owner(body) or c.dao.missing(body, w.ability)):
                raise ValueError("name a live anchored domain of this practitioner")
            c.endurance.require(body, "domain", w.ability)
        if function:
            if function not in c.progression.available(c.people.owner(body)):
                raise ValueError("identify the retained function carrying this anchor")
            c.endurance.require(body, "authority", function)

    def active(self, encounter, body):
        w = self._wards.get((encounter, body))
        if not w or not w.remaining:
            return None
        c = self._session
        f = c.combat.get(encounter)
        if (f.closed or f.positions[body].status != "engaged" or self._stamp(body) != w.stamp
                or c.reading(c.atlas.place(f.site).world) >= w.until):
            return None
        try:
            self._support(body, w.layer, w.working, w.function)
        except (ValueError, KeyError):
            return None
        return w

    def quote(self, encounter, body, layer, *, evidence, working="", function=""):
        c = self._session
        f = c.combat._live(encounter)
        body, layer, evidence = map(label, (body, layer, evidence))
        if layer not in _LAYERS or (layer == "domain") != bool(working) or (layer == "anchor") != bool(function):
            raise ValueError("choose a defence and identify its actual support")
        working, function = (label(v) if v != "" else "" for v in (working, function))
        pos = f.positions[body]
        if (not f.enduring or pos.status != "engaged" or pos.bound_by
                or c.people.owner(body) != f.owners[body] or c.turns.current()
                or (f.history and f.history[-1].exposed)):
            raise ValueError("prepare between exchanges with a free participant")
        c.harvest._present(body, f.site)
        rank = c.methods.profile(body).rank
        if rank < _LAYERS[layer][0] or rank > 16 and not f.authority:
            raise ValueError("establish the relevant attainment and connection")
        now = c.reading(c.atlas.place(f.site).world)
        if self.active(encounter, body) or now < self._ready.get((encounter, body), 0):
            raise ValueError("a ward is still standing or its circulation has not settled")
        c.endurance.require(body, "combat")
        self._support(body, layer, working, function)
        if layer == "brace":
            pool = "stamina"
            price = c.reserves.get(body, pool).capacity / 20
            strength, limit, seconds = 3, 2, 10
        else:
            c.energy._settled(body)
            if not c.energy.tracked(body):
                raise ValueError("measure the body's circulating qi before raising a ward")
            pool = "qi"
            price = c.energy.cost(body, "defence", factor=4 if rank >= 5 else 1)
            strength = 4 + rank // 2
            limit = 2 + rank // 4
            seconds = 10 * rank
            if layer in ("domain", "anchor"):
                strength += 4
                limit += 2
                price *= 2
        if not price:
            raise ValueError("a defence requires a usable reserve")
        c.reserves.check(body, {pool: price})
        c.protection.check_release(body, {pool: price})
        until = now + Fraction(seconds, 60)
        if working and (end := c.arts.get(working).until) is not None:
            until = min(until, end)
        return Ward(layer, pool, price, strength, limit, until, self._stamp(body),
                    working, function, evidence)

    def raise_ward(self, encounter, body, layer, *, evidence, working="", function=""):
        """Commit once, with a one-second minimum between successive preparations."""
        w = self.quote(encounter, body, layer, evidence=evidence, working=working, function=function)
        c = self._session
        first = len(c._journal)
        c.reserves.spend(body, {w.pool: w.price}, reason=w.evidence)
        c.protection._released(body, {w.pool: w.price})
        self._wards[encounter, body] = w
        world = c.atlas.place(c.atlas.position(body)).world
        self._ready[encounter, body] = c.reading(world) + Fraction(1, 60)
        c._journal[first:] = [["defence", "raise", encounter, body, w.layer, w.evidence,
                               w.working, w.function]]
        return w

    def _available(self, fight, body, kind):
        w = self.active(fight.key, body)
        if w and kind in _LAYERS[w.layer][1]:
            return min(w.remaining, w.limit)
        return 0

    def _absorb(self, fight, body, kind, depth):
        """Only a real penetrating impact draws down the ward, never a preview or miss."""
        amount = min(max(0, depth), self._available(fight, body, kind))
        if amount:
            k = fight.key, body
            w = self._wards[k]
            self._wards[k] = replace(w, remaining=w.remaining - amount)
        return amount

    def brief(self, fight, body):
        if w := self.active(fight.key, body):
            yield (f"Ward · {w.layer} · {w.remaining} left · {w.limit} per hit · "
                   f"until local minute {w.until} · {w.evidence}")
        elif fight.positions[body].status == "engaged":
            options = []
            for layer in ("brace", "mantle", "spirit"):
                try:
                    w = self.quote(fight.key, body, layer, evidence="Keeper estimate")
                except (KeyError, ValueError):
                    continue
                options.append(f"{layer} {w.price} {w.pool}")
            if options:
                yield "Available protections · " + " · ".join(options)

    def _replay(self, event):
        match event:
            case ["raise", encounter, body, layer, evidence, working, function]:
                self.raise_ward(encounter, body, layer, evidence=evidence,
                                working=working, function=function)
            case _:
                raise ValueError("unknown defence operation")
