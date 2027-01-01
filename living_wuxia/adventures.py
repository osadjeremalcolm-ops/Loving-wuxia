"""XV.1–6. Changes at a site, private opportunities and their consequences."""

from dataclasses import asdict, dataclass
from fractions import Fraction
import json

from .endurance import Injury
from .geography import _fields, label
from .harvest import _count, _exact
from .leads import Opportunity
from .routes import minutes
from .surveys import Site
from .traces import SignOfPassage


_TERMINAL = ("filled", "expired", "closed")
_RESULTS = ("success", "partial", "failure")


@dataclass(frozen=True, slots=True)
class Trigger:
    """A fact in the world, independent of who has heard of it."""

    kind: str
    key: str

    def __post_init__(self):
        _fields(self, required=("kind", "key"))
        if self.kind not in (*_TERMINAL, *_RESULTS, "road closed", "trace gone",
                              "sold out", "inheritance spent", "breakthrough"):
            raise ValueError("choose an observable cause for the opening")

    def validate(self, c):
        if self.kind in _TERMINAL + _RESULTS:
            c.adventures.offer(self.key)
        elif self.kind == "road closed":
            c.atlas.route(self.key)
        elif self.kind == "trace gone":
            c.traces.get(self.key)
        elif self.kind == "sold out":
            c.harvest.lot(self.key)
        elif self.kind == "inheritance spent":
            c.legacies.get(self.key)
        elif not c.training.get(self.key).target:
            raise ValueError("a breakthrough needs a course with a target realm")

    def applies(self, c):
        k = self.key
        if self.kind in _TERMINAL:
            return c.adventures.state(k) == self.kind
        if self.kind in _RESULTS:
            return any(r.result == self.kind for r in c.adventures.results(k))
        if self.kind == "road closed":
            return c.atlas.conditions(k).closed
        if self.kind == "trace gone":
            return not c.traces.intact(k)
        if self.kind == "sold out":
            return c.harvest.lot(k).quantity == 0
        if self.kind == "inheritance spent":
            return c.legacies.remaining(k) == 0
        owner = c.training.get(k).person
        return any(r.attempt.course == k and r.outcome == "success"
                   for r in c.progression.results(owner))


@dataclass(frozen=True, slots=True)
class Seed:
    offer: Opportunity
    at: Fraction
    duration: Fraction
    places: int | None
    previous: str | None
    trigger: Trigger | None
    notice: SignOfPassage | None
    watch: str | None


@dataclass(frozen=True, slots=True)
class Method:
    """A keeper's ruling about one approach. An unresolved encounter can stay open."""

    minutes: int
    result: str
    outcome: str
    signs: tuple[str, ...] = ()
    needs: tuple[str, ...] = ()
    pool: str = ""
    cost: int = 0
    injury: Injury | None = None
    site: Site | None = None
    requires_site: Site | None = None
    fund: str = ""
    reward: int = 0
    legacy: str = ""
    part: str = ""

    def __post_init__(self):
        _fields(self, required=("result", "outcome"), names=("signs", "needs"))
        for name in ("pool", "fund", "legacy", "part"):
            if getattr(self, name) != "":
                object.__setattr__(self, name, label(getattr(self, name)))
        _count(self.minutes)
        _count(self.cost, zero=True)
        _count(self.reward, zero=True)
        if self.result not in _RESULTS:
            raise ValueError("describe success, partial progress or failure")
        if bool(self.cost) != bool(self.pool) or bool(self.fund) != bool(self.reward):
            raise ValueError("specify the reserve and cost, or the fund and payment, together")
        if bool(self.legacy) != bool(self.part):
            raise ValueError("grant access to one part of a named inheritance")
        if self.injury is not None and type(self.injury) is not Injury:
            raise TypeError("describe an injury")
        if any(s is not None and type(s) is not Site for s in (self.site, self.requires_site)):
            raise TypeError("describe a change to this site")


@dataclass(frozen=True, slots=True)
class Result:
    when: Fraction
    person: str
    body: str
    method: str
    result: str
    outcome: str
    event: str


class Adventures:
    """Only real openings enter the leads book. Every seed can open at most once."""

    def __init__(self, session):
        self._session = session
        self._waiting = {}
        self._methods = {}
        self._visits = set()
        self._results = {}

    def offer(self, key):
        key = label(key)
        if key in self._waiting:
            return self._waiting[key].offer
        return self._session.leads.get(key).offer

    def state(self, key):
        return "latent" if label(key) in self._waiting else self._session.leads.state(key)

    def seed(self, key, offer, *, duration, at=None, places=None, trigger=None,
             previous=None, notice=None, watch=None):
        """Register a possibility. A watch is a specific local interruption for the player."""
        c, key = self._session, label(key)
        if type(offer) is not Opportunity or key in self._waiting or key in c.leads._offers:
            raise ValueError("supply a fresh opportunity")
        world = c.atlas.place(offer.place).world
        if offer.agreement:
            c.social.proposal(offer.agreement)
        if trigger is not None:
            if type(trigger) is not Trigger:
                raise TypeError("choose a specific trigger")
            trigger.validate(c)
            if trigger.kind in _TERMINAL + _RESULTS:
                if previous is not None and previous != trigger.key:
                    raise ValueError("preserve the predecessor that prompted this opening")
                previous = trigger.key
        if previous is not None:
            previous = label(previous)
            self.offer(previous)
        if places is not None:
            _count(places)
        if notice is not None:
            if type(notice) is not SignOfPassage or f"notice/{key}" in c.traces._marks:
                raise ValueError("give this opening a fresh sign")
        if watch is not None:
            watch = label(watch)
            c.people.owner(watch)
            if not notice or notice.requires or notice.hidden_by:
                raise ValueError("a hidden sign needs an actual search")
        at = c.reading(world) if at is None else minutes(at)
        row = Seed(offer, at, minutes(duration, positive=True), places, previous,
                   trigger, notice, watch)
        self._waiting[key] = row
        c._journal.append(["adventure", "seed", key, asdict(row)])
        return row

    def _ready(self, row):
        c = self._session
        world = c.atlas.place(row.offer.place).world
        return (c.interiors.active(world) and c.reading(world) >= row.at and
                (row.previous is None or row.previous not in self._waiting) and
                (row.trigger is None or row.trigger.applies(c)))

    def _delay(self, cap):
        """Respect local opening dates and expiring causes across unequal clock rates."""
        if not self._waiting:
            return cap
        c = self._session
        rates = c._rates()

        def limit(world, at):
            if at is None or at <= c.reading(world):
                return cap
            return min(cap, (at - c.reading(world)) / rates[world])

        for row in self._waiting.values():
            cap = limit(c.atlas.place(row.offer.place).world, row.at)
            t = row.trigger
            if t and t.kind == "expired" and t.key not in self._waiting:
                p = c.leads.get(t.key)
                cap = limit(c.atlas.place(p.offer.place).world, p.closes)
            if t and t.kind == "trace gone":
                mark = c.traces.get(t.key)
                cap = limit(mark.world, mark.expires)
        return cap

    def _visible(self, row):
        c, body = self._session, row.watch
        span = c.intervals.current()
        if not body or not span or span.body != body:
            return False
        try:
            c.harvest._present(body, row.offer.place)
            return (row.notice.sense in c.people.body(body).senses and
                    c.people.mind(span.person).can_sense(body))
        except (ValueError, KeyError):
            return False

    def refresh(self):
        """At this boundary materialise eligible openings, never an unseen rumour."""
        c = self._session
        ready = [key for key, row in self._waiting.items() if self._ready(row)]
        if not ready:
            return ()
        watches = {k for k in ready if self._visible(self._waiting[k])}
        if any(f"notice/{k}" in c.intervals._turnings for k in watches):
            raise ValueError("a player decision already uses this notice key")
        start = len(c._journal)
        for key in ready:
            row = self._waiting.pop(key)
            place = row.offer.place
            world = c.atlas.place(place).world
            now = c.reading(world)
            c.leads.offer(key, row.offer, places=row.places, previous=row.previous,
                          closes=now + row.duration)
            sign = f"notice/{key}"
            if row.notice:
                c.traces.leave(sign, place, row.notice, life=row.duration)
            if key in watches:
                from .intervals import Turning
                c.traces.search(row.watch, row.offer.subject, method="In plain view",
                                senses=(row.notice.sense,), examined=(sign,))
                c.intervals.schedule(sign, Turning(world, now, row.notice.source, row.notice.detail))
        c._journal[start:] = [["adventure", "open", c._journal[start:]]]
        return tuple(ready)

    def prepare(self, key, name, method):
        """At this version of the site, establish what one method would accomplish."""
        c, key, name = self._session, label(key), label(name)
        place = self.offer(key).place
        if type(method) is not Method or (key, name) in self._methods:
            raise ValueError("give this opportunity a new method")
        if method.legacy:
            c.legacies._part(method.legacy, method.part)
        if method.fund in c.people._people:
            raise ValueError("use a designated prize fund, never a person's purse")
        for sign in method.signs:
            if sign in c.traces._marks and c.traces.get(sign).site != place:
                raise ValueError("use evidence from this site")
        version = len(c.surveys._sites.get(place, ()))
        self._methods[key, name] = (method, c.now, version)
        c._journal.append(["adventure", "prepare", key, name, asdict(method), version])
        return method

    def method(self, key, name):
        return self._methods[label(key), label(name)][0]

    def results(self, key, person=None):
        self.offer(key)
        return tuple(row for row in self._results.get(key, ())
                     if person is None or row.person == person)

    def _finish(self, key, name, body, event):
        c, m = self._session, self.method(key, name)
        person = c.people.owner(body)
        place = self.offer(key).place
        if m.site:
            c.surveys.describe(place, m.site, reason=m.outcome)
        if m.injury:
            c.endurance.injure(body, event, m.injury, evidence=m.outcome)
        if m.reward:
            c.markets.pay(m.fund, person, m.reward, m.outcome)
        if m.legacy:
            c.legacies.access(m.legacy, person, m.part, granted=True, reason=m.outcome)
        row = Result(c.now, person, body, name, m.result, m.outcome, event)
        self._results.setdefault(key, []).append(row)
        c.tell(person, f"result/{key}", name, m.outcome)
        return row

    def _replay(self, event):
        c = self._session
        start = len(c._journal)
        match event:
            case ["seed", key, dict() as fields]:
                data = dict(fields)
                data["offer"] = Opportunity(**data["offer"])
                for k in ("at", "duration"):
                    data[k] = _exact(data[k])
                for k, cls in (("trigger", Trigger), ("notice", SignOfPassage)):
                    if data[k] is not None:
                        data[k] = cls(**data[k])
                self.seed(key, **data)
            case ["open", list()]:
                self.refresh()
            case ["prepare", key, name, dict() as fields, _]:
                data = dict(fields)
                for k, cls in (("injury", Injury), ("site", Site), ("requires_site", Site)):
                    if data[k] is not None:
                        data[k] = cls(**data[k])
                self.prepare(key, name, Method(**data))
            case _:
                raise ValueError("unknown adventure event")
        if (len(c._journal) != start + 1 or
                json.loads(json.dumps(c._journal[-1][1:], default=str)) != event):
            raise ValueError("the opening or its evidence has changed")
