"""XII.8–14, 19. Work, proof, finite preparations and the seats of old powers."""

from dataclasses import asdict, dataclass, replace
from fractions import Fraction

from .channels import _number
from .geography import label
from .harvest import _count
from .identity import _Record
from .markets import Ware
from .routes import minutes
from .training import _distinct


QUALITY = ("Rough", "Serviceable", "Sound", "Excellent", "Masterwork")
POWER = ("Common", "Uncommon", "Rare", "Exceptional", "Earth", "Heaven", "Saint",
         "Legendary", "Divine", "Immortal", "Primordial")


@dataclass(frozen=True, slots=True)
class Design(_Record):
    idea: str
    recipient: str
    essentials: tuple[str, ...]
    principle: str
    means: str
    risk: str = ""
    preferences: tuple[str, ...] = ()
    rights: str = ""


@dataclass(frozen=True, slots=True)
class Material(_Record):
    """Properties in this application. Another cut of the same lot can behave differently."""

    behaviour: str
    recognition: str
    danger: str
    placement: str
    remnant: str
    qualities: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class Component:
    when: Fraction
    lot: str
    quantity: int
    material: Material


@dataclass(frozen=True, slots=True)
class Finish:
    result: str
    evidence: str
    quality: int | None = None
    power: str = ""
    scarcity: str = ""
    limits: tuple[str, ...] = ()
    signature: str = ""

    def __post_init__(self):
        if self.quality is not None and _count(self.quality) > len(QUALITY):
            raise ValueError("quality must be between one and five")
        for name in ("result", "evidence", "power", "scarcity", "signature"):
            value = getattr(self, name)
            if value != "" or name in ("result", "evidence"):
                object.__setattr__(self, name, label(value))
        object.__setattr__(self, "limits", _distinct(self.limits))


@dataclass(frozen=True, slots=True)
class FieldTest:
    when: Fraction
    revision: int
    condition: str
    met: tuple[str, ...]
    failed: tuple[str, ...]
    evidence: str
    witnesses: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class Creation:
    maker: str
    collaborators: tuple[str, ...]
    design: Design
    holder: str
    components: tuple[Component, ...] = ()
    tests: tuple[FieldTest, ...] = ()
    finishes: tuple[Finish, ...] = ()
    finished_in: str | None = None
    finished_at: Fraction | None = None
    salvage: str = ""

    @property
    def finish(self):
        return self.finishes[-1] if self.finishes else None


@dataclass(frozen=True, slots=True)
class Preparation(_Record):
    purity: str
    potency: str
    action: str
    control: str
    failure: str
    adverse: str
    storage: str
    repeated: str
    traits: tuple[str, ...] = ()
    conflicts: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class Batch:
    profile: Preparation
    ingredient: str
    per_unit: int
    yield_count: int
    remaining: int
    world: str
    expires: Fraction
    onset: Fraction
    duration: Fraction
    losses: str


@dataclass(frozen=True, slots=True)
class Serving:
    work: str
    body: str
    when: Fraction
    world: str
    begins: Fraction
    ends: Fraction
    concerns: tuple[str, ...]
    outcome: str


@dataclass(frozen=True, slots=True)
class Function(_Record):
    source: str
    activation: str
    effect: str
    target: str
    reach: str
    duration: str
    stop: str
    upkeep: str
    failure: str
    traits: tuple[str, ...] = ()
    agreement: str = ""


@dataclass(frozen=True, slots=True)
class Link:
    function: Function
    parts: tuple[str, ...]
    place: str | None
    charges: int | None
    changes: tuple[tuple[Fraction, str], ...] = ()
    ended: bool = False


@dataclass(frozen=True, slots=True)
class Activation:
    when: Fraction
    link: str
    parts: tuple[str, ...]
    actor: str
    target: str
    result: str
    access: str


class FreeCreation:
    def __init__(self, session):
        self._session = session
        self._works: dict[str, Creation] = {}
        self._marketed: set[str] = set()
        self._batches: dict[str, Batch] = {}
        self._servings: list[Serving] = []
        self._links: dict[str, Link] = {}
        self._uses: list[Activation] = []

    def _log(self, *event):
        self._session._journal.append(["creation", *event])

    def _here(self, body, site=None):
        c = self._session
        place = c.atlas.position(body) if site is None else site
        c.harvest._present(body, place)
        return place

    def get(self, key) -> Creation:
        key = label(key)
        work = self._works[key]
        if key in self._marketed:
            return replace(work, holder=self._session.markets.ware(key).holder)
        return work

    def plan(self, key, maker, design: Design, *, collaborators=()) -> Creation:
        key, maker = label(key), label(maker)
        collaborators = _distinct(collaborators)
        if key in self._works or maker in collaborators:
            raise ValueError("use a new project and distinct bodies")
        if not isinstance(design, Design) or not design.essentials:
            raise ValueError("name at least one essential function")
        site = self._here(maker)
        for other in collaborators:
            self._here(other, site)
        work = Creation(maker, collaborators, design, maker)
        self._works[key] = work
        self._log("plan", key, maker, asdict(design), collaborators)
        return work

    def _open(self, key):
        work = self.get(key)
        if work.finish or work.salvage:
            raise ValueError("this attempt has already been resolved")
        self._here(work.maker)
        return work

    def apply(self, key, lot, quantity, material: Material, *, risked=False) -> Component:
        """Commit real stock. A plan or an unaccepted warning costs nothing."""
        key, lot = label(key), label(lot)
        work = self._open(key)
        if not isinstance(material, Material) or type(risked) is not bool:
            raise TypeError("expected material properties and a risk decision")
        if work.design.risk and not risked:
            raise ValueError("resolve the warning before risking this material")
        c = self._session
        supply = c.harvest.lot(lot)
        if supply.holder not in (work.maker, *work.collaborators):
            raise ValueError("a participant must supply the material")
        self._here(work.maker, supply.place)
        part = Component(c.now, lot, quantity, material)
        c.harvest._use(lot, quantity, f"{key} — {material.placement}")
        self._works[key] = replace(work, components=work.components + (part,))
        self._log("apply", key, lot, quantity, asdict(material), risked)
        return part

    def abandon(self, key, salvage: str):
        key, salvage = label(key), label(salvage)
        self._works[key] = replace(self._open(key), salvage=salvage)
        self._log("abandon", key, salvage)

    def finish(self, key, result: Finish, *, _studio=False) -> Creation:
        key = label(key)
        if not _studio and key in self._session.studio._drafts:
            raise ValueError("complete this blueprint through the studio")
        work = self._open(key)
        if not isinstance(result, Finish):
            raise TypeError("expected a Finish")
        world = self._session.atlas.place(self._here(work.maker)).world
        work = replace(work, finishes=(result,), finished_in=world,
                       finished_at=self._session.reading(world))
        self._works[key] = work
        self._log("finish", key, asdict(result))
        return work

    def _done(self, key):
        key = label(key)
        if key in self._session.formations._cores:
            raise ValueError("the work has been incorporated into a formation")
        work = self.get(key)
        if not work.finish:
            raise ValueError("unfinished work")
        if key in self._marketed:
            market = self._session.markets
            if market.listing(key):
                raise ValueError("this work is still on display")
            self._here(work.holder, market.ware(key).place)
        self._here(work.holder)
        return work

    def offer(self, key, name, condition, *, reason):
        """Thereafter the same object follows its sale, listing and physical custodian."""
        key, name, condition, reason = map(label, (key, name, condition, reason))
        if key in self._batches:
            raise ValueError("use sell_batch for a finite preparation")
        holder = self._done(key).holder
        owner = self._session.people.owner(holder)
        ware = Ware(name, condition, self._here(holder), holder, owner)
        self._session.markets._register(key, ware, reason)
        self._marketed.add(key)
        self._log("offer", key, name, condition, reason)

    def give(self, key, holder, reason):
        """Physical custody follows the carrier. Reproduction rights stay in the brief."""
        key, holder, reason = map(label, (key, holder, reason))
        work = self._done(key)
        if holder == work.holder or key in self._marketed:
            raise ValueError("use a new carrier for work outside the market")
        self._here(holder, self._here(work.holder))
        self._works[key] = replace(work, holder=holder)
        self._log("give", key, holder, reason)

    def test(self, key, condition, *, met=(), failed=(), evidence, witnesses=()) -> FieldTest:
        key, condition, evidence = map(label, (key, condition, evidence))
        work = self._done(key) if self.get(key).finish else self._open(key)
        met, failed, witnesses = map(_distinct, (met, failed, witnesses))
        assessed = _distinct(met + failed)
        if not set(assessed) <= set(work.design.essentials):
            raise ValueError("assess only the named essentials")
        site = self._here(work.holder)
        for who in witnesses:
            self._here(who, site)
        report = FieldTest(self._session.now, len(work.finishes), condition, met, failed,
                           evidence, witnesses)
        self._works[key] = replace(work, tests=work.tests + (report,))
        self._log("test", key, condition, met, failed, evidence, witnesses)
        return report

    def proven(self, key) -> bool:
        """Only results on this revision count. A model can still inform the maker."""
        work = self.get(key)
        passed = set()
        for trial in work.tests:
            if trial.revision == len(work.finishes):
                passed.update(trial.met)
                passed.difference_update(trial.failed)
        return bool(work.finish) and passed == set(work.design.essentials)


    def batch(self, key) -> Batch:
        return self._batches[label(key)]

    def prepare(self, key, profile: Preparation, ingredient, quantity, *, per_unit=1,
                shelf_life, onset=0, duration, losses) -> Batch:
        """One finite yield per work, measured against a particular limiting ingredient."""
        key, ingredient, losses = map(label, (key, ingredient, losses))
        work = self._done(key)
        if (key in self._batches or self.supports(key) or work.holder != work.maker
                or key in self._marketed or len(work.finishes) != 1):
            raise ValueError("declare a fresh batch at the bench")
        if not isinstance(profile, Preparation):
            raise TypeError("expected a preparation")
        if set(profile.traits) & set(profile.conflicts):
            raise ValueError("contradictory compatibility requirements")
        available = sum(p.quantity for p in work.components if p.lot == ingredient)
        if _count(quantity) > available * _count(per_unit):
            raise ValueError("declared yield exceeds the limiting ingredient")
        shelf_life = minutes(shelf_life, positive=True)
        onset, duration = minutes(onset), minutes(duration, positive=True)
        c = self._session
        world = work.finished_in
        batch = Batch(profile, ingredient, per_unit, quantity, quantity, world,
                      work.finished_at + shelf_life, onset, duration, losses)
        self._batches[key] = batch
        self._log("prepare", key, asdict(profile), ingredient, quantity, per_unit,
                  shelf_life, onset, duration, losses)
        return batch

    def sell_batch(self, key, buyer, price, reason):
        """Pay for the actual remaining portions. The original expiry travels with them."""
        key, buyer, reason = map(label, (key, buyer, reason))
        c, batch, holder = self._session, self.batch(key), self._done(key).holder
        if not batch.remaining or c.reading(batch.world) >= batch.expires:
            raise ValueError("no effective servings remain")
        self._here(buyer, self._here(holder))
        if c.people.owner(buyer) == c.people.owner(holder):
            raise ValueError("the holder cannot buy their own stock")
        c.markets._pay(c.people.owner(buyer), c.fabrication.payee(key, holder), price, reason)
        c.fabrication._commissioned.pop(key, None)
        self._works[key] = replace(self.get(key), holder=buyer)
        self._log("sell_batch", key, buyer, price, reason)

    def servings(self, body, *, active=False) -> tuple[Serving, ...]:
        """An effect follows its named clock, even if the body subsequently travels."""
        body = label(body)
        return tuple(s for s in self._servings if s.body == body and (
            not active or s.begins <= self._session.reading(s.world) < s.ends))

    def concerns(self, key, body) -> tuple[str, ...]:
        key, body = label(key), label(body)
        c, work, batch = self._session, self._done(key), self.batch(key)
        self._here(body, self._here(work.holder))
        if not batch.remaining or c.reading(batch.world) >= batch.expires:
            raise ValueError("no effective servings remain")
        traits = c.dao.traits(body)
        concerns = [f"missing {x}" for x in batch.profile.traits if x not in traits]
        concerns.extend(f"conflict with {x}" for x in batch.profile.conflicts if x in traits)
        for serving in self.servings(body):
            if c.reading(serving.world) < serving.ends and c.alchemy.overlap(key, serving.work):
                concerns.append(f"earlier serving of {serving.work} — {batch.profile.repeated}")
        return tuple(concerns)

    def serve(self, key, body, *, outcome, risked=False, _measured=False) -> Serving:
        key, body, outcome = map(label, (key, body, outcome))
        if key in self._session.alchemy and not _measured:
            raise ValueError("resolve this measured preparation through alchemy.use")
        concerns = self.concerns(key, body)
        if type(risked) is not bool or (concerns and not risked):
            raise ValueError("resolve the conflict or repeated use first")
        c, batch = self._session, self.batch(key)
        begins = c.reading(batch.world) + batch.onset
        serving = Serving(key, body, c.now, batch.world, begins, begins + batch.duration,
                          concerns, outcome)
        self._batches[key] = replace(batch, remaining=batch.remaining - 1)
        self._servings.append(serving)
        self._log("serve", key, body, outcome, risked)
        return serving

    def supports(self, key):
        """Inspect dependencies before cutting, binding or replacing a component."""
        key = label(key)
        return tuple(name for name, link in self._links.items()
                     if key in link.parts and not link.ended)

    def link(self, key) -> Link:
        return self._links[label(key)]

    def _together(self, parts, place=None):
        if not parts:
            raise ValueError("name at least one physical support")
        for part in parts:
            if part in self._batches:
                raise ValueError("measure a consumable through its remaining portions")
            place = self._here(self._done(part).holder, place)
        return place

    def bind(self, key, function: Function, parts, *, place=None, charges=None) -> Link:
        """Establish a real source once. Copies of a pattern acquire no links."""
        key, parts = label(key), _distinct(parts)
        if key in self._links or not isinstance(function, Function):
            raise ValueError("identify a new function")
        self._together(parts)
        if place is not None:
            place = label(place)
            self._session.atlas.place(place)
        if charges is not None:
            _count(charges)
        if function.agreement:
            self._session.social.proposal(function.agreement)
        link = Link(function, parts, place, charges)
        self._links[key] = link
        self._log("bind", key, asdict(function), parts, place, charges)
        return link

    def move(self, key, old, new, *, reason):
        """Transfer a seat of power. The source, expenditure and other seats persist."""
        key, old, new, reason = map(label, (key, old, new, reason))
        link = self.link(key)
        if link.ended or old not in link.parts or new in link.parts:
            raise ValueError("identify an existing seat and a distinct replacement")
        studio = self._session.studio
        if key in studio._operations and (new not in studio._drafts
                or studio._operations[key].grade > studio.get(new).spec.grade):
            raise ValueError("replacement needs a matching physical support")
        self._together((old, new))
        self._session.worldcraft._transfer(key, old, new)
        parts = tuple(new if x == old else x for x in link.parts)
        change = (self._session.now, f"{old} → {new}. {reason}")
        self._links[key] = replace(link, parts=parts, changes=link.changes + (change,))
        self._log("move", key, old, new, reason)

    def refit(self, key, artisan, result: Finish, *, preserve=(), sever=(), reason):
        key, artisan, reason = map(label, (key, artisan, reason))
        preserve, sever = _distinct(preserve), _distinct(sever)
        work = self._done(key)
        if key in self._batches or not isinstance(result, Finish):
            raise ValueError("give a new assessment of a durable work")
        self._here(artisan, self._here(work.holder))
        if set(self.supports(key)) != set(_distinct(preserve + sever)):
            raise ValueError("account for every affected function before altering it")
        for name in preserve + sever:
            link = self.link(name)
            change = (self._session.now, reason)
            self._links[name] = replace(link, ended=name in sever, changes=link.changes + (change,))
        self._works[key] = replace(work, finishes=work.finishes + (result,))
        self._log("refit", key, artisan, asdict(result), preserve, sever, reason)
        if any(name in self._session.worldcraft._seats for name in preserve + sever):
            self._session.arts._lost_connections(reason)

    def activate(self, key, actor, parts, *, target, result, access="", _studio=False) -> Activation:
        """Record the adjudicated use. A call to a listener cannot dictate their answer."""
        key, actor, target, result = map(label, (key, actor, target, result))
        parts = _distinct(parts)
        link = self.link(key)
        if not _studio and key in self._session.studio._operations:
            raise ValueError("settle the working through the studio")
        if link.ended or link.charges == 0 or set(parts) != set(link.parts):
            raise ValueError("the necessary supports or charge are absent")
        site = self._together(parts)
        self._here(actor, site)
        if access != "" or any(self.get(part).holder != actor for part in parts):
            access = label(access)
        if link.function.agreement and not self._session.social.agreed(link.function.agreement):
            raise ValueError("this function depends on a living agreement")
        if link.place and not self._session.atlas.contains(link.place, site):
            raise ValueError("outside the reach of this source")
        if not set(link.function.traits) <= self._session.dao.traits(actor):
            raise ValueError("the operator lacks a required trait")
        use = Activation(self._session.now, key, parts, actor, target, result, access)
        if link.charges is not None:
            self._links[key] = replace(link, charges=link.charges - 1)
        self._uses.append(use)
        self._log("activate", key, actor, parts, target, result, access)
        return use

    def uses(self, key):
        key = label(key)
        return tuple(u for u in self._uses if u.link == key)

    def _replay(self, event):
        match event:
            case ["plan", k, maker, dict() as data, others]:
                self.plan(k, maker, Design(**data), collaborators=others)
            case ["apply", k, lot, n, dict() as data, risked]:
                self.apply(k, lot, n, Material(**data), risked=risked)
            case ["abandon", k, salvage]:
                self.abandon(k, salvage)
            case ["finish", k, dict() as data]:
                self.finish(k, Finish(**data))
            case ["give", k, holder, reason]:
                self.give(k, holder, reason)
            case ["offer", k, name, condition, reason]:
                self.offer(k, name, condition, reason=reason)
            case ["test", k, condition, met, failed, evidence, witnesses]:
                self.test(k, condition, met=met, failed=failed, evidence=evidence,
                          witnesses=witnesses)
            case ["prepare", k, dict() as data, ingredient, n, rate, life, onset, duration, losses]:
                self.prepare(k, Preparation(**data), ingredient, n, per_unit=rate,
                             shelf_life=_number(life), onset=_number(onset),
                             duration=_number(duration), losses=losses)
            case ["serve", k, body, outcome, risked]:
                self.serve(k, body, outcome=outcome, risked=risked)
            case ["sell_batch", k, buyer, price, reason]:
                self.sell_batch(k, buyer, price, reason)
            case ["bind", k, dict() as data, parts, place, charges]:
                self.bind(k, Function(**data), parts, place=place, charges=charges)
            case ["move", k, old, new, reason]:
                self.move(k, old, new, reason=reason)
            case ["refit", k, artisan, dict() as data, keep, lose, reason]:
                self.refit(k, artisan, Finish(**data), preserve=keep, sever=lose, reason=reason)
            case ["activate", k, actor, parts, target, result, access]:
                self.activate(k, actor, parts, target=target, result=result, access=access)
            case _:
                raise ValueError("invalid creation event")
