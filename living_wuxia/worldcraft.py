"""A made world needs a physical seat, a demonstrated use and a paid first opening."""

from collections.abc import Mapping
from dataclasses import dataclass
from fractions import Fraction

from .cosmology import WorldProfile
from .creation import Function, POWER
from .geography import Place, label
from .grades import creation_guide, grade
from .interiors import Interior
from .reserves import _exact
from .routes import minutes


@dataclass(frozen=True, slots=True)
class Foundation:
    world: str
    founder: str
    body: str
    parent: str
    core: str
    seat: str
    grade: int
    quality: int
    rank: int
    paid: tuple[tuple[str, Fraction], ...]
    evidence: str

    @property
    def guide(self):
        return creation_guide(self.grade, self.rank, self.quality)


class Worldcraft:
    def __init__(self, session):
        self._c = session
        self._foundations = {}
        self._seats = {}
        self._pledged = set()

    def __contains__(self, world):
        return world in self._foundations

    def get(self, world):
        return self._foundations[label(world)]

    def core(self, world):
        """The current physical support. The original remains in the founding receipt."""
        return self._c.creation.link(self.get(world).seat).parts[0]

    def supported(self, world):
        """Check only the actual seat here. Cosmology walks ancestral support once."""
        if world not in self:
            return True
        c, seat = self._c, self.get(world).seat
        if seat not in c.interiors.get(world).profile.dependencies:
            return True
        link = c.creation.link(seat)
        core = link.parts[0]
        if link.ended or (core in c.studio._drafts and not c.studio.remaining(core)):
            return False
        finish = c.creation.get(core).finish
        index = self._grade(core)
        return bool(finish.quality and index >= self.get(world).grade
                    and finish.power == POWER[grade(index).major - 1])

    def _grade(self, core):
        c = self._c
        if core in c.studio._drafts:
            return c.studio.get(core).spec.grade
        # A historical finish proves only a major band. Use its lowest division.
        power = c.creation.get(core).finish.power
        return 1 + 4 * POWER.index(power) if power in POWER else 0

    def _check_core(self, core, body):
        c = self._c
        w = c.creation._done(core)
        if (core in self._pledged or core in c.creation._batches or c.creation.supports(core)
                or w.holder != body or not w.components or not w.finish.quality
                or not c.creation.proven(core)):
            raise ValueError("use an unpledged, proven physical work in the founder's custody")
        if core in c.creation._marketed:
            ware = c.markets._held(core, body)
            if ware.owner != c.people.owner(body) or c.keeping.current(core):
                raise ValueError("settle title and custody of the core first")
        index = self._grade(core)
        if (not index or w.finish.power != POWER[grade(index).major - 1]
                or (core in c.studio._drafts and not c.studio.remaining(core))):
            raise ValueError("the core needs a sound graded finish")
        return index, w.finish.quality

    def _transfer(self, seat, old, new):
        """Invoked after Creation has checked both supports, just before its transfer."""
        if seat in self._seats:
            current = self.get(self._seats[seat])
            index, _ = self._check_core(new, self._c.creation.get(old).holder)
            if index < current.grade:
                raise ValueError("the replacement cannot sustain this world")
            self._pledged.add(new)

    def found(self, key, body, core, *, name, boundary, support, area_km2, plots, costs,
              evidence, rate=1, arrival=None, branch=None, consequence=None):
        """Open a bounded world around a paid core. Establish passage separately."""
        key, body, core, name, boundary, support, evidence = map(
            label, (key, body, core, name, boundary, support, evidence))
        c, seat = self._c, "world-seat/" + key
        founder = c.people.owner(body)
        state = c.progression.get(founder)
        c.endurance.require(body, "found world")
        parent = c.atlas.place(c.atlas.position(body)).world
        c.cosmos.get(parent)
        if (key in c._clocks or seat in c.creation._links or not c.cosmos.supported(parent)):
            raise ValueError("choose a new world and seat in a supported exterior")
        if branch is not None:
            branch = label(branch)
        elif founder in c.inner_worlds._primary:
            raise ValueError("document what sustains this additional interior")
        index, quality = self._check_core(core, body)
        creation_guide(index, state.highest, quality)
        area = minutes(area_km2, "area in km²", positive=True)
        rate = minutes(rate, "rate", positive=True)
        if not isinstance(plots, Mapping) or not plots:
            raise ValueError("identify at least one actual place")
        sites = {}
        for raw, size in plots.items():
            place = label(raw)
            if place in sites or place in c.atlas._places:
                raise ValueError("give each site its own unused map key")
            sites[place] = minutes(size, "plot area in km²", positive=True)
        arrival = next(iter(sites)) if arrival is None else label(arrival)
        if arrival not in sites or sum(sites.values()) > area:
            raise ValueError("allocate the arrival and all plots within the measured surface")
        chart = WorldProfile(name, evidence, support)
        interior = Interior(arrival, boundary, support, dependencies=(seat,), extent=f"{area} km²")
        function = Function(core, "Open the first boundary", support, key, boundary,
                            "Until the seat is severed", "Sever the seat", support,
                            "The dependent world loses support")
        paid, consequence = c.reserves._costs(c.reserves._body(body), costs, consequence)
        if not any(paid.values()):
            raise ValueError("pay for the opening from a real reserve")
        receipt = Foundation(key, founder, body, parent, core, seat, index, quality,
                             state.highest, tuple(paid.items()), evidence)

        # No external callbacks or discretionary choices remain after this point.
        first = len(c._journal)
        c.reserves.spend(body, paid, reason=evidence, consequence=consequence)
        c.creation.bind(seat, function, (core,), charges=1)
        c.creation.activate(seat, body, (core,), target=key, result=evidence)
        c.add_world(key, rate, parent=parent)
        for place in sites:
            c.atlas.add_place(place, Place(key, place))
        c.interiors.found(key, interior, founder=founder, reason=evidence)
        c.cosmos.chart(key, chart, parent=parent, reason=evidence)
        self._foundations[key] = receipt
        self._seats[seat] = key
        self._pledged.add(core)
        c.inner_worlds.survey(key, area, plots=sites, evidence=evidence, branch=branch)
        c._journal[first:] = [["worldcraft", "found", key, body, core, name, boundary, support,
                               area, sites, paid, evidence, rate, arrival, branch, consequence]]
        return receipt

    def brief(self, world):
        entry = self.get(world)
        c = self._c
        report = c.inner_worlds.report(world, exterior=entry.parent)
        yield f"{c.cosmos.get(world).profile.name} · {entry.guide.power.name} · {entry.guide.fit}"
        yield f"{self.core(world)} · {'supported' if report.supported else 'support lost'}"
        yield f"{report.survey.free_km2} km² unassigned · rate {report.relative_rate}"
        yield c.interiors.get(world).profile.support

    def _replay(self, event):
        match event:
            case ["found", key, body, core, name, boundary, support, area, dict() as plots,
                  dict() as costs, evidence, rate, arrival, branch, consequence]:
                self.found(key, body, core, name=name, boundary=boundary, support=support,
                           area_km2=_exact(area), plots={k: _exact(v) for k, v in plots.items()},
                           costs={k: _exact(v) for k, v in costs.items()}, evidence=evidence,
                           rate=_exact(rate), arrival=arrival, branch=branch, consequence=consequence)
            case _:
                raise ValueError("unknown worldcraft event")
