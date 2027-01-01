"""Accrue a body's one chosen recovery method and surveyed inner springs on real clocks.

The opening state of a clock segment determines the rates. A linked effort on
the same reserve owns its net balance, so recovery can support continuous work
even when the store is full. No tick loop or separate passage of time.
"""

from contextlib import contextmanager
from dataclasses import dataclass, replace
from fractions import Fraction

from .geography import label
from .reserves import _exact
from .routes import minutes
from .training import _distinct


@dataclass(frozen=True, slots=True)
class Spring:
    world: str
    place: str
    per_km2: Fraction
    capacity: Fraction
    needs: tuple[str, ...]
    farm: str
    evidence: str
    stock: Fraction = Fraction()
    produced: Fraction = Fraction()
    drawn: Fraction = Fraction()
    overflow: Fraction = Fraction()


@dataclass(frozen=True, slots=True)
class Connection:
    body: str
    owner: str
    form: int
    rank: int
    lot: str
    spring: str
    efficiency: Fraction
    evidence: str


@dataclass(frozen=True, slots=True)
class Supply:
    """Rate and production in refined qi per receiving body's local second."""

    rate: Fraction
    stock: Fraction | None = None
    production: Fraction = Fraction()
    issue: str = ""

    def available(self, seconds):
        seconds = minutes(seconds, "seconds")
        total = self.rate * seconds
        if self.stock is not None:
            total = min(total, self.stock + seconds * self.production)
        return total

    def exhaustion(self, balance, draw):
        """Local seconds to exhaustion. None means the current source can keep up."""
        limits = []
        if draw > self.rate:
            limits.append(balance / (draw - self.rate))
        if self.stock is not None and draw > self.production:
            limits.append((balance + self.stock) / (draw - self.production))
        return min(limits, default=None)

    def cover(self, balance, draw, limit):
        end = self.exhaustion(balance, draw)
        return limit if end is None else min(limit, end)


@dataclass(frozen=True, slots=True)
class Transfer:
    when: Fraction
    source: Connection
    seconds: Fraction
    consumed: Fraction
    received: Fraction


class RenewalFlow:
    def __init__(self, session):
        self._session = session
        self._springs = {}
        self._sources = {}
        self._disconnected = {}
        self._history = {}
        self._effort = {}

    @property
    def active(self):
        return bool(self._springs or self._sources)

    def connected(self, body):
        return body in self._sources

    def last_disconnect(self, body):
        return self._disconnected.get(label(body), Fraction())

    def history(self, body):
        return tuple(self._history.get(label(body), ()))

    def _log(self, *args):
        self._session._journal.append(["renewal_flow", *args])

    def found(self, key, place, *, per_km2, capacity, evidence, needs=(), farm=""):
        """Establish one renewable spring on an existing disjoint inner plot.

        Rates describe indigenous production in raw qi per square kilometre
        per inner second, after the claims of residents. Prior time earns nothing.
        """
        c, key, place, evidence = self._session, label(key), label(place), label(evidence)
        if key in self._springs or any(s.place == place for s in self._springs.values()):
            raise ValueError("measure a new spring on a separate plot")
        rate = minutes(per_km2, "rate", positive=True)
        cap = minutes(capacity, "capacity", positive=True)
        world = c.atlas.place(place).world
        farm = label(farm) if farm != "" else ""
        s = Spring(world, place, rate, cap, _distinct(needs), farm, evidence)
        if not self._rate(s):
            raise ValueError("identify a supported, surveyed plot with the required habitat")
        self._springs[key] = s
        self._log("found", key, place, rate, cap, evidence, s.needs, farm)
        return s

    def spring(self, key):
        return self._springs[label(key)]

    def production(self, key):
        """Live raw production per inner second."""
        return self._rate(self.spring(key))

    def _rate(self, s):
        c = self._session
        if not c.cosmos.supported(s.world):
            return Fraction()
        history = c.interiors.habitat_history(s.place)
        habitat = history[-1].habitat.conditions if history else ()
        if not set(s.needs) <= set(habitat):
            return Fraction()
        area = c.inner_worlds.plot(s.world, s.place)
        if s.farm:
            try:
                f = c.inner_worlds.farm(s.farm)
                c.inner_worlds._check_farm(s.world, f)
            except (KeyError, ValueError):
                return Fraction()
            if (f.crop.place != s.place or not set(f.needs) <= set(habitat)
                    or not set(f.laws) <= set(c.interiors.local_laws(s.place))):
                return Fraction()
            area = f.km2_per_bed * f.crop.beds
        survey = c.inner_worlds.get(s.world)
        # A formed core closes one extra quarter of the ordinary cycle.
        # A present, conscious World Spirit can tend a second quarter.
        core = survey.rank >= 8
        state = c.interiors.get(s.world)
        spirits = state.profile.spirits
        attending = (survey.rank >= 9 and any(
            c.people.experience(who).state == "active" and
            any(c.people.owner(b) == who for b in c.people.bodies_in(s.world))
            for who in spirits))
        # A wound to the host world's foundations affects new production.
        # A released world and the stock already banked retain their own fates.
        health = 100
        if state.host:
            keeper = c.people.experience(state.host)
            body = keeper.clock_body
            if keeper.state != "ended" and c.integrity.tracked(body):
                score = c.integrity.assess(body).inner_world
                health = 100 if score is None else score
        return s.per_km2 * area * Fraction((4 + core + attending) * health, 400)

    def connect(self, body, *, evidence, lot="", spring="", efficiency=1):
        """Choose a natural cycle, a real intake lot, or a spring in a held world."""
        c, body, evidence = self._session, label(body), label(evidence)
        lot = label(lot) if lot != "" else ""
        spring = label(spring) if spring != "" else ""
        efficiency = minutes(efficiency, "efficiency", positive=True)
        if (body in self._sources or (lot and spring) or efficiency > 1
                or (spring and any(x.spring == spring for x in self._sources.values()))):
            raise ValueError("use a single free connection and a yield no greater than one")
        owner = c.people.owner(body)
        x = Connection(body, owner, len(c.people.body_history(body)),
                       c.progression.get(owner).rank, lot, spring, efficiency, evidence)
        status = self._supply(x)
        if not status.rate or lot and not status.stock:
            raise ValueError("the selected source is exhausted or blocked")
        self._sources[body] = x
        self._log("connect", body, evidence, lot, spring, efficiency)
        return status

    def disconnect(self, body, *, reason):
        body, reason = label(body), label(reason)
        del self._sources[body]
        self._disconnected[body] = self._session.now
        self._log("disconnect", body, reason)

    def _supply(self, link):
        c, b = self._session, link.body
        if (c.people.owner(b) != link.owner or len(c.people.body_history(b)) != link.form
                or not c.energy.tracked(b) or c.reserves.get(b, "qi").innate):
            raise ValueError("review the recipient's form and current reserve")
        site = c.atlas.place(c.atlas.position(b)).world
        if not c.cosmos.supported(site):
            raise ValueError("the recipient has lost local support")
        uses = ("refine", "circulate", "recover", "absorb" if link.spring or link.lot
                else "regenerate")
        c.endurance.require(b, *uses)
        if c.progression.sealed(link.owner, *uses):
            raise ValueError("the recovery method is sealed")
        for key, care in c.integrity._care.items():
            if care.patient == b and care.lot and c.arts.active(key):
                remedy = c.integrity._refills[c.arts.get(key).ability]
                if remedy.pool == "qi" or care.lot == link.lot:
                    raise ValueError("resolve the paid refinement first")
        profile = c.energy.profile(b)
        if profile.rank < link.rank:
            raise ValueError("review the recovery method after regression")
        factor = link.efficiency
        absorption = min(profile.absorption_per_second, profile.circulation)
        if link.spring:
            source = self.spring(link.spring)
            if (profile.rank < 6 or c.interiors.get(source.world).host != link.owner
                    or not c.cosmos.supported(source.world)):
                raise ValueError("the inner spring needs its living keeper")
            c.endurance.require(b, "inner world")
            health = c.integrity.assess(b).inner_world
            if not health:
                raise ValueError("restore the world connection before drawing")
            rate = absorption * Fraction(health, 100)
            incoming = self._rate(source) * c.ratio(site, source.world)
            return Supply(rate * factor, source.stock * factor, incoming * factor)
        if link.lot:
            return Supply(absorption * factor,
                          c.reserves.remaining(b, link.lot) * factor)
        return Supply(min(profile.regeneration_per_second, profile.circulation) * factor)

    def status(self, body):
        link = self._sources.get(label(body))
        if not link:
            return Supply(Fraction(), issue="No supported cycle selected")
        try:
            return self._supply(link)
        except (KeyError, ValueError) as exc:
            # Losing a supply cannot freeze the entire campaign's clocks.
            return Supply(Fraction(), issue=str(exc))

    def brief(self, body):
        """Only for the GM. A theoretical rate is separate from a working source."""
        c, body = self._session, label(body)
        if self.connected(body):
            x, supply = self._sources[body], self.status(body)
            name = x.lot or x.spring or "internal circulation"
            if supply.issue:
                yield f"Recovery · {name} · {supply.issue}"
            else:
                immediate = self.recovery(body, 1)
                yield (f"Recovery · {name} · {supply.rate} qi/s limit · "
                       f"{immediate} qi available in the next undisturbed second")
        if self._springs:
            person = c.people.owner(body)
            for key, s in self._springs.items():
                if c.interiors.get(s.world).host == person:
                    yield (f"Spring · {key} · {s.stock}/{s.capacity} · "
                           f"{self.production(key)} raw qi per inner second")

    def recovery(self, body, seconds, *, drawn=0):
        """Net recovery available during continuous draw. Never includes a later strike."""
        seconds = minutes(seconds, "seconds")
        drawn = minutes(drawn, "continuous draw")
        if not self.connected(body):
            return Fraction()
        current = self._session.reserves.get(body, "qi")
        return min(current.capacity - current.amount + drawn, self.status(body).available(seconds))

    @contextmanager
    def _sustaining(self, flows):
        self._effort = {f.pace.body: f.drawn for f in flows if f.pace.pool == "qi"}
        try:
            yield
        finally:
            self._effort = {}

    def _preview(self, elapsed):
        """Freeze the opening state. Each period ends at the next adjudication."""
        if not self.active:
            return None
        c = self._session
        created = {k: self._rate(s) * elapsed[s.world] * 60 for k, s in self._springs.items()}
        moves = {}
        for body, link in self._sources.items():
            supply = self.status(body)
            if not supply.rate:
                continue
            seconds = elapsed[c.atlas.place(c.atlas.position(body)).world] * 60
            store = c.reserves.get(body, "qi")
            gap = store.capacity - store.amount + self._effort.get(body, 0)
            accepted = min(gap, supply.available(seconds))
            if accepted:
                spent = accepted / link.efficiency if link.spring or link.lot else Fraction()
                moves[body] = seconds, accepted, spent
        return created, moves

    def _advance(self, elapsed, renewal=None):
        """Settle the enclosing clock event without duplicating reserve journal events."""
        if not self.active:
            return
        c = self._session
        created, moves = renewal if renewal is not None else self._preview(elapsed)
        used = {}
        for body, (seconds, received, consumed) in moves.items():
            x = self._sources[body]
            if x.spring:
                used[x.spring] = consumed
            if x.lot:
                packet = c.reserves.source(body, x.lot)
                c.reserves._lots[body, x.lot] = replace(packet, remaining=packet.remaining - consumed)
            if body not in self._effort:
                c.reserves._credit(body, "qi", "renewal", received, x.evidence,
                                   lot=x.lot or None, consumed=consumed)
            self._history.setdefault(body, []).append(
                Transfer(c.now, x, seconds, consumed, received))
        for key, amount in created.items():
            s = self._springs[key]
            spent = used.get(key, Fraction())
            total = s.stock + amount - spent
            self._springs[key] = replace(s, stock=min(total, s.capacity),
                                         produced=s.produced + amount, drawn=s.drawn + spent,
                                         overflow=s.overflow + max(0, total - s.capacity))

    def _replay(self, event):
        match event:
            case ["found", key, place, rate, cap, why, needs, farm]:
                self.found(key, place, per_km2=_exact(rate), capacity=_exact(cap),
                           evidence=why, needs=needs, farm=farm)
            case ["connect", body, why, lot, spring, efficiency]:
                self.connect(body, evidence=why, lot=lot, spring=spring,
                             efficiency=_exact(efficiency))
            case ["disconnect", body, reason]:
                self.disconnect(body, reason=reason)
            case _:
                raise ValueError("unknown recovery event")
