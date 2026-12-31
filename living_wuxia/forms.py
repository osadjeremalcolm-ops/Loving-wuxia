"""Body changes and the making of additional vessels. People owns every living mind."""

from dataclasses import asdict, dataclass, replace
from fractions import Fraction

from .geography import Number, _fields, label
from .identity import Body
from .routes import minutes


@dataclass(frozen=True, slots=True)
class Shape:
    """One reversible change. Needs name actual habitat conditions at the site."""

    name: str
    body: Body
    source: str
    equipment: str
    return_path: str
    return_after: Number = 0
    needs: tuple[str, ...] = ()
    return_needs: tuple[str, ...] = ()

    def __post_init__(self):
        if not isinstance(self.body, Body):
            raise TypeError("expected the resulting body")
        _fields(self, required=("name", "source", "equipment", "return_path"),
                names=("needs", "return_needs"))
        object.__setattr__(self, "return_after", minutes(self.return_after))


@dataclass(frozen=True, slots=True)
class Vessel:
    """An attached body. A fixed instruction may carry one literal message."""

    body: Body
    material: str
    link: str
    authority: str
    memory: str
    message: str | None = None

    def __post_init__(self):
        if not isinstance(self.body, Body):
            raise TypeError("expected a vessel body")
        _fields(self, required=("material", "link", "authority", "memory"))
        if self.message is not None:
            object.__setattr__(self, "message", label(self.message))


@dataclass(frozen=True, slots=True)
class FormChange:
    when: Fraction
    place: str
    action: str
    shape: Shape
    before: Body
    after: Body
    reason: str
    duration: Fraction
    costs: tuple[tuple[str, Fraction], ...]
    forced: bool


@dataclass(slots=True)
class _Worn:
    change: FormChange
    elapsed: Fraction = Fraction()


@dataclass(frozen=True, slots=True)
class Embodiment:
    when: Fraction
    place: str
    source: str
    creator: str
    vessel: Vessel
    reason: str
    duration: Fraction
    costs: tuple[tuple[str, Fraction], ...]
    delivered: Fraction | None = None
    recipient: str | None = None


def _exact(value):
    if not isinstance(value, str):
        raise ValueError("expected an exact quantity")
    return Fraction(value)


def _record(fields, kind):
    values = fields.copy()
    values["body"] = Body(**values["body"])
    if kind is Shape:
        values["return_after"] = _exact(values["return_after"])
    return kind(**values)


class Forms:
    """Resolve an uninterrupted local action at fixed clock rates.

    The keeper decides the means, equipment, costs and actual consequences.
    Form-local conditions expire on return. Pre-existing and newly sustained
    conditions continue until actually removed from the living body.
    """

    def __init__(self, session):
        self._session = session
        self._history: dict[str, list[FormChange]] = {}
        self._current: dict[str, list[_Worn]] = {}
        self._vessels: dict[str, Embodiment] = {}

    def _log(self, *event):
        self._session._journal.append(["form", *event])

    def history(self, body: str) -> tuple[FormChange, ...]:
        self._session.people.body(body)
        return tuple(self._history.get(body, ()))

    def vessel(self, key: str) -> Embodiment:
        return self._vessels[label(key)]

    def elapsed(self, body: str) -> Fraction:
        """Local minutes in the current form. An enclosing form pauses beneath it."""
        self._session.people.owner(body)
        if not self._current.get(body):
            raise ValueError("no assumed shape")
        return self._current[body][-1].elapsed

    def _advance(self, elapsed):
        c = self._session
        for body, layers in self._current.items():
            try:
                person = c.people.owner(body)
            except KeyError:
                continue  # A destroyed secondary body has only a history.
            if c.people.experience(person).state != "ended":
                layers[-1].elapsed += elapsed[c.atlas.place(c.atlas.position(body)).world]

    def _actor(self, body, forced):
        if type(forced) is not bool:
            raise TypeError("specify whether the change was forced")
        c = self._session
        owner = c.people.owner(body)
        if c.people.experience(owner).state == "ended":
            raise ValueError("this person has died")
        if not forced:
            c.people._check_travel(body)
        return owner, c.atlas.position(body)

    def _pay(self, body, place, duration, costs, reason, consequence):
        c = self._session
        duration = minutes(duration)
        elapsed = c.reference_duration(c.atlas.place(place).world, duration)
        c.intervals.require_clear(elapsed)
        _, paid, reason, consequence = c.reserves._spend(
            body, costs, reason=reason, consequence=consequence)
        if elapsed:
            c._advance(elapsed)
        return duration, paid, reason, consequence

    def assume(self, body: str, shape: Shape, *, duration: Number, costs, reason: str,
               hold=None, forced=False, consequence=None) -> FormChange:
        if not isinstance(shape, Shape):
            raise TypeError("expected a Shape")
        return self._change(body, shape, duration, costs, reason, hold, forced, consequence)

    def restore(self, body: str, *, duration: Number, costs, reason: str,
                hold=None, forced=False, consequence=None) -> FormChange:
        return self._change(body, None, duration, costs, reason, hold, forced, consequence)

    def _change(self, body, shape, duration, costs, reason, hold, forced, consequence):
        c = self._session
        body = label(body)
        _, place = self._actor(body, forced)
        if hold is not None:
            hold = label(hold)
        current = c.people.body(body)
        if shape is None:
            elapsed = self.elapsed(body)
            change = self._current[body][-1].change
            if elapsed < change.shape.return_after:
                raise ValueError("insufficient local time to begin the return")
            if current.form != change.after.form:
                raise ValueError("a different form has intervened")
            temporary = set(change.shape.body.conditions) - set(change.before.conditions)
            after = replace(change.before, conditions=tuple(
                item for item in current.conditions if item not in temporary))
            action, needs, payload = "restore", change.shape.return_needs, None
            shape = change.shape
        else:
            after = replace(shape.body, conditions=current.conditions + shape.body.conditions)
            action, needs, payload = "assume", shape.needs, asdict(shape)
        if c.interiors.assess(place, needs=needs).missing:
            raise ValueError("the site lacks a required condition")
        paid = self._pay(body, place, duration, costs, reason, consequence)
        duration, costs, reason, _ = paid
        c.people._change_form(body, after, reason)
        c.people._settle(body, hold)
        entry = FormChange(c.now, place, action, shape, current, after, reason,
                           duration, tuple(costs.items()), forced)
        self._history.setdefault(body, []).append(entry)
        if action == "assume":
            self._current.setdefault(body, []).append(_Worn(entry))
        else:
            self._current[body].pop()
            if not self._current[body]:
                del self._current[body]
        self._log(action, body, payload, *paid, hold, forced)
        return entry

    def embody(self, source: str, key: str, vessel: Vessel, *, duration: Number, costs,
               reason: str, passive=False, consequence=None) -> Embodiment:
        """Make a new vessel here. Reaching another place requires a separate journey."""
        c = self._session
        source, key = label(source), label(key)
        owner, place = self._actor(source, False)
        if not isinstance(vessel, Vessel):
            raise TypeError("expected a Vessel")
        if not c.interiors.active(c.atlas.place(place).world):
            raise ValueError("no place for an incarnation")
        entry, mind = c.people._prepare_attachment(owner, key, vessel.body, reason, passive)
        try:
            prior = c.atlas.position(key)
        except KeyError:
            prior = None
        if prior is not None and prior != place:
            raise ValueError("an existing vessel must be present here")
        paid = self._pay(source, place, duration, costs, reason, consequence)
        c.atlas._locate(key, place)
        c.people._attach(owner, key, replace(entry, when=c.now), mind)
        item = Embodiment(c.now, place, source, owner, vessel, entry.reason,
                          paid[0], tuple(paid[1].items()))
        self._vessels[key] = item
        self._log("embody", source, key, asdict(vessel), *paid, passive)
        return item

    def deliver(self, key: str, recipient: str, *, sense: str, subject: str, source: str):
        """Resolve a preset utterance locally, even if the remote link has failed."""
        key, recipient, sense, subject, source = map(label, (key, recipient, sense, subject, source))
        c = self._session
        item = self.vessel(key)
        if item.delivered is not None or item.vessel.message is None:
            raise ValueError("no pending utterance")
        if c.people.owner(key) != item.creator:
            raise ValueError("this person now chooses their own words")
        if c.people.body(key).form != item.vessel.body.form:
            raise ValueError("the speaking vessel has changed form")
        observer = c.people.owner(recipient)
        if (c.atlas.position(recipient) != c.atlas.position(key)
                or not c.people._active(observer).mind.can_sense(recipient)
                or sense not in c.people.body(recipient).senses):
            raise ValueError("the recipient cannot hear or see this delivery")
        c._receive(observer, subject, source, item.vessel.message)
        self._vessels[key] = replace(item, delivered=c.now, recipient=recipient)
        self._log("deliver", key, recipient, sense, subject, source)

    def _replay(self, event):
        match event:
            case ["embody", source, key, dict() as data, time, dict() as costs, why, toll, passive]:
                self.embody(source, key, _record(data, Vessel), duration=_exact(time),
                            costs={k: _exact(v) for k, v in costs.items()}, reason=why,
                            consequence=toll, passive=passive)
            case ["deliver", key, recipient, sense, subject, source]:
                self.deliver(key, recipient, sense=sense, subject=subject, source=source)
            case [action, body, data, time, dict() as costs, why, toll, hold, forced]:
                args = dict(duration=_exact(time), costs={k: _exact(v) for k, v in costs.items()},
                            reason=why, consequence=toll, hold=hold, forced=forced)
                if action == "assume" and isinstance(data, dict):
                    self.assume(body, _record(data, Shape), **args)
                elif action == "restore" and data is None:
                    self.restore(body, **args)
                else:
                    raise ValueError("invalid transformation")
            case _:
                raise ValueError("invalid form event")
