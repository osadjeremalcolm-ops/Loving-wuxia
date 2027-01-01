"""XV.3–4. A traveller can reach the opportunity only after a real journey."""

from dataclasses import KW_ONLY, dataclass
from fractions import Fraction

from .background_careers import _occupied
from .background_news import _latest
from .geography import Number, _fields, label
from .harvest import _count
from .routes import minutes
from .routines import Routine


@dataclass(frozen=True, slots=True)
class Traverse:
    """Settle a single NPC's completed leg at the appointment for arrival.

    The ambition is based at the origin. The elapsed interval includes any
    wait for a scheduled departure. Only motion debits the travel allowance.
    An optional trek uses the traveller's actual role and their own rations.
    """

    route: str
    destination: str
    minutes: Number
    _: KW_ONLY
    mode: str = "walk"
    subject: str = ""
    source: str = ""
    statement: str = ""
    speed: Number | None = None
    load: Number = 1
    trek: str = ""
    pack: str = ""
    days: int = 0

    def __post_init__(self):
        _fields(self, required=("route", "destination", "mode"))
        for field in ("trek", "pack", "subject", "source"):
            if getattr(self, field) != "":
                _fields(self, required=(field,))
        if self.statement != "":
            label(self.statement)
        if (self.source or self.statement) and not self.subject:
            raise ValueError("name the subject of the report")
        _count(self.days, zero=True)
        if bool(self.pack) != bool(self.days) or self.pack and not self.trek:
            raise ValueError("specify trek, pack and days for a ration issue")
        for field in ("minutes", "load", "speed"):
            value = getattr(self, field)
            if field == "speed" and value is None:
                continue
            if isinstance(value, str):  # Exact rational text on journal replay.
                value = Fraction(value)
            object.__setattr__(self, field, minutes(value, field, positive=True))

    def validate(self, c, body, place):
        route = c.atlas.route(self.route)
        if (route.origin, route.destination, route.mode) != (place, self.destination, self.mode):
            raise ValueError("choose this directed route's endpoints and mode")
        if self.trek:
            c.expeditions.traveller(self.trek, body)

    def prompt(self, c, owner):
        if not self.subject:
            return f"{owner} plans to take {self.route}."
        _, report = _latest(c, owner, self.subject)
        if (not report or self.source and self.source != report.source
                or self.statement and self.statement != report.statement):
            return ""
        return f"{owner} heard “{report.statement}” from {report.source} at {report.received}."

    def claims(self, c, body, place):
        route = c.atlas.route(self.route)
        claims = [f"lot/{self.pack}"] if self.pack else []
        if route.capacity is not None and route.departures:
            claims.append(f"departure/{self.route}")
        return tuple(claims)

    def _journey(self, c, body, place, protected):
        self.validate(c, body, place)
        owner = c.people.owner(body)
        if owner in protected:
            raise ValueError("This traveller decides when to leave.")
        c.harvest._present(body, place)
        capable = c.endurance.usable_since(body, *dict.fromkeys(("travel", self.mode, self.route)))
        if c.expeditions.vehicle(self.route) is not None:
            raise ValueError("A dedicated craft needs a complete expedition manifest.")
        world = c.atlas.place(place).world
        start = c.reading(world) - self.minutes
        since = max(c.atlas.arrived(body), capable, c.background._last_present.get(owner, 0))
        if self.subject:
            if not self.prompt(c, owner):
                raise ValueError("No matching current report has reached this traveller.")
            since = max(since, _latest(c, owner, self.subject)[1].received)
        load = self.load
        if self.trek:
            joined, entry, _ = c.expeditions.history(self.trek, body)[-1]
            c.expeditions._consent(body, entry)
            if entry.carried:
                raise ValueError("This traveller needs a carrier.")
            since = max(since, joined)
            if entry.agreement:
                since = max(since, c.social.answers(entry.agreement)[-1].when)
            load = max(load, entry.load)
            if self.pack:
                stock = c.harvest.lot(self.pack)
                if stock.holder != body or stock.place != place:
                    raise ValueError("Only issue this traveller's own provisions here.")
                food = c.expeditions.provisions(self.trek, self.pack, (body,))
                needed = self.days * food.daily
                if not needed or needed.denominator != 1 or needed > food.units:
                    raise ValueError("Need accessible whole daily portions for this leg.")
                since = max(since, c.harvest.history(self.pack)[-1].when)
        if start < c.history.reading_at(world, since) or _occupied(c, owner, place, self.minutes):
            raise ValueError("Insufficient free local time here for the complete journey.")
        return c.atlas._completed_leg(self.route, body, start, load, self.speed), load

    def blocked(self, c, body, place, protected):
        try:
            self._journey(c, body, place, protected)
        except KeyError:
            return "A traveller or provision is missing."
        except ValueError as exc:
            return str(exc)
        return ""

    def apply(self, c, body, place, key, reason):
        leg, load = self._journey(c, body, place, c.background.protected())
        key, reason = label(key), label(reason)
        world = c.atlas.place(place).world
        c.calendar.add(f"background/journey/{key}", Routine(
            world, f"Travel by {self.route}", leg.arrival - self.minutes, self.minutes,
            participants=(c.people.owner(body),)))
        if self.pack:
            c.expeditions.issue(self.trek, self.pack, (body,), self.days, reason=reason)
        c.atlas._arrive(body, leg, load)
        result = (f"{body} travelled from {place} to {leg.destination} by {leg.route} "
                  f"at {leg.departure}, arriving at {leg.arrival}.")
        if self.trek:
            c.expeditions.outcome(self.trek, body, result)
        return result


ACTIONS = (Traverse,)
