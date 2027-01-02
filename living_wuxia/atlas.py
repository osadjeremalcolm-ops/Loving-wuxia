"""Chronicle-owned maps, reports and changes. Authoritative data is GM-only."""

from __future__ import annotations

from bisect import bisect_right
from collections.abc import Mapping
from copy import copy
from dataclasses import asdict, dataclass, replace
from fractions import Fraction
from typing import TYPE_CHECKING

from .geography import (
    Claim, Conditions, Environment, Journey, Leg, Number, Place, Route, earliest, label,
    mode_values, _labels,
)
from .routes import minutes
from .veins import Vein, VeinFlow

if TYPE_CHECKING:
    from .chronicle import Chronicle


@dataclass(frozen=True, slots=True)
class Report:
    received: Fraction
    source: str
    route: Route
    conditions: Conditions
    survey: int  # Private journal index of the original observation.


def _route(data: dict) -> Route:
    fields = dict(data)
    for name in ("duration", "distance", "period", "capacity"):
        if fields[name] is not None:
            fields[name] = _number(fields[name])
    if not isinstance(fields["departures"], list):
        raise ValueError("departure times must be a list")
    fields["departures"] = tuple(_number(v) for v in fields["departures"])
    return Route(**fields)


def _number(value: str) -> Fraction:
    if not isinstance(value, str):
        raise ValueError("expected exact rational text")
    return Fraction(value)


def _rates(values: Mapping) -> dict[str, Fraction]:
    if not isinstance(values, Mapping):
        raise TypeError("expected a mapping of branch rates")
    return {name: _number(rate) for name, rate in values.items()}


class Atlas:
    """One map per chronicle, with separate IDs for each type of record."""

    def __init__(self, session: Chronicle):
        self._session = session
        self._places: dict[str, Place] = {}
        self._parents: dict[str, list[tuple[Fraction, str | None]]] = {}
        self._routes: dict[str, Route] = {}
        self._route_since: dict[str, Fraction] = {}
        self._sailings: dict[tuple[str, Fraction], Fraction] = {}
        self._base: dict[str, Conditions] = {}
        self._effects: dict[str, Environment] = {}
        self._claims: dict[str, Claim] = {}
        self._reports: dict[tuple[str, str], list[Report]] = {}
        self._budgets: dict[str, dict[str, Fraction]] = {}
        self._budget_since: dict[tuple[str, str], Fraction] = {}
        self._positions: dict[str, str] = {}
        self._arrivals: dict[str, Fraction] = {}
        self._origins: dict[str, str | None] = {}
        self._veins: dict[str, Vein] = {}
        self._sites: dict[str, str] = {}
        self._demands: dict[str, dict] = {}
        self._delivered: dict[str, dict] = {}
        # One snapshot per physical or draw change, never per elapsed minute.
        self._flow_changes = {}
        self._enacted_draws = set()

    def _log(self, *event):
        self._session._journal.append(["atlas", *event])

    @staticmethod
    def _key(key, table, record, expected):
        key = label(key)
        if key in table:
            raise ValueError(f"already registered: {key}")
        if not isinstance(record, expected):
            raise TypeError(f"expected {expected.__name__}")
        return key

    def add_place(self, key: str, place: Place) -> None:
        key = self._key(key, self._places, place, Place)
        local = self._session.reading(place.world)
        if place.parent and self.place(place.parent).world != place.world:
            raise ValueError("parent must share the same world")
        self._places[key] = place
        self._parents[key] = [(local, place.parent)]
        self._log("place", key, asdict(place))

    def place(self, key: str) -> Place:
        return self._places[key]

    def contains(self, area: str, site: str) -> bool:
        """Include the named area itself and all its nested districts."""
        self.place(area)
        while site is not None:
            if site == area:
                return True
            site = self.place(site).parent
        return False

    def areas_at(self, site: str, at: Number) -> tuple[str, ...]:
        """The site and its successive enclosing areas at an observed local minute.

        Existing place and revision events supply the dates on replay. At a
        shared instant use the last recorded boundary, even for an ancestor.
        """
        at = minutes(at)
        if at > self._session.reading(self.place(site).world):
            raise ValueError("choose a date already reached on the site's clock")
        result = []
        while site is not None:
            result.append(site)
            for since, parent in reversed(self._parents[site]):
                if since <= at:
                    site = parent
                    break
            else:
                raise ValueError("the date precedes the first recorded location")
        return tuple(result)

    def revise_place(self, key: str, place: Place, *, reason: str) -> None:
        """Preserve identity and connected records when a settlement changes."""
        reason = label(reason)
        if not isinstance(place, Place):
            raise TypeError("expected a Place")
        if place.world != self.place(key).world:
            raise ValueError("cannot relocate a place across worlds")
        ancestor = place.parent
        while ancestor is not None:
            if ancestor == key:
                raise ValueError("a place cannot contain itself")
            parent = self.place(ancestor)
            if parent.world != place.world:
                raise ValueError("parent must share the same world")
            ancestor = parent.parent
        self._session.regions._check_parent(key, place.parent)
        self._session.terrain._remeasure(key, place.elevation)
        if place.parent != self.place(key).parent:
            self._parents[key].append((self._session.reading(place.world), place.parent))
        self._places[key] = place
        self._log("revise-place", key, asdict(place), reason)

    def places_named(self, world: str, name: str) -> tuple[str, ...]:
        wanted = label(name).casefold()
        return tuple(k for k, p in self._places.items()
                     if p.world == world and any(x.casefold() == wanted
                                                for x in (p.name, *p.aliases)))

    def _world(self, route: Route) -> str:
        world = self.place(route.origin).world
        if self.place(route.destination).world != world:
            raise ValueError("use a Passage between worlds")
        return world

    def add_route(self, key: str, route: Route) -> None:
        key = self._insert_route(key, route)
        self._log("route", key, asdict(route))

    def _insert_route(self, key, route):
        """Shared validation for ordinary routes and terrain-owned events."""
        key = self._key(key, self._routes, route, Route)
        self._world(route)
        self._routes[key] = route
        self._route_since[key] = self._session.now
        return key

    def route(self, key: str) -> Route:
        return self._routes[key]

    def add_course(self, key: str, origin: str, destination: str, *, mode: str,
                   reason: str, **options) -> Route:
        """A directed great-circle course. Establish actual access separately."""
        reason = label(reason)
        survey = self._session.surface
        distance = survey.course_distance(origin, destination)
        if "duration" in options or "distance" in options:
            raise ValueError("use add_route for an authored distance or duration")
        route = Route(origin, destination, mode=mode, distance=distance, **options)
        self.add_route(key, route)
        survey.follow(key, reason=reason)
        return route

    def _resurvey(self, lengths):
        """Commit length changes together after validating all the new legs."""
        updates = {key: replace(self.route(key), distance=distance)
                   for key, distance in lengths.items()}
        self._routes.update(updates)
        self._route_since.update(dict.fromkeys(updates, self._session.now))

    def revise_route(self, key: str, route: Route, *, reason: str) -> None:
        """Retain the identity of a changed road. Add a new key for a new road."""
        reason = label(reason)
        if not isinstance(route, Route):
            raise TypeError("expected a Route")
        if self._world(route) != self._world(self.route(key)):
            raise ValueError("cannot relocate a route across worlds")
        self._session.surface._detach(key)
        self._session.terrain._detach(key)
        self._routes[key] = route
        self._route_since[key] = self._session.now
        self._log("revise", key, asdict(route), reason)

    def set_route_conditions(self, key: str, *, closed=False, delay=0, reason: str):
        """Set direct restrictions. Other active influences still apply."""
        self.route(key)
        reason = label(reason)
        state = Conditions(closed, delay)
        if self._base.get(key, Conditions()) != state:
            self._route_since[key] = self._session.now
        self._base[key] = state
        self._log("conditions", key, state.closed, str(state.delay), reason)

    def conditions(self, key: str) -> Conditions:
        self.route(key)
        base = self._base.get(key, Conditions())
        closed, delay = base.closed, base.delay
        closed |= self._session.terrain._out_of_reach(key)
        closed |= self._session.civilisations.closed(key)
        closed |= not self._session.architecture.open("road", key)
        for effect in self._effects.values():
            if key in effect.routes:
                closed |= effect.closed
                delay += effect.delay
        return Conditions(closed, delay)

    def set_environment(self, key: str, effect: Environment | None, *, reason: str):
        """Retain wet ground separately from the rain, or a broken relay from a flood."""
        key, reason = label(key), label(reason)
        previous = self._effects.get(key)
        if effect is None:
            del self._effects[key]
        else:
            if not isinstance(effect, Environment):
                raise TypeError("expected an Environment")
            world = self.place(effect.place).world
            for route in effect.routes:
                if self._world(self.route(route)) != world:
                    raise ValueError("effect reaches another world")
            self._effects[key] = effect
        if previous != effect:
            for item in (previous, effect):
                if item and (item.closed or item.delay):
                    self._route_since.update(dict.fromkeys(item.routes, self._session.now))
        self._log("environment", key, asdict(effect) if effect else None, reason)

    def environments(self, place: str) -> dict[str, Environment]:
        self.place(place)
        return {k: x for k, x in self._effects.items() if x.place == place}

    def preview_without(self, effect: str, origin: str, destination: str, **options):
        """GM forecast with one obstacle lifted. Travel still checks the live map."""
        forecast = copy(self)
        forecast._effects = self._effects.copy()
        del forecast._effects[label(effect)]
        if options.get("observer") is not None:
            raise ValueError("a forecast cannot rewrite a traveller's reports")
        return forecast.plan(origin, destination, **options)

    def set_claim(self, key: str, claim: Claim | None, *, reason: str):
        key, reason = label(key), label(reason)
        if claim is None:
            del self._claims[key]
        else:
            if not isinstance(claim, Claim):
                raise TypeError("expected a Claim")
            self.place(claim.place)
            self._claims[key] = claim
        self._log("claim", key, asdict(claim) if claim else None, reason)

    def claims(self, place: str, layer: str | None = None) -> dict[str, Claim]:
        self.place(place)
        return {k: x for k, x in self._claims.items()
                if x.place == place and (layer is None or layer == x.layer)}

    def report(self, observer: str, key: str, source: str, *,
               route: Route | None = None, conditions: Conditions | None = None):
        """Snapshot a witnessed route, or supply both parts of a fallible report."""
        observer, key, source = map(label, (observer, key, source))
        if route is None and conditions is None:
            route, conditions = self.route(key), self.conditions(key)
        if not isinstance(route, Route) or not isinstance(conditions, Conditions):
            raise TypeError("supply the reported route and its reported conditions together")
        self._world(route)
        report = Report(self._session.now, source, route, conditions, len(self._session._journal))
        self._reports.setdefault((observer, key), []).append(report)
        self._log("report", observer, key, source, asdict(route),
                  conditions.closed, str(conditions.delay))

    def reports(self, observer: str, key: str) -> tuple[Report, ...]:
        return tuple(self._reports.get((observer, key), ()))

    def _inherit_reports(self, original: str | None, new: str) -> None:
        if any(who == new for who, _ in self._reports):
            raise ValueError("new observer already has route reports")
        if original is None:
            return
        self._reports.update({(new, key): history.copy()
                              for (who, key), history in self._reports.items()
                              if who == original})

    def copy_report(self, observer: str, key: str, source: str, *,
                    from_observer: str, index: int = -1) -> None:
        """Copy an existing account without inspecting the actual route."""
        observer, key, source, owner = map(label, (observer, key, source, from_observer))
        history = self.reports(owner, key)
        if type(index) is not int or not -len(history) <= index < len(history):
            raise ValueError("missing report to copy")
        previous = history[index]
        self._interpret(observer, key, source, previous, previous.conditions)
        self._log("copy", observer, key, source, owner, index)

    def _interpret(self, observer, key, source, previous, conditions):
        """Keep the survey origin even when a reader takes a symbol differently."""
        report = Report(self._session.now, source, previous.route, conditions, previous.survey)
        self._reports.setdefault((observer, key), []).append(report)
        return report

    def plan(self, origin: str, destination: str, *, modes=("walk",), tags=(),
             speeds=None, limits=None, allowed_routes=None, observer=None,
             load=1, actor=None) -> Journey | None:
        """Preview a local trip. An observer uses only the last report for each key."""
        if observer is None:
            edges = [(k, r, self.conditions(k)) for k, r in self._routes.items()]
        else:
            observer = label(observer)
            edges = [(k, history[-1].route, history[-1].conditions)
                     for (who, k), history in self._reports.items() if who == observer]
            known = {p for _, r, _ in edges for p in (r.origin, r.destination)}
            if origin not in known or destination not in known:
                return None
        world = self.place(origin).world
        if self.place(destination).world != world:
            raise ValueError("plan each side of a Passage separately")
        if actor is not None:
            actor = label(actor)
            tags = _labels(tags) + self._session.people._travel_tags(actor)
            stored = self.budgets(actor)
            for mode, cap in mode_values(limits).items():
                stored[mode] = min(stored.get(mode, cap), cap)
            limits = stored
        trip = earliest(world, origin, destination, self._session.reading(world), edges,
                        modes=modes, tags=tags, speeds=speeds, limits=limits,
                        allowed_routes=allowed_routes, load=load)
        if trip is not None and actor is not None:
            return replace(trip, actor=actor)
        return trip

    def _retire_body(self, actor: str) -> None:
        """Part of the loss event. Historical locations stay in the journal."""
        self._positions.pop(actor)
        self._arrivals.pop(actor)
        self._origins.pop(actor, None)
        self._budgets.pop(actor, None)

    def locate(self, actor: str, place: str, *, reason: str) -> None:
        actor, reason = label(actor), label(reason)
        self._locate(actor, place)
        self._log("locate", actor, place, reason)

    def _locate(self, actor: str, place: str) -> None:
        """Update the position within a location or passage event."""
        self._session.people._check_body(actor)
        if not self._session.interiors.active(self.place(place).world):
            raise ValueError("cannot place a body in a destroyed world")
        self._origins[actor] = self._positions.get(actor)
        if self._origins[actor] != place:
            self._arrivals[actor] = self._session.now
        self._positions[actor] = place

    def arrived(self, actor: str) -> Fraction:
        """Reference time of arrival at the current place, including a GM relocation."""
        return self._arrivals[actor]

    def previous_position(self, actor: str) -> str | None:
        """The actual starting point of the last movement, including a GM relocation."""
        return self._origins[actor]

    def position(self, actor: str) -> str:
        return self._positions[actor]

    def set_budget(self, actor: str, mode: str, remaining: Number, *, reason: str):
        """Set demonstrated minutes of sustained travel. Rest is a GM ruling."""
        actor, mode, reason = label(actor), label(mode), label(reason)
        self._session.people._check_body(actor)
        value = minutes(remaining, "remaining")
        self._budgets.setdefault(actor, {})[mode] = value
        self._budget_since[actor, mode] = self._session.now
        self._log("budget", actor, mode, str(value), reason)

    def budgets(self, actor: str) -> dict[str, Fraction]:
        return self._budgets.get(label(actor), {}).copy()

    def _spend_budget(self, actor: str, mode: str, duration: Number) -> None:
        """An expedition owns the journal event after validating the whole group."""
        actor, mode, duration = label(actor), label(mode), minutes(duration)
        remaining = self.budgets(actor).get(mode)
        if remaining is not None:
            if duration > remaining:
                raise ValueError("insufficient travel budget")
            self._budgets[actor][mode] = remaining - duration
            self._budget_since[actor, mode] = self._session.now

    def _completed_leg(self, key, actor, start, load, speed):
        """Check a completed local interval against one unchanged directed route."""
        c, route = self._session, self.route(key)
        world = self._world(route)
        since = max(self._route_since[key], self._budget_since.get((actor, route.mode), 0))
        if c.terrain.is_vertical(key):
            since = max(since, c.surface.point(route.origin).when,
                        c.surface.point(route.destination).when)
        if start < c.history.reading_at(world, since):
            raise ValueError("The route or travel allowance changed during this leg.")
        trip = earliest(world, route.origin, route.destination, start,
                        ((key, route, self.conditions(key)),), modes=(route.mode,),
                        tags=c.people._travel_tags(actor), limits=self.budgets(actor), load=load,
                        speeds={route.mode: speed} if speed is not None else None)
        if trip is None or trip.arrival != c.reading(world):
            raise ValueError("No usable departure arrives here at this time.")
        leg, = trip.legs
        if route.departures and route.capacity is not None:
            if self._sailings.get((key, leg.departure), 0) + load > route.capacity:
                raise ValueError("That departure cannot take another traveller.")
        return leg

    def _arrive(self, actor, leg, load):
        """Settle one validated background leg without advancing anyone else's clock."""
        route = self.route(leg.route)
        if route.departures and route.capacity is not None:
            sailing = leg.route, leg.departure
            self._sailings[sailing] = self._sailings.get(sailing, 0) + load
        self._spend_budget(actor, leg.mode, leg.arrival - leg.departure)
        self._locate(actor, leg.destination)

    def travel(self, actor: str, leg: Leg, *, tags=(), speeds=None, limits=None,
               load=1) -> None:
        """Commit one GM-approved uninterrupted leg against the live map."""
        actor = label(actor)
        if not isinstance(leg, Leg):
            raise TypeError("expected one travel leg")
        if self._session.expeditions.vehicle(leg.route) is not None:
            raise ValueError("use the expedition manifest for a dedicated craft")
        self._session.people._check_travel(actor)
        if self.position(actor) != leg.origin:
            raise ValueError("traveller is elsewhere")
        live = self.plan(leg.origin, leg.destination, modes=(leg.mode,), tags=tags,
                         speeds=speeds, limits=limits, allowed_routes=(leg.route,),
                         actor=actor, load=load)
        if live is None or live.legs != (leg,):
            raise ValueError("leg unavailable or changed, replan")
        self._commit_leg(live, record=True)

    def _commit_leg(self, live: Journey, *, record: bool) -> Fraction:
        """Commit a just-validated single leg. A measured method owns its replay."""
        actor = live.actor
        leg, = live.legs
        elapsed = self._session.reference_duration(live.world, live.arrival - live.start)
        moving = leg.arrival - leg.departure
        if not record:
            self._session._advance(elapsed)
            self._spend_budget(actor, leg.mode, moving)
            self._locate(actor, leg.destination)
            return elapsed
        self._session.intervals.require_clear(elapsed)
        remaining = self.budgets(actor).get(leg.mode)
        self._session.advance(elapsed)
        if remaining is not None:
            self.set_budget(actor, leg.mode, remaining - moving,
                            reason=f"Travelled by {leg.route}")
        self.locate(actor, leg.destination, reason=f"Travelled by {leg.route}")
        return elapsed

    def add_vein(self, key: str, place: str, vein: Vein) -> None:
        key = self._key(key, self._veins, vein, Vein)
        self.place(place)
        self._sites[key], self._veins[key] = place, vein
        self._delivered[key], self._demands[key] = {}, {}
        self._flow_changes[key] = []
        self._snapshot_flow(key)
        self._log("vein", key, place, asdict(vein))

    def vein(self, key: str) -> Vein:
        return self._veins[key]

    def revise_vein(self, key: str, vein: Vein, *, reason: str) -> None:
        """Apply a physical change at this instant. Retain draws and past deliveries."""
        reason = label(reason)
        self.vein(key)
        if not isinstance(vein, Vein):
            raise TypeError("expected a Vein")
        self._veins[key] = vein
        self._snapshot_flow(key)
        self._log("revise-vein", key, asdict(vein), reason)

    def set_draw(self, key: str, demands: Mapping[str, Number], *, reason: str) -> None:
        """Replace the simultaneous rates, measured per local minute."""
        reason = label(reason)
        self.vein(key).advance(0, demands)
        self._demands[key] = {k: Fraction(v) for k, v in demands.items()}
        self._snapshot_flow(key)
        self._log("draw", key, self._demands[key].copy(), reason)

    def demands(self, key: str) -> dict[str, Fraction]:
        """Current requested rates per local minute, before proportional shortfall."""
        return self._demands[key].copy()

    def _snapshot_flow(self, key):
        at = self._session.reading(self.place(self._sites[key]).world)
        history = self._flow_changes[key]
        if history and history[-1][0] == at:
            history.pop()
        history.append((at, self.vein(key), self.demands(key), self.delivered(key)))

    def delivered_at(self, key: str, local: Number) -> dict[str, Fraction]:
        """Cumulative delivery at an actual local reading, including any shortfall."""
        at = minutes(local)
        history = self._flow_changes[key]
        if at < history[0][0] or at > self._session.reading(self.place(self._sites[key]).world):
            raise ValueError("choose a reading within the recorded life of the vein")
        i = bisect_right(history, at, key=lambda row: row[0]) - 1
        start, vein, demands, previous = history[i]
        result = previous.copy()
        if start == at:
            return result
        for name, amount in vein.advance(at - start, demands).delivered.items():
            result[name] = result.get(name, Fraction()) + amount
        return result

    def delivered(self, key: str) -> dict[str, Fraction]:
        return self._delivered[key].copy()

    def _flow(self, key, elapsed) -> VeinFlow:
        world = self.place(self._sites[key]).world
        return self.vein(key).advance(elapsed[world], self._demands[key])

    def preview_flow(self, key: str, reference_minutes: Number) -> VeinFlow:
        """The returned shortage offset is in local minutes, like the draw rates."""
        world = self.place(self._sites[key]).world
        duration = minutes(reference_minutes) / self._session.reference_duration(world, 1)
        return self._flow(key, {world: duration})

    def _advance(self, elapsed: dict[str, Fraction]) -> None:
        for key in self._veins:
            flow = self._flow(key, elapsed)
            self._veins[key] = flow.vein
            totals = self._delivered[key]
            for branch, amount in flow.delivered.items():
                totals[branch] = totals.get(branch, Fraction()) + amount

    def _replay(self, event):
        match event:
            case ["place", key, dict() as data]:
                self.add_place(key, Place(**data))
            case ["revise-place", key, dict() as data, why]:
                self.revise_place(key, Place(**data), reason=why)
            case ["route", key, dict() as data]:
                self.add_route(key, _route(data))
            case ["revise", key, dict() as data, why]:
                self.revise_route(key, _route(data), reason=why)
            case ["conditions", key, closed, delay, why]:
                self.set_route_conditions(key, closed=closed, delay=_number(delay), reason=why)
            case ["environment", key, None, why]:
                self.set_environment(key, None, reason=why)
            case ["environment", key, dict() as data, why]:
                data["delay"] = _number(data["delay"])
                self.set_environment(key, Environment(**data), reason=why)
            case ["claim", key, data, why]:
                self.set_claim(key, None if data is None else Claim(**data), reason=why)
            case ["report", who, key, source, dict() as data, closed, delay]:
                self.report(who, key, source, route=_route(data),
                            conditions=Conditions(closed, _number(delay)))
            case ["copy", who, key, source, owner, index]:
                self.copy_report(who, key, source, from_observer=owner, index=index)
            case ["budget", actor, mode, remaining, why]:
                self.set_budget(actor, mode, _number(remaining), reason=why)
            case ["locate", actor, place, why]:
                self.locate(actor, place, reason=why)
            case ["vein", key, place, dict() as data]:
                self.add_vein(key, place, Vein(**_rates(data)))
            case ["revise-vein", key, dict() as data, why]:
                self.revise_vein(key, Vein(**_rates(data)), reason=why)
            case ["draw", key, data, why]:
                self.set_draw(key, _rates(data), reason=why)
            case _:
                raise ValueError("unknown geography event")
