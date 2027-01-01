"""XVI.4, 10–11, 14, 17–19. Reconstruct a particular point of view before speaking."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import TYPE_CHECKING

from .context_recall import Topics, recent
from .geography import label
from .harvest import _count
from .training import _distinct

if TYPE_CHECKING:
    from .chronicle import Account


@dataclass(frozen=True, slots=True)
class Speech:
    """Private staging. The address and the audience can differ."""

    when: Fraction
    place: str
    body: str
    subject: str
    source: str
    words: str
    to: tuple[str, ...]
    witnesses: tuple[str, ...]
    about: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class ReadingOfEvents:
    when: Fraction
    subject: str
    conclusion: str
    evidence: tuple[Account, ...]


@dataclass(frozen=True, slots=True)
class SceneRecall:
    """For portraying one individual, including their fallible private interpretation."""

    accounts: tuple[Account, ...]
    opinions: tuple[ReadingOfEvents, ...]
    toward: tuple[tuple[str, str], ...]
    said_to_listener: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class Still:
    """Only information already clear from the chosen perspective."""

    when: Fraction
    local: Fraction
    location: str
    company: tuple[str, ...]
    moment: str
    last: Account | None
    awaiting: str

    @property
    def clock(self):
        hour, minute = divmod(self.local // 1 % 1440, 60)
        return f"{hour:02d}:{minute:02d}"

    def render(self):
        lines = [f"{self.location}  ◇  {self.clock}"]
        if self.company:
            lines.append("  ·  ".join(self.company))
        lines.append(self.moment)
        if self.last:
            lines.append(f"{self.last.source} — {self.last.statement}")
        if self.awaiting:
            lines.append(self.awaiting)
        return "\n".join(lines)


class Scenes:
    def __init__(self, session):
        self._session = session
        self._topics = {}
        self._lines: dict[str, Speech] = {}
        self._heard = {}
        self._past_words = {}
        self._addressed_topics = {}
        self._outgoing = {}
        self._receipts = {}
        self._recognised = {}
        self._recognised_topics = {}
        self._speakers = {}
        self._opinions = {}
        self._opinion_topics = {}
        self._stops = []
        self._viewpoint = None
        self._company = ()

    def _log(self, *event):
        self._session._journal.append(["scene", *event])

    def _index(self, observer, position, topics):
        """Derived from every account, including pre-XVI testimony and inherited memories."""
        if observer not in self._topics:
            self._topics[observer] = Topics()
        self._topics[observer].add(position, topics)

    def _inherit(self, original, new):
        if original in self._topics:
            self._topics[new] = self._topics[original].copy()
        self._outgoing[new] = self._outgoing.get(original, set()).copy()
        for (listener, speaker), indices in tuple(self._recognised.items()):
            if listener == original:
                self._recognised[new, speaker] = indices.copy()
                self._recognised_topics[new, speaker] = self._recognised_topics[listener, speaker].copy()

    def received(self, observer, subject, *, source=None):
        """Personal reports and their original positions in known(observer, subject).

        Speaking also produces an account for the speaker. That memory of
        speaking, even if later inherited, cannot refresh an incoming report.
        """
        observer, subject = label(observer), label(subject)
        own = self._outgoing.get(observer, ())
        accounts = self._session._accounts.get(observer, ())
        positions = self._topics.get(observer, {}).get(subject, ())
        primary = (i for i in positions if accounts[i].subject == subject)
        return tuple((n, accounts[i]) for n, i in enumerate(primary)
                     if i not in own and (source is None or accounts[i].source == source))

    def recall(self, observer, *subjects, source=None) -> tuple[Account, ...]:
        """One subject or a union in actual delivery order. No facts or implied witnesses."""
        observer, subjects = label(observer), _distinct(subjects)
        if not subjects:
            raise ValueError("name a subject for recall")
        if source is not None:
            source = label(source)
        index = self._topics.get(observer, {})
        accounts = self._session._accounts.get(observer, ())
        keys = index.get(subjects[0], ()) if len(subjects) == 1 else sorted(
            {i for topic in subjects for i in index.get(topic, ())})
        return tuple(accounts[i] for i in keys if source is None or accounts[i].source == source)

    def _account(self, observer, topic, index):
        positions = self._topics.get(observer, {}).get(label(topic), ())
        if _count(index, zero=True) >= len(positions):
            raise ValueError("the observer never received that account")
        return self._session._accounts[observer][positions[index]]

    def _listener(self, body, sense):
        c = self._session
        person = c.people.owner(body)
        if c.turns.travelling(body):
            raise ValueError("the traveller has left this meeting place")
        mind = c.people._active(person).mind
        if sense not in c.people.body(body).senses or not mind.can_sense(body):
            raise ValueError("the intended witness cannot perceive this")
        return person

    def say(self, key, body, subject, words, *, source, to=(), witnesses=(), about=(),
            recognised_by=()):
        """Use body IDs for hearing, person IDs for those who identified the speaker."""
        recognised = _distinct(recognised_by)
        start = len(self._session._journal)
        row = self._say(key, body, subject, words, source, to, witnesses, about, recognised)
        self._log("say", label(key), row.body, row.subject, row.words,
                  row.source, row.to, row.witnesses, row.about)
        if recognised:
            self._session.relationships._line(label(key), row, start, recognised)
        return row

    def _say(self, key, body, subject, words, source, to, witnesses, about, recognised=()):
        key, body, subject, source = map(label, (key, body, subject, source))
        label(words)  # Preserve even an awkward original line verbatim.
        to, witnesses, about = map(_distinct, (to, witnesses, about))
        topics = _distinct((subject, *about))
        if key in self._lines:
            raise ValueError("this exchange already happened")
        c = self._session
        place = c.atlas.position(body)
        c.harvest._present(body, place)
        speaker = c.people.owner(body)
        owners = [speaker]
        for other in _distinct((*to, *witnesses)):
            if c.atlas.position(other) != place:
                raise ValueError("use a supported channel or an actual fragment across rooms")
            owners.append(self._listener(other, "hearing"))
        if recognised and (speaker in recognised or not set(recognised).issubset(owners[1:])):
            raise ValueError("only an actual listener can recognise the speaker")
        row = Speech(c.now, place, body, subject, source, words, to, witnesses, about)
        self._lines[key] = row
        self._speakers[key] = speaker
        self._heard[key] = set(owners)
        self._outgoing.setdefault(speaker, set()).add(len(c._accounts.get(speaker, ())))
        for owner in dict.fromkeys(owners):
            c._receive(owner, subject, source, words, about=about)
            self._receipts[key, owner] = c._accounts[owner][-1]
            if owner in recognised:
                pair = owner, speaker
                pos = len(c._accounts[owner]) - 1
                self._recognised.setdefault(pair, []).append(pos)
                if pair not in self._recognised_topics:
                    self._recognised_topics[pair] = Topics()
                self._recognised_topics[pair].add(pos, topics)
        for listener in dict.fromkeys(owners[1:1+len(to)]):
            pair = speaker, listener
            history = self._past_words.setdefault(pair, [])
            by_topic = self._addressed_topics.setdefault(pair, {})
            for topic in topics:
                by_topic.setdefault(topic, []).append(len(history))
            history.append((topics, words))
        return row

    def addressed(self):
        """Find the actual speaker of the displayed line, if addressed to this body."""
        c, observer, body = self._session, self.player(), self.body()
        last = self.resume(observer).last
        if last is None or c.people.owner(body) != observer:
            raise ValueError("no current line for this player")
        for key in reversed(self._lines):
            if self._receipts.get((key, observer)) is not last:
                continue
            line = self._lines[key]
            if (body not in line.to or line.when != c.now or observer == self._speakers[key]
                    or c.people.owner(line.body) != self._speakers[key]
                    or c.atlas.position(body) != line.place or c.atlas.position(line.body) != line.place):
                break
            self._listener(line.body, "hearing")
            return line
        raise ValueError("the original speaker must be here and addressing this player")

    def speech(self, key) -> Speech:
        """Keeper only. Use recall for any witness, even one behind a door."""
        return self._lines[label(key)]

    def unused(self, *keys):
        if any(k in self._lines for k in _distinct(keys)):
            raise ValueError("one of these exchanges is already settled")

    def catch(self, key, body, subject, fragment, *, source, path):
        """The keeper establishes an immediate acoustic path. Preserve only audible words."""
        key, body, subject, fragment, source, path = map(
            label, (key, body, subject, fragment, source, path))
        c, line = self._session, self.speech(key)
        listener = self._listener(body, "hearing")
        here = c.atlas.position(body)
        if (listener in self._heard[key] or c.now != line.when or fragment not in line.words
                or fragment == line.words.strip()
                or c.atlas.place(here).world != c.atlas.place(line.place).world):
            raise ValueError("identify a new, immediate partial hearing in this world")
        self._heard[key].add(listener)
        c._receive(listener, subject, source, fragment)
        self._log("catch", key, body, subject, fragment, source, path)

    def infer(self, observer, subject, conclusion, *, evidence) -> ReadingOfEvents:
        """Cite the listener's own observations. A guess never becomes testimony or truth."""
        observer, subject, conclusion = map(label, (observer, subject, conclusion))
        self._session.people._active(observer)
        citations = []
        for ref in evidence:
            if not isinstance(ref, (tuple, list)) or len(ref) != 2:
                raise ValueError("cite a subject and an account number")
            citations.append((label(ref[0]), ref[1]))
        accounts = tuple(self._account(observer, *ref) for ref in citations)
        if not accounts or len(set(map(id, accounts))) != len(accounts):
            raise ValueError("cite distinct observations from this person's memory")
        item = ReadingOfEvents(self._session.now, subject, conclusion, accounts)
        opinions = self._opinions.setdefault(observer, [])
        self._opinion_topics.setdefault(observer, {}).setdefault(subject, []).append(len(opinions))
        opinions.append(item)
        self._log("infer", observer, subject, conclusion, citations)
        return item

    def ground(self, observer, *subjects, listener=None, limit=None) -> SceneRecall:
        """Default to the topics of this observer's latest actual account.

        A short briefing keeps the same tail of each list as full recall.
        Directed speech and personal opinions have independent histories.
        """
        observer, subjects = label(observer), _distinct(subjects)
        if limit is not None:
            limit = _count(limit)
        index = self._topics.get(observer)
        if not subjects and index:
            subjects = index.latest

        def select(items, postings):
            if not items or not subjects:
                return ()
            return tuple(items[i] for i in recent(postings, subjects, limit))

        accounts = select(self._session._accounts.get(observer, ()), index)
        towards, past = (), ()
        if listener is not None:
            pair = observer, label(listener)
            towards = self._session.social._towards(*pair, limit=limit)
            rows = self._past_words.get(pair, ())
            past = tuple(words for _, words in select(rows, self._addressed_topics.get(pair)))
        guesses = select(self._opinions.get(observer, ()), self._opinion_topics.get(observer))
        return SceneRecall(accounts, guesses, towards, past)

    def pause(self, body, moment, *, location, awaiting="", company=(), last=None):
        """Mark a verified point after settling the whole turn. Location is its public name."""
        body, location, moment = map(label, (body, location, moment))
        awaiting = label(awaiting) if awaiting != "" else ""
        c = self._session
        owner = c.people.owner(body)
        place = c.atlas.position(body)
        world = c.atlas.place(place).world
        cast = []
        for pair in company:
            if not isinstance(pair, (list, tuple)) or len(pair) != 2:
                raise ValueError("give a body and its observed name")
            other, appearance = map(label, pair)
            c.people.owner(other)
            if other == body or c.atlas.position(other) != place:
                raise ValueError("include only others still here")
            cast.append((other, appearance))
        _distinct(other for other, _ in cast)
        line = None
        if last is not None:
            if isinstance(last, str):
                last = (last, len(self._topics.get(owner, {}).get(label(last), ())) - 1)
            if not isinstance(last, (list, tuple)) or len(last) != 2:
                raise ValueError("cite the last exchange as heard")
            last = (label(last[0]), last[1])
            line = self._account(owner, *last)
        stop = Still(c.now, c.reading(world), location, tuple(name for _, name in cast),
                     moment, line, awaiting)
        self._log("pause", body, moment, location, awaiting, cast, last)
        self._stops.append((len(c._journal), owner, stop))
        self._viewpoint = body
        self._company = tuple(cast)
        c.continuity._visit(owner, body, place, stop)
        return stop

    def history(self, player):
        player = label(player)
        return tuple(s for _, who, s in self._stops if who == player)

    def player(self):
        if self._stops:
            end, owner, _ = self._stops[-1]
            # Private classification and tracking leave the scene, time, cast
            # and testimony intact. Actual crossings have progression events.
            if all(event[0] in ("practitioners", "continuity") or
                   event[:2] == ["fight", "plan"] or
                   event[:2] == ["armament", "survey"] or
                   (event[0] == "combat_method" and event[1] in ("calibrate", "adapt", "define")) or
                   (event[0] == "expression" and event[1] in ("bind", "attune", "anchor", "landmark", "measure")) or
                   (event[0] == "integrity" and event[1] in ("remedy", "replenishment")) or
                   (event[0] == "cultivated_fight" and event[1] == "cultivate") or
                   (event[0] == "attrition" and event[1] == "enter") or
                   event[0] == "protection" or
                   (event[0] == "enduring_fight" and event[1] == "endure") or
                   (event[0] == "energy" and event[1] in ("adapt", "method", "stance")) or
                   (event[0] == "engagement" and event[1] == "engage") or
                   (event[0] == "combat" and event[1] in ("open", "position", "terrain", "close")) or
                   (event[0] in ("relationships", "recognition")
                    and event[1] in ("watch", "unwatch", "follow")) or
                   (event[0] in ("groups", "cultivation") and event[1] == "prepare") or
                   (event[0] == "adventure" and event[1] in ("seed", "prepare")) or
                   (event[:2] == ["requests", "frame"]) or
                   (event[:2] == ["turn", "plan"]) or
                   (event[0] in ("simulation", "answer_rule") and event[1] in ("register", "cancel")) or
                   (event[0] == "lineage" and event[1] == "schedule") or
                   (event[0] == "ecology" and event[1] in ("schedule", "connect", "spread")) or
                   (event[0] == "commerce" and event[1] in ("open", "stall")) or
                   (event[0] in ("background", "news", "personality", "encounters", "intentions",
                                 "associations", "collective", "practice", "pursuit",
                                 "excursion", "ventures", "trade", "trading", "statecraft", "politics",
                                 "wildlife", "instinct", "family", "household_goals",
                                 "world_action", "world_goal")
                    and event[1] in ("plan", "protect", "revise", "cancel", "set", "pursue")) or
                   (event[0] == "history" and event[1] in ("align", "record", "generation"))
                   for event in self._session._journal[end:]):
                return owner
        raise ValueError("recover the current stopping point before resuming")

    def body(self):
        """The actual viewpoint body at the current pause, even for a divided mind."""
        self.player()
        return self._viewpoint

    def resume(self, player=None) -> Still:
        owner = self.player()
        if player is not None and owner != label(player):
            raise ValueError("this scene belongs to a different viewpoint")
        return self._stops[-1][2]

    def inspect(self, *, purse=False, topic=None) -> str:
        """Read the present, a familiar subject, or the player's cash. No turn is taken."""
        who, stop = self.player(), self.resume()
        if purse and topic is not None:
            raise ValueError("request one view at a time")
        if purse:
            return f"{stop.clock}  ◇  {self._session.markets.balance(who)} coppers"
        if topic is not None:
            accounts = self.recall(who, topic)
            return "\n".join(f"{a.source} — {a.statement}" for a in accounts) or "No account recalled."
        return stop.render()

    def _replay(self, event):
        match event:
            case ["say", key, body, subject, words, source, to, heard, about]:
                self.say(key, body, subject, words, source=source, to=to, witnesses=heard, about=about)
            case ["catch", key, body, subject, fragment, source, path]:
                self.catch(key, body, subject, fragment, source=source, path=path)
            case ["infer", observer, subject, conclusion, evidence]:
                self.infer(observer, subject, conclusion, evidence=evidence)
            case ["pause", body, moment, location, awaiting, company, last]:
                self.pause(body, moment, location=location, awaiting=awaiting,
                           company=company, last=last)
            case _:
                raise ValueError("unknown scene event")
