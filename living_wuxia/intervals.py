"""XVI.6–9. Private intersections on local clocks during delegated time.

A turning is a question for the keeper. The calendar owns appointments, the
training book owns useful work and the observer owns any actual news.
"""

from dataclasses import asdict, dataclass, replace
from fractions import Fraction
from heapq import heapify, heappop, heappush

from .geography import Number, _fields, label
from .harvest import _exact
from .routes import minutes


@dataclass(frozen=True, slots=True)
class Turning:
    world: str
    at: Number
    cause: str
    question: str
    period: Number | None = None
    through: Number | None = None

    def __post_init__(self):
        _fields(self, required=("world", "cause", "question"))
        object.__setattr__(self, "at", minutes(self.at))
        if self.period is not None:
            object.__setattr__(self, "period", minutes(self.period, positive=True))
        if self.through is not None:
            object.__setattr__(self, "through", minutes(self.through))
            if self.period is None or self.through < self.at:
                raise ValueError("supply a valid last date for a repeating question")


@dataclass(frozen=True, slots=True)
class Reckoning:
    when: Fraction
    scheduled: Fraction
    local: Fraction
    outcome: str
    interrupt: str | None


@dataclass(frozen=True, slots=True)
class Span:
    body: str
    person: str
    world: str
    when: Fraction
    start: Fraction
    until: Fraction
    activity: str
    limits: str
    interrupt_for: str
    elapsed: Fraction = Fraction()
    paused: tuple[str, ...] = ()
    answers: tuple[tuple[Fraction, tuple[str, ...], str], ...] = ()
    ended: Fraction | None = None
    reason: str = ""


@dataclass(frozen=True, slots=True)
class Boundary:
    """Reference arrival and duration, with the focus clock's local arrival."""

    when: Fraction
    duration: Fraction
    local: Fraction
    due: tuple[str, ...]
    endpoint: bool


class _Deadlines:
    """Next occurrences on one clock. Changing the clock's rate never moves a deadline."""

    def __init__(self):
        self.heap = []
        self.live = 0

    def add(self, at, key):
        heappush(self.heap, (at, key))
        self.live += 1

    def discard(self, pending):
        """Remove obsolete heads and bound storage after out-of-order withdrawals."""
        self.live -= 1
        heap = self.heap
        while heap and pending.get(heap[0][1]) != heap[0][0]:
            heappop(heap)
        if len(heap) > 2 * self.live:
            heap[:] = [(at, key) for at, key in heap if pending.get(key) == at]
            heapify(heap)

    def through(self, cutoff, pending):
        # A whole branch can be skipped once its earliest local date is too late.
        # Keep the heap intact. A preview can be repeated or abandoned.
        stack = [0]
        while stack:
            i = stack.pop()
            at, key = self.heap[i]
            if at > cutoff:
                continue
            if pending.get(key) == at:
                yield key
            child = 2 * i + 1
            if child < len(self.heap):
                stack.append(child)
                if child + 1 < len(self.heap):
                    stack.append(child + 1)


class Intervals:
    def __init__(self, session):
        self._session = session
        self._turnings = {}
        self._pending = {}
        self._deadlines = {}
        self._outcomes = {}
        self._withdrawals = {}
        self._spans = {}
        self._current = None

    def _log(self, *event):
        self._session._journal.append(["interval", *event])

    def _next(self, key, at):
        """Keep the local index derived solely from the current pending occurrences."""
        world = self._turnings[key].world
        if key in self._pending:
            del self._pending[key]
            self._deadlines[world].discard(self._pending)
        if at is not None:
            self._pending[key] = at
            if world not in self._deadlines:
                self._deadlines[world] = _Deadlines()
            self._deadlines[world].add(at, key)
        elif not self._deadlines[world].live:
            del self._deadlines[world]

    def schedule(self, key, turning: Turning):
        key = label(key)
        if self._session.simulation._reserved(key):
            raise ValueError("a conditional plan reserves this appointment")
        if key in self._turnings or not isinstance(turning, Turning):
            raise ValueError("supply a fresh question")
        if turning.at < self._session.reading(turning.world):
            raise ValueError("record an existing outcome separately")
        self._turnings[key] = turning
        self._next(key, turning.at)
        self._outcomes[key] = []
        self._log("schedule", key, asdict(turning))

    def get(self, key) -> Turning:
        return self._turnings[label(key)]

    def history(self, key) -> tuple[Reckoning, ...]:
        return tuple(self._outcomes[label(key)])

    def next_at(self, key):
        self.get(key)
        return self._pending.get(label(key))

    def withdraw(self, key, *, reason):
        """Withdraw future occurrences. A due event needs an actual resolution."""
        key, reason = label(key), label(reason)
        at = self.next_at(key)
        if at is None or at <= self._session.reading(self.get(key).world):
            raise ValueError("only a future occurrence may be withdrawn")
        self._withdrawals[key] = (self._session.now, reason)
        self._next(key, None)
        self._log("withdraw", key, reason)

    def withdrawal(self, key):
        self.get(key)
        return self._withdrawals.get(label(key))

    def due(self):
        """Current and overdue questions, including ties. No precedence is implied."""
        result = []
        for world, deadlines in self._deadlines.items():
            now = self._session.reading(world)
            if deadlines.heap[0][0] <= now:
                result.extend(deadlines.through(now, self._pending))
        return tuple(sorted(result))

    def resolve(self, key, outcome, *, interrupt=None) -> Reckoning:
        """Record the keeper's ruling, after any matching updates in other books."""
        key, outcome = label(key), label(outcome)
        c, at = self._session, self.next_at(key)
        t = self.get(key)
        now = c.reading(t.world)
        if at is None or at > now:
            raise ValueError("this occurrence is not due")
        if interrupt is not None:
            interrupt = label(interrupt)
            active = self.current()
            if active is None:
                raise ValueError("there is no delegated activity to interrupt")
            self._spans[self._current] = replace(active, paused=(*active.paused, interrupt))
        row = Reckoning(c.now, at, now, outcome, interrupt)
        self._outcomes[key].append(row)
        if t.period is None or (t.through is not None and at + t.period > t.through):
            self._next(key, None)
        else:
            self._next(key, at + t.period)
        self._log("resolve", key, at, outcome, interrupt)
        return row

    def span(self, key) -> Span:
        return self._spans[label(key)]

    def current(self) -> Span | None:
        return self._spans.get(self._current)

    def begin(self, key, body, until, *, activity, limits, interrupt_for):
        """Authorise a single course of time, ending at an absolute local reading."""
        key, body, activity, limits, interrupt_for = map(
            label, (key, body, activity, limits, interrupt_for))
        c, until = self._session, minutes(until)
        if c.turns.current() and not c.turns._starting:
            raise ValueError("start the interval through the active instruction")
        place = c.atlas.position(body)
        c.harvest._present(body, place)
        world = c.atlas.place(place).world
        now = c.reading(world)
        instant = until == now and c.turns._starting and self.due()
        if self._current is not None or key in self._spans or (until <= now and not instant):
            raise ValueError("begin a new interval with a future endpoint")
        row = Span(body, c.people.owner(body), world, c.now, now, until, activity,
                   limits, interrupt_for)
        self._spans[key] = row
        self._current = key
        self._log("begin", key, body, until, activity, limits, interrupt_for)
        return row

    def _active(self):
        row = self.current()
        if row is None:
            raise ValueError("no open interval")
        return row

    def resume(self, answer):
        answer = label(answer)
        row = self._active()
        if self.due() or not row.paused:
            raise ValueError("finish coincident rulings before answering a pause")
        reply = (self._session.now, row.paused, answer)
        self._spans[self._current] = replace(row, answers=(*row.answers, reply), paused=())
        self._log("resume", answer)

    def end(self, reason):
        """Finish, withdraw or redirect an order without inventing the rest of its work."""
        reason = label(reason)
        row = self._active()
        if self.due():
            raise ValueError("settle the present instant first")
        if self._session.turns._span:
            raise ValueError("finish or cancel the active instruction")
        final = replace(row, ended=self._session.now, reason=reason)
        self._spans[self._current] = final
        self._current = None
        self._log("end", reason)
        return final

    def intersections(self, duration: Number) -> tuple[Fraction, tuple[str, ...]]:
        """Earliest pending questions within this many reference minutes, including ties."""
        return self._intersections(minutes(duration), self._session._rates())

    def _intersections(self, delay, rates):
        # Compare only the first date per world in reference time. Overdue events
        # on any clock coincide at zero, even if their local dates differ.
        first = []
        for world, deadlines in self._deadlines.items():
            at = deadlines.heap[0][0]
            now = self._session.reading(world)
            if at <= now:
                return Fraction(), self.due()
            wait = (at - now) / rates[world]
            if wait < delay:
                delay = wait
                first.clear()
            if wait == delay:
                first.append((deadlines, at))
        return delay, tuple(sorted(k for q, at in first for k in q.through(at, self._pending)))

    def require_clear(self, duration: Number) -> None:
        """Check an uninterrupted action before committing any of its effects.

        A zero-time response can resolve a turning. Arrival on the very instant
        of a turning leaves it due for adjudication. Only the span itself can
        claim time while it is in progress.
        """
        delay = minutes(duration)
        if not delay:
            return
        rates = self._session._rates() if self._pending else {}
        self._require_clear_elapsed({world: delay * rate for world, rate in rates.items()})

    def _require_clear_elapsed(self, elapsed: dict[str, Fraction]) -> None:
        """Check a positive action by its total elapsed minutes on each local clock."""
        if self.current() is not None:
            raise ValueError("settle the current interval before a separate timed action")
        for world, deadlines in self._deadlines.items():
            if deadlines.heap[0][0] < self._session.reading(world) + elapsed[world]:
                raise ValueError("settle the intervening event first")

    def preview(self, *, until=None) -> Boundary:
        """Project under the current rates. A shorter request cannot extend permission."""
        c, row = self._session, self._active()
        here = c.reading(row.world)
        cap = row.until if until is None else minutes(until)
        if cap > row.until or cap < here:
            raise ValueError("stay within the remaining authorised interval")
        rates = c._rates()
        rate = rates[row.world]
        delay, due = self._intersections(Fraction() if row.paused else (cap - here) / rate, rates)
        local = here + rate * delay
        return Boundary(c.now + delay, delay, local, due, local == row.until)

    def step(self, *, until=None) -> Boundary:
        """Stop at the next intersection even if it will be invisible to the player."""
        until = self._active().until if until is None else minutes(until)
        point = self.preview(until=until)
        self._step(point)
        self._log("step", until, point.when, point.due)
        return point

    def _step(self, point: Boundary) -> None:
        """Apply a fresh internal preview inside a single enclosing event."""
        c, row = self._session, self._active()
        if c.turns._span and not c.turns._stepping:
            raise ValueError("advance the active instruction together with its costs")
        if not point.duration:
            raise ValueError("settle the present, answer a pause or end the interval")
        site = c.atlas.position(row.body)
        c.harvest._present(row.body, site)
        if (c.people.owner(row.body) != row.person or c.atlas.place(site).world != row.world):
            raise ValueError("reconsider the order after a change of body or world")
        local = c.reading(row.world)
        c._advance(point.duration)
        self._spans[self._current] = replace(row, elapsed=row.elapsed + point.local - local)

    def walk(self, *, until=None):
        """Yield each boundary once. The caller settles all due questions before the next step."""
        key = self._current
        cap = self._active().until if until is None else minutes(until)
        while self._current == key:
            point = self.preview(until=cap)
            if point.duration:
                point = self.step(until=cap)
            elif not point.due:
                return
            pending = {k: self.next_at(k) for k in point.due}
            yield point
            if self._current != key:
                return
            if any(self.next_at(k) == at for k, at in pending.items()):
                raise ValueError("settle every question at this instant before continuing")

    def _replay(self, event):
        match event:
            case ["schedule", key, dict() as data]:
                fields = dict(data)
                for field in ("at", "period", "through"):
                    fields[field] = _exact(fields[field])
                self.schedule(key, Turning(**fields))
            case ["withdraw", key, reason]:
                self.withdraw(key, reason=reason)
            case ["resolve", key, at, outcome, interrupt]:
                if self.next_at(key) != _exact(at):
                    raise ValueError("unexpected occurrence")
                self.resolve(key, outcome, interrupt=interrupt)
            case ["begin", key, body, until, activity, limits, interrupt_for]:
                self.begin(key, body, _exact(until), activity=activity, limits=limits,
                           interrupt_for=interrupt_for)
            case ["resume", answer]:
                self.resume(answer)
            case ["end", reason]:
                self.end(reason)
            case ["step", until, when, due]:
                expected = self.preview(until=_exact(until))
                if expected.when != _exact(when) or list(expected.due) != due:
                    raise ValueError("different boundary on replay")
                self.step(until=_exact(until))
            case _:
                raise ValueError("unknown interval event")
