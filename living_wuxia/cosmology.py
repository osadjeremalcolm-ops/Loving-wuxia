"""Scale I. A private map of established worlds, independent of clock rates.

The Many Shores can grow without a total. The reference figures allocate no
worlds, actors, gates or clocks. Only named places in play need records.
"""

from dataclasses import asdict, dataclass
from fractions import Fraction

from .geography import label
from .identity import _Record
from .routes import PassagePreview


WORLD_CLASSES = ("Fragmented", "Lesser", "Ordinary", "Spirit", "Greater",
                 "Grand", "Sacred", "Immortal", "Primordial", "Transcendent")


@dataclass(frozen=True, slots=True)
class CosmicScale:
    """Representative counts of independent worlds. No enforced capacities."""

    worlds_per_cluster: int = 1_000
    clusters_per_sea: int = 10_000
    seas_per_universe: int = 1_000_000
    universes_per_multiverse: int = 100_000
    local_worlds: int = 3_000

    def __post_init__(self):
        if any(type(n) is not int or n <= 0 for n in asdict(self).values()):
            raise ValueError("use positive whole counts")

    @property
    def worlds_per_sea(self) -> int:
        return self.worlds_per_cluster * self.clusters_per_sea

    @property
    def worlds_per_universe(self) -> int:
        return self.worlds_per_sea * self.seas_per_universe

    @property
    def worlds_per_multiverse(self) -> int:
        return self.worlds_per_universe * self.universes_per_multiverse

    def references(self) -> tuple[tuple[str, int, int, int], ...]:
        """Unit, customary low and high, and the working example for each level."""
        return (
            ("Independent worlds per cluster", 10, 100_000, self.worlds_per_cluster),
            ("Clusters per Star Sea", 1_000, 1_000_000, self.clusters_per_sea),
            ("Star Seas per universe", 100_000, 100_000_000, self.seas_per_universe),
            ("Universes per multiverse", 1_000, 1_000_000_000, self.universes_per_multiverse),
        )


SCALE = CosmicScale()


@dataclass(frozen=True, slots=True)
class Cluster(_Record):
    """Local keys scoped by their enclosing places. These need no public names."""

    multiverse: str
    universe: str
    star_sea: str
    cluster: str


LOCAL_CLUSTER = Cluster("home", "home", "home", "home")


@dataclass(frozen=True, slots=True)
class WorldProfile(_Record):
    """Origin and support are descriptive. List only laws holding at every site."""

    name: str
    origin: str
    support: str
    classification: str = ""
    aliases: tuple[str, ...] = ()
    laws: tuple[str, ...] = ()

    def __post_init__(self):
        _Record.__post_init__(self)
        if self.classification and self.classification not in WORLD_CLASSES:
            raise ValueError("choose a world class or leave the assessment open")


REED_SKY = WorldProfile(
    "Reed Sky", "Ancient world of the Many Shores",
    "The return of a pulse in the deep veins", classification="Grand",
    laws=("Return of a Pulse",),
)


@dataclass(frozen=True, slots=True)
class Placement:
    when: Fraction
    local: Fraction
    world: str
    profile: WorldProfile
    cluster: Cluster | None
    parent: str | None
    reason: str


@dataclass(frozen=True, slots=True)
class ClusterReport:
    """A private snapshot. A charted member is already part of the estimate."""

    when: Fraction
    cluster: Cluster
    estimate: int | None
    independent: tuple[str, ...]
    subsidiary: tuple[str, ...]


class Cosmos:
    """Dated geography for live campaign clocks. The GM settles every change."""

    def __init__(self, session):
        self._session = session
        self._history: dict[str, list[Placement]] = {}

    def reed_sky(self, world: str) -> Placement:
        return self.chart(world, REED_SKY, cluster=LOCAL_CLUSTER,
                          reason="The old Court roads are fragmented. Some still work.")

    def get(self, world: str) -> Placement:
        return self._history[label(world)][-1]

    def history(self, world: str) -> tuple[Placement, ...]:
        return tuple(self._history[label(world)])

    def ancestors(self, world: str) -> tuple[str, ...]:
        """Nearest supporting realm first. A moving world takes its realms along."""
        parent = self.get(world).parent
        result = []
        while parent is not None:
            result.append(parent)
            parent = self.get(parent).parent
        return tuple(result)

    def chart(self, world: str, profile: WorldProfile, *, cluster: Cluster | None = None,
              parent: str | None = None, reason: str) -> Placement:
        """Locate an existing clock. A subsidiary belongs to one mapped parent."""
        return self._put("chart", world, profile, cluster, parent, reason)

    def revise(self, world: str, profile: WorldProfile, *, cluster: Cluster | None = None,
               parent: str | None = None, reason: str) -> Placement:
        """Replace the placement after a change or discovery, keeping the same key."""
        return self._put("revise", world, profile, cluster, parent, reason)

    def _put(self, action, world, profile, cluster, parent, reason):
        c = self._session
        world, reason = label(world), label(reason)
        if (action == "revise") != (world in self._history):
            raise ValueError("chart once, then revise an existing world")
        if not isinstance(profile, WorldProfile):
            raise TypeError("expected a WorldProfile")
        if not c.interiors.active(world):
            raise ValueError("a destroyed world keeps only its history")
        if (cluster is None) == (parent is None):
            raise ValueError("give a cluster or a supporting world")
        if parent is not None:
            parent = label(parent)
            if parent == world or world in self.ancestors(parent):
                raise ValueError("a world cannot support its own ancestor")
            if not self.supported(parent):
                raise ValueError("the supporting world has been lost")
        elif not isinstance(cluster, Cluster):
            raise TypeError("expected a Cluster")
        elif c.interiors.held(world):
            raise ValueError("release the held world before placing it independently")
        entry = Placement(c.now, c.reading(world), world, profile, cluster, parent, reason)
        self._history.setdefault(world, []).append(entry)
        c._journal.append(["cosmos", action, world, asdict(profile),
                           asdict(cluster) if cluster else None, parent, reason])
        c.arts._lost_connections(reason)
        return entry

    def worlds_named(self, name: str) -> tuple[str, ...]:
        """Historical names of lost places remain searchable on the private map."""
        wanted = label(name).casefold()
        return tuple(sorted(k for k, entries in self._history.items()
                            if any(n.casefold() == wanted for n in
                                   (entries[-1].profile.name, *entries[-1].profile.aliases))))

    def supported(self, world: str) -> bool:
        """Loss of an essential parent interrupts crossings until support is resolved."""
        c = self._session
        world = label(world)
        if not c.interiors.active(world) or not c.worldcraft.supported(world):
            return False
        return world not in self._history or all(
            c.interiors.active(k) and c.worldcraft.supported(k) for k in self.ancestors(world))

    def laws(self, world: str) -> tuple[str, ...]:
        """Address, proximity and clock parentage never import laws."""
        return self.get(world).profile.laws if world in self._history else ()

    def members(self, cluster: Cluster) -> tuple[str, ...]:
        """Only currently independent, charted worlds. Aliases add no entries."""
        if not isinstance(cluster, Cluster):
            raise TypeError("expected a Cluster")
        interiors = self._session.interiors
        return tuple(sorted(k for k, entries in self._history.items()
                            if entries[-1].cluster == cluster and interiors.active(k)
                            and not interiors.held(k)))

    def report(self, cluster: Cluster = LOCAL_CLUSTER) -> ClusterReport:
        """Count established addresses without assuming an unknown cluster is typical."""
        members = self.members(cluster)
        roots = set(members)
        subsidiary = tuple(sorted(k for k in self._history
                                  if (parents := self.ancestors(k)) and parents[-1] in roots
                                  and self.supported(k)))
        estimate = SCALE.local_worlds if cluster == LOCAL_CLUSTER else None
        return ClusterReport(self._session.now, cluster, estimate, members, subsidiary)

    def shared(self, left: str, right: str) -> str:
        """Smallest common independent world or larger scope, even across a lost road."""
        a, b = (self.get((self.ancestors(k) or (k,))[-1]) for k in (left, right))
        if a.world == b.world:
            return "World"
        for field, scope in (("multiverse", "Many Shores"), ("universe", "Multiverse"),
                             ("star_sea", "Universe"), ("cluster", "Star Sea")):
            if getattr(a.cluster, field) != getattr(b.cluster, field):
                return scope
        return "World cluster"

    def skips_layer(self, origin: str, destination: str) -> bool | None:
        """Use the legacy clock tree only where spatial addresses are incomplete."""
        if origin not in self._history or destination not in self._history:
            return None
        return (destination in self.ancestors(origin)[1:] or
                origin in self.ancestors(destination)[1:])

    def crossings(self, origin: str, destination: str, *, mode: str, units: int = 1,
                  unit=None, at=None) -> tuple[tuple[str, PassagePreview], ...]:
        """Directed gate opportunities, including waits, without travel or disclosure."""
        start, end = self.get(origin).world, self.get(destination).world
        gates = self._session.gates
        trips = []
        for key in gates.between(start, end):
            trip = gates.preview(key, mode, units, unit=unit, at=at)
            if trip is not None:
                trips.append((key, trip))
        return tuple(sorted(trips, key=lambda pair: (pair[1].arrival, pair[1].entry, pair[0])))

    def _replay(self, event):
        match event:
            case [("chart" | "revise") as op, world, dict() as profile, address, parent, why]:
                cluster = None if address is None else Cluster(**address)
                self._put(op, world, WorldProfile(**profile), cluster, parent, why)
            case _:
                raise ValueError("unknown cosmology event")
