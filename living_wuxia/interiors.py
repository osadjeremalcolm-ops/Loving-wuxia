"""The history of a bounded world, separate from any one observer's account.

One existing clock per consequential world. An entry records an established
change. People, goods, claims, routes and clock rates retain their own histories.
"""

from dataclasses import asdict, dataclass, replace
from fractions import Fraction

from .geography import _labels, label
from .identity import _Record


@dataclass(frozen=True, slots=True)
class Interior(_Record):
    """Arrival is an atlas place. Spirits are people, governments are communities.

    A tendency such as keeping water moving needs no person. If someone emerges
    from it, register that individual in People with their own mind and senses.
    """

    arrival: str
    boundary: str
    support: str
    extent: str = ""
    strain: str = ""
    renewal: str = ""
    will: str = ""
    reach: str = ""
    dependencies: tuple[str, ...] = ()
    spirits: tuple[str, ...] = ()
    governments: tuple[str, ...] = ()
    contingency: str = ""


@dataclass(frozen=True, slots=True)
class WorldEntry:
    when: Fraction
    local: Fraction
    world: str
    founder: str
    host: str
    status: str
    profile: Interior
    kind: str
    place: str
    change: str
    cause: str
    effects: tuple[str, ...] = ()
    related: str = ""
    survivors: tuple[str, ...] = ()
    losses: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class Habitat(_Record):
    """Physical conditions and dependable workings at a particular site."""

    conditions: tuple[str, ...] = ()
    laws: tuple[str, ...] = ()
    occupants: tuple[str, ...] = ()
    cycle: str = ""


@dataclass(frozen=True, slots=True)
class HabitatChange:
    when: Fraction
    local: Fraction
    place: str
    habitat: Habitat
    reason: str


@dataclass(frozen=True, slots=True)
class Assessment:
    """Missing means unestablished here. The GM settles effects on occupants."""

    missing_conditions: tuple[str, ...]
    missing_laws: tuple[str, ...]
    occupants: tuple[str, ...]

    @property
    def missing(self) -> tuple[str, ...]:
        return self.missing_conditions + self.missing_laws


class Interiors:
    def __init__(self, session):
        self._session = session
        self._history: dict[str, list[WorldEntry]] = {}
        self._habitats: dict[str, list[HabitatChange]] = {}

    def _log(self, *event):
        self._session._journal.append(["interior", *event])

    def get(self, world: str) -> WorldEntry:
        return self._history[label(world)][-1]

    def history(self, world: str) -> tuple[WorldEntry, ...]:
        return tuple(self._history[label(world)])

    def active(self, world: str) -> bool:
        """Ordinary exterior clocks remain usable without an Interior record."""
        world = label(world)
        self._session.reading(world)
        return world not in self._history or self.get(world).status != "destroyed"

    def held(self, world: str) -> bool:
        """A dependent world may have no custodian after a release."""
        return world in self._history and self.get(world).status == "held"

    def _require(self, world):
        if not self.active(world):
            raise ValueError("this world has been destroyed")

    def _profile(self, world, profile):
        if not isinstance(profile, Interior):
            raise TypeError("expected an Interior")
        c = self._session
        if c.atlas.place(profile.arrival).world != world:
            raise ValueError("arrival must be inside this world")
        for person in profile.spirits:
            c.people.person(person)
        for key in profile.governments:
            seats = c.people.community(key).places
            if not any(c.atlas.place(place).world == world for place in seats):
                raise ValueError("a local government needs a place in this world")

    def found(self, world: str, profile: Interior, *, founder: str, reason: str) -> WorldEntry:
        """Register an existing interior. This grants no rank or passage."""
        world, founder, reason = map(label, (world, founder, reason))
        if world in self._history:
            raise ValueError("this world already has a history")
        c = self._session
        c.people.person(founder)
        self._profile(world, profile)
        entry = WorldEntry(c.now, c.reading(world), world, founder, founder, "held",
                           profile, "found", profile.arrival, "First landscape", reason)
        self._history[world] = [entry]
        self._log("found", world, asdict(profile), founder, reason)
        return entry

    def _entry(self, world, kind, change, cause, *, place=None, effects=(),
               profile=None, related="", **fields):
        """Build a complete replacement before committing either side of a change."""
        self._require(world)
        old = self.get(world)
        c = self._session
        if profile is None:
            profile = old.profile
        if place is None:
            place = profile.arrival
        if c.atlas.place(place).world != world:
            raise ValueError("event must be inside this world")
        return replace(old, when=c.now, local=c.reading(world), kind=kind,
                       profile=profile, place=place, change=label(change), cause=label(cause),
                       effects=_labels(effects), related=related, **fields)

    def revise(self, world: str, profile: Interior, *, reason: str) -> WorldEntry:
        world = label(world)
        self._profile(world, profile)
        entry = self._entry(world, "revise", "Changed foundations", reason, profile=profile)
        self._history[world].append(entry)
        self._log("revise", world, asdict(profile), entry.cause)
        return entry

    def record(self, world: str, place: str, change: str, *, cause: str,
               effects=()) -> WorldEntry:
        """An event that may remain unknown even to the current host."""
        world, place = label(world), label(place)
        entry = self._entry(world, "record", change, cause, place=place, effects=effects)
        self._history[world].append(entry)
        self._log("record", world, place, entry.change, entry.cause, entry.effects)
        return entry

    def _support(self, world, support, dependencies):
        profile = self.get(world).profile
        if dependencies is None:
            dependencies = profile.dependencies
        return replace(profile, support=label(support), dependencies=dependencies)

    def release(self, world: str, *, support: str, reason: str, dependencies=None) -> WorldEntry:
        """Remove physical custody. Outstanding dependencies persist by default."""
        world = label(world)
        if not self.get(world).host:
            raise ValueError("world has no host")
        profile = self._support(world, support, dependencies)
        entry = self._entry(world, "release", "Released from custody", reason,
                            profile=profile, host="", status="released")
        self._history[world].append(entry)
        self._log("release", world, profile.support, entry.cause, profile.dependencies)
        return entry

    def entrust(self, world: str, host: str, *, support: str, access: str, claim: str,
                consent: str, reason: str, dependencies=None) -> WorldEntry:
        """Record an actual handover. A legal claim and the response may conflict."""
        world, host, access, claim, consent = map(label, (world, host, access, claim, consent))
        if host == self.get(world).host or self._session.people.experience(host).state == "ended":
            raise ValueError("choose a different living keeper")
        profile = self._support(world, support, dependencies)
        effects = (f"Access — {access}", f"Claim — {claim}", f"Consent — {consent}")
        entry = self._entry(world, "entrust", "Change of keeper", reason, host=host,
                            status="held", profile=profile, effects=effects)
        self._history[world].append(entry)
        self._log("entrust", world, host, profile.support, access, claim, consent,
                  entry.cause, profile.dependencies)
        return entry

    def _boundary(self, kind, world, other, here, there, reason):
        world, other, here, there, reason = map(label, (world, other, here, there, reason))
        if world == other:
            raise ValueError("a boundary needs two distinct worlds")
        prior = next((e for e in reversed(self._history[world]) if e.related == other), None)
        if prior and prior.kind == kind:
            raise ValueError("that relationship is already in effect")
        entries = []
        for key, neighbour, boundary in ((world, other, here), (other, world, there)):
            profile = replace(self.get(key).profile, boundary=boundary)
            entries.append(self._entry(key, kind, boundary, reason, related=neighbour,
                                       profile=profile))
        for entry in entries:
            self._history[entry.world].append(entry)
        self._log(kind, world, other, here, there, reason)
        return tuple(entries)

    def union(self, world: str, other: str, *, here: str, there: str, reason: str):
        """Two continuing skies. Describe the resulting boundary on each side."""
        return self._boundary("union", world, other, here, there, reason)

    def divide(self, world: str, other: str, *, here: str, there: str, reason: str):
        """Sever a union or identify a daughter registered on her own clock."""
        return self._boundary("divide", world, other, here, there, reason)

    def destroy(self, world: str, *, survivors, losses, effects, reason: str) -> WorldEntry:
        """Close this history after resolving bodies. Lists include unnamed groups
        and property. The clock remains a reference for dates and other clocks.
        """
        world = label(world)
        survivors, losses, effects = map(_labels, (survivors, losses, effects))
        if not effects or set(survivors).intersection(losses):
            raise ValueError("record distinct fates and the effects of destruction")
        if self._session.people.bodies_in(world):
            raise ValueError("resolve living bodies in the world before its loss")
        if self._session.souls.in_world(world):
            raise ValueError("resolve any departing or sheltered souls before loss")
        entry = self._entry(world, "destroy", "Irreversible loss", reason, host="",
                            status="destroyed", survivors=survivors, losses=losses,
                            effects=effects)
        self._history[world].append(entry)
        self._log("destroy", world, survivors, losses, effects, entry.cause)
        self._session.arts._lost_connections(entry.cause)
        return entry

    def habitat(self, place: str, habitat: Habitat, *, reason: str) -> HabitatChange:
        """Describe one site, including a possible destination outside the world."""
        place, reason = label(place), label(reason)
        if not isinstance(habitat, Habitat):
            raise TypeError("expected a Habitat")
        c = self._session
        world = c.atlas.place(place).world
        self._require(world)
        entry = HabitatChange(c.now, c.reading(world), place, habitat, reason)
        self._habitats.setdefault(place, []).append(entry)
        self._log("habitat", place, asdict(habitat), reason)
        c.arts._lost_connections(reason)
        return entry

    def habitat_history(self, place: str) -> tuple[HabitatChange, ...]:
        place = label(place)
        self._session.atlas.place(place)
        return tuple(self._habitats.get(place, ()))

    def _habitat(self, place):
        records = self._habitats.get(place)
        return records[-1].habitat if records else Habitat()

    def local_laws(self, place: str) -> frozenset[str]:
        """Independent sources available before any celestial grants or exceptions."""
        place = label(place)
        world = self._session.atlas.place(place).world
        self._require(world)
        return self._session.arts.laws(place).union(self._habitat(place).laws,
                                                   self._session.cosmos.laws(world),
                                                   self._session.dao_world.local_laws(place))

    def assess(self, place: str, *, needs=(), laws=()) -> Assessment:
        """Combine world-wide laws with conditions and workings at this site."""
        place = label(place)
        site = self._habitat(place)
        required = Habitat(conditions=needs, laws=laws)
        supported = self._session.heavens.apply(place, self.local_laws(place))
        return Assessment(tuple(v for v in required.conditions if v not in site.conditions),
                          tuple(v for v in required.laws if v not in supported),
                          site.occupants)

    def _replay(self, event):
        match event:
            case ["found", world, dict() as data, founder, reason]:
                self.found(world, Interior(**data), founder=founder, reason=reason)
            case ["revise", world, dict() as data, reason]:
                self.revise(world, Interior(**data), reason=reason)
            case ["record", world, place, change, cause, effects]:
                self.record(world, place, change, cause=cause, effects=effects)
            case ["release", world, support, reason, needs]:
                self.release(world, support=support, reason=reason, dependencies=needs)
            case ["entrust", world, host, support, access, claim, consent, reason, needs]:
                self.entrust(world, host, support=support, access=access, claim=claim,
                             consent=consent, reason=reason, dependencies=needs)
            case [("union" | "divide") as kind, world, other, here, there, reason]:
                self._boundary(kind, world, other, here, there, reason)
            case ["destroy", world, survivors, losses, effects, reason]:
                self.destroy(world, survivors=survivors, losses=losses,
                             effects=effects, reason=reason)
            case ["habitat", place, dict() as data, reason]:
                self.habitat(place, Habitat(**data), reason=reason)
            case _:
                raise ValueError("unknown interior event")
