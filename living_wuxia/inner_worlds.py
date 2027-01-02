"""Scale VII. Measured land and intentional changes to a world's clock.

Custody, ancestry, biology and residence retain their existing owners. A survey
describes a demonstrated interior. It never populates a world or opens a route.
"""

from collections.abc import Mapping
from dataclasses import asdict, dataclass
from fractions import Fraction

from .census import Count
from .geography import _labels, label
from .harvest import Crop
from .inner_trade import InnerFarm, _site
from .inner_scale import InnerScale, inner_scale
from .interiors import WorldEntry
from .reserves import _exact
from .routes import minutes


@dataclass(frozen=True, slots=True)
class Survey:
    when: Fraction
    local: Fraction
    world: str
    founder: str
    rank: int
    area_km2: Fraction
    plots: tuple[tuple[str, Fraction], ...]
    branch: str
    evidence: str

    @property
    def free_km2(self):
        """Unassigned surface, which may include open water and uninhabitable land."""
        return self.area_km2 - sum(area for _, area in self.plots)


def _compare(value, bounds):
    if bounds is None:
        return "individual"
    low, high = bounds
    return "below" if value < low else "above" if value > high else "within"


@dataclass(frozen=True, slots=True)
class InnerReport:
    survey: Survey
    interior: WorldEntry
    scale: InnerScale
    supported: bool
    residents: Count | None
    local_since_survey: Fraction
    parent_clock: str | None
    rate: Fraction
    exterior: str
    relative_rate: Fraction

    @property
    def extent(self):
        return _compare(self.survey.area_km2, self.scale.area_km2)

    @property
    def pace(self):
        ordinary = _compare(self.rate, self.scale.ordinary_rate)
        if ordinary == "above" and self.rate <= self.scale.exceptional_rate:
            return "exceptional"
        return ordinary


@dataclass(frozen=True, slots=True)
class InnerSource:
    world: str
    place: str
    area_km2: Fraction
    conditions: tuple[str, ...]
    evidence: str


class InnerWorlds:
    def __init__(self, session):
        self._session = session
        self._history: dict[str, list[Survey]] = {}
        self._primary: dict[str, str] = {}
        self._sources: dict[str, InnerSource] = {}
        self._farms: dict[str, InnerFarm] = {}
        self._retired: set[str] = set()

    def _live(self, world):
        c = self._session
        entry = c.interiors.get(world)
        if not c.cosmos.supported(world):
            raise ValueError("restore support or settle the world's loss first")
        return entry

    def history(self, world):
        return tuple(self._history[label(world)])

    def get(self, world):
        return self._history[label(world)][-1]

    def survey(self, world, area_km2, *, evidence, plots=None, branch=None):
        """Measure a primary or document how a further interior was sustained.

        Plots are disjoint footprints. Supply a full replacement on redistribution.
        A smaller survey must account for all existing plots before taking effect.
        """
        c = self._session
        world, evidence = label(world), label(evidence)
        founder = self._live(world).founder
        rank = c.progression.get(founder).highest
        # A physically sponsored interior is independent of an innate Inner Seed.
        if rank < 6 and world not in c.worldcraft:
            raise ValueError("an Inner Seed has yet to establish a lasting interior")
        history = self._history.get(world)
        if history:
            if branch is not None:
                raise ValueError("the origin of an existing interior is already recorded")
            branch = history[0].branch
        elif branch is not None:
            branch = label(branch)
        elif founder in self._primary:
            raise ValueError("describe the independent support of an additional interior")
        else:
            branch = ""
        area = minutes(area_km2, "area in km²", positive=True)
        if plots is None:
            plots = dict(history[-1].plots) if history else {}
        if not isinstance(plots, Mapping):
            raise TypeError("supply areas by place")
        sites = {}
        for key, size in plots.items():
            place = label(key)
            if place in sites or c.atlas.place(place).world != world:
                raise ValueError("measure each site once within its own world")
            sites[place] = minutes(size, "plot area in km²", positive=True)
        survey = Survey(c.now, c.reading(world), world, founder, rank, area,
                        tuple(sites.items()), branch, evidence)
        c.architecture._support_plots(world, sites)
        if survey.free_km2 < 0:
            raise ValueError("the combined plots exceed this world's measured surface")
        if not branch:
            self._primary[founder] = world
        self._history.setdefault(world, []).append(survey)
        c.arts._lost_connections(evidence)
        c._journal.append(["inner", "survey", world, area, sites,
                           branch if not history and branch else None, evidence])
        return survey

    def plot(self, world, place):
        """No allocation implies no measured working land at that site."""
        return dict(self.get(world).plots).get(label(place), Fraction())

    def report(self, world, *, exterior):
        """Compare a world with its own clock parent and any named outer clock.

        Use its founder's demonstrated peak at the survey, even after succession.
        A census is the last known roll, including when a world has been lost.
        """
        c = self._session
        world, exterior = label(world), label(exterior)
        survey = self.get(world)
        try:
            root = c.population.root(world)
        except KeyError:
            residents = None
        else:
            residents = c.population.report(root).residents
        clock = c._clocks[world]
        return InnerReport(survey, c.interiors.get(world), inner_scale(survey.rank),
                           c.cosmos.supported(world), residents, clock.reading - survey.local,
                           clock.parent, clock.rate, exterior, c.ratio(exterior, world))

    def _check_farm(self, world, farm):
        if farm.key in self._retired or self._farms.get(farm.key, farm) != farm:
            raise ValueError("use this planting's recorded terms")
        place = farm.crop.place
        others = sum(other.km2_per_bed * other.crop.beds
                     for other in self._farms.values()
                     if other.crop.place == place and other.key != farm.key)
        if farm.km2_per_bed is None:
            if others:
                raise ValueError("measure beds sharing a registered plot")
        elif self.plot(world, place) < others + farm.km2_per_bed * farm.crop.beds:
            raise ValueError("these beds exceed the measured plot")

    def plant(self, farm, *, evidence):
        """Reserve measured ground across seasons. Actual pickings remain separate."""
        evidence = label(evidence)
        if not isinstance(farm, InnerFarm) or farm.km2_per_bed is None:
            raise ValueError("a lasting planting needs measured beds")
        if farm.key in self._farms:
            raise ValueError("this planting is already established")
        c = self._session
        _site(c, farm)
        c.harvest._present(farm.crop.holder, farm.crop.place)
        self._farms[farm.key] = farm
        c._journal.append(["inner", "plant", asdict(farm), evidence])
        return farm

    def farm(self, key):
        return self._farms[label(key)]

    def uproot(self, key, *, evidence):
        """Free the land without losing the provenance of existing goods."""
        key, evidence = label(key), label(evidence)
        del self._farms[key]
        self._retired.add(key)
        self._session._journal.append(["inner", "uproot", key, evidence])

    def bind(self, ability, area_km2, *, conditions=(), evidence):
        """Tie a projection to the measured terrain feeding its existing conduit.

        The footprint is a minimum extent of connected habitat, not consumable
        stock. Gate slots, paid charges and local laws keep their usual owners.
        """
        ability, evidence = label(ability), label(evidence)
        c = self._session
        gate = c.arts.ability(ability).conduit
        if not gate or ability in self._sources:
            raise ValueError("bind a power conduit once per technique")
        place = c.gates.get(gate).origin
        world = c.atlas.place(place).world
        self.get(world)
        self._live(world)
        area = minutes(area_km2, "source area in km²", positive=True)
        needs = _labels(conditions)
        entry = InnerSource(world, place, area, needs, evidence)
        if self._shortfall(entry):
            raise ValueError("establish the working habitat before binding the technique")
        self._sources[ability] = entry
        c._journal.append(["inner", "bind", ability, area, needs, evidence])
        return entry

    def _shortfall(self, source):
        if self.plot(source.world, source.place) < source.area_km2:
            return ("inner terrain",)
        # Check physical conditions only. Asking for projected laws here could
        # make two mutually dependent techniques justify one another.
        records = self._session.interiors.habitat_history(source.place)
        present = records[-1].habitat.conditions if records else ()
        return tuple(condition for condition in source.conditions if condition not in present)

    def missing(self, ability):
        source = self._sources.get(label(ability))
        return self._shortfall(source) if source else ()

    def retime(self, world, rate, *, body, function, costs, support, consequence=None):
        """Pay to reset the local rate against the clock parent, from now on.

        Only the keeper or an embodied local World Spirit can use this working.
        The cost is the actual adjustment. Support names what maintains it afterwards.
        For a natural change to a law use the general Chronicle.change_rate instead.
        """
        c = self._session
        world, body, function, support = map(label, (world, body, function, support))
        speed = minutes(rate, "rate", positive=True)
        self.get(world)
        state = self._live(world)
        actor = c.people.owner(body)
        location = c.atlas.place(c.atlas.position(body)).world
        if not c.cosmos.supported(location):
            raise ValueError("the acting body has lost its support")
        if actor != state.host and not (actor in state.profile.spirits and location == world):
            raise ValueError("this working needs a keeper or a resident World Spirit")
        if c._clocks[world].rate == speed:
            raise ValueError("the world already keeps that rate")
        c.endurance.require(body, function)
        c.progression.available_until(actor, function)
        c.reserves.check(body, costs, consequence=consequence)
        if not any(costs.values()):
            raise ValueError("name the actual cost of this working")
        _, paid, _, consequence = c.reserves._spend(
            body, costs, reason=support, consequence=consequence)
        c._set_rate(world, speed)
        c._journal.append(["inner", "retime", world, speed, body, function,
                           paid, support, consequence])

    def _replay(self, event):
        match event:
            case ["survey", world, area, dict() as plots, branch, evidence]:
                self.survey(world, _exact(area), plots={p: _exact(v) for p, v in plots.items()},
                            branch=branch, evidence=evidence)
            case ["plant", {"crop": dict() as crop, **fields}, evidence]:
                values = crop.copy()
                for key in ("weight", "shelf_life"):
                    if values.get(key) is not None:
                        values[key] = _exact(values[key])
                for key in ("season", "first_local", "km2_per_bed"):
                    fields[key] = _exact(fields[key])
                self.plant(InnerFarm(crop=Crop(**values), **fields), evidence=evidence)
            case ["uproot", key, evidence]:
                self.uproot(key, evidence=evidence)
            case ["bind", ability, area, conditions, evidence]:
                self.bind(ability, _exact(area), conditions=conditions, evidence=evidence)
            case ["retime", world, rate, body, function, dict() as costs, support, consequence]:
                self.retime(world, _exact(rate), body=body, function=function,
                            costs={k: _exact(v) for k, v in costs.items()},
                            support=support, consequence=consequence)
            case _:
                raise ValueError("unknown inner world event")
