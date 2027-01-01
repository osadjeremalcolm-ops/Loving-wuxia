"""XIII.3–11. A beast's own experience, learned responses and voluntary choices."""

from dataclasses import KW_ONLY, dataclass, replace

from .background_careers import _occupied
from .background_news import _check, _latest
from .beasts import Behaviour, ChangePath
from .geography import _fields
from .harvest import _count
from .identity import Body
from .routines import Routine
from .training import _distinct


def _record(action, name, cls):
    value = getattr(action, name)
    if isinstance(value, dict):
        object.__setattr__(action, name, cls(**value))
    elif type(value) is not cls:
        raise TypeError(f"expected a {cls.__name__}")


def _payment(action, amount):
    _count(amount, zero=True)
    if action.pool != "" or amount:
        _fields(action, required=("pool",))
        _count(amount)


def _receipt(c, owner, subject):
    """Use the observer's full receipt order, even across topics at the same instant."""
    _, report = _latest(c, owner, subject)
    if report is None:
        return None, None
    positions = c.scenes._topics[owner][subject]
    index = next(i for i in reversed(positions) if c._accounts[owner][i] is report)
    return index, report


class _Animal:
    __slots__ = ()

    def validate(self, c, body, place):
        c.beasts.get(c.people.owner(body))

    def blocked(self, c, body, place, protected):
        try:
            owner = c.beasts._actor(body)
            if owner in protected:
                return "This individual retains the choice."
            self._prepare(c, body, owner, place, protected)
        except KeyError:
            return "The expected evidence or participant is unavailable."
        except ValueError as exc:
            return str(exc)
        return ""


@dataclass(frozen=True, slots=True)
class LearnCue(_Animal):
    """Complete one practice interval, alone or by mutual arrangement."""

    lesson: str
    behaviour: Behaviour
    minutes: int
    evidence: str
    _: KW_ONLY
    reliable: bool = True
    tutor: str = ""
    agreement: str = ""

    def __post_init__(self):
        _fields(self, required=("lesson", "evidence"))
        _record(self, "behaviour", Behaviour)
        _count(self.minutes)
        if type(self.reliable) is not bool:
            raise TypeError("state whether the behaviour is reliable")
        if (self.tutor, self.agreement) != ("", ""):
            _fields(self, required=("tutor", "agreement"))

    @property
    def terms(self):
        b = self.behaviour
        return (f"Practise {b.action!r} on {b.cue!r} by {b.teaching!r} for {self.minutes} "
                f"minutes. Sense {b.sense!r}. Conditions {b.conditions!r}. Traits {b.traits!r}. "
                f"Expressions {b.expressions!r}. Limit {b.limit!r}. Lesson {self.lesson!r}.")

    def validate(self, c, body, place):
        _Animal.validate(self, c, body, place)
        if self.tutor and c.people.owner(self.tutor) == c.people.owner(body):
            raise ValueError("a tutor must be a separate individual")

    def claims(self, c, body, place):
        yield f"lesson/{self.lesson}"
        if self.tutor:
            yield f"person/{c.people.owner(self.tutor)}"
            yield f"agreement/{self.agreement}"

    def reserved(self, c, protected):
        return c.people._owners.get(self.tutor) in protected

    def prompt(self, c, owner):
        if self.lesson in c.beasts._lessons:
            return ""
        return self.terms

    def _prepare(self, c, body, owner, place, protected):
        if not self.prompt(c, owner):
            raise ValueError("This lesson has already been recorded.")
        b = self.behaviour
        if (b.sense not in c.people.body(body).senses or not c.people.mind(owner).can_sense(body)
                or self.reliable and c.beasts._missing(body, b, b.conditions)):
            raise ValueError("The pupil cannot demonstrate this lesson in its current form.")
        world = c.atlas.place(place).world
        start = c.reading(world) - self.minutes
        participants = [owner]
        since = c.beasts.history(owner)[0].when
        if self.tutor:
            teacher = c.people.owner(self.tutor)
            offer = c.social.proposal(self.agreement)
            if (teacher in protected or teacher == owner or offer.terms != self.terms
                    or set(offer.participants) != {owner, teacher} or offer.consequences is not None
                    or not c.social.agreed(self.agreement)):
                raise ValueError("The pair must agree to this specific lesson.")
            participants.append(teacher)
            since = max(since, c.social.answers(self.agreement)[-1].when)
        for who in (body, self.tutor) if self.tutor else (body,):
            person = c.people.owner(who)
            c.harvest._present(who, place)
            use = "teach" if who == self.tutor else "learn"
            since = max(since, c.atlas.arrived(who), c.background._last_present.get(person, 0),
                        c.endurance.usable_since(who, *dict.fromkeys((use, b.action))))
            if _occupied(c, person, place, self.minutes):
                raise ValueError("An existing duty interrupts this lesson.")
        if start < c.history.reading_at(world, since):
            raise ValueError("Allow a full session after both participants are ready.")
        return Routine(world, b.action, start, self.minutes, place=place,
                       participants=tuple(participants))

    def succeeds(self, c):
        return self.reliable

    def apply(self, c, body, place, key, reason):
        owner, protected = c.beasts._actor(body), c.background.protected()
        if owner in protected:
            raise ValueError("The pupil retains this decision.")
        routine = self._prepare(c, body, owner, place, protected)
        c.calendar.add(f"background/beast/{key}", routine)
        c.beasts.learn(self.lesson, body, self.behaviour, evidence=self.evidence,
                       reliable=self.reliable, teacher=self.tutor or None)
        return self.evidence


@dataclass(frozen=True, slots=True)
class AnswerCue(_Animal):
    """A fresh, perceived cue can prompt a performance or a refusal, once."""

    lesson: str
    subject: str
    outcome: str
    _: KW_ONLY
    context: tuple[str, ...] = ()
    attempted: bool = True
    pool: str = ""
    cost: int = 0
    bond: str = ""
    ward: str = ""

    def __post_init__(self):
        _fields(self, required=("lesson", "subject", "outcome"))
        object.__setattr__(self, "context", _distinct(self.context))
        if type(self.attempted) is not bool or (not self.attempted and self.cost):
            raise ValueError("specify a performed response or an uncharged refusal")
        _payment(self, self.cost)
        if (self.bond, self.ward) != ("", ""):
            _fields(self, required=("bond", "ward"))

    @property
    def guest(self):
        return self.ward

    def claims(self, c, body, place):
        yield f"lesson/{self.lesson}"
        if self.ward:
            yield f"person/{c.people.owner(self.ward)}"
            yield f"bond/{self.bond}"

    def reserved(self, c, protected):
        return c.people._owners.get(self.ward) in protected

    def prompt(self, c, owner):
        lesson = c.beasts._lessons.get(self.lesson)
        index, report = _receipt(c, owner, self.subject)
        if (not lesson or lesson.pupil != owner or not report or index < c.beasts._before_lesson[self.lesson]
                or report.statement != lesson.behaviour.cue or (owner, index) in c.beasts._answered):
            return ""
        return report.statement

    def _prepare(self, c, body, owner, place, protected):
        if not self.prompt(c, owner):
            raise ValueError("No fresh cue for this individual.")
        row = c.beasts.lesson(self.lesson)
        if not c.people.mind(owner).can_sense(body) or row.behaviour.sense not in c.people.body(body).senses:
            raise ValueError("The animal cannot sense the cue.")
        if self.ward:
            roll = c.companions.rolls(self.bond)[-1]
            if (self.reserved(c, protected) or roll.body != body or roll.guardian != owner
                    or not c.companions.ready(self.bond, self.ward)
                    or not c.social.agreed(c.karma.binding(self.bond).proposal)):
                raise ValueError("The current guardian promise does not cover this action.")
        if self.attempted:
            c.endurance.require(body, row.behaviour.action)
            if not row.reliable or c.beasts.missing(self.lesson, body, context=self.context):
                raise ValueError("The learned response is unreliable or the circumstances have changed.")
            if self.pool:
                c.reserves.check(body, {self.pool: self.cost})

    def succeeds(self, c):
        return self.attempted

    def apply(self, c, body, place, key, reason):
        _check(self, c, body, place)
        c.beasts.respond(self.lesson, body, context=self.context, attempted=self.attempted,
                         outcome=self.outcome, costs={self.pool: self.cost} if self.pool else {})
        owner = c.people.owner(body)
        c.beasts._answered.add((owner, _receipt(c, owner, self.subject)[0]))
        return self.outcome


@dataclass(frozen=True, slots=True)
class MatureBeast(_Animal):
    """Record only a named transition supported by time lived at the previous stage."""

    stage: str
    maturity: str
    lived: int
    evidence: str

    def __post_init__(self):
        _fields(self, required=("stage", "maturity", "evidence"))
        _count(self.lived)
        if self.stage == self.maturity:
            raise ValueError("choose a different maturity")

    def prompt(self, c, owner):
        if c.beasts.get(owner).maturity != self.stage:
            return ""
        return self.stage

    def _prepare(self, c, body, owner, place, protected):
        if not self.prompt(c, owner):
            raise ValueError("The animal has already left that stage.")
        history = c.beasts.history(owner)
        since = history[-1].lived
        for row in reversed(history[:-1]):
            if row.beast.maturity != self.stage:
                break
            since = row.lived
        if c.people.experience(owner).elapsed - since < self.lived:
            raise ValueError("This individual has not lived long enough at this stage.")

    def apply(self, c, body, place, key, reason):
        _check(self, c, body, place)
        owner = c.people.owner(body)
        updated = replace(c.beasts.get(owner), maturity=self.maturity)
        c.beasts.revise(owner, updated, reason=self.evidence)
        return self.evidence


@dataclass(frozen=True, slots=True)
class BeginChange(_Animal):
    """Open an individual possibility from demonstrated capacities and lessons."""

    change: str
    path: ChangePath
    interval: int
    _: KW_ONLY
    lessons: tuple[str, ...] = ()

    def __post_init__(self):
        _fields(self, required=("change",))
        _record(self, "path", ChangePath)
        _count(self.interval, zero=True)
        object.__setattr__(self, "lessons", _distinct(self.lessons))

    def claims(self, c, body, place):
        return (f"evolution/{self.change}", *(f"lesson/{key}" for key in self.lessons))

    def prompt(self, c, owner):
        if self.change in c.beasts._changes:
            return ""
        return self.path.sign

    def _prepare(self, c, body, owner, place, protected):
        if not self.prompt(c, owner):
            raise ValueError("This possibility is already recorded.")
        c.beasts._ready(body, self.path)
        if any(c.beasts.lesson(k).pupil != owner or not c.beasts.lesson(k).reliable
               for k in self.lessons):
            raise ValueError("Use the animal's own reliable lessons.")

    def apply(self, c, body, place, key, reason):
        _check(self, c, body, place)
        c.beasts.open(self.change, body, self.path, interval=self.interval, lessons=self.lessons)
        return self.path.sign


@dataclass(frozen=True, slots=True)
class ResolveChange(_Animal):
    """Settle one opening. A failed attempt can still consume the animal's own resources."""

    change: str
    outcome: str
    evidence: str
    cost: str
    limits: str
    legacy: str
    _: KW_ONLY
    after: Body | None = None
    pool: str = ""
    amount: int = 0
    lot: str = ""
    quantity: int = 0

    def __post_init__(self):
        _fields(self, required=("change", "outcome", "evidence", "cost", "limits", "legacy"))
        if self.outcome not in ("stable", "partial", "temporary", "failed", "declined", "interrupted"):
            raise ValueError("choose a recognised finding")
        if self.after is not None:
            _record(self, "after", Body)
            if self.outcome not in ("stable", "partial"):
                raise ValueError("use a permanent body revision only for a lasting result")
        _payment(self, self.amount)
        _count(self.quantity, zero=True)
        if self.lot != "" or self.quantity:
            _fields(self, required=("lot",))
            _count(self.quantity)
        if self.outcome in ("declined", "interrupted") and (self.lot or self.pool):
            raise ValueError("do not charge for a choice the individual did not make")

    def claims(self, c, body, place):
        yield f"evolution/{self.change}"
        if self.lot:
            yield f"lot/{self.lot}"

    def prompt(self, c, owner):
        row = c.beasts._changes.get(self.change)
        return row.path.sign if row and row.person == owner and row.resolved is None else ""

    def _costs(self):
        return {self.pool: self.amount} if self.pool else {}

    def _prepare(self, c, body, owner, place, protected):
        pending = c.beasts.evolution(self.change)
        if pending.body != body or not self.prompt(c, owner):
            raise ValueError("The pending change must belong to this individual and body.")
        if self.lot and c.harvest.lot(self.lot).holder != body:
            raise ValueError("The material must be in the animal's own keeping.")
        c.beasts._check_change(self.change, self.outcome, self.after, self.lot or None,
                               self.quantity, self._costs(), None)

    def succeeds(self, c):
        return self.outcome in ("stable", "partial", "temporary")

    def apply(self, c, body, place, key, reason):
        _check(self, c, body, place)
        c.beasts.resolve(self.change, self.outcome, evidence=self.evidence, cost=self.cost,
                         limits=self.limits, legacy=self.legacy, after=self.after, costs=self._costs(),
                         lot=self.lot or None, quantity=self.quantity)
        return self.evidence


@dataclass(frozen=True, slots=True)
class SignalPartner(_Animal):
    """Show willingness or refusal. No mutual act or promise follows automatically."""

    guest: str
    action: str
    allows: bool
    signal: str
    motive: str
    way_out: str
    sense: str

    def __post_init__(self):
        _fields(self, required=("guest", "action", "signal", "motive", "way_out", "sense"))
        if type(self.allows) is not bool:
            raise TypeError("state whether the animal agrees to this interaction")

    def validate(self, c, body, place):
        _Animal.validate(self, c, body, place)
        if c.people.owner(self.guest) == c.people.owner(body):
            raise ValueError("choose a separate observer")

    def claims(self, c, body, place):
        return (f"person/{c.people.owner(self.guest)}",)

    def reserved(self, c, protected):
        return c.people._owners.get(self.guest) in protected

    def _prepare(self, c, body, owner, place, protected):
        if self.reserved(c, protected):
            raise ValueError("Keep this meeting for the participants.")
        _, guest = c.companions._pair(body, self.guest, place, sense=self.sense)
        if _occupied(c, guest, place, 0):
            raise ValueError("Another duty occupies the observer.")

    def apply(self, c, body, place, key, reason):
        _check(self, c, body, place)
        c.companions.contact(key, body, self.guest, self.action, allows=self.allows,
                             signal=self.signal, motive=self.motive, way_out=self.way_out,
                             sense=self.sense)
        return self.signal


@dataclass(frozen=True, slots=True)
class RingBell(_Animal):
    """Send only a previously attuned sensation in response to one observed event."""

    bond: str
    subject: str
    statement: str

    def __post_init__(self):
        _fields(self, required=("bond", "subject", "statement"))

    def validate(self, c, body, place):
        _Animal.validate(self, c, body, place)
        if body not in c.companions.bell(self.bond).bodies:
            raise ValueError("the sender must be a partner in the link")

    def claims(self, c, body, place):
        return (f"bond/{self.bond}", *(f"person/{who}" for who in c.companions.bell(self.bond).identities))

    def reserved(self, c, protected):
        return bool(protected.intersection(c.companions.bell(self.bond).identities))

    def prompt(self, c, owner):
        index, report = _receipt(c, owner, self.subject)
        if (not report or report.statement != self.statement
                or (owner, self.bond, index) in c.beasts._rung):
            return ""
        return report.statement

    def _prepare(self, c, body, owner, place, protected):
        if (not self.prompt(c, owner) or self.reserved(c, protected)
                or not c.companions._audible(self.bond, body)):
            raise ValueError("No bell reaches the partner.")

    def apply(self, c, body, place, key, reason):
        _check(self, c, body, place)
        owner = c.people.owner(body)
        index, _ = _receipt(c, owner, self.subject)
        c.companions.ring(self.bond, body)
        c.beasts._rung.add((owner, self.bond, index))
        return "The attuned sensation reached the partner."


ACTIONS = (LearnCue, AnswerCue, MatureBeast, BeginChange, ResolveChange, SignalPartner, RingBell)
