"""43–44. Let actual decisions set the dates of later work across the world.

Subscriptions form a finite graph. Each new rule can depend only on plans
already registered. A plan spends time and resources in the normal runner.
Neither a causal link nor the keeper's evidence is a character's knowledge.
"""

from dataclasses import KW_ONLY, asdict, dataclass
from fractions import Fraction

from .background import Ambition, Invite, ReadBoard, ReadSign, SightBeast, Traverse, _wire
from .background_observers import ACTIONS as OBSERVERS
from .ecology import CHANGES, _CHANGES
from .geography import label
from .harvest import _count, _exact
from .lineages import Development
from .motives import Heard
from .personality import Goal
from .routes import minutes


_ANSWERS = ("accepted", "declined")
_INSPECTIONS = (*OBSERVERS, ReadBoard, ReadSign, SightBeast)


@dataclass(frozen=True, slots=True)
class After:
    """Match a completed decision, optionally one exact option or received account."""

    plan: str
    _: KW_ONLY
    result: str = "success"
    option: int | None = None
    heard: Heard | None = None
    inspect: bool = False

    def __post_init__(self):
        object.__setattr__(self, "plan", label(self.plan))
        if self.result not in ("success", "setback", "performed", *_ANSWERS):
            raise ValueError("match success, setback, performance or an explicit reply")
        if self.option is not None:
            _count(self.option, zero=True)
        if type(self.heard) is dict:
            object.__setattr__(self, "heard", Heard(**self.heard))
        if self.heard is not None and type(self.heard) is not Heard:
            raise TypeError("use a received account")
        if type(self.inspect) is not bool or self.inspect and self.heard:
            raise ValueError("use a local inspection or a received account")


@dataclass(frozen=True, slots=True)
class Response:
    key: str
    after: tuple[After, ...]
    place: str
    owner: str | None
    contacts: tuple[str | None, ...]
    ambition: Ambition | None
    goals: tuple[Goal, ...]
    change: object
    delay: Fraction
    limit: int
    window: Fraction | None
    reason: str
    review: bool


@dataclass(frozen=True, slots=True)
class Evidence:
    plan: str
    event: str
    when: Fraction
    receipt: int | None


@dataclass(frozen=True, slots=True)
class Activation:
    """An opportunity can lapse between registration and the triggering decision."""

    rule: str
    when: Fraction
    evidence: tuple[Evidence, ...]
    key: str | None
    local: Fraction | None
    obstacle: str


class Simulation:
    def __init__(self, session):
        self._session = session
        self._rules = {}
        self._listeners = {}
        self._pending = {}
        self._history = {}
        self._started = {}
        self._cancelled = {}
        self._scheduling = None

    def get(self, key):
        return self._rules[label(key)]

    def history(self, key):
        return tuple(self._history[label(key)])

    def waiting(self, key):
        rule = self.get(key)
        if not self._live(rule):
            return ()
        pending = self._pending[rule.key]
        return tuple(item.plan for item in rule.after
                     if not self._matches(rule, item, pending.get(item.plan)))

    def cause(self, key):
        """Direct parent events of one activation, in the order of its requirements."""
        row = self._started.get(label(key))
        return tuple(e.event for e in row.evidence) if row else ()

    def trace(self, key):
        """Every triggering decision in the ancestry, oldest causes before their effects."""
        seen, rows = set(), []
        queue = [(event, False) for event in reversed(self.cause(key))]
        while queue:
            event, closing = queue.pop()
            if closing:
                rows.append(event)
            elif event not in seen:
                seen.add(event)
                queue.append((event, True))
                if event.startswith("reply/"):
                    queue.append((self._session.requests.by_line(event).event, False))
                else:
                    plan, _, _ = event.removeprefix("activity/").rpartition("/")
                    queue.extend((e, False) for e in reversed(self.cause(plan)))
        return tuple(rows)

    def _live(self, rule):
        return rule.key not in self._cancelled and len(self._history[rule.key]) < rule.limit

    def cancel(self, key, *, reason):
        """Stop listening. Already commissioned work keeps its own appointment."""
        rule, reason = self.get(key), label(reason)
        if not self._live(rule):
            raise ValueError("this response has already ended")
        self._cancelled[rule.key] = reason
        self._pending[rule.key].clear()
        self._session._journal.append(["simulation", "cancel", rule.key, reason])

    def follow(self, key, after, ambition, *, delay, reason, limit=1, window=None):
        """Activate one ordinary ambition for each matching set of fresh causes."""
        if type(ambition) is not Ambition:
            raise TypeError("supply an ambition")
        return self._register(key, after, delay, reason, limit, window, ambition=ambition)

    def pursue(self, key, after, body, place, goals, *, delay, reason, limit=1, window=None):
        """Give a person an opportunity. Their current priorities decide what they do."""
        goals, ambition = self._session.personality._prepare(body, place, goals, reason, None)
        return self._register(key, after, delay, reason, limit, window, ambition=ambition, goals=goals)

    def effect(self, key, after, change, *, delay, reason, limit=1, window=None, review=False):
        """Date one physical consequence at the site of the causal action."""
        if type(change) not in CHANGES or type(review) is not bool:
            raise TypeError("supply an ecological change and boolean review choice")
        return self._register(key, after, delay, reason, limit, window, change=change, review=review)

    def _source(self, key):
        c, bg = self._session, self._session.background
        if key in bg._plans or key in self._rules:
            row = self._rules[key] if key in self._rules else bg.revisions(key)[-1]
            if row.ambition:
                return row.owner, self._sites(row.ambition), row.ambition.options
            return None, (row.place,), ()
        if key in c.ecology._plans:
            return None, (c.wilds.member(c.ecology.get(key).member).place,), ()
        if key in c.lineages._plans:
            life = c.lineages.get(key)
            subject = life.change.person if isinstance(life.change, Development) else None
            return subject, (life.place,), ()
        raise ValueError("register the cause before its response")

    @staticmethod
    def _sites(plan):
        return tuple(a.destination if isinstance(a, Traverse) else plan.place for a in plan.options)

    def _register(self, key, after, delay, reason, limit, window, *,
                  ambition=None, goals=(), change=None, review=False):
        c = self._session
        key, reason = label(key), label(reason)
        if key.startswith(("repeat/", "review/", "recovery/", "spread/", "notice/")):
            raise ValueError("choose a name outside generated appointment namespaces")
        if key in self._rules or key in c.intervals._turnings:
            raise ValueError("choose an unused plan key")
        delay = minutes(delay, "response delay")
        if window is not None:
            window = minutes(window, "agreement window")
        _count(limit)
        after = (after,) if type(after) is After else tuple(after)
        if not after or any(type(a) is not After for a in after):
            raise TypeError("specify one or more decision requirements")
        names = {a.plan for a in after}
        if len(names) != len(after) or any(
                name in self._started and self._started[name].rule != name
                and self._started[name].rule in names for name in names):
            raise ValueError("each prerequisite must be distinct")
        if ambition:
            revision = c.background._revision(ambition, reason)
            owner, place, contacts = revision.owner, ambition.place, revision.contacts
            if ambition.target not in (None, 1):
                raise ValueError("use the response limit for repeated activations")
            payload = (["goals", ambition.body, place, [g._record() for g in goals]]
                       if goals else ["plan", ambition._record()])
        else:
            owner, contacts = None, ()
            place = c.wilds.member(change.validate(c)).place
            payload = ["effect", type(change).__name__, asdict(change), review]
        c.interiors._require(c.atlas.place(place).world)
        for item in after:
            actor, sites, options = self._source(item.plan)
            if item.result in _ANSWERS:
                if change or item.inspect:
                    raise ValueError("a reply requires a listener who can choose how to act")
                if not any(isinstance(action, Invite) and item.option in (None, i)
                           for i, action in enumerate(options)):
                    raise ValueError("use a plan that can actually offer an invitation")
            if change:
                if item.heard or item.inspect or place not in sites:
                    raise ValueError("use an actual local cause for a physical effect")
            elif item.inspect:
                if (place not in sites or any(type(a) not in _INSPECTIONS
                                         for a in ambition.options)):
                    raise ValueError("only a local inspection may follow an unwitnessed event")
            elif item.heard:
                item.heard.validate(c, owner)
            elif owner != actor:
                raise ValueError("another person's decision requires an actual report or inspection")
        rule = Response(key, after, place, owner, contacts, ambition, goals, change,
                        delay, limit, window, reason, review)
        self._rules[key] = rule
        self._history[key] = []
        self._pending[key] = {}
        for item in after:
            self._listeners.setdefault(item.plan, []).append((rule, item))
        family = "answer_rule" if any(a.result in _ANSWERS for a in after) else "simulation"
        c._journal.append([family, "register", key, [asdict(a) for a in after],
                           payload, delay, reason, limit, window])
        return rule

    def _revision(self, key, row):
        if key in self._started:
            rule = self.get(self._started[key].rule)
            if any(item.inspect for item in rule.after) and any(
                    type(a) not in _INSPECTIONS
                    for a in row.ambition.options):
                raise ValueError("a local inspection cannot authorise another action")

    def _reserved(self, key):
        return key in self._rules and key != self._scheduling

    def _subscriptions(self, key):
        source = self._started.get(key)
        direct = self._listeners.get(key, ())
        if source and source.rule != key:
            return (*self._listeners.get(source.rule, ()), *direct)
        return direct

    def _capture(self, key):
        """Snapshot only subscribers' receipt counts, before the source does any work."""
        c = self._session
        return {rule.owner: len(c._accounts.get(rule.owner, ()))
                for rule, item in self._subscriptions(key) if item.heard and self._live(rule)}

    def _receipt(self, owner, test):
        c = self._session
        positions = c.scenes._topics.get(owner, {}).get(test.subject, ())
        outgoing = c.scenes._outgoing.get(owner, ())
        for i in reversed(positions):
            account = c._accounts[owner][i]
            if (i in outgoing or account.subject != test.subject
                    or test.source and account.source != test.source):
                continue
            if ((test.statement and account.statement != test.statement)
                    or (test.within is not None and c.now - account.received > test.within)):
                return None
            return i
        return None

    def _fresh(self, rule, item, evidence):
        if item.result in _ANSWERS and not self._session.requests.current(evidence.event):
            return False
        return not item.heard or self._receipt(rule.owner, item.heard) == evidence.receipt

    def _matches(self, rule, item, evidence):
        return (evidence is not None
                and (rule.window is None or self._session.now - evidence.when <= rule.window)
                and self._fresh(rule, item, evidence))

    def _guard(self, key):
        row = self._started.get(key)
        if row:
            rule = self.get(row.rule)
            if not all(self._fresh(rule, item, record) for item, record in zip(rule.after, row.evidence)):
                if any(item.result in _ANSWERS and not self._session.requests.current(record.event)
                       for item, record in zip(rule.after, row.evidence)):
                    return "The answer prompting this work is no longer current."
                return "The report prompting this response has expired or been superseded."
        return ""

    def _start(self, rule, evidence):
        c = self._session
        number = len(self._history[rule.key]) + 1
        key = rule.key if number == 1 else f"repeat/{len(rule.key)}/{rule.key}/{number}"
        world = c.atlas.place(rule.place).world
        at = c.reading(world) + rule.delay
        try:
            if key in c.intervals._turnings or number > 1 and key in self._rules:
                raise ValueError("another appointment already occupies this name")
            c.interiors._require(world)
            if rule.change:
                rule.change.validate(c)
            else:
                plan = rule.ambition
                row = c.background._revision(plan, rule.reason)
                if row.owner != rule.owner or row.contacts != rule.contacts:
                    raise ValueError("the intended actor or contact has changed bodies")
                if c.people.experience(row.owner).state == "ended":
                    raise ValueError("the intended actor's life has ended")
                if rule.goals:
                    c.personality._prepare(plan.body, plan.place, rule.goals, rule.reason, None)
        except (TypeError, ValueError, KeyError) as exc:
            return Activation(rule.key, c.now, evidence, None, None, str(exc))
        self._scheduling = key
        try:
            if rule.change:
                c.ecology.schedule(key, rule.change, first=at, reason=rule.reason, review=rule.review)
            elif rule.goals:
                c.personality.pursue(key, rule.ambition.body, rule.place, rule.goals,
                                     first=at, reason=rule.reason)
            else:
                c.background.plan(key, rule.ambition, first=at, reason=rule.reason)
        finally:
            self._scheduling = None
        row = Activation(rule.key, c.now, evidence, key, at, "")
        self._started[key] = row
        return row

    def _finish(self, decision, before, earned, receipt):
        """Subscribe to performances, never to hypothetical previews or unanswered questions."""
        if decision.review or decision.choice.action is None:
            return
        self._match(decision, before, ("success" if earned else "setback", "performed"),
                    decision.event, receipt)

    def _match(self, decision, before, results, event, receipt):
        """Match an action or a separately recorded answer to that exact occurrence."""
        c = self._session
        changes = []
        for rule, item in self._subscriptions(decision.key):
            if (not self._live(rule) or item.result not in results
                    or item.option is not None and item.option != decision.choice.index):
                continue
            if (item.inspect or rule.change) and decision.key in c.background._plans:
                plan = c.background.revisions(decision.key)[-1].ambition
                if self._sites(plan)[decision.choice.index] != rule.place:
                    continue
            index = None
            if item.heard:
                index = self._receipt(rule.owner, item.heard)
                if index is None or index < before[rule.owner]:
                    continue
            pending = self._pending[rule.key]
            pending[item.plan] = Evidence(item.plan, event, c.now, index)
            # One newest occurrence per input. Never combine an old round of
            # evidence with a later one after its time or testimony has expired.
            for test in rule.after:
                old = pending.get(test.plan)
                if old and not self._matches(rule, test, old):
                    del pending[test.plan]
            if len(pending) == len(rule.after):
                inputs = tuple(pending[a.plan] for a in rule.after)
                activation = self._start(rule, inputs)
                self._history[rule.key].append(activation)
                pending.clear()
                changes.append(asdict(activation))
        if changes:
            receipt["responses"] = changes

    def _replay(self, details):
        c = self._session
        match details:
            case ["register", key, list() as conditions, payload, delay, reason, limit, window]:
                after = tuple(After(**item) for item in conditions)
                kwargs = dict(delay=_exact(delay), reason=reason, limit=limit, window=_exact(window))
                match payload:
                    case ["plan", dict() as plan]:
                        self.follow(key, after, Ambition._read(plan), **kwargs)
                    case ["goals", body, place, list() as goals]:
                        self.pursue(key, after, body, place, tuple(Goal._read(g) for g in goals), **kwargs)
                    case ["effect", kind, dict() as data, review]:
                        self.effect(key, after, _CHANGES[kind](**data), review=review, **kwargs)
                    case _:
                        raise ValueError("unknown response")
            case ["cancel", key, reason]:
                self.cancel(key, reason=reason)
            case _:
                raise ValueError("unknown simulation entry")
        if _wire(c._journal[-1][1:]) != _wire(details):
            raise ValueError("the recorded response differs from the supplied rule")
