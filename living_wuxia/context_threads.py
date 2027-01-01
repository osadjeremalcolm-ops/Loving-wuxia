"""XVI.4, 6, 14. A reminder refers to what the player heard or saw at a real stop."""

from dataclasses import dataclass, replace
from fractions import Fraction

from .geography import label
from .harvest import _count, _exact
from .routes import minutes


@dataclass(frozen=True, slots=True)
class Thread:
    """Private to its observer. Its citation survives newer reports and dismissal."""

    key: str
    owner: str
    when: Fraction
    world: str
    site: str
    location: str
    subject: str | None
    index: int | None
    speaker: str | None
    excerpt: str
    due: Fraction | None
    notified: Fraction | None = None
    closed: Fraction | None = None


def _address(c):
    # A recording of a voice or a keeper-only identity cannot select a listener.
    try:
        line = c.scenes.addressed()
    except ValueError:
        return None
    if (line.body, line.source) in c.scenes._company:
        return line.body
    return None


class Threads:
    def __init__(self, session):
        self._session = session
        self._threads = {}
        self._open = {}
        self._timers = {}

    def _log(self, *event):
        self._session._journal.append(["continuity", *event])

    def remember(self, key, *, subject=None, index=None, after=None):
        """Bookmark the displayed exchange, scene or a numbered personal receipt.

        An optional reminder follows the clock here, even after crossing worlds.
        A quote can be followed up only with its original identified interlocutor.
        """
        c, key = self._session, label(key)
        owner, body = c.scenes.player(), c.scenes.body()
        still = c.scenes.resume(owner)
        if (owner, key) in self._threads:
            raise ValueError("choose a fresh name for this thread")
        if index is not None:
            _count(index, zero=True)
            if subject is None:
                raise ValueError("select a subject for a numbered account")
        site = c.atlas.position(body)
        world = c.atlas.place(site).world
        due = None if after is None else c.reading(world) + minutes(after, positive=True)
        account = still.last
        if subject is not None:
            subject = label(subject)
            if index is None:
                index = len(c.scenes._topics.get(owner, {}).get(subject, ())) - 1
                if index < 0:
                    raise ValueError("the observer never received that account")
            account = c.scenes._account(owner, subject, index)
        elif account is not None:
            subject = account.subject
            positions = c.scenes._topics[owner][subject]
            index = next(i for i in reversed(range(len(positions)))
                         if c._accounts[owner][positions[i]] is account)
        excerpt, speaker = still.moment, None
        if account is not None:
            excerpt = f"{account.source} — {account.statement}"
            if account is still.last and (address := _address(c)):
                speaker = c.people.owner(address)
        row = Thread(key, owner, c.now, world, site, still.location, subject,
                     index, speaker, excerpt, due)
        self._threads[owner, key] = row
        self._open.setdefault(owner, {})[key] = row
        if due is not None:
            self._timers.setdefault(owner, {})[key] = row
        # Replay derives every displayed word, date and party from the same evidence.
        self._log("remember", owner, key, subject, index, None if after is None else str(after))
        return row

    def threads(self, *, include_closed=False):
        owner = self._session.scenes.player()
        if include_closed:
            return tuple(t for t in self._threads.values() if t.owner == owner)
        return tuple(self._open.get(owner, {}).values())

    def _thread(self, key):
        row = self._open.get(self._session.scenes.player(), {}).get(label(key))
        if not row:
            raise ValueError("select one of your own open threads")
        return row

    def dismiss(self, key):
        """Retire a personal reminder. Other people and obligations are untouched."""
        row = self._thread(key)
        del self._open[row.owner][row.key]
        self._timers.get(row.owner, {}).pop(row.key, None)
        retired = replace(row, closed=self._session.now)
        self._threads[row.owner, row.key] = retired
        self._log("dismiss", row.owner, row.key)
        return retired

    def _delay(self, person):
        """Reference minutes until this actor's next reminder, projected anew."""
        timers = self._timers.get(person)
        if not timers:
            return None
        c = self._session
        rates = c._rates()
        return min(max(Fraction(), r.due - c.reading(r.world)) / rates[r.world]
                   for r in timers.values())

    def _ring(self):
        c = self._session
        person = c.intervals._active().person
        timers = self._timers.get(person, {})
        due = [r for r in timers.values() if r.due <= c.reading(r.world)]
        if not due or c.intervals.due():
            raise ValueError("settle other due work before showing a reminder")
        for r in due:
            del timers[r.key]
            updated = replace(r, notified=c.now)
            self._open[person][r.key] = self._threads[person, r.key] = updated
        self._log("ring", person, [r.key for r in due])
        return tuple(f"Reminder · {r.key} · {r.excerpt}" for r in due)

    def revisit(self, key, words):
        """Speak again on an earlier subject in a fresh face-to-face exchange."""
        from .directions import Clause
        from .turns import Say, Step

        c, row = self._session, self._thread(key)
        label(words)
        if c.turns.current() or c.intervals.current() or c.intervals.due() or c.requests.pending():
            raise ValueError("resolve the pending work before reopening this conversation")
        other = _address(c)
        if not other or not row.speaker or c.people.owner(other) != row.speaker:
            raise ValueError("meet the original speaker in an addressed exchange first")
        body = c.scenes.body()
        c.harvest._present(other, c.atlas.position(body))
        step = Step(Clause("quote", words, listener=other), Say(row.subject, "You"))
        turn = f"follow-up/{len(c._journal)}"
        c.scenes.unused(f"turn/{turn}/1")
        c.turns.plan(turn, body, words, (step,), limits="Only this line to the person addressed.")
        return c.turns.play(turn)

    def _replay(self, event):
        match event:
            case ["remember", owner, key, subject, index, after]:
                self.remember(key, subject=subject, index=index, after=_exact(after))
            case ["dismiss", owner, key]:
                self.dismiss(key)
            case ["ring", owner, list()]:
                self._ring()
            case _:
                raise ValueError("unknown continuity event")
        if self._session._journal[-1][1:] != event:
            raise ValueError("the thread and its observer's history disagree")
