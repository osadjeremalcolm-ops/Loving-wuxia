"""Scale IX. Local dates, lived intervals, witnesses and decisions during a skip.

A campaign can date an existing fact without disclosing it. Only the account
actually perceived or remembered enters a person's knowledge. Readings since
registration come from the clock changes, even when a parent changed rate.
"""

from dataclasses import dataclass
from fractions import Fraction

from .channels import _number
from .epoch_scale import GenerationWindow
from .era_scale import AGES, ANCHORS, YEAR, era_candidates, reed_date, reed_minutes
from .geography import label
from .intervals import Boundary, Turning
from .lifetime_scale import life_report
from .routes import minutes
from .training import _distinct


@dataclass(frozen=True, slots=True)
class Milestone:
    subject: str
    world: str
    local: Fraction
    place: str | None
    source: str
    anchor: str | None
    recorded: Fraction


@dataclass(frozen=True, slots=True)
class LivedSpan:
    """An evidenced stretch before age registration, in standard years.

    Outside is elapsed time on the event's clock. Lived is the time
    experienced by this body. Neither uses the world's rate today.
    """

    outside: Fraction
    lived: Fraction
    evidence: str

    def __post_init__(self):
        object.__setattr__(self, "outside", minutes(self.outside, positive=True))
        object.__setattr__(self, "lived", minutes(self.lived))
        object.__setattr__(self, "evidence", label(self.evidence))


@dataclass(frozen=True, slots=True)
class WitnessMemory:
    when: Fraction
    person: str
    body: str
    subject: str
    age: Fraction
    spans: tuple[LivedSpan, ...]
    sense: str
    evidence: str
    words: str


@dataclass(frozen=True, slots=True)
class TimeReview:
    boundary: Boundary
    reassess: tuple[str, ...]


class History:
    def __init__(self, session):
        self._session = session
        self._segments = {}
        self._origins = {}
        self._events = {}
        self._generations = {}
        self._memories = {}

    def _log(self, *event):
        self._session._journal.append(["history", *event])

    def _start(self, world, parent, speed):
        self._clock(world, speed if parent is None else speed * self._segments[parent][-1][2])

    def _clock(self, world, rate):
        """Derived from the existing world/rate events. No extra save entries."""
        c = self._session
        track = self._segments.setdefault(world, [])
        if not track or rate != track[-1][2]:
            if track and track[-1][0] == c.now:
                track.pop()
            track.append((c.now, c.reading(world), rate))

    def reading_at(self, world, when):
        """Recover an actual past reading in constant space per rate change."""
        when = minutes(when)
        if when > self._session.now:
            raise ValueError("future rates are uncertain")
        for start, local, rate in reversed(self._segments[label(world)]):
            if start <= when:
                return local + (when - start) * rate
        raise ValueError("the clock was not registered at this instant")

    def elapsed(self, world, since):
        """Actual elapsed local years since a reference minute."""
        world = label(world)
        return (self._session.reading(world) - self.reading_at(world, since)) / YEAR

    def reed_sky(self, world, *, opening=0):
        """Align a charted Reed Sky. Opening is the local reading at the start of 51 OF."""
        world, opening = label(world), minutes(opening)
        c = self._session
        if world in self._origins or c.cosmos.get(world).profile.name != "Reed Sky":
            raise ValueError("select an unaligned Reed Sky clock")
        if opening - c.reading(world) > AGES["Reed Sky"] * YEAR:
            raise ValueError("the present precedes the formation of the Reed Sky")
        if any(row.world == world and row.local < opening - AGES["Reed Sky"] * YEAR
               for row in self._events.values()):
            raise ValueError("this alignment would predate an existing event")
        self._origins[world] = opening
        self._log("align", world, opening)
        return self.date(world)

    def date(self, world, *, subject=None):
        world = label(world)
        local = self._session.reading(world)
        if subject is not None:
            row = self.get(subject)
            if row.world != world:
                raise ValueError("the date belongs to a different world")
            local = row.local
        return reed_date(local - self._origins[world])

    def world_age(self, world):
        world = label(world)
        return AGES["Reed Sky"] + (self._session.reading(world) - self._origins[world]) / YEAR

    def eras(self, subject):
        row = self.get(subject)
        return era_candidates((self._origins[row.world] - row.local) / YEAR)

    def get(self, subject):
        return self._events[label(subject)]

    def years_since(self, subject):
        row = self.get(subject)
        return (self._session.reading(row.world) - row.local) / YEAR

    def record(self, subject, world, *, source, place=None, anchor=None, ago=None, date=None):
        """Date an established fact. Unspecified time means here and now.

        'ago' is in local years before the current reading. Named anchors
        are relative to 51 OF even if introduced much later in a campaign.
        """
        c = self._session
        subject, world, source = map(label, (subject, world, source))
        c.fact(subject)
        if subject in self._events or sum(x is not None for x in (anchor, ago, date)) > 1:
            raise ValueError("choose one date for an undated fact")
        if place is not None:
            place = label(place)
            if c.atlas.place(place).world != world:
                raise ValueError("the site needs the event's clock")
        now = c.reading(world)
        if anchor is not None:
            anchor = label(anchor)
            local = self._origins[world] - ANCHORS[anchor] * YEAR
        elif date is not None:
            local = self._origins[world] + reed_minutes(date)
        else:
            local = now - (0 if ago is None else minutes(ago) * YEAR)
        if local > now:
            raise ValueError("schedule a future question instead")
        if world in self._origins and local < self._origins[world] - AGES["Reed Sky"] * YEAR:
            raise ValueError("this event predates the world")
        row = Milestone(subject, world, local, place, source, anchor, c.now)
        self._events[subject] = row
        self._log("record", subject, world, source, place, anchor,
                  None if ago is None else minutes(ago),
                  None if date is None else reed_minutes(date))
        return row

    def timeline(self, world):
        world = label(world)
        self._session.reading(world)
        return tuple(sorted((e for e in self._events.values() if e.world == world),
                            key=lambda e: e.local))

    def witness_age(self, subject, body, *, spans=()):
        """Age at the event, or None if this body had yet to be born.

        Pre-registration spans end at the age register, never at an arbitrary
        later interview. In play, record perception when the event happens.
        """
        row, c = self.get(subject), self._session
        age = c.longevity.exposure(body)
        spans = tuple(spans)
        if not all(isinstance(span, LivedSpan) for span in spans):
            raise TypeError("supply evidenced stretches of lived time")
        if row.local == c.reading(row.world) and not spans:
            return age.age * age.year_minutes / YEAR
        registered = self.reading_at(row.world, age.registered)
        gap = (registered - row.local) / YEAR
        if gap < 0:
            raise ValueError("consult accounts recorded at the time of this campaign event")
        if sum(span.outside for span in spans) != gap:
            raise ValueError("account for the entire time up to registration")
        years = (age.age * age.year_minutes - age.elapsed) / YEAR
        at_event = years - sum(span.lived for span in spans)
        return at_event if at_event >= 0 else None

    def witness(self, subject, body, words, *, evidence, spans=(), sense="sight"):
        """Register the keeper's confirmed perception, distinct from the private fact."""
        c, spans = self._session, tuple(spans)
        subject, body, words, evidence, sense = map(label, (subject, body, words, evidence, sense))
        row = self.get(subject)
        person = c.people.owner(body)
        life = c.people._active(person)
        if life.began is not None and row.local < self.reading_at(row.world, life.began):
            raise ValueError("inherited memories are separate from first-hand testimony")
        age = self.witness_age(subject, body, spans=spans)
        if age is None:
            raise ValueError("this event predates the witness's body")
        if row.local == c.reading(row.world):
            site = c.atlas.position(body)
            if c.atlas.place(site).world != row.world or row.place not in (None, site):
                raise ValueError("the witness is elsewhere")
            c.scenes._listener(body, sense)
        elif not spans:
            raise ValueError("historical testimony needs an evidenced life history")
        item = WitnessMemory(c.now, person, body, subject, age, spans, sense, evidence, words)
        self._memories.setdefault((subject, person), []).append(item)
        c._receive(person, subject, "Personal recollection", words)
        self._log("witness", subject, body, words, evidence, sense,
                  [(s.outside, s.lived, s.evidence) for s in spans])
        return item

    def memories(self, subject, person):
        return tuple(self._memories.get((label(subject), label(person)), ()))

    def generation(self, key):
        return self._generations[label(key)]

    def document(self, key, window):
        """Preserve a local cohort comparison for future character creation."""
        key = label(key)
        if key in self._generations or not isinstance(window, GenerationWindow):
            raise ValueError("give each generation a fresh key and a dated window")
        self._session.atlas.place(window.place)
        self._generations[key] = window
        self._log("generation", key, window.place, window.start, window.end, window.cause,
                  window.generation, window.threshold, window.factor)
        return window

    def generations(self, site, *, at=None):
        """Keep coincident influences distinct. The keeper chooses the relevant one."""
        c, site = self._session, label(site)
        world = c.atlas.place(site).world
        now = c.reading(world)
        at = now if at is None else minutes(at)
        if not c.cosmos.supported(world):
            raise ValueError("choose an observed cohort on a supported clock")
        areas = c.atlas.areas_at(site, at)
        return tuple(k for k, row in self._generations.items()
                     if row.start <= at < row.end and row.place in areas)

    def anniversary(self, key, subject, *, years, question, repeat=False):
        """Ask at the next strictly future multiple of the local interval."""
        row, c = self.get(subject), self._session
        if type(repeat) is not bool:
            raise TypeError("choose whether to repeat this question")
        period = minutes(years, positive=True) * YEAR
        n = (c.reading(row.world) - row.local) // period + 1
        turn = Turning(row.world, row.local + n * period, row.subject, question,
                       period=period if repeat else None)
        c.intervals.schedule(key, turn)
        return turn

    def begin_years(self, key, body, years, *, activity, limits, interrupt_for):
        """Delegate exactly this many years where the acting body is now."""
        c = self._session
        body = label(body)
        world = c.atlas.place(c.atlas.position(body)).world
        until = c.reading(world) + minutes(years, positive=True) * YEAR
        return c.intervals.begin(key, body, until, activity=activity, limits=limits,
                                 interrupt_for=interrupt_for)

    def review(self, *, watch=(), proceed=False):
        """Preview or step to the first interruption or selected life assessment.

        Only explicitly watched forecasts can shorten the span. A forecast
        asks for a fresh ruling. It never kills someone or awards cultivation.
        """
        if type(proceed) is not bool:
            raise TypeError("choose whether to advance the authorised activity")
        c = self._session
        boundary = c.intervals.preview()
        waits = {}
        for body in _distinct(watch):
            remaining = life_report(c, body).reference_remaining
            if remaining is not None and remaining * YEAR <= boundary.duration:
                waits[body] = remaining * YEAR
        if waits:
            first = min(waits.values())
            world = c.intervals.current().world
            cap = c.reading(world) + first * c._rates()[world]
            boundary = c.intervals.preview(until=cap)
        due = tuple(k for k, v in waits.items() if v == boundary.duration)
        if proceed and boundary.duration:
            boundary = c.intervals.step(until=boundary.local)
        return TimeReview(boundary, due)

    def _replay(self, event):
        match event:
            case ["generation", key, place, start, end, cause, name, threshold, factor]:
                self.document(key, GenerationWindow(place, _number(start), _number(end), cause,
                                                    name, threshold, _number(factor)))
            case ["align", world, opening]:
                self.reed_sky(world, opening=_number(opening))
            case ["record", subject, world, source, place, anchor, ago, date]:
                self.record(subject, world, source=source, place=place, anchor=anchor,
                            ago=None if ago is None else _number(ago),
                            date=None if date is None else reed_date(_number(date)))
            case ["witness", subject, body, words, evidence, sense, list() as rows]:
                spans = tuple(LivedSpan(_number(a), _number(b), note) for a, b, note in rows)
                self.witness(subject, body, words, evidence=evidence, sense=sense, spans=spans)
            case _:
                raise ValueError("unknown history event")
