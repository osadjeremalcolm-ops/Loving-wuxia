"""Named works within an estate. A workshop and its roof are paid for only once."""

from dataclasses import asdict, dataclass, replace
from fractions import Fraction

from .districts import Stage
from .estates import Installation, ProjectEstimate
from .geography import _fields, _labels, label
from .grades import grade
from .harvest import _exact
from .realms import realm
from .standards import _count


@dataclass(frozen=True, slots=True)
class Plan:
    name: str
    service: str
    slots: int
    grade: int
    quality: int
    area: int
    components: tuple[tuple[str, str, int], ...]  # structural role, material, whole units
    upkeep: int = 1
    realm: int = 1
    terrain: tuple[str, ...] = ()
    needs: tuple[str, ...] = ()    # named prerequisite wings
    power: int = 0                 # qi per local minute
    defence: int = 0               # protection against structural wear
    technique: str = ""            # qualified practice required of the contractor
    load: int = 1                  # demand on the site's foundations
    crew: bool = False
    complexity: int = 1

    def __post_init__(self):
        _fields(self, required=("name", "service"), names=("terrain", "needs"))
        if self.service.startswith("@wing/"):
            raise ValueError("give a use, not a physical bank identifier")
        for v in (self.load, self.area, self.complexity):
            _count(v, positive=True)
        if self.complexity > 8 or type(self.crew) is not bool:
            raise ValueError("give complexity 1–8 and a staffing flag")
        realm(self.realm)
        _count(self.defence)
        _count(self.power)
        self.installation("_")
        rows = tuple((label(k), label(v), _count(n, positive=True)) for k, v, n in self.components)
        if not rows or len({k for k, _, _ in rows}) != len(rows):
            raise ValueError("give a distinct structural role to each material")
        object.__setattr__(self, "components", rows)
        if self.technique != "":
            object.__setattr__(self, "technique", label(self.technique))

    def installation(self, key, condition=100):
        return Installation("@wing/" + key, self.slots, self.quality,
                            grade(self.grade).major, condition, self.upkeep)


@dataclass(frozen=True, slots=True)
class District:
    area: int
    load: int
    terrain: tuple[str, ...]
    rights: str
    carrier: str = ""


@dataclass(frozen=True, slots=True)
class Wing:
    estate: str
    plan: Plan
    origin: str
    until: Fraction = Fraction()
    staff: str = ""
    closed: str = ""


@dataclass(frozen=True, slots=True)
class Operation:
    slots: int
    quality: int
    condition: int
    faults: tuple[str, ...]


class Architecture:
    def __init__(self, session):
        self._c = session
        self._districts = {}
        self._wings = {}
        self._pending = {}
        self._links = {}
        self._history = {}
        self._banks = {}
        self._physical = set()

    def _record(self, first, action, key, *args):
        self._history.setdefault(key, []).append((self._c.now, action, args[-1]))
        self._c._journal[first:] = [["architecture", action, key, *args]]

    def history(self, key):
        return tuple(self._history.get(key, ()))

    def district(self, estate, *, area, load, terrain, rights, carrier="", evidence):
        """Survey the usable ground, deck, cavern or interior plot after existing buildings."""
        estate, rights, evidence = map(label, (estate, rights, evidence))
        site = self._c.estates.get(estate)
        if estate in self._districts:
            raise ValueError("this ground is already surveyed")
        if carrier != "":
            carrier = label(carrier)
            self._c.harvest._present(carrier, site.place)
        d = District(_count(area, positive=True), _count(load, positive=True),
                     _labels(terrain), rights, carrier)
        world = self._c.atlas.place(site.place).world
        if world in self._c.inner_worlds._history:
            plots = dict(self._c.inner_worlds.get(world).plots)
            self._support_plots(world, plots)
            if d.area > plots.get(site.place, 0) * 1_000_000 - self._held_area(site.place):
                raise ValueError("the district exceeds the measured interior plot")
        self._districts[estate] = d
        self._record(len(self._c._journal), "district", estate, asdict(d), evidence)
        return d

    def _held_area(self, place):
        return sum(d.area for k, d in self._districts.items()
                   if self._c.estates.get(k).place == place)

    def _support_plots(self, world, plots):
        for estate in self._districts:
            place = self._c.estates.get(estate).place
            if (self._c.atlas.place(place).world == world
                    and self._held_area(place) > plots.get(place, 0) * 1_000_000):
                raise ValueError("account for existing districts before reducing the plot")

    def space(self, estate, *, exclude=None):
        d = self._districts[estate]
        # An interrupted replacement restores its predecessor. Keep both options viable.
        area, load = d.area, d.load
        for key in self._wings.keys() | self._pending.keys():
            if key != exclude:
                plans = [book[key].plan for book in (self._wings, self._pending)
                         if key in book and book[key].estate == estate]
                area -= max((p.area for p in plans), default=0)
                load -= max((p.load for p in plans), default=0)
        return area, load

    def _check(self, key, estate, plan):
        if not isinstance(plan, Plan) or key in self._pending:
            raise ValueError("choose an idle site and a plan")
        d = self._districts[estate]
        area, load = self.space(estate, exclude=key)
        if area < plan.area or load < plan.load or not set(plan.terrain) <= set(d.terrain):
            raise ValueError("insufficient ground, structural support or terrain")
        if key in plan.needs:
            raise ValueError("a structure cannot support itself")
        for support in plan.needs:
            if self.get(support).estate != estate or key in self._supports(support):
                raise ValueError("support must be local and independent")
        old = self._wings.get(key)
        if old and (old.estate != estate or old.plan.service != plan.service):
            raise ValueError("an extension must serve the same site and purpose")
        if not old and (estate, "@wing/"+key) in self._c.estates._paid:
            raise ValueError("this bank already has a physical record")
        if self._c.estates.get(estate).kind == "city" and plan.service in (
                "yard", "garden", "furnace", "vault"):
            raise ValueError("use the terrace lease for its reserved facilities")

    def _supports(self, key):
        seen, queue = set(), [key]
        while queue:
            k = queue.pop()
            if k not in seen:
                seen.add(k)
                for book in (self._wings, self._pending):
                    if k in book:
                        queue.extend(book[k].plan.needs)
        return seen

    def get(self, key):
        return self._wings[label(key)]

    def survey(self, key, estate, plan, *, condition, evidence):
        """Recognise a standing wing or ruin, excluding any bank already counted."""
        key, estate, evidence = map(label, (key, estate, evidence))
        if key in self._wings:
            raise ValueError("use a paid repair or extension")
        self._check(key, estate, plan)
        unit = plan.installation(key, condition)
        e = self._c.estates
        e._replace(estate, unit)
        e._paid[estate, unit.kind] = e._now(estate)
        self._install(key, Wing(estate, plan, evidence))
        self._record(len(self._c._journal), "survey", key, estate, asdict(plan), condition, evidence)
        return self.get(key)

    def _install(self, key, wing):
        self._physical.add((wing.estate, "@wing/"+key))
        self._wings[key] = wing
        self._banks.setdefault((wing.estate, wing.plan.service), set()).add(key)

    def _raw(self, key):
        return self._c.estates._unit(self.get(key).estate, "@wing/"+key)

    def status(self, key):
        return self._status(key, {})

    def _status(self, key, cache):
        if key in cache:
            return cache[key]
        c, w, b = self._c, self.get(key), self._raw(key)
        faults = list(filter(None, (w.closed,)))
        if not c.cosmos.supported(c.atlas.place(c.estates.get(w.estate).place).world):
            faults.append("world support")
        if not b.available:
            faults.append("under construction" if key in self._pending else "inoperable")
        if w.plan.power and c.estates._now(w.estate) >= w.until:
            faults.append("power")
        if w.plan.crew and (not w.staff or not c.rosters.staffed(w.staff)
                            or c.rosters.get(w.staff).allocation.shift.start > c.estates._now(w.estate)):
            faults.append("staff")
        d = self._districts[w.estate]
        if d.carrier and c.atlas._positions.get(d.carrier) != c.estates.get(w.estate).place:
            faults.append("away from berth")
        for source in w.plan.needs:
            if not self._status(source, cache).slots:
                faults.append(source)
        state = Operation(0 if faults else b.available, 0 if faults else b.effective,
                          b.condition, tuple(faults))
        cache[key] = state
        return state

    def banks(self, estate, kind):
        cache = {}
        for k in sorted(self._banks.get((estate, kind), ())):
            state = self._status(k, cache)
            if state.slots:
                yield state.slots, state.quality, grade(self.get(k).plan.grade).major

    def requirements(self, key, plan):
        # Reuse intact portions only on a like-for-like repair.
        old = self._wings.get(key)
        reuse = self._raw(key).condition if old and old.plan == plan else 0
        return {role: (mat, max(1, (qty * (100 - reuse) + 99) // 100))
                for role, mat, qty in plan.components}

    def estimate(self, key, estate, plan, market, *, prices=None, trade="smith"):
        """Price each structural role locally. Credit usable pieces on a like repair."""
        self._check(label(key), label(estate), plan)
        c, g = self._c, grade(plan.grade)
        bill = self.requirements(key, plan)
        stock = sum(q for _, q in bill.values())
        minimum = c.estates.bundles(estate, plan.installation(key), service=plan.service)
        if stock < minimum:
            raise ValueError(f"the design needs at least {minimum} units")
        materials = sum(q * c.economy.ask(market, (prices or {}).get(role, "tool"),
                                          grade=g.major, division=g.division, quality=plan.quality)
                        for role, (_, q) in bill.items())
        labour = stock * g.major * plan.complexity * (plan.quality + 1) * 120
        return ProjectEstimate(stock, labour, materials, c.economy.wage(market, trade, minutes=labour))

    def begin(self, key, estate, plan, stage, *, roles, by, evidence):
        key, estate, by, evidence = map(label, (key, estate, by, evidence))
        self._check(key, estate, plan)
        c = self._c
        if not isinstance(stage, Stage) or not isinstance(roles, dict):
            raise ValueError("give an agreed district stage and a lot per role")
        needed = self.requirements(key, plan)
        if roles.keys() != needed.keys():
            raise ValueError("supply each structural role")
        committed = dict(stage.stock)
        for role, (name, amount) in needed.items():
            lot = roles[role]
            if (lot not in committed or c.harvest.crop(c.harvest.lot(lot).crop).name != name
                    or committed[lot] < amount):
                raise ValueError(f"short or unsuitable material for {role}")
            committed[lot] -= amount
        if stage.duration < plan.complexity * sum(n for _, n in needed.values()):
            raise ValueError("the proposed stage is too brief")
        if plan.technique:
            provider = c.services.quote(stage.crew).service.provider
            if not provider or not c.people.practice(provider, plan.technique).qualified:
                raise ValueError("a qualified builder is required")
        first = len(c._journal)
        job = c.estates.begin(estate, plan.installation(key), stage, by=by,
                              reason=evidence, _wing=plan.service)
        self._physical.add((estate, "@wing/"+key))
        self._pending[key] = Wing(estate, plan, evidence)
        self._record(first, "begin", key, estate, asdict(plan), asdict(stage),
                     dict(roles), by, evidence)
        return job

    def finish(self, key, *, by, evidence, interrupted=False):
        key, by, evidence = map(label, (key, by, evidence))
        if type(interrupted) is not bool:
            raise ValueError("give the inspection result")
        w = self._pending[key]
        first = len(self._c._journal)
        result = self._c.estates.finish(w.estate, "@wing/"+key, by=by, finding=evidence,
                                        interrupted=interrupted, _wing=True)
        if not interrupted:
            old = self._wings.get(key)
            if old and old.plan == w.plan:
                w = replace(w, staff=old.staff, until=old.until, closed=old.closed)
            self._install(key, w)
        elif key not in self._wings:
            self._physical.discard((w.estate, "@wing/"+key))
        del self._pending[key]
        self._record(first, "finish", key, by, interrupted, evidence)
        return result

    def operate(self, key, *, by, evidence, duration=0, branch="formation", staff="", closed=""):
        key, by, branch, evidence = map(label, (key, by, branch, evidence))
        w, c = self.get(key), self._c
        c.estates._permit(w.estate, by)
        _count(duration)
        if key in self._pending or (duration and (not w.plan.power or not self._raw(key).available)):
            raise ValueError("only an intact powered structure can bank energy")
        for value in (staff, closed):
            if value != "":
                label(value)
        if staff:
            booking = c.rosters.get(staff)
            if (not c.rosters.staffed(staff)
                    or any(k != key and item.staff == staff for k, item in self._wings.items())
                    or booking.institution != c.estates.get(w.estate).owner
                    or booking.allocation.shift.place != c.estates.get(w.estate).place):
                raise ValueError("assign a free and staffed shift from the owner")
        first = len(c._journal)
        until = w.until
        if duration:
            c.husbandry.spend(w.estate, branch, duration * w.plan.power, reason=evidence)
            until = max(c.estates._now(w.estate), until) + duration
        self._wings[key] = replace(w, staff=staff, closed=closed, until=until)
        self._record(first, "operate", key, by, duration, branch, staff, closed, evidence)

    def damage(self, key, amount, *, evidence, bypass=False):
        key, evidence = label(key), label(evidence)
        w = self.get(key)
        if type(bypass) is not bool:
            raise ValueError("specify whether the defence was bypassed")
        protection = 0 if bypass or not self.status(key).slots else w.plan.defence
        loss = max(0, _count(amount, positive=True) - protection)
        first = len(self._c._journal)
        if loss:
            self._c.estates.wear(w.estate, "@wing/"+key, loss, reason=evidence)
        self._record(first, "damage", key, amount, bypass, evidence)
        return self.status(key)

    def connect(self, key, mode, route, *, by, evidence):
        """Support one existing directed road or gate with this physical structure."""
        key, mode, route, by, evidence = map(label, (key, mode, route, by, evidence))
        w, c = self.get(key), self._c
        c.estates._permit(w.estate, by)
        if mode not in ("road", "gate") or (mode, route) in self._links:
            raise ValueError("choose an unassigned road or gate")
        line = c.gates.get(route) if mode == "gate" else c.atlas.route(route)
        if c.estates.get(w.estate).place not in (line.origin, line.destination):
            raise ValueError("the structure must be at an endpoint")
        self._links[mode, route] = key
        self._record(len(c._journal), "connect", key, mode, route, by, evidence)

    def open(self, mode, route):
        key = self._links.get((mode, route))
        return key is None or bool(self.status(key).slots)

    def project(self, opening, changes, *, commuters=None, teachers=None):
        """Intake at full operation after simultaneous builds, replacements or repairs."""
        if not isinstance(changes, dict) or not changes:
            raise ValueError("give a plan per changed wing")
        estate = self._c.estates._links[label(opening)][0]
        area, load = self.space(estate)
        capacities = {}
        for key, plan in changes.items():
            if label(key) != key:
                raise ValueError("use the exact wing identifier")
            self._check(key, estate, plan)
            kind = plan.service
            if kind not in capacities:
                capacities[kind] = self._c.estates.capacity(estate, kind)
            old = self._wings.get(key)
            if old:
                area += old.plan.area
                load += old.plan.load
                capacities[kind] -= self.status(key).slots
            capacities[kind] += plan.slots
            area -= plan.area
            load -= plan.load
        if area < 0 or load < 0:
            raise ValueError("the combined works exceed the available ground or support")
        return self.forecast(opening, capacities=capacities, commuters=commuters, teachers=teachers)

    def forecast(self, opening, *, capacities=None, commuters=None, teachers=None):
        return self._c.organisations.intake(opening, _forecast=(
            {label(k): _count(v) for k, v in (capacities or {}).items()},
            None if commuters is None else _count(commuters),
            None if teachers is None else _count(teachers)))

    def brief(self, estate):
        """Private keeper view. Describe only what the visitor could discover."""
        e = self._c.estates
        return dict(ground=self.space(estate), bills=e.due(estate), intake=e.refresh(estate),
                    jobs=tuple(k for k, w in self._pending.items() if w.estate == estate),
                    wings={k: self.status(k) for k, w in self._wings.items() if w.estate == estate})

    def _replay(self, event):
        match event:
            case ["district", k, d, e]:
                self.district(k, **d, evidence=e)
            case ["survey", k, estate, plan, condition, e]:
                self.survey(k, estate, Plan(**plan), condition=condition, evidence=e)
            case ["begin", k, estate, plan, stage, roles, by, e]:
                s = Stage(**{**stage, "duration": _exact(stage["duration"])})
                self.begin(k, estate, Plan(**plan), s, roles=roles, by=by, evidence=e)
            case ["finish", k, by, interrupted, e]:
                self.finish(k, by=by, evidence=e, interrupted=interrupted)
            case ["damage", k, n, bypass, e]:
                self.damage(k, n, bypass=bypass, evidence=e)
            case ["operate", k, by, duration, branch, staff, closed, e]:
                self.operate(k, by=by, duration=duration, branch=branch, staff=staff, closed=closed, evidence=e)
            case ["connect", k, mode, route, by, e]:
                self.connect(k, mode, route, by=by, evidence=e)
            case _:
                raise ValueError("unknown construction event")
