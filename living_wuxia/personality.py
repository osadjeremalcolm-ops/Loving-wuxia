"""XVI.6. Independent aims, personal judgements and remembered experience.

The keeper defines the person's values and acceptable actions. Their own
evidence determines what matters at each decision. The ordinary background
service checks feasibility, arbitrates simultaneous claims and applies effects.
"""

from dataclasses import asdict, dataclass
from fractions import Fraction

from .background import Action, Ambition, Choice, _OPTIONS, _wire
from .geography import _fields, label
from .harvest import _count, _exact
from .motives import CONDITIONS, Crossing, Heard, Identity, Interest, Affiliation, Pursuing, View
from .training import _distinct


@dataclass(frozen=True, slots=True)
class Experience:
    """Learn from this person's own prior opportunities to pursue a named aim."""

    aim: str
    result: str
    count: int = 1

    def __post_init__(self):
        _fields(self, required=("aim", "result"))
        if self.result not in ("success", "setback"):
            raise ValueError("choose a preferred action taken or a setback")
        _count(self.count)

    def validate(self, c, owner):
        c.people.person(owner)

    def evidence(self, c, owner):
        events = c.personality.memory(owner, self.aim, self.result)
        if len(events) < self.count:
            return ""
        return f"{owner} remembers {self.aim} ({self.result} × {len(events)}, latest {events[-1]})."


Condition = Heard | Identity | Interest | View | Crossing | Affiliation | Pursuing | Experience
_CHECKS = {cls.__name__: cls for cls in (*CONDITIONS, Experience)}


def _checked(items, types):
    rows = tuple(items)
    if any(type(item) not in types for item in rows):
        raise ValueError("unrecognised entry in a personal decision")
    return rows


def _encode(items):
    return [[type(x).__name__, asdict(x)] for x in items]


def _decode(items, types):
    return tuple(types[name](**values) for name, values in items)


def _evidence(c, owner, conditions):
    matches = []
    for test in conditions:
        if not (basis := test.evidence(c, owner)):
            return None
        matches.append(basis)
    return tuple(matches)


@dataclass(frozen=True, slots=True)
class Reaction:
    """A reason to favour or refuse particular motives when all conditions hold."""

    reason: str
    when: tuple[Condition, ...]
    prefer: tuple[str, ...] = ()
    avoid: tuple[str, ...] = ()

    def __post_init__(self):
        _fields(self, required=("reason",))
        object.__setattr__(self, "when", _checked(self.when, _CHECKS.values()))
        object.__setattr__(self, "prefer", _distinct(self.prefer))
        object.__setattr__(self, "avoid", _distinct(self.avoid))
        if not self.when or not (self.prefer or self.avoid) or set(self.prefer) & set(self.avoid):
            raise ValueError("supply a condition and distinct preferences or refusals")

    def _record(self):
        return dict(reason=self.reason, when=_encode(self.when), prefer=self.prefer, avoid=self.avoid)


@dataclass(frozen=True, slots=True)
class Temperament:
    """Ordered personal values. A refusal always survives a competing preference."""

    priorities: tuple[str, ...]
    reactions: tuple[Reaction, ...] = ()

    def __post_init__(self):
        object.__setattr__(self, "priorities", _distinct(self.priorities))
        object.__setattr__(self, "reactions", _checked(self.reactions, (Reaction,)))
        if not self.priorities:
            raise ValueError("name at least one motive")
        for rule in self.reactions:
            if not set((*rule.prefer, *rule.avoid)).issubset(self.priorities):
                raise ValueError("use motives this person recognises")

    def _record(self):
        return dict(priorities=self.priorities, reactions=[r._record() for r in self.reactions])

    @classmethod
    def _read(cls, record):
        reactions = []
        for item in record["reactions"]:
            data = dict(item)
            data["when"] = _decode(data["when"], _CHECKS)
            reactions.append(Reaction(**data))
        return cls(record["priorities"], tuple(reactions))


@dataclass(frozen=True, slots=True)
class Goal:
    """First option advances this aim. Alternatives can keep the rest of life going."""

    aim: str
    motive: str
    options: tuple[Action, ...]
    requires: tuple[Condition, ...] = ()
    target: int | None = None

    def __post_init__(self):
        _fields(self, required=("aim", "motive"))
        object.__setattr__(self, "options", _checked(self.options, _OPTIONS.values()))
        object.__setattr__(self, "requires", _checked(self.requires, _CHECKS.values()))
        if not self.options:
            raise ValueError("give the person a way to pursue the aim")
        if self.target is not None:
            _count(self.target)

    def _record(self):
        return dict(aim=self.aim, motive=self.motive, options=_encode(self.options),
                    requires=_encode(self.requires), target=self.target)

    @classmethod
    def _read(cls, item):
        data = dict(item)
        data["options"] = _decode(data["options"], _OPTIONS)
        data["requires"] = _decode(data["requires"], _CHECKS)
        return cls(**data)


@dataclass(frozen=True, slots=True)
class Character:
    when: Fraction
    temperament: Temperament
    reason: str


@dataclass(frozen=True, slots=True)
class Reflection:
    """Private grounds at one decision, including motives set aside and work still owed."""

    when: Fraction
    owner: str
    profile: int
    aim: str | None
    motive: str | None
    order: tuple[str, ...]
    refused: tuple[str, ...]
    reasons: tuple[str, ...]
    evidence: tuple[str, ...]
    setbacks: tuple[str, ...]
    primary: bool
    finished: bool
    choice: Choice


class Personality:
    def __init__(self, session):
        self._session = session
        self._profiles = {}
        self._goals = {}
        self._history = {}
        self._memories = {}
        self._progress = {}
        self._retired = {}

    def _log(self, start, *details, conditions):
        journal = self._session._journal
        family = "intentions" if any(e[0] == "encounters" for e in journal[start:]) else "personality"
        if any(e[0] == "associations" for e in journal[start:]):
            family = "collective"
        if (any(e[0] == "practice" for e in journal[start:])
                or any(isinstance(test, Pursuing) for test in conditions)):
            family = "pursuit"
        if any(e[0] == "excursion" for e in journal[start:]):
            family = "ventures"
        if any(e[0] == "trade" for e in journal[start:]):
            family = "trading"
        if any(e[0] == "statecraft" for e in journal[start:]):
            family = "politics"
        if any(e[0] == "wildlife" for e in journal[start:]):
            family = "instinct"
        if any(e[0] == "family" for e in journal[start:]):
            family = "household_goals"
        if any(e[0] == "world_action" for e in journal[start:]):
            family = "world_goal"
        if any(e[0] == "neighbour_action" for e in journal[start:]):
            family = "neighbour_goal"
        if any(e[0] == "sect_action" for e in journal[start:]):
            family = "sect_goal"
        journal[start:] = [[family, *details, journal[start:]]]

    def profiles(self, person):
        return tuple(self._profiles[label(person)])

    def goals(self, key):
        return self._goals[label(key)]

    def history(self, key):
        return tuple(self._history[label(key)])

    def memory(self, person, aim, result):
        return tuple(self._memories.get((label(person), label(aim), label(result)), ()))

    def progress(self, key):
        """Return a fresh map of this plan's fulfilled primary actions by aim."""
        key = label(key)
        return {g.aim: self._progress[key].get(g.aim, 0) for g in self.goals(key)}

    def set(self, person, temperament, *, reason):
        c, person = self._session, label(person)
        c.people.person(person)
        if person in c.background.protected():
            raise ValueError("the player decides their own priorities")
        if type(temperament) is not Temperament:
            raise TypeError("supply an individual's temperament")
        for reaction in temperament.reactions:
            for test in reaction.when:
                test.validate(c, person)
        for key, goals in self._goals.items():
            if (c.background._plans[key][-1].owner == person and c.intervals.next_at(key) is not None
                    and any(g.motive not in temperament.priorities for g in goals)):
                raise ValueError("revise active goals before dropping their motives")
        row = Character(c.now, temperament, label(reason))
        self._profiles.setdefault(person, []).append(row)
        self._log(len(c._journal), "set", person, temperament._record(), row.reason,
                  conditions=(test for r in temperament.reactions for test in r.when))
        return row

    def _prepare(self, body, place, goals, reason, review_after):
        c = self._session
        owner = c.people.owner(label(body))
        goals = _checked(goals, (Goal,))
        priorities = self._profiles[owner][-1].temperament.priorities
        if not goals or len({g.aim for g in goals}) != len(goals):
            raise ValueError("give each personal goal a distinct aim")
        for goal in goals:
            if goal.motive not in priorities:
                raise ValueError("choose a motive this person recognises")
            for test in goal.requires:
                test.validate(c, owner)
        options = tuple(action for goal in goals for action in goal.options)
        return goals, Ambition(body, place, reason, options, review_after=review_after)

    def pursue(self, key, body, place, goals, *, first, reason, period=None, through=None,
               review_after=None):
        c, key = self._session, label(key)
        goals, plan = self._prepare(body, place, goals, reason, review_after)
        start = len(c._journal)
        row = c.background.plan(key, plan, first=first, period=period, through=through,
                                reason=reason)
        t = c.intervals.get(key)
        self._goals[key] = goals
        self._history[key] = []
        self._progress[key] = {}
        self._retired[key] = set()
        self._log(start, "pursue", key, plan.body, plan.place, [g._record() for g in goals],
                  t.at, t.period, t.through, row.reason, review_after,
                  conditions=(test for g in goals for test in g.requires))
        return row

    def revise(self, key, goals, *, reason):
        """Replace a live set of opportunities without erasing experience or earned work."""
        c, key = self._session, label(key)
        self.goals(key)
        old = c.background._plans[key][-1].ambition
        goals, plan = self._prepare(old.body, old.place, goals, reason, old.review_after)
        start = len(c._journal)
        row = c.background._revise(key, plan, reason=reason)
        self._goals[key] = goals
        self._retired[key].clear()
        self._log(start, "revise", key, [g._record() for g in goals], row.reason,
                  conditions=(test for g in goals for test in g.requires))
        return row

    def consider(self, key):
        """Evaluate the next decision against the present books, without taking it."""
        c, key = self._session, label(key)
        goals = self.goals(key)
        row = c.background._plans[key][-1]
        owner, protected = row.owner, c.background.protected()
        profiles = self._profiles[owner]
        temperament = profiles[-1].temperament
        if issue := c.background._unavailable(row, protected) or c.simulation._guard(key):
            return Reflection(c.now, owner, len(profiles), None, None, (), (), (), (),
                              (), False, False, Choice(None, None, (issue,), ()))

        preferred, refused, reasons, evidence = [], [], [], []
        for rule in temperament.reactions:
            support = _evidence(c, owner, rule.when)
            if support is not None:
                preferred.extend(rule.prefer)
                refused.extend(rule.avoid)
                reasons.append(rule.reason)
                evidence.extend(support)
        order = tuple(m for m in dict.fromkeys((*preferred, *temperament.priorities))
                      if m not in refused)
        earned = self.progress(key)
        # Use original indexes to preserve participant bindings even if two
        # options compare equal or a reaction reverses the order of pursuit.
        start, offsets = 0, {}
        for goal in goals:
            offsets[goal.aim] = start
            start += len(goal.options)
        indexes, eligible, support_by_aim = [], [], {}
        for motive in order:
            for goal in goals:
                if goal.motive != motive or goal.aim in self._retired[key]:
                    continue
                if goal.target is not None and earned[goal.aim] >= goal.target:
                    continue
                basis = _evidence(c, owner, goal.requires)
                if basis is None:
                    continue
                # An unseen notice, a stale correction or a letter already
                # pursued cannot generate a remembered setback on its own.
                first = goal.options[0]
                if hasattr(first, "prompt"):
                    prompt = first.prompt(c, owner)
                    if not prompt:
                        continue
                    basis = (*basis, prompt)
                support_by_aim[goal.aim] = basis
                eligible.append(goal)
                i = offsets[goal.aim]
                indexes.extend(range(i, i + len(goal.options)))

        choice = c.background._choose(row, protected, indexes, key=key)
        if not indexes:
            choice = Choice(None, None, ("No current aim is both wanted and in reach.",),
                            choice.claims)
        aim = motive = None
        primary = False
        setbacks = []
        for goal in eligible:
            evidence.extend(support_by_aim[goal.aim])
            first = offsets[goal.aim]
            if first != choice.index and not c.background._reserved(row, first, protected):
                setbacks.append(goal.aim)
            if choice.index is not None and first <= choice.index < first + len(goal.options):
                aim, motive = goal.aim, goal.motive
                primary = choice.index == first and c.background._credit(choice.action)
                if choice.index == first and not primary and not c.background._needs_answer(choice.action):
                    setbacks.append(aim)
                if primary:
                    earned[aim] += 1
                break
        retired = self._retired[key].copy()
        if c.background._needs_answer(choice.action):
            retired.add(aim)
        finished = all(g.aim in retired or (g.target is not None and earned[g.aim] >= g.target)
                       for g in goals)
        return Reflection(c.now, owner, len(profiles), aim, motive, order,
                          tuple(dict.fromkeys(refused)), tuple(reasons),
                          tuple(dict.fromkeys(evidence)), tuple(setbacks), primary, finished, choice)

    def _remember(self, key, event, reflection, needs_answer):
        """Record only after the ordinary action and its turning have succeeded."""
        self._history[key].append(reflection)
        if needs_answer:
            self._retired[key].add(reflection.aim)
        for aim in reflection.setbacks:
            self._memories.setdefault((reflection.owner, aim, "setback"), []).append(event)
        if reflection.primary:
            aim = reflection.aim
            counts = self._progress[key]
            counts[aim] = counts.get(aim, 0) + 1
            self._memories.setdefault((reflection.owner, aim, "success"), []).append(event)

    def _replay(self, details):
        match details:
            case ["set", person, dict() as temperament, reason, _]:
                self.set(person, Temperament._read(temperament), reason=reason)
            case ["pursue", key, body, place, list() as goals, first, period, through,
                  reason, review_after, _]:
                self.pursue(key, body, place, tuple(Goal._read(g) for g in goals),
                            first=_exact(first), period=_exact(period), through=_exact(through),
                            reason=reason, review_after=review_after)
            case ["revise", key, list() as goals, reason, _]:
                self.revise(key, tuple(Goal._read(g) for g in goals), reason=reason)
            case _:
                raise ValueError("unknown personality event")
        if _wire(self._session._journal[-1][1:]) != _wire(details):
            raise ValueError("the disposition, opportunities or binding have changed")
