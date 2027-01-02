"""A made body can carry a person, an order, or eventually a will of its own.

Deployment windows are prepaid in local minutes. The reserve book remains the
only source of qi. Memories left in a disconnected shell require recovery.
"""
from dataclasses import asdict, dataclass, replace
from fractions import Fraction
from math import ceil

from .energy import Constitution
from .energy_scale import energy_scale
from .forms import Vessel as Embodiment
from .geography import label
from .grades import finish_factors, grade
from .harvest import _count
from .identity import Body, Person
from .reserves import Reserve
from .training import _distinct
from .treasures import INTELLIGENCE, _forge

_COMPONENTS = {"frame": ("step", "travel"), "limbs": ("craft", "strike", "labour"),
               "senses": ("observe", "watch"), "relay": ("receive", "command"),
               "core": ("circulate", "invoke", "combat")}
_DUTIES = ("watch", "labour", "deliver")


@dataclass(frozen=True, slots=True)
class Vessel:
    kind: str
    body: Body
    grade: int
    rank: int
    purpose: str
    material: str
    link: str
    memory: str
    quality: int = 3
    intelligence: int = 0
    duties: tuple[str, ...] = ()
    passive: bool = False
    anchor: str = ""

    def __post_init__(self):
        for name in ("kind", "purpose", "material", "link", "memory", "anchor"):
            if name != "anchor" or self.anchor != "":
                object.__setattr__(self, name, label(getattr(self, name)))
        if type(self.body) is not Body or type(self.passive) is not bool:
            raise ValueError("specify a body and how its senses reach the controller")
        finish_factors(self.quality)
        if _count(self.rank) > grade(self.grade).realms[1]:
            raise ValueError("measure a shell within the material's supported realm")
        if _count(self.intelligence, zero=True) >= len(INTELLIGENCE):
            raise ValueError("intelligence ranges from zero to eight")
        duties = _distinct(self.duties)
        if set(duties) - set(_DUTIES):
            raise ValueError("choose demonstrated autonomous duties")
        object.__setattr__(self, "duties", duties)

    @property
    def constitution(self):
        q = finish_factors(self.quality)[0]
        fraction = q * Fraction(6 + grade(self.grade).division, 10)
        return Constitution(dantian=fraction, output=fraction, circulation=fraction, control=q)


@dataclass(frozen=True, slots=True)
class Order:
    duty: str
    site: str
    issuer: str
    subject: str
    due: Fraction
    duration: int
    sense: str
    recipient: str
    message: str
    agreement: str
    wage: int


@dataclass(frozen=True, slots=True)
class Incarnation:
    design: Vessel
    creator: str
    integrity: int = 100
    damage: tuple[str, ...] = ()
    status: str = "idle"
    world: str = ""
    until: Fraction = Fraction()
    duty: Order | None = None
    memories: tuple[tuple[str, str], ...] = ()
    experience: int = 0
    upgrades: int = 0


class Incarnations:
    def __init__(self, session):
        self._c = session
        self._shells = {}
        self._history = {}

    def __contains__(self, key):
        return key in self._shells

    def get(self, key):
        return self._shells[label(key)]

    def history(self, key):
        return tuple(self._history[label(key)])

    def _record(self, key, state, reason):
        self._shells[key] = state
        self._history.setdefault(key, []).append((self._c.now, reason, state))
        return state

    def _log(self, first, action, *args, **options):
        self._c._journal[first:] = [["incarnations", action, list(args), options]]

    def rank(self, key, attained):
        return min(attained, self.get(key).design.rank) if key in self else attained

    def _existing(self, key):
        s = self.get(key)
        if (key not in self._c.people._owners or s.status in ("merged", "destroyed")
                or self._c.people.experience(self._c.people.owner(key)).state == "ended"):
            raise ValueError("this shell is only a historical record")
        return s

    def _anchor(self, key, design):
        c = self._c
        if design.anchor:
            site = c.estates.get(design.anchor)
            if site.place != c.atlas.position(key) or not c.estates._active(design.anchor):
                raise ValueError("the shell lacks its local estate anchor")

    def _workshop(self, artisan, design, estate, lot):
        c = self._c
        site = c.atlas.position(artisan)
        c.harvest._present(artisan, site)
        c.endurance.require(artisan, "craft")
        unit = grade(design.grade).major
        if (c.estates.get(estate).place != site
                or c.harvest.lot(lot).holder != artisan or c.harvest.available(lot) < unit):
            raise ValueError("use local stock and a forge meeting grade and workmanship")
        c.estates._permit(estate, c.people.owner(artisan))
        return (unit, *_forge(c, estate, design.grade, design.quality))

    def _install(self, key, design, reason):
        c = self._c
        source = c.forms.vessel(key)
        self._record(key, Incarnation(design, source.creator), reason)
        c.energy.adopt(key, full=False, evidence=reason, centre="crafted core",
                       constitution=design.constitution)
        # Mechanical work, like cultivation, starts unfunded.
        stamina = 40 * design.quality
        c.reserves.set(key, "stamina", Reserve(0, stamina, stamina // 5), reason=reason)
        return self.get(key)

    def assemble(self, key, artisan, design, *, estate, lot, reason):
        """Consume one real set of parts and pay the local time of embodiment."""
        key, artisan, estate, lot, reason = map(label, (key, artisan, estate, lot, reason))
        c = self._c
        if type(design) is not Vessel or key in self or key in c.people._bodies:
            raise ValueError("choose a new vessel identity")
        self._anchor(artisan, design)
        units, bank, skill = self._workshop(artisan, design, estate, lot)
        embodied = Embodiment(design.body, design.material, design.link, design.purpose, design.memory)
        rank = c.energy._rank(artisan)
        costs = {"qi": energy_scale(rank).ordinary} if rank >= 2 else {"stamina": 1}
        duration = units * (6 - skill) * 10
        # Validate the embodiment before consuming the material. Stock expires
        # on the local clock so remove it at the start of the operation.
        owner = c.people.owner(artisan)
        if artisan in self and self.get(artisan).until <= c.reading(self.get(artisan).world) + duration:
            raise ValueError("the artisan's deployment must cover the assembly")
        c.people._prepare_attachment(owner, key, design.body, reason, design.passive)
        if key in c.atlas._positions or c.sustained.running() or c.turns.current():
            raise ValueError("need an unused body and an uninterrupted assembly window")
        world = c.atlas.place(c.atlas.position(artisan)).world
        c.intervals.require_clear(c.reference_duration(world, duration))
        c.reserves.check(artisan, costs)
        first = len(c._journal)
        c.harvest.use(lot, units, reason=reason)
        c.forms.embody(artisan, key, embodied, duration=duration, costs=costs,
                       reason=reason, passive=design.passive)
        c.estates.wear(estate, bank, 1, reason=reason)
        result = self._install(key, design, reason)
        self._log(first, "assemble", key, artisan, asdict(design), estate=estate, lot=lot, reason=reason)
        return result

    def recognise(self, key, design, *, evidence):
        """Measure an existing Forms vessel once, retaining its original costs and body."""
        key, evidence = label(key), label(evidence)
        c, item = self._c, self._c.forms.vessel(key)
        if (type(design) is not Vessel or key in self or c.people.owner(key) != item.creator
                or c.people.body(key) != design.body or c.energy.tracked(key)
                or (key, "stamina") in c.reserves._history or (key, "qi") in c.reserves._history
                or c.people.mind(item.creator).attachment(key).passive != design.passive):
            raise ValueError("inspect the original secondary vessel before funding it")
        self._anchor(key, design)
        c.progression.get(item.creator)
        c.reserves._body(key)
        first = len(c._journal)
        result = self._install(key, design, evidence)
        self._log(first, "recognise", key, asdict(design), evidence=evidence)
        return result

    def fuel(self, key, source, amount, *, reason, pool="qi"):
        c, key, source, reason = self._c, *map(label, (key, source, reason))
        self._existing(key)
        c.harvest._present(source, c.atlas.position(key))
        if source == key or pool not in ("qi", "stamina"):
            raise ValueError("use another local body with compatible energy")
        sink = c.reserves.get(key, pool)
        if _count(amount) > min(sink.outlet, sink.capacity - sink.amount):
            raise ValueError("the vessel cannot take that much at once")
        first = len(c._journal)
        c.reserves.spend(source, {pool: amount}, reason=reason)
        c.reserves.recover(key, pool, amount, reason=reason)
        self._log(first, "fuel", key, source, amount, pool=pool, reason=reason)
        return c.reserves.get(key, pool).amount

    def ready(self, key, *uses):
        if key not in self:
            return
        c, s = self._c, self._existing(key)
        self._anchor(key, s.design)
        if (s.status != "active" or not s.integrity or s.until <= c.reading(s.world)
                or s.world != c.atlas.place(c.atlas.position(key)).world):
            raise ValueError("deploy the shell in its current world before using it")
        if s.duty and any(use != "observe" for use in uses):
            raise ValueError("finish or cancel the standing order first")
        for part in s.damage:
            if set(uses).intersection(_COMPONENTS[part]):
                raise ValueError(f"repair the {part} first")

    def _expire(self):
        """The advancing clock owns this transition and any loss of maintained focus."""
        c = self._c
        for key, s in self._shells.items():
            if s.status != "active" or s.until > c.reading(s.world):
                continue
            self._stop(key, "Deployment spent", s)

    def _stop(self, key, reason, s):
        c = self._c
        if key in c.people._owners:
            owner = c.people.owner(key)
            life = c.people._lives[owner]
            if key in life.mind.focus:
                life.mind = life.mind.attend(tuple(k for k in life.mind.focus if k != key))
                c.arts._attention_changed(owner)
        self._record(key, replace(s, status="idle", duty=None), reason)

    def _cost(self, key, units):
        """Quote autonomous draw, including an impaired core, without taking attention."""
        c, s = self._c, self._existing(key)
        rank = c.energy._rank(key)
        pool = "stamina" if rank < 2 else "qi"
        price = ceil(units * max(1, energy_scale(rank).ordinary)
                     * finish_factors(s.design.quality)[2])
        stock = c.reserves.get(key, pool)
        safe = stock.outlet if pool == "stamina" else c.energy.profile(key).usable
        if ("core" in s.damage or price > min(stock.amount, safe * s.integrity / 100)
                or c.progression.sealed(c.people.owner(key), "circulate")):
            raise ValueError("the core cannot safely fund this instruction")
        return pool, price

    def quote(self, source, keys, *, duration):
        """One local launch. Every shell needs fuel and the controller pays coordination."""
        c = self._c
        keys = _distinct(keys)
        _count(duration)
        if not keys:
            raise ValueError("choose a nonempty deployment")
        person = c.people.owner(source)
        site = c.atlas.position(source)
        costs = {}
        for key in keys:
            s = self._existing(key)
            self._anchor(key, s.design)
            owner = c.people.owner(key)
            independent = owner == key
            if (s.status != "idle" or c.atlas.position(key) != site or not s.integrity
                    or (independent and source != key) or (not independent and owner != person)
                    or not c.people.mind(owner).attachment(key).connected):
                raise ValueError("each shell must be idle, present and under its own authority")
            costs[key] = self._cost(key, (duration + 9) // 10)
        if source not in keys:
            c.harvest._present(source, site)
            c.endurance.require(source, "command")
            rank = c.energy._rank(source)
            # Directing more than one's simultaneous capacity requires routing
            # each additional instruction through the existing channels.
            extra = max(0, len(keys) - c.people.mind(person).capacity)
            price = (len(keys) + extra**2) * max(1, energy_scale(rank).ordinary)
            pool = "qi" if rank >= 2 else "stamina"
            c.reserves.check(source, {pool: price})
            costs[source] = pool, price
        elif person != source or len(keys) > 1 or c.people.experience(person).state != "active":
            raise ValueError("only an independent person can start their own body")
        return costs

    def deploy(self, source, keys, *, duration, reason):
        c, source, reason = self._c, label(source), label(reason)
        keys = _distinct(keys)
        costs = self.quote(source, keys, duration=duration)
        world = c.atlas.place(c.atlas.position(source)).world
        first = len(c._journal)
        for who, (pool, price) in costs.items():
            if who not in keys:
                c.reserves.spend(who, {pool: price}, reason=reason)
                continue
            c.reserves._sustain(who, pool, price, 0, reason, None)
            self._record(who, replace(self.get(who), status="active", world=world,
                                      until=c.reading(world)+duration), reason)
        self._log(first, "deploy", source, keys, duration=duration, reason=reason)
        return costs

    def order(self, key, issuer, duty, subject, *, duration, reason, sense="", recipient="",
              message="", agreement="", wage=0):
        """Only a specifically demonstrated, prepaid task survives losing attention."""
        key, issuer, subject, reason = map(label, (key, issuer, subject, reason))
        c, s = self._c, self._existing(key)
        self.ready(key, "command", duty)
        owner = c.people.owner(key)
        for text in (sense, recipient, agreement, message):
            if text != "":
                label(text)
        if duty not in s.design.duties or s.design.intelligence < (2 if duty == "watch" else 1):
            raise ValueError("this body has no demonstrated routine for that task")
        if owner == key:
            if issuer != key:
                raise ValueError("an independent person chooses their own work")
        elif owner != c.people.owner(issuer) or not c.people.mind(owner).attachment(key).connected:
            raise ValueError("a new order needs the original controller and a working link")
        c.endurance.require(issuer, "command")
        site = c.atlas.position(key)
        due = c.reading(s.world) + _count(duration)
        if due >= s.until:
            raise ValueError("reserve time to finish before deployment ends")
        _count(wage, zero=True)
        if duty == "watch" and sense not in c.people.body(key).senses:
            raise ValueError("the observation needs a functioning sense")
        if duty == "deliver":
            label(message)
            c.harvest._present(recipient, site)
            if sense not in c.people.body(recipient).senses:
                raise ValueError("the intended recipient cannot receive this signal")
        if wage:
            terms = c.social.proposal(agreement)
            if (duty != "labour" or owner not in terms.participants or not c.social.agreed(agreement)
                    or terms.proposer == owner):
                raise ValueError("paid work needs a living agreement with an employer")
            c.markets._check(terms.proposer, owner, wage)
        elif agreement:
            raise ValueError("an agreement here is for paid labour")
        if duty != "deliver" and (message or recipient):
            raise ValueError("a recipient and message belong to a delivery")
        pool, price = self._cost(key, (duration + 29) // 30)
        task = Order(duty, site, issuer, subject, due, duration, sense, recipient, message, agreement, wage)
        first = len(c._journal)
        c.reserves._sustain(key, pool, price, 0, reason, None)
        self._record(key, replace(s, duty=task), reason)
        self._log(first, "order", key, issuer, duty, subject, duration=duration, reason=reason,
                  sense=sense, recipient=recipient, message=message, agreement=agreement, wage=wage)
        return task

    def complete(self, key, *, finding):
        c, key, finding = self._c, label(key), label(finding)
        s = self._existing(key)
        task, owner = s.duty, c.people.owner(key)
        if not task or c.reading(s.world) < task.due or c.atlas.position(key) != task.site:
            raise ValueError("no completed order at this location")
        self._anchor(key, s.design)
        first = len(c._journal)
        memories, units = s.memories, 0
        if task.duty == "watch":
            if task.sense not in c.people.body(key).senses or "senses" in s.damage:
                raise ValueError("the shell lost its observing sense")
            memories += ((task.subject, finding),)
        elif task.duty == "deliver":
            recipient = task.recipient
            if c.atlas.position(recipient) != task.site:
                raise ValueError("the recipient left")
            c.people.perceive(recipient, task.sense, task.subject, key, task.message)
        else:
            units = task.duration * s.design.quality * s.integrity // 100
            if task.wage:
                if not c.social.agreed(task.agreement):
                    raise ValueError("settle the disputed agreement before paying wages")
                employer = c.social.proposal(task.agreement).proposer
                c.markets.pay(employer, owner, task.wage, finding)
        self._record(key, replace(s, duty=None, experience=s.experience+1, memories=memories), finding)
        self._log(first, "complete", key, finding=finding)
        return units

    def recall(self, key, *, reason):
        """Read a recovered log only through a connected, attended channel."""
        c, key, reason = self._c, label(key), label(reason)
        s, person = self._existing(key), c.people.owner(key)
        self.ready(key, "receive")
        if not s.memories or not c.people._active(person).mind.can_direct(key):
            raise ValueError("attend to the vessel and retrieve an unread memory")
        first = len(c._journal)
        for subject, text in s.memories:
            c.tell(person, subject, key, text)
        self._record(key, replace(s, memories=()), reason)
        self._log(first, "recall", key, reason=reason)
        return s.memories

    def cancel(self, key, body, *, reason):
        key, body, reason = map(label, (key, body, reason))
        c, s = self._c, self._existing(key)
        if (not s.duty or c.people.owner(body) != c.people.owner(key)
                or not c.people.mind(c.people.owner(key)).attachment(key).connected):
            raise ValueError("only a current controller can cancel an outstanding order")
        self._record(key, replace(s, duty=None), reason)
        self._log(len(c._journal), "cancel", key, body, reason=reason)

    def profile(self, key, profile):
        if key not in self:
            return profile
        s = self.get(key)
        ratio = Fraction(s.integrity, 100)
        if s.status != "active":
            ratio = Fraction()
        return replace(profile, force=int(profile.force*ratio), guard=int(profile.guard*ratio),
                       speed=profile.speed * max(Fraction(1, 100), ratio),
                       notes=(*profile.notes, f"{s.design.kind} · frame {s.integrity}% · {s.status}"))

    def _impact(self, impact):
        """Apply shell wear as part of the same exchange that caused the wound."""
        if impact.body not in self or not impact.injury:
            return
        amount = {"graze": 3, "wound": 12, "serious": 26, "critical": 55}[impact.severity]
        self._damage(impact.body, amount, "", f"{impact.injury} · {impact.zone}")

    def _damage(self, key, amount, part, reason):
        c, s = self._c, self._existing(key)
        if not s.integrity or part != "" and part not in _COMPONENTS:
            raise ValueError("assess a working component")
        loss = ceil(_count(amount) / finish_factors(s.design.quality)[1])
        broken = tuple(dict.fromkeys((*s.damage, part))) if part else s.damage
        result = replace(s, integrity=max(0, s.integrity-loss), damage=broken, duty=None)
        if part == "relay":
            if c.people.owner(key) != key:
                c.people.link(key, False, reason=reason)
        if not result.integrity or part == "core":
            self._stop(key, reason, result)
        else:
            self._record(key, result, reason)

    def damage(self, key, amount, *, reason, part=""):
        key, reason = label(key), label(reason)
        first = len(self._c._journal)
        self._damage(key, amount, part, reason)
        self._log(first, "damage", key, amount, part=part, reason=reason)
        return self.get(key)

    def refit(self, key, artisan, *, lot, estate, reason, part="", evolve=False):
        c, key, artisan, lot, estate, reason = self._c, *map(label, (key, artisan, lot, estate, reason))
        s = self._existing(key)
        if (c.atlas.position(key) != c.atlas.position(artisan) or s.duty
                or type(evolve) is not bool or part and part not in s.damage):
            raise ValueError("finish orders and present the damaged part to a local artisan")
        d = s.design
        units, bank, skill = self._workshop(artisan, d, estate, lot)
        if evolve:
            if part or s.experience < 3 * (s.upgrades+1) or d.intelligence >= 8:
                raise ValueError("three new completed orders are required for each upgrade")
            upgraded = replace(d, intelligence=d.intelligence+1)
            result = replace(s, design=upgraded, upgrades=s.upgrades+1)
        else:
            if s.integrity == 100 and not part:
                raise ValueError("no structural repair is due")
            if not s.integrity:
                units *= 2
            restored = min(100, s.integrity + 10 * skill)
            result = replace(s, damage=tuple(k for k in s.damage if k != part), integrity=restored)
        first = len(c._journal)
        c.harvest.use(lot, units, reason=reason)
        c.estates.wear(estate, bank, 1, reason=reason)
        self._record(key, result, reason)
        self._log(first, "refit", key, artisan, lot=lot, estate=estate, reason=reason, part=part, evolve=evolve)
        return result

    def _clear(self, key):
        c, s = self._c, self._existing(key)
        if (s.duty or any(not f.closed and key in f.positions for f in c.combat._fights.values())
                or c.renewal_flow.connected(key) or any(w.body == key for _, w in c.arts._current())):
            raise ValueError("settle commands, active workings, sources and encounters first")
        return s

    def awaken(self, key, person, *, rank, share_memories, evidence):
        """A new will has its own relationships, knowledge and cultivation history."""
        key, evidence = label(key), label(evidence)
        c, s = self._c, self._clear(key)
        if (type(person) is not Person or s.design.intelligence < 5
                or _count(rank) > s.design.rank or key in c.progression._history
                or not s.integrity or c.people.owner(key) == key):
            raise ValueError("establish an emerging self and its actual attainment")
        first = len(c._journal)
        c.people.separate(key, person, share_memories=share_memories, reason=evidence)
        c.progression.establish(key, rank, basis=evidence)
        # Lower attainment may vent a surplus. No new energy is awarded.
        c.energy._resize(key, c.energy._bodies[key][0], rank, evidence)
        self._record(key, s, evidence)
        self._log(first, "awaken", key, asdict(person), rank=rank,
                  share_memories=share_memories, evidence=evidence)
        return c.people.person(key)

    def _retire(self, key, reason, *, recipient="", remains=""):
        c, s = self._c, self._clear(key)
        if any(item.holder == key for item in c.markets._goods.values()):
            raise ValueError("resolve the vessel's physical possessions first")
        owner = c.people.owner(key)
        if owner == key:
            if recipient or len(c.people.mind(owner).bodies) > 1 or s.integrity:
                raise ValueError("resolve the independent life and remaining bodies first")
            if trace := c.souls.trace_for(key):
                c.souls.die(trace, cause=reason, remains=remains)
            else:
                c.people.set_state(key, "ended", reason=reason)
        elif recipient:
            c.harvest._present(recipient, c.atlas.position(key))
            if (recipient == key or owner != c.people.owner(recipient)
                    or not c.people.mind(owner).attachment(key).connected or "relay" in s.damage):
                raise ValueError("merge only a connected secondary shell into the same person")
            for subject, text in s.memories:
                c.tell(owner, subject, key, text)
        recovered = {}
        for pool in ("qi", "stamina"):
            if (key, pool) not in c.reserves._history:
                continue
            store = c.reserves.get(key, pool)
            if store.amount:
                c.reserves._sustain(key, pool, store.amount, 0, reason, None)
                if recipient and (recipient, pool) in c.reserves._history:
                    target = c.reserves.get(recipient, pool)
                    gain = min(store.amount, target.capacity-target.amount, store.outlet, target.outlet)
                    if gain and not target.innate and "core" not in s.damage and s.integrity:
                        c.reserves.recover(recipient, pool, gain, reason=reason)
                        recovered[pool] = gain
        if owner != key:
            c.people.lose_body(key, reason=reason)
        status = "merged" if recipient else "destroyed"
        self._record(key, replace(s, status=status, memories=(), integrity=0), reason)
        return recovered

    def merge(self, key, recipient, *, reason):
        key, recipient, reason = map(label, (key, recipient, reason))
        first = len(self._c._journal)
        result = self._retire(key, reason, recipient=recipient)
        self._log(first, "merge", key, recipient, reason=reason)
        return result

    def destroy(self, key, *, reason, remains):
        key, reason, remains = map(label, (key, reason, remains))
        first = len(self._c._journal)
        self._retire(key, reason, remains=remains)
        self._log(first, "destroy", key, reason=reason, remains=remains)

    def brief(self, body):
        c = self._c
        person = c.people.owner(body)
        for key, s in self._shells.items():
            if c.people._owners.get(key) != person:
                continue
            d = s.design
            status = s.status if s.status != "active" else f"{s.until-c.reading(s.world)} local min"
            duty = s.duty.duty if s.duty else "free"
            yield (f"{key} · {grade(d.grade).name} {d.kind} · {d.purpose} · {status} · "
                   f"{INTELLIGENCE[d.intelligence]} · {duty} · frame {s.integrity}% · "
                   f"{len(s.memories)} unread reports")

    def _replay(self, event):
        match event:
            case ["assemble", [key, artisan, dict() as design], dict() as opts]:
                self.assemble(key, artisan, Vessel(**dict(design, body=Body(**design["body"]))), **opts)
            case ["recognise", [key, dict() as design], dict() as opts]:
                self.recognise(key, Vessel(**dict(design, body=Body(**design["body"]))), **opts)
            case ["awaken", [key, dict() as person], dict() as opts]:
                self.awaken(key, Person(**person), **opts)
            case [name, list() as args, dict() as opts] if name in (
                    "fuel", "deploy", "order", "complete", "recall", "cancel", "damage",
                    "refit", "merge", "destroy"):
                getattr(self, name)(*args, **opts)
            case _:
                raise ValueError("unknown incarnation event")
