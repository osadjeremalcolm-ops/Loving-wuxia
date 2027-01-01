"""Keeper-authored questions and limited observations for a single player turn."""

from dataclasses import KW_ONLY, asdict, dataclass
from secrets import randbelow
from types import SimpleNamespace

from .geography import _fields, label
from .rulings import Factor, Rulings
from .training import _distinct


@dataclass(frozen=True, slots=True)
class Exposure:
    """What the other body could notice if the probe fails."""

    subject: str
    source: str
    words: str
    _: KW_ONLY
    sense: str = "sight"

    def __post_init__(self):
        _fields(self, required=("subject", "source", "words", "sense"))


@dataclass(frozen=True, slots=True)
class Attempt:
    """One adjudication, with optional evidence limited to the acting witness.

    A basis settles a certainty or impossibility. For a real uncertainty give
    either an obstacle and difficulty or the body actively resisting. The
    keeper supplies safe words for each outcome and grounds each factor.
    A screen names the function supporting an opposed defence. Its effects
    belong in that defence once, with no automatic bonus for realm or rank.
    """

    goal: str
    outcome: str
    _: KW_ONLY
    basis: str | None = None
    possible: bool = True
    scale: str | None = None
    stake: str | None = None
    partial: str | None = None
    danger: str | None = None
    failure: str | None = None
    terms: tuple[Factor, ...] = ()
    difficulty: int | None = None
    obstacle: str | None = None
    opponent: str | None = None
    defence: tuple[Factor, ...] = ()
    target: str | None = None
    site: str | None = None
    sense: str | None = None
    subject: str | None = None
    source: str | None = None
    requires: tuple[str, ...] = ()
    screen: str | None = None
    exposure: Exposure | None = None
    follows: str | None = None
    changed: str | None = None

    def __post_init__(self):
        _fields(self, required=("goal", "outcome"))
        optional = ("basis", "scale", "stake", "partial", "danger", "failure", "obstacle",
                    "opponent", "target", "site", "sense", "subject", "source", "screen",
                    "follows", "changed")
        for name in optional:
            value = getattr(self, name)
            if value is not None:
                object.__setattr__(self, name, label(value))
        object.__setattr__(self, "requires", _distinct(self.requires))
        for name in ("terms", "defence"):
            object.__setattr__(self, name, tuple(getattr(self, name)))
        if type(self.possible) is not bool:
            raise TypeError("state whether the action is possible")
        if bool(self.follows) != bool(self.changed):
            raise ValueError("name the previous question and what changed")
        evidence = self.sense, self.subject, self.source
        if any(evidence) and not all(evidence):
            raise ValueError("observation needs a sense, subject and perceived source")
        if self.opponent:
            if self.target and self.target != self.opponent:
                raise ValueError("name the body resisting this attempt")
            object.__setattr__(self, "target", self.opponent)
        elif self.screen or self.exposure is not None:
            raise ValueError("concealment or exposure requires an active opponent")
        if self.exposure is not None:
            if not isinstance(self.exposure, Exposure):
                raise TypeError("expected an Exposure")
            if not self.sense:
                raise ValueError("only a probe can expose its observer")
        if self.basis is not None:
            if self.difficulty is not None or any((self.terms, self.defence, self.opponent,
                    self.obstacle, self.scale, self.stake, self.partial, self.danger, self.failure)):
                raise ValueError("a settled act takes no comparison")
        else:
            if not self.possible or not self.failure:
                raise ValueError("a feasible uncertainty needs a failure consequence")
            # Run the same bounds, cause and odds checks before a turn can
            # spend time. The campaign receives no frame until commitment.
            preview = Rulings(SimpleNamespace(now=0, _journal=[]))
            self._frame(preview, "preview", "actor", "other" if self.opponent else None)

    def _frame(self, rulings, event, actor, opponent, **retry):
        return rulings.frame(event, actor, self.goal, scale=self.scale, stake=self.stake,
                             partial=self.partial, danger=self.danger, terms=self.terms,
                             difficulty=self.difficulty, obstacle=self.obstacle,
                             opponent=opponent, defence=self.defence, **retry)

    def bind(self, c, body):
        """Keep body ownership fixed while allowing travel before the turn."""
        if self.site:
            c.atlas.place(self.site)
        return c.people.owner(body), c.people.owner(self.target) if self.target else None

    def check(self, c, body, binding, *, event=None):
        if self.bind(c, body) != tuple(binding):
            raise ValueError("a participant's identity changed")
        actor, other = binding
        site = c.atlas.position(body)
        c.harvest._present(body, site)
        if self.site and self.site != site:
            raise ValueError("the attempt depends on a different site")
        if self.target:
            if c.atlas.position(self.target) != site:
                raise ValueError("the target is no longer here")
            c.people._active(other)
        if self.opponent:
            if actor == other:
                raise ValueError("another vessel of this mind cannot oppose it")
            c.harvest._present(self.opponent, site)
        if self.requires:
            if not set(self.requires) <= c.progression.available(actor):
                raise ValueError("this method is unavailable")
            c.endurance.require(body, *self.requires)
        if self.screen:
            if self.screen not in c.progression.available(other):
                raise ValueError("the resistance changed, reassess the question")
            c.endurance.require(self.opponent, self.screen)
        if self.sense:
            c.scenes._listener(body, self.sense)
            c.endurance.require(body, self.sense)
        if self.exposure:
            c.scenes._listener(self.opponent, self.exposure.sense)
            c.endurance.require(self.opponent, self.exposure.sense)
        if event is not None:
            c.rulings._fresh(event, actor, self.goal, self.follows, self.changed)

    def finish(self, c, body, event, binding, *, face=None):
        """Settle once, returning only the applicable words, result and replay face."""
        event = label(event)
        self.check(c, body, binding, event=event)
        actor, other = binding
        retry = dict(follows=self.follows, changed=self.changed)
        if self.basis is not None:
            if face is not None:
                raise ValueError("a settled action takes no die")
            c.rulings.direct(event, actor, self.goal, possible=self.possible,
                             basis=self.basis, **retry)
            words, result = self.outcome, "success" if self.possible else "blocked"
        else:
            if face is not None and (type(face) is not int or not 1 <= face <= 20):
                raise ValueError("use a single face from 1 through 20")
            self._frame(c.rulings, event, actor, other if self.opponent else None, **retry)
            # The turn supplies the die to Rulings in both live play and replay.
            if face is None:
                face = 1 + randbelow(20)
            resolution = c.rulings.draw(event, face=face)
            if resolution.success:
                words, result = self.outcome, "success"
            elif resolution.outcome == "Partial Success":
                words, result = self.partial, "partial"
            else:
                words, result = self.failure, "failure"
        c.rulings.settle(event, words)
        if self.sense and result in ("success", "partial"):
            c.people.perceive(body, self.sense, self.subject, self.source, words)
        if self.exposure and result == "failure":
            cue = self.exposure
            c.people.perceive(self.opponent, cue.sense, cue.subject, cue.source, cue.words)
        return words, result, face

    def record(self):
        """Private turn data, never a player-facing report."""
        row = asdict(self)
        for name in ("terms", "defence", "requires"):
            row[name] = list(row[name])
        return row

    @classmethod
    def read(cls, record):
        row = dict(record)
        for name in ("terms", "defence"):
            row[name] = tuple(Factor(**f) for f in row.get(name, ()))
        if row.get("exposure") is not None:
            row["exposure"] = Exposure(**row["exposure"])
        return cls(**row)
