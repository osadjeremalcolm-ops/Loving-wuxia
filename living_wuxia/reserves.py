"""Body stores and their sources. One spend represents one simultaneous use.

A change of form retains the body ID. Distinct bodies keep distinct pools.
The GM determines compatibility, elapsed time and changes to physical condition.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import asdict, dataclass, replace
from fractions import Fraction
from typing import TYPE_CHECKING

from .geography import Number, label
from .routes import minutes

if TYPE_CHECKING:
    from .chronicle import Chronicle


@dataclass(frozen=True, slots=True)
class Reserve:
    """Outlet bounds a single release, independently of the storage limit."""

    amount: Number
    capacity: Number
    outlet: Number
    centre: str = ""
    innate: bool = False
    condition: str = ""

    def __post_init__(self):
        for field in ("amount", "capacity", "outlet"):
            object.__setattr__(self, field, minutes(getattr(self, field), field))
        if self.amount > self.capacity:
            raise ValueError("amount exceeds capacity")
        if type(self.innate) is not bool:
            raise TypeError("innate must be a boolean")
        if not isinstance(self.centre, str) or not isinstance(self.condition, str):
            raise TypeError("centre and condition must be text")


@dataclass(frozen=True, slots=True)
class Intake:
    """An actual batch received by this body. Remaining input is unrefined."""

    source: str
    amount: Fraction
    remaining: Fraction


@dataclass(frozen=True, slots=True)
class ReserveChange:
    when: Fraction
    kind: str
    reserve: Reserve
    delta: Fraction
    reason: str
    consequence: str | None = None
    lot: str | None = None
    consumed: Fraction = Fraction()
    yielded: Fraction = Fraction()


def _exact(value):
    if not isinstance(value, str):
        raise ValueError("expected an exact reserve quantity")
    return Fraction(value)


class Reserves:
    def __init__(self, session: Chronicle):
        self._session = session
        self._history: dict[tuple[str, str], list[ReserveChange]] = {}
        self._lots: dict[tuple[str, str], Intake] = {}
        self._received: dict[tuple[str, str], Fraction] = {}
        # Legacy branches track both the gross intake (for replay checks)
        # and how much must still be retired alongside wild growth.
        self._claimed: dict[tuple[str, str], tuple[Fraction, Fraction]] = {}
        self._joined = set()
        self._loading = False

    def _log(self, *event):
        self._session._journal.append(["reserve", *event])

    def _body(self, body):
        body = label(body)
        people = self._session.people
        people._check_body(body)
        if people.experience(people.owner(body)).state == "ended":
            raise ValueError("this life has ended")
        return body

    def get(self, body: str, key: str) -> Reserve:
        return self._history[label(body), label(key)][-1].reserve

    def history(self, body: str, key: str) -> tuple[ReserveChange, ...]:
        return tuple(self._history[label(body), label(key)])

    def set(self, body: str, key: str, reserve: Reserve, *, reason: str) -> ReserveChange:
        """Open a pool or change its limits or condition without changing the balance."""
        body, key, reason = self._body(body), label(key), label(reason)
        if not isinstance(reserve, Reserve):
            raise TypeError("expected a Reserve")
        delta = reserve.amount
        if (body, key) in self._history:
            old = self.get(body, key)
            if old.amount != reserve.amount or old.innate != reserve.innate:
                raise ValueError("cannot replace an existing balance or its innate status")
            delta = Fraction()
        change = ReserveChange(self._session.now, "set", reserve, delta, reason)
        self._history.setdefault((body, key), []).append(change)
        self._log("set", body, key, asdict(reserve), reason)
        return change

    def _costs(self, body, costs, consequence):
        if not isinstance(costs, Mapping):
            raise TypeError("expected costs by pool")
        if consequence is not None:
            consequence = label(consequence)
        values = {}
        for raw, quantity in costs.items():
            key = label(raw)
            if key in values:
                raise ValueError("duplicate pool")
            amount = minutes(quantity, "cost")
            pool = self.get(body, key)
            if amount > pool.amount:
                raise ValueError(f"insufficient reserve in {key}")
            if amount > pool.outlet:
                raise ValueError(f"release exceeds the outlet of {key}")
            if pool.innate and amount and consequence is None:
                raise ValueError("spending innate essence needs an actual consequence")
            values[key] = amount
        if consequence is not None and not any(values.values()):
            raise ValueError("a spending consequence requires a positive cost")
        if self._session.integrity.tracked(body):
            self._session.integrity.check(body, values)
        if self._session.energy.tracked(body):
            self._session.energy.check(body, values)
        return values, consequence

    def check(self, body: str, costs: Mapping[str, Number], *, consequence=None) -> None:
        """Validate the entire use without affecting any store or the journal."""
        self._costs(self._body(body), costs, consequence)

    def _spend(self, body, costs, *, reason, consequence=None):
        """Apply once. A combined channel action owns its own journal entry."""
        body, reason = self._body(body), label(reason)
        values, consequence = self._costs(body, costs, consequence)
        for key, amount in values.items():
            if amount:
                old = self.get(body, key)
                pool = replace(old, amount=old.amount - amount)
                self._history[body, key].append(ReserveChange(
                    self._session.now, "spend", pool, -amount, reason, consequence,
                ))
        return body, values, reason, consequence

    def spend(self, body: str, costs: Mapping[str, Number], *, reason: str,
              consequence: str | None = None) -> None:
        paid = self._spend(body, costs, reason=reason, consequence=consequence)
        self._log("spend", *paid)

    def _sustain(self, body, key, drawn, restored, reason, consequence):
        """Commit one prechecked continuous flow inside the enclosing time event."""
        old = self.get(body, key)
        pool = replace(old, amount=min(old.capacity, old.amount + restored - drawn))
        self._history[body, key].append(ReserveChange(
            self._session.now, "sustain", pool, pool.amount - old.amount, reason, consequence,
            consumed=drawn, yielded=restored,
        ))

    def source(self, body: str, lot: str) -> Intake:
        return self._lots[label(body), label(lot)]

    def remaining(self, body: str, lot: str) -> Fraction:
        return self.source(body, lot).remaining

    def received(self, body: str, lot: str) -> Fraction:
        """Reference minute of original intake, derived from the existing events."""
        return self._received[label(body), label(lot)]

    def _receive(self, body, lot, amount, source):
        if (body, lot) in self._lots:
            raise ValueError("intake already recorded")
        entry = Intake(source, amount, amount)
        self._lots[body, lot] = entry
        self._received[body, lot] = self._session.now
        return entry

    def intake(self, body: str, lot: str, amount: Number, *, source: str) -> Intake:
        """Record a new external input the GM has confirmed actually entered this body."""
        body, lot, source = self._body(body), label(lot), label(source)
        amount = minutes(amount, "intake", positive=True)
        entry = self._receive(body, lot, amount, source)
        self._log("intake", body, lot, amount, source)
        return entry

    def from_vein(self, body: str, lot: str, vein: str, branch: str, amount: Number) -> Intake:
        """Allocate actual branch deliveries once, including across wild blooms."""
        return self._draw(body, lot, vein, branch, amount)

    def _legacy_claim(self, key, amount=Fraction()):
        # Old journals could charge the same unit to both ledgers. Preserve
        # those outcomes without letting a past overlap consume future qi.
        gross, pending = self._claimed.get(key, (Fraction(), Fraction()))
        c, (vein, branch) = self._session, key
        delivered = c.atlas.delivered(vein).get(branch, 0)
        spent = sum(hi - lo for lo, hi in c.ecology._spent.get(key, ()))
        self._claimed[key] = gross + amount, min(pending + amount, delivered - spent)

    def _merge(self, vein, branch):
        clock, key = self._session.ecology, (vein, branch)
        if key in self._claimed:
            pending = self._claimed[key][1]
            return clock._allocation(vein, branch, Fraction(), pending)[1]
        return clock._spent.get(key, ())

    def _join(self, key):
        clock = self._session.ecology
        if key not in self._claimed or key not in clock._watered:
            raise ValueError("no separate claims to combine")
        clock._spent[key] = self._merge(*key)
        self._joined.add(key)
        del self._claimed[key]
        self._session._journal.append(["shared_flow", "join", *key])

    def _share(self):
        """Bring old allocations into a mixed-use branch before new decisions."""
        for key in sorted(self._claimed.keys() & self._session.ecology._watered):
            self._join(key)

    def _available(self, vein, branch, amount, since=None):
        c = self._session
        baseline = Fraction() if since is None else c.atlas.delivered_at(vein, since).get(branch, 0)
        return c.ecology._allocation(vein, branch, baseline, amount,
                                     previous=self._merge(vein, branch))

    def _draw(self, body, lot, vein, branch, amount, *, since=None, legacy=False):
        body, lot, vein = self._body(body), label(lot), label(vein)
        label(branch)  # Branch IDs on the atlas preserve exact spelling.
        amount = minutes(amount, "intake", positive=True)
        c, key = self._session, (vein, branch)
        if not legacy and (since is not None or key in c.ecology._watered or key in self._joined):
            allocated, spent = self._available(vein, branch, amount, since)
            if allocated != amount:
                raise ValueError("insufficient unclaimed delivery on this branch")
            entry = self._receive(body, lot, amount, f"{vein} / {branch}")
            c.ecology._spent[key] = spent
            self._claimed.pop(key, None)
            self._joined.add(key)
            c._journal.append(["shared_flow", "draw", body, lot, vein, branch, amount, since])
            return entry
        if key in self._joined:
            raise ValueError("the branch now uses shared deliveries")
        total = self._claimed.get(key, (0, 0))[0] + amount
        if total > self._session.atlas.delivered(vein).get(branch, 0):
            raise ValueError("insufficient unclaimed delivery on this branch")
        entry = self._receive(body, lot, amount, f"{vein} / {branch}")
        self._legacy_claim(key, amount)
        self._log("vein", body, lot, vein, branch, amount)
        return entry

    def _credit(self, body, key, kind, yielded, reason, *, condition=None, lot=None,
                consumed=Fraction()):
        old = self.get(body, key)
        delta = min(old.capacity - old.amount, yielded)
        pool = replace(old, amount=old.amount + delta,
                       condition=old.condition if condition is None else condition)
        change = ReserveChange(self._session.now, kind, pool, delta, reason,
                               lot=lot, consumed=consumed, yielded=yielded)
        self._history[body, key].append(change)
        return change

    def refine(self, body: str, lot: str, key: str, amount: Number, *,
               method: str, yielded: Number | None = None) -> ReserveChange:
        """Use matching units. A failed refinement or overflow still consumes input."""
        body, lot, key, method = self._body(body), label(lot), label(key), label(method)
        raw = self.source(body, lot)
        amount = minutes(amount, "amount", positive=True)
        yielded = amount if yielded is None else minutes(yielded, "yield")
        if amount > raw.remaining or yielded > amount:
            raise ValueError("refinement exceeds available input")
        change = self._credit(body, key, "refine", yielded, method, lot=lot, consumed=amount)
        self._lots[body, lot] = replace(raw, remaining=raw.remaining - amount)
        self._log("refine", body, lot, key, amount, method, yielded)
        return change

    def recover(self, body: str, key: str, amount: Number, *, reason: str,
                condition: str | None = None) -> ReserveChange:
        """Record recovery the GM established. A refill alone never clears a condition."""
        body, key, reason = self._body(body), label(key), label(reason)
        amount = minutes(amount, "recovery")
        change = self._credit(body, key, "recover", amount, reason, condition=condition)
        self._log("recover", body, key, amount, reason, condition)
        return change

    def _replay(self, event):
        match event:
            case ["set", body, key, dict() as values, reason]:
                fields = values.copy()
                for name in ("amount", "capacity", "outlet"):
                    fields[name] = _exact(fields[name])
                self.set(body, key, Reserve(**fields), reason=reason)
            case ["spend", body, dict() as costs, reason, consequence]:
                self.spend(body, {k: _exact(v) for k, v in costs.items()},
                           reason=reason, consequence=consequence)
            case ["intake", body, lot, amount, source]:
                self.intake(body, lot, _exact(amount), source=source)
            case ["vein", body, lot, vein, branch, amount]:
                self._draw(body, lot, vein, branch, _exact(amount), legacy=True)
            case ["join", vein, branch]:
                self._join((vein, branch))
            case ["draw", body, lot, vein, branch, amount, None]:
                self._draw(body, lot, vein, branch, _exact(amount))
            case ["refine", body, lot, key, amount, method, yielded]:
                self.refine(body, lot, key, _exact(amount), method=method, yielded=_exact(yielded))
            case ["recover", body, key, amount, reason, condition]:
                self.recover(body, key, _exact(amount), reason=reason, condition=condition)
            case _:
                raise ValueError("unknown reserve event")
