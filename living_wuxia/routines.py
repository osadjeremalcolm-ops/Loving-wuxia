"""Private schedules in local minutes. An expectation never moves a person."""

from __future__ import annotations

from bisect import bisect_right, insort
from dataclasses import asdict, dataclass
from fractions import Fraction
from math import ceil
from operator import itemgetter
from typing import TYPE_CHECKING

from .geography import Number, _labels, label
from .routes import minutes

if TYPE_CHECKING:
    from .chronicle import Account, Chronicle


def _welcome(value):
    if value is not None and type(value) is not bool:
        raise TypeError("welcome must be a boolean or None")


@dataclass(frozen=True, slots=True)
class Routine:
    """One local interval or an indefinitely repeating one. The end is excluded."""

    world: str
    title: str
    start: Number
    duration: Number
    period: Number | None = None
    place: str | None = None
    participants: tuple[str, ...] = ()
    welcome: bool | None = None

    def __post_init__(self):
        for field in ("world", "title"):
            object.__setattr__(self, field, label(getattr(self, field)))
        if self.place is not None:
            object.__setattr__(self, "place", label(self.place))
        names = tuple(dict.fromkeys(_labels(self.participants)))
        object.__setattr__(self, "participants", names)
        object.__setattr__(self, "start", minutes(self.start, "start"))
        for field in ("duration", "period"):
            value = getattr(self, field)
            if field == "duration" or value is not None:
                object.__setattr__(self, field, minutes(value, field, positive=True))
        _welcome(self.welcome)


@dataclass(frozen=True, slots=True)
class Occurrence:
    key: str
    start: Fraction
    end: Fraction
    routine: Routine


def _time(value: str) -> Fraction:
    if not isinstance(value, str):
        raise ValueError("expected exact local minutes")
    return Fraction(value)


def _decode(data: dict) -> Routine:
    values = data.copy()
    for field in ("start", "duration", "period"):
        if field != "period" or values[field] is not None:
            values[field] = _time(values[field])
    return Routine(**values)


class Routines:
    """Schedules apply to starts from each revision onward. Reports stay independent."""

    def __init__(self, session: Chronicle):
        self._session = session
        self._versions: dict[str, list[tuple[Fraction, Routine]]] = {}
        self._cancelled: dict[str, set[Fraction]] = {}
        self._ends: dict[str, dict[Fraction, Fraction]] = {}
        self._order: dict[str, int] = {}
        self._worlds: dict[str, set[str]] = {}
        self._once: dict[tuple[str, str], list[tuple[Fraction, Fraction, str]]] = {}
        self._repeating: dict[tuple[str, str], dict[str, None]] = {}

    def _index(self, key: str, rule: Routine) -> None:
        """Keep candidate windows in their own clock, including superseded versions.

        Revisions only replace future starts. A cancellation or early finish
        can shorten an indexed interval, so next() still settles every match.
        """
        for who in rule.participants:
            self._worlds.setdefault(who, set()).add(rule.world)
            group = who, rule.world
            if rule.period is None:
                entry = (rule.start + rule.duration, rule.start, key)
                insort(self._once.setdefault(group, []), entry)
            else:
                self._repeating.setdefault(group, {})[key] = None

    def _candidates(self, person, world, start, end=None):
        group = person, world
        seen = set()
        for key in self._repeating.get(group, ()):
            seen.add(key)
            yield key
        # End exactly at start is already free. Skip the whole expired
        # prefix without walking the player's attendance history.
        once = self._once.get(group, ())
        first = bisect_right(once, start, key=itemgetter(0))
        for index in range(first, len(once)):
            _, opening, key = once[index]
            if key not in seen and (end is None or opening < end):
                seen.add(key)
                yield key

    def upcoming(self, person: str) -> tuple[Occurrence, ...]:
        """One active or upcoming occurrence per routine, in registration order."""
        person = label(person)
        keys = (key for world in self._worlds.get(person, ())
                for key in self._candidates(person, world, self._session.reading(world)))
        return tuple(event for key in sorted(keys, key=self._order.__getitem__)
                     if (event := self.next(key, participant=person)) is not None)

    def _validate(self, routine: Routine) -> Fraction:
        if not isinstance(routine, Routine):
            raise TypeError("expected a Routine")
        now = self._session.reading(routine.world)
        if routine.place is not None:
            if self._session.atlas.place(routine.place).world != routine.world:
                raise ValueError("place uses another local clock")
        for name in routine.participants:
            self._session.people.person(name)
        return now

    def add(self, key: str, routine: Routine) -> None:
        """An existing local custom may predate the first observation."""
        key = label(key)
        if key in self._versions:
            raise ValueError("routine already registered")
        self._validate(routine)
        self._order[key] = len(self._versions)
        self._versions[key] = [(Fraction(), routine)]
        self._cancelled[key] = set()
        self._ends[key] = {}
        self._index(key, routine)
        self._session._journal.append(["routine", "add", key, asdict(routine)])

    def routine(self, key: str) -> Routine:
        return self._versions[label(key)][-1][1]

    def revise(self, key: str, routine: Routine, *, reason: str) -> None:
        """Replace future starts, retaining past starts and dated cancellations."""
        key, reason = label(key), label(reason)
        now = self._validate(routine)
        if self.routine(key).world != routine.world:
            raise ValueError("a revision must use the same local clock")
        self._versions[key].append((now, routine))
        self._index(key, routine)
        self._session._journal.append(["routine", "revise", key, asdict(routine), reason])

    def cancel(self, key: str, start: Number, *, reason: str) -> None:
        """Cancel the occurrence beginning exactly at this local minute."""
        key, reason = label(key), label(reason)
        start = minutes(start, "start")
        rule = self.routine(key)
        delta = start - rule.start
        if start < self._session.reading(rule.world):
            raise ValueError("cannot cancel a past start")
        if delta < 0 or (delta and (rule.period is None or delta % rule.period)):
            raise ValueError("no occurrence starts then")
        if start in self._cancelled[key]:
            raise ValueError("occurrence already cancelled")
        self._cancelled[key].add(start)
        self._session._journal.append(["routine", "cancel", key, str(start), reason])

    def finish(self, key: str, *, reason: str) -> None:
        """End just the earliest active occurrence at the current local instant."""
        key, reason = label(key), label(reason)
        now = self._session.reading(self.routine(key).world)
        current = self.next(key, now)
        if current is None or current.start > now:
            raise ValueError("no active occurrence to finish")
        self._ends[key][current.start] = now
        self._session._journal.append(["routine", "finish", key, reason])

    def next(self, key: str, at: Number | None = None, *,
             place: str | None = None, participant: str | None = None) -> Occurrence | None:
        """Earliest current or later occurrence, optionally in or around a venue."""
        key = label(key)
        world = self.routine(key).world
        now = self._session.reading(world) if at is None else minutes(at)
        atlas = self._session.atlas
        if place is not None:
            place = label(place)
            if atlas.place(place).world != world:
                return None
        versions = self._versions[key]
        for i, (effective, rule) in enumerate(versions):
            if participant is not None and participant not in rule.participants:
                continue
            if place is not None and rule.place is not None:
                if not (atlas.contains(place, rule.place) or atlas.contains(rule.place, place)):
                    continue
            start, period = rule.start, rule.period
            if period is not None:
                # Start on/after this revision, with the end strictly after now.
                first = ceil((effective - start) / period)
                live = (now - start - rule.duration) // period + 1
                start += max(0, first, live) * period
            elif start < effective:
                continue
            cutoff = versions[i + 1][0] if i + 1 < len(versions) else None
            while cutoff is None or start < cutoff:
                end = self._ends[key].get(start, start + rule.duration)
                if start not in self._cancelled[key] and end > max(start, now):
                    return Occurrence(key, start, end, rule)
                if period is None:
                    break
                start += period
        return None

    def busy(self, person: str, world: str, start: Number, end: Number, *, serving=()) -> bool:
        """Check other commitments, allowing service within its own named open hours."""
        serving = frozenset(_labels(serving))
        person, world = label(person), label(world)
        self._session.people.person(person)
        self._session.reading(world)
        start, end = minutes(start), minutes(end)
        if start >= end:
            raise ValueError("expected a positive interval")
        for key in self._candidates(person, world, start, end):
            event = self.next(key, start, participant=person)
            if event is not None and event.start < end:
                if key in serving and event.start <= start:
                    continue
                return True
        return False

    def active(self, key: str, at: Number | None = None, *, place: str | None = None) -> bool:
        now = self._session.reading(self.routine(key).world) if at is None else minutes(at)
        window = self.next(key, now, place=place)
        return window is not None and window.start <= now

    def remember(self, observer: str, key: str, date: Number, *, source: str,
                 welcome: bool | None = None, note: str = "") -> None:
        """Disclose only what was reported. Use a neutral key for sensitive dates."""
        key = label(key)
        self.routine(key)
        observer = label(observer)
        # A dated recollection can predate a full profile. Honour a known life state.
        try:
            self._session.people._active(observer)
        except KeyError:
            pass
        _welcome(welcome)
        if not isinstance(note, str):
            raise TypeError("note must be text")
        text = f"Local minute {minutes(date, 'date')}."
        if welcome is not None:
            text += " Observance welcome." if welcome else " Observance unwelcome."
        if note.strip():
            text += " " + note.strip()
        self._session.tell(observer, f"routine/{key}", source, text)

    def known(self, observer: str, key: str) -> tuple[Account, ...]:
        return self._session.known(label(observer), f"routine/{label(key)}")

    def _replay(self, event):
        match event:
            case ["add", key, dict() as data]:
                self.add(key, _decode(data))
            case ["revise", key, dict() as data, reason]:
                self.revise(key, _decode(data), reason=reason)
            case ["cancel", key, start, reason]:
                self.cancel(key, _time(start), reason=reason)
            case ["finish", key, reason]:
                self.finish(key, reason=reason)
            case _:
                raise ValueError("unknown routine event")
