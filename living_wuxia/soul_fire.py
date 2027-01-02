"""The ember belongs to its bearer. A product and a personal return are separate results.

The workshop owns materials, time, quality and settlement. Its begin/finish
journal entries also own the associated draw, exposure and cultivation work.
"""
from dataclasses import dataclass, replace
from fractions import Fraction
from math import ceil

from .fabrication import _range
from .geography import label
from .grades import grade
from .harvest import _count
from .training import _distinct


@dataclass(frozen=True, slots=True)
class Ember:
    name: str
    body: str
    owner: str
    origin: str
    grade: int
    heat: int
    control: int
    traits: tuple
    requires: tuple
    purity: int
    persistence: int
    efficiency: int
    tolerance: int
    root: str
    parent: str = ""
    borrower: str = ""
    state: str = "active"
    strain: int = 0
    taint: int = 0
    sentient: bool = False


@dataclass(frozen=True, slots=True)
class Firing:
    maker: str
    fire: str
    cultivate: bool
    independent: bool
    heat: int
    control: int
    load: int = 0
    pool: str = ""
    cost: Fraction = Fraction()
    permission: str = ""
    demand: int = 0
    fire_grade: int = 0
    returned: bool | None = None
    faculty: str = ""
    evidence: str = ""
    growth: str = ""


class SoulFire:
    def __init__(self, session):
        self._c = session
        self._history = {}
        self._jobs = {}
        self._credit = None

    def _log(self, first, *event):
        self._c._journal[first:] = [["flames", *event]]

    def _save(self, key, row, evidence):
        self._history.setdefault(key, []).append((self._c.now, row, evidence))
        return row

    def get(self, key):
        return self._history[label(key)][-1][1]

    def history(self, key):
        return tuple(self._history[label(key)])

    def firing(self, key):
        return self._jobs[label(key)]

    def kindle(self, key, body, *, name, origin, grade, evidence, heat=0, control=0,
               traits=(), requires=(), purity=100, persistence=60, efficiency=100,
               tolerance=8, sentient=False, agreed=False):
        """Establish a demonstrated fire. This creates no qi or cultivation progress."""
        key, body, name, origin, evidence = map(label, (key, body, name, origin, evidence))
        if (key in self._history or type(sentient) is not bool or type(agreed) is not bool
                or sentient and not agreed):
            raise ValueError("establish a distinct ember and a willing spirit")
        c = self._c
        owner = c.people.owner(body)
        c.people._active(owner)
        c.progression.get(owner)
        row = Ember(name, body, owner, origin, _range(grade, 1, 44),
                    _range(heat, -2, 2), _range(control, -2, 2),
                    _distinct(traits), _distinct(requires), _range(purity, 1, 100),
                    _count(persistence), _range(efficiency, 1, 100), _count(tolerance),
                    key, sentient=sentient)
        self._save(key, row, evidence)
        self._log(len(c._journal), "kindle", key, body, dict(name=name, origin=origin,
                  grade=grade, evidence=evidence, heat=heat, control=control, traits=row.traits,
                  requires=row.requires, purity=purity, persistence=persistence,
                  efficiency=efficiency, tolerance=tolerance, sentient=sentient, agreed=agreed))
        return row

    def _busy(self, key):
        return any(row.fire == key and self._c.fabrication.inspect(k).state == "working"
                   for k, row in self._jobs.items())

    def lend(self, key, borrower="", *, evidence, agreed=False):
        """Hand over the use of the flame. An empty borrower returns it."""
        c = self._c
        key, evidence = map(label, (key, evidence))
        r = self.get(key)
        if self._busy(key) or type(agreed) is not bool or r.state == "extinguished":
            raise ValueError("settle the live firing before changing custody")
        if borrower != "":
            borrower = label(borrower)
            if (not agreed or r.borrower or borrower == r.body or r.state != "active"
                    or c.people.owner(r.body) != r.owner):
                raise ValueError("record a voluntary loan from the current bearer")
            c.harvest._present(borrower, c.atlas.position(r.body))
        elif not r.borrower:
            raise ValueError("there is no outstanding loan")
        self._log(len(c._journal), "lend", key, borrower, evidence, agreed)
        return self._save(key, replace(r, borrower=borrower), evidence)

    def condition(self, key, state, *, evidence):
        """A seal or a spirit's refusal suppresses use without erasing attainment."""
        key, evidence = map(label, (key, evidence))
        r = self.get(key)
        if (state not in ("active", "sealed", "withheld", "extinguished")
                or r.state == "extinguished" or state == r.state):
            raise ValueError("choose a change to a surviving ember")
        self._log(len(self._c._journal), "condition", key, state, evidence)
        return self._save(key, replace(r, state=state), evidence)

    def _access(self, key, body):
        c, r = self._c, self.get(key)
        who = c.people.owner(body)
        if (r.state != "active" or body != (r.borrower or r.body)
                or not r.borrower and who != r.owner or not c.people.mind(who).can_direct(body)
                or not set(r.requires) <= c.dao.traits(body)
                or c.progression.sealed(who, key, "soul fire", r.name)):
            raise ValueError("this bearer cannot direct the ember")
        c.people._active(who)
        c.endurance.require(body, *dict.fromkeys(("soul fire", key)))
        return r

    def match(self, key, requirement, declared):
        """Name-only legacy formulas remain usable for untracked furnace flames."""
        if key != "":
            r = self.get(key)
            if declared or requirement and requirement not in (r.name, *r.traits):
                raise ValueError("choose one real fire possessing the required property")
        elif declared and (declared in self._history or any(
                declared in (rows[-1][1].name, *rows[-1][1].traits)
                for rows in self._history.values())):
            raise ValueError("supply the registered soul_fire instead of its name")
        elif requirement and declared != requirement:
            raise ValueError("establish the required flame")

    def _price(self, body, r, load, rank=0):
        c = self._c
        level = c.progression.get(c.people.owner(body)).rank
        if level < 2:
            return "stamina", Fraction(load)
        return "qi", c.energy.cost(body, "ordinary", rank=max(2, rank or level),
                                   factor=Fraction(load * 100, r.efficiency))

    def _plan(self, key, maker, recipe, duration, heat, control, *,
              soul_fire, cultivate, permission, commission):
        if type(cultivate) is not bool:
            raise ValueError("declare personal practice explicitly")
        permission = label(permission) if permission != "" else ""
        if not cultivate and soul_fire == "":
            if permission:
                raise ValueError("choose a personal practice or fire")
            return None
        c = self._c
        if cultivate:
            if commission and not permission:
                raise ValueError("agree to experimental work on the commission")
            c.cultivation.check_work(maker, "job/" + key)
        if soul_fire == "":
            return Firing(maker, "", True, True, heat, control, permission=permission)
        fire = label(soul_fire)
        r = self._access(fire, maker)
        if (recipe.bench not in ("furnace", "kitchen", "forge") or heat or control
                or self._busy(fire)):
            raise ValueError("use an available fire at one heated station without extra bonuses")
        demand = c.alchemy._recipe(key).grade if key in c.alchemy else 4 * recipe.grade - 3
        load = ceil(Fraction(duration, r.persistence)) + max(0, grade(demand).major - grade(r.grade).major)
        if r.strain + load > r.tolerance:
            raise ValueError("cool or repair the fire before this prolonged firing")
        pool, cost = self._price(maker, r, load, recipe.rank)
        c.reserves.check(maker, {pool: cost})
        gap = max(0, demand - r.grade)
        heat = max(-2, r.heat - (gap + 3) // 4)
        control = max(-2, r.control - (100 - r.purity + r.taint) // 25
                      - (2 * r.strain >= r.tolerance))
        if r.heat > 0 and control < 0 and grade(r.grade).major > grade(demand).major:
            heat = -r.heat  # Uncontrolled excess scorches a delicate recipe.
        return Firing(maker, fire, cultivate, not r.borrower, heat, control, load,
                      pool, cost, permission, demand, r.grade)

    def _start(self, key, work):
        if work.fire:
            self._c.reserves.spend(work.maker, {work.pool: work.cost}, reason="Kindle " + key)
            r = self.get(work.fire)
            self._save(work.fire, replace(r, strain=r.strain + work.load), "Kindle " + key)
        self._jobs[key] = work

    def _ready(self, key, job, returned, evidence, faculty):
        work = self._jobs.get(key)
        if not work:
            if returned is not None or evidence != "" or faculty != "":
                raise ValueError("declare cultivation when the work begins")
            return None
        if work.fire:
            self._access(work.fire, job.maker)
        if work.cultivate:
            self._c.cultivation.check_work(job.maker, "job/" + key)
        if returned is None:
            returned = bool(job.quality)
        if type(returned) is not bool:
            raise ValueError("record whether the pattern returned")
        if faculty != "":
            faculty = label(faculty)
            if not (work.cultivate and returned and work.independent):
                raise ValueError("show an independent return before claiming a personal faculty")
        if (faculty or returned and not job.quality) and evidence == "":
            raise ValueError("describe what survived the attempt")
        return replace(work, returned=returned, faculty=faculty,
                       evidence=label(evidence) if evidence != "" else job.evidence)

    def verify(self, body, source, minutes, quality, faculty, independent):
        if self._credit != (body, source, minutes, quality, faculty, independent):
            raise ValueError("a completed personal workshop interval must supply the credit")

    def _settle(self, key, job, work):
        if work.cultivate:
            independent = work.independent and work.returned
            source = "job/" + key
            self._credit = job.maker, source, job.duration, job.quality, work.faculty, independent
            try:
                self._c.cultivation.work(job.maker, source, minutes=job.duration, quality=job.quality,
                                         faculty=work.faculty, evidence=work.evidence, independent=independent)
            finally:
                self._credit = None
        if work.fire and not work.returned:
            r = self.get(work.fire)
            self._save(work.fire, replace(r, strain=min(r.tolerance, r.strain + 1),
                                          taint=min(100, r.taint + 25)), work.evidence)
        self._jobs[key] = work

    def repair(self, key, *, evidence):
        """A paid purging cycle restores one point of strain and one level of taint."""
        key, evidence = map(label, (key, evidence))
        c, r = self._c, self.get(key)
        self._access(key, r.body)
        if self._busy(key) or not r.strain and not r.taint:
            raise ValueError("repair a resting, strained fire")
        pool, cost = self._price(r.body, r, 1)
        start = len(c._journal)
        c.reserves.spend(r.body, {pool: cost}, reason=evidence)
        self._log(start, "repair", key, evidence)
        return self._save(key, replace(r, strain=max(0, r.strain - 1),
                                       taint=max(0, r.taint - 25)), evidence)

    def _proof(self, key, job):
        w = self.firing(job)
        if w.fire != key or not w.cultivate or not w.independent or not w.returned or w.growth:
            raise ValueError("a fresh independent return must support this change")
        return w

    def evolve(self, key, job, change, *, evidence, other="", name="", traits=(), agreed=False):
        """Use one demonstrated, paid return once. Division never creates a reserve."""
        key, job, evidence = map(label, (key, job, evidence))
        c, r, w = self._c, self.get(key), self._proof(key, job)
        self._access(key, r.body)
        if self._busy(key) or type(agreed) is not bool:
            raise ValueError("resolve outstanding obligations first")
        other = label(other) if other != "" else ""
        name = label(name) if name != "" else ""
        traits = _distinct(traits)
        if change == "deepen" and not (other or name or traits):
            if r.control >= 2:
                raise ValueError("this fire already holds the finest control")
            row = replace(r, control=r.control + 1)
        elif change == "divide" and other and other not in self._history and name and not traits:
            if r.tolerance < 2 or r.strain >= r.tolerance or r.sentient and not agreed:
                raise ValueError("division requires spare tolerance and a willing fire")
            row = replace(r, tolerance=r.tolerance - 1)
            self._save(other, replace(r, name=name, parent=key, strain=0, tolerance=1), evidence)
        elif change == "assimilate" and other and not (name or traits):
            donor = self._access(other, r.body)
            if (other == key or donor.borrower or self._busy(other) or donor.sentient and not agreed
                    or donor.taint or donor.strain or donor.root == r.root):
                raise ValueError("use an unencumbered, compatible independent source")
            row = replace(r, traits=tuple(dict.fromkeys(r.traits + donor.traits)),
                          requires=tuple(dict.fromkeys(r.requires + donor.requires)))
            self._save(other, replace(donor, state="extinguished"), evidence)
        elif change == "transform" and not other and name and traits:
            row = replace(r, name=name, traits=traits, heat=-r.heat)
        elif change == "reassess" and other and other != job and not (name or traits):
            repeat = self._proof(key, other)
            if (any(t.fire_grade != r.grade or t.demand <= r.grade for t in (w, repeat))
                    or any(c.fabrication.inspect(k).quality < 3 for k in (job, other))):
                raise ValueError("repeat sound work above the current measured grade")
            row = replace(r, grade=r.grade + 1)
            self._jobs[other] = replace(repeat, growth=change)
        else:
            raise ValueError("choose one supported development of the fire")
        self._jobs[job] = replace(w, growth=change)
        self._log(len(c._journal), "evolve", key, job, change, evidence, other, name, traits, agreed)
        return self._save(key, row, evidence)

    def _replay(self, event):
        match event:
            case ["kindle", key, body, dict() as opts]:
                self.kindle(key, body, **opts)
            case ["lend", key, borrower, evidence, agreed]:
                self.lend(key, borrower, evidence=evidence, agreed=agreed)
            case ["condition", key, state, evidence]:
                self.condition(key, state, evidence=evidence)
            case ["repair", key, evidence]:
                self.repair(key, evidence=evidence)
            case ["evolve", key, job, change, evidence, other, name, traits, agreed]:
                self.evolve(key, job, change, evidence=evidence, other=other,
                            name=name, traits=traits, agreed=agreed)
            case _:
                raise ValueError("unknown soul fire event")
