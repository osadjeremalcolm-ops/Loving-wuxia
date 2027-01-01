"""XVI.1, 5 and 16. Preserve the player's exact words and the work still outstanding."""

from dataclasses import asdict, dataclass
from fractions import Fraction

from .geography import label
from .training import _distinct


@dataclass(frozen=True, slots=True)
class Permission:
    when: Fraction
    allows: tuple[str, ...]
    limits: str


@dataclass(frozen=True, slots=True)
class Clause:
    """A quote, a gist, an explicit act or an agreed detail of ordinary business."""

    kind: str
    text: str
    listener: str | None = None
    agreement: str | None = None

    def __post_init__(self):
        if self.kind not in ("quote", "gist", "act", "gesture", "errand"):
            raise ValueError("identify the kind of direction")
        label(self.text)
        if self.listener is not None:
            object.__setattr__(self, "listener", label(self.listener))
        if self.kind in ("quote", "gist") and self.listener is None:
            raise ValueError("give the intended listener's body")
        if self.agreement is not None:
            object.__setattr__(self, "agreement", label(self.agreement))


@dataclass(frozen=True, slots=True)
class Instruction:
    when: Fraction
    actor: str
    person: str
    parts: tuple[Clause, ...]
    listeners: tuple[str | None, ...]
    limits: str
    intention: str


@dataclass(frozen=True, slots=True)
class ResolvedClause:
    when: Fraction
    part: int
    outcome: str
    speech: str | None


class Directions:
    """Trust the GM to classify intent. No prose parser can certify a promise is harmless."""

    def __init__(self, session):
        self._session = session
        self._preferences = {}
        self._orders = {}
        self._done = {}
        self._cancelled = {}

    def _log(self, *event):
        self._session._journal.append(["direction", *event])

    def permit(self, person, *, allows=(), limits):
        """A new preference supersedes all earlier allowances, including for pending work."""
        person, allows, limits = label(person), _distinct(allows), label(limits)
        self._session.people.person(person)
        if not set(allows) <= {"gist", "gesture", "errand"}:
            raise ValueError("only idiom, familiar gestures or agreed errands can be delegated")
        choice = Permission(self._session.now, allows, limits)
        self._preferences.setdefault(person, []).append(choice)
        self._log("permit", person, allows, limits)
        return choice

    def preferences(self, person):
        return tuple(self._preferences.get(label(person), ()))

    def scope(self, person):
        choices = self.preferences(person)
        return choices[-1] if choices else Permission(Fraction(), (), "Explicit choices only")

    def plan(self, key, actor, parts, *, limits, intention=""):
        """Record a received instruction. This does not speak, spend, act or pass time."""
        key, actor, limits = map(label, (key, actor, limits))
        if intention != "":
            intention = label(intention)
        c = self._session
        person = c.people.owner(actor)
        parts = tuple(parts)
        if key in self._orders or not parts or not all(isinstance(p, Clause) for p in parts):
            raise ValueError("use a fresh instruction with at least one clause")
        for part in parts:
            if part.listener:
                c.people.owner(part.listener)
            if part.agreement and person not in c.social.proposal(part.agreement).participants:
                raise ValueError("this agreement does not cover the instructed person")
        listeners = tuple(c.people.owner(p.listener) if p.listener else None for p in parts)
        order = Instruction(c.now, actor, person, parts, listeners, limits, intention)
        self._orders[key] = order
        self._done[key] = []
        self._log("plan", key, actor, [asdict(p) for p in parts], limits, intention)
        return order

    def order(self, key):
        return self._orders[label(key)]

    def completed(self, key):
        return tuple(self._done[label(key)])

    def pending(self, key):
        key = label(key)
        order = self.order(key)
        return () if key in self._cancelled else order.parts[len(self._done[key]):]

    def outstanding(self, person):
        person = label(person)
        return tuple(key for key, order in self._orders.items()
                     if order.person == person and self.pending(key))

    def cancel(self, key, *, reason):
        key, reason = label(key), label(reason)
        if key == self._session.turns.current():
            raise ValueError("cancel the whole active turn")
        if not self.pending(key):
            raise ValueError("nothing remains to withdraw")
        self._cancelled[key] = (self._session.now, reason)
        self._log("cancel", key, reason)

    def cancellation(self, key):
        return self._cancelled.get(label(key))

    def ready(self, key) -> Clause:
        """Preflight the next step at the time of action, without committing it."""
        left = self.pending(key)
        if not left:
            raise ValueError("no outstanding instruction")
        part, order, c = left[0], self.order(key), self._session
        if c.people.owner(order.actor) != order.person:
            raise ValueError("the instructed body has changed hands")
        place = c.atlas.position(order.actor)
        c.harvest._present(order.actor, place)
        if part.listener:
            listener = c.people.owner(part.listener)
            if listener != order.listeners[len(order.parts) - len(left)]:
                raise ValueError("the intended listener has changed")
            c.people._active(listener)
            if c.atlas.position(part.listener) != place:
                raise ValueError("the intended recipient is elsewhere")
        if part.kind not in ("act", "quote") and part.kind not in self.scope(order.person).allows:
            raise ValueError("this detail is outside current permission")
        if part.agreement and not c.social.agreed(part.agreement):
            raise ValueError("the specified terms remain unaccepted")
        return part

    def _finish(self, key, outcome, speech=None):
        row = ResolvedClause(self._session.now, len(self._done[key]), outcome, speech)
        self._done[key].append(row)
        return row

    def speak(self, key, line, subject, *, source, wording=None, witnesses=(), about=()):
        """Only spoken words enter the listener's account. Intent remains private."""
        key, line = label(key), label(line)
        if key == self._session.turns.current() and not self._session.turns._speaking:
            raise ValueError("speak through the active turn")
        order, part = self.order(key), self.ready(key)
        if part.kind == "quote" and wording is not None:
            raise ValueError("keep a quoted line as supplied")
        if part.kind not in ("quote", "gist"):
            raise ValueError("the next instruction is not a line of dialogue")
        words = part.text if part.kind == "quote" else wording
        row = self._session.scenes._say(line, order.actor, subject, words, source,
                                        (part.listener,), witnesses, about)
        result = self._finish(key, words, line)
        self._log("speak", key, line, row.subject, row.source, wording, row.witnesses, row.about)
        return result

    def settle(self, key, *, outcome):
        """Acknowledge a resolved act. Record any payment, elapsed time or transfer separately."""
        key, outcome = label(key), label(outcome)
        if key == self._session.turns.current():
            raise ValueError("settle through the active turn")
        if self.ready(key).kind in ("quote", "gist"):
            raise ValueError("resolve speech with the actual words and audience")
        result = self._finish(key, outcome)
        self._log("settle", key, outcome)
        return result

    def _replay(self, event):
        match event:
            case ["permit", who, allows, limits]:
                self.permit(who, allows=allows, limits=limits)
            case ["plan", key, body, list() as items, limits, intent]:
                self.plan(key, body, (Clause(**item) for item in items),
                          limits=limits, intention=intent)
            case ["speak", key, line, subject, source, wording, witnesses, about]:
                self.speak(key, line, subject, source=source, wording=wording,
                           witnesses=witnesses, about=about)
            case ["cancel", key, reason]:
                self.cancel(key, reason=reason)
            case ["settle", key, outcome]:
                self.settle(key, outcome=outcome)
            case _:
                raise ValueError("unknown direction event")
