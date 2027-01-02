"""Standing defensive orders. A landed impact, never a preview, buys protection."""

from dataclasses import asdict, dataclass, replace
from fractions import Fraction
from math import isqrt

from .combat_moves import KINDS
from .energy_scale import energy_scale
from .geography import label
from .harvest import _count
from .martial import MASTERY
from .training import _distinct


@dataclass(frozen=True, slots=True)
class ProtectiveArt:
    """A passive application of an existing learned art. All percentages are integers."""

    kinds: tuple[str, ...]
    mode: str = "full"
    percent: int = 100
    efficiency: int = 100
    limit: int = 8
    minimum_rank: int = 1
    reach_m: int = 0
    affinity: tuple[str, ...] = ()
    weakness: tuple[str, ...] = ()
    conversion: int = 0
    armour: str = ""

    def __post_init__(self):
        for key in ("kinds", "affinity", "weakness"):
            object.__setattr__(self, key, _distinct(getattr(self, key)))
        covered = set(self.kinds)
        if (not covered or not covered <= set(KINDS)
                or not set(self.affinity + self.weakness) <= covered
                or set(self.affinity).intersection(self.weakness)):
            raise ValueError("identify covered damage and distinct affinities and weaknesses")
        if self.mode not in ("full", "dampen", "deflect", "convert"):
            raise ValueError("choose a known protective response")
        for n in self.percent, self.efficiency, self.limit, self.minimum_rank:
            _count(n)
        _count(self.reach_m, zero=True)
        _count(self.conversion, zero=True)
        if (self.minimum_rank > 30 or self.percent > 100 or self.efficiency > 300
                or (self.mode == "dampen") != (self.percent < 100)
                or (self.mode == "convert") != bool(self.conversion) or self.conversion > 100):
            raise ValueError("invalid rank, dampening, efficiency or conversion")
        if self.armour != "":
            object.__setattr__(self, "armour", label(self.armour))


@dataclass(frozen=True, slots=True)
class Order:
    owner: str
    arts: tuple[str, ...]
    keep: int
    minimum: int
    zones: tuple[str, ...]
    allies: tuple[str, ...]
    conserve: int
    reserve_flow: int = 0


@dataclass(frozen=True, slots=True)
class Interception:
    art: str
    guardian: str
    mode: str
    pool: str
    absorbed: int
    remaining: int
    spent: Fraction
    bypassed: int = 0
    recovered: Fraction = Fraction()


class ProtectiveArts:
    def __init__(self, session):
        self._session = session
        self._definitions = {}
        self._orders = {}
        self._counters = {}
        self._bursts = {}
        self._releases = {}

    def define(self, art, terms, *, evidence):
        """Charge automatically on harm. An existing release cost cannot be waived."""
        c, art, evidence = self._session, label(art), label(evidence)
        a = c.arts.ability(art)
        if (type(terms) is not ProtectiveArt or art in self._definitions
                or a.action != "protect" or a.focus or a.occupies or a.establishes
                or c.arts._charges[art] or art in c.energy._arts):
            raise ValueError("give a fresh, unpriced, passive protect application")
        if terms.armour and c.armaments.profile(terms.armour).kind != "armour":
            raise ValueError("identify the actual protective armour")
        self._definitions[art] = terms
        c._journal.append(["protection", "define", art, asdict(terms), evidence])

    def pierce(self, art, points, *, evidence, against=()):
        """An offensive art can slip a measured part of real pressure past named arts."""
        c, art, evidence = self._session, label(art), label(evidence)
        _count(points)
        against = _distinct(against)
        if (art in self._counters or art not in c.methods._methods
                or not set(against) <= self._definitions.keys()):
            raise ValueError("use an established combat method and known protections")
        self._counters[art] = points, against
        c._journal.append(["protection", "pierce", art, points, against, evidence])

    def attune(self, body, *arts, evidence, keep=0, minimum=1, zones=(), allies=(), conserve=0,
               reserve_flow=0):
        """Choose ordered alternatives, a reserve floor and optional dependants. Empty disables."""
        c, body, evidence = self._session, label(body), label(evidence)
        owner = c.people.owner(body)
        arts, zones, allies = map(_distinct, (arts, zones, allies))
        _count(keep, zero=True)
        _count(conserve, zero=True)
        _count(minimum)
        _count(reserve_flow, zero=True)
        if reserve_flow > 100 or reserve_flow and not arts:
            raise ValueError("reserve a percentage of flow for an attuned protection")
        if (keep > 100 or conserve > 100 or body in allies or c.turns.current()
                or c.intervals.current() or c.intervals.due()):
            raise ValueError("choose valid standing orders between actions")
        for ally in allies:
            c.people.owner(ally)
        for key in arts:
            if (key not in self._definitions or key not in c.arts.repertoire(owner)
                    or c.progression.get(owner).rank < self._definitions[key].minimum_rank):
                raise ValueError("learn the protective application at the required attainment")
        if allies and not any(self._definitions[k].reach_m for k in arts):
            raise ValueError("protection of others needs a measured reach")
        self._orders[body] = Order(owner, arts, keep, minimum, zones, allies, conserve, reserve_flow)
        args = body, arts, evidence, keep, minimum, zones, allies, conserve
        if reserve_flow:
            c._journal.append(["protection_flow", "reserve", *args, reserve_flow])
        else:
            c._journal.append(["protection", "attune", *args])

    def ready(self, body):
        order = self._orders.get(body)
        if not order or self._session.people.owner(body) != order.owner:
            return ()
        return tuple(k for k in order.arts if k in self._session.arts.repertoire(order.owner)
                     and not self._session.dao.missing(body, k))

    def replaces(self, body, kind):
        """Only delegate the stance buffer for types covered by the standing order."""
        return any(kind in self._definitions[k].kinds for k in self.ready(body))

    def floor(self, body, *, steady=False):
        c = self._session
        if not self.ready(body):
            return Fraction()
        pool = "stamina" if c.progression.get(c.people.owner(body)).rank == 1 else "qi"
        if (body, pool) not in c.reserves._history:
            return Fraction()
        order = self._orders[body]
        pct = max(order.keep, order.conserve) if steady else order.keep
        return c.reserves.get(body, pool).capacity * pct / 100

    def _share(self, body):
        order = self._orders.get(body)
        return order.reserve_flow if order and order.reserve_flow and self.ready(body) else 0

    @staticmethod
    def _usage(table, body, pool, world, when):
        entry = table.get((body, pool))
        if entry and entry[0] == world and when < entry[1] + Fraction(1, 60):
            return entry[2]
        return Fraction()

    def _record_burst(self, table, body, pool, amount):
        c = self._session
        world = c.atlas.place(c.atlas.position(body)).world
        when = c.reading(world)
        spent = self._usage(table, body, pool, world, when)
        if spent:
            when = table[body, pool][1]
        table[body, pool] = world, when, spent + amount

    def _released(self, body, costs):
        """Record actual releases, including ones just before a change of orders."""
        for pool in ("qi", "stamina"):
            if amount := costs.get(pool):
                self._record_burst(self._releases, body, pool, amount)

    def release_limit(self, body, *, at=None):
        """Remaining discretionary burst at a local minute, or None without a flow order."""
        share = self._share(body)
        if not share:
            return None
        c = self._session
        pool = "stamina" if c.energy._rank(body) == 1 else "qi"
        if (body, pool) not in c.reserves._history:
            return Fraction()
        store = c.reserves.get(body, pool)
        flow = store.outlet
        if pool == "qi":
            p = c.energy.profile(body)
            flow = min(flow, p.outlet, p.circulation)
        world = c.atlas.place(c.atlas.position(body)).world
        when = c.reading(world) if at is None else at
        used = self._usage(self._releases, body, pool, world, when)
        blocked = self._usage(self._bursts, body, pool, world, when)
        # A block can borrow unused attack flow. Do not earmark its paid share twice.
        return max(Fraction(), flow - used - max(blocked, flow * share / 100))

    def check_release(self, body, costs, *, at=None):
        if not costs or not self._share(body):
            return
        pool = "stamina" if self._session.energy._rank(body) == 1 else "qi"
        amount = costs.get(pool, 0)
        if amount and amount > (limit := self.release_limit(body, at=at)):
            raise ValueError(f"defensive flow reserve leaves {limit} {pool} for this release")

    def expiry(self, guardian, art):
        """Return a borrowed function's expiry on the guardian's local clock."""
        c = self._session
        world = c.atlas.place(c.atlas.position(guardian)).world
        dates = (c.progression.available_until(c.people.owner(guardian), name)
                 for name in c.arts.ability(art).functions)
        at = min((n for n in dates if n is not None), default=None)
        return None if at is None else c.reading(world) + (at - c.now) * c._rates()[world]

    def _eligible(self, fight, body, kind, zone, actor, area):
        c = self._session
        for guardian in (body, *(b for b in fight.positions if b != body and b in self._orders)):
            if guardian == actor or guardian not in self._orders:
                continue
            pos, order = fight.positions[guardian], self._orders[guardian]
            if (pos.status != "engaged" or c.atlas.position(guardian) != fight.site
                    or c.people.owner(guardian) != fight.owners[guardian]
                    or guardian != body and body not in order.allies
                    or order.zones and zone.casefold() not in {z.casefold() for z in order.zones}):
                continue
            rank = c.progression.get(fight.owners[guardian]).rank
            if (rank > 16 or kind in ("dao", "causal", "spatial")) and not fight.authority:
                continue
            for key in self.ready(guardian):
                t = self._definitions[key]
                if (kind not in t.kinds or t.minimum_rank > rank
                        or rank == 1 and (kind not in ("blunt", "slash", "pierce")
                                          or t.mode == "convert")):
                    continue
                if guardian != body:
                    here, there = pos.entrant, fight.positions[body].entrant
                    if not t.reach_m or ((here.at_mm - there.at_mm)**2 +
                            (here.altitude_mm - there.altitude_mm)**2 > (1000*t.reach_m)**2):
                        continue
                if t.mode == "deflect" and (area or pos.bound_by or not pos.entrant.alert
                                             or pos.entrant.facing != actor or not actor):
                    continue
                try:
                    if t.armour:
                        if pos.entrant.armour != t.armour:
                            continue
                        c.armaments._held(t.armour, guardian, "armour", "protect")
                    uses = ("balance",) if rank == 1 else ("circulate", "reinforce")
                    if rank > 16 or kind in ("dao", "causal", "spatial"):
                        uses += ("authority",)
                    c.endurance.require(guardian, *uses)
                    if c.progression.sealed(order.owner, *uses, key, "protect"):
                        continue
                    check = c.arts.assess(key, guardian, conditions=fight.ground.conditions)
                    if not check.possible or check.costs:
                        continue
                except (KeyError, ValueError):
                    continue
                yield guardian, key, t, rank

    def _supply(self, body, rank, *, steady, committed, preview):
        c = self._session
        pool = "stamina" if rank == 1 else "qi"
        if (body, pool) not in c.reserves._history:
            return None
        store = c.reserves.get(body, pool)
        if store.innate:
            return None
        ref, flow = store.capacity, store.outlet
        if rank > 1:
            if not c.energy.tracked(body):
                return None
            p = c.energy.profile(body)
            ref = energy_scale(rank).capacity / (p.control * p.purity)
            flow = min(flow, p.outlet, p.circulation)
        amount = store.amount
        if not steady:
            world = c.atlas.place(c.atlas.position(body)).world
            share = self._share(body)
            when = c.reading(world)
            pending = (committed or {}).get(body, {}).get(pool, 0)
            if share and preview:
                when += preview.duration
                for pace in preview.paces:
                    if (pace.body, pace.pool) == (body, pool):
                        drawn = pace.draw * preview.duration / pace.per
                        amount += pace.restore * preview.duration / pace.per - drawn
                        if pool == "qi":
                            amount += c.renewal_flow.recovery(body, preview.duration * 60, drawn=drawn)
                amount = min(store.capacity, amount) - pending
            flow -= self._usage(self._bursts, body, pool, world, when)
            # Secondary area targets settle after the initial exchange. The
            # same guardian cannot reuse the outlet already spent on their reply.
            simultaneous = Fraction()
            for change in reversed(c.reserves._history[body, pool]):
                if change.when != c.now or when != c.reading(world):
                    break
                if change.kind == "spend" and not change.reason.startswith("Intercept · "):
                    simultaneous -= change.delta
            if share:
                active = self._usage(self._releases, body, pool, world, when)
                # Commit precedes the actual impact. Only a forecast has an unpaid release.
                flow -= max(active + pending if preview else active, pending, simultaneous)
            else:
                flow -= max(simultaneous, pending)
            if pool == "qi" and not share:
                try:
                    c.energy._settled(body)
                except ValueError:
                    return None
            flow = min(flow, amount - self.floor(body))
        return (pool, ref, flow, amount) if ref and flow > 0 else None

    def quote(self, fight, body, kind, depth, *, zone="torso", actor="", art="",
              committed=None, steady=False, area=False, _preview=None):
        """Read-only. Depth is the pressure left after physical and prepaid protection."""
        c = self._session
        _count(depth, zero=True)
        if (not fight.attrition or fight.sparring or fight.closed or not depth
                or not self._orders or fight.positions[body].status != "engaged"):
            return None
        if kind not in KINDS:
            raise ValueError("unknown damage type")
        for guardian, key, t, rank in self._eligible(fight, body, kind, zone, actor, area):
            order = self._orders[guardian]
            if depth < order.minimum:
                continue
            supply = self._supply(guardian, rank, steady=steady, committed=committed, preview=_preview)
            if not supply:
                continue
            pool, ref, flow, amount = supply
            # Depth was measured against the recipient. A weaker guardian
            # cannot reprice a world-scale breach as an apprentice's tap.
            if guardian != body:
                target = c.methods.profile(body).rank
                if rank < target:
                    if rank == 1:
                        continue
                    ref *= Fraction(energy_scale(target).capacity, energy_scale(rank).capacity)
            unit = ref * Fraction(3, 4000) * 100 / t.efficiency
            dao = c.dao.profile(guardian, key)
            if dao.path or dao.guard:
                # Innate guard already reduced incoming pressure. Only the
                # additional guard of this particular ward can help it again.
                extra = max(0, dao.guard - c.dao.profile(guardian, None).guard)
                saving = max(10 * extra, dao.saving if pool == "qi" else 0)
                unit *= Fraction(100 - saving + 10 * dao.pressure, 100)
            practice = c.arts.ability(key).technique
            if practice:
                level = MASTERY.index(c.martial.mastery(order.owner, practice))
                unit *= Fraction(10, 10 + level)
            if kind in t.affinity:
                unit *= Fraction(3, 4)
            if kind in t.weakness:
                unit *= 2
            if t.mode == "deflect":
                unit /= 2
            bypass, against = self._counters.get(art, (0, ()))
            bypass = min(depth, bypass) if not against or key in against else 0
            percent = t.percent
            balance = c.reserves.get(guardian, pool)
            if not steady and amount * 100 <= order.conserve * balance.capacity:
                percent = min(50, percent)
            desired = (depth - bypass) * percent // 100
            absorbed = min(desired, t.limit, isqrt(flow // unit))
            if not absorbed and not bypass:
                continue
            return Interception(key, guardian, t.mode, pool, absorbed, depth - absorbed,
                                unit * absorbed**2, bypass)
        return None

    def preview(self, action, *, margin=0, counter=False):
        """Private, current-supply estimate conditional on a landed hit. Never draw a face."""
        from .combat_harm import pressure
        c = self._session
        f = c.combat.get(action.encounter)
        row = c.combat.assess(action)
        if counter:
            if not row.counter or margin > -5:
                return None
            hit, target, m = row.defence, row.attack, action.reply
            margin = abs(margin) - 5
        elif action.move.tactic == "attack" and action.reply.tactic != "yield" and margin >= 0:
            hit, target, m = row.attack, row.defence, action.move
        else:
            return None
        shell = max(0, target.equipment.protection - hit.equipment.penetration)
        depth = pressure(hit.force, target.defence(m.kind), shell, margin)
        committed = {s.body: dict(s.costs) for s in (hit, target)}
        area = bool(hit.method.area)
        remaining = max(0, depth - target.buffer - target.ward)
        if remaining and c.formations._protected:
            remaining -= c.formations._shield(f, target.body, m.kind, remaining, "", preview=True)
        r = self.quote(f, target.body, m.kind, remaining,
                       zone=m.zone, actor=hit.body, art=m.art, committed=committed,
                       area=area, _preview=row)
        if r and r.mode == "convert" and not area:
            return replace(r, recovered=self._conversion(r, dict(hit.method.costs).get("qi", 0)))
        return r

    def _conversion(self, r, incoming):
        # Only freshly released qi at the point of contact can be recaptured.
        return min(Fraction(incoming), r.spent) * self._definitions[r.art].conversion / 100

    def intercept(self, fight, body, move, depth, actor, committed, incoming):
        c = self._session
        if not self._orders:
            return None
        area = bool(move.art and c.methods.get(move.art).area)
        r = self.quote(fight, body, move.kind, depth, zone=move.zone, actor=actor,
                       art=move.art, committed=committed, area=area)
        if not r or not r.absorbed:
            return r
        b, pool = r.guardian, r.pool
        c.reserves.spend(b, {pool: r.spent}, reason="Intercept · " + r.art)
        # All members protected by one guardian share its burst, even in an area attack.
        self._record_burst(self._bursts, b, pool, r.spent)
        if r.mode == "convert" and incoming and not area:
            returned = self._conversion(r, incoming)
            applied = c.reserves.recover(b, pool, returned, reason="Converted · " + r.art)
            r = replace(r, recovered=applied.delta)
        return r

    def brief(self, fight, body):
        if self.ready(body):
            yield (f"On impact · {', '.join(self.ready(body))} · keep {self.floor(body)}"
                   f" · minimum pressure {self._orders[body].minimum}")
            if share := self._share(body):
                yield (f"Reserve {share}% of burst flow · next active release up to "
                       f"{self.release_limit(body)} before other limits")
        for h in fight.history[-1:]:
            for hit in (h.impact, *h.effects):
                if hit and (r := hit.interception) and r.guardian == body:
                    yield (f"{r.art} · intercepted {r.absorbed} · spent {r.spent} {r.pool}"
                           f" · recovered {r.recovered} · bypassed {r.bypassed}")

    def _replay(self, event):
        match event:
            case ["define", art, data, evidence]:
                self.define(art, ProtectiveArt(**data), evidence=evidence)
            case ["pierce", art, points, against, evidence]:
                self.pierce(art, points, against=against, evidence=evidence)
            case ["reserve", body, arts, evidence, keep, minimum, zones, allies, conserve, share]:
                self.attune(body, *arts, evidence=evidence, keep=keep, minimum=minimum,
                            zones=zones, allies=allies, conserve=conserve, reserve_flow=share)
            case ["attune", body, arts, evidence, keep, minimum, zones, allies, conserve]:
                self.attune(body, *arts, evidence=evidence, keep=keep, minimum=minimum,
                            zones=zones, allies=allies, conserve=conserve)
            case _:
                raise ValueError("unknown protective art operation")
