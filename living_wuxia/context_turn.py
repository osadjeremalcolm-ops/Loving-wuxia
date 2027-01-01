"""The player's unfinished business and present means, at a verified scene stop."""

from dataclasses import dataclass
from fractions import Fraction


_REQUEST = {
    "reply": "Invitation open · accept, decline or ask a question.",
    "asked": "You asked a question. The invitation is still open.",
    "clarified": "Clarification received. The original offer still needs your decision.",
    "pending": "An invitation remains open. Recover its exact exchange before answering.",
}


@dataclass(frozen=True, slots=True)
class TurnSnapshot:
    status: str
    completed: int
    total: int
    activity: str
    elapsed: Fraction | None
    left: Fraction | None
    request: str
    last: str
    purse: int | None
    spendable: int | None
    reserves: tuple[tuple[str, Fraction, Fraction], ...]
    goods: tuple[tuple[str, int], ...]
    injuries: tuple[str, ...]
    travelling: bool

    def lines(self) -> tuple[str, ...]:
        rows = []
        if self.last:
            rows.append(f"Last resolved · {self.last}")
        if self.status == "active":
            line = f"Step {self.completed + 1} of {self.total} · {self.activity}"
        elif self.status == "watch":
            line = f"Watch · {self.activity}"
        elif self.status == "cancelled":
            line = f"Instruction withdrawn · {self.completed} of {self.total} steps resolved"
        elif self.status == "complete":
            line = f"Instruction complete · {self.total}/{self.total}"
        else:
            line = ""
        if self.left is not None:
            timing = f"{self.left} min left" if self.left else "time elapsed"
            if not self.left and self.status == "active":
                timing += ", result still open"
            line += f" · {self.elapsed} min spent · {timing}"
        if line:
            rows.append(line)
        if self.request:
            rows.append(_REQUEST[self.request])
        amounts = []
        for name, amount, capacity in self.reserves:
            sep = "/" if amount.denominator == capacity.denominator == 1 else " of "
            amounts.append(f"{name} {amount}{sep}{capacity}")
        if self.purse is not None:
            money = f"{self.purse} copper"
            if self.purse != self.spendable:
                money += f" ({self.spendable} available)"
            amounts.append(money)
        if amounts:
            rows.append(" · ".join(amounts))
        if self.goods:
            label = "In transit" if self.travelling else "In hand"
            items = [f"{name} × {count}" for name, count in self.goods[:5]]
            if len(self.goods) > 5:
                items.append(f"+{len(self.goods) - 5} more")
            rows.append(f"{label} · " + " · ".join(items))
        for sign in self.injuries:
            rows.append(f"Injury · {sign}")
        return tuple(rows)

    def render(self) -> str:
        return "\n".join(self.lines())


def _invitation(c, span):
    if span is None or not c.requests.pending():
        return ""
    try:
        _, _, offer = c.requests._displayed()
    except ValueError:
        # The same words from another source do not identify this invitation.
        return "pending"
    replies = c.requests.history(offer.review)
    if not replies:
        return "reply"
    return "clarified" if replies[-1].line in c.requests._clarifications else "asked"


def _stock(c, body, travelling):
    if travelling:
        # The harvest ledger splits a lot only on arrival. Ignore the rest at origin.
        step = c.turns.pending(c.turns.current())[0]
        for key, quantity in step.action.carry:
            lot = c.harvest.lot(key)
            yield c.harvest.crop(lot.crop).name, quantity
        return
    for _, name, quantity in c.exploration.pack():
        yield name, quantity
    here = c.atlas.position(body)
    for key, item in c.markets._goods.items():
        if item.holder == body and item.place == here and not c.markets.listing(key):
            yield item.name, 1


def _previous(c, person, row, moment):
    # Manual rulings can contain keeper notes. Recall only what this player saw
    # in a prior pause, omitting anything already in the current scene.
    line = f"\n{row.outcome}\n"
    if line in f"\n{moment}\n":
        return ""
    for _, who, stop in reversed(c.scenes._stops):
        if stop.when < row.when:
            break
        if person == who and line in f"\n{stop.moment}\n":
            return row.outcome
    return ""


def snapshot(c) -> TurnSnapshot:
    """Inspect the current player's work without validating or advancing the next step."""
    person, body = c.scenes.player(), c.scenes.body()
    span = c.intervals.current()
    if span and (span.person != person or span.body != body):
        span = None

    key = c.turns.current()
    if key and (c.turns.get(key).person != person or c.turns.get(key).body != body):
        key = None
    status, completed, total = "idle", 0, 0
    activity = last = ""
    elapsed = left = None
    if span and span.start < span.until:
        elapsed = span.elapsed
        left = span.until - span.start - elapsed
    if span and not key:
        status, activity = "watch", span.activity
    else:
        # A GM may record directions without submitting them to the turn runner.
        if not key:
            key = next((k for k, order in reversed(c.directions._orders.items())
                        if order.person == person and order.actor == body), None)
        if key:
            order = c.directions.order(key)
            done = c.directions.completed(key)
            completed, total = len(done), len(order.parts)
            if done:
                last = _previous(c, person, done[-1], c.scenes.resume().moment)
            if c.directions.cancellation(key):
                status = "cancelled"
            elif completed == total:
                status = "complete"
            else:
                status = "active"
                part = order.parts[completed]
                # Preserve unsaid dialogue and the intention for the keeper.
                activity = part.text if part.kind == "act" else "Awaiting your next action"

    travelling = c.turns.travelling(body)
    # A confirmed opening can establish an empty purse without a credit entry.
    known_purse = (person in c.markets._cash or
                   person in c.lives._openings and "coins" in c.lives.current(person))
    purse = c.markets.balance(person) if known_purse else None
    available = c.markets.spendable(person) if purse is not None else None
    # Display only conventional personal pools. Other keys can describe hidden
    # arrangements, just as an injury's cause can remain unknown.
    pools = []
    for name in ("stamina", "qi", "breath", "air", "focus"):
        if (body, name) in c.reserves._history:
            pool = c.reserves.get(body, name)
            pools.append((name, pool.amount, pool.capacity))
    injuries = tuple(f"{i.site} · {i.sign}" for i in c.endurance.active(body).values())
    return TurnSnapshot(status, completed, total, activity, elapsed, left,
                        _invitation(c, span), last, purse, available, tuple(pools),
                        tuple(_stock(c, body, travelling)), injuries, travelling)
