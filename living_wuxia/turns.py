"""GM-led turns. The words are the player's, the interpretation belongs to the GM.

Each step commits at its own boundary. A stopped trip can span many saves,
but time, effort, a rolled comparison and a transfer each have a single owner.
"""

from dataclasses import KW_ONLY, asdict, dataclass
from fractions import Fraction

from .background import Invite, Relay, _wire
from .directions import Clause
from .combat_moves import ExchangeAction
from .endurance import Pace
from .geography import label
from .harvest import _count, _exact
from .routes import minutes
from .training import _distinct
from .turn_checks import Attempt
from .turn_tasks import Buy, Practice, Travel
from .market_tasks import MarketTask
from .wayfarer_work import Fieldwork
from .quiet_practice import QuietPractice
from .practice_balance import Exercise
from .sovereign_work import CityTask
from .urban_life import StreetTask
from . import neighbours, sect_play


@dataclass(frozen=True, slots=True)
class Say:
    """Use a listener bound by the clause. Only a delegated gist takes new wording."""

    subject: str
    source: str
    _: KW_ONLY
    wording: str | None = None
    witnesses: tuple[str, ...] = ()
    about: tuple[str, ...] = ()

    def __post_init__(self):
        for field in ("subject", "source"):
            object.__setattr__(self, field, label(getattr(self, field)))
        for field in ("witnesses", "about"):
            object.__setattr__(self, field, _distinct(getattr(self, field)))
        if self.wording is not None:
            label(self.wording)
        if self.subject in self.about:
            raise ValueError("give distinct subjects")

    def record(self):
        return asdict(self)

    @classmethod
    def read(cls, record):
        return cls(**record)


_ACTIONS = {a.__name__: a for a in (Say, Buy, Travel, Practice, Attempt, Fieldwork, CityTask, StreetTask,
                                         QuietPractice, Exercise, MarketTask, ExchangeAction)}


@dataclass(frozen=True, slots=True)
class Step:
    """None leaves an arbitrary act for the GM. Time still uses the same watch."""

    clause: Clause
    action: Say | Buy | Travel | Practice | Attempt | Fieldwork | CityTask | StreetTask | QuietPractice | Exercise | MarketTask | ExchangeAction | None
    _: KW_ONLY
    duration: Fraction = Fraction()
    paces: tuple[Pace, ...] = ()
    face: int | None = None
    location: str = ""

    def __post_init__(self):
        a = self.action
        if type(self.clause) is not Clause or (a is not None and type(a) not in _ACTIONS.values()):
            raise TypeError("supply a clause and a supported action or a GM ruling")
        if (self.clause.kind in ("quote", "gist")) != isinstance(a, Say):
            raise ValueError("pair speech with its actual audience")
        if isinstance(a, Say) and ((self.clause.kind == "gist") != (a.wording is not None)):
            raise ValueError("keep a quote verbatim and give words for a gist")
        rolled = isinstance(a, (Exercise, ExchangeAction)) or isinstance(a, Attempt) and a.basis is None
        if self.face is not None and (not rolled or type(self.face) is not int
                                      or not 1 <= self.face <= 20):
            raise ValueError("only an uncertain attempt may specify a d20 face")
        if self.location != "":
            if type(a) is not Travel:
                raise ValueError("use a public arrival name for travel only")
            object.__setattr__(self, "location", label(self.location))
        object.__setattr__(self, "duration", minutes(self.duration))
        if self.duration and a is not None and type(a) is not Attempt:
            raise ValueError("this action already determines its duration")
        paces = tuple(self.paces)
        if any(type(p) is not Pace for p in paces):
            raise TypeError("specify a steady effort for each affected pool")
        if len({(p.body, p.pool) for p in paces}) != len(paces):
            raise ValueError("combine demands on the same reserve")
        if paces and not (self.duration or isinstance(a, (Travel, Practice, QuietPractice, Exercise, ExchangeAction))
                          or isinstance(a, (CityTask, StreetTask, MarketTask)) and a.duration):
            raise ValueError("a steady effort needs elapsed time")
        object.__setattr__(self, "paces", paces)

    def record(self):
        action = [type(self.action).__name__, self.action.record()] if self.action else None
        paces = [dict(asdict(p), per=str(p.per), draw=str(p.draw), restore=str(p.restore))
                 for p in self.paces]
        return dict(clause=asdict(self.clause), action=action, duration=str(self.duration),
                    paces=paces, face=self.face, location=self.location)

    @classmethod
    def read(cls, record):
        if not isinstance(record, dict):
            raise ValueError("give a step with a clause and action")
        fields = dict(record)
        item = fields.pop("action")
        if item is None:
            action = None
        else:
            name, data = item
            action = _ACTIONS[name].read(data)
        paces = []
        for values in fields.pop("paces", ()):
            pace = dict(values)
            for field in ("per", "draw", "restore"):
                if isinstance(pace.get(field), str):
                    pace[field] = _exact(pace[field])
            paces.append(Pace(**pace))
        duration = fields.pop("duration", 0)
        if isinstance(duration, str):
            duration = _exact(duration)
        return cls(Clause(**fields.pop("clause")), action, duration=duration,
                   paces=tuple(paces), **fields)


@dataclass(frozen=True, slots=True)
class Plan:
    key: str
    body: str
    person: str
    words: str
    steps: tuple[Step, ...]
    bindings: tuple
    limits: str
    interrupt_for: str
    watch: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class Outcome:
    event: str
    when: Fraction
    result: str
    text: str
    face: int | None


@dataclass(frozen=True, slots=True)
class Stop:
    """Keeper report. Use play() to expose only the scene at this boundary."""

    reason: str
    when: Fraction
    event: str | None
    outcomes: tuple[Outcome, ...]
    due: tuple[str, ...]
    detail: str = ""
    disputed: tuple[str, ...] = ()
    reassess: tuple[str, ...] = ()
    reminders: tuple[str, ...] = ()


class Turns:
    def __init__(self, session):
        self._session = session
        self._plans = {}
        self._history = {}
        self._current = None
        self._span = None
        self._slices = 0
        self._departure = None
        self._stepping = False
        self._speaking = False
        self._starting = False

    def current(self):
        return self._current

    def get(self, key):
        return self._plans[label(key)]

    def history(self, key):
        return tuple(self._history[label(key)])

    def pending(self, key):
        plan = self.get(key)
        if self._current != plan.key:
            return ()
        return plan.steps[len(self._history[plan.key]):]

    def event(self, key):
        key = self.get(key).key
        return f"turn/{key}/{len(self._history[key]) + 1}" if key == self._current else None

    def _log(self, start, *details):
        journal = self._session._journal
        family = "turn"
        if details[0] == "plan":
            steps = self.get(details[1]).steps
            if any(isinstance(step.action, ExchangeAction) for step in steps):
                family = "fight"
            elif any(isinstance(step.action, MarketTask) for step in steps):
                family = "livelihood"
            elif any(isinstance(step.action, (QuietPractice, Exercise)) for step in steps):
                family = "practicework"
            elif any(isinstance(step.action, StreetTask) and step.action.task in sect_play.ACTIONS
                   for step in steps):
                family = "sectwork"
            elif any(isinstance(step.action, StreetTask) and step.action.task in neighbours.ACTIONS
                   for step in steps):
                family = "neighbourwork"
            elif any(isinstance(step.action, StreetTask) for step in steps):
                family = "streetwork"
            elif any(isinstance(step.action, CityTask) for step in steps):
                family = "citywork"
            elif any(isinstance(step.action, Fieldwork) for step in steps):
                family = "fieldwork"
        journal[start:] = [[family, *details, journal[start:]]]

    def plan(self, key, body, words, steps, *, limits, interrupt_for="A fresh decision", watch=()):
        """Bind the complete intent once. Do not speak, spend or draw a die here."""
        c = self._session
        key, body, limits, interrupt_for = map(label, (key, body, limits, interrupt_for))
        label(words)
        steps, watch = tuple(steps), _distinct(watch)
        if not steps or any(type(s) is not Step for s in steps):
            raise ValueError("specify the ordered parts of the instruction")
        if key in self._plans:
            old = self.get(key)
            if (old.body, old.words, old.steps, old.limits, old.interrupt_for, old.watch) != (
                    body, words, steps, limits, interrupt_for, watch):
                raise ValueError("this instruction ID already describes different work")
            return old
        if self.current() or c.intervals.current():
            raise ValueError("finish or redirect the current work before beginning another turn")
        person = c.people.owner(body)
        c.harvest._present(body, c.atlas.position(body))
        for subject in watch:
            c.longevity.exposure(subject)
        bindings = []
        for step in steps:
            if isinstance(step.action, ExchangeAction):
                if len(steps) != 1 or step.paces != c.combat.assess(step.action).paces:
                    raise ValueError("plan one exchange with both parties' exact effort")
            elif any(p.body != body for p in step.paces):
                raise ValueError("a player instruction may only spend that body's own reserves")
            a = step.action
            if isinstance(a, MarketTask) and step.paces != a.paces(body):
                raise ValueError("include the cost of labour")
            if isinstance(a, Exercise) and step.paces != a.paces(body):
                raise ValueError("include the full cost of the exercise")
            if isinstance(a, QuietPractice) and step.paces != (a.pace(body),):
                raise ValueError("include the full cost of meditation")
            if isinstance(a, Say):
                binding = tuple(c.people.owner(b) for b in a.witnesses)
            else:
                binding = () if a is None else a.bind(c, body)
            bindings.append(binding)
        start = len(c._journal)
        c.directions.plan(key, body, [s.clause for s in steps], limits=limits, intention=words)
        plan = Plan(key, body, person, words, steps, tuple(bindings), limits, interrupt_for, watch)
        self._plans[key] = plan
        self._history[key] = []
        self._current = key
        self._log(start, "plan", key, body, words, [s.record() for s in steps], limits,
                  interrupt_for, watch, bindings)
        return plan

    def submit(self, *, key, words, steps, limits, interrupt_for="A fresh decision", watch=()):
        """Run a keeper-authored plan from a verified scene in the current viewpoint."""
        c = self._session
        body = c.scenes.body()
        if label(key) in self._plans:
            raise ValueError("use play_on to continue an existing instruction")
        if c.scenes.player() != c.people.owner(body):
            raise ValueError("recover the player's present body first")
        plan = self.plan(key, body, words, tuple(Step.read(s) for s in steps),
                         limits=limits, interrupt_for=interrupt_for, watch=watch)
        return self.play(plan.key)

    def _next(self, key):
        c = self._session
        if key != self._current:
            raise ValueError("select the active turn")
        plan = self.get(key)
        index = len(self._history[key])
        step = plan.steps[index]
        if c.directions.ready(key) != step.clause or len(c.directions.completed(key)) != index:
            raise ValueError("the remaining instruction has changed")
        return plan, step, plan.bindings[index]

    def _duration(self, plan, step, binding):
        c, a = self._session, step.action
        if a is None or isinstance(a, Say):
            return step.duration
        if isinstance(a, Attempt):
            a.check(c, plan.body, binding, event=self.event(plan.key))
            return step.duration
        if isinstance(a, Exercise):
            test = a.comparison(c, plan.body)
            test.check(c, plan.body, test.bind(c, plan.body), event=self.event(plan.key))
        return minutes(a.check(c, plan.body, binding))

    def _present(self, key):
        """An NPC due now needs an actor and a watch, even before an instant purchase."""
        c, plan = self._session, self.get(key)
        if key != self.current() or self._span or not c.intervals.due():
            raise ValueError("only settle the current instant before taking a step")
        if c.people.owner(plan.body) != plan.person:
            raise ValueError("the instructed body has changed hands")
        first = len(c._journal)
        event = f"{self.event(key)}/present/{first}"
        world = c.atlas.place(c.atlas.position(plan.body)).world
        self._starting = True
        try:
            c.intervals.begin(event, plan.body, c.reading(world), activity="Before acting",
                              limits=plan.limits, interrupt_for=plan.interrupt_for)
        finally:
            self._starting = False
        self._span, self._departure = event, None
        self._log(first, "present", key, event)

    def _release(self, key):
        c = self._session
        span = c.intervals._active()
        if (key != self.current() or not self._span or self._span == self.event(key)
                or c.intervals.due() or span.paused or span.start != span.until):
            raise ValueError("the present instant still needs a decision")
        first = len(c._journal)
        self._span = None
        c.intervals.end("Ready to reconsider the instruction.")
        self._log(first, "release", key)

    def _begin(self, key):
        c = self._session
        plan, step, binding = self._next(key)
        duration = self._duration(plan, step, binding)
        if isinstance(step.action, ExchangeAction) and c.combat.assess(step.action).paces != step.paces:
            raise ValueError("reassess both combatants' effort")
        if not duration or self._span or c.intervals.due():
            raise ValueError("start only one positive interval")
        world = c.atlas.place(c.atlas.position(plan.body)).world
        for p in step.paces:
            c.endurance.require(p.body, *p.uses)
            pool = c.reserves.get(p.body, p.pool)
            if p.draw > pool.outlet or p.draw and pool.innate and not p.consequence:
                raise ValueError("the pool cannot sustain that effort on these terms")
            if p.support_world is not None and not c.cosmos.supported(p.support_world):
                raise ValueError("the source of this effort is unavailable")
        start = len(c._journal)
        event = self.event(key)
        departure = None
        if isinstance(step.action, Travel):
            leg, _ = step.action._leg(c, plan.body, binding, c.reading(world))
            departure = leg.departure
        self._starting = True
        try:
            c.intervals.begin(event, plan.body, c.reading(world) + duration, activity=step.clause.text,
                              limits=plan.limits, interrupt_for=plan.interrupt_for)
        finally:
            self._starting = False
        self._span = event
        self._departure = departure
        self._slices = 0
        self._log(start, "begin", key, event)

    def travelling(self, body):
        """Between stops, an atlas origin is no longer a face-to-face meeting place."""
        if not self._span or self._departure is None:
            return False
        c = self._session
        span = c.intervals._active()
        return span.body == body and c.reading(span.world) > self._departure

    def _validate(self):
        c = self._session
        plan, step, binding = self._next(self._current)
        span = c.intervals._active()
        if (c.intervals._current != self._span or self.event(plan.key) != self._span
                or span.start + span.elapsed != c.reading(span.world)):
            raise ValueError("the action and the authorised watch no longer agree")
        if isinstance(step.action, (Travel, Practice, Fieldwork, CityTask, StreetTask, QuietPractice, Exercise, MarketTask, ExchangeAction)):
            checked = step.action.validate(c, plan.body, binding, start=span.start)
            if isinstance(step.action, ExchangeAction) and checked.paces != step.paces:
                raise ValueError("the required combat effort has changed")
        elif isinstance(step.action, Attempt):
            step.action.check(c, plan.body, binding, event=self._span)
        return plan, step, span

    def _advance(self, until):
        """Advance every local clock and each pace together to the next real boundary."""
        c = self._session
        plan, step, span = self._validate()
        if plan.watch and until > c.history.review(watch=plan.watch).boundary.local:
            raise ValueError("reassess the watched life before advancing")
        start = len(c._journal)
        self._stepping = True
        try:
            if step.paces:
                if not c.endurance.preview(*step.paces, until=until).boundary.duration:
                    return False
                c.endurance.step(f"{self._span}/effort/{self._slices + 1}", *step.paces,
                                 reason=step.clause.text, until=until)
            else:
                c.intervals.step(until=until)
        finally:
            self._stepping = False
        self._slices += 1
        self._log(start, "advance", plan.key, self._span, until)
        return True

    def _commit(self, key, *, face=None, manual=None):
        c = self._session
        plan, step, binding = self._next(key)
        a, event = step.action, self.event(key)
        if (a is None) != (manual is not None) or c.intervals.due():
            raise ValueError("resolve only the requested step after all due decisions")
        if self._span:
            _, _, span = self._validate()
            if plan.watch and c.history.review(watch=plan.watch).reassess:
                raise ValueError("reassess the watched life before completing the step")
            if span.paused or span.start + span.elapsed != span.until:
                raise ValueError("the authorised time is still in progress")
            start = span.start
        else:
            if self._duration(plan, step, binding):
                raise ValueError("the timed step has not yet begun")
            start = c.reading(c.atlas.place(c.atlas.position(plan.body)).world)
        first = len(c._journal)
        result, used = "success", None
        if isinstance(a, Say):
            if tuple(c.people.owner(b) for b in a.witnesses) != binding:
                raise ValueError("the intended witnesses have changed")
            self._speaking = True
            try:
                line = c.directions.speak(key, event, a.subject, source=a.source,
                                          wording=a.wording, witnesses=a.witnesses, about=a.about)
            finally:
                self._speaking = False
            text = line.outcome
        else:
            if a is None:
                text = label(manual)
            elif isinstance(a, Attempt):
                draw = step.face if step.face is not None else face
                text, result, used = a.finish(c, plan.body, event, binding, face=draw)
            elif isinstance(a, (Exercise, ExchangeAction)):
                draw = step.face if step.face is not None else face
                text, result, used = a.finish(c, plan.body, event, binding, start=start, face=draw)
            elif isinstance(a, Travel):
                text, result = a.finish(c, plan.body, event, binding, start=start,
                                        location=step.location)
            else:
                text, result = a.finish(c, plan.body, event, binding, start=start)
            c.directions._finish(key, text)
        if self._span:
            self._span = None
            c.intervals.end("Instruction step resolved.")
        contacts = [plan.body, step.clause.listener]
        if isinstance(a, Say):
            contacts.extend(a.witnesses)
        elif isinstance(a, Buy):
            contacts.append(a.seller)
        elif isinstance(a, MarketTask):
            contacts.append(binding[3])
        elif isinstance(a, ExchangeAction):
            contacts.extend((a.actor, a.target))
        elif isinstance(a, Attempt):
            contacts.append(a.target)
        for body in contacts:
            if body:
                c.background._last_present[c.people.owner(body)] = c.now
        row = Outcome(event, c.now, result, text, used)
        self._history[key].append(row)
        if not self.pending(key):
            self._current = None
        self._log(first, "finish", key, event, asdict(row))
        return row

    def settle(self, key, event, *, outcome):
        """Close only this GM ruling. Use Archive.apply when adding other effects."""
        key = self.get(key).key
        if label(event) != self.event(key):
            raise ValueError("select the exact unfinished step")
        return self._commit(key, manual=label(outcome))

    def cancel(self, key, *, reason):
        """Leave spent time, costs, testimony and all completed steps in place."""
        c = self._session
        key, reason = label(key), label(reason)
        if key != self.current() or c.intervals.due():
            raise ValueError("finish current rulings before withdrawing the active turn")
        first = len(c._journal)
        if self._span:
            self._span = None
            c.intervals.end(reason)
        self._current = None
        c.directions.cancel(key, reason=reason)
        self._log(first, "cancel", key, reason)

    def run(self, key, *, limit=256):
        """Play authorised steps. A fresh call continues after a resolved setback."""
        _count(limit)
        c, plan = self._session, self.get(key)
        key = plan.key
        count = len(self._history[key])
        reminders = ()

        def stop(reason, detail="", batch=None):
            return Stop(reason, c.now, self.event(key), tuple(self._history[key][count:]),
                        c.intervals.due(), detail, batch.disputed if batch else (),
                        batch.reassess if batch else (), reminders)

        while True:
            if key != self.current():
                return stop("cancelled" if c.directions.cancellation(key) else "complete")
            if not limit:
                return stop("limit")
            try:
                if not self._span and c.intervals.due():
                    self._present(key)
                if self._span and self._span != self.event(key):
                    batch = c.background.run(limit=limit)
                    limit -= len(batch.decisions)
                    reminders = batch.reminders
                    if batch.reason != "endpoint":
                        return stop(batch.reason, batch=batch)
                    self._release(key)
                    if reminders:
                        return stop('reminder')
                    continue
                _, step, binding = self._next(key)
                if not self._span and self._duration(plan, step, binding):
                    self._begin(key)
                if self._span:
                    self._validate()
                    batch = c.background.run(limit=limit)
                    limit -= len(batch.decisions)
                    reminders = batch.reminders
                    if batch.reason != "endpoint":
                        return stop(batch.reason, batch=batch)
                    if not limit:
                        return stop("limit")
                if step.action is None:
                    return stop("ruling")
                row = self._commit(key)
            except (KeyError, ValueError) as exc:
                return stop("blocked", str(exc))
            if row.result != "success":
                return stop(row.result)
            if reminders and self.current():
                return stop("reminder")
            limit -= 1

    def _message(self, review, plan):
        """Only a genuine line received by this player at the present instant."""
        c = self._session
        if not review.startswith("review/"):
            return None
        key = review[len("review/"):].rpartition("/")[0]
        rows = c.background._decisions.get(key)
        if not rows:
            return None
        d = rows[-1]
        a = d.choice.action
        if (d.review != review or d.when != c.now or not isinstance(a, (Invite, Relay))
                or a.guest != plan.body or (d.event, plan.person) not in c.scenes._receipts):
            return None
        if isinstance(a, Invite) and not any(p.review == review for p in c.requests.pending()):
            return None
        return d

    def play(self, key, *, limit=256):
        """Render public outcomes and the exact incoming line, never keeper notes."""
        c, plan = self._session, self.get(key)
        if self.current() != plan.key or c.people.owner(plan.body) != plan.person:
            raise ValueError("select a current instruction for this player")
        location = "Here"
        report = self.run(plan.key, limit=limit)
        arrived = c.atlas.arrived(plan.body)
        if (c.scenes._stops and c.scenes._viewpoint == plan.body
                and c.scenes._stops[-1][1] == plan.person and c.scenes._stops[-1][2].when >= arrived):
            location = c.scenes._stops[-1][2].location
        for i, outcome in enumerate(self._history[plan.key]):
            step = plan.steps[i]
            if (isinstance(step.action, Travel) and outcome.when == arrived
                    and plan.bindings[i][4] == c.atlas.position(plan.body)):
                location = step.location or "At your destination"
        if self.travelling(plan.body):
            location = "On the way"
        lines = [*report.reminders, *(o.text for o in report.outcomes)]
        last = None
        for review in report.due:
            if (d := self._message(review, plan)) is not None:
                a = d.choice.action
                replies = c.requests.history(review)
                line = replies[-1].line if replies else d.event
                line = c.requests._clarifications.get(line, line)
                receipt = c.scenes._receipts[line, plan.person]
                for i, account in enumerate(c.scenes.recall(plan.person, a.subject)):
                    if account is receipt:
                        last = (a.subject, i)
                        break
                lines.append(c.requests._moment(d))
                break
        needs_gm = ("ruling", "paused", "lifespan", "conflict", "overdue")
        if report.detail or report.reason in needs_gm or (report.reason == "question" and last is None):
            lines.append("The action pauses here for the game master.")
        elif report.reason == "depleted":
            lines.append("You cannot sustain this effort any longer.")
        elif report.reason == "reminder":
            lines.append("Your instruction is paused. You can continue from here.")
        elif report.reason == "limit":
            lines.append("Your instruction is still in progress.")
        company = ()
        if (last is None and report.reason == "complete" and report.outcomes
                and isinstance(plan.steps[-1].action, Travel)):
            company, last = c.exploration._welcome(plan.body)
        elif (last is None and report.reason == "complete" and report.outcomes
              and isinstance(plan.steps[-1].action, StreetTask)):
            company, last = neighbours.addressed(c, plan.steps[-1].action, lines)
        return c.scenes.pause(plan.body, "\n".join(lines) or "You pause.", location=location,
                              company=company, last=last, awaiting="What do you say or do?")

    def redirect(self, body, *, reason):
        """Leave a legacy watch at the present instant after resolving its questions."""
        c = self._session
        span, _ = c.requests._view()
        if self.current() or span.body != label(body) or span.paused:
            raise ValueError("finish the current decision before redirecting the watch")
        return c.intervals.end(label(reason))

    def respond(self, key, words, *, source="You"):
        """Answer a direct line or a messenger. Keep proposals and private reviews distinct."""
        c = self._session
        key, source = label(key), label(source)
        label(words)
        if c.intervals.current() is None:
            if self.current() or c.intervals.due() or key in c.directions._orders:
                raise ValueError("resolve the pending work before a fresh reply")
            line = c.scenes.addressed()
            c.scenes.unused(f"turn/{key}/1")
            step = Step(Clause("quote", words, listener=line.body), Say(line.subject, source))
            self.plan(key, c.scenes.body(), words, (step,), limits="Only the words supplied.")
            return self.play(key)
        span, still = c.requests._view()
        due = c.intervals.due()
        if span.paused or len(due) != 1 or key in c.directions._orders:
            raise ValueError("use a fresh reply at one displayed message")
        review, = due
        d = self._message(review, span)
        if (not d or not isinstance(d.choice.action, Relay)
                or still.last is not c.scenes._receipts[d.event, span.person]
                or c.intervals.next_at(review) != d.local
                or c.reading(c.intervals.get(review).world) != d.local):
            raise ValueError("speak only to the messenger on display")
        line = c.scenes.speech(d.event)
        row = c.background._plans[d.key][d.revision - 1]
        if (line.body != row.ambition.body or c.people.owner(line.body) != row.owner
                or row.contacts[d.choice.index] != span.person or line.to != (span.body,)
                or c.atlas.position(line.body) != line.place):
            raise ValueError("the original messenger is no longer here")
        c.harvest._present(span.body, line.place)
        c.scenes._listener(line.body, "hearing")
        event = f"turn/{key}/1"
        c.scenes.unused(event)
        clause = Clause("quote", words, listener=line.body)
        step = Step(clause, Say(line.subject, source))
        c.intervals.resolve(review, "The listener answers the messenger.")
        if self.current():
            # A brief reply does not cancel a longer delegated instruction.
            c.scenes.say(event, span.body, line.subject, words, source=source, to=(line.body,))
            return c.scenes.pause(span.body, "You answer.", location=still.location,
                                  last=line.subject, awaiting="What do you do next?")
        c.intervals.end("The player takes the floor.")
        self.plan(key, span.body, words, (step,), limits="Only the words supplied.")
        return self.play(key)

    def _replay(self, details):
        match details:
            case ["plan", key, body, words, list() as steps, limits, pause, watch, _, _]:
                if key in self._plans:
                    raise ValueError("duplicate turn")
                self.plan(key, body, words, [Step.read(s) for s in steps],
                          limits=limits, interrupt_for=pause, watch=watch)
            case ["present", key, _, _]:
                self._present(key)
            case ["release", key, _]:
                self._release(key)
            case ["begin", key, _, _]:
                self._begin(key)
            case ["advance", key, event, until, _]:
                if key != self.current() or event != self._span or not self._advance(_exact(until)):
                    raise ValueError("invalid extent of effort")
            case ["finish", key, event, dict() as outcome, _]:
                action = self._next(key)[1].action
                face = outcome["face"]
                if isinstance(action, Exercise) or isinstance(action, Attempt) and action.basis is None:
                    if type(face) is not int or not 1 <= face <= 20:
                        raise ValueError("missing recorded die")
                if action is None:
                    self.settle(key, event, outcome=outcome["text"])
                else:
                    self._commit(key, face=face)
            case ["cancel", key, reason, _]:
                self.cancel(key, reason=reason)
            case _:
                raise ValueError("unknown turn event")
        if _wire(self._session._journal[-1][1:]) != _wire(details):
            raise ValueError("turn or consequences differ from the journal")
