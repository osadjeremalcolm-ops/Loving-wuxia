"""Local freight escorts. A handover records evidence, never a verdict or payout."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import asdict, dataclass, replace
from fractions import Fraction
from typing import TYPE_CHECKING

from .geography import Journey, Leg, Number, _labels, label
from .routes import minutes

if TYPE_CHECKING:
    from .chronicle import Chronicle


def _distinct(values):
    result = _labels(values)
    if not result or len(result) != len(set(result)):
        raise ValueError("expected one or more distinct names")
    return result


@dataclass(frozen=True, slots=True)
class Escort:
    """Agreed terms. The deadline is exclusive, in destination local minutes."""

    client: str
    origin: str
    destination: str
    deadline: Number
    crew: tuple[str, ...]
    routes: tuple[str, ...]
    authority: tuple[str, ...] = ()
    declared: tuple[str, ...] = ()
    tags: tuple[str, ...] = ()
    wishes: str = ""
    provisions: str = ""
    delays: str = ""
    losses: str = ""
    payment: str = ""
    proof: str = ""

    def __post_init__(self):
        for name in ("client", "origin", "destination"):
            object.__setattr__(self, name, label(getattr(self, name)))
        for name in ("crew", "routes"):
            object.__setattr__(self, name, _distinct(getattr(self, name)))
        for name in ("authority", "declared", "tags"):
            object.__setattr__(self, name, _labels(getattr(self, name)))
        for name in ("wishes", "provisions", "delays", "losses", "payment", "proof"):
            if not isinstance(getattr(self, name), str):
                raise TypeError("contract terms must be text")
        object.__setattr__(self, "deadline", minutes(self.deadline, "deadline"))


@dataclass(frozen=True, slots=True)
class Receipt:
    when: Fraction
    local_time: Fraction
    on_time: bool
    carrier: str
    conditions: tuple[tuple[str, str], ...]
    evidence: str


@dataclass(frozen=True, slots=True)
class Cargo:
    place: str
    condition: str
    source: str
    receipt: Receipt | None = None


class Escorts:
    """One item per load unit. Each leg carries exactly the named items."""

    def __init__(self, session: Chronicle):
        self._session = session
        self._terms: dict[str, Escort] = {}
        self._risks: dict[str, tuple[str, ...]] = {}
        self._cargo: dict[str, dict[str, Cargo]] = {}

    def _log(self, *event):
        self._session._journal.append(["escort", *event])

    def contract(self, key: str) -> Escort:
        return self._terms[label(key)]

    def risks(self, key: str) -> tuple[str, ...]:
        """GM information. Use Chronicle.tell for an actual briefing."""
        return self._risks[label(key)]

    def cargo(self, key: str, item: str) -> Cargo:
        return self._cargo[label(key)][label(item)]

    def outstanding(self, key: str) -> tuple[str, ...]:
        return tuple(k for k, v in self._cargo[label(key)].items() if v.receipt is None)

    def _check_routes(self, terms):
        atlas = self._session.atlas
        world = atlas.place(terms.destination).world
        if (atlas.place(terms.origin).world != world or
                any(atlas.place(atlas.route(k).origin).world != world for k in terms.routes)):
            raise ValueError("each local escort uses one world")

    def open(self, key: str, contract: Escort, goods: Mapping[str, str], *,
             private=()) -> None:
        """Register accepted terms and each item's initial condition."""
        key, private = label(key), _labels(private)
        if key in self._terms:
            raise ValueError("contract already registered")
        if not isinstance(contract, Escort) or not isinstance(goods, Mapping):
            raise TypeError("expected an Escort and a manifest")
        self._check_routes(contract)
        for person in (contract.client, *contract.crew, *contract.authority):
            self._session.people.person(person)
        conditions = {label(k): label(v) for k, v in goods.items()}
        if not conditions or len(conditions) != len(goods):
            raise ValueError("expected distinct named goods")
        self._cargo[key] = {k: Cargo(contract.origin, v, "Manifest")
                            for k, v in conditions.items()}
        self._terms[key], self._risks[key] = contract, private
        self._log("open", key, asdict(contract), conditions, private)

    def reroute(self, key: str, by: str, routes, *, reason: str) -> None:
        """Change standing orders after the GM establishes the decision reached the crew."""
        key, by, reason = map(label, (key, by, reason))
        terms = self.contract(key)
        if by not in terms.authority:
            raise ValueError("this person cannot change the agreed course")
        self._session.people._active(by)
        revised = replace(terms, routes=routes)
        self._check_routes(revised)
        self._terms[key] = revised
        self._log("reroute", key, by, revised.routes, reason)

    def _pending(self, key, item):
        cargo = self.cargo(key, item)
        if cargo.receipt is not None:
            raise ValueError("already handed over")
        return cargo

    def inspect(self, key: str, item: str, *, condition: str, source: str) -> None:
        """Record an observed change, including repairs, without spreading the news."""
        key, item, condition, source = map(label, (key, item, condition, source))
        cargo = self._pending(key, item)
        self._cargo[key][item] = replace(cargo, condition=condition, source=source)
        self._log("inspect", key, item, condition, source)

    def _load(self, key, carrier, goods, origin):
        terms = self.contract(key)
        people = self._session.people
        if people.owner(carrier) not in terms.crew:
            raise ValueError("carrier is outside the crew")
        people._check_travel(carrier)
        for item in goods:
            if self._pending(key, item).place != origin:
                raise ValueError("cargo is elsewhere")
        return terms

    def plan(self, key: str, carrier: str, goods, *, modes=("walk",), tags=(),
             speeds=None, limits=None, observer=None) -> Journey | None:
        """Preview agreed roads. An observer uses their route reports, not live conditions."""
        key, carrier, goods = label(key), label(carrier), _distinct(goods)
        atlas = self._session.atlas
        origin = atlas.position(carrier)
        terms = self._load(key, carrier, goods, origin)
        return atlas.plan(origin, terms.destination, modes=modes,
                          tags=terms.tags + _labels(tags), speeds=speeds, limits=limits,
                          allowed_routes=terms.routes, actor=carrier, load=len(goods),
                          observer=observer)

    def travel(self, key: str, carrier: str, goods, leg: Leg, *,
               tags=(), speeds=None, limits=None) -> None:
        """Commit one uninterrupted leg. Unlisted items stay at their previous sites."""
        key, carrier, goods = label(key), label(carrier), _distinct(goods)
        if not isinstance(leg, Leg):
            raise TypeError("expected one travel leg")
        terms = self._load(key, carrier, goods, leg.origin)
        if leg.route not in terms.routes:
            raise ValueError("route not agreed")
        self._session.atlas.travel(carrier, leg, tags=terms.tags + _labels(tags),
                                   speeds=speeds, limits=limits, load=len(goods))
        self._arrive(key, carrier, goods, leg.route)

    def _arrive(self, key, carrier, goods, route):
        # Atlas has already journalled the wait, movement and any spent endurance.
        key, carrier, route = map(label, (key, carrier, route))
        goods = _distinct(goods)
        atlas = self._session.atlas
        road = atlas.route(route)
        terms = self._load(key, carrier, goods, road.origin)
        if (route not in terms.routes or atlas.position(carrier) != road.destination
                or (road.capacity is not None and len(goods) > road.capacity)
                or set(terms.tags).intersection(road.excludes)):
            raise ValueError("cargo does not match this crossing")
        for item in goods:
            self._cargo[key][item] = replace(self.cargo(key, item), place=road.destination)
        self._log("arrive", key, carrier, goods, route)

    def deliver(self, key: str, carrier: str, goods, *, evidence: str) -> Receipt:
        """Record the actual handover even if late, partial or disputed."""
        key, carrier, evidence = map(label, (key, carrier, evidence))
        goods = _distinct(goods)
        atlas = self._session.atlas
        place = atlas.position(carrier)
        terms = self._load(key, carrier, goods, place)
        if not atlas.contains(terms.destination, place):
            raise ValueError("delivery is elsewhere")
        now = self._session.reading(atlas.place(place).world)
        receipt = Receipt(self._session.now, now, now < terms.deadline, carrier,
                          tuple((k, self.cargo(key, k).condition) for k in goods), evidence)
        for item in goods:
            self._cargo[key][item] = replace(self.cargo(key, item), receipt=receipt)
        self._log("deliver", key, carrier, goods, evidence)
        return receipt

    def _replay(self, event):
        match event:
            case ["open", key, dict() as terms, dict() as goods, private]:
                fields = terms.copy()
                if not isinstance(fields["deadline"], str):
                    raise ValueError("expected exact local deadline")
                fields["deadline"] = Fraction(fields["deadline"])
                self.open(key, Escort(**fields), goods, private=private)
            case ["reroute", key, by, routes, reason]:
                self.reroute(key, by, routes, reason=reason)
            case ["inspect", key, item, condition, source]:
                self.inspect(key, item, condition=condition, source=source)
            case ["arrive", key, carrier, goods, route]:
                # An arrival is the second half of the carrier's Atlas.travel.
                # Already standing at the quay cannot fetch another load.
                end = self._session.atlas.route(route).destination
                move = ["atlas", "locate", carrier, end, f"Travelled by {route}"]
                if self._session._journal[-1:] != [move]:
                    raise ValueError("missing the carrier's crossing")
                self._arrive(key, carrier, goods, route)
            case ["deliver", key, carrier, goods, evidence]:
                self.deliver(key, carrier, goods, evidence=evidence)
            case _:
                raise ValueError("unknown escort event")
