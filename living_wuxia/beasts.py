"""XIII.1, 3–6. A species, a living individual and changes that belong to that life."""

from dataclasses import asdict, dataclass, replace
from fractions import Fraction

from .channels import _number
from .geography import label
from .harvest import _count
from .identity import Body, _Record
from .routes import minutes
from .training import _distinct


@dataclass(frozen=True, slots=True)
class Species(_Record):
    name: str
    nourishment: str
    perception: str
    movement: str
    rest: str
    renewal: str
    learning: str
    qi: str
    instincts: tuple[str, ...] = ()
    habitat: str = ""


@dataclass(frozen=True, slots=True)
class Beast(_Record):
    """The key is a person, even for a non-speaking beast. Position belongs to Atlas."""

    species: str
    maturity: str
    intelligence: str
    personality: str
    history: str
    aim: str
    fear: str
    bloodline: str = ""
    potential: str = ""
    core: str = ""
    standing: str = ""
    territory: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class LifeStage:
    when: Fraction
    lived: Fraction
    beast: Beast
    reason: str


@dataclass(frozen=True, slots=True)
class Behaviour(_Record):
    action: str
    cue: str
    sense: str
    teaching: str
    limit: str
    conditions: tuple[str, ...] = ()
    traits: tuple[str, ...] = ()
    expressions: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class Lesson:
    when: Fraction
    body: str
    pupil: str
    behaviour: Behaviour
    teacher: str | None
    course: str | None
    entry: int | None
    evidence: str
    reliable: bool


@dataclass(frozen=True, slots=True)
class Response:
    when: Fraction
    body: str
    lesson: str
    context: tuple[str, ...]
    attempted: bool
    outcome: str
    costs: tuple[tuple[str, Fraction], ...]


@dataclass(frozen=True, slots=True)
class ChangePath(_Record):
    """A keeper's open question, including what can go wrong before the outcome."""

    faculty: str
    pressure: str
    support: str
    sign: str
    hazard: str
    traits: tuple[str, ...] = ()
    expressions: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class Evolution:
    when: Fraction
    lived: Fraction
    person: str
    body: str
    before: Body
    path: ChangePath
    interval: Fraction
    lessons: tuple[str, ...]
    prior_forms: int
    resolved: Fraction | None = None
    outcome: str = ""
    evidence: str = ""
    cost: str = ""
    limits: str = ""
    legacy: str = ""
    after: Body | None = None
    lot: str | None = None
    quantity: int = 0
    costs: tuple[tuple[str, Fraction], ...] = ()


class Beasts:
    def __init__(self, session):
        self._session = session
        self._species: dict[str, Species] = {}
        self._lives: dict[str, list[LifeStage]] = {}
        self._lessons: dict[str, Lesson] = {}
        self._responses: list[Response] = []
        self._changes: dict[str, Evolution] = {}
        # One response per reported cue, rebuilt by decisions on journal replay.
        self._before_lesson = {}
        self._answered = set()
        self._rung = set()

    def _log(self, *event):
        self._session._journal.append(["beast", *event])

    def describe(self, key, species: Species):
        key = label(key)
        if key in self._species or not isinstance(species, Species):
            raise ValueError("describe a new species")
        self._species[key] = species
        self._log("species", key, asdict(species))

    def species(self, key) -> Species:
        return self._species[label(key)]

    def get(self, person) -> Beast:
        return self._lives[label(person)][-1].beast

    def history(self, person) -> tuple[LifeStage, ...]:
        return tuple(self._lives[label(person)])

    def _stage(self, person, beast, reason):
        c = self._session
        life = c.people.experience(person)
        if life.state == "ended" or not isinstance(beast, Beast):
            raise ValueError("expected a living individual")
        self.species(beast.species)
        for place in beast.territory:
            c.atlas.place(place)
        self._lives.setdefault(person, []).append(LifeStage(c.now, life.elapsed, beast, reason))

    def identify(self, person, beast: Beast):
        person = label(person)
        if person in self._lives or not isinstance(beast, Beast):
            raise ValueError("give a new individual's history")
        self._stage(person, beast, beast.history)
        self._log("identify", person, asdict(beast))

    def revise(self, person, beast: Beast, *, reason):
        person, reason = label(person), label(reason)
        self.get(person)
        self._stage(person, beast, reason)
        self._log("revise", person, asdict(beast), reason)

    def _actor(self, body):
        c = self._session
        person = c.people.owner(body)
        self.get(person)
        c.harvest._present(body, c.atlas.position(body))
        return person

    def lesson(self, key) -> Lesson:
        return self._lessons[label(key)]

    def learn(self, key, body, behaviour: Behaviour, *, evidence, reliable, teacher=None,
              course=None) -> Lesson:
        """Keep the demonstration, context and even an unreliable first attempt."""
        key, body, evidence = map(label, (key, body, evidence))
        person = self._actor(body)
        if key in self._lessons or not isinstance(behaviour, Behaviour) or type(reliable) is not bool:
            raise ValueError("identify a new lesson and its reliability")
        c, entry = self._session, None
        if behaviour.sense not in c.people.body(body).senses:
            raise ValueError("the pupil cannot sense the cue")
        if teacher is not None:
            teacher = label(teacher)
            c.harvest._present(teacher, c.atlas.position(body))
            if c.people.owner(teacher) == person:
                raise ValueError("name another teacher or record self-discovery")
        if course is not None:
            course = label(course)
            training = c.training.get(course)
            if (training.person != person or not training.history or not training.history[-1].spent
                    or training.history[-1].when != c.now):
                raise ValueError("use this pupil's just-recorded practice")
            entry = len(training.history) - 1
        if reliable and self._missing(body, behaviour, behaviour.conditions):
            raise ValueError("the pupil lacks the means to demonstrate this behaviour")
        row = Lesson(c.now, body, person, behaviour, teacher, course, entry, evidence, reliable)
        self._before_lesson[key] = len(c._accounts.get(person, ()))
        self._lessons[key] = row
        self._log("learn", key, body, asdict(behaviour), evidence, reliable, teacher, course)
        return row

    def _missing(self, body, skill, context):
        c = self._session
        form = c.people.body(body)
        needs = ((skill.conditions, context), ((skill.sense,), form.senses),
                 (skill.traits, form.traits), (skill.expressions, c.gifts.expressions(body)))
        return tuple(item for required, available in needs for item in required if item not in available)

    def missing(self, key, body, *, context=()) -> tuple[str, ...]:
        """Private check of a familiar response. It says nothing about willingness."""
        lesson, body = self.lesson(key), label(body)
        if self._actor(body) != lesson.pupil:
            raise ValueError("that experience belongs to a different individual")
        return self._missing(body, lesson.behaviour, _distinct(context))

    def respond(self, key, body, *, context=(), attempted, outcome, costs=None,
                consequence=None) -> Response:
        """Resolve a known cue. Refusal or a missed cue can be recorded without performing it."""
        key, body, outcome = map(label, (key, body, outcome))
        context = _distinct(context)
        missing = self.missing(key, body, context=context)
        if type(attempted) is not bool or (attempted and missing):
            raise ValueError("establish a way to sense and perform this response")
        c = self._session
        _, paid, _, consequence = c.reserves._spend(
            body, {} if costs is None else costs, reason=outcome, consequence=consequence)
        row = Response(c.now, body, key, context, attempted, outcome, tuple(paid.items()))
        self._responses.append(row)
        self._log("respond", key, body, context, attempted, outcome, paid, consequence)
        return row

    def responses(self, key):
        key = label(key)
        return tuple(row for row in self._responses if row.lesson == key)


    def evolution(self, key) -> Evolution:
        return self._changes[label(key)]

    def changes(self, person) -> tuple[Evolution, ...]:
        person = label(person)
        return tuple(entry for entry in self._changes.values() if entry.person == person)

    def _ready(self, body, path):
        c = self._session
        if (not set(path.traits) <= set(c.people.body(body).traits)
                or not set(path.expressions) <= c.gifts.expressions(body)):
            raise ValueError("this body lacks the basis for that change")

    def open(self, key, body, path: ChangePath, *, interval=0, lessons=()) -> Evolution:
        """Name an opportunity. The minimum lived interval belongs to this event alone."""
        key, body = map(label, (key, body))
        person = self._actor(body)
        if key in self._changes or not isinstance(path, ChangePath):
            raise ValueError("use a fresh key and a specific path")
        self._ready(body, path)
        lessons = _distinct(lessons)
        if any(self.lesson(k).pupil != person for k in lessons):
            raise ValueError("use this individual's own evidence")
        c = self._session
        row = Evolution(c.now, c.people.experience(person).elapsed, person, body,
                        c.people.body(body), path, minutes(interval), lessons, len(c.forms.history(body)))
        self._changes[key] = row
        self._log("open", key, body, asdict(path), row.interval, lessons)
        return row

    def _check_change(self, key, outcome, after, lot, quantity, costs, consequence):
        """Verify a single change without spending or altering the form."""
        c, pending = self._session, self.evolution(key)
        body = pending.body
        if pending.resolved is not None or c.people.owner(body) != pending.person:
            raise ValueError("expected an unresolved change of the same individual")
        life = c.people.experience(pending.person)
        if outcome not in ("stable", "partial", "temporary", "failed", "declined", "interrupted"):
            raise ValueError("unknown resolution")
        if outcome in ("interrupted", "declined"):
            if after is not None or costs or lot is not None or consequence is not None:
                raise ValueError("record any prior expenditure when it happened")
        else:
            if life.elapsed - pending.lived < pending.interval or life.state == "ended":
                raise ValueError("this living change has not run its course")
            if outcome in ("stable", "partial"):
                self._ready(body, pending.path)
            if outcome == "temporary":
                forms = c.forms.history(body)
                if (after is not None or len(forms) <= pending.prior_forms
                        or forms[-1].action != "assume"
                        or forms[-1].when < pending.when or forms[-1].before != pending.before
                        or c.people.body(body) != forms[-1].after):
                    raise ValueError("resolve a reversible shape through Forms first")
        if after is not None:
            if not isinstance(after, Body) or c.people.body(body) != pending.before:
                raise ValueError("account for intervening injury or changes to the body")
            if not set(pending.before.conditions) <= set(after.conditions):
                raise ValueError("address existing conditions explicitly before a change")
        _count(quantity, zero=True)
        if (lot is None) != (quantity == 0):
            raise ValueError("supply both a lot and a positive quantity or neither")
        if lot is not None:
            lot = label(lot)
            item = c.harvest._check(lot, quantity)
            if item.place != c.atlas.position(body):
                raise ValueError("the material must reach the creature")
        costs = {} if costs is None else costs
        if not isinstance(costs, dict):
            raise TypeError("expected a dictionary of costs")
        if costs or consequence is not None:
            c.reserves.check(body, costs, consequence=consequence)
        return pending, lot, costs

    def resolve(self, key, outcome, *, evidence, cost, limits, legacy, after=None,
                lot=None, quantity=0, costs=None, consequence=None) -> Evolution:
        """Adjudicate this change alone. Do not infer a realm, maturity, loyalty or skill."""
        key, outcome, evidence, cost, limits, legacy = map(
            label, (key, outcome, evidence, cost, limits, legacy))
        pending, lot, costs = self._check_change(key, outcome, after, lot, quantity, costs, consequence)
        body, c = pending.body, self._session
        paid = {}
        if costs or consequence is not None:
            _, paid, _, consequence = c.reserves._spend(body, costs, reason=cost,
                                                         consequence=consequence)
        if lot is not None:
            c.harvest._use(lot, quantity, cost)
        if after is not None:
            c.people._change_form(body, after, evidence)
        row = replace(pending, resolved=c.now, outcome=outcome, evidence=evidence, cost=cost,
                      limits=limits, legacy=legacy, after=c.people.body(body), lot=lot,
                      quantity=quantity, costs=tuple(paid.items()))
        self._changes[key] = row
        self._log("resolve", key, outcome, evidence, cost, limits, legacy,
                  asdict(after) if after is not None else None, lot, quantity, paid, consequence)
        return row

    def _replay(self, event):
        match event:
            case ["species", key, dict() as data]:
                self.describe(key, Species(**data))
            case ["identify", person, dict() as data]:
                self.identify(person, Beast(**data))
            case ["revise", person, dict() as data, reason]:
                self.revise(person, Beast(**data), reason=reason)
            case ["learn", key, body, dict() as data, evidence, reliable, teacher, course]:
                self.learn(key, body, Behaviour(**data), evidence=evidence, reliable=reliable,
                           teacher=teacher, course=course)
            case ["respond", key, body, context, attempted, result, dict() as costs, consequence]:
                self.respond(key, body, context=context, attempted=attempted, outcome=result,
                             costs={k: _number(v) for k, v in costs.items()}, consequence=consequence)
            case ["open", key, body, dict() as data, interval, lessons]:
                self.open(key, body, ChangePath(**data), interval=_number(interval), lessons=lessons)
            case ["resolve", key, outcome, evidence, cost, limits, legacy, after,
                  lot, quantity, dict() as costs, consequence]:
                self.resolve(key, outcome, evidence=evidence, cost=cost, limits=limits, legacy=legacy,
                             after=Body(**after) if after is not None else None, lot=lot,
                             quantity=quantity, costs={k: _number(v) for k, v in costs.items()},
                             consequence=consequence)
            case _:
                raise ValueError("unknown beast event")
