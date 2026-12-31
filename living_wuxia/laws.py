"""Private rulings at an actual overlap. Section 39 is optional for uncertain changes."""

from bisect import bisect_right
from dataclasses import asdict, dataclass
from fractions import Fraction
from random import randint

from .geography import _labels, label

OUTCOMES = ("Critical Failure", "Failure", "Partial Success", "Success",
            "Strong Success", "Exceptional Success")


@dataclass(frozen=True, slots=True)
class Score:
    attribute: int
    skill: int
    technique: int
    equipment: int
    circumstances: int
    preparation: int
    experience: int

    def __post_init__(self):
        if not all(type(v) is int for v in asdict(self).values()):
            raise TypeError("use signed integer contributions")

    @property
    def total(self) -> int:
        return sum(asdict(self).values())


@dataclass(frozen=True, slots=True)
class Contest:
    """The keeper supplies five inclusive lower margins for the six outcomes."""

    score: Score
    opposition: int
    thresholds: tuple[int, ...]
    spread: int
    draw: int

    def __post_init__(self):
        if not isinstance(self.score, Score) or not isinstance(self.thresholds, (list, tuple)):
            raise TypeError("expected a score and five lower margins")
        cuts = tuple(self.thresholds)
        values = (self.opposition, self.spread, self.draw, *cuts)
        if not all(type(v) is int for v in values):
            raise TypeError("use integer margins and a single integer draw")
        if len(cuts) != 5 or tuple(sorted(set(cuts))) != cuts:
            raise ValueError("use five strictly increasing thresholds")
        if abs(self.draw) > self.spread:
            raise ValueError("draw outside the declared range")
        object.__setattr__(self, "thresholds", cuts)

    @classmethod
    def roll(cls, score: Score, opposition: int, thresholds, *, spread: int):
        """Draw once. The committed record keeps the actual draw for deterministic replay."""
        cls(score, opposition, thresholds, spread, 0)
        return cls(score, opposition, thresholds, spread, randint(-spread, spread))

    @property
    def margin(self) -> int:
        return self.score.total + self.draw - self.opposition

    @property
    def outcome(self) -> str:
        return OUTCOMES[bisect_right(self.thresholds, self.margin)]


@dataclass(frozen=True, slots=True)
class Ruling:
    when: Fraction
    local: Fraction
    place: str
    workings: tuple[str, ...]
    question: str
    basis: str
    decision: str
    stopped: tuple[str, ...]
    aftermath: tuple[str, ...]
    check: Contest | None


class Laws:
    """A local exception or coexistence leaves the wider workings untouched."""

    def __init__(self, session):
        self._session = session
        self._rulings: dict[str, Ruling] = {}

    def get(self, key: str) -> Ruling:
        return self._rulings[label(key)]

    def precedents(self, ability: str) -> tuple[Ruling, ...]:
        ability = label(ability)
        arts = self._session.arts
        arts.ability(ability)
        return tuple(r for r in self._rulings.values()
                     if any(arts.get(work).ability == ability for work in r.workings))

    def rule(self, key: str, workings, *, place: str, question: str, basis: str,
             decision: str, stopped=(), aftermath=(), check: Contest | None = None) -> Ruling:
        """Record an established interaction once, with any ends in the same event."""
        key, place, question, basis, decision = map(label, (key, place, question, basis, decision))
        uses, stops, effects = map(_labels, (workings, stopped, aftermath))
        c = self._session
        if key in self._rulings or len(uses) < 2 or len(set(uses)) != len(uses):
            raise ValueError("use a fresh question key and distinct workings")
        if not set(uses).issubset(c.arts.in_force(place)):
            raise ValueError("the effects must still overlap at this place")
        if len(stops) != len(set(stops)) or not set(stops).issubset(uses):
            raise ValueError("only a participating working can be interrupted")
        if check is not None and not isinstance(check, Contest):
            raise TypeError("expected a Contest")
        item = Ruling(c.now, c.reading(c.atlas.place(place).world), place, uses, question,
                      basis, decision, stops, effects, check)
        for use in stops:
            c.arts._finish(use, decision)
        self._rulings[key] = item
        c._journal.append(["law", "rule", key, uses, place, question, basis, decision, stops,
                           effects, None if check is None else asdict(check)])
        return item

    def _replay(self, event):
        match event:
            case ["rule", key, uses, place, question, basis, decision, stops, effects, data]:
                if data is not None:
                    if not isinstance(data, dict) or not isinstance(data.get("score"), dict):
                        raise ValueError("invalid contest")
                    data = Contest(**dict(data, score=Score(**data["score"])))
                self.rule(key, uses, place=place, question=question, basis=basis,
                          decision=decision, stopped=stops, aftermath=effects, check=data)
            case _:
                raise ValueError("invalid ruling")
