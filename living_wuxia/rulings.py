"""XVII.1–7, 17–18. One question at a stated scale. Keep the arithmetic private."""

from bisect import bisect_right
from dataclasses import asdict, dataclass, field
from fractions import Fraction
from secrets import randbelow

from .geography import label
from .harvest import _count
from .laws import Contest, Score

_LIMITS = {
    "attribute": (-2, 3), "skill": (0, 4), "technique": (-2, 2),
    "equipment": (-2, 2), "circumstances": (-4, 4), "preparation": (0, 3),
    "experience": (0, 2),
}
_CUTS = (-9, -3, 0, 5, 9)  # Inclusive lower margins after critical failure.


@dataclass(frozen=True, slots=True)
class Factor:
    term: str
    amount: int
    reason: str

    def __post_init__(self):
        term = label(self.term)
        if term not in _LIMITS:
            raise ValueError("use a section 39 term")
        low, high = _LIMITS[term]
        if type(self.amount) is not int or not low <= self.amount <= high:
            raise ValueError(f"{term} must be a whole number from {low} through {high}")
        object.__setattr__(self, "term", term)
        object.__setattr__(self, "reason", label(self.reason))


@dataclass(frozen=True, slots=True)
class Spread:
    """Counts in the same order as OUTCOMES. No samples or floating point estimates."""

    threshold: int
    counts: tuple[int, ...] = field(init=False)

    def __post_init__(self):
        if type(self.threshold) is not int:
            raise TypeError("expected an integer threshold")
        counts = [0] * 6
        for face in range(1, 21):
            counts[bisect_right(_CUTS, face - self.threshold)] += 1
        object.__setattr__(self, "counts", tuple(counts))

    @property
    def full(self):
        return Fraction(sum(self.counts[3:]), 20)

    @property
    def at_least_partial(self):
        return self.full + Fraction(self.counts[2], 20)

    def all_full(self, trials):
        """Independent trials with unchanged odds, each required."""
        return self.full ** _count(trials)

    def any_full(self, trials):
        """Independent trials with unchanged odds, one sufficient."""
        return 1 - (1 - self.full) ** _count(trials)


def odds(threshold: int) -> Spread:
    """Face required for success = target minus actor's seven terms."""
    return Spread(threshold)


def _normal(text):
    return " ".join(text.casefold().split())


def _score(factors):
    values = dict.fromkeys(_LIMITS, 0)
    values.update((f.term, f.amount) for f in factors)
    return Score(**values)


@dataclass(frozen=True, slots=True)
class Comparison:
    when: Fraction
    actor: str
    goal: str
    scale: str
    stake: str
    partial: str
    danger: str
    terms: tuple[Factor, ...]
    difficulty: int | None
    obstacle: str | None
    opponent: str | None
    defence: tuple[Factor, ...]

    @property
    def score(self):
        return _score(self.terms)

    @property
    def target(self):
        if self.opponent is None:
            return self.difficulty
        return 11 + _score(self.defence).total

    @property
    def threshold(self):
        return self.target - self.score.total

    @property
    def odds(self):
        return odds(self.threshold)


@dataclass(frozen=True, slots=True)
class Resolution:
    when: Fraction
    actor: str
    goal: str
    source: str
    basis: str
    success: bool
    check: Contest | None

    @property
    def face(self):
        return self.check.draw if self.check else None

    @property
    def score(self):
        return self.check.score.total + self.face if self.check else None

    @property
    def margin(self):
        return self.check.margin if self.check else None

    @property
    def outcome(self):
        if self.check:
            return self.check.outcome
        return "Certain" if self.success else "Blocked"


class Rulings:
    """The keeper establishes feasibility, grounds terms and applies consequences.

    Actor labels can name a person, a working party or a creature. A label
    does not establish presence, authority, access or the player’s consent.
    """

    def __init__(self, session):
        self._session = session
        self._frames = {}
        self._results = {}
        self._last = {}
        self._retries = {}
        self._withdrawn = {}
        self._effects = {}

    def _log(self, *event):
        self._session._journal.append(["ruling", *event])

    def _fresh(self, key, actor, goal, follows, changed):
        key, actor, goal = map(label, (key, actor, goal))
        if key in self._frames or key in self._results:
            raise ValueError("this question already has a record")
        last = self._last.get((actor, _normal(goal)))
        if last is None:
            if follows is not None or changed is not None:
                raise ValueError("a retry must refer to the same actor and goal")
        else:
            if last not in self._results and last not in self._withdrawn:
                raise ValueError("resolve or withdraw the previous attempt before trying again")
            if follows is None or label(follows) != last or changed is None:
                raise ValueError("identify the latest attempt and explain what changed")
            changed = label(changed)
        return key, actor, goal, last, changed

    def _remember(self, key, actor, goal, follows, changed):
        self._last[actor, _normal(goal)] = key
        if follows is not None:
            self._retries[key] = (follows, changed)

    def retry_basis(self, key):
        return self._retries.get(label(key))

    def direct(self, key, actor, goal, *, possible=True, basis, follows=None, changed=None):
        """Resolve a settled success or inability with its reason, without a die."""
        key, actor, goal, follows, changed = self._fresh(key, actor, goal, follows, changed)
        if type(possible) is not bool:
            raise TypeError("state whether this settled act succeeds")
        row = Resolution(self._session.now, actor, goal, "direct", label(basis), possible, None)
        self._results[key] = row
        self._remember(key, actor, goal, follows, changed)
        self._log("direct", key, actor, goal, possible, row.basis, follows, changed)
        return row

    def frame(self, key, actor, goal, *, scale, stake, partial, danger, terms=(),
              difficulty=None, obstacle=None, opponent=None, defence=(), follows=None,
              changed=None):
        """Commit a feasible uncertainty and visible stake before any die is obtained."""
        key, actor, goal, follows, changed = self._fresh(key, actor, goal, follows, changed)
        scale, stake, partial, danger = map(label, (scale, stake, partial, danger))
        terms, defence = tuple(terms), tuple(defence)
        if opponent is None:
            if defence or difficulty is None:
                raise ValueError("give one fixed difficulty or name an active opponent")
            difficulty, obstacle = _count(difficulty), label(obstacle)
        else:
            opponent = label(opponent)
            if actor == opponent or difficulty is not None or obstacle is not None:
                raise ValueError("an adaptive opponent supplies the entire target")
        reasons = {_normal(obstacle): None} if obstacle else {}
        for side in (terms, defence):
            if not all(isinstance(f, Factor) for f in side):
                raise TypeError("expected factors")
            if len({f.term for f in side}) != len(side):
                raise ValueError("combine the effect of each term on this side")
            for f in side:
                # Equal skill on both sides cancels. An advantage on one side
                # and the same cause as a penalty on the other would stack.
                reason = _normal(f.reason)
                if reasons.setdefault(reason, (f.term, f.amount)) != (f.term, f.amount):
                    raise ValueError("count each advantage or limitation just once")
        row = Comparison(self._session.now, actor, goal, scale, stake, partial, danger,
                         terms, difficulty, obstacle, opponent, defence)
        if 20 in row.odds.counts:
            raise ValueError("every die gives the same outcome, decide directly")
        self._frames[key] = row
        self._remember(key, actor, goal, follows, changed)
        self._log("frame", key, actor, goal, scale, stake, partial, danger,
                  [asdict(f) for f in terms], difficulty, obstacle, opponent,
                  [asdict(f) for f in defence], follows, changed)
        return row

    def attempt(self, key):
        return self._frames[label(key)]

    def _pending(self, key):
        if key not in self._frames or key in self._results or key in self._withdrawn:
            raise ValueError("no unresolved comparison")
        return self._frames[key]

    def withdraw(self, key, *, reason):
        """An interruption changed the question before commitment. No result was drawn."""
        key, reason = label(key), label(reason)
        self._pending(key)
        self._withdrawn[key] = self._session.now, reason
        self._log("withdraw", key, reason)

    def withdrawal(self, key):
        return self._withdrawn.get(label(key))

    def draw(self, key, *, face=None):
        """Take one fair d20 or the agreed supplied face. No draws occur during replay."""
        return self._draw(label(key), face, "engine" if face is None else "supplied")

    def _draw(self, key, face, source):
        row = self._pending(key)
        if row.when != self._session.now:
            raise ValueError("time has moved, withdraw and reassess the conditions")
        if face is None:
            face = 1 + randbelow(20)
        if type(face) is not int or not 1 <= face <= 20:
            raise ValueError("use a single face from 1 through 20")
        # Reuse the recorded Phase IX comparison. Its signed bound is not a d20 sampler.
        check = Contest(row.score, row.target, _CUTS, 20, face)
        result = Resolution(row.when, row.actor, row.goal, source, row.scale,
                            check.margin >= 0, check)
        self._results[key] = result
        self._log("draw", key, face, source)
        return result

    def result(self, key):
        return self._results[label(key)]

    def settle(self, key, consequence):
        """Acknowledge the actual result. Existing world services own every mutation."""
        key, consequence = label(key), label(consequence)
        if key not in self._results or key in self._effects:
            raise ValueError("expected one resolved question awaiting its consequence")
        self._effects[key] = consequence
        self._log("settle", key, consequence)
        return consequence

    def consequence(self, key):
        return self._effects[label(key)]

    def explain(self, key, *, exact=False):
        """Show the public stake by default. Request exact figures only for a cleared reader."""
        key = label(key)
        row = self.attempt(key)
        if type(exact) is not bool:
            raise TypeError("specify whether all these figures can be shared")
        if not exact:
            return row.stake
        lines = [row.stake, row.scale, f"{row.actor} · {row.goal}"]
        for who, factors in ((row.actor, row.terms), (row.opponent, row.defence)):
            lines.extend(f"{who} · {f.term} {f.amount:+d} · {f.reason}" for f in factors)
        reason = row.obstacle or f"11 plus the defence of {row.opponent}"
        lines.append(f"Target {row.target} · {reason} · Modifier {row.score.total:+d}")
        chance = row.odds
        lines.append(f"Success or better {chance.full * 100}% · "
                     f"Including partial {chance.at_least_partial * 100}%")
        if key in self._results:
            r = self.result(key)
            lines.append(f"d20 {r.face} ({r.source}) · Score {r.score} · "
                         f"Margin {r.margin:+d} · {r.outcome}")
        return "\n".join(lines)

    def _replay(self, event):
        match event:
            case ["direct", key, actor, goal, possible, basis, follows, changed]:
                self.direct(key, actor, goal, possible=possible, basis=basis,
                            follows=follows, changed=changed)
            case ["frame", key, actor, goal, scale, stake, partial, danger, list() as terms,
                  difficulty, obstacle, opponent, list() as defence, follows, changed]:
                self.frame(key, actor, goal, scale=scale, stake=stake, partial=partial,
                           danger=danger, terms=(Factor(**f) for f in terms),
                           difficulty=difficulty, obstacle=obstacle, opponent=opponent,
                           defence=(Factor(**f) for f in defence), follows=follows, changed=changed)
            case ["draw", str() as key, int() as face, "engine" | "supplied" as source]:
                self._draw(label(key), face, source)
            case ["withdraw", key, reason]:
                self.withdraw(key, reason=reason)
            case ["settle", key, consequence]:
                self.settle(key, consequence)
            case _:
                raise ValueError("invalid ruling event")
