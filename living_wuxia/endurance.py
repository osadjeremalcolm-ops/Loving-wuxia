"""XVII.8–10. Continuous effort and evidence of a loss of function.

The GM establishes the work, rates and cause. The interval and reserve books
own time and balances. A single event reaches the first relevant boundary.
"""

from dataclasses import asdict, dataclass
from fractions import Fraction

from .geography import Number, _fields, label
from .intervals import Boundary
from .reserves import _exact
from .routes import minutes
from .training import _distinct


@dataclass(frozen=True, slots=True)
class Pace:
    """Simultaneous, constant quantities per demonstrated cycle of local minutes."""

    body: str
    pool: str
    per: Number
    draw: Number = 0
    restore: Number = 0
    uses: tuple[str, ...] = ()
    consequence: str | None = None
    support_world: str | None = None

    def __post_init__(self):
        _fields(self, required=("body", "pool"))
        object.__setattr__(self, "uses", _distinct(self.uses))
        for name in ("per", "draw", "restore"):
            value = minutes(getattr(self, name), name, positive=name == "per")
            object.__setattr__(self, name, value)
        if not self.draw and not self.restore:
            raise ValueError("supply a draw, recovery or both")
        if self.support_world is not None:
            object.__setattr__(self, "support_world", label(self.support_world))
        if self.consequence is not None:
            if not self.draw:
                raise ValueError("a spending consequence requires a draw")
            object.__setattr__(self, "consequence", label(self.consequence))


@dataclass(frozen=True, slots=True)
class Flow:
    pace: Pace
    elapsed: Fraction
    before: Fraction
    drawn: Fraction
    restored: Fraction
    after: Fraction

    @property
    def overflow(self):
        return self.before + self.restored - self.drawn - self.after


@dataclass(frozen=True, slots=True)
class Effort:
    boundary: Boundary
    flows: tuple[Flow, ...]

    @property
    def depleted(self):
        """All limiting stores at once. An exactly supported stream can run at zero."""
        return tuple((f.pace.body, f.pace.pool) for f in self.flows
                     if not f.after and f.pace.draw > f.pace.restore
                     and (not f.elapsed or f.drawn > f.restored))


@dataclass(frozen=True, slots=True)
class Injury:
    """Keeper's evidence. A visible sign can be disclosed separately from its cause."""

    site: str
    sign: str
    cause: str
    function: str
    danger: str
    care: str
    review: str
    blocked: tuple[str, ...] = ()

    def __post_init__(self):
        _fields(self, required=("site", "sign", "cause", "function", "danger", "care", "review"))
        object.__setattr__(self, "blocked", _distinct(self.blocked))


@dataclass(frozen=True, slots=True)
class Assessment:
    when: Fraction
    injury: Injury | None
    evidence: str


class Endurance:
    def __init__(self, session):
        self._session = session
        self._injuries = {}
        self._efforts = {}

    def _log(self, *event):
        self._session._journal.append(["endurance", *event])

    def injure(self, body, key, injury: Injury, *, evidence):
        """Keep one incident on file through every later assessment."""
        body, key = self._session.reserves._body(body), label(key)
        if (body, key) in self._injuries or not isinstance(injury, Injury):
            raise ValueError("supply a fresh injury and its state")
        row = Assessment(self._session.now, injury, label(evidence))
        self._injuries[body, key] = [row]
        self._log("injure", body, key, asdict(injury), row.evidence)
        return row

    def history(self, body, key) -> tuple[Assessment, ...]:
        return tuple(self._injuries[label(body), label(key)])

    def reassess(self, body, key, injury: Injury | None, *, evidence):
        """Supply a revised condition or explicitly clear it with new evidence."""
        body, key = self._session.reserves._body(body), label(key)
        if injury is not None and not isinstance(injury, Injury):
            raise TypeError("expected an injury or explicit clearance")
        past = self._injuries[body, key]
        if past[-1].injury is None:
            raise ValueError("the condition was already cleared")
        if injury is None and self._session.dao.obstruction(self._session.people.owner(body), key):
            raise ValueError("cleanse the Dao scar before clearing the wound")
        row = Assessment(self._session.now, injury, label(evidence))
        integrity = self._session.integrity
        prior = integrity.assess(body).blocked if injury is None and integrity.tracked(body) else ()
        past.append(row)
        if prior:
            integrity._record_relief(body, prior)
        self._log("review", body, key, asdict(injury) if injury else None, row.evidence)
        return row

    def active(self, body) -> dict[str, Injury]:
        body = label(body)
        return {key: rows[-1].injury for (who, key), rows in self._injuries.items()
                if who == body and rows[-1].injury is not None}

    def require(self, body, *uses):
        """Named uses require voluntary control. Passive flows can omit uses."""
        body = self._session.reserves._body(body)
        uses = _distinct(uses)
        if uses:
            self._session.incarnations.ready(body, *uses)
        people = self._session.people
        if uses and not people._active(people.owner(body)).mind.can_direct(body):
            raise ValueError("the body cannot perform this deliberately")
        for key, injury in self.active(body).items():
            if set(injury.blocked).intersection(uses):
                raise ValueError(f"{key} prevents this use. {injury.function}")
        if self._session.integrity.tracked(body):
            self._session.integrity.require(body, *uses)

    def usable_since(self, body, *uses):
        """Earliest uninterrupted use in this form, including clearance of old injuries."""
        self.require(body, *uses)
        c = self._session
        since = max(c.people.active_since(c.people.owner(body), body=body),
                    c.people.body_history(body)[-1].when)
        for (who, _), rows in self._injuries.items():
            if who != body:
                continue
            for old, new in zip(reversed(rows[:-1]), reversed(rows[1:])):
                if new.when <= since:
                    break
                if old.injury and set(old.injury.blocked).intersection(uses):
                    since = new.when
                    break
        if c.integrity.tracked(body):
            since = max(since, c.integrity._released_since(body, uses))
        return since

    def get(self, key) -> Effort:
        return self._efforts[label(key)]

    def _supply(self, p):
        """Check an effort against its live source, even before an interval opens."""
        c = self._session
        self.require(p.body, *p.uses)
        world = c.atlas.place(c.atlas.position(p.body)).world
        if not c.interiors.active(world):
            raise ValueError("the place has been lost")
        if p.support_world is not None and not c.cosmos.supported(p.support_world):
            raise ValueError("the effort has lost its supporting world")
        pool = c.reserves.get(p.body, p.pool)
        if p.draw > pool.outlet:
            raise ValueError("gross draw per cycle exceeds the outlet")
        if p.pool == "qi" and c.integrity.tracked(p.body):
            c.integrity.check(p.body, {"qi": p.draw})
        if p.pool == "qi" and c.energy.tracked(p.body):
            c.energy.check(p.body, {"qi": p.draw})
            if p.draw / (p.per * 60) > c.energy.profile(p.body).circulation:
                raise ValueError("the sustained draw exceeds qi circulation per second")
            if p.restore and c.renewal_flow.connected(p.body):
                raise ValueError("use either a measured recovery or the connected source")
        if p.draw and pool.innate and p.consequence is None:
            raise ValueError("spending innate essence needs an actual consequence")
        return pool, world

    def preview(self, *paces: Pace, until=None) -> Effort:
        """Stop at the first due question, depletion, shorter request or agreed end."""
        c = self._session
        span = c.intervals._active()
        point = c.intervals.preview(until=until)
        if not paces or not all(isinstance(p, Pace) for p in paces):
            raise ValueError("supply one or more steady efforts")
        if len({(p.body, p.pool) for p in paces}) != len(paces):
            raise ValueError("combine concurrent demands on each pool")
        rates = c._rates()
        delay = point.duration
        sources = []
        for p in paces:
            pool, world = self._supply(p)
            if p.pool == "qi" and c.renewal_flow.connected(p.body):
                supply = c.renewal_flow.status(p.body)
                seconds = 60 * rates[world]
                delay = supply.cover(pool.amount, p.draw / (60 * p.per), delay * seconds) / seconds
            elif p.draw > p.restore:
                cover = pool.amount * p.per / (p.draw - p.restore)
                delay = min(delay, cover / rates[world])
            sources.append((p, pool, rates[world]))
        if delay < point.duration:
            # This limit is strictly earlier than every pending question and the endpoint.
            local = c.reading(span.world) + delay * rates[span.world]
            point = Boundary(c.now + delay, delay, local, (), False)
        flows = []
        for p, pool, rate in sources:
            elapsed = rate * delay
            drawn = p.draw * elapsed / p.per
            restored = p.restore * elapsed / p.per
            if p.pool == "qi" and c.renewal_flow.connected(p.body):
                restored = c.renewal_flow.recovery(p.body, elapsed * 60, drawn=drawn)
            after = min(pool.capacity, pool.amount + restored - drawn)
            flows.append(Flow(p, elapsed, pool.amount, drawn, restored, after))
        return Effort(point, tuple(flows))

    def step(self, key, *paces: Pace, reason, until=None) -> Effort:
        """Commit every supply and demand for the same instant, once."""
        c = self._session
        key, reason = label(key), label(reason)
        if key in self._efforts:
            raise ValueError("that effort was already accounted for")
        until = c.intervals._active().until if until is None else minutes(until)
        result = self.preview(*paces, until=until)
        point = result.boundary
        if not point.duration:
            raise ValueError("settle the present or change the means before proceeding")
        with c.renewal_flow._sustaining(result.flows):
            c.intervals._step(point)
        for flow in result.flows:
            p = flow.pace
            c.reserves._sustain(p.body, p.pool, flow.drawn, flow.restored, reason, p.consequence)
        self._efforts[key] = result
        # Preserve the exact event shape for efforts without an external source.
        records = [asdict(p) for p in paces]
        for row in records:
            if row["support_world"] is None:
                del row["support_world"]
        self._log("step", key, records, reason, until, point.when, point.due)
        return result

    def _replay(self, event):
        match event:
            case ["injure", body, key, dict() as state, evidence]:
                self.injure(body, key, Injury(**state), evidence=evidence)
            case ["review", body, key, state, evidence]:
                injury = None if state is None else Injury(**state)
                self.reassess(body, key, injury, evidence=evidence)
            case ["step", key, list() as data, reason, until, when, list() as due]:
                paces = []
                for fields in data:
                    if not isinstance(fields, dict):
                        raise ValueError("expected a pace")
                    row = dict(fields)
                    for name in ("per", "draw", "restore"):
                        row[name] = _exact(row[name])
                    paces.append(Pace(**row))
                result = self.step(key, *paces, reason=reason, until=_exact(until))
                if result.boundary.when != _exact(when) or list(result.boundary.due) != due:
                    raise ValueError("different effort boundary on replay")
            case _:
                raise ValueError("unknown endurance event")
