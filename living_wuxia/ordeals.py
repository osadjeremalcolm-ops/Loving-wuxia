"""X.6–8. A keeper can settle a danger independently of a desired change."""

from dataclasses import asdict, dataclass
from fractions import Fraction

from .channels import _costs, _number
from .geography import Number, _fields, label
from .identity import _Record
from .routes import minutes
from .training import _distinct


@dataclass(frozen=True, slots=True)
class Ordeal(_Record):
    """A keeper's account of the onset, including facts the witnesses may misread."""

    place: str
    cause: str
    sign: str
    reach: str
    escalation: str
    remedy: str
    needs: tuple[str, ...] = ()
    aid: str = ""
    origin: str = ""
    duration: str = ""


@dataclass(frozen=True, slots=True)
class Hazard:
    """The deadline follows the clock of place, even if the threat follows a body."""

    name: str
    place: str
    threat: str
    exposed: tuple[str, ...] = ()
    due: Number | None = None
    follows: str = ""

    def __post_init__(self):
        _fields(self, required=("name", "place", "threat"), names=("exposed",))
        if self.due is not None:
            object.__setattr__(self, "due", minutes(self.due))
        if self.follows != "":
            object.__setattr__(self, "follows", label(self.follows))


@dataclass(frozen=True, slots=True)
class OrdealStep:
    step: str
    when: Fraction
    local: Fraction
    change: str
    basis: str
    hazards: tuple[Hazard, ...]
    missing: tuple[str, ...]
    effects: tuple[str, ...] = ()
    body: str | None = None
    costs: tuple[tuple[str, Fraction], ...] = ()
    outcome: str = "open"
    consequence: str | None = None


def _decode(items):
    if not isinstance(items, list):
        raise ValueError("expected a list of hazards")
    for data in items:
        if not isinstance(data, dict):
            raise ValueError("invalid hazard")
        due = data["due"]
        yield Hazard(**dict(data, due=_number(due) if due is not None else None))


class Ordeals:
    """History is private. Describe observations separately through the senses available."""

    def __init__(self, session):
        self._session = session
        self._profiles: dict[str, Ordeal] = {}
        self._history: dict[str, list[OrdealStep]] = {}

    def _log(self, *event):
        self._session._journal.append(["ordeal", *event])

    def _local(self, place):
        c = self._session
        return c.reading(c.atlas.place(place).world)

    def _validate(self, hazards):
        entries = tuple(hazards)
        for item in entries:
            if not isinstance(item, Hazard):
                raise TypeError("expected a Hazard")
            c = self._session
            if not c.interiors.active(c.atlas.place(item.place).world):
                raise ValueError("locate the danger in a surviving place")
            if item.follows:
                c.people.owner(item.follows)
        _distinct(item.name for item in entries)
        return entries

    def begin(self, key: str, ordeal: Ordeal, *, hazards=()) -> OrdealStep:
        key = label(key)
        if key in self._profiles or not isinstance(ordeal, Ordeal):
            raise ValueError("use a fresh key and an Ordeal")
        c = self._session
        if not c.interiors.active(c.atlas.place(ordeal.place).world):
            raise ValueError("the site has been lost")
        entries = self._validate(hazards)
        initial = OrdealStep("onset", c.now, self._local(ordeal.place), ordeal.sign,
                             ordeal.cause, entries, ordeal.needs)
        self._profiles[key] = ordeal
        self._history[key] = [initial]
        self._log("begin", key, asdict(ordeal), [asdict(h) for h in entries])
        return initial

    def profile(self, key: str) -> Ordeal:
        return self._profiles[label(key)]

    def get(self, key: str) -> OrdealStep:
        return self._history[label(key)][-1]

    def history(self, key: str) -> tuple[OrdealStep, ...]:
        return tuple(self._history[label(key)])

    def due(self, key: str) -> tuple[Hazard, ...]:
        """Thresholds reached. No harm is imposed or crossing awarded by a clock."""
        return tuple(h for h in self.get(key).hazards
                     if h.due is not None and self._local(h.place) >= h.due)

    def location(self, key: str, name: str) -> str:
        name = label(name)
        for hazard in self.get(key).hazards:
            if hazard.name == name:
                if hazard.follows:
                    return self._session.atlas.position(hazard.follows)
                return hazard.place
        raise KeyError(name)

    def turn(self, key: str, step: str, *, change: str, basis: str, clear=(), add=(),
             fulfil=(), lose=(), effects=(), body=None, costs=None, consequence=None,
             outcome="open") -> OrdealStep:
        """Apply a consequential change once. Replace an existing hazard by clearing
        and adding its name in the same step to describe transfer, reduction or delay.
        """
        key, step, change, basis = map(label, (key, step, change, basis))
        prior, profile = self.get(key), self.profile(key)
        if prior.outcome != "open" or any(x.step == step for x in self.history(key)):
            raise ValueError("the trial is closed or that step already happened")
        clear, fulfil, lose, effects = map(_distinct, (clear, fulfil, lose, effects))
        if not set(clear).issubset(h.name for h in prior.hazards):
            raise ValueError("cannot clear an absent danger")
        added = self._validate(add)
        remaining = tuple(h for h in prior.hazards if h.name not in clear) + added
        _distinct(h.name for h in remaining)
        if (not set(fulfil).issubset(prior.missing) or
                not set(lose).issubset(set(profile.needs) - set(prior.missing))):
            raise ValueError("an unmet need may be met and a met need may be lost")
        missing = tuple(n for n in profile.needs
                        if (n in prior.missing and n not in fulfil) or n in lose)
        if outcome not in ("open", "completed", "ended"):
            raise ValueError("unknown outcome")
        if outcome != "open" and remaining:
            raise ValueError("account for every remaining danger before closing")
        if outcome == "completed" and missing:
            raise ValueError("requirements for the change are still missing")
        c = self._session
        local = self._local(profile.place)
        paid = _costs(costs)
        if body is None:
            if paid or consequence is not None:
                raise ValueError("identify the body that pays")
        else:
            body = label(body)
            c.people.owner(body)
            c.people._check_travel(body)
            _, paid, _, consequence = c.reserves._spend(
                body, paid, reason=change, consequence=consequence)
        item = OrdealStep(step, c.now, local, change, basis, remaining, missing, effects,
                          body, tuple(paid.items()), outcome, consequence)
        self._history[key].append(item)
        self._log("turn", key, step, change, basis, clear, [asdict(h) for h in added],
                  fulfil, lose, effects, body, paid, consequence, outcome)
        return item

    def _replay(self, event):
        match event:
            case ["begin", key, dict() as data, hazards]:
                self.begin(key, Ordeal(**data), hazards=_decode(hazards))
            case ["turn", key, step, change, basis, clear, add, fulfil, lose, effects, body,
                  dict() as costs, consequence, outcome]:
                self.turn(key, step, change=change, basis=basis, clear=clear, add=_decode(add),
                          fulfil=fulfil, lose=lose, effects=effects, body=body,
                          costs={k: _number(v) for k, v in costs.items()},
                          consequence=consequence, outcome=outcome)
            case _:
                raise ValueError("unknown ordeal event")
