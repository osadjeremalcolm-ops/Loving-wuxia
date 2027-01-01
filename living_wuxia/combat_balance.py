"""Compare simultaneous combat costs before committing a campaign clock.

A budget measures the stores and functions a chosen pace can draw on. The
actual scene may stop earlier. Its clock and consequences belong to the
interval and endurance books, never to a second combat clock.
"""

from dataclasses import dataclass, replace
from fractions import Fraction

from .directions import Clause
from .endurance import Pace
from .rulings import _normal
from .tempo import CombatPace, preview_tempo, sustain_tempo
from .turn_checks import Attempt
from .turns import Step


@dataclass(frozen=True, slots=True)
class Supply:
    """One store, at its own pace, without limits imposed by other stores."""

    pace: Pace
    amount: Fraction
    local_minutes: Fraction | None

    @property
    def draw_per_minute(self):
        return self.pace.draw / self.pace.per

    @property
    def restore_per_minute(self):
        return self.pace.restore / self.pace.per


@dataclass(frozen=True, slots=True)
class CombatBudget:
    """Reference minutes until the first physical limit and all simultaneous causes.

    None means no finite limit from these flows under current conditions.
    A limit names (body, pool, "reserve" or "support").
    """

    duration: Fraction | None
    limits: tuple[tuple[str, str, str], ...]
    stores: tuple[Supply, ...]


class CombatBalance:
    def __init__(self, session):
        self._session = session

    def budget(self, *paces: CombatPace | Pace) -> CombatBudget:
        """Private estimate, also available outside a delegated interval."""
        c = self._session
        if not paces or any(not isinstance(p, (CombatPace, Pace)) for p in paces):
            raise ValueError("give at least one pace")
        if len({(p.body, p.pool) for p in paces}) != len(paces):
            raise ValueError("combine concurrent demands on each pool")
        rates, deadlines, stores = c._rates(), {}, []
        for p in paces:
            expiry = None
            if isinstance(p, CombatPace):
                p, expiry = p._resolve(c)
            pool, world = c.endurance._supply(p)
            rate = rates[world]
            constraints = {}
            if p.draw > p.restore:
                constraints["reserve"] = pool.amount * p.per / (p.draw - p.restore)
            if p.pool == "qi" and c.renewal_flow.connected(p.body):
                supply = c.renewal_flow.status(p.body)
                draw = p.draw / (60 * p.per)
                limit = supply.exhaustion(pool.amount, draw)
                if limit is not None:
                    constraints["reserve"] = limit / 60
                else:
                    constraints.pop("reserve", None)
            if expiry is not None:
                constraints["support"] = (expiry - c.now) * rate
            for cause, local in constraints.items():
                deadlines[p.body, p.pool, cause] = local / rate
            stores.append(Supply(p, pool.amount, min(constraints.values(), default=None)))
        duration = min(deadlines.values(), default=None)
        limits = tuple(key for key, delay in deadlines.items() if delay == duration)
        return CombatBudget(duration, limits, tuple(stores))

    def preview(self, *paces, until=None):
        """At an open interval include the next intervention and the agreed end."""
        return preview_tempo(self._session, *paces, until=until)

    def exert(self, key, *paces, reason, until=None):
        """Reassess live support and spend for the elapsed part of this interval."""
        return sustain_tempo(self._session, key, *paces, reason=reason, until=until)

    def guard(self, body, intensity="intense", *, benchmark=None) -> Step:
        """One local minute of solo guard, charged in quarter-minute cycles.

        Use the conservative endpoint of Scale VI when the calendar permits.
        Before Body Tempering these particular footwork drills use a local
        three or fifteen minute baseline. The keeper can give a demonstrated
        duration for any body. This exercise alone proves no advancement.
        """
        c = self._session
        owner = c.people.owner(body)
        rank = c.progression.get(owner).rank
        if benchmark is None:
            benchmark = "low" if rank else (3 if intensity == "intense" else 15)
        method = CombatPace(body, "stamina", intensity, cycle=Fraction(1, 4),
                            use="guard", benchmark=benchmark)
        pace, _ = method._resolve(c)
        pace = replace(pace, uses=("guard", "practice"))
        store, = self.budget(pace).stores
        if store.local_minutes < 1:
            raise ValueError("rest before attempting another full minute of guard")

        if intensity == "intense":
            goal = "Close the guard after each rapid change of direction for one minute."
            result = "You turn at each imagined attack, drawing your guard back on the same beat."
        else:
            goal = "Keep a steady guard through one minute of measured steps."
            result = "One slow step follows another. You change the lead without dropping your guard."
        last = c.rulings._last.get((owner, _normal(goal)))
        changed = f"A fresh minute begins with {store.amount} stamina." if last else None
        action = Attempt(goal, result, site=c.atlas.position(body), follows=last, changed=changed,
                         basis="An unopposed drill with room to move and stamina for the full minute.")
        return Step(Clause("act", goal), action, duration=1, paces=(pace,))
