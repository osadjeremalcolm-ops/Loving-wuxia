"""X.4 and X.13. Preserve the particular observation even when its premise changes."""

from dataclasses import asdict, dataclass, replace
from fractions import Fraction

from .channels import _number
from .geography import _labels, label
from .identity import _Record
from .routes import minutes


@dataclass(frozen=True, slots=True)
class Reading(_Record):
    """Sources are ultimate witnesses or records, including shared hidden origins."""

    question: str
    method: str
    observation: str
    interpretation: str
    sources: tuple[str, ...]
    conditions: tuple[str, ...]
    limits: str
    detectable_by: str
    price: str
    fixed: bool = False

    def __post_init__(self):
        _Record.__post_init__(self)
        if not self.sources:
            raise ValueError("identify what the reading actually drew on")


@dataclass(frozen=True, slots=True)
class Intervention:
    when: Fraction
    local: Fraction
    condition: str
    change: str


@dataclass(frozen=True, slots=True)
class Divination:
    when: Fraction
    local: Fraction
    until: Fraction
    place: str
    person: str
    body: str
    reading: Reading
    costs: tuple[tuple[str, Fraction], ...]
    interventions: tuple[Intervention, ...] = ()


class Readings:
    def __init__(self, session):
        self._session = session
        self._casts: dict[str, Divination] = {}

    def cast(self, key: str, body: str, reading: Reading, *, horizon, costs=None,
             consequence=None) -> Divination:
        """Horizon in minutes on the clock at the place of observation.

        The GM supplies the witnessed sign, even a blank. The keeper's account
        of the sources is never automatically transmitted to anyone.
        """
        key, body = label(key), label(body)
        if key in self._casts or not isinstance(reading, Reading):
            raise ValueError("use a fresh key and a Reading")
        horizon = minutes(horizon, "horizon", positive=True)
        c = self._session
        person = c.people.owner(body)
        c.people._check_travel(body)
        place = c.atlas.position(body)
        world = c.atlas.place(place).world
        if not c.interiors.active(world):
            raise ValueError("the site no longer exists")
        local = c.reading(world)
        _, paid, _, toll = c.reserves._spend(body, {} if costs is None else costs,
                                              reason=reading.price, consequence=consequence)
        item = Divination(c.now, local, local + horizon, place, person, body,
                          reading, tuple(paid.items()))
        self._casts[key] = item
        c._journal.append(["reading", "cast", key, body, asdict(reading), horizon, paid, toll])
        return item

    def get(self, key: str) -> Divination:
        return self._casts[label(key)]

    def sources(self, keys) -> tuple[str, ...]:
        """Count a common root once. Distinct sources can still be mistaken."""
        return tuple(dict.fromkeys(source for key in _labels(keys)
                                   for source in self.get(key).reading.sources))

    def _local(self, cast):
        c = self._session
        return c.reading(c.atlas.place(cast.place).world)

    def current(self, key: str) -> bool:
        """Within horizon with premises intact, or a fixed image still within horizon."""
        cast = self.get(key)
        return self._local(cast) < cast.until and (cast.reading.fixed or not cast.interventions)

    def intervene(self, key: str, condition: str, *, change: str) -> Intervention:
        """Record the disruption of one premise. A fixed image can change in meaning."""
        key, condition, change = map(label, (key, condition, change))
        item = self.get(key)
        local = self._local(item)
        if (local >= item.until or condition not in item.reading.conditions
                or any(i.condition == condition for i in item.interventions)):
            raise ValueError("choose an outstanding premise within this reading's horizon")
        action = Intervention(self._session.now, local, condition, change)
        self._casts[key] = replace(item, interventions=item.interventions + (action,))
        self._session._journal.append(["reading", "intervene", key, condition, change])
        return action

    def _replay(self, event):
        match event:
            case ["cast", key, body, dict() as data, horizon, dict() as costs, consequence]:
                self.cast(key, body, Reading(**data), horizon=_number(horizon),
                          costs={k: _number(v) for k, v in costs.items()}, consequence=consequence)
            case ["intervene", key, condition, change]:
                self.intervene(key, condition, change=change)
            case _:
                raise ValueError("invalid reading event")
