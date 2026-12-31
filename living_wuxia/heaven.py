"""X.1–2. Local jurisdiction, changes of holder and the fate of actual petitions."""

from dataclasses import asdict, dataclass
from fractions import Fraction

from .geography import _labels, label
from .identity import _Record


@dataclass(frozen=True, slots=True)
class Office(_Record):
    """Name the covered atlas areas and optionally a physical seal held as a Gift."""

    title: str
    places: tuple[str, ...]
    powers: tuple[str, ...]
    duties: str
    source: str
    limit: str
    seal: str = ""


@dataclass(frozen=True, slots=True)
class Appointment:
    when: Fraction
    holder: str | None
    reason: str
    support: str


@dataclass(frozen=True, slots=True)
class Petition:
    when: Fraction
    place: str
    petitioner: str
    request: str
    offering: str
    office: str | None
    person: str | None


@dataclass(frozen=True, slots=True)
class Hearing:
    when: Fraction
    recipient: str
    body: str
    via: str
    sense: str
    heard: str


@dataclass(frozen=True, slots=True)
class Sign:
    """The keeper's finding. The actual causes can differ from every public account."""

    when: Fraction
    local: Fraction
    place: str
    event: str
    causes: tuple[str, ...]
    effects: tuple[str, ...]
    petition: str | None
    office: str | None
    power: str | None
    holder: str | None


class Heaven:
    """A seat grants particular authority. Its holder keeps a separate life and skills."""

    def __init__(self, session):
        self._session = session
        self._offices: dict[str, Office] = {}
        self._history: dict[str, list[Appointment]] = {}
        self._petitions: dict[str, Petition] = {}
        self._hearings: dict[str, Hearing] = {}
        self._signs: dict[str, Sign] = {}

    def _log(self, *event):
        self._session._journal.append(["heaven", *event])

    def office(self, key: str) -> Office:
        return self._offices[label(key)]

    def history(self, key: str) -> tuple[Appointment, ...]:
        return tuple(self._history[label(key)])

    def holder(self, key: str) -> str | None:
        return self._history[label(key)][-1].holder

    def _world(self, place):
        c = self._session
        world = c.atlas.place(place).world
        if not c.interiors.active(world):
            raise ValueError("the site has been lost")
        return world

    def _appointment(self, office, holder, reason, support):
        c = self._session
        if holder is not None:
            holder = label(holder)
            if c.people.experience(holder).state == "ended":
                raise ValueError("establish a continuing person before appointment")
            if office.seal and c.gifts.owner(office.seal) != holder:
                raise ValueError("the holder must have the actual seal")
        return Appointment(c.now, holder, label(reason), label(support))

    def install(self, key: str, office: Office, *, holder: str | None, reason: str) -> Appointment:
        key = label(key)
        if key in self._offices or not isinstance(office, Office):
            raise ValueError("use a fresh key and an Office")
        if not office.places or not office.powers:
            raise ValueError("name at least one area and power")
        for place in office.places:
            self._world(place)
        if office.seal:
            self._session.gifts.get(office.seal)
        entry = self._appointment(office, holder, reason, office.source)
        self._offices[key], self._history[key] = office, [entry]
        self._log("install", key, asdict(office), entry.holder, entry.reason)
        return entry

    def transfer(self, key: str, holder: str | None, *, reason: str, support: str) -> Appointment:
        """Support records what sustains the outgoing holder or what becomes of them."""
        key = label(key)
        entry = self._appointment(self.office(key), holder, reason, support)
        if self.holder(key) == entry.holder:
            raise ValueError("the office already has this holder")
        self._history[key].append(entry)
        self._log("transfer", key, entry.holder, entry.reason, entry.support)
        return entry

    def _covers(self, key, place):
        c = self._session
        return any(c.atlas.contains(area, place) for area in self.office(key).places)

    def _present(self, key, place):
        """Return an effective holder here, allowing gaps in the succession."""
        c, who = self._session, self.holder(key)
        if who is None or not self._covers(key, place) or c.people.experience(who).state != "active":
            return None
        seal = self.office(key).seal
        if seal:
            try:
                if c.gifts.owner(seal) != who:
                    return None
            except KeyError:  # The vessel bearing the seal may have been destroyed.
                return None
            gift = c.gifts.get(seal)
            body = c.gifts.holder(seal)
            if (gift.dormant or not c.people.mind(who).attachment(body).connected
                    or not set(gift.traits).issubset(c.people.body(body).traits)):
                return None
        return who

    def powers(self, person: str, place: str) -> frozenset[str]:
        """Authority only. The keeper still judges knowledge and competent use."""
        person, place = label(person), label(place)
        self._session.people.person(person)
        self._world(place)
        return frozenset(power for key, office in self._offices.items()
                         if self._present(key, place) == person for power in office.powers)

    def petition(self, key: str) -> Petition:
        return self._petitions[label(key)]

    def hearing(self, key: str) -> Hearing | None:
        self.petition(key)
        return self._hearings.get(label(key))

    def offer(self, key: str, body: str, request: str, *, offering: str, office=None,
              person=None) -> Petition:
        """A petition can be left outside the jurisdiction or at a vacant seat."""
        key, body, request, offering = map(label, (key, body, request, offering))
        if key in self._petitions or (office is None) == (person is None):
            raise ValueError("choose one personal or official address and a fresh key")
        c = self._session
        who = c.people.owner(body)
        c.people._check_travel(body)
        place = c.atlas.position(body)
        self._world(place)
        if office is not None:
            office = label(office)
            self.office(office)
        else:
            person = label(person)
            c.people.person(person)
        item = Petition(c.now, place, who, request, offering, office, person)
        self._petitions[key] = item
        self._log("offer", key, body, request, offering, office, person)
        return item

    def receive(self, key: str, body: str, *, sense: str, via: str, heard: str) -> Hearing:
        """The GM establishes the route. Disclose only what actually got through."""
        key, body, sense, via, heard = map(label, (key, body, sense, via, heard))
        c, prayer = self._session, self.petition(key)
        who = c.people.owner(body)
        target = prayer.person
        if prayer.office is not None:
            self._world(prayer.place)
            target = self._present(prayer.office, prayer.place)
        if key in self._hearings or target != who:
            raise ValueError("no pending petition for this recipient")
        if (sense not in c.people.body(body).senses or
                not c.people._active(who).mind.can_sense(body)):
            raise ValueError("the recipient cannot perceive this offering")
        item = Hearing(c.now, who, body, via, sense, heard)
        self._hearings[key] = item
        c._receive(who, key, via, heard)
        self._log("receive", key, body, sense, via, heard)
        return item

    def get(self, key: str) -> Sign:
        return self._signs[label(key)]

    def sign(self, key: str, place: str, event: str, *, causes, effects=(), petition=None,
             office=None, power=None) -> Sign:
        """A physical event can have several causes, with or without a conscious answer."""
        key, place, event = label(key), label(place), label(event)
        causes, effects = _labels(causes), _labels(effects)
        if key in self._signs or not causes:
            raise ValueError("a sign needs an established cause and a fresh key")
        c, world = self._session, self._world(place)
        if petition is not None:
            petition = label(petition)
            self.petition(petition)
        holder = None
        if office is not None or power is not None:
            office, power = label(office), label(power)
            holder = self._present(office, place)
            if holder is None or power not in self.office(office).powers:
                raise ValueError("no such official power is available here")
        item = Sign(c.now, c.reading(world), place, event, causes, effects, petition,
                    office, power, holder)
        self._signs[key] = item
        self._log("sign", key, place, event, causes, effects, petition, office, power)
        return item

    def _replay(self, event):
        match event:
            case ["install", key, dict() as data, holder, why]:
                self.install(key, Office(**data), holder=holder, reason=why)
            case ["transfer", key, holder, why, support]:
                self.transfer(key, holder, reason=why, support=support)
            case ["offer", key, body, request, offering, office, person]:
                self.offer(key, body, request, offering=offering, office=office, person=person)
            case ["receive", key, body, sense, via, heard]:
                self.receive(key, body, sense=sense, via=via, heard=heard)
            case ["sign", key, place, event, causes, effects, petition, office, power]:
                self.sign(key, place, event, causes=causes, effects=effects, petition=petition,
                          office=office, power=power)
            case _:
                raise ValueError("invalid Heaven event")
