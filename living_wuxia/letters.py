"""V.7 and V.11–15. The keeper tracks the paper separately from what people heard."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import TYPE_CHECKING

from .geography import Journey, Number, _labels, label
from .routes import minutes

if TYPE_CHECKING:
    from .chronicle import Chronicle


@dataclass(frozen=True, slots=True)
class Custody:
    when: Fraction         # Campaign reference minute
    local: Fraction        # Local reading at this meeting
    place: str
    carrier: str


@dataclass(frozen=True, slots=True)
class Edition:
    author: str
    subject: str
    statement: str
    source: str            # Printed attribution, possibly false
    previous: str | None
    correction: bool
    issued: Custody


@dataclass(frozen=True, slots=True)
class Delivery:
    when: Fraction
    local: Fraction
    place: str
    carrier: str
    recipients: tuple[str, ...]


class Letters:
    """Each physical copy has its own key and travels with a carrier's primary body.

    The keeper decides who can meet or hear under an explicitly shared roof.
    Otherwise participants must be at the same map location. Only the stated
    attribution, neutral subject and wording go into an observer's accounts.
    """

    def __init__(self, session: Chronicle):
        self._session = session
        self._editions: dict[str, Edition] = {}
        self._custody: dict[str, list[Custody]] = {}
        self._deliveries: dict[str, list[Delivery]] = {}

    def _log(self, *event):
        self._session._journal.append(["letter", *event])

    def edition(self, key: str) -> Edition:
        return self._editions[label(key)]

    def lineage(self, key: str) -> tuple[str, ...]:
        path = []
        key = label(key)
        while key is not None:
            path.append(key)
            key = self.edition(key).previous
        return tuple(reversed(path))

    def custody(self, key: str) -> tuple[Custody, ...]:
        return tuple(self._custody[label(key)])

    def carrier(self, key: str) -> str:
        return self._custody[label(key)][-1].carrier

    def deliveries(self, key: str) -> tuple[Delivery, ...]:
        return tuple(self._deliveries[label(key)])

    def recipients(self, key: str) -> frozenset[str]:
        return frozenset(who for d in self.deliveries(key) for who in d.recipients)

    def _ready(self, carrier):
        p = self._session.people
        return p.experience(carrier).state == "active" and p.mind(carrier).can_direct(carrier)

    def _meeting(self, carrier, place, *, writer=None, successor=None, readers=()):
        """Verify everyone before a single person learns anything."""
        c = self._session
        if not self._ready(carrier):
            raise ValueError("the carrier cannot handle the letter now")
        site = c.atlas.position(carrier) if place is None else label(place)

        def here(body):
            spot = c.atlas.position(body)
            return spot == site if place is None else c.atlas.contains(site, spot)

        if not here(carrier):
            raise ValueError("carrier is elsewhere")
        if successor is not None and (not self._ready(successor) or not here(successor)):
            raise ValueError("new carrier cannot collect the letter here")
        if writer is not None and (c.people.experience(writer).state != "active" or
                                   not any(map(here, c.people.mind(writer).focus))):
            raise ValueError("author cannot write here")
        for who in readers:
            mind = c.people.mind(who)
            if c.people.experience(who).state != "active" or not any(
                    mind.can_sense(part.body) and here(part.body) for part in mind.bodies):
                raise ValueError("recipient cannot receive the account here")
        return site, c.reading(c.atlas.place(site).world)

    def write(self, key: str, author: str, subject: str, statement: str, *,
              source: str, carrier: str | None = None, previous: str | None = None,
              correction: bool = False, place: str | None = None) -> Edition:
        """Issue an original, divergent copy or claimed correction. Leave facts intact."""
        key, author, subject, statement, source = map(label, (key, author, subject, statement, source))
        if key in self._editions:
            raise ValueError("edition already exists")
        if type(correction) is not bool:
            raise TypeError("correction must be boolean")
        if correction and previous is None:
            raise ValueError("identify the edition being corrected")
        c = self._session
        if previous is not None:
            previous = label(previous)
            parent = self.edition(previous)
            if parent.subject != subject:
                raise ValueError("a copy must concern the same subject")
            # A sealed packet can be carried without ever learning its contents.
            if author != parent.author and not any(
                    a.source == parent.source and a.statement == parent.statement
                    for a in c.known(author, subject)):
                raise ValueError("the writer has not learned this account")
        carrier = author if carrier is None else label(carrier)
        site, local = self._meeting(carrier, place, writer=author)
        issued = Custody(c.now, local, site, carrier)
        entry = Edition(author, subject, statement, source, previous, correction, issued)
        self._editions[key] = entry
        self._custody[key] = [issued]
        self._deliveries[key] = []
        self._log("write", key, author, subject, statement, source, carrier, previous,
                  correction, place)
        return entry

    def hand_over(self, key: str, carrier: str, *, place: str | None = None) -> Custody:
        """Transfer the paper at a meeting. Nobody reads it by default."""
        key, carrier = label(key), label(carrier)
        old = self.carrier(key)
        if old == carrier:
            raise ValueError("already carrying this edition")
        site, local = self._meeting(old, place, successor=carrier)
        entry = Custody(self._session.now, local, site, carrier)
        self._custody[key].append(entry)
        self._log("handover", key, carrier, place)
        return entry

    def preview(self, key: str, destination: str, *, deadline: Number | None = None,
                modes=("walk",), tags=(), speeds=None, limits=None, allowed_routes=None,
                load=1) -> Journey | None:
        """GM route on the live map. Deadline is an inclusive absolute local minute."""
        who = self.carrier(key)
        atlas = self._session.atlas
        start, destination = atlas.position(who), label(destination)
        end = None if deadline is None else minutes(deadline)
        if atlas.place(start).world != atlas.place(destination).world or not self._ready(who):
            return None
        trip = atlas.plan(start, destination, actor=who, modes=modes, tags=tags,
                          speeds=speeds, limits=limits, allowed_routes=allowed_routes, load=load)
        if trip is not None and (end is None or trip.arrival <= end):
            return trip
        return None

    def deliver(self, key: str, recipients, *, place: str | None = None) -> Delivery:
        """Record readers or hearers. Use hand_over separately if the paper stays."""
        key = label(key)
        edition = self.edition(key)
        names = _labels(recipients)
        if not names or len(names) != len(set(names)):
            raise ValueError("list one or more distinct recipients")
        who = self.carrier(key)
        site, local = self._meeting(who, place, readers=names)
        c = self._session
        entry = Delivery(c.now, local, site, who, names)
        for name in names:
            c._receive(name, edition.subject, edition.source, edition.statement)
        self._deliveries[key].append(entry)
        self._log("deliver", key, names, place)
        return entry

    def _replay(self, event):
        match event:
            case ["write", key, author, subject, text, source, who, previous, correction, place]:
                self.write(key, author, subject, text, source=source, carrier=who,
                           previous=previous, correction=correction, place=place)
            case ["handover", key, who, place]:
                self.hand_over(key, who, place=place)
            case ["deliver", key, names, place]:
                self.deliver(key, names, place=place)
            case _:
                raise ValueError("unknown letter event")
