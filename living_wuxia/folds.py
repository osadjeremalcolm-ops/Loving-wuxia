"""IV.14, Painting the Part That Went Missing. Only view() is public at the table."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from fractions import Fraction
from typing import TYPE_CHECKING

from .geography import label
from .routes import minutes

if TYPE_CHECKING:
    from .chronicle import Chronicle


@dataclass(frozen=True, slots=True)
class SheetView:
    place: str
    subject: str
    paper: str
    ink: str
    teller: str | None
    turns: int
    next_painter: str | None
    ends: tuple[str, ...]
    drawings: tuple[tuple[str, str], ...]
    ink_active: bool
    changes: tuple[str, ...]
    stories: tuple[tuple[str, str], ...]
    winner: str | None
    house_until: Fraction | None


@dataclass
class _Sheet:
    place: str
    subject: str
    painters: tuple[str, ...]
    teller: str | None
    paper: str
    ink: str
    ink_until: Fraction | None
    ends: tuple[str, ...] = ()
    drawings: list[tuple[str, str]] = field(default_factory=list)
    changes: list[str] = field(default_factory=list)
    stories: dict[str, str] = field(default_factory=dict)
    winner: str | None = None
    house_until: Fraction | None = None

    def next_painter(self) -> str | None:
        n = len(self.drawings)
        return self.painters[n % len(self.painters)] if n < 4 else None


def _lines(values) -> tuple[str, str]:
    if not isinstance(values, (tuple, list)) or len(values) != 2:
        raise ValueError("leave exactly two visible line ends")
    return label(values[0]), label(values[1])


class Folds:
    """The GM resolves reach, skill, ink behaviour, audience preferences and time."""

    def __init__(self, session: Chronicle):
        self._session = session
        self._sheets: dict[str, _Sheet] = {}

    def _now(self, place):
        return self._session.reading(self._session.atlas.place(place).world)

    def _participant(self, key):
        key = label(key)
        self._session.people.person(key)
        if self._session.people.experience(key).state != "active":
            raise ValueError("participant is inactive")
        return key

    def _log(self, *event):
        self._session._journal.append(["fold", *event])

    def start(self, key, place, subject, painters, *, teller=None,
              paper="Rice paper", ink="Black ink", moving_minutes=None) -> None:
        """Name a familiar scene. Moving ink's lifetime begins now in local minutes."""
        key, place, subject, paper, ink = map(label, (key, place, subject, paper, ink))
        if key in self._sheets:
            raise ValueError("sheet already in play")
        now = self._now(place)
        if not isinstance(painters, (list, tuple)) or not 1 <= len(painters) <= 4:
            raise ValueError("choose one to four painters in order")
        order = tuple(self._participant(p) for p in painters)
        if len(set(order)) != len(order):
            raise ValueError("list each painter once, turns rotate automatically")
        if teller is not None:
            teller = self._participant(teller)
        duration = None if moving_minutes is None else minutes(
            moving_minutes, "moving_minutes", positive=True)
        until = None if duration is None else now + duration
        self._sheets[key] = _Sheet(place, subject, order, teller, paper, ink, until)
        self._log("start", key, place, subject, order, teller, paper, ink,
                  None if duration is None else str(duration))

    def view(self, key) -> SheetView:
        """A detached snapshot. Nothing under an earlier fold is included."""
        sheet = self._sheets[label(key)]
        now = self._now(sheet.place)
        painter = sheet.next_painter()
        held = sheet.house_until
        return SheetView(
            sheet.place, sheet.subject, sheet.paper, sheet.ink, sheet.teller,
            len(sheet.drawings), painter, sheet.ends,
            tuple(sheet.drawings) if painter is None else (),
            sheet.ink_until is not None and now < sheet.ink_until,
            tuple(sheet.changes) if painter is None else (),
            tuple(sheet.stories.items()), sheet.winner,
            held if held is not None and now < held else None,
        )

    def draw(self, key, painter, drawing, ends=()) -> None:
        """Commit one resolved drawing. The fourth turn opens the sheet."""
        key, drawing = label(key), label(drawing)
        sheet = self._sheets[key]
        painter = self._participant(painter)
        if painter != sheet.next_painter():
            raise ValueError("out of turn or sheet already open")
        final = len(sheet.drawings) == 3
        lines = () if final and ends in ((), []) else _lines(ends)
        sheet.drawings.append((painter, drawing))
        sheet.ends = () if final else lines
        self._log("draw", key, painter, drawing, lines)

    def move_ink(self, key, change, *, ends=None) -> None:
        """Record a witnessed change separately from the original brushwork."""
        key, change = label(key), label(change)
        sheet = self._sheets[key]
        if not sheet.drawings or not self.view(key).ink_active:
            raise ValueError("no moving ink on the paper")
        if ends is not None:
            if sheet.next_painter() is None:
                raise ValueError("an open sheet has no folded edge")
            ends = _lines(ends)
            sheet.ends = ends
        sheet.changes.append(change)
        self._log("move", key, change, ends)

    def tell(self, key, speaker, story) -> None:
        """Any guest can offer an account after the reveal, including during a tie."""
        key, story = label(key), label(story)
        sheet = self._sheets[key]
        speaker = self._participant(speaker)
        if sheet.next_painter() is not None or sheet.winner is not None:
            raise ValueError("the sheet must be open and unawarded")
        if speaker in sheet.stories:
            raise ValueError("that guest already submitted an account")
        sheet.stories[speaker] = story
        self._log("tell", key, speaker, story)

    def vote(self, key, counts: Mapping[str, int]) -> str | None:
        """Count a resolved ballot. A tie leaves the sheet here for seven local days."""
        key = label(key)
        sheet = self._sheets[key]
        if sheet.winner is not None or self.view(key).house_until is not None:
            raise ValueError("already awarded or still held by the house")
        if not isinstance(counts, Mapping):
            raise TypeError("expected a tally by storyteller")
        votes = dict(counts)
        if not votes or votes.keys() != sheet.stories.keys():
            raise ValueError("supply one count per submitted story")
        if any(type(n) is not int or n < 0 for n in votes.values()) or not any(votes.values()):
            raise ValueError("use nonnegative integers with at least one vote cast")
        best = max(votes.values())
        leaders = [speaker for speaker, n in votes.items() if n == best]
        if len(leaders) == 1:
            sheet.winner = leaders[0]
            sheet.house_until = None
        else:
            sheet.house_until = self._now(sheet.place) + 7 * 24 * 60
        self._log("vote", key, votes)
        return sheet.winner

    def _replay(self, event):
        match event:
            case ["start", key, place, subject, painters, teller, paper, ink, duration]:
                if duration is not None and not isinstance(duration, str):
                    raise ValueError("expected exact rational text")
                self.start(key, place, subject, painters, teller=teller, paper=paper,
                           ink=ink, moving_minutes=None if duration is None else Fraction(duration))
            case ["draw", key, painter, drawing, ends]:
                self.draw(key, painter, drawing, ends)
            case ["move", key, change, ends]:
                self.move_ink(key, change, ends=ends)
            case ["tell", key, speaker, story]:
                self.tell(key, speaker, story)
            case ["vote", key, counts]:
                self.vote(key, counts)
            case _:
                raise ValueError("unknown folded-paper event")
