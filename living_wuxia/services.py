"""GM previews for local offerings. No purchase, reservation or movement occurs."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from fractions import Fraction
from typing import TYPE_CHECKING

from .geography import Number, _labels, label
from .routes import minutes

if TYPE_CHECKING:
    from .chronicle import Chronicle


@dataclass(frozen=True, slots=True)
class Service:
    place: str
    what: str
    price: Number = 0
    unit: str = "copper"
    terms: str = ""
    provider: str | None = None
    hours: tuple[str, ...] = ()
    closures: tuple[str, ...] = ()
    capacity: Number | None = None

    def __post_init__(self):
        for field in ("place", "what", "unit"):
            object.__setattr__(self, field, label(getattr(self, field)))
        if self.provider is not None:
            object.__setattr__(self, "provider", label(self.provider))
        if not isinstance(self.terms, str):
            raise TypeError("terms must be text")
        for field in ("hours", "closures"):
            keys = tuple(dict.fromkeys(_labels(getattr(self, field))))
            object.__setattr__(self, field, keys)
        object.__setattr__(self, "price", minutes(self.price, "price"))
        if self.capacity is not None:
            object.__setattr__(self, "capacity", minutes(self.capacity, "capacity"))


@dataclass(frozen=True, slots=True)
class Quote:
    service: Service
    quantity: Fraction
    scheduled: bool
    attending: bool
    blocked_by: tuple[str, ...]

    @property
    def total(self) -> Fraction:
        return self.quantity * self.service.price

    @property
    def possible(self) -> bool:
        """The GM still resolves stock, willingness and any payment."""
        cap = self.service.capacity
        return (self.scheduled and self.attending and not self.blocked_by
                and (cap is None or self.quantity <= cap))


class Services:
    def __init__(self, session: Chronicle):
        self._session = session
        self._offers: dict[str, Service] = {}

    def set(self, key: str, service: Service, *, reason: str) -> None:
        key, reason = label(key), label(reason)
        if not isinstance(service, Service):
            raise TypeError("expected a Service")
        world = self._session.atlas.place(service.place).world
        if service.provider is not None:
            self._session.people.person(service.provider)
        for name in service.hours + service.closures:
            if self._session.calendar.routine(name).world != world:
                raise ValueError("service and routine must use the same local clock")
        data = asdict(service)
        self._offers[key] = service
        self._session._journal.append(["service", "set", key, data, reason])

    def quote(self, key: str, quantity: Number = 1) -> Quote:
        """Check local schedules and the provider's actual focus independently."""
        offer = self._offers[label(key)]
        quantity = minutes(quantity, "quantity", positive=True)
        atlas, people = self._session.atlas, self._session.people
        now = self._session.reading(atlas.place(offer.place).world)

        def active_here(name):
            return self._session.calendar.active(name, now, place=offer.place)

        scheduled = not offer.hours or any(map(active_here, offer.hours))
        blocked = tuple(name for name in offer.closures if active_here(name))
        who = offer.provider
        attending = who is None or (
            people.experience(who).state == "active" and any(
                atlas.contains(offer.place, atlas.position(body))
                for body in people.mind(who).focus
            )
        )
        return Quote(offer, quantity, scheduled, attending, blocked)

    def _replay(self, event):
        match event:
            case ["set", key, dict() as data, reason]:
                values = data.copy()
                for field in ("price", "capacity"):
                    if field == "price" or values[field] is not None:
                        if not isinstance(values[field], str):
                            raise ValueError("expected exact service amount")
                        values[field] = Fraction(values[field])
                self.set(key, Service(**values), reason=reason)
            case _:
                raise ValueError("unknown service event")
