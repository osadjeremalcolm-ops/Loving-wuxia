"""XL. A single life can grow older, change its form or beget a lineage at any rank."""

from dataclasses import asdict, dataclass, replace
from fractions import Fraction as F

from .beasts import ChangePath
from .geography import _fields, label
from .gifts import Gift
from .intervals import Turning
from .routes import minutes as duration


@dataclass(frozen=True, slots=True)
class NativeBody:
    """One real pool, a named point of failure and its measured throughput.

    Intake and upkeep use pool units per local minute. Digestion is minutes per
    whole serving. Diet uses the existing crop names. Idle sleep is separate
    from a deliberately provisioned torpor.
    """

    organ: str
    pool: str
    intake: F
    outlet: F
    diet: tuple[str, ...] = ()
    digestion: F = F(1)
    upkeep: F = F(1, 60)
    traits: tuple[str, ...] = ()
    expressions: tuple[str, ...] = ()
    grows: bool = False

    def __post_init__(self):
        _fields(self, required=("organ", "pool"), names=("diet", "traits", "expressions"))
        for field in ("intake", "outlet", "digestion", "upkeep"):
            object.__setattr__(self, field, duration(getattr(self, field), field, positive=True))
        if type(self.grows) is not bool:
            raise TypeError("state whether this route grows with the reserve")

    @classmethod
    def read(cls, data):
        return cls(**{**data, **{k: F(data[k]) for k in ("intake", "outlet", "digestion", "upkeep")}})


@dataclass(frozen=True, slots=True)
class BeastProfile:
    body: str
    person: str
    species: str
    maturity: str
    intelligence: str
    aim: str
    standing: str
    bloodline: str
    age: F
    active: F
    rank: int
    native: NativeBody
    available: F
    blocked: tuple[str, ...]
    digestion_left: F
    sleep: str
    changes: int


@dataclass(frozen=True, slots=True)
class Torpor:
    body: str
    person: str
    place: str
    started: F
    active: F
    lived: F
    minutes: F
    prepaid: F
    committed: F
    habitat: str
    evidence: str
    slept: F | None = None
    retained: str = ""


class BeastGrowth:
    """Life-cycle operations shared with the active practice ledger."""

    def __init__(self, session):
        self._c = session
        self._native = {}
        self._records = {}
        self._ages = {}
        self._digest = {}
        self._torpor = {}
        self._sleeping = {}
        self._choices = {}
        self._blood = {}

    def _log(self, first, action, *args):
        self._c._journal[first:] = [["beast_practice", action, *args]]

    def _identity(self, body):
        person, _, anatomy = self._native[label(body)]
        if self._c.people.owner(body) != person:
            raise ValueError("establish the new individual's own training")
        return person, anatomy

    def _awake(self, body):
        who, n = self._identity(body)
        if who in self._sleeping:
            raise ValueError("settle this period of torpor first")
        self._c.beasts._actor(body)
        return who, n

    def _uses(self, n, *actions):
        return tuple(dict.fromkeys((n.organ, *actions)))

    def _blocked(self, body, who, n):
        c = self._c
        form = c.people.body(body)
        missing = [t for t in n.traits if t not in form.traits]
        missing.extend(x for x in n.expressions if x not in c.gifts.expressions(body))
        if c.progression.sealed(who, n.organ):
            missing.append(n.organ)
        if any(n.organ in i.blocked for i in c.endurance.active(body).values()):
            missing.append(n.organ)
        if who in self._sleeping or c.people.experience(who).state != "active":
            missing.append("inactive")
        return tuple(dict.fromkeys(missing))

    def limit(self, body):
        """Only the declared qi outlet constrains an ordinary energy release."""
        binding = self._native.get(body)
        if binding is None or binding[2].pool != "qi":
            return None
        who, _, n = binding
        if self._c.people.owner(body) != who or self._blocked(body, who, n):
            return F()
        return self._c.reserves.get(body, n.pool).outlet if n.grows else n.outlet

    def profile(self, body):
        c, (who, n) = self._c, self._identity(body)
        beast, life = c.beasts.get(who), c.people.experience(who)
        pool = c.reserves.get(body, n.pool)
        missing = self._blocked(body, who, n)
        outlet = pool.outlet if n.grows else n.outlet
        usable = F() if missing else min(outlet, pool.amount, pool.outlet)
        if usable and n.pool == "qi" and c.energy.tracked(body):
            usable = min(usable, c.energy.profile(body).usable)
        return BeastProfile(body, who, beast.species, beast.maturity, beast.intelligence,
                            beast.aim, beast.standing, beast.bloodline,
                            self._ages[body] + life.elapsed, life.active, c.progression.get(who).rank,
                            n, usable, missing, max(F(), self._digest.get(body, 0) - life.elapsed),
                            self._sleeping.get(who, ""), len(c.beasts.changes(who)))

    def brief(self, body):
        p = self.profile(body)
        b = self._c.beasts.get(p.person)
        species = self._c.beasts.species(p.species)
        return (f"{species.name} · {p.maturity} · realm {p.rank}",
                f"{p.intelligence} · {p.aim}", f"Risk · {b.fear}",
                f"{p.native.organ} · {p.available} {p.native.pool} available"
                + (f" · blocked by {', '.join(p.blocked)}" if p.blocked else ""),
                f"Food · {species.nourishment} · digestion remaining {p.digestion_left} min",
                f"Rest · {species.rest}" + (f" · torpor {p.sleep}" if p.sleep else ""))

    def mature(self, body, maturity, *, evidence, minimum_lived=0, awareness=""):
        """An observed species milestone need not coincide with an ascent or speech."""
        c = self._c
        body, maturity, evidence = map(label, (body, maturity, evidence))
        p = self.profile(body)
        minimum_lived = duration(minimum_lived)
        if p.age < minimum_lived:
            raise ValueError("this life has not yet met that species condition")
        if awareness != "":
            awareness = label(awareness)
        first = len(c._journal)
        animal = replace(c.beasts.get(p.person), maturity=maturity,
                         intelligence=awareness or p.intelligence)
        c.beasts.revise(p.person, animal, reason=evidence)
        self._log(first, "mature", body, maturity, evidence, minimum_lived, awareness)
        return animal

    def _site(self, body, habitat, start, repair=""):
        """Account for a pressure even if someone lifted it just before settlement."""
        c = self._c
        site = c.atlas.position(body)
        world = c.atlas.place(site).world
        if habitat:
            if c.wilds.member(habitat).place != site:
                raise ValueError("the habitat must be here")
            if (c.wilds._last_block.get(habitat, 0) > start or
                    any(k != repair and c.wilds.pressure(k).blocks for k in c.wilds.active(habitat))):
                raise ValueError("a habitat disturbance interrupts this exercise")
        return site, world

    def hibernate(self, key, body, *, minutes, evidence, commit=0, habitat=""):
        """Bank the cocoon's finite fuel now. Its deadline lives on the den's clock."""
        c = self._c
        key, body, evidence = map(label, (key, body, evidence))
        who, n = self._awake(body)
        if habitat != "":
            habitat = label(habitat)
        life = c.people.experience(who)
        if (key in self._torpor or key in self._records or life.clock_body != body
                or self.profile(body).blocked):
            raise ValueError("use the living beast's clock body and a fresh sleep")
        minutes, commit = duration(minutes, positive=True), duration(commit)
        site, world = self._site(body, habitat, c.reading(c.atlas.place(c.atlas.position(body)).world))
        start = c.reading(world)
        if any(b.busy(who, world, start, start + minutes)
               for b in (c.calendar, c.rosters, c.districts, c.forces)):
            raise ValueError("resolve the conflicting commitment before sleeping")
        total = minutes * n.upkeep + commit
        if total > self.profile(body).available:
            raise ValueError("insufficient safe stores to bank this cocoon")
        c.reserves.check(body, {n.pool: total})
        row = Torpor(body, who, site, start, life.active, life.elapsed, minutes, total,
                     commit, habitat, evidence)
        first = len(c._journal)
        c.intervals.schedule("torpor/" + key, Turning(
            world, start + minutes, evidence, "The cocoon has spent its fuel. What wakes?"))
        c.reserves.spend(body, {n.pool: total}, reason=evidence)
        c.people.set_state(who, "dormant", reason=evidence)
        self._torpor[key] = row
        self._sleeping[who] = key
        self._log(first, "hibernate", key, body, minutes, evidence, commit, habitat)
        return row

    def torpor(self, key):
        return self._torpor[label(key)]

    def wake(self, key, *, evidence, retained=""):
        """Recognise one prepared adaptation. Never spend sleeping time as active work."""
        c = self._c
        key, evidence = label(key), label(evidence)
        old = self.torpor(key)
        body, who = old.body, old.person
        life = c.people.experience(who)
        elapsed = life.elapsed - old.lived
        if old.slept is not None or self._sleeping.get(who) != key:
            raise ValueError("this sleep has already been settled")
        if retained != "":
            retained = label(retained)
            if (elapsed != old.minutes or not old.committed or life.active != old.active
                    or life.state != "dormant" or c.people.owner(body) != who
                    or c.atlas.position(body) != old.place or life.clock_body != body):
                raise ValueError("this cocoon did not complete a funded change")
            self._site(body, old.habitat, old.started)
        finish = replace(old, slept=elapsed, retained=retained)
        first = len(c._journal)
        deadline = "torpor/" + key
        if deadline in c.intervals.due():
            c.intervals.resolve(deadline, evidence)
        elif c.intervals.next_at(deadline) is not None:
            c.intervals.withdraw(deadline, reason=evidence)
        if life.state == "dormant":
            c.people.set_state(who, "active", reason=evidence)
        self._torpor[key] = finish
        del self._sleeping[who]
        self._log(first, "wake", key, evidence, retained)
        return finish

    def branch(self, key, body, options, choice, *, practice, interval=0, lessons=()):
        """Select one possible adaptation after real work or a funded moult."""
        c = self._c
        key, body, choice, practice = map(label, (key, body, choice, practice))
        who, _ = self._awake(body)
        if not isinstance(options, dict) or not all(
                label(k) == k and isinstance(v, ChangePath) for k, v in options.items()):
            raise ValueError("supply named alternative paths")
        if practice in self._choices:
            raise ValueError("that change already has a branch")
        if practice in self._torpor:
            sleep = self.torpor(practice)
            if sleep.body != body or sleep.person != who or not sleep.retained:
                raise ValueError("a sleeping change needs a retained sign")
        else:
            work = self.record(practice)
            if (work.body != body or work.person != who or not work.quality or not work.faculty
                    or not work.independent):
                raise ValueError("name this beast's own demonstrated change")
        first = len(c._journal)
        trial = c.beasts.open(key, body, options[choice], interval=interval, lessons=lessons)
        self._choices[practice] = (key, choice, tuple(options.items()))
        self._log(first, "branch", key, body, {k: asdict(v) for k, v in options.items()},
                  choice, practice, trial.interval, trial.lessons)
        return trial

    def choices(self, practice):
        return self._choices[label(practice)]

    def inherit(self, key, evolution, gift, *, evidence):
        """Establish a transmissible root, then use Lineages for each actual descendant."""
        c = self._c
        key, evolution, evidence = map(label, (key, evolution, evidence))
        change = c.beasts.evolution(evolution)
        if (change.outcome != "stable" or evolution in self._blood or not isinstance(gift, Gift)
                or c.people.owner(change.body) != change.person or gift.movable):
            raise ValueError("name a stable, heritable change of this individual once")
        first = len(c._journal)
        row = c.gifts.grant(key, change.body, gift, reason=evidence)
        self._blood[evolution] = key
        self._log(first, "inherit", key, evolution, asdict(gift), evidence)
        return row
