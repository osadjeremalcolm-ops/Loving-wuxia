"""X.9–11 and X.14. Track a particular continuity only when the fiction establishes one."""

from dataclasses import asdict, dataclass, replace
from fractions import Fraction

from .channels import _number
from .geography import Number, _fields, label
from .identity import Body, Person
from .routes import minutes


@dataclass(frozen=True, slots=True)
class Support:
    """One indivisible intervention. A carrier moves with the atlas. A fixed site stays put."""

    name: str
    basis: str
    place: str | None = None
    carrier: str | None = None
    accessible: bool = True

    def __post_init__(self):
        _fields(self, required=("name", "basis"))
        if (self.place is None) == (self.carrier is None):
            raise ValueError("choose a site or carrier")
        field = "place" if self.carrier is None else "carrier"
        object.__setattr__(self, field, label(getattr(self, field)))
        if type(self.accessible) is not bool:
            raise TypeError("specify whether this support is accessible")


@dataclass(frozen=True, slots=True)
class Safeguard:
    """An established response, its exact trigger and any memories deposited in advance."""

    kind: str
    support: str
    trigger: str
    method: str
    memories: tuple[int, ...] = ()
    delay: Number = 0
    operator: str | None = None
    needs: tuple[str, ...] = ()

    def __post_init__(self):
        _fields(self, required=("kind", "support", "trigger", "method"), names=("needs",))
        if self.kind not in ("protect", "catch", "restore", "rebirth", "ghost", "echo"):
            raise ValueError("unknown intervention")
        if self.operator is not None:
            object.__setattr__(self, "operator", label(self.operator))
        if not isinstance(self.memories, (tuple, list)):
            raise TypeError("choose observations by index")
        indices = tuple(self.memories)
        if any(type(i) is not int or i < 0 for i in indices) or len(set(indices)) != len(indices):
            raise ValueError("use distinct nonnegative indices")
        if indices and self.kind not in ("rebirth", "ghost", "echo"):
            raise ValueError("only a new observer needs a memory selection")
        object.__setattr__(self, "memories", indices)
        object.__setattr__(self, "delay", minutes(self.delay))
        if self.delay and self.kind == "protect":
            raise ValueError("a defence before death cannot depend on time since death")


@dataclass(frozen=True, slots=True)
class SoulStep:
    when: Fraction
    place: str
    person: str
    state: str
    reason: str
    remains: str = ""
    anchor: str | None = None
    until: Fraction | None = None


@dataclass(frozen=True, slots=True)
class SafeguardUse:
    when: Fraction
    place: str
    safeguard: str
    soul: str
    person: str
    result: str
    successor: str | None


@dataclass(frozen=True, slots=True)
class Recollection:
    origin: str
    index: int
    safeguard: str
    subject: str
    statement: str


class Souls:
    """One current bearer per trace. Images and echoes do not claim that trace."""

    def __init__(self, session):
        self._session = session
        self._history: dict[str, list[SoulStep]] = {}
        self._people: dict[str, str] = {}
        self._deaths: dict[str, tuple[Fraction, int]] = {}
        self._supports: dict[str, Support] = {}
        self._guards: dict[str, tuple[str, str, Safeguard]] = {}
        self._operators: dict[str, str] = {}
        self._spent: dict[str, SafeguardUse] = {}
        self._memories: dict[str, tuple[Recollection, ...]] = {}

    def _log(self, *event):
        self._session._journal.append(["soul", *event])

    def trace_for(self, person: str) -> str | None:
        return self._people.get(label(person))

    def tracked(self, person: str) -> bool:
        """Includes earlier lives. They cannot be restarted behind a later bearer."""
        return self.trace_for(person) is not None

    def trace(self, key: str, person: str, *, basis: str) -> SoulStep:
        key, person, basis = map(label, (key, person, basis))
        c = self._session
        if (key in self._history or self.tracked(person)
                or c.people.experience(person).state == "ended"):
            raise ValueError("start from a distinct existing life")
        entry = SoulStep(c.now, c.atlas.position(person), person, "embodied", basis)
        self._history[key] = [entry]
        self._people[person] = key
        self._log("trace", key, person, basis)
        return entry

    def history(self, key: str) -> tuple[SoulStep, ...]:
        return tuple(self._history[label(key)])

    def get(self, key: str) -> SoulStep:
        """Current position follows the live body or vessel. Historical places stay fixed."""
        entry = self._history[label(key)][-1]
        c = self._session
        if entry.until is not None and c.now >= entry.until:
            return replace(entry, state="gone", reason="The opportunity expired.", when=entry.until)
        if entry.state == "embodied":
            return replace(entry, place=c.atlas.position(entry.person))
        if entry.anchor:
            return replace(entry, place=self.location(entry.anchor))
        return entry

    def in_world(self, world: str) -> frozenset[str]:
        self._session.reading(world)
        return frozenset(key for key in self._history if (s := self.get(key)).state in
                         ("departed", "held") and self._session.atlas.place(s.place).world == world)

    def die(self, key: str, *, cause: str, remains: str, continuation: str | None = None,
            window: Number | None = None) -> SoulStep:
        """Record actual death after resolving any defence. No default route back."""
        key, cause, remains = map(label, (key, cause, remains))
        old, c = self.get(key), self._session
        if old.state != "embodied" or len(c.people.mind(old.person).bodies) > 1:
            raise ValueError("resolve the living self and any additional vessels first")
        if continuation is not None:
            continuation = label(continuation)
        if window is not None:
            window = minutes(window, positive=True)
            if not continuation:
                raise ValueError("an opportunity requires a continuing subject")
        reason = cause if not continuation else f"{cause} — {continuation}"
        entry = SoulStep(c.now, old.place, old.person, "departed" if continuation else "gone",
                         reason, remains, until=None if window is None else c.now + window)
        c.people._settle(old.person, None)
        c.people._set_state(old.person, "ended")
        self._deaths[old.person] = (c.now, len(c.known(old.person)))
        self._history[key].append(entry)
        self._log("die", key, cause, remains, continuation, window)
        return entry

    def release(self, key: str, *, reason: str) -> SoulStep:
        """Conclude this trace without starting another life."""
        key, reason = label(key), label(reason)
        old = self.get(key)
        if old.state not in ("departed", "held"):
            raise ValueError("no remaining passage to close")
        entry = SoulStep(self._session.now, old.place, old.person, "gone", reason, old.remains)
        self._history[key].append(entry)
        self._log("release", key, reason)
        return entry

    def _site(self, item):
        c = self._session
        if item.carrier:
            if c.people.owner(item.carrier) != item.carrier:
                raise ValueError("a movable support needs a lasting primary carrier")
            return c.atlas.position(item.carrier)
        c.atlas.place(item.place)
        return item.place

    def provide(self, key: str, support: Support):
        key = label(key)
        if key in self._supports or not isinstance(support, Support):
            raise ValueError("use a fresh support")
        site = self._site(support)
        if not self._session.interiors.active(self._session.atlas.place(site).world):
            raise ValueError("the site has been lost")
        self._supports[key] = support
        self._log("provide", key, asdict(support))

    def support(self, key: str) -> Support:
        return self._supports[label(key)]

    def location(self, key: str) -> str:
        return self._site(self.support(key))

    def hand_over(self, key: str, *, reason: str, place=None, carrier=None, accessible=True):
        """Change custody or access at this site. A spent fan can still carry its passenger."""
        key, reason = label(key), label(reason)
        new = replace(self.support(key), place=place, carrier=carrier, accessible=accessible)
        if self._site(new) != self.location(key):
            raise ValueError("bring both ends to the same site first")
        self._supports[key] = new
        self._log("handover", key, new.place, new.carrier, accessible, reason)

    def prepare(self, key: str, soul: str, safeguard: Safeguard):
        key, soul = label(key), label(soul)
        if key in self._guards or not isinstance(safeguard, Safeguard):
            raise ValueError("use a fresh safeguard")
        self.support(safeguard.support)
        if self.spent(safeguard.support):
            raise ValueError("this support has already been used")
        state = self.get(soul)
        if state.state == "gone" or (state.state != "embodied" and
                                    safeguard.kind in ("protect", "catch", "echo")):
            raise ValueError("this preparation needed to precede death")
        limit = (len(self._session.known(state.person)) if state.state == "embodied"
                 else self._deaths[state.person][1])
        if any(i >= limit for i in safeguard.memories):
            raise ValueError("a memory must already exist for this observer")
        if safeguard.operator:
            self._operators[key] = self._session.people.owner(safeguard.operator)
        self._guards[key] = (soul, state.person, safeguard)
        self._log("prepare", key, soul, asdict(safeguard))

    def safeguard(self, key: str) -> Safeguard:
        return self._guards[label(key)][2]

    def spent(self, support: str) -> SafeguardUse | None:
        self.support(support)
        return self._spent.get(label(support))

    def recollections(self, person: str) -> tuple[Recollection, ...]:
        return self._memories.get(label(person), ())

    def obstacles(self, key: str, *, trigger: str) -> tuple[str, ...]:
        """Check timing and reach without claiming a power or guaranteeing its result."""
        return self._obstacles(key, trigger)

    def _obstacles(self, key, trigger, *, origin=None):
        key = label(key)
        soul, person, g = self._guards[key]
        state, c = self.get(soul), self._session
        site = self.location(g.support)
        issues = []
        if g.trigger != label(trigger):
            issues.append("different trigger")
        if self.spent(g.support) or not self.support(g.support).accessible:
            issues.append("support spent or inaccessible")
        if g.operator:
            try:
                c.people._check_travel(g.operator)
                if c.people.owner(g.operator) != self._operators[key]:
                    issues.append("different operator")
                if c.atlas.position(g.operator) != site:
                    issues.append("operator elsewhere")
            except (KeyError, ValueError):
                issues.append("operator unavailable")
        if not c.interiors.active(c.atlas.place(site).world):
            issues.append("site lost")
        elif c.interiors.assess(site, needs=g.needs).missing:
            issues.append("unsuitable site")
        if g.kind != "echo":
            if person != state.person or state.place != (origin or site):
                issues.append("subject out of reach")
            if state.anchor and not self.support(state.anchor).accessible:
                issues.append("passenger inaccessible")
        if g.kind == "protect":
            if state.state != "embodied":
                issues.append("the threat has passed")
        else:
            death = self._deaths.get(person)
            if g.kind != "echo" and state.state not in ("departed", "held"):
                issues.append("no continuing subject here")
            if death is None or c.now < death[0] + g.delay:
                issues.append("too early")
            if g.kind == "catch" and state.state != "departed":
                issues.append("no departing soul")
            if g.kind == "restore" and c.atlas.position(person) != site:
                issues.append("the original body is elsewhere")
        return tuple(issues)

    def intervene(self, key: str, *, trigger: str, result: str, successor=None,
                  person: Person | None = None, body: Body | None = None) -> SafeguardUse:
        key, trigger, result = map(label, (key, trigger, result))
        _, _, g = self._guards[key]
        c = self._session
        issues = self.obstacles(key, trigger=trigger)
        if issues:
            raise ValueError(", ".join(issues))
        site = self.location(g.support)
        if g.kind in ("ghost", "rebirth", "echo"):
            successor = label(successor)
            if not isinstance(person, Person) or not isinstance(body, Body):
                raise TypeError("provide an independent identity and body")
            c.people._register(successor, person, body, place=site, reason=result, newborn=True)
        elif successor is not None or person is not None or body is not None:
            raise ValueError("this intervention creates no new identity")
        use = self._apply(key, result, successor)
        self._log("intervene", key, trigger, result, successor, asdict(person) if person else None,
                  asdict(body) if body else None)
        return use

    def arrive(self, key: str, resident: str, *, passage: str, trigger: str, vacancy: str,
               result: str) -> SafeguardUse:
        """A one-way dream crossing at entry into a previously vacated resident's life.

        The keeper must establish what happened to the prior occupant. This opening
        cannot displace a player or NPC already in play, or restore an ended life.
        The resident owns their age, physical condition and local commitments.
        """
        key, resident, passage = map(label, (key, resident, passage))
        trigger, vacancy, result = map(label, (trigger, vacancy, result))
        c = self._session
        if (resident not in c.lives._residents or resident in c.lives._openings
                or c.lives.current(resident).get("arrival") != "transmigrated"
                or c.longevity.exposure(resident).registered != c.now
                or self.tracked(resident) or c.known(resident) or c.scenes.history(resident)
                or c.people.experience(resident).state != "active"
                or len(c.people.mind(resident).bodies) != 1):
            raise ValueError("choose a fresh, unclaimed resident at character creation")
        _, _, g = self._guards[key]
        gate = c.gates.get(passage)
        if (g.kind != "rebirth" or gate.destination != c.atlas.position(resident)
                or self.location(g.support) != gate.destination):
            raise ValueError("the crossing needs rebirth support at the resident's location")
        issues = self._obstacles(key, trigger, origin=gate.origin)
        if issues:
            raise ValueError(", ".join(issues))
        trip = c.gates.preview(passage, "dream")
        if trip is None or trip.arrival != c.now:
            raise ValueError("the dream passage must reach this opening now")
        c.gates._dispatch(passage, "dream", 1, detail=result)
        use = self._apply(key, f"{vacancy} {result}", resident)
        c._journal.append(["arrival", "arrive", key, resident, passage, trigger, vacancy, result])
        return use

    def _apply(self, key, result, successor):
        c = self._session
        soul, previous, g = self._guards[key]
        site = self.location(g.support)
        if successor:
            memories = []
            for i in g.memories:
                account = c.known(previous)[i]
                memories.append(Recollection(previous, i, key, account.subject, account.statement))
                c._receive(successor, account.subject, "A carried memory", account.statement)
            self._memories[successor] = tuple(memories)
        if g.kind == "catch":
            entry = SoulStep(c.now, site, previous, "held", result, self.get(soul).remains,
                             anchor=g.support)
            self._history[soul].append(entry)
        elif g.kind in ("restore", "rebirth", "ghost"):
            if g.kind == "restore":
                c.people._set_state(previous, "active")
                # A later death of this same person starts a fresh waiting period.
                del self._deaths[previous]
            else:
                self._people[successor] = soul
            entry = SoulStep(c.now, site, successor or previous, "embodied", result)
            self._history[soul].append(entry)
        use = SafeguardUse(c.now, site, key, soul, previous, result, successor)
        self._spent[g.support] = use
        return use

    def _replay(self, event):
        match event:
            case ["trace", key, person, basis]:
                self.trace(key, person, basis=basis)
            case ["die", key, cause, remains, continuation, window]:
                self.die(key, cause=cause, remains=remains, continuation=continuation,
                         window=None if window is None else _number(window))
            case ["release", key, reason]:
                self.release(key, reason=reason)
            case ["provide", key, dict() as fields]:
                self.provide(key, Support(**fields))
            case ["handover", key, place, carrier, access, reason]:
                self.hand_over(key, place=place, carrier=carrier, accessible=access, reason=reason)
            case ["prepare", key, soul, dict() as fields]:
                self.prepare(key, soul, Safeguard(**dict(fields, delay=_number(fields["delay"]))))
            case ["intervene", key, trigger, result, successor, person, body]:
                self.intervene(key, trigger=trigger, result=result, successor=successor,
                               person=None if person is None else Person(**person),
                               body=None if body is None else Body(**body))
            case ["arrive", key, resident, passage, trigger, vacancy, result]:
                self.arrive(key, resident, passage=passage, trigger=trigger, vacancy=vacancy,
                            result=result)
            case _:
                raise ValueError("invalid soul event")
