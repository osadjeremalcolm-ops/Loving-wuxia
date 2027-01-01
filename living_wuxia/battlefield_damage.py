"""Consequences of two active laws colliding and of measured physical releases.

The combat roll decides who won the exchange. Only registered, local assets
and actual footprints can cause lasting changes in the surrounding world.
"""

from dataclasses import dataclass

from .geography import Environment, label
from .harvest import _count


@dataclass(frozen=True, slots=True)
class Clash:
    winner: str
    loser: str
    pressure: int
    severed: str
    remaining: int


@dataclass(frozen=True, slots=True)
class Damage:
    kind: str
    key: str
    force: int


class BattlefieldDamage:
    def __init__(self, session):
        self._session = session
        self._strain = {}
        self._targets = {}
        self._clashes = {}
        self._sites = {}
        self._damage = {}
        self._effects = {}

    def _log(self, start, *args):
        self._session._journal[start:] = [["battlefield_damage", *args]]

    def strain(self, working):
        """Suppression and threat to the next anchor of this particular projection."""
        c = self._session
        return self._strain.get(working, 0) if c.arts.active(working) else 0

    def clash(self, event):
        return self._clashes.get(label(event))

    def aim(self, encounter, body, working, anchor, *, evidence):
        """Choose an exposed anchor for the next rupture without granting a hit."""
        c = self._session
        encounter, body, working, anchor, evidence = map(
            label, (encounter, body, working, anchor, evidence))
        f = c.combat._live(encounter)
        work = c.arts.get(working)
        if (not f.enduring or f.sparring or work.place != f.site or body == work.body
                or any(b not in f.positions or f.positions[b].status != "engaged"
                       for b in (body, work.body))
                or not c.arts.active(working) or working not in c.expressions._fields
                or anchor not in c.expressions._fields[working][1]):
            raise ValueError("choose a live opposing anchor in this encounter")
        self._targets[encounter, body, working] = anchor
        self._log(len(c._journal), "aim", encounter, body, working, anchor, evidence)

    def brace(self, formation, *, evidence):
        """Pay one defence per point to relieve strain while the working still holds."""
        c = self._session
        formation, evidence = label(formation), label(evidence)
        kind, body, _, _, data, _ = c.battlefields._supports[formation]
        if kind != "domain" or not (n := self.strain(data["working"])):
            raise ValueError("choose a live domain under pressure")
        c.battlefields._domain(data, body, c.atlas.position(body))
        c.endurance.require(body, "invoke", "concentration")
        costs = {k: n * v for k, v in data["costs"].items()}
        if c.energy.tracked(body) and c.energy.profile(body).rank >= 2:
            costs["qi"] = max(costs.get("qi", 0), n * c.energy.cost(body, "defence"))
        first = len(c._journal)
        c.reserves.spend(body, costs, reason=evidence)
        del self._strain[data["working"]]
        self._log(first, "brace", formation, evidence)
        return costs

    def _field(self, move):
        if move.formation:
            c = self._session
            key = c.battlefields._supports[move.formation][4].get("working")
            if key in c.expressions._fields and c.arts.active(key):
                return key

    def _collide(self, fight, event, action, margin, completed, counter):
        c = self._session
        a, b = self._field(action.move), self._field(action.reply)
        if (not a or not b or a == b or action.move.tactic not in ("attack", "bind", "disarm")
                or not completed and not counter and -3 <= margin < 0):
            return
        winner, loser = (a, b) if completed else (b, a)
        pressure = 2 if counter or abs(margin) >= 5 else 1
        n = self.strain(loser) + pressure
        broken = ""
        if n >= 3:
            body = c.arts.get(winner).body
            live = c.expressions._fields[loser][1]
            target = self._targets.pop((fight.key, body, loser), None)
            broken = target if target in live else live[0]
            c.expressions.sever(loser, broken, evidence="Domain clash · " + event)
            n = 0
        self._strain[loser] = n
        self._strain[winner] = max(0, self.strain(winner) - 1)
        self._clashes[event] = Clash(winner, loser, pressure, broken, n)

    def mark(self, site, kind, key, at_mm, *, resistance=0, evidence):
        """Map an actual road access, habitat or estate spring on the combat line."""
        c = self._session
        site, kind, key, evidence = map(label, (site, kind, key, evidence))
        c.atlas.place(site)
        _count(resistance, zero=True)
        identity = key
        if kind == "route":
            road = c.atlas.route(key)
            valid = site in (road.origin, road.destination)
        elif kind == "habitat":
            valid = c.wilds.member(key).place == site
        elif kind == "spring":
            source = c.husbandry.spring(key)
            valid = source and c.estates.get(key).place == site
            if valid:
                identity = source.vein  # several tenants can share the same real vein
        else:
            raise ValueError("choose route, habitat or spring")
        if not valid or type(at_mm) is not int:
            raise ValueError("locate an existing feature at this site in millimetres")
        self._sites.setdefault(site, {})[kind, identity] = key, at_mm, resistance
        self._log(len(c._journal), "mark", site, kind, key, at_mm, resistance, evidence)

    def _hits(self, scar):
        if not scar:
            return
        c = self._session
        radius2 = (1000 * scar.radius_m) ** 2
        for (kind, _), (key, at, resistance) in self._sites.get(scar.site, {}).items():
            if kind == "route":
                road = c.atlas.route(key)
                if scar.site not in (road.origin, road.destination):
                    continue
            distance2 = (scar.centre_mm - at)**2 + scar.altitude_mm**2
            if distance2 > radius2:
                continue
            power = scar.force if 4 * distance2 <= radius2 else (scar.force + 1) // 2
            if power > resistance:
                yield Damage(kind, key, power - resistance)

    def forecast(self, action, *, counter=False):
        """Potential collateral if the specified release connects. No mutations."""
        c = self._session
        row = c.combat.assess(action)
        f = c.combat.get(action.encounter)
        if not f.enduring or counter and not row.counter:
            return ()
        if counter:
            advance = action.move.advance_mm if action.move.tactic != "withdraw" else 0
            scar = c.expressions.footprint(f, "", row.defence, action.actor, action.reply,
                                           advance_mm=advance)
        else:
            scar = c.expressions.footprint(f, "", row.attack, action.target, action.move)
        return tuple(self._hits(scar))

    def damage(self, event):
        return self._damage.get(label(event), ())

    def _apply(self, scar):
        c, event = self._session, scar.event
        hits = self._damage[event] = tuple(self._hits(scar))
        sign = f"{scar.kind} damage across a radius of {scar.radius_m} m"
        effects = self._effects[event] = {}
        # Even an empty stretch of ground acquires a local sign on the atlas.
        effects["impact/" + event] = Environment(scar.site, "combat", sign, event)
        for i, hit in enumerate(hits):
            key = f"impact/{event}/{i}"
            if hit.kind == "route":
                closed = hit.force >= 5
                effects[key] = Environment(scar.site, "obstruction", sign, event, (hit.key,),
                                           closed, 0 if closed else hit.force * 15)
            elif hit.kind == "habitat":
                c.wilds.disturb(key, hit.key, event, sign, blocks=hit.force >= 5)
            else:
                spring = c.husbandry.spring(hit.key)
                if spring.condition:
                    c.husbandry.revise(hit.key, condition=max(0, spring.condition - hit.force),
                                       reason=event)
        for key, effect in effects.items():
            if key in c.atlas._effects:
                raise ValueError("the impact already has an unrelated map record")
            c.atlas.set_environment(key, effect, reason=sign)

    def _restore(self, event, evidence):
        """Clear only this scar's map effects. Ecological and vein damage need separate care."""
        c = self._session
        first = len(c._journal)
        for key, effect in self._effects.pop(event, {}).items():
            if c.atlas._effects.get(key) == effect:
                c.atlas.set_environment(key, None, reason=evidence)
        del c._journal[first:]  # the expression repair owns this change on replay

    def resolve(self, fight, event, row, action, margin, completed, counter):
        """Called by the enclosing paid combat exchange, including its replay."""
        if not fight.enduring or fight.sparring:
            return
        self._collide(fight, event, action, margin, completed, counter)
        scar = self._session.expressions._scars.get(event)
        if scar:
            self._apply(scar)

    def brief(self, fight, body):
        c = self._session
        for key in c.arts.in_force(fight.site):
            if key in c.expressions._fields and c.arts.get(key).body == body:
                count, radius = c.expressions.field(key)
                yield f"{key} · {count} anchors · radius {radius} m · pressure {self.strain(key)}/3"
        if fight.history:
            h = fight.history[-1]
            if h.action.actor == body:
                if clash := self.clash(h.event):
                    yield (f"{clash.loser} · +{clash.pressure} pressure" +
                           (f" · lost {clash.severed}" if clash.severed else ""))
                for hit in self.damage(h.event):
                    yield f"{hit.kind} · {hit.key} · impact {hit.force}"

    def _replay(self, event):
        match event:
            case ["aim", fight, body, work, node, why]:
                self.aim(fight, body, work, node, evidence=why)
            case ["brace", formation, why]:
                self.brace(formation, evidence=why)
            case ["mark", site, kind, key, at, resistance, why]:
                self.mark(site, kind, key, at, resistance=resistance, evidence=why)
            case _:
                raise ValueError("unknown battlefield damage event")
