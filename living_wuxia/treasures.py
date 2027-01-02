"""Material, personal and spiritual histories of the *same* market object.

The keeper establishes what a found object can do. Its carrier, condition,
parts, title, the spirit's consent and the available power are live checks.
"""
from dataclasses import asdict, dataclass, replace
from fractions import Fraction
from math import ceil

from .combat_moves import KINDS
from .energy_scale import energy_scale
from .geography import label
from .grades import finish_factors, grade
from .harvest import _count
from .kinetics import kinetics
from .training import _distinct

# Additional output, in percent. This never multiplies an opposed roll.
_AMPLIFICATION = (
    (2, 4, 7, 10), (8, 12, 16, 20), (15, 20, 25, 30), (25, 32, 40, 50),
    (40, 55, 70, 90), (70, 90, 115, 150), (100, 140, 180, 225),
    (175, 225, 300, 400), (300, 400, 550, 750), (500, 750, 1000, 1500),
    (1000, 1500, 2500, 5000),
)
INTELLIGENCE = ("inert", "response", "instinct", "awareness", "intelligence",
                "self-awareness", "independent spirit", "manifested", "independent existence")
BONDS = ("recognised", "attuned", "blood", "soul", "life", "dao", "world")
_EFFECTS = {"weapon": ("force", "pierce", "reach", "scar"),
            "armour": ("intercept",), "utility": ("supply", "storage")}


def _range(value, low, high):
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f"expected an integer in {low}…{high}")
    return value


def _forge(c, estate, index, quality):
    """One unoccupied physical station must supply both properties."""
    eligible = c.fabrication._free(estate, "forge", grade(index).major)
    station = max(eligible, key=lambda row: (row[3], -row[4]), default=None)
    if not station or station[3] < quality:
        raise ValueError("no free forge of the required grade and workmanship")
    return station[0], station[3]


def amplification(index, quality=3):
    g = grade(index)
    return _AMPLIFICATION[g.major-1][g.division-1] * finish_factors(quality)[0]


@dataclass(frozen=True, slots=True)
class Artifice:
    """One measured circuit. Rank rates this output alone, never its bearer."""

    name: str
    effect: str
    rank: int
    tier: str = "signature"
    source: str = "core"
    path: str = ""
    stage: int = 1
    parts: tuple[str, ...] = ()
    support: str = ""

    def __post_init__(self):
        object.__setattr__(self, "name", label(self.name))
        object.__setattr__(self, "parts", _distinct(self.parts))
        _range(self.rank, 1, 30)
        _range(self.stage, 1, 12)
        if self.source not in ("core", "bearer") or self.tier not in (
                "ordinary", "advanced", "signature", "ultimate"):
            raise ValueError("name a source and a measured release tier")
        if self.effect == "scar" and not self.path:
            raise ValueError("a Dao wound requires its originating path")
        for name in ("path", "support"):
            if getattr(self, name) != "":
                object.__setattr__(self, name, label(getattr(self, name)))

    @property
    def cost(self):
        return max(1, energy_scale(self.rank).cost(self.tier))


@dataclass(frozen=True, slots=True)
class Relic:
    kind: str
    grade: int
    origin: str
    quality: int = 3
    capacity: int = 0
    throughput: int = 0
    powers: tuple[Artifice, ...] = ()
    mass_g: int = 0
    volume_ml: int = 0
    estate: str = ""
    intelligence: int = 0
    spirit: str = ""
    agreement: str = ""
    affinity: str = ""
    vulnerability: str = ""

    def __post_init__(self):
        g = grade(self.grade)
        _range(self.quality, 1, 5)
        _range(self.intelligence, 0, 8)
        for field in ("origin", "kind", "estate", "spirit", "agreement", "affinity", "vulnerability"):
            if field in ("origin", "kind") or getattr(self, field) != "":
                object.__setattr__(self, field, label(getattr(self, field)))
        for n in (self.capacity, self.throughput, self.mass_g, self.volume_ml):
            _count(n, zero=True)
        if self.vulnerability and self.vulnerability not in KINDS:
            raise ValueError("choose a supported material vulnerability")
        if bool(self.spirit) != (self.intelligence >= 5) or bool(self.spirit) != bool(self.agreement):
            raise ValueError("a self-aware spirit needs a person and terms of cooperation")
        powers = tuple(self.powers)
        object.__setattr__(self, "powers", powers)
        for power in powers:
            if type(power) is not Artifice or power.effect not in _EFFECTS.get(self.kind, _EFFECTS["utility"]):
                raise ValueError("choose effects supported by this implement")
            if power.rank > g.realms[1] or power.cost > self.throughput:
                raise ValueError("output exceeds the tested grade or conduit")
            if power.source == "core" and power.cost > self.capacity:
                raise ValueError("the core cannot hold even one release")
            if power.effect in ("supply", "intercept") and power.source != "core":
                raise ValueError("supply and reactive shielding must feed from its independent store")
        _distinct(p.name for p in powers)
        if (bool(self.mass_g) != bool(self.volume_ml)
                or any(p.effect == "storage" for p in powers) != bool(self.mass_g)):
            raise ValueError("spatial storage needs a gate and two finite limits")


@dataclass(frozen=True, slots=True)
class TreasureState:
    relic: Relic
    charge: int
    integrity: int = 100
    selection: str = ""
    bond: str = ""
    bearer: str = ""
    anchor: str = ""
    broken: tuple[str, ...] = ()
    cargo: tuple[tuple[str, int, int], ...] = ()
    uses: int = 0
    growth: int = 0
    salvaged: bool = False


@dataclass(frozen=True, slots=True)
class Release:
    power: Artifice
    bonus: int
    output: Fraction
    cost: int
    damage: int


class Treasures:
    def __init__(self, session):
        self._session = session
        self._items = {}
        self._history = {}
        self._stored = {}

    def __contains__(self, key):
        return key in self._items

    def get(self, key):
        return self._items[label(key)]

    def history(self, key):
        return tuple(self._history[label(key)])

    def _record(self, key, state, reason):
        self._items[key] = state
        self._history.setdefault(key, []).append((self._session.now, reason, state))

    def _log(self, first, method, key, *args, **options):
        self._session._journal[first:] = [["treasures", method, [key, *args], options]]

    def appraise(self, key, relic, *, evidence, charge=0, integrity=100):
        """Identify a found original or specify functions of a finished project once."""
        c, key, evidence = self._session, label(key), label(evidence)
        item = c.markets.ware(key)
        if (key in self._items or key in self._stored or item.stone or c.markets.listing(key)
                or type(relic) is not Relic):
            raise ValueError("inspect an available original once")
        _range(charge, 0, relic.capacity)
        _range(integrity, 0, 100)
        if not integrity and charge:
            raise ValueError("a shattered core cannot retain energy")
        if relic.kind in ("weapon", "armour"):
            p = c.armaments.profile(key)
            if (p.kind, p.grade, p.quality) != (relic.kind, grade(relic.grade).major, relic.quality):
                raise ValueError("match the material survey, grade family and measured finish")
            if p.release and any(a.source == "bearer" for a in relic.powers):
                raise ValueError("a separately metered forge release needs an independent core")
        elif key in c.armaments._profiles:
            raise ValueError("use the original equipment role")
        elif key in c.fabrication._jobs:
            job = c.fabrication._ready(key, "tool")
            if (job.recipe.grade, c.creation.get(key).finish.quality) != (
                    grade(relic.grade).major, relic.quality):
                raise ValueError("match the finished tool and its measured grade")
        if relic.estate and c.estates.get(relic.estate).place != item.place:
            raise ValueError("install an estate treasure at its actual site")
        if relic.affinity:
            c.paths.get(relic.affinity)
        if relic.spirit:
            self._terms(relic)
        for a in relic.powers:
            if a.path:
                c.paths.get(a.path)
            if a.support and (a.support == key or a.support in c.fabrication._jobs
                              or key not in c.creation.link(a.support).parts):
                raise ValueError("the inscription needs a physical seat on this object")
        state = TreasureState(relic, charge, integrity)
        self._record(key, state, evidence)
        self._log(len(c._journal), "appraise", key, asdict(relic), evidence=evidence,
                  charge=charge, integrity=integrity)
        return state

    def _terms(self, relic):
        c = self._session
        c.people.person(relic.spirit)
        if relic.spirit not in c.social.proposal(relic.agreement).participants:
            raise ValueError("the spirit must be able to decline its own terms")

    def _held(self, key, body):
        c = self._session
        item = c.markets._held(key, body)
        if c.markets.listing(key) or self.get(key).salvaged:
            raise ValueError("a consigned or dismantled treasure is unavailable")
        return item

    def _rank(self, body):
        c = self._session
        owner = c.people.owner(body)
        return c.energy._rank(body) if owner in c.progression._history else 0

    def require(self, key, body):
        """A transfer of title never transfers a soul bond or the spirit's assent."""
        if key not in self._items:
            return
        c, state = self._session, self.get(key)
        relic, person = state.relic, c.people.owner(body)
        item = self._held(key, body)
        if relic.estate:
            if c.estates.get(relic.estate).place != item.place:
                raise ValueError("this device is outside its estate")
            c.estates._permit(relic.estate, person)
        if relic.spirit:
            c.people._active(relic.spirit)
            proposal = c.social.proposal(relic.agreement)
            if (person not in (proposal.proposer, *proposal.participants)
                    or not c.social.agreed(relic.agreement)):
                raise ValueError("the spirit has not agreed to serve this bearer")
        if state.bond == "world":
            if c.atlas.place(item.place).world != state.anchor:
                raise ValueError("outside the bound world")
        elif state.bond == "blood":
            if state.anchor not in c.dao.traits(body):
                raise ValueError("this body lacks the bound bloodline")
        elif state.bond == "dao":
            if not c.dao.stage(person, state.anchor) or c.dao.pressure(person, state.anchor) >= 4:
                raise ValueError("the Dao cannot currently sustain the bond")
        elif state.bond and state.bearer != person:
            raise ValueError("the bond recognises another person")
        if state.bond == "attuned" and body != state.anchor:
            raise ValueError("attunement belongs to a specific body")

    def bind(self, key, body, bond, *, evidence, anchor=""):
        c, key, body, evidence = self._session, label(key), label(body), label(evidence)
        s = self.get(key)
        self.require(key, body)
        person = c.people.owner(body)
        if s.bond or bond not in BONDS or c.markets.ware(key).owner != person:
            raise ValueError("the owner must hold a free treasure")
        if bond == "blood":
            if label(anchor) not in c.dao.traits(body):
                raise ValueError("supply a demonstrated bloodline trait")
        elif bond == "dao":
            if not c.dao.stage(person, label(anchor)):
                raise ValueError("comprehend the anchor first")
        elif bond == "world":
            anchor = c.atlas.place(c.atlas.position(body)).world
        else:
            anchor = body
        self._record(key, replace(s, bearer=person, bond=bond, anchor=anchor), evidence)
        self._log(len(c._journal), "bind", key, body, bond, evidence=evidence, anchor=anchor)

    def _backlash(self, key, s, evidence):
        c = self._session
        if (s.bond == "life" and c.people._owners.get(s.anchor) == s.bearer
                and c.people.experience(s.bearer).state != "ended"):
            incident = f"life/{key}/{len(self.history(key))}"
            c.integrity.harm(s.anchor, incident, losses={"spirit": 26, "vitality": 12},
                             site="life bond", evidence=evidence)

    def sever(self, key, body, *, evidence):
        c, key, body, evidence = self._session, label(key), label(body), label(evidence)
        s = self.get(key)
        self._held(key, body)
        if not s.bond or c.people.owner(body) != s.bearer:
            raise ValueError("only the original partner can relinquish a bond")
        first = len(c._journal)
        self._backlash(key, s, evidence)
        self._record(key, replace(s, bond="", bearer="", anchor="", selection=""), evidence)
        self._log(first, "sever", key, body, evidence=evidence)

    def preview(self, key, body, power=None):
        c, s = self._session, self.get(key)
        self.require(key, body)
        r = s.relic
        name = s.selection if power is None else label(power)
        a = next((p for p in r.powers if p.name == name), None)
        if not a or not s.integrity or set(s.broken).intersection(a.parts):
            raise ValueError("no intact circuit for that function")
        if r.kind in ("weapon", "armour") and not c.armaments.profile(key).condition:
            raise ValueError("reconstruct the broken implement first")
        if a.support:
            link = c.creation.link(a.support)
            if link.ended or key not in link.parts or link.charges == 0:
                raise ValueError("its inscription has been exhausted or removed")
            site = c.creation._together(link.parts)
            if ((link.place and not c.atlas.contains(link.place, site))
                    or (link.function.agreement and not c.social.agreed(link.function.agreement))
                    or not set(link.function.traits) <= c.dao.traits(body)):
                raise ValueError("this inscription cannot answer here")
        person = c.people.owner(body)
        if a.path and (c.dao.stage(person, a.path) < a.stage or c.dao.pressure(person, a.path) >= 4
                       or c.dao.level(person, a.path, "compatibility") < 0):
            raise ValueError("the wielder cannot express this Dao")
        if a.source == "core":
            if s.charge < a.cost:
                raise ValueError("the independent store is exhausted")
        else:
            c.reserves.check(body, {"qi": a.cost})
        # Deep stores are not large outlets. A cracked channel may still fire,
        # but carrying the rated load through it worsens the fracture.
        safe = max(1, r.throughput * s.integrity // 100)
        damage = min(s.integrity, ceil(Fraction(max(0, a.cost-safe) * 10, safe)))
        amp = amplification(r.grade, r.quality) * s.integrity / 100
        if r.affinity and c.dao.stage(person, r.affinity) and c.dao.pressure(person, r.affinity) < 4:
            amp *= Fraction(11, 10)
        output = a.cost * (1 + amp / 100)
        # Combat force is logarithmic (three points per realm). A powered
        # edge can bridge a gap. A lower-order emission cannot multiply its user.
        gap = a.rank - self._rank(body)
        boost = (ceil(output / a.cost) - 1).bit_length()
        bonus = max(0, 3 * gap) + max(0, boost + min(0, gap))
        return Release(a, bonus, output, a.cost, damage)

    def select(self, key, body, power="", *, reason):
        key, body, reason = map(label, (key, body, reason))
        self.require(key, body)
        s = self.get(key)
        if power != "":
            power = label(power)
            self.preview(key, body, power)
        self._record(key, replace(s, selection=power), reason)
        self._log(len(self._session._journal), "select", key, body, power, reason=reason)

    def recharge(self, key, body, amount, *, reason, stone=""):
        c, key, body, reason = self._session, label(key), label(body), label(reason)
        self.require(key, body)
        s = self.get(key)
        if not s.integrity or _count(amount) > min(s.relic.throughput, s.relic.capacity-s.charge):
            raise ValueError("no safe room for that input")
        first = len(c._journal)
        if stone != "":
            if c.markets.ware(stone).stone is None or c.markets.ware(stone).stone.unit != "qi":
                raise ValueError("measure the stone in refined qi")
            c.markets.drain(stone, body, amount, reason)
        else:
            c.reserves.spend(body, {"qi": amount}, reason=reason)
        self._record(key, replace(s, charge=s.charge + amount), reason)
        self._log(first, "recharge", key, body, amount, reason=reason, stone=stone)
        return self.get(key).charge

    def _consume(self, key, body, release, target, reason, *, metered=False):
        """The caller owns the journal entry. Combat meters personal costs together."""
        c, s, p = self._session, self.get(key), release.power
        if p.support:
            link = c.creation.link(p.support)
            c.creation.activate(p.support, body, link.parts, target=target, result=reason,
                                access="Linked through " + key)
        charge = s.charge
        if p.source == "core":
            charge -= release.cost
        elif not metered:
            c.reserves.spend(body, {"qi": release.cost}, reason=reason)
        self._record(key, replace(s, charge=charge, uses=s.uses+1), f"{p.name} · {target} · {reason}")
        if release.damage:
            self._fracture(key, release.damage, "", "Conduit overloaded · " + reason)

    def supply(self, key, body, target, *, reason):
        """Deliver a measured release to an actual local pool, never amplify fuel."""
        c, key, body, target, reason = self._session, *map(label, (key, body, target, reason))
        release = self.preview(key, body)
        if release.power.effect != "supply":
            raise ValueError("select a supply function first")
        c.harvest._present(target, c.atlas.position(body))
        pool = c.reserves.get(c.reserves._body(target), "qi")
        if pool.innate or release.cost > min(pool.capacity-pool.amount, pool.outlet):
            raise ValueError("the recipient cannot accept that release")
        first = len(c._journal)
        self._consume(key, body, release, target, reason)
        c.reserves.recover(target, "qi", release.cost, reason=reason)
        self._log(first, "supply", key, body, target, reason=reason)
        return release.cost

    def _gate(self, key, body):
        release = self.preview(key, body)
        if release.power.effect != "storage":
            raise ValueError("select a storage function first")
        return release

    def store(self, key, body, item, *, mass_g, volume_ml, reason):
        c, key, body, item, reason = self._session, *map(label, (key, body, item, reason))
        release, s = self._gate(key, body), self.get(key)
        ware = c.markets._held(item, body)
        if (item == key or c.keeping.current(item) or c.markets.listing(item)
                or ware.owner != c.people.owner(body)
                or item in self._items and (self.get(item).relic.mass_g or self.get(item).relic.estate)):
            raise ValueError("store one's own loose, unencumbered goods without nesting")
        _count(mass_g)
        _count(volume_ml)
        job = c.fabrication._jobs.get(item)
        if item in c.armaments._profiles or (job and job.recipe.kind in ("weapon", "armour")):
            if c.armaments.profile(item).mass_g > mass_g:
                raise ValueError("respect the measured weight of the item")
        cargo = s.cargo + ((item, mass_g, volume_ml),)
        if sum(row[1] for row in cargo) > s.relic.mass_g or sum(row[2] for row in cargo) > s.relic.volume_ml:
            raise ValueError("the pocket cannot bear this load")
        first = len(c._journal)
        self._consume(key, body, release, item, reason)
        self._stored[item] = key
        c.markets._place_ware(item, replace(ware, holder="inside/" + key))
        self._record(key, replace(self.get(key), cargo=cargo), reason)
        self._log(first, "store", key, body, item, mass_g=mass_g, volume_ml=volume_ml, reason=reason)

    def retrieve(self, key, body, item, *, reason):
        c, key, body, item, reason = self._session, *map(label, (key, body, item, reason))
        release, s = self._gate(key, body), self.get(key)
        if self._stored.get(item) != key:
            raise ValueError("this object is not in that pocket")
        ware = c.markets.ware(item)
        if ware.owner != c.people.owner(body):
            raise ValueError("return the pocket to the cargo's owner")
        first = len(c._journal)
        self._consume(key, body, release, item, reason)
        del self._stored[item]
        c.markets._place_ware(item, replace(ware, holder=body, place=c.atlas.position(body)))
        self._record(key, replace(self.get(key), cargo=tuple(t for t in s.cargo if t[0] != item)), reason)
        self._log(first, "retrieve", key, body, item, reason=reason)

    def _fracture(self, key, amount, part, reason):
        s = self.get(key)
        remains = max(0, s.integrity - amount)
        if not remains and s.integrity:
            self._backlash(key, s, reason)
        broken = s.broken + ((part,) if part and part not in s.broken else ())
        self._record(key, replace(s, integrity=remains, broken=broken,
                                   charge=s.charge if remains else 0), reason)

    def damage(self, key, amount, *, reason, part=""):
        key, reason = label(key), label(reason)
        s = self.get(key)
        if part != "" and not any(part in p.parts for p in s.relic.powers):
            raise ValueError("identify a real part")
        if not s.integrity or s.salvaged:
            raise ValueError("the spiritual structure is already lost")
        first = len(self._session._journal)
        self._fracture(key, _count(amount), part, reason)
        self._log(first, "damage", key, amount, part=part, reason=reason)

    def _collision(self, key, load, kind, *, ruined=False):
        """A spiritual fracture is independent of the chipped edge or spent fuel."""
        s = self.get(key)
        if not s.integrity:
            return
        limit = 3 * grade(s.relic.grade).realms[1]
        excess = max(0, (load or 0) - limit)
        shock = excess + (5 if kind == s.relic.vulnerability else 0)
        if ruined or shock:
            self._fracture(key, 100 if ruined else shock, "", f"{kind} impact · {load}")

    def handling(self, body, profile):
        """Return exact local milliseconds. Mass slows a weak arm even if the core fires."""
        rank = self._rank(body)
        k = kinetics(rank) if rank else None
        limit = 1000 * (k.lift_kg[1] if k else 120)
        if profile.mass_g > limit:
            raise ValueError("the body cannot lift this implement")
        if not k or rank <= 3:
            return profile.delay
        leverage = 4 if profile.kind == "armour" else 1
        return Fraction(k.reaction_us, 1000) * Fraction(100 * profile.mass_g, leverage * limit)

    def refit(self, key, body, lot, *, estate, reason, operation="repair", part="",
              spirit="", agreement=""):
        """A workshop consumes real local stock. A paid refit never replaces title."""
        key, body, lot, estate, reason = map(label, (key, body, lot, estate, reason))
        c, s = self._session, self.get(key)
        item = self._held(key, body)
        r, gear = s.relic, s.relic.kind in ("weapon", "armour")
        if c.estates.get(estate).place != item.place:
            raise ValueError("use a local forge rated for this family")
        c.estates._permit(estate, c.people.owner(body))
        bank, skill = _forge(c, estate, r.grade, r.quality)
        if not skill or c.harvest.lot(lot).holder != body:
            raise ValueError("need a working forge and accessible materials")
        cost = grade(r.grade).major
        wear = c.armaments._wear.get(key, 0)
        if operation == "repair":
            if part and part not in s.broken:
                raise ValueError("name a broken part")
            if not (wear or s.integrity < 100 or part):
                raise ValueError("no outstanding damage to repair")
            if not s.integrity or gear and not c.armaments.profile(key).condition:
                cost *= 2
            points = 10 * skill
            result = replace(s, integrity=min(100, s.integrity + points),
                             broken=tuple(x for x in s.broken if x != part))
            wear = max(0, wear - points)
        elif operation == "nourish":
            self.require(key, body)
            if not r.capacity or s.growth >= 4 or s.uses < (s.growth + 1) * 3:
                raise ValueError("each growth needs three more uses of a living core")
            grown = replace(r, capacity=r.capacity + max(1, r.capacity * skill // 50))
            result = replace(s, relic=grown, growth=s.growth + 1)
        elif operation == "awaken":
            self.require(key, body)
            if s.uses < 3 * (r.intelligence + 1):
                raise ValueError("more experience is needed before awakening")
            if r.spirit and (spirit or agreement):
                raise ValueError("preserve the existing person")
            grown = replace(r, intelligence=r.intelligence+1, spirit=r.spirit or spirit,
                            agreement=r.agreement or agreement)
            if grown.spirit:
                self._terms(grown)
            result = replace(s, relic=grown)
        else:
            raise ValueError("choose repair, nourish or awaken")
        first = len(c._journal)
        c.harvest.use(lot, cost, reason=reason)
        c.estates.wear(estate, bank, 1, reason=reason)
        if gear:
            c.armaments._wear[key] = wear
        self._record(key, result, reason)
        self._log(first, "refit", key, body, lot, estate=estate, reason=reason,
                  operation=operation, part=part, spirit=spirit, agreement=agreement)
        return result

    def salvage(self, key, body, recipient, *, reason):
        """Strip the old core into another compatible device without minting fuel."""
        key, body, recipient, reason = map(label, (key, body, recipient, reason))
        self.require(key, body)
        self.require(recipient, body)
        s, target = self.get(key), self.get(recipient)
        c = self._session
        if (key == recipient or s.cargo or s.bond or s.relic.spirit or not s.charge
                or c.markets.ware(key).owner != c.people.owner(body)
                or target.relic.affinity != s.relic.affinity or not target.integrity):
            raise ValueError("strip a free, owned, compatible, unoccupied core")
        amount = min(s.charge, target.relic.throughput, target.relic.capacity-target.charge)
        if not amount:
            raise ValueError("no room for salvaged energy")
        first = len(c._journal)
        if s.relic.kind in ("weapon", "armour"):
            c.armaments._wear[key] = 100
        self._record(key, replace(s, charge=0, integrity=0, salvaged=True), reason)
        self._record(recipient, replace(target, charge=target.charge + amount), reason)
        self._log(first, "salvage", key, body, recipient, reason=reason)
        return amount

    def value(self, key, market, *, replacement=0, freight=0):
        c, s = self._session, self.get(key)
        r = s.relic
        product = r.kind if r.kind in ("weapon", "armour") else "tool"
        g = grade(r.grade)
        base = c.economy.ask(market, product, quality=r.quality, grade=g.major, division=g.division,
                             replacement=replacement, freight=freight)
        physical = c.armaments.profile(key).condition if product != "tool" else 100
        service = min(physical, s.integrity) if r.powers else physical
        return max(1, ceil(Fraction(base * service, 100)))

    def brief(self, body):
        """Private inspection for the keeper. Do not leak hidden functions into narration."""
        c, lines = self._session, []
        for key, s in self._items.items():
            ware = c.markets.ware(key)
            if ware.holder != body or ware.place != c.atlas.position(body):
                continue
            r, status = s.relic, "dormant"
            try:
                self.require(key, body)
                if s.selection:
                    t = self.preview(key, body)
                    status = f"{s.selection} · {t.cost} {t.power.source} qi · overload {t.damage}"
            except (ValueError, KeyError) as e:
                status = f"Unavailable ({e})"
            lines.append(f"{key} · {grade(r.grade).name} · {r.origin} · {s.bond or 'unbound'} · "
                         f"{INTELLIGENCE[r.intelligence]} · integrity {s.integrity}% · "
                         f"core {s.charge}/{r.capacity} · {status}")
        return tuple(lines)

    def _replay(self, event):
        match event:
            case ["appraise", [key, dict() as r], dict() as opts]:
                fields = dict(r, powers=tuple(Artifice(**p) for p in r["powers"]))
                self.appraise(key, Relic(**fields), **opts)
            case [name, list() as args, dict() as opts] if name in (
                    "bind", "sever", "select", "recharge", "supply", "store", "retrieve",
                    "damage", "refit", "salvage"):
                getattr(self, name)(*args, **opts)
            case _:
                raise ValueError("unknown treasure operation")
