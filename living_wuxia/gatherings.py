"""XV.9–10, 15. The keeper resolves actions. These records keep their consequences."""

from collections import Counter
from dataclasses import asdict, dataclass, replace
from fractions import Fraction

from .geography import label
from .pastimes import _names
from .routes import minutes
from .routines import _time


@dataclass(frozen=True, slots=True)
class Cast:
    """Zero misses. Slide names a rival ring by its beat in this round."""

    player: str
    button: int = 0
    slide: int = 0
    outside: bool = False
    qi: bool = False

    def __post_init__(self):
        object.__setattr__(self, "player", label(self.player))
        if type(self.button) is not int or self.button not in (0, 1, 2):
            raise ValueError("use zero or a button number")
        if type(self.slide) is not int or self.slide not in range(4):
            raise ValueError("specify the beat of the rival ring")
        if type(self.outside) is not bool or type(self.qi) is not bool:
            raise TypeError("outside and qi are flags")


@dataclass(frozen=True, slots=True)
class Sleeves:
    place: str
    left: tuple[str, ...]
    right: tuple[str, ...]
    qi: bool
    rings: tuple[tuple[int, int], ...] = ()
    rounds: tuple[tuple[int, int], ...] = ()
    playoff: bool = False
    shared: bool = False

    @property
    def scores(self):
        return tuple(sum(pair[i] for pair in self.rounds) for i in range(2))

    @property
    def tied(self):
        return len(self.rounds) >= 3 and self.scores[0] == self.scores[1]

    @property
    def winners(self):
        if self.shared:
            return self.left + self.right
        if len(self.rounds) < 3 or self.tied:
            return ()
        return self.left if self.scores[0] > self.scores[1] else self.right


@dataclass(frozen=True, slots=True)
class Programme:
    place: str
    question: str
    opens: Fraction
    closes: Fraction
    performances: tuple[tuple[str, str], ...] = ()
    requests: tuple[tuple[str, str], ...] = ()

    @property
    def support(self):
        counts = Counter(author for _, author in self.requests)
        return {name: counts[name] for name, _ in self.performances}


@dataclass(frozen=True, slots=True)
class Heat:
    place: str
    channel: str
    players: tuple[str, ...]
    penalties: tuple[Fraction, ...]
    begun: Fraction
    water_arts: bool
    arrivals: tuple[tuple[str, Fraction], ...] = ()
    next_name: str | None = None

    @property
    def times(self):
        """Adjusted minutes, preserving the actual crossings separately."""
        costs = dict(zip(self.players, self.penalties))
        return {p: t - self.begun + costs[p] for p, t in self.arrivals}

    @property
    def winners(self):
        if len(self.arrivals) < len(self.players):
            return ()
        scores = self.times
        best = min(scores.values())
        return tuple(p for p in self.players if scores[p] == best)

    @property
    def last(self):
        """The naming custom follows the last boat across the line, before handicaps."""
        if len(self.arrivals) < len(self.players):
            return ()
        return tuple(p for p, t in self.arrivals if t == self.arrivals[-1][1])


@dataclass(frozen=True, slots=True)
class PursuitEntry:
    when: Fraction
    local: Fraction
    person: str
    place: str
    purpose: str
    activity: str
    result: str
    fulfilled: bool


class Gatherings:
    """No implicit time, audience, outcome of a contested action or gain in skill."""

    def __init__(self, session):
        self._session = session
        self._games = {}
        self._programmes = {}
        self._heats = {}
        self._journals = {}

    def _log(self, *event):
        self._session._journal.append(["gathering", *event])

    def _here(self, place, *people):
        c = self._session
        c.interiors._require(c.atlas.place(place).world)
        for who in people:
            mind = c.people._active(who).mind
            if not any(c.atlas.contains(place, c.atlas.position(b)) for b in mind.focus):
                raise ValueError("a participant is elsewhere")

    def _local(self, place):
        return self._session.reading(self._session.atlas.place(place).world)

    def start(self, key, place, left, right, *, qi: bool) -> Sleeves:
        """Each side has three rings. In doubles the pair choose who casts on each beat."""
        key, place = label(key), label(place)
        left, right = _names(left), _names(right)
        if (key in self._games or len(left) not in (1, 2) or len(left) != len(right)
                or set(left).intersection(right) or type(qi) is not bool):
            raise ValueError("use a new match, two equal sides and a clear rule on qi")
        self._here(place, *left, *right)
        game = Sleeves(place, left, right, qi)
        self._games[key] = game
        self._log("start", key, place, left, right, qi)
        return game

    def sleeves(self, key) -> Sleeves:
        return self._games[label(key)]

    def beat(self, key, left: Cast, right: Cast) -> Sleeves:
        """Resolve both casts together. A void throw can neither score nor displace."""
        key = label(key)
        g = self.sleeves(key)
        if g.winners or (g.tied and not g.playoff):
            raise ValueError("rounds have ended")
        self._here(g.place, *g.left, *g.right)
        casts = (left, right)
        for cast, side in zip(casts, (g.left, g.right)):
            if not isinstance(cast, Cast) or cast.player not in side:
                raise ValueError("each side casts one ring")
            if cast.qi and not g.qi:
                raise ValueError("qi is outside the agreed game")
            if g.playoff and cast.button == 2:
                raise ValueError("only the first button remains")
        rings = [list(pair) for pair in g.rings]
        rings.append([0 if cast.outside else cast.button for cast in casts])
        for i, cast in enumerate(casts):
            if not cast.outside and cast.slide:
                if cast.slide > len(rings) or not rings[cast.slide - 1][1 - i]:
                    raise ValueError("the specified ring covers no button")
                rings[cast.slide - 1][1 - i] = 0
        if len(rings) == 3:
            score = tuple(sum(bool(button) for button in side) for side in zip(*rings))
            new = replace(g, rings=(), rounds=(*g.rounds, score), playoff=False)
        else:
            new = replace(g, rings=tuple(map(tuple, rings)))
        self._games[key] = new
        self._log("beat", key, asdict(left), asdict(right))
        return new

    def tie(self, key, *, decider=False, agreed=()) -> Sleeves:
        """The ordinary result is shared. A new single-button round needs every player."""
        key = label(key)
        g = self.sleeves(key)
        parties = _names(agreed)
        if not g.tied or g.shared or g.playoff or type(decider) is not bool:
            raise ValueError("there is no open tie")
        if set(parties) != (set(g.left + g.right) if decider else set()):
            raise ValueError("agree as a group to play on or leave honours shared")
        new = replace(g, playoff=decider, shared=not decider)
        self._games[key] = new
        self._log("tie", key, decider, parties)
        return new

    def announce(self, key, place, question, *, opens, closes) -> Programme:
        """Plan a local request window. Performances precede the public count."""
        key, place, question = map(label, (key, place, question))
        opens, closes = minutes(opens), minutes(closes)
        self._here(place)
        if key in self._programmes or not self._local(place) < opens < closes:
            raise ValueError("allow time for performances before voting opens")
        item = Programme(place, question, opens, closes)
        self._programmes[key] = item
        self._log("announce", key, place, question, opens, closes)
        return item

    def programme(self, key) -> Programme:
        return self._programmes[label(key)]

    def perform(self, key, author, piece) -> Programme:
        key, author, piece = map(label, (key, author, piece))
        pr = self.programme(key)
        if self._local(pr.place) >= pr.opens or author in pr.support:
            raise ValueError("one piece per performer before requests open")
        self._here(pr.place, author)
        new = replace(pr, performances=(*pr.performances, (author, piece)))
        self._programmes[key] = new
        self._log("perform", key, author, piece)
        return new

    def request(self, key, guest, author) -> Programme:
        key, guest, author = map(label, (key, guest, author))
        pr = self.programme(key)
        if (not pr.opens <= self._local(pr.place) < pr.closes
                or guest in dict(pr.requests) or author not in pr.support):
            raise ValueError("one request per guest for an actual performance during voting")
        self._here(pr.place, guest)
        new = replace(pr, requests=(*pr.requests, (guest, author)))
        self._programmes[key] = new
        self._log("request", key, guest, author)
        return new

    def invited(self, key) -> tuple[str, ...]:
        pr = self.programme(key)
        if self._local(pr.place) < pr.closes or not pr.requests:
            return ()
        counts = pr.support
        best = max(counts.values())
        return tuple(p for p in counts if counts[p] == best)

    def launch(self, key, place, channel, players, *, handicaps=None) -> Heat:
        """Separate assisted division when a handicap in local minutes is supplied per boat."""
        key, place, channel = map(label, (key, place, channel))
        players = _names(players)
        if key in self._heats or len(players) < 2:
            raise ValueError("start a fresh heat with at least two entries")
        if handicaps is not None and (not isinstance(handicaps, dict)
                                      or set(handicaps) != set(players)):
            raise ValueError("agree one handicap per assisted entry")
        penalties = tuple(minutes(handicaps[p] if handicaps is not None else 0) for p in players)
        self._here(place, *players)
        race = Heat(place, channel, players, penalties, self._local(place), handicaps is not None)
        self._heats[key] = race
        self._log("launch", key, place, channel, players,
                  dict(zip(players, penalties)) if race.water_arts else None)
        return race

    def finish(self, key, who, *, assisted=False) -> Heat:
        """Record a boat reaching the line at the current local reading."""
        key, who = label(key), label(who)
        h = self.heat(key)
        if who not in h.players or who in h.times or type(assisted) is not bool:
            raise ValueError("each entry finishes only once")
        if assisted and not h.water_arts:
            raise ValueError("water arts have a separate race")
        self._here(h.place)
        now = self._local(h.place)
        if now <= h.begun:
            raise ValueError("the boats have only just been released")
        result = replace(h, arrivals=(*h.arrivals, (who, now)))
        self._heats[key] = result
        self._log("finish", key, who, assisted)
        return result

    def heat(self, key) -> Heat:
        return self._heats[label(key)]

    def name_boat(self, key, who, name) -> Heat:
        key, who, name = map(label, (key, who, name))
        h = self.heat(key)
        if h.water_arts or who not in h.last or h.next_name is not None:
            raise ValueError("one name from a last finisher in the ordinary race")
        self._session.people._active(who)
        result = replace(h, next_name=name)
        self._heats[key] = result
        self._log("name", key, who, name)
        return result

    def record(self, key, person, place, *, purpose, activity, result,
               fulfilled=False) -> PursuitEntry:
        """A personal history of a chosen activity, including changes of purpose."""
        key, person, place, purpose, activity, result = map(
            label, (key, person, place, purpose, activity, result))
        entries = self.history(key)
        if type(fulfilled) is not bool or (entries and entries[-1].person != person):
            raise ValueError("keep each person's history under their own key")
        self._here(place, person)
        entry = PursuitEntry(self._session.now, self._local(place), person, place, purpose,
                             activity, result, fulfilled)
        self._journals.setdefault(key, []).append(entry)
        self._log("record", key, person, place, purpose, activity, result, fulfilled)
        return entry

    def history(self, key) -> tuple[PursuitEntry, ...]:
        return tuple(self._journals.get(label(key), ()))

    def _replay(self, event):
        match event:
            case ["start", k, place, left, right, qi]:
                self.start(k, place, left, right, qi=qi)
            case ["beat", k, dict() as left, dict() as right]:
                self.beat(k, Cast(**left), Cast(**right))
            case ["tie", k, decider, parties]:
                self.tie(k, decider=decider, agreed=parties)
            case ["announce", k, place, text, start, end]:
                self.announce(k, place, text, opens=_time(start), closes=_time(end))
            case ["perform", k, author, piece]:
                self.perform(k, author, piece)
            case ["request", k, guest, author]:
                self.request(k, guest, author)
            case ["launch", k, place, channel, people, handicaps] if (
                    handicaps is None or isinstance(handicaps, dict)):
                costs = None if handicaps is None else {p: _time(t) for p, t in handicaps.items()}
                self.launch(k, place, channel, people, handicaps=costs)
            case ["finish", k, who, assisted]:
                self.finish(k, who, assisted=assisted)
            case ["name", k, who, name]:
                self.name_boat(k, who, name)
            case ["record", k, who, place, purpose, activity, result, fulfilled]:
                self.record(k, who, place, purpose=purpose, activity=activity, result=result,
                            fulfilled=fulfilled)
            case _:
                raise ValueError("unknown gathering event")
