"""Whole units of local produce, their custody and the journey through a gate.

A lot stays where it was left. The holder is a body responsible for it at
that place. The ownership and claims recorded for the original crop are
historical, even when someone takes the goods by force.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, replace
from fractions import Fraction
from itertools import pairwise
from typing import TYPE_CHECKING

from .geography import Number, _fields, label
from .routes import minutes

if TYPE_CHECKING:
    from .chronicle import Chronicle


def _count(value, *, zero=False):
    if type(value) is not int or value < (0 if zero else 1):
        raise ValueError("expected a count of whole units")
    return value


def _exact(value):
    if value is None:
        return None
    if not isinstance(value, str):
        raise ValueError("expected a rational string")
    return Fraction(value)


@dataclass(frozen=True, slots=True)
class Crop:
    """One harvest. The GM identifies this picking once, across all its claims."""

    name: str
    unit: str
    place: str
    holder: str
    beds: int
    per_bed: int
    planted_by: str
    worked_by: str
    owner: str
    owed: str
    control: str
    shelf_life: Number | None = None
    weight: Number | None = None
    hazards: tuple[str, ...] = ()
    sensitive_to: tuple[str, ...] = ()

    def __post_init__(self):
        _fields(self, required=("name", "unit", "place", "holder", "planted_by",
                                "worked_by", "owner", "owed", "control"),
                names=("hazards", "sensitive_to"))
        _count(self.beds)
        _count(self.per_bed)
        for field in ("shelf_life", "weight"):
            value = getattr(self, field)
            if value is not None:
                object.__setattr__(self, field, minutes(value, field, positive=True))

    @property
    def total(self) -> int:
        return self.beds * self.per_bed


@dataclass(frozen=True, slots=True)
class Store:
    """One container. Use a common weight unit across the campaign."""

    place: str
    conditions: str
    weight_limit: Number | None = None
    hazards: tuple[str, ...] = ()
    locked: bool = False

    def __post_init__(self):
        _fields(self, required=("place", "conditions"), names=("hazards",))
        if self.weight_limit is not None:
            limit = minutes(self.weight_limit, "weight limit", positive=True)
            object.__setattr__(self, "weight_limit", limit)
        if type(self.locked) is not bool:
            raise TypeError("locked must be a boolean")


@dataclass(frozen=True, slots=True)
class Lot:
    """Physical stock, including spoiled goods. Expiry is exclusive and local."""

    crop: str
    quantity: int
    holder: str
    place: str
    expires: Fraction | None
    store: str | None = None
    preparation: str | None = None


@dataclass(frozen=True, slots=True)
class LotChange:
    when: Fraction
    action: str
    lot: Lot
    reason: str
    related: str | None = None


@dataclass(frozen=True, slots=True)
class CropBalance:
    """Each unit belongs to one column. Fresh and spoiled include uncollected goods."""

    fresh: int
    spoiled: int
    used: int
    discarded: int
    lost: int

    @property
    def total(self) -> int:
        return self.fresh + self.spoiled + self.used + self.discarded + self.lost


@dataclass(frozen=True, slots=True)
class Shipment:
    """A single sent load. Expiry uses the clock of the receiving shelf."""

    source: str
    gate: str
    destination: str
    recipient: str
    quantity: int
    loss: int
    departed: Fraction
    arrival: Fraction
    expires: Fraction | None
    preparation: str | None
    reason: str
    collector: str | None = None
    received: Fraction | None = None


class Harvest:
    def __init__(self, session: Chronicle):
        self._session = session
        self._crops: dict[str, Crop] = {}
        self._history: dict[str, list[LotChange]] = {}
        self._allocations: dict[str, int] = {}
        self._shipments: dict[str, Shipment] = {}
        self._stores: dict[str, Store] = {}
        self._unlocked: dict[str, Fraction] = {}

    def _log(self, *event):
        self._session._journal.append(["harvest", *event])

    def _record(self, key, action, lot, reason, related=None, *, when=None):
        when = self._session.now if when is None else when
        change = LotChange(when, action, lot, reason, related)
        self._history.setdefault(key, []).append(change)
        return lot

    def _new(self, key):
        key = label(key)
        if key in self._history or key in self._shipments:
            raise ValueError("lot or shipment already exists")
        return key

    def crop(self, key: str) -> Crop:
        return self._crops[label(key)]

    def lot(self, key: str) -> Lot:
        return self._history[label(key)][-1].lot

    def history(self, key: str) -> tuple[LotChange, ...]:
        return tuple(self._history[label(key)])

    def allocation_index(self, key: str) -> int | None:
        """The original allocation's journal position distinguishes events in the same minute."""
        return self._allocations.get(label(key))

    def shipment(self, key: str) -> Shipment:
        return self._shipments[label(key)]

    def store(self, key: str) -> Store:
        return self._stores[label(key)]

    def _world(self, place):
        return self._session.atlas.place(place).world

    def _local(self, place):
        return self._session.reading(self._world(place))

    def _present(self, body, place):
        c = self._session
        c.people.owner(body)
        c.people._check_travel(body)
        if c.atlas.position(body) != place:
            raise ValueError("holder must be at the goods")
        if not c.interiors.active(self._world(place)):
            raise ValueError("the place has been lost")

    def spoiled(self, key: str) -> bool:
        lot = self.lot(key)
        return lot.expires is not None and self._local(lot.place) >= lot.expires

    def balance(self, key: str) -> CropBalance:
        """Trace a picking through all holders, even across onward shipments."""
        key = label(key)
        self.crop(key)
        fresh = spoiled = used = discarded = lost = 0
        for name, entries in self._history.items():
            lot = entries[-1].lot
            if lot.crop != key:
                continue
            if self.spoiled(name):
                spoiled += lot.quantity
            else:
                fresh += lot.quantity
            for before, after in pairwise(entries):
                if after.action == "use":
                    used += before.lot.quantity - after.lot.quantity
                elif after.action == "loss":
                    lost += before.lot.quantity - after.lot.quantity
                elif after.action == "discard":
                    discarded += before.lot.quantity - after.lot.quantity
        for cargo in self._shipments.values():
            if self.lot(cargo.source).crop != key:
                continue
            lost += cargo.loss
            if cargo.received is None:
                if cargo.expires is not None and self._local(cargo.destination) >= cargo.expires:
                    spoiled += cargo.quantity - cargo.loss
                else:
                    fresh += cargo.quantity - cargo.loss
        return CropBalance(fresh, spoiled, used, discarded, lost)

    def _check(self, key, quantity, *, seize=False, discard=False):
        lot = self.lot(key)
        if _count(quantity) > lot.quantity:
            raise ValueError("insufficient stock")
        if not discard and self.spoiled(key):
            raise ValueError("spoiled stock")
        if lot.store is not None and self.store(lot.store).locked:
            raise ValueError("the store is locked")
        if not seize:
            self._present(lot.holder, lot.place)
        return lot

    def available(self, key: str) -> int:
        """Fresh units the recorded holder can access now."""
        lot = self.lot(key)
        try:
            self._check(key, 1)
        except (ValueError, KeyError):
            return 0
        return lot.quantity

    def reap(self, key: str, crop: Crop) -> Lot:
        result = self._reap(key, crop)
        self._log("reap", label(key), asdict(crop))
        return result

    def _reap(self, key: str, crop: Crop) -> Lot:
        """A gathering event may own the journal entry for its newly counted lot."""
        key = self._new(key)
        if not isinstance(crop, Crop):
            raise TypeError("expected a Crop")
        self._present(crop.holder, crop.place)
        life = crop.shelf_life
        expiry = None if life is None else self._local(crop.place) + life
        lot = Lot(key, crop.total, crop.holder, crop.place, expiry)
        self._crops[key] = crop
        return self._record(key, "reap", lot, crop.worked_by)

    def allocate(self, source: str, key: str, quantity: int, *, holder: str,
                 reason: str, seize: bool = False) -> Lot:
        """Split off a share at the same place. Taking it requires local control."""
        source, key, holder, reason = label(source), self._new(key), label(holder), label(reason)
        if type(seize) is not bool:
            raise TypeError("seize must be a boolean")
        lot = self._check(source, quantity, seize=seize)
        self._present(holder, lot.place)
        action = "seize" if seize else "allocate"
        remainder = replace(lot, quantity=lot.quantity - quantity)
        share = replace(lot, quantity=quantity, holder=holder)
        self._record(source, action, remainder, reason, key)
        if not seize:
            self._allocations[key] = len(self._session._journal)
        self._log("allocate", source, key, quantity, holder, reason, seize)
        return self._record(key, action, share, reason, source)

    def use(self, key: str, quantity: int, *, reason: str, discard: bool = False) -> Lot:
        """Apply a local use or remove physical waste, including spoiled goods."""
        key, reason = label(key), label(reason)
        result = self._use(key, quantity, reason, discard)
        self._log("use", key, quantity, reason, discard)
        return result

    def _use(self, key, quantity, reason, discard=False):
        """A compound operation such as a craft input owns its journal entry."""
        if type(discard) is not bool:
            raise TypeError("discard must be a boolean")
        lot = self._check(key, quantity, discard=discard)
        left = replace(lot, quantity=lot.quantity - quantity)
        return self._record(key, "discard" if discard else "use", left, reason)

    def preserve(self, key: str, *, workshop: str, shelf_life: Number, method: str) -> Lot:
        """Record completed work on an entire lot. Resolve time and payment first."""
        key, workshop, method = label(key), label(workshop), label(method)
        life = minutes(shelf_life, "shelf life", positive=True)
        lot = self._check(key, self.lot(key).quantity)
        offer = self._session.services.quote(workshop, lot.quantity)
        if not offer.possible or offer.service.place != lot.place:
            raise ValueError("a working local workshop is required")
        prepared = replace(lot, expires=self._local(lot.place) + life, preparation=method)
        self._log("preserve", key, workshop, life, method)
        return self._record(key, "preserve", prepared, method, workshop)

    def _fit(self, key, store, extra=None):
        """Check every direction of an incompatibility, including older contents."""
        present = [h[-1].lot for h in self._history.values()
                   if h[-1].lot.store == key and h[-1].lot.quantity]
        if extra is not None:
            present.append(extra)
        weight = Fraction()
        hazards = set(store.hazards)
        sensitive = set()
        for lot in present:
            crop = self.crop(lot.crop)
            if store.weight_limit is not None:
                if crop.weight is None:
                    raise ValueError("unknown unit weight")
                weight += lot.quantity * crop.weight
                if weight > store.weight_limit:
                    raise ValueError("store weight limit exceeded")
            if hazards.intersection(crop.sensitive_to) or sensitive.intersection(crop.hazards):
                raise ValueError("unsafe mixture")
            hazards.update(crop.hazards)
            sensitive.update(crop.sensitive_to)

    def set_store(self, key: str, store: Store, *, reason: str) -> None:
        key, reason = label(key), label(reason)
        if not isinstance(store, Store):
            raise TypeError("expected a Store")
        if not self._session.interiors.active(self._world(store.place)):
            raise ValueError("the place has been lost")
        if key in self._stores and self.store(key).place != store.place:
            raise ValueError("cannot relocate a store")
        self._fit(key, store)
        if key in self._stores and self.store(key).locked and not store.locked:
            self._unlocked[key] = self._session.now
        self._stores[key] = store
        self._log("store", key, asdict(store), reason)

    def stow(self, key: str, store: str | None, *, reason: str) -> Lot:
        """Move a whole lot locally. None returns it to the floor."""
        key, reason = label(key), label(reason)
        lot = self._check(key, self.lot(key).quantity, discard=True)
        if store is not None:
            store = label(store)
            target = self.store(store)
            if target.locked or target.place != lot.place:
                raise ValueError("store is locked or elsewhere")
            if lot.store != store:
                self._fit(store, target, lot)
        self._log("stow", key, store, reason)
        return self._record(key, "stow", replace(lot, store=store), reason, store)

    def _land(self, source, key, destination, quantity, loss, reason):
        """Commit the prevalidated cargo leg inside the traveller's decision."""
        lot = self.lot(source)
        left = replace(lot, quantity=lot.quantity - quantity)
        self._record(source, "haul", left, reason, key)
        delivered = replace(lot, quantity=quantity, place=destination, store=None)
        self._record(key, "land", delivered, reason, source)
        if loss:
            delivered = replace(delivered, quantity=quantity - loss)
            self._record(key, "loss", delivered, reason, source)
        return delivered

    def ship(self, source: str, key: str, quantity: int, *, gate: str, recipient: str,
             loss: int = 0, reason: str = "Sent through the gate") -> Shipment:
        """Send now, leaving the net cargo on the receiving shelf until collected.

        Transit ages produce by reference minutes. At the landing, the destination
        clock takes over, even if the recipient fails to collect for a long time.
        """
        source, key = label(source), label(key)
        gate, recipient, reason = label(gate), label(recipient), label(reason)
        cargo = self._ship(source, key, quantity, gate, recipient, loss, reason)
        self._log("ship", source, key, quantity, gate, recipient, loss, reason)
        return cargo

    def _ship(self, source, key, quantity, gate, recipient, loss, reason):
        """Move counted stock once, with the calling event responsible for replay."""
        key = self._new(key)
        lot = self._check(source, quantity)
        if _count(loss, zero=True) > quantity:
            raise ValueError("loss exceeds cargo")
        c = self._session
        c.people.owner(recipient)
        route = c.gates.get(gate)
        if route.origin != lot.place:
            raise ValueError("goods must be at the departure gate")
        unit = self.crop(lot.crop).unit
        trip = c.gates.preview(gate, "cargo", quantity, unit=unit)
        if trip is None or trip.entry != c.now:
            raise ValueError("this opening cannot take that load now")
        life = None if lot.expires is None else lot.expires - self._local(lot.place)
        c.gates._dispatch(gate, "cargo", quantity, unit=unit, detail=key)
        expiry = None
        if life is not None:
            expiry = self._local(route.destination) + max(0, life - (trip.arrival - trip.entry))
        cargo = Shipment(source, gate, route.destination, recipient, quantity, loss,
                         trip.entry, trip.arrival, expiry, lot.preparation, reason)
        remainder = replace(lot, quantity=lot.quantity - quantity)
        self._record(source, "ship", remainder, reason, key, when=trip.entry)
        self._shipments[key] = cargo
        return cargo

    def receive(self, key: str, *, collector: str | None = None,
                reason: str | None = None) -> Lot:
        """Collect exactly once. A different collector needs an established cause."""
        key = label(key)
        cargo = self.shipment(key)
        if cargo.received is not None or cargo.quantity == cargo.loss:
            raise ValueError("nothing left to collect")
        collector = cargo.recipient if collector is None else label(collector)
        if reason is None:
            if collector != cargo.recipient:
                raise ValueError("explain the change of recipient")
            reason = "Taken from the receiving shelf"
        reason = label(reason)
        self._present(collector, cargo.destination)
        lot = Lot(self.lot(cargo.source).crop, cargo.quantity - cargo.loss, collector,
                  cargo.destination, cargo.expires, preparation=cargo.preparation)
        self._shipments[key] = replace(cargo, collector=collector, received=self._session.now)
        self._log("receive", key, collector, reason)
        return self._record(key, "receive", lot, reason, cargo.source)

    def _replay(self, event):
        match event:
            case ["reap", key, dict() as data]:
                values = data.copy()
                for field in ("shelf_life", "weight"):
                    values[field] = _exact(values[field])
                self.reap(key, Crop(**values))
            case ["allocate", source, key, count, holder, reason, seize]:
                self.allocate(source, key, count, holder=holder, reason=reason, seize=seize)
            case ["use", key, count, reason, discard]:
                self.use(key, count, reason=reason, discard=discard)
            case ["preserve", key, workshop, life, method]:
                self.preserve(key, workshop=workshop, shelf_life=_exact(life), method=method)
            case ["store", key, dict() as data, reason]:
                values = data.copy()
                values["weight_limit"] = _exact(values["weight_limit"])
                self.set_store(key, Store(**values), reason=reason)
            case ["stow", key, store, reason]:
                self.stow(key, store, reason=reason)
            case ["ship", source, key, count, gate, recipient, loss, reason]:
                self.ship(source, key, count, gate=gate, recipient=recipient, loss=loss,
                          reason=reason)
            case ["receive", key, collector, reason]:
                self.receive(key, collector=collector, reason=reason)
            case _:
                raise ValueError("unknown harvest event")
