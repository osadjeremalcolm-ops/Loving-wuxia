"""Consequences of two active laws colliding and of measured physical releases.

The combat roll decides who won the exchange. Only registered, local assets
and actual footprints can cause lasting changes in the surrounding world.
"""

from dataclasses import dataclass, replace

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
    lost: int = 0


class BattlefieldDamage:
    def __init__(self, session):
        self._session = session
        self._strain = {}
        self._targets = {}
        self._clashes = {}
        self._sites = {}
        self._damage = {}
        self._effects = {}
        self._surveyed = {}
        self._lots = {}
        self._gates = {}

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
        c.protection.check_release(body, costs)
        first = len(c._journal)
        c.reserves.spend(body, costs, reason=evidence)
        c.protection._released(body, costs)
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

    def _feature(self, site, kind, key):
        c = self._session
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
        elif kind == "gate":
            gate = c.gates.get(key)
            valid = site in (gate.origin, gate.destination)
        elif kind == "stock":
            valid = c.harvest.lot(key).place == site
        else:
            raise ValueError("choose a route, habitat, spring, gate or stock lot")
        if not valid:
            raise ValueError("locate an existing feature at this site")
        return kind, identity

    def mark(self, site, kind, key, at_mm, *, resistance=0, evidence):
        """Map an actual road access, habitat or estate spring on the combat line."""
        site, kind, key, evidence = map(label, (site, kind, key, evidence))
        self._session.atlas.place(site)
        _count(resistance, zero=True)
        if kind not in ("route", "habitat", "spring") or type(at_mm) is not int:
            raise ValueError("locate an existing feature at this site in millimetres")
        identity = self._feature(site, kind, key)
        self._sites.setdefault(site, {})[identity] = key, at_mm, resistance
        self._log(len(self._session._journal), "mark", site, kind, key, at_mm, resistance, evidence)

    @staticmethod
    def _contact(scar, kind, key, at_mm, resistance):
        radius2 = (1000 * scar.radius_m) ** 2
        distance2 = (scar.centre_mm - at_mm)**2 + scar.altitude_mm**2
        if distance2 <= radius2:
            power = scar.force if 4 * distance2 <= radius2 else (scar.force + 1) // 2
            if power > resistance:
                return Damage(kind, key, power - resistance)

    def _hits(self, scar):
        if not scar:
            return
        c = self._session
        for (kind, _), (key, at, resistance) in self._sites.get(scar.site, {}).items():
            if kind == "route":
                road = c.atlas.route(key)
                if scar.site not in (road.origin, road.destination):
                    continue
            if hit := self._contact(scar, kind, key, at, resistance):
                yield hit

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

    def _affect(self, scar, hit, key, sign):
        c, event = self._session, scar.event
        if hit.kind == "route":
            closed = hit.force >= 5
            return Environment(scar.site, "obstruction", sign, event, (hit.key,),
                               closed, 0 if closed else hit.force * 15)
        if hit.kind == "habitat":
            c.wilds.disturb(key, hit.key, event, sign, blocks=hit.force >= 5)
        elif hit.kind == "spring":
            spring = c.husbandry.spring(hit.key)
            if spring.condition:
                c.husbandry.revise(hit.key, condition=max(0, spring.condition - hit.force),
                                   reason=event)
        elif hit.kind == "gate":
            c.gates.close(hit.key, reason=sign)
        elif hit.kind == "stock":
            # Destruction, not a withdrawal by the holder. Keep custody and crop history.
            lot = c.harvest.lot(hit.key)
            c.harvest._record(hit.key, "loss", replace(lot, quantity=lot.quantity - hit.lost),
                              sign, event)

    def _apply(self, scar):
        c, event = self._session, scar.event
        # Even a surveyed miss stands. A later inspection cannot move that feature.
        self._surveyed[event] = set(self._sites.get(scar.site, ()))
        # The clock alone cannot distinguish a new allocation or a gate reopening
        # in the same instant. Keep only the local lot keys and gate revisions.
        self._lots[event] = {k for k, rows in c.harvest._history.items()
                             if rows[-1].lot.place == scar.site and rows[-1].lot.quantity}
        self._gates[event] = {k: len(c.gates._changes[k]) for k, gate in c.gates._gates.items()
                              if scar.site in (gate.origin, gate.destination)}
        hits = self._damage[event] = tuple(self._hits(scar))
        sign = f"{scar.kind} damage across a radius of {scar.radius_m} m"
        effects = self._effects[event] = {}
        # Even an empty stretch of ground acquires a local sign on the atlas.
        effects["impact/" + event] = Environment(scar.site, "combat", sign, event)
        for i, hit in enumerate(hits):
            key = f"impact/{event}/{i}"
            if effect := self._affect(scar, hit, key, sign):
                effects[key] = effect
        for key, effect in effects.items():
            if key in c.atlas._effects:
                raise ValueError("the impact already has an unrelated map record")
            c.atlas.set_environment(key, effect, reason=sign)

    def inspect(self, event, kind, key, at_mm, *, resistance=0):
        """Private estimate for newly identified collateral on a still damaged site."""
        event, kind, key = map(label, (event, kind, key))
        c = self._session
        if event not in self._effects or type(at_mm) is not int:
            raise ValueError("identify a live battlefield scar and a position in millimetres")
        _count(resistance, zero=True)
        scar = c.expressions._scars[event]
        if self._feature(scar.site, kind, key) in self._surveyed[event]:
            raise ValueError("this feature was already surveyed for this impact")
        if kind == "stock" and key not in self._lots[event]:
            raise ValueError("identify a lot held here at impact")
        if kind == "gate":
            changes = c.gates.changes(key)
            if not changes[-1].opened or len(changes) != self._gates[event].get(key):
                raise ValueError("identify a gate still open since the impact")
        return self._contact(scar, kind, key, at_mm, resistance)

    def expose(self, event, kind, key, at_mm, *, resistance=0, lost=0, evidence):
        """Commit one observed consequence, without repeating the original release."""
        event, kind, key, evidence = map(label, (event, kind, key, evidence))
        c = self._session
        hit = self.inspect(event, kind, key, at_mm, resistance=resistance)
        if not hit or (kind == "gate" and hit.force < 5):
            raise ValueError("insufficient impact at this position")
        _count(lost, zero=True)
        if kind == "stock":
            if not 0 < lost <= c.harvest.lot(key).quantity:
                raise ValueError("identify the measured loss within the remaining stock")
            hit = replace(hit, lost=lost)
        elif lost:
            raise ValueError("only stock takes a unit loss")
        scar = c.expressions._scars[event]
        identity = self._feature(scar.site, kind, key)
        impact = f"impact/{event}/{len(self._damage[event])}"
        if impact in c.atlas._effects:
            raise ValueError("the impact already has an unrelated map record")
        first = len(c._journal)
        if effect := self._affect(scar, hit, impact, f"{event} · {evidence}"):
            c.atlas.set_environment(impact, effect, reason=evidence)
            self._effects[event][impact] = effect
        self._damage[event] += (hit,)
        self._surveyed[event].add(identity)
        c._journal[first:] = [["scar_consequence", "expose", event, kind, key, at_mm,
                               resistance, lost, evidence]]
        return hit

    def _restore(self, event, evidence):
        """Clear only this scar's map effects. Ecological and vein damage need separate care."""
        c = self._session
        first = len(c._journal)
        for key, effect in self._effects.pop(event, {}).items():
            if c.atlas._effects.get(key) == effect:
                c.atlas.set_environment(key, None, reason=evidence)
        self._surveyed.pop(event, None)
        self._lots.pop(event, None)
        self._gates.pop(event, None)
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
                    units = f" · {hit.lost} lost" if hit.lost else ""
                    yield f"{hit.kind} · {hit.key} · impact {hit.force}{units}"

    def _replay(self, event):
        match event:
            case ["aim", fight, body, work, node, why]:
                self.aim(fight, body, work, node, evidence=why)
            case ["brace", formation, why]:
                self.brace(formation, evidence=why)
            case ["mark", site, kind, key, at, resistance, why]:
                self.mark(site, kind, key, at, resistance=resistance, evidence=why)
            case ["expose", event, kind, key, at, resistance, lost, why]:
                self.expose(event, kind, key, at, resistance=resistance, lost=lost, evidence=why)
            case _:
                raise ValueError("unknown battlefield damage event")
