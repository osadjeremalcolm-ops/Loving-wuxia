"""Prepared works. Local upkeep is paid at ignition. Impact is paid only on contact."""

from dataclasses import asdict, dataclass, replace
from fractions import Fraction as F
from math import ceil, isqrt

from .combat_moves import KINDS
from .energy_scale import energy_scale
from .geography import label
from .grades import finish_factors, grade as grade_record
from .reach import reach
from .routes import minutes
from .training import _distinct


KINDS_OF_WORK = ("formation", "array", "inscription", "talisman", "seal")
TOPOLOGIES = ("central", "ring", "directional", "distributed", "fallback")
ROLES = ("guard", "strike", "control", "gather", "garden", "passage", "time",
         "alarm", "conceal", "seal", "aid")


def _whole(n, least=1, most=None):
    if type(n) is not int or n < least or most is not None and n > most:
        raise ValueError("formation measurement outside its permitted range")
    return n


def _amount(n):
    return minutes(n, "positive exact amount", positive=True)


def _reference(rank):
    return energy_scale(rank).capacity or 120  # Vital effort at the first realm.


@dataclass(frozen=True, slots=True)
class Anchor:
    """Location relative to the array centre. Operators are ordered substitutes."""

    key: str
    x: int = 0
    y: int = 0
    integrity: int = 100
    links: tuple[str, ...] = ()
    operators: tuple[str, ...] = ()
    function: str = ""
    agreement: str = ""
    weapon: str = ""

    def __post_init__(self):
        object.__setattr__(self, "key", label(self.key))
        _whole(self.integrity, 0, 100)
        if type(self.x) is not int or type(self.y) is not int:
            raise ValueError("anchor coordinates are signed metres")
        for k in ("operators", "links"):
            object.__setattr__(self, k, _distinct(getattr(self, k)))
        if self.key in self.links or bool(self.operators) != bool(self.function):
            raise ValueError("name a station function and connect distinct anchors")
        for k in ("function", "agreement", "weapon"):
            if getattr(self, k) != "":
                object.__setattr__(self, k, label(getattr(self, k)))


@dataclass(frozen=True, slots=True)
class Formation:
    key: str
    creator: str
    name: str
    kind: str
    grade: int
    quality: int
    rank: int
    complexity: int
    topology: str
    anchors: tuple[Anchor, ...]
    quorum: int
    place: str
    centre_m: int
    radius_m: int
    facing: int
    capacity: F
    roles: tuple[str, ...]
    kinds: tuple[str, ...]
    functions: tuple[str, ...]
    host: str
    bearer: str
    trigger: str
    spirit: str
    mandate: str
    path: str
    stage: int
    evidence: str
    authority: str
    core: str
    stored: F = F()
    until: F = F()
    active: bool = False
    spent: bool = False
    influence: str = ""
    cycles: int = 0


@dataclass(frozen=True, slots=True)
class Circuit:
    live: tuple[str, ...]
    operators: tuple[str, ...]
    weapons: tuple[str, ...]
    missing: tuple[str, ...]
    strength: int


@dataclass(frozen=True, slots=True)
class Intercept:
    key: str
    pressure: int
    absorbed: int
    remaining: int
    cost: F
    balance: F


@dataclass(frozen=True, slots=True)
class Ignition:
    activation: F
    upkeep: F
    seconds: F

    @property
    def total(self):
        return self.activation + self.upkeep * self.seconds


class Formations:
    def __init__(self, session):
        self._c = session
        self._arrays = {}
        self._cores = {}
        self._permits = {}
        self._found = {}
        self._protected = {}
        self._impacts = {}
        self._crops = {}
        self._seals = {}
        self._readings = {}

    def _log(self, first, op, *args, **options):
        self._c._journal[first:] = [["formations", op, args, options]]

    def _clock(self, row):
        return self._c.reading(self._c.atlas.place(row.place).world)

    def get(self, key):
        row = self._arrays[label(key)]
        if row.active and self._clock(row) >= row.until:
            return replace(row, active=False)
        return row

    def _present(self, body, row, *, permission=True):
        c = self._c
        who = c.people.owner(body)
        where = c.atlas.position(body) if row.kind == "talisman" and not row.active else row.place
        c.harvest._present(body, where)
        c.endurance.require(body, "formation")
        if permission and (who not in self._permits[row.key] or row.bearer and row.bearer != body):
            raise ValueError("obtain authority over this work and bring its bearer")
        if permission and row.host:
            c.markets._held(row.host, body)
            if c.markets.listing(row.host):
                raise ValueError("the inscribed object is listed for sale")
        return who

    def install(self, key, body, name, *, kind, grade, rank, roles, evidence, quality=3,
                complexity=2, topology="central", anchors=(), quorum=None, radius_m=1, centre_m=0,
                facing=1, capacity=None, kinds=KINDS, functions=(), host="", trigger="",
                spirit="", mandate="", path="", stage=0, authority="", core=""):
        """Survey a standing work, or irrevocably install a proven, paid studio core."""
        c = self._c
        key, body, name, evidence = map(label, (key, body, name, evidence))
        if key in self._arrays or kind not in KINDS_OF_WORK or topology not in TOPOLOGIES:
            raise ValueError("identify a fresh formation and a supported topology")
        owner, site = c.people.owner(body), c.atlas.position(body)
        c.harvest._present(body, site)
        grade_record(grade)
        finish_factors(quality)
        _whole(rank, 1, 30)
        _whole(complexity, 1, 8)
        roles, kinds, functions = map(_distinct, (roles, kinds, functions))
        if (not roles or set(roles) - set(ROLES) or set(kinds) - set(KINDS)
                or "guard" in roles and not kinds or {"aid", "seal"} <= set(roles)
                or bool(set(roles) & {"aid", "seal"}) != bool(functions)
                or kind == "seal" and "seal" not in roles):
            raise ValueError("specify supported purposes, damage types and named functions")
        _whole(radius_m)
        if type(centre_m) is not int or type(facing) is not int or abs(facing) != 1:
            raise ValueError("place the centre and specify a direction of +1 or -1")
        band = reach(rank).prepared_m or reach(rank).attack_m
        if authority or rank > 16 or band and radius_m > max(1, band[1]):
            authority = label(authority)
        anchors = tuple(anchors) or (Anchor("heart"),)
        if any(type(a) is not Anchor for a in anchors):
            raise ValueError("use measured anchors")
        names = _distinct(a.key for a in anchors)
        _distinct(a.weapon for a in anchors if a.weapon)
        if topology == "ring" and len(names) < 3:
            raise ValueError("a circuit needs at least three corners")
        if topology in ("distributed", "fallback") and len(names) < 2:
            raise ValueError("identify independent stations")
        if quorum is None:
            quorum = (len(names) if topology == "ring" else
                      (len(names) // 2 + 1 if topology == "distributed" else 1))
        _whole(quorum, 1, len(anchors))
        for a in anchors:
            if a.x**2 + a.y**2 > radius_m**2 or set(a.links) - set(names):
                raise ValueError("locate every anchor and link within the measured installation")
            if a.agreement:
                c.social.proposal(a.agreement)
            for operator in a.operators:
                if c.people.owner(operator) != owner and not a.agreement:
                    raise ValueError("identify the station operators' agreement")
            if a.weapon:
                if c.armaments.profile(a.weapon).kind != "weapon":
                    raise ValueError("choose an actual weapon")
        if topology == "distributed" and not any(a.links for a in anchors):
            raise ValueError("connect the distributed network explicitly")
        if host or kind == "inscription":
            host = label(host)
            c.markets._held(host, body)
        if trigger or kind == "talisman":
            trigger = label(trigger)
        if spirit or mandate:
            spirit, mandate = label(spirit), label(mandate)
        _whole(stage, 0, 12)
        if path or stage:
            path = label(path)
            c.paths.get(path)
        limit = F(_reference(rank) * 12, 100) if capacity is None else _amount(capacity)
        if core:
            core = label(core)
            work, draft = c.creation._done(core), c.studio.get(core)
            spec = draft.spec
            if (core in self._cores or core in c.creation._marketed or core in c.creation._batches
                    or core in c.markets._goods or c.creation.supports(core) or not work.components
                    or not c.creation.proven(core) or work.holder != body or not c.studio.remaining(core)
                    or (grade, rank, quality) != (spec.grade, spec.realm, work.finish.quality)
                    or complexity < spec.complexity or spec.path and (path != spec.path or stage < spec.stage)):
                raise ValueError("install a matching, proven, uncommitted core held by this builder")
        bearer = body if kind == "talisman" else ""
        row = Formation(key, owner, name, kind, grade, quality, rank, complexity, topology,
                        anchors, quorum, site, centre_m, radius_m, facing, limit, roles, kinds,
                        functions, host, bearer, trigger, spirit, mandate, path, stage, evidence,
                        authority, core)
        if core:
            self._cores[core] = key
        self._arrays[key] = row
        self._permits[key] = {owner}
        self._log(len(c._journal), "install", key, body, name, kind=kind, grade=grade, rank=rank,
                  roles=roles, evidence=evidence, quality=quality, complexity=complexity,
                  topology=topology, anchors=tuple(map(asdict, anchors)), quorum=quorum,
                  radius_m=radius_m, centre_m=centre_m, facing=facing, capacity=limit,
                  kinds=kinds, functions=functions, host=host, trigger=trigger, spirit=spirit,
                  mandate=mandate, path=path, stage=stage, authority=authority, core=core)
        return row

    def permit(self, key, body, person, *, evidence, allow=True):
        row, c = self.get(key), self._c
        person, evidence = label(person), label(evidence)
        c.people.person(person)
        if (self._present(body, row) != row.creator or person == row.creator or type(allow) is not bool
                or allow == (person in self._permits[row.key])):
            raise ValueError("the creator must change another person's permission")
        users = self._permits[row.key]
        (users.add if allow else users.remove)(person)
        self._log(len(c._journal), "permit", key, body, person, evidence=evidence, allow=allow)

    def hand_over(self, key, body, recipient, *, evidence):
        row, c, evidence = self.get(key), self._c, label(evidence)
        self._present(body, row)
        if row.kind != "talisman" or row.spent or row.host or body == recipient:
            raise ValueError("transfer a loose unused talisman")
        site = c.atlas.position(body)
        c.harvest._present(recipient, site)
        self._permits[row.key] = {c.people.owner(recipient)}
        self._arrays[row.key] = replace(row, bearer=recipient, place=site)
        self._log(len(c._journal), "hand_over", key, body, recipient, evidence=evidence)

    def charge(self, key, body, amount, *, evidence, estate="", stone=""):
        """Charge from one actual supply. Stone amounts count whole assayed units."""
        c, row, evidence = self._c, self.get(key), label(evidence)
        owner = self._present(body, row)
        if row.spent or estate and stone or row.rank == 1 and (estate or stone):
            raise ValueError("charge this unspent work from a single compatible source")
        first = len(c._journal)
        if stone:
            stone = label(stone)
            assay = c.spiritual_resources.get(stone)
            if assay.standard.rank < row.rank:
                raise ValueError("the stone cannot sustain this resonance")
            c.spiritual_resources._held(stone, body)
            credit = assay.usable * _whole(amount)
        else:
            amount = credit = _amount(amount)
        if credit + row.stored > row.capacity:
            raise ValueError("exceeds the store's capacity")
        if stone:
            c.markets.drain(stone, body, amount, evidence)
        elif estate:
            estate = label(estate)
            c.estates._permit(estate, owner)
            if c.estates.get(estate).place != c.atlas.position(body):
                raise ValueError("deliver qi from a local estate")
            c.spiritual_resources.require_source(estate, row.rank)
            c.husbandry.spend(estate, "formation", amount, reason=evidence)
        else:
            pool = "stamina" if row.rank == 1 else "qi"
            if row.rank > 1 and c.energy.profile(body).quality < row.rank:
                raise ValueError("this current cannot supply the installation")
            c.reserves.spend(body, {pool: amount}, reason=evidence)
        self._arrays[row.key] = replace(row, stored=row.stored + credit)
        self._log(first, "charge", key, body, amount, evidence=evidence, estate=estate, stone=stone)
        return credit

    def _operator(self, a, site, occupied):
        c = self._c
        for b in a.operators:
            who = c.people.owner(b)
            if (who in occupied or a.function not in c.progression.available(who)
                    or a.agreement and (who not in c.social.proposal(a.agreement).participants
                                        or not c.social.agreed(a.agreement))):
                continue
            try:
                c.harvest._present(b, site)
                c.endurance.require(b, "formation", a.function)
            except (KeyError, ValueError):
                continue
            return b
        return None

    def circuit(self, key):
        """Compute the surviving connected stations, substituting consenting operators."""
        row, c = self.get(key), self._c
        occupied, live = set(), {}
        for a in row.anchors:
            if not a.integrity:
                continue
            operator = self._operator(a, row.place, occupied)
            if a.operators and not operator:
                continue
            if a.weapon:
                try:
                    gear = c.armaments.profile(a.weapon)
                    ware = c.markets.ware(a.weapon)
                    holder = operator or ware.holder
                    if ware.place != row.place or ware.owner not in self._permits[row.key]:
                        continue
                    c.armaments._held(a.weapon, holder, "weapon", gear.action)
                except (ValueError, KeyError):
                    continue
            live[a.key] = operator
            if operator:
                occupied.add(c.people.owner(operator))
        names = set(live)
        links = {a.key: set(a.links) & names for a in row.anchors if a.key in names}
        if row.topology == "distributed":
            groups, pending = [], set(names)
            while pending:
                group, queue = set(), [min(pending)]
                while queue:
                    k = queue.pop()
                    if k in group:
                        continue
                    group.add(k)
                    queue.extend((links[k] | {n for n in links if k in links[n]}) - group)
                pending -= group
                groups.append(group)
            names = max(groups, key=len, default=set())
        if ((row.topology in ("central", "directional") and row.anchors[0].key not in names)
                or row.topology == "ring" and len(names) != len(row.anchors)
                or len(names) < row.quorum):
            names = set()
        intact = tuple(k for k in live if k in names)
        missing = tuple(a.key for a in row.anchors if a.key not in names)
        weapons = tuple(a.weapon for a in row.anchors if a.key in names and a.weapon)
        operators = tuple(live[k] for k in intact if live[k])
        raw = 1 + int(len(names) >= 3) + int(len(names) >= 10) + int(len(weapons) >= 2)
        raw += int(row.quality >= 4) + int(grade_record(row.grade).major >= 8)
        raw -= int(row.quality <= 2) + int(bool(missing))
        return Circuit(intact, operators, weapons, missing, max(1, min(4, raw)) if intact else 0)

    def covers(self, key, x_m, y_m=0):
        row = self.get(key)
        if any(type(n) not in (int, F) for n in (x_m, y_m)):
            raise ValueError("use exact position coordinates")
        x = x_m - row.centre_m
        return (x**2 + y_m**2 <= row.radius_m**2
                and (row.topology != "directional" or row.facing * x >= 0))

    def quote(self, key, seconds):
        row = self.get(key)
        seconds = _amount(seconds)
        scale = energy_scale(row.rank)
        cost = finish_factors(row.quality)[2]
        band = reach(row.rank).prepared_m or reach(row.rank).attack_m
        footprint = max(F(1), F(row.radius_m, max(1, band[1]))**2) if band else F(1)
        load = F(10 + max(0, row.complexity - 2), 10)
        factor = cost * footprint * load
        start = scale.cost("domain") if row.rank > 1 else F(1)
        upkeep = scale.cost("upkeep") if row.rank > 1 else F(1, 60)
        return Ignition(start * factor, upkeep * factor, seconds)

    def _dao(self, row, who):
        c = self._c
        if row.path and (c.dao.stage(who, row.path) < row.stage or c.dao.pressure(who, row.path) >= 4):
            raise ValueError("the array's Dao support is unavailable")

    def activate(self, key, body, seconds, *, evidence, trigger="", target="", x_m=0, y_m=0):
        c, row, evidence = self._c, self.get(key), label(evidence)
        owner = self._present(body, row)
        self._dao(row, owner)
        price = self.quote(key, seconds)
        if (row.spent or row.active or row.trigger != trigger or price.total > row.stored
                or not self.circuit(key).strength):
            raise ValueError("check trigger, topology, expiry and available charge")
        if bool(row.functions) != bool(target):
            raise ValueError("identify one target for named functions")
        site, first = c.atlas.position(body), len(c._journal)
        world = c.atlas.place(site).world
        until = c.reading(world) + price.seconds / 60
        influence = ""
        if target:
            target = label(target)
            c.harvest._present(target, site)
            if not self.covers(key, x_m, y_m):
                raise ValueError("the target lies outside this array")
            influence = f"array/{row.key}/{row.cycles + 1}"
            kind = "seal" if "seal" in row.roles else "aid"
            effect = c.progression.influence(influence, c.people.owner(target), kind, row.functions,
                                             source=influence)
            self._seals[effect.source] = world, until
        self._arrays[row.key] = replace(row, place=site, active=True, until=until, influence=influence,
                                        stored=row.stored - price.total, spent=bool(row.bearer),
                                        cycles=row.cycles + 1)
        self._log(first, "activate", key, body, price.seconds, evidence=evidence, trigger=trigger,
                  target=target, x_m=F(x_m), y_m=F(y_m))
        return price

    def _supports(self, effect):
        """An accelerated local expiry also ends its bound influence."""
        if effect.source not in self._seals or self._c.progression.effect(effect.source) is not effect:
            return True
        world, until = self._seals[effect.source]
        return self._c.reading(world) < until

    def until(self, effect):
        """Locate the paid local endpoint even after rate changes or reactivation."""
        world, until = self._seals[effect.source]
        for start, local, rate in reversed(self._c.history._segments[world]):
            if local <= until:
                return start + (until - local) / rate
        raise ValueError("the influence predates its world")

    def _end(self, row, reason):
        c = self._c
        if row.influence and c.progression._live(c.progression.effect(row.influence)):
            c.progression.end(row.influence, reason=reason)
        self._arrays[row.key] = replace(row, active=False)

    def end(self, key, body, *, evidence):
        row, first, evidence = self.get(key), len(self._c._journal), label(evidence)
        self._present(body, row)
        if not row.active:
            raise ValueError("the work is already dormant")
        self._end(row, evidence)
        self._log(first, "end", key, body, evidence=evidence)

    def _ready(self, key, body, role):
        row = self.get(key)
        owner = self._present(body, row)
        self._dao(row, owner)
        circuit = self.circuit(key)
        if not row.active or role not in row.roles or not circuit.strength:
            raise ValueError("this circuit cannot perform the requested duty")
        return row, circuit

    def _wear(self, row, loss, reason, *, node=""):
        durability = finish_factors(row.quality)[1]
        points = max(1, ceil(loss / durability))
        anchors = tuple(replace(a, integrity=max(0, a.integrity - points))
                        if not node or a.key == node else a for a in row.anchors)
        row = replace(row, anchors=anchors)
        self._arrays[row.key] = row
        if row.active and not self.circuit(row.key).strength:
            self._end(row, reason)

    def _pulse(self, row, degree=1):
        return max(F(1, 10), F(_reference(row.rank), 20000)) * degree * finish_factors(row.quality)[2]

    def _draw(self, row, amount, reason, *, wear=1):
        if amount > row.stored:
            raise ValueError("the array has insufficient stored power")
        self._wear(replace(row, stored=row.stored - amount), wear, reason)

    def estimate(self, key, pressure, *, against=None):
        """Exact square-law impact on the surviving screen, bounded by available energy."""
        row = self.get(key)
        _whole(pressure, 0)
        against = row.rank if against is None else _whole(against, 1, 30)
        if not row.active or "guard" not in row.roles or not self.circuit(key).strength:
            raise ValueError("there is no functioning screen")
        unit = F(3 * _reference(max(row.rank, against)), 4000) * finish_factors(row.quality)[2]
        absorbed = min(pressure, isqrt(row.stored // unit))
        cost = unit * absorbed**2
        return Intercept(row.key, pressure, absorbed, pressure - absorbed, cost, row.stored - cost)

    def intercept(self, key, pressure, *, evidence, against=None):
        """For an adjudicated siege hit outside individual combat."""
        first, evidence = len(self._c._journal), label(evidence)
        result = self.estimate(key, pressure, against=against)
        self._draw(self.get(key), result.cost, evidence, wear=max(1, result.remaining))
        self._log(first, "intercept", key, pressure, evidence=evidence, against=against)
        return result

    def protect(self, key, body, *allies, evidence, minimum=1):
        """Choose the persons under a screen. No idle draw beyond paid upkeep."""
        c, evidence = self._c, label(evidence)
        row, _ = self._ready(key, body, "guard")
        allies = _distinct(allies)
        for ally in allies:
            c.harvest._present(ally, row.place)
        self._protected[row.key] = (body, tuple((a, c.people.owner(a)) for a in allies),
                                    _whole(minimum), row.cycles)
        self._log(len(c._journal), "protect", key, body, *allies, evidence=evidence, minimum=minimum)

    def _shield(self, fight, body, kind, depth, event, *, preview=False):
        """An actual hit may buy one screen, before personal reactive protection."""
        c = self._c
        for key, (keeper, allies, minimum, cycle) in self._protected.items():
            if depth < minimum or (body, c.people.owner(body)) not in allies:
                continue
            row = self.get(key)
            pos = fight.positions[body].entrant
            if (fight.site != row.place or row.cycles != cycle or kind not in row.kinds
                    or not self.covers(key, F(pos.at_mm, 1000), F(pos.altitude_mm, 1000))):
                continue
            try:
                if row.spirit:
                    self._dao(row, row.creator)
                else:
                    self._ready(key, keeper, "guard")
                result = self.estimate(key, depth, against=max(1, c.methods.profile(body).rank))
            except (KeyError, ValueError):
                continue
            if not result.absorbed:
                continue
            if preview:
                return result.absorbed
            self._draw(row, result.cost, event, wear=max(1, result.remaining))
            self._impacts[event, body] = result
            return result.absorbed
        return 0

    def impact(self, event, body):
        return self._impacts.get((label(event), label(body)))

    def bind(self, support, key, body, *, purpose, role, evidence):
        """Register one actual Move.formation choice with the battlefield owner."""
        c = self._c
        support, purpose, evidence = map(label, (support, purpose, evidence))
        first = len(c._journal)
        if role not in ("strike", "guard", "control"):
            raise ValueError("choose attack, defence or control")
        row, _ = self._ready(key, body, role)
        data = dict(array=row.key, duty=role, reach=row.radius_m, costs={}, cycle=row.cycles,
                    role={"strike": "press", "guard": "screen", "control": "flank"}[role])
        c.battlefields._register("network", support, body, purpose, evidence, data)
        self._log(first, "bind", support, key, body, purpose=purpose, role=role, evidence=evidence)

    def _geometry(self, moves, left, right, contact):
        """Neither distance to a foe nor a supporting weapon moves the array's own centre."""
        seen = set()
        for move, actor, target in ((moves[0], left, right), (moves[1], right, left)):
            if not move.formation:
                continue
            data = self._c.battlefields._supports[move.formation][4]
            key = data.get("array")
            if not key:
                continue
            row = self.get(key)
            if key in seen or contact >= row.until:
                raise ValueError("use distinct circuits that last through contact")
            seen.add(key)
            positions = (actor,) if data["duty"] == "guard" else (actor, target)
            for fighter in positions:
                if not self.covers(key, F(fighter.at_mm, 1000), F(fighter.altitude_mm, 1000)):
                    raise ValueError("outside the measured array footprint")

    def _support(self, data, body, site, *, pay=False):
        row, circuit = self._ready(data["array"], body, data["duty"])
        if site != row.place or row.cycles != data["cycle"]:
            raise ValueError("the battle order is for a different place or cycle")
        charge = self._pulse(row, circuit.strength**2)
        if charge > row.stored:
            raise ValueError("insufficient array power for the ordered release")
        if pay:
            self._draw(row, charge, "Field release")
        return circuit

    def volley(self, key, body, *, target, contact, evidence):
        """Resolve the GM's weapon-group contact. Each held blade pays and takes its own wear."""
        from copy import deepcopy
        row, circuit = self._ready(key, body, "strike")
        c, target, evidence = self._c, label(target), label(evidence)
        c.harvest._present(target, row.place)
        if len(circuit.weapons) < 2 or type(contact) is not bool:
            raise ValueError("choose a working weapon group and a contact ruling")
        cost = self._pulse(row, len(circuit.weapons))
        if cost > row.stored:
            raise ValueError("the group cannot pay for this volley")

        def fire(session):
            for key in circuit.weapons:
                holder = session.markets.ware(key).holder
                gear = session.armaments.profile(key)
                session.armaments.commit(holder, gear.action, weapon=key, target=target,
                                         contact=contact, result=evidence)
        if not c.reserves._loading:
            fire(deepcopy(c, {id(c._journal): list(c._journal)}))
        first = len(c._journal)
        fire(c)
        self._draw(row, cost, evidence)
        self._log(first, "volley", key, body, target=target, contact=contact, evidence=evidence)
        return circuit.weapons

    def investigate(self, key, body, node, *, evidence, success, distance_m=0):
        """Evidence records the GM's ruling. Failure yields no private topology."""
        c, row = self._c, self.get(key)
        node, evidence = label(node), label(evidence)
        who = self._present(body, row, permission=False)
        if (type(success) is not bool or not any(a.key == node for a in row.anchors)
                or not self.covers(key, distance_m)):
            raise ValueError("investigate one actual anchor from within the field")
        c.endurance.require(body, "investigate")
        if success:
            self._found.setdefault((who, row.key), set()).add(node)
        self._log(len(c._journal), "investigate", key, body, node, evidence=evidence,
                  success=success, distance_m=F(distance_m))
        return self.known(key, who)

    def known(self, key, person):
        row = self.get(key)
        found = self._found.get((person, row.key), ())
        return tuple(a.key for a in row.anchors if a.key in found or person == row.creator)

    def counter(self, key, body, node, points, *, evidence):
        """The GM adjudicates inflicted strain. Preparation and damaged components persist."""
        c, row = self._c, self.get(key)
        who = self._present(body, row, permission=False)
        node, evidence = label(node), label(evidence)
        _whole(points, 1, 100)
        if node not in self.known(key, who) or not any(a.key == node and a.integrity for a in row.anchors):
            raise ValueError("locate a surviving anchor first")
        start = len(c._journal)
        c.endurance.require(body, "counter")
        pool = "stamina" if row.rank == 1 else "qi"
        c.reserves.spend(body, {pool: self._pulse(row) * points}, reason=evidence)
        self._wear(row, points, evidence, node=node)
        self._log(start, "counter", key, body, node, points, evidence=evidence)
        return self.circuit(key)

    def repair(self, key, body, node, points, *, evidence):
        row, c = self.get(key), self._c
        self._present(body, row)
        node, evidence = label(node), label(evidence)
        _whole(points, 1, 100)
        if (row.active or row.spent
                or not any(a.key == node and a.integrity + points <= 100 for a in row.anchors)):
            raise ValueError("restore measured damage to a dormant, reusable component")
        cost = self._pulse(row) * points
        if cost > row.stored:
            raise ValueError("recharge the service circuit first")
        anchors = tuple(replace(a, integrity=a.integrity + points) if a.key == node else a
                        for a in row.anchors)
        self._arrays[row.key] = replace(row, stored=row.stored - cost, anchors=anchors)
        self._log(len(c._journal), "repair", key, body, node, points, evidence=evidence)

    def gather(self, key, body, lot, amount, *, evidence):
        """The output is raw intake for later refinement. Transfer losses cannot be recovered."""
        row, _ = self._ready(key, body, "gather")
        amount, evidence, lot = _amount(amount), label(evidence), label(lot)
        price = amount + self._pulse(row)
        if row.rank < 2 or price > row.stored:
            raise ValueError("require a circulating supply and the cost of gathering")
        first = len(self._c._journal)
        result = self._c.reserves.intake(body, lot, amount, source=f"{row.name} · {evidence}")
        self._draw(row, price, evidence)
        self._log(first, "gather", key, body, lot, amount, evidence=evidence)
        return result

    def nurture(self, key, body, plot, *, evidence):
        """Pay once per planted crop for a bounded increase before season and qi limits."""
        row, circuit = self._ready(key, body, "garden")
        c, plot, evidence = self._c, label(plot), label(evidence)
        crop = c.husbandry._plots[plot]
        if (c.estates.get(crop.estate).place != row.place or plot in self._crops
                or not c.estates.can_spend(crop.estate, c.people.owner(body))):
            raise ValueError("tend a local authorised crop once")
        first = len(c._journal)
        self._draw(row, self._pulse(row, crop.plots), evidence)
        self._crops[plot] = min(2, circuit.strength)
        self._log(first, "nurture", key, body, plot, evidence=evidence)

    def conduct(self, key, body, gate, units, *, effect, evidence):
        """Spend on a real power passage, obeying its availability and remaining throughput."""
        row, _ = self._ready(key, body, "passage")
        c, gate, evidence, effect = self._c, label(gate), label(evidence), label(effect)
        cost = self._pulse(row, _whole(units))
        if c.gates.get(gate).origin != row.place or cost > row.stored:
            raise ValueError("supply a connected and adequately powered gate")
        first = len(c._journal)
        trip = c.gates.conduct(gate, "power", units, effect=effect, reason=evidence)
        self._draw(row, cost, evidence)
        self._log(first, "conduct", key, body, gate, units, effect=effect, evidence=evidence)
        return trip

    def watch(self, key, body, seconds, *, factor, evidence):
        """One bounded change of local rate in a linked child world. Restore the prior rate."""
        row, circuit = self._ready(key, body, "time")
        c, evidence = self._c, label(evidence)
        world = c.atlas.place(row.place).world
        prior = c._clocks[world].rate
        factor, seconds = _amount(factor), _amount(seconds)
        cost = self._pulse(row) * seconds * abs(factor - 1)
        if (not c._clocks[world].parent or factor == 1 or not F(1, 1 + circuit.strength) <= factor <= 1 + circuit.strength
                or self._clock(row) + seconds / 60 > row.until or cost > row.stored):
            raise ValueError("keep the watch within a paid child clock and its amplification")
        # Validate the public advance before changing any clock history.
        duration = c.reference_duration(world, seconds / 60) / factor
        if c.turns.current() or c.sustained.running():
            raise ValueError("settle existing exchanges and instructions first")
        if c.renewal_flow.active or c.regeneration.active:
            c.intervals.require_clear(duration)
        if not c.reserves._loading:
            from copy import deepcopy
            trial = deepcopy(c, {id(c._journal): list(c._journal)})
            trial.change_rate(world, prior * factor, evidence)
            trial.advance(duration)
        first = len(c._journal)
        c.change_rate(world, prior * factor, evidence)
        try:
            c.advance(duration)
        finally:
            c.change_rate(world, prior, evidence)
            del c._journal[first:]
        self._draw(self.get(key), cost, evidence)
        self._log(first, "watch", key, body, seconds, factor=factor, evidence=evidence)
        return duration

    def observe(self, key, body, subject, *, x_m, y_m=0, evidence, hidden_by=""):
        """Sense one adjudicated movement. A matched veil can hide it, consuming both pulses."""
        row, circuit = self._ready(key, body, "alarm")
        c, subject, evidence = self._c, label(subject), label(evidence)
        c.harvest._present(subject, row.place)
        if not self.covers(key, x_m, y_m):
            raise ValueError("the subject is outside the field")
        cost = self._pulse(row)
        if row.stored < cost:
            raise ValueError("recharge the alarm")
        first = len(c._journal)
        hidden = False
        if hidden_by:
            other, veil = self._ready(hidden_by, subject, "conceal")
            if other.key == row.key or not self.covers(hidden_by, x_m, y_m):
                raise ValueError("bring an independent veil covering the subject")
            hidden = other.rank + veil.strength >= row.rank + circuit.strength
            self._draw(other, self._pulse(other), evidence)
        self._draw(row, cost, evidence)
        if not hidden:
            self._readings.setdefault(row.key, []).append((c.now, subject, evidence))
        self._log(first, "observe", key, body, subject, x_m=F(x_m), y_m=F(y_m),
                  evidence=evidence, hidden_by=hidden_by)
        return not hidden

    def readings(self, key):
        return tuple(self._readings.get(self.get(key).key, ()))

    def brief(self, key):
        row, circuit = self.get(key), self.circuit(key)
        yield f"{row.name} · {grade_record(row.grade).name} · quality {row.quality} · realm {row.rank}"
        yield f"{row.topology} · {len(circuit.live)} live · support {circuit.strength}/4"
        yield f"Store {row.stored}/{row.capacity} · {row.radius_m} m · {row.place}"
        if row.active:
            yield f"Paid through local minute {row.until}"
        if row.spirit:
            yield f"{row.spirit} · {row.mandate}"
        if circuit.missing:
            yield "Inspect " + ", ".join(circuit.missing)
        if row.stored and "guard" in row.roles and row.active and circuit.strength:
            yield f"Remaining pressure capacity {self.estimate(key, 10**6).absorbed}"

    def _replay(self, event):
        op, args, options = event
        args, options = list(args), options.copy()
        if op == "install":
            options["anchors"] = tuple(Anchor(**a) for a in options["anchors"])
        elif op == "charge" and not options["stone"]:
            args[2] = F(args[2])
        elif op in ("watch", "activate", "gather"):
            args[-1] = F(args[-1])
        elif op not in ("permit", "hand_over", "charge", "end", "intercept", "protect", "bind",
                         "investigate", "counter", "repair", "nurture", "conduct", "observe", "volley"):
            raise ValueError("unknown formation event")
        for k in ("x_m", "y_m", "distance_m", "capacity", "factor"):
            if k in options:
                options[k] = F(options[k])
        getattr(self, op)(*args, **options)
