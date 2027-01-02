"""Named individuals and communities in a GM's chronicle.

The atlas owns physical positions. A primary body's key equals the person's
key, so existing atlas actors can acquire a profile without moving. A named
individual may already be included in a census. Never add these totals.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from fractions import Fraction
from typing import TYPE_CHECKING

from .attention import Attachment, Mind
from .geography import Journey, _labels, label
from .identity import Body, Community, Person, Practice
from .routes import minutes

if TYPE_CHECKING:
    from .chronicle import Chronicle


@dataclass(frozen=True, slots=True)
class Revision:
    when: Fraction
    record: Community | Person | Body | Practice
    reason: str


@dataclass(frozen=True, slots=True)
class Experience:
    """Time since registration. Pre-existing memories and maturity are separate."""
    elapsed: Fraction
    active: Fraction
    state: str
    clock_body: str


@dataclass
class _Life:
    mind: Mind
    clock_body: str
    state_since: Fraction
    state: str = "active"
    elapsed: Fraction = Fraction()
    active: Fraction = Fraction()
    # Only birth and separation give a definite start to this independent person.
    began: Fraction | None = None


class People:
    def __init__(self, session: Chronicle):
        self._session = session
        self._communities: dict[str, list[Revision]] = {}
        self._people: dict[str, list[Revision]] = {}
        self._bodies: dict[str, list[Revision]] = {}
        self._practices: dict[tuple[str, str], list[Revision]] = {}
        self._owners: dict[str, str] = {}
        self._lives: dict[str, _Life] = {}
        self._focus_since: dict[str, Fraction] = {}

    def _log(self, *event):
        self._session._journal.append(["people", *event])

    def _entry(self, record, expected, reason):
        if not isinstance(record, expected):
            raise TypeError(f"expected a {expected.__name__}")
        if isinstance(record, Community):
            for place in record.places:
                self._session.atlas.place(place)
        if isinstance(record, Person):
            for place in record.homes:
                self._session.atlas.place(place)
            for community in record.communities:
                self.community(community)
        return Revision(self._session.now, record, label(reason))

    def add_community(self, key: str, community: Community, *, reason: str) -> None:
        key = label(key)
        if key in self._communities:
            raise ValueError("community already registered")
        entry = self._entry(community, Community, reason)
        self._communities[key] = [entry]
        self._log("community", key, asdict(community), entry.reason)

    def revise_community(self, key: str, community: Community, *, reason: str) -> None:
        entry = self._entry(community, Community, reason)
        self._communities[key].append(entry)
        self._log("revise-community", key, asdict(community), entry.reason)

    def community(self, key: str) -> Community:
        return self._communities[key][-1].record

    def community_history(self, key: str) -> tuple[Revision, ...]:
        return tuple(self._communities[key])

    def _place_body(self, key, place, reason):
        # A new location has its own atlas event, replayed before this registration.
        if key in self._bodies:
            raise ValueError("body already registered")
        if place is None:
            self._session.atlas.position(key)
        else:
            self._session.atlas.locate(key, place, reason=reason)

    def add_person(self, key: str, person: Person, body: Body, *, place=None,
                   capacity=1, passive=True, reason="First recorded") -> None:
        key = label(key)
        self._register(key, person, body, place=place, capacity=capacity, passive=passive,
                       reason=reason)
        self._log("person", key, asdict(person), asdict(body), capacity, passive, label(reason))

    def _register(self, key, person, body, *, place, reason, capacity=1, passive=True,
                  newborn=False):
        """Validate a complete new life before its registration or birth event."""
        profile = self._entry(person, Person, reason)
        form = self._entry(body, Body, reason)
        mind = Mind((Attachment(key, passive=passive),), (key,), capacity)
        if newborn:
            if key in self._bodies or self._session.atlas.budgets(key):
                raise ValueError("the new life needs an unused identity")
            self._session._inherit_memories(None, key)
            try:
                self._session.atlas.position(key)
            except KeyError:
                self._session.atlas._locate(key, place)
            else:
                raise ValueError("the intended vessel is already present")
        else:
            self._place_body(key, place, profile.reason)
        self._people[key], self._bodies[key] = [profile], [form]
        self._owners[key] = key
        self._lives[key] = _Life(mind, key, profile.when, began=profile.when if newborn else None)

    def person(self, key: str) -> Person:
        return self._people[key][-1].record

    def person_history(self, key: str) -> tuple[Revision, ...]:
        return tuple(self._people[key])

    def revise_person(self, key: str, person: Person, *, reason: str) -> None:
        entry = self._entry(person, Person, reason)
        self._people[key].append(entry)
        self._log("revise-person", key, asdict(person), entry.reason)

    def body(self, key: str) -> Body:
        return self._bodies[key][-1].record

    def body_history(self, key: str) -> tuple[Revision, ...]:
        return tuple(self._bodies[key])

    def owner(self, body: str) -> str:
        return self._owners[body]

    def change_form(self, key: str, body: Body, *, reason: str) -> None:
        entry = self._change_form(key, body, reason)
        self._log("form", key, asdict(body), entry.reason)

    def _change_form(self, key, body, reason):
        """Apply a body revision within a single keeper or transformation event."""
        self.owner(key)
        entry = self._entry(body, Body, reason)
        self._bodies[key].append(entry)
        return entry

    def attach(self, owner: str, key: str, body: Body, *, place=None,
               passive=False, reason: str) -> None:
        """Add a vessel without creating a second resident or redirecting focus."""
        key = label(key)
        entry, mind = self._prepare_attachment(owner, key, body, reason, passive)
        self._place_body(key, place, entry.reason)
        self._attach(owner, key, entry, mind)
        self._log("attach", owner, key, asdict(body), passive, entry.reason)

    def _prepare_attachment(self, owner, key, body, reason, passive):
        if key in self._bodies:
            raise ValueError("body already registered")
        if self._session.souls.tracked(owner) and self._lives[owner].state == "ended":
            raise ValueError("resolve this person's return before attaching a new body")
        entry = self._entry(body, Body, reason)
        return entry, self._lives[owner].mind.attach(Attachment(key, passive=passive))

    def _attach(self, owner, key, entry, mind):
        self._bodies[key], self._owners[key] = [entry], owner
        self._lives[owner].mind = mind

    def _secondary(self, body: str) -> _Life:
        owner = self.owner(body)
        if owner == body:
            raise ValueError("requires a secondary vessel")
        return self._lives[owner]

    def lose_body(self, body: str, *, reason: str) -> None:
        """Destroy a secondary vessel without creating or ending a person."""
        reason = label(reason)
        life = self._secondary(body)
        owner = self.owner(body)
        life.mind, _ = life.mind.separate(body)
        if life.clock_body == body:
            life.clock_body = owner
        self._session.atlas._retire_body(body)
        self._session.cultivation._detach(body)
        del self._owners[body]
        self._session.arts._attention_changed(owner)
        self._log("loss", body, reason)

    def separate(self, body: str, person: Person, *, share_memories: bool,
                 reason: str) -> None:
        """Explicitly establish an independent person in a secondary vessel."""
        if type(share_memories) is not bool:
            raise TypeError("specify whether the two remember the same past")
        entry = self._entry(person, Person, reason)
        life = self._secondary(body)
        owner = self.owner(body)
        continuing, new = life.mind.separate(body)
        self._session._inherit_memories(owner if share_memories else None, body)
        life.mind = continuing
        if life.clock_body == body:
            life.clock_body = owner
        self._people[body] = [entry]
        self._lives[body] = _Life(new, body, entry.when, began=entry.when)
        self._session.cultivation._detach(body)
        self._owners[body] = body
        self._session.arts._attention_changed(owner)
        self._log("separate", body, asdict(person), share_memories, entry.reason)

    def mind(self, person: str) -> Mind:
        return self._lives[person].mind

    def _active(self, person: str) -> _Life:
        life = self._lives[person]
        if life.state != "active":
            raise ValueError("person is not active")
        return life

    def attend(self, person: str, bodies: tuple[str, ...]) -> None:
        life = self._active(person)
        previous = life.mind.focus
        life.mind = life.mind.attend(bodies)
        for body in set(life.mind.focus).difference(previous):
            self._focus_since[body] = self._session.now
        self._session.arts._attention_changed(person)
        self._log("focus", person, life.mind.focus)

    def link(self, body: str, connected: bool, *, reason: str) -> None:
        reason = label(reason)
        owner = self.owner(body)
        life = self._lives[owner]
        life.mind = life.mind.link(body, connected)
        self._session.arts._attention_changed(owner)
        self._log("link", body, connected, reason)

    def direct(self, body: str, hold: str | None) -> None:
        life = self._active(self.owner(body))
        life.mind = life.mind.direct(body, hold)
        self._log("direct", body, hold)

    def settle(self, body: str, hold: str | None, *, reason: str) -> None:
        reason = label(reason)
        self._settle(body, hold)
        self._log("settle", body, hold, reason)

    def _settle(self, body, hold):
        life = self._lives[self.owner(body)]
        life.mind = life.mind.settle(body, hold)

    def perceive(self, body: str, sense: str, subject: str, source: str, statement: str):
        """Record only the evidence the GM has established this sense can convey."""
        observer = self.owner(body)
        self._session.incarnations.ready(body, "observe")
        mind = self._active(observer).mind
        if label(sense) not in self.body(body).senses or not mind.can_sense(body):
            raise ValueError("sense unavailable through this body")
        self._session.tell(observer, subject, source, statement)

    def set_state(self, key: str, state: str, *, reason: str) -> None:
        reason = label(reason)
        if state not in ("active", "dormant", "ended"):
            raise ValueError("unknown state")
        if self._session.souls.tracked(key) and (state == "ended" or
                                                 self.experience(key).state == "ended"):
            raise ValueError("resolve the tracked death or return through Souls")
        self._set_state(key, state)
        self._log("state", key, state, reason)

    def _set_state(self, key, state):
        life = self._lives[key]
        if life.state != state:
            life.state_since = self._session.now
            life.state = state
        self._session.arts._attention_changed(key)

    def active_since(self, key: str, *, body: str | None = None) -> Fraction:
        """Reference start of current uninterrupted activity, optionally in one body."""
        life = self._active(key)
        if body is None:
            return life.state_since
        if not life.mind.can_direct(body):
            raise ValueError("this body needs current attention")
        return max(life.state_since, self._focus_since.get(body, Fraction()))

    def set_clock_body(self, key: str, body: str, *, reason: str) -> None:
        reason = label(reason)
        if self.owner(body) != key:
            raise ValueError("chosen body belongs to someone else")
        self._lives[key].clock_body = body
        self._log("clock", key, body, reason)

    def experience(self, key: str) -> Experience:
        life = self._lives[key]
        return Experience(life.elapsed, life.active, life.state, life.clock_body)

    def _advance(self, elapsed: dict[str, Fraction]):
        atlas = self._session.atlas
        for life in self._lives.values():
            if life.state == "ended":
                continue
            duration = elapsed[atlas.place(atlas.position(life.clock_body)).world]
            life.elapsed += duration
            if life.state == "active":
                life.active += duration

    def _check_body(self, actor: str) -> None:
        if actor in self._bodies and actor not in self._owners:
            raise ValueError("this body has been lost")

    def _travel_tags(self, actor: str) -> tuple[str, ...]:
        self._check_body(actor)
        return self.body(actor).travel_tags if actor in self._owners else ()

    def _check_travel(self, actor: str):
        self._check_body(actor)
        self._session.incarnations.ready(actor, "travel")
        if actor in self._owners and not self._active(self.owner(actor)).mind.can_direct(actor):
            raise ValueError("travelling deliberately requires control of this body")

    def residents(self, area: str) -> frozenset[str]:
        atlas = self._session.atlas
        atlas.place(area)
        return frozenset(key for key, life in self._lives.items()
                         if life.state != "ended"
                         and any(atlas.contains(area, p) for p in self.person(key).homes))

    def present(self, area: str) -> frozenset[str]:
        """One person per area even if several of their bodies are on site."""
        atlas = self._session.atlas
        atlas.place(area)
        return frozenset(key for key, life in self._lives.items()
                         if life.state != "ended" and any(
                             atlas.contains(area, atlas.position(part.body))
                             for part in life.mind.bodies))

    def bodies_in(self, world: str) -> frozenset[str]:
        """Every remaining body of a living person, even if asleep or disconnected."""
        world = label(world)
        self._session.reading(world)
        atlas = self._session.atlas
        return frozenset(body for body, person in self._owners.items()
                         if self._lives[person].state != "ended"
                         and atlas.place(atlas.position(body)).world == world)

    def set_practice(self, person: str, skill: str, practice: Practice, *, reason: str):
        self.person(person)
        skill = label(skill)
        entry = self._entry(practice, Practice, reason)
        self._practices.setdefault((person, skill), []).append(entry)
        self._log("practice", person, skill, asdict(practice), entry.reason)

    def practice(self, person: str, skill: str) -> Practice:
        return self._practices[person, skill][-1].record

    def practice_history(self, person: str, skill: str) -> tuple[Revision, ...]:
        return tuple(self._practices[person, skill])

    def specialists(self, skill: str, *, residents=None, present=None, qualified=True,
                    travelling=None, teaching=None, available=None, among=None) -> frozenset[str]:
        """Intersect independent filters, including an optional invitation or contact list."""
        skill = label(skill)
        tests = dict(qualified=qualified, travelling=travelling, teaching=teaching,
                     available=available)
        if any(v is not None and type(v) is not bool for v in tests.values()):
            raise TypeError("expected boolean filters or None")
        group = set(self._people) if among is None else set(_labels(among))
        if residents is not None:
            group.intersection_update(self.residents(residents))
        if present is not None:
            group.intersection_update(self.present(present))
        result = set()
        for (who, work), entries in self._practices.items():
            if who not in group or work != skill:
                continue
            life = self._lives[who]
            if life.state == "ended":
                continue
            record = entries[-1].record
            free = record.available and life.state == "active"
            if available is not None and free != available:
                continue
            if all(value is None or getattr(record, key) == value
                   for key, value in tests.items() if key != "available"):
                result.add(who)
        return frozenset(result)

    def responders(self, skill: str, destination: str, *, deadline=None, among=None,
                   modes=("walk",), tags=(), speeds=None, load=1) -> dict[str, Journey]:
        """Preview the earliest arrival per available travelling specialist.

        The deadline is an inclusive absolute reading in the destination's world.
        Use among to limit this question to people with the specified means.
        """
        atlas = self._session.atlas
        world = atlas.place(destination).world
        end = None if deadline is None else minutes(deadline)
        skill = label(skill)
        modes, tags = _labels(modes), _labels(tags)
        ready = self.specialists(skill, travelling=True, available=True, among=among)
        result = {}
        for key in sorted(ready):
            required = set(self.practice(key, skill).required_traits)
            for body in self.mind(key).focus:
                if not required.issubset(self.body(body).traits):
                    continue
                start = atlas.position(body)
                if atlas.place(start).world != world:
                    continue
                trip = atlas.plan(start, destination, actor=body, modes=modes, tags=tags,
                                  speeds=speeds, load=load)
                if trip is None or (end is not None and trip.arrival > end):
                    continue
                if key not in result or trip.arrival < result[key].arrival:
                    result[key] = trip
        return result

    def _replay(self, event):
        match event:
            case ["community", key, dict() as data, why]:
                self.add_community(key, Community(**data), reason=why)
            case ["revise-community", key, dict() as data, why]:
                self.revise_community(key, Community(**data), reason=why)
            case ["person", key, dict() as data, dict() as body, cap, passive, why]:
                self.add_person(key, Person(**data), Body(**body), capacity=cap,
                                passive=passive, reason=why)
            case ["revise-person", key, dict() as data, why]:
                self.revise_person(key, Person(**data), reason=why)
            case ["form", key, dict() as data, why]:
                self.change_form(key, Body(**data), reason=why)
            case ["attach", owner, key, dict() as data, passive, why]:
                self.attach(owner, key, Body(**data), passive=passive, reason=why)
            case ["loss", body, why]:
                self.lose_body(body, reason=why)
            case ["separate", body, dict() as data, memories, why]:
                self.separate(body, Person(**data), share_memories=memories, reason=why)
            case ["focus", key, bodies]:
                self.attend(key, bodies)
            case ["link", body, connected, why]:
                self.link(body, connected, reason=why)
            case ["direct", body, hold]:
                self.direct(body, hold)
            case ["settle", body, hold, why]:
                self.settle(body, hold, reason=why)
            case ["state", key, state, why]:
                self.set_state(key, state, reason=why)
            case ["clock", key, body, why]:
                self.set_clock_body(key, body, reason=why)
            case ["practice", key, skill, dict() as data, why]:
                self.set_practice(key, skill, Practice(**data), reason=why)
            case _:
                raise ValueError("unknown people event")
