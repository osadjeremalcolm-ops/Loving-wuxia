"""Consequential higher-realm workings, anchored in the actual Atlas and Many Shores."""

from dataclasses import asdict, dataclass
from fractions import Fraction
from types import MappingProxyType

from .channels import _number
from .cosmology import Cluster, WorldProfile
from .geography import label
from .routes import minutes
from .training import _distinct

# Minimum attainment, widest permitted crossing. Any higher practitioner can
# use a lower operation. Scope never grants an address or a law by itself.
_SCOPE = ("World", "World cluster", "Star Sea", "Universe", "Multiverse", "Many Shores")
WORKINGS = MappingProxyType({
    "thread": (21, 1), "weave": (22, 1), "current": (23, 2), "axis": (24, 3),
    "exception": (25, 3), "translate": (26, 4), "cycle": (27, 4), "relay": (28, 5),
    "seed": (29, 5), "birth": (30, 5),
})


@dataclass(frozen=True, slots=True)
class Bond:
    operation: str
    body: str
    owner: str
    sources: tuple[str, ...]
    destination: str
    law: str
    result: str
    until: Fraction
    evidence: str


class Heavens:
    def __init__(self, session):
        self._session = session
        self._bonds: dict[str, Bond] = {}
        self._ends: dict[str, tuple[Fraction, str]] = {}
        self._used: set[str] = set()
        self._targets: dict[str, list[str]] = {}

    def get(self, key: str) -> Bond:
        """Original evidence, anchors and expiry, including ended projections."""
        return self._bonds[label(key)]

    def _record(self, first, key, *event):
        self._used.add(key)
        self._session._journal[first:] = [["heavens", event[0], key, *event[1:]]]

    def _world(self, place):
        c = self._session
        world = c.atlas.place(place).world
        c.cosmos.get(world)
        if not c.cosmos.supported(world):
            raise ValueError("the world has lost support")
        return world

    def _authority(self, body, operation, *, opening):
        c = self._session
        owner = c.people.owner(body)
        if c.progression.get(owner).rank < WORKINGS[operation][0]:
            raise ValueError("the operation exceeds current attainment")
        uses = (operation, "anchor", "authority") + (("invoke",) if opening else ())
        c.endurance.require(body, *uses)
        if c.progression.sealed(owner, *uses):
            raise ValueError("the required function is sealed")
        return owner

    def price(self, body, operation, *, duration=None, anchors=()):
        """Quote the minimum in refined qi. A quote never reserves or spends it."""
        c = self._session
        body, operation = label(body), label(operation)
        if operation not in WORKINGS or operation == "current" or not c.energy.tracked(body):
            raise ValueError("quote a projection or creation for an assessed body")
        self._authority(body, operation, opening=True)
        rank = WORKINGS[operation][0]
        anchors = _distinct(anchors)
        if operation in ("seed", "birth"):
            if duration is not None or anchors:
                raise ValueError("set duration and anchors on projections only")
            return c.energy.cost(body, "creation", rank=rank)
        if (operation in ("weave", "axis")) != bool(anchors) or c.atlas.position(body) in anchors:
            raise ValueError("weave and axis require distinct additional source sites")
        seconds = 60 * minutes(duration, "destination duration", positive=True)
        # Prepay in destination seconds. Extra sites each tie up a quarter
        # more of the pattern, even if a redundant branch later goes dark.
        opening = c.energy.cost(body, "projection", rank=rank)
        upkeep = seconds * c.energy.cost(body, "upkeep", rank=rank)
        return (opening + upkeep) * Fraction(4 + len(anchors), 4)

    def _prepare(self, key, body, operation, qi, evidence, *, duration=None, anchors=()):
        c = self._session
        key, body, evidence = map(label, (key, body, evidence))
        if key in self._used or operation not in WORKINGS:
            raise ValueError("choose a new key and a supported working")
        owner = self._authority(body, operation, opening=True)
        home = c.atlas.position(body)
        self._world(home)
        if qi is not None:
            qi = minutes(qi, "release", positive=True)
        if operation != "current" and c.energy.tracked(body):
            minimum = self.price(body, operation, duration=duration, anchors=anchors)
            if qi is None:
                qi = minimum
            elif qi < minimum:
                raise ValueError("the offering falls below the cost of this working")
        if qi is None:
            raise ValueError("supply a positive release in the body's measured units")
        c.reserves.check(body, {"qi": qi})
        return key, body, owner, home, qi, evidence

    def _connected(self, op, origin, destination):
        a, b = self._world(origin), self._world(destination)
        if _SCOPE.index(self._session.cosmos.shared(a, b)) > WORKINGS[op][1]:
            raise ValueError("the addressed places are beyond this working's scope")

    def _local(self, site):
        # Foreign grants cannot bootstrap each other. An exception also stops
        # the suspended law from being exported through a second projection.
        local = self._session.interiors.local_laws(site)
        return local.difference(self._bonds[k].law for k in self._targets.get(site, ())
                                if self._bonds[k].operation == "exception" and self.active(k))

    def suspended(self, site, law):
        """Check exceptions without following other grants back through their sources."""
        return any(self._bonds[k].operation == "exception" and self._bonds[k].law == law
                   and self.active(k) for k in self._targets.get(site, ()))

    def project(self, key, body, operation, destination, law, *, qi=None, duration, evidence,
                anchors=(), result=""):
        """Project a local law for duration in destination minutes. No ambient propagation."""
        c = self._session
        operation = label(operation)
        if operation in ("current", "seed", "birth"):
            raise ValueError("use the current or creation operation")
        destination, law = label(destination), label(law)
        duration = minutes(duration, "destination duration", positive=True)
        anchors = _distinct(anchors)
        key, body, owner, home, qi, evidence = self._prepare(
            key, body, operation, qi, evidence, duration=duration, anchors=anchors)
        sources = _distinct((home, *anchors))
        if destination in sources:
            raise ValueError("an external projection needs a separate destination")
        if (operation in ("weave", "axis")) != (len(sources) >= 2):
            raise ValueError("weave and axis require two or more distinct source sites")
        if operation == "translate":
            result = label(result)
            if result == law:
                raise ValueError("identify the law's new expression")
        elif result != "":
            raise ValueError("only translation changes the law's name")
        if operation == "exception" and law not in self._local(destination):
            raise ValueError("identify an existing law at the destination")
        for src in sources:
            self._connected(operation, src, destination)
            if operation != "exception" and law not in self._local(src):
                raise ValueError("an anchor lacks the stated law")
        until = c.reading(self._world(destination)) + duration
        first = len(c._journal)
        c.reserves.spend(body, {"qi": qi}, reason=evidence)
        self._bonds[key] = Bond(operation, body, owner, sources, destination, law,
                                result or law, until, evidence)
        self._targets.setdefault(destination, []).append(key)
        self._record(first, key, "project", body, operation, destination, law, qi, duration,
                     evidence, sources[1:], result)
        return self._bonds[key]

    def active(self, key):
        key = label(key)
        c, row = self._session, self.get(key)
        if key in self._ends:
            return False
        try:
            if c.reading(self._world(row.destination)) >= row.until:
                return False
            # A paid cycle preserves one pattern through the loss of its source.
            if row.operation == "cycle":
                return True
            if (self._authority(row.body, row.operation, opening=False) != row.owner
                    or not c.dao_world._uphold(key)):
                return False
        except (KeyError, ValueError):
            return False
        live = []
        for site in row.sources:
            try:
                self._connected(row.operation, site, row.destination)
                live.append(row.operation == "exception" or row.law in self._local(site))
            except (KeyError, ValueError):
                live.append(False)
        return any(live) if row.operation == "weave" else all(live)

    def apply(self, site, local):
        """Combine live grants and the exceptions that take precedence over them."""
        grants, exceptions = set(), set()
        for key in self._targets.get(site, ()):
            if self.active(key):
                row = self._bonds[key]
                (exceptions if row.operation == "exception" else grants).add(row.result)
        return (local | grants) - exceptions

    def reinforcement(self, site, laws):
        """Count extra cooperating anchors on the strongest applicable axis."""
        site, laws = label(site), _distinct(laws)
        if not self._targets.get(site):
            return 0
        allowed = self.apply(site, frozenset(laws)).intersection(laws)
        return max((min(3, len(self._bonds[k].sources) - 1)
                    for k in self._targets[site] if self._bonds[k].operation == "axis"
                    and self._bonds[k].result in allowed and self.active(k)), default=0)

    def end(self, key, *, reason):
        key, reason = label(key), label(reason)
        if key not in self._bonds or key in self._ends:
            raise ValueError("unknown or already severed projection")
        self._ends[key] = (self._session.now, reason)
        self._session._journal.append(["heavens", "end", key, reason])

    def current(self, key, body, recipient, *, qi, evidence):
        """Move a real quantity of qi across a Star Sea. No duplicate reserve or overflow."""
        c = self._session
        key, body, owner, home, qi, evidence = self._prepare(key, body, "current", qi, evidence)
        recipient = label(recipient)
        other = c.atlas.position(recipient)
        self._connected("current", home, other)
        c.endurance.require(recipient, "receive")
        pool = c.reserves.get(recipient, "qi")
        if pool.innate or c.people.owner(recipient) == owner or pool.capacity - pool.amount < qi:
            raise ValueError("the other practitioner needs space in a replenishable reserve")
        first = len(c._journal)
        c.reserves.spend(body, {"qi": qi}, reason=evidence)
        c.reserves.recover(recipient, "qi", qi, reason=evidence)
        self._record(first, key, "current", body, recipient, qi, evidence)

    def create(self, key, body, world, profile, *, qi=None, evidence, rate=1, cluster=None):
        """Nurseries have a supporting parent. A new independent root needs its own address."""
        c = self._session
        op = "seed" if cluster is None else "birth"
        key, body, _, home, qi, evidence = self._prepare(key, body, op, qi, evidence)
        world = label(world)
        if type(profile) is not WorldProfile or world in c._clocks:
            raise ValueError("name a new world and its means of continued existence")
        if cluster is not None and type(cluster) is not Cluster:
            raise ValueError("an independent root needs a charted address")
        rate = minutes(rate, "clock rate", positive=True)
        first = len(c._journal)
        parent = self._world(home) if cluster is None else None
        # A fresh clock has no earlier placement, children or custodian. The
        # parent is already mapped and supported, or the address is a Cluster.
        # Validate the inputs above and debit the prechecked cost after placement.
        c.add_world(world, rate, parent=parent)
        row = c.cosmos.chart(world, profile, cluster=cluster, parent=parent, reason=evidence)
        c.reserves.spend(body, {"qi": qi}, reason=evidence)
        self._record(first, key, "create", body, world, asdict(profile), qi, evidence, rate,
                     None if cluster is None else asdict(cluster))
        return row

    def _replay(self, event):
        match event:
            case ["project", key, body, operation, destination, law, qi, duration, evidence,
                  list() as anchors, result]:
                self.project(key, body, operation, destination, law, qi=_number(qi),
                             duration=_number(duration), evidence=evidence, anchors=anchors,
                             result=result)
            case ["end", key, why]:
                self.end(key, reason=why)
            case ["current", key, body, recipient, qi, why]:
                self.current(key, body, recipient, qi=_number(qi), evidence=why)
            case ["create", key, body, world, dict() as profile, qi, why, rate, cluster]:
                self.create(key, body, world, WorldProfile(**profile), qi=_number(qi), evidence=why,
                            rate=_number(rate), cluster=None if cluster is None else Cluster(**cluster))
            case _:
                raise ValueError("unknown higher working")
