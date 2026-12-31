"""Phase IV.8 social games. The journal is private, including sealed choices."""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import TYPE_CHECKING, NamedTuple

from .geography import label

if TYPE_CHECKING:
    from .chronicle import Chronicle


class Choice(NamedTuple):
    sign: str
    stake: int


_BEATS = {"boat": "market", "market": "rain", "rain": "boat"}


@dataclass(frozen=True, slots=True)
class Beans:
    """Public scorecard in seating order. Only completed rounds appear."""

    players: tuple[str, str]
    scores: tuple[int, int] = (0, 0)
    unused: tuple[int, int] = (6, 6)
    reveals: tuple[tuple[Choice, Choice], ...] = ()

    @property
    def rounds(self) -> int:
        return len(self.reveals)

    @property
    def winners(self) -> tuple[str, ...]:
        if self.rounds < 3:
            return ()
        return tuple(p for p, n in zip(self.players, self.scores) if n == max(self.scores))

    def _reveal(self, a: Choice, b: Choice) -> Beans:
        x, y = self.scores
        left, right = self.unused[0] - a.stake, self.unused[1] - b.stake
        if a.sign == b.sign:
            x, y = x + a.stake, y + b.stake
        elif _BEATS[a.sign] == b.sign:
            x += a.stake + b.stake
        else:
            y += a.stake + b.stake
        if self.rounds == 2:
            x, y = x + left, y + right
            left = right = 0
        return Beans(self.players, (x, y), (left, right), self.reveals + ((a, b),))


@dataclass(frozen=True, slots=True)
class Eaves:
    """Callers are ordered by which roof they choose. Everyone else runs."""

    players: tuple[str, ...]
    callers: tuple[str, ...]
    roofs: tuple[int, ...] = ()
    rounds: int = 0

    @property
    def runners(self) -> tuple[str, ...]:
        return tuple(key for key in self.players if key not in self.callers)


def _names(values) -> tuple[str, ...]:
    if not isinstance(values, (tuple, list)):
        raise TypeError("expected ordered player names")
    names = tuple(label(v) for v in values)
    if len(names) != len(set(names)):
        raise ValueError("duplicate player")
    return names


class Pastimes:
    """The GM supplies choices, race outcomes and lots. No implicit time passes."""

    def __init__(self, session: Chronicle):
        self._session = session
        self._beans: dict[str, Beans] = {}
        self._sealed: dict[str, tuple[str, Choice]] = {}
        self._eaves: dict[str, Eaves] = {}

    def _log(self, *event):
        self._session._journal.append(["game", *event])

    def _require_active(self, player: str) -> None:
        if self._session.people.experience(player).state != "active":
            raise ValueError("player is not active")

    def _seats(self, key, names):
        if key in self._beans or key in self._eaves:
            raise ValueError("game already exists")
        players = _names(names)
        for player in players:
            self._session.people.person(player)
            self._require_active(player)
        return players

    def start_beans(self, key: str, first: str, second: str) -> Beans:
        key = label(key)
        players = self._seats(key, (first, second))
        self._beans[key] = Beans(players)
        self._log("beans", key, *players)
        return self._beans[key]

    def beans(self, key: str) -> Beans:
        return self._beans[label(key)]

    def choose(self, key: str, player: str, sign: str, stake: int) -> Beans:
        """Commit the rival first. Only the second commitment changes the view."""
        key, player, sign = label(key), label(player), label(sign)
        view = self._beans[key]
        if view.rounds == 3 or player not in view.players:
            raise ValueError("no open seat for this choice")
        self._require_active(player)
        if sign not in _BEATS or type(stake) is not int or stake not in (1, 2):
            raise ValueError("choose boat, market or rain with one or two beans")
        if stake > view.unused[view.players.index(player)]:
            raise ValueError("insufficient beans")
        choice = Choice(sign, stake)
        if key in self._sealed:
            other, prior = self._sealed[key]
            if other == player:
                raise ValueError("choice already sealed")
            a, b = (prior, choice) if other == view.players[0] else (choice, prior)
            self._beans[key] = view._reveal(a, b)
            del self._sealed[key]
        else:
            self._sealed[key] = (player, choice)
        self._log("choose", key, player, sign, stake)
        return self._beans[key]

    def start_eaves(self, key: str, players: tuple[str, ...], caller: str) -> Eaves:
        key, caller = label(key), label(caller)
        players = self._seats(key, players)
        if len(players) < 3 or caller not in players:
            raise ValueError("need a caller and at least two runners")
        self._eaves[key] = Eaves(players, (caller,))
        self._log("eaves", key, players, caller)
        return self._eaves[key]

    def eaves(self, key: str) -> Eaves:
        return self._eaves[label(key)]

    def call(self, key: str, caller: str, roof: int) -> Eaves:
        """The second number completes the call and starts the race."""
        key, caller = label(key), label(caller)
        race = self._eaves[key]
        expected = race.callers[-1] if race.roofs else race.callers[0]
        if len(race.roofs) == 2 or caller != expected:
            raise ValueError("not this player's turn to call")
        self._require_active(caller)
        if type(roof) is not int or not 1 <= roof <= 6 or roof in race.roofs:
            raise ValueError("call two different roofs numbered one to six")
        self._eaves[key] = replace(race, roofs=(*race.roofs, roof))
        self._log("call", key, caller, roof)
        return self._eaves[key]

    def finish(self, key: str, *, last=(), errors=(), lot=None) -> Eaves:
        """Give all last-place ties and/or runners who erred in order of error.

        Two erring runners share the call where two runners would remain.
        For other ties supply the name selected by lot.
        """
        key = label(key)
        race = self._eaves[key]
        last, errors = _names(last), _names(errors)
        if len(race.roofs) != 2 or not (errors or last):
            raise ValueError("need a complete call and a result")
        if not set(last + errors).issubset(race.runners):
            raise ValueError("only runners can place or err")
        candidates = errors or last
        shared = len(errors) >= 2 and len(race.players) >= 4
        if shared or len(candidates) == 1:
            if lot is not None:
                raise ValueError("this result needs no lot")
            callers = candidates[:2]
        else:
            if lot is None:
                raise ValueError("a tied result needs a lot")
            lot = label(lot)
            if lot not in candidates:
                raise ValueError("supply a valid tie-breaking lot")
            callers = (lot,)
        self._eaves[key] = Eaves(race.players, callers, rounds=race.rounds + 1)
        self._log("finish", key, last, errors, lot)
        return self._eaves[key]

    def _replay(self, event):
        match event:
            case ["beans", key, first, second]:
                self.start_beans(key, first, second)
            case ["choose", key, who, sign, stake]:
                self.choose(key, who, sign, stake)
            case ["eaves", key, players, caller]:
                self.start_eaves(key, players, caller)
            case ["call", key, who, roof]:
                self.call(key, who, roof)
            case ["finish", key, last, errors, lot]:
                self.finish(key, last=last, errors=errors, lot=lot)
            case _:
                raise ValueError("unknown game event")
