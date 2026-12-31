"""Scale VIII.12–14. Population estimates, mixed armies and field formations.

A resident count can suggest how many posts a country funds. Only a field roll
and actual commitments can put people at a crossing on the day of a flood.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from fractions import Fraction
from math import ceil, floor
from types import MappingProxyType

from .census import Count
from .channels import _costs
from .geography import label
from .harvest import _count
from .realms import REALMS, realm
from .routes import minutes
from .training import _distinct


@dataclass(frozen=True, slots=True)
class MilitaryEstimate:
    """Standing and reserve posts are disjoint. Rounded bounds can overlap."""

    standing: Count
    reserves: Count
    total: Count


# Fractions of usual residents, standing first and additional trained reserves second.
MILITARY_RATES = MappingProxyType({
    key: ((Fraction(a, 1000), Fraction(b, 1000)), (Fraction(d, 1000), Fraction(e, 1000)))
    for key, a, b, d, e in (
        ("typical", 3, 10, 10, 30),
        ("example", 5, 5, 15, 15),
        ("commercial", 1, 3, 5, 10),
        ("agricultural", 3, 7, 10, 20),
        ("expansionist", 7, 15, 20, 40),
        ("militarised", 10, 30, 30, 70),
        ("frontier", 20, 50, 50, 150),
    )
})


def military(residents: int | Count, profile="typical") -> MilitaryEstimate:
    """Round outwards once per comparison, even on a very small uncertain roll."""
    population = residents if isinstance(residents, Count) else Count(residents)
    standing, reserves = MILITARY_RATES[label(profile)]

    def bounds(low, high):
        return Count(floor(population.low * low), ceil(population.high * high))

    return MilitaryEstimate(bounds(*standing), bounds(*reserves),
                            bounds(standing[0] + reserves[0], standing[1] + reserves[1]))


def military_roll(c, series, profile="typical") -> MilitaryEstimate:
    """Use a linked Scale IV roll. Visitors and day traffic confer no extra posts."""
    observation = c.population.report(series)
    if not c.cosmos.supported(c.atlas.place(observation.record.place).world):
        raise ValueError("restore support before planning a new levy")
    return military(observation.residents, profile)


@dataclass(frozen=True, slots=True)
class ArmyRoll:
    """An aggregate of serving personnel by current realm. Omitted upper ranks are zero."""

    conventional: int
    ranks: tuple[int, ...]

    def __post_init__(self):
        _count(self.conventional, zero=True)
        ranks = tuple(_count(n, zero=True) for n in self.ranks)
        if len(ranks) > len(REALMS):
            raise ValueError("give one count per cultivation realm")
        object.__setattr__(self, "ranks", ranks + (0,) * (len(REALMS) - len(ranks)))

    @property
    def cultivators(self):
        return sum(self.ranks)

    @property
    def total(self):
        return self.conventional + self.cultivators

    def at_least(self, rank):
        return sum(self.ranks[realm(rank).rank - 1:])

    def groups(self, needed, *, minimum=1):
        """Numerical ceiling for disjoint teams before skill, consent or travel."""
        return self.at_least(minimum) // _count(needed)


KINGDOM_ARMY = ArmyRoll(120_000, (22_000, 6_000, 1_700, 270, 27, 3))


@dataclass(frozen=True, slots=True)
class FormationScale:
    name: str
    participants: Count | None
    scope: str


FORMATIONS = (
    FormationScale("Small cooperative formation", Count(3, 12),
                   "Reinforcement or a specialised technique"),
    FormationScale("Martial formation", Count(10, 50), "Coordinated defence or concentrated attack"),
    FormationScale("Established spiritual formation", Count(50, 500), "Estate protection"),
    FormationScale("Great battle formation", Count(500, 5_000), "Battlefield effects"),
    FormationScale("City protection", None, "Hundreds to tens of thousands with infrastructure"),
    FormationScale("National spiritual network", None, "Thousands to millions"),
    FormationScale("Continental grand formation", None, "Numerous institutions"),
    FormationScale("World protection", None, "Multiple extraordinary powers"),
)


@dataclass(frozen=True, slots=True)
class Formation:
    """The named practitioners are already included in the local roll totals."""

    present: int
    available: int
    needed: int
    ready: tuple[str, ...]
    blocked: tuple[tuple[str, str], ...]

    @property
    def shortfall(self):
        return max(0, self.needed - len(self.ready))


def formation(c, objective, duties, *, needed, function, until, minimum=1, costs=None):
    """Check a particular working through an absolute reference minute.

    Supply the keeper's mapping from stable roll marks to individual people.
    Each must already be serving on this specific task at the objective site.
    A single practitioner can be checked with one station. No rank converts
    into a number of soldiers. A filled formation still needs a GM ruling.
    """
    task = c.forces.objective(objective)
    needed, function, until = _count(needed), label(function), minutes(until)
    rank, costs = realm(minimum).rank, _costs(costs)
    if not isinstance(duties, Mapping):
        raise TypeError("supply roll marks mapped to people")
    marks, people = _distinct(duties.keys()), _distinct(duties.values())
    if until <= c.now or not c.cosmos.supported(c.atlas.place(task.place).world):
        raise ValueError("select a future end and a supported field")
    present, available = set(), set()
    for command in task.commands:
        present.update(c.forces.present(command, task.place))
        available.update(c.forces.present(command, task.place, ready=True))
    ready, blocked = [], []
    for mark, person in zip(marks, people):
        c.people.person(person)
        duty = c.forces.attending(person)
        if mark not in available:
            reason = "unavailable on the local roll"
        elif not duty or duty.place != task.place or duty.feat != function or duty.until < until:
            reason = "no matching field duty through the required time"
        else:
            try:
                if c.progression.get(person).rank < rank:
                    raise ValueError("current attainment below the requirement")
                end = c.progression.available_until(person, function)
                if end is not None and end < until:
                    raise ValueError("the borrowed function expires too soon")
                c.endurance.require(duty.body, function)
                c.reserves.check(duty.body, costs)
            except KeyError:
                reason = "missing attainment or reserve"
            except ValueError as exc:
                reason = str(exc)
            else:
                ready.append(person)
                continue
        blocked.append((person, reason))
    return Formation(len(present), len(available), needed, tuple(ready), tuple(blocked))


def invoke_formation(c, objective, duties, *, needed, function, until, costs,
                     answer, reason, consequence, minimum=1):
    """Pay each selected actor's activation cost and record the adjudicated outcome.

    Check everyone before charging anyone. The acting bodies are distinct.
    Continuing effort and the passage of time remain separate decisions.
    """
    objective, answer, reason, consequence = map(label, (objective, answer, reason, consequence))
    function, until, minimum = label(function), minutes(until), realm(minimum).rank
    costs = _costs(costs)
    plan = formation(c, objective, duties, needed=needed, function=function,
                     until=until, minimum=minimum, costs=costs)
    if plan.blocked or len(plan.ready) != needed or not any(costs.values()):
        raise ValueError("select exactly the required participants and a positive activation cost")
    for person in plan.ready:
        body = c.forces.attending(person).body
        c.reserves._spend(body, costs, reason=f"{objective} · {function} · {reason}")
    turn = c.forces._assess(objective, answer, reason, consequence)
    c.organisations._log("formation", objective, dict(duties), needed, function, until,
                         minimum, costs, answer, reason, consequence)
    return turn
