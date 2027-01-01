"""XIII.8–11 and XIII.15. A companion has a life between encounters."""

from dataclasses import asdict, dataclass, replace
from fractions import Fraction

from .channels import _number
from .geography import label
from .identity import _Record
from .routes import minutes
from .training import _distinct


@dataclass(frozen=True, slots=True)
class Contact:
    when: Fraction
    place: str
    beast: str
    partner: str
    identities: tuple[str, str]
    action: str
    allows: bool
    signal: str
    motive: str
    way_out: str
    sense: str
    result: str = ""


@dataclass(frozen=True, slots=True)
class CarePlan(_Record):
    stage: str
    nourishment: str
    shelter: str
    exercise: str
    company: str
    departure: str
    commitments: tuple[str, ...] = ()
    responsibility: str = ""


@dataclass(frozen=True, slots=True)
class CareStay:
    since: Fraction
    ward: str
    body: str
    carers: tuple[str, ...]
    place: str
    agreement: str
    plan: CarePlan
    booking: str
    started: Fraction
    awake: Fraction
    until: Fraction | None = None
    lived: Fraction | None = None
    active: Fraction | None = None
    outcome: str = ""
    commitments: tuple[str, ...] = ()
    lessons: tuple[tuple[str, int], ...] = ()


@dataclass(frozen=True, slots=True)
class BellLink:
    bodies: tuple[str, str]
    identities: tuple[str, str]
    world: str
    sense: str
    sensation: str
    blocked: str = ""


@dataclass(frozen=True, slots=True)
class GuardianRoll:
    when: Fraction
    local: Fraction
    place: str
    guardian: str
    body: str
    reader: str
    names: tuple[str, ...]
    duty: str
    delay: Fraction


class Companions:
    """A keeper's record. Only observed signals enter personal accounts."""

    def __init__(self, session):
        self._session = session
        self._contacts: dict[str, Contact] = {}
        self._stays: dict[str, CareStay] = {}
        self._bells: dict[str, BellLink] = {}
        self._rolls: dict[str, list[GuardianRoll]] = {}

    def _log(self, *event):
        self._session._journal.append(["companion", *event])

    def _body(self, body, place=None, *, sense=""):
        c = self._session
        who = c.people.owner(body)
        c.people._check_travel(body)
        site = c.atlas.position(body)
        c.interiors._require(c.atlas.place(site).world)
        if place is not None and place != site:
            raise ValueError("the parties must meet here")
        if sense and (sense not in c.people.body(body).senses
                      or not c.people.mind(who).can_sense(body)):
            raise ValueError("this body cannot perceive the cue")
        return who

    def _pair(self, first, second, place, *, sense=""):
        pair = self._body(first, place), self._body(second, place, sense=sense)
        if pair[0] == pair[1]:
            raise ValueError("two different individuals must participate")
        return pair

    def contact(self, key, beast, partner, action, *, allows, signal, motive,
                way_out, sense="") -> Contact:
        """One response at this meeting. Omit the observer's sense for a missed signal."""
        key, beast, partner, action = map(label, (key, beast, partner, action))
        signal, motive, way_out = map(label, (signal, motive, way_out))
        if sense != "":
            sense = label(sense)
        if key in self._contacts or type(allows) is not bool:
            raise ValueError("record a fresh response to a particular action")
        c = self._session
        place = c.atlas.position(beast)
        pair = self._pair(beast, partner, place, sense=sense)
        row = Contact(c.now, place, beast, partner, pair, action, allows, signal,
                      motive, way_out, sense)
        self._contacts[key] = row
        if sense:
            c._receive(pair[1], "encounter", sense, signal)
        self._log("contact", key, beast, partner, action, allows, signal, motive, way_out, sense)
        return row

    def response(self, key):
        return self._contacts[label(key)]

    def together(self, key, action, *, sense, result) -> Contact:
        """Commit a mutual action once if the companion also receives the partner's cue."""
        key, action, sense, result = map(label, (key, action, sense, result))
        row = self.response(key)
        pair = self._pair(row.partner, row.beast, row.place, sense=sense)
        latest = next(k for k in reversed(self._contacts)
                      if self._contacts[k].identities == row.identities)
        if (not row.allows or not row.sense or row.result or row.action != action
                or row.when != self._session.now or row.identities != pair[::-1] or latest != key):
            raise ValueError("the partners need a fresh exchange for this action")
        updated = replace(row, result=result)
        self._contacts[key] = updated
        self._log("together", key, action, sense, result)
        return updated

    def _room(self, booking, ward, site):
        c = self._session
        room = c.rosters.get(booking)
        request = room.allocation.shift
        now = c.reading(c.atlas.place(site).world)
        return (room.released is None and bool(room.allocation.facility)
                and request.place == site and request.recipient == ward
                and request.start <= now < request.end)

    def arrange(self, key, body, carers, plan: CarePlan, *, agreement, booking="") -> CareStay:
        """One primary arrangement per ward. The signatories can include parents."""
        key, body, agreement = map(label, (key, body, agreement))
        carers = _distinct(carers)
        c = self._session
        site = c.atlas.position(body)
        ward = self._body(body)
        helpers = _distinct(self._body(b, site) for b in carers)
        if (not isinstance(plan, CarePlan) or key in self._stays or not helpers or ward in helpers
                or any(row.ward == ward and row.until is None for row in self._stays.values())):
            raise ValueError("establish one current plan with independent carers")
        parties = c.social.proposal(agreement).participants
        if not set(helpers).issubset(parties) or not c.social.agreed(agreement):
            raise ValueError("the carers must accept the arrangement")
        if ward not in parties and not plan.responsibility:
            raise ValueError("record the ward's assent or who takes responsibility and why")
        if booking != "":
            booking = label(booking)
            if not self._room(booking, ward, site):
                raise ValueError("the ward needs a live booking in this shelter")
        life = c.people.experience(ward)
        row = CareStay(c.now, ward, body, helpers, site, agreement, plan, booking,
                       life.elapsed, life.active)
        self._stays[key] = row
        self._log("arrange", key, body, carers, asdict(plan), agreement, booking)
        return row

    def stay(self, key):
        return self._stays[label(key)]

    def supported(self, key) -> bool:
        """Check the present arrangement. The GM resolves what happened during a gap."""
        row = self.stay(key)
        c = self._session
        if row.until is not None or not c.social.agreed(row.agreement):
            return False
        try:
            return (c.people.owner(row.body) == row.ward
                    and c.people.experience(row.ward).state != "ended"
                    and c.atlas.position(row.body) == row.place
                    and all(c.people.experience(who).state == "active" and any(
                        c.atlas.position(b) == row.place for b in c.people.mind(who).focus
                    ) for who in row.carers)
                    and (not row.booking or self._room(row.booking, row.ward, row.place)))
        except KeyError:
            return False

    def conclude(self, key, *, outcome, commitments=(), courses=()) -> CareStay:
        """Preserve actual lived time, including interruptions. No automatic advancement."""
        key, outcome = label(key), label(outcome)
        commitments, courses = _distinct(commitments), _distinct(courses)
        row = self.stay(key)
        if row.until is not None:
            raise ValueError("already concluded")
        c = self._session
        life = c.people.experience(row.ward)
        lessons = []
        for course in courses:
            study = c.training.get(course)
            work = [(course, i) for i, w in enumerate(study.history)
                    if w.spent and w.since >= row.since and w.active_from >= row.awake]
            if study.person != row.ward or not work:
                raise ValueError("cite this individual's actual practice during the stay")
            lessons.extend(work)
        updated = replace(row, until=c.now, lived=life.elapsed - row.started,
                          active=life.active - row.awake, outcome=outcome,
                          commitments=commitments, lessons=tuple(lessons))
        self._stays[key] = updated
        self._log("conclude", key, outcome, commitments, courses)
        return updated

    def _oath(self, bond):
        c = self._session
        vow = c.karma.binding(bond)
        if vow.rule.kind != "oath" or not c.karma.active(bond):
            raise ValueError("an active oath is required")
        return c.social.proposal(vow.proposal)

    def attune(self, bond, first, second, *, sense, sensation) -> BellLink:
        """A voluntary pair's single sensation within their world."""
        bond, first, second, sense, sensation = map(label, (bond, first, second, sense, sensation))
        c = self._session
        site = c.atlas.position(first)
        pair = self._pair(first, second, site, sense=sense)
        self._body(first, sense=sense)
        proposal = self._oath(bond)
        if (bond in self._bells or bond in self._rolls or set(pair) != set(proposal.participants)
                or not c.social.agreed(c.karma.binding(bond).proposal)):
            raise ValueError("the two partners must agree to this particular bond")
        link = BellLink((first, second), pair, c.atlas.place(site).world, sense, sensation)
        self._bells[bond] = link
        self._log("attune", bond, first, second, sense, sensation)
        return link

    def bell(self, bond):
        return self._bells[label(bond)]

    def interfere(self, bond, blocked, *, reason):
        bond, reason = label(bond), label(reason)
        link = self.bell(bond)
        if type(blocked) is not bool or not self._session.karma.active(bond):
            raise ValueError("specify interference on a live bell")
        self._bells[bond] = replace(link, blocked=reason if blocked else "")
        self._log("interfere", bond, blocked, reason)

    def _audible(self, bond, sender):
        c = self._session
        link = self.bell(bond)
        if sender not in link.bodies:
            raise ValueError("only a partner can send the note")
        oath = c.karma.binding(bond)
        if link.blocked or not c.karma.active(bond) or not c.social.agreed(oath.proposal):
            return False
        try:
            for body, who in zip(link.bodies, link.identities):
                if (self._body(body, sense=link.sense) != who
                        or c.atlas.place(c.atlas.position(body)).world != link.world):
                    return False
        except (KeyError, ValueError):
            return False
        return True

    def ring(self, bond, sender) -> bool:
        """False means no sensation. Failure does not reveal why to either partner."""
        bond, sender = label(bond), label(sender)
        if not self._audible(bond, sender):
            return False
        c = self._session
        link = self.bell(bond)
        c._receive(link.identities[1 - link.bodies.index(sender)], "bell", "A note", link.sensation)
        self._log("ring", bond, sender)
        return True

    def read_roll(self, bond, guardian, reader, names, *, duty, delay, sense) -> GuardianRoll:
        """What the guardian actually heard. A later ceremony supersedes the last list."""
        bond, guardian, reader, duty, sense = map(label, (bond, guardian, reader, duty, sense))
        delay, names = minutes(delay), _distinct(names)
        c = self._session
        place = c.atlas.position(guardian)
        by, who = self._pair(reader, guardian, place, sense=sense)
        if (bond in self._bells or who not in self._oath(bond).participants
                or (bond in self._rolls and who != self._rolls[bond][-1].guardian)):
            raise ValueError("the guardian must have made the promise")
        for name in names:
            c.people.person(name)
        now = c.reading(c.atlas.place(place).world)
        roll = GuardianRoll(c.now, now, place, who, guardian, by, names, duty, delay)
        self._rolls.setdefault(bond, []).append(roll)
        self._log("roll", bond, guardian, reader, names, duty, delay, sense)
        return roll

    def rolls(self, bond):
        return tuple(self._rolls[label(bond)])

    def ready(self, bond, body) -> bool:
        """This version of the promise covers only the named people at its site."""
        bond, body = label(bond), label(body)
        c = self._session
        roll = self.rolls(bond)[-1]
        try:
            return (c.karma.active(bond) and self._body(roll.body, roll.place) == roll.guardian
                    and c.people.owner(body) in roll.names
                    and c.people.experience(c.people.owner(body)).state != "ended"
                    and c.atlas.position(body) == roll.place
                    and c.reading(c.atlas.place(roll.place).world) >= roll.local + roll.delay)
        except (KeyError, ValueError):
            return False

    def _replay(self, event):
        match event:
            case ["contact", k, beast, partner, action, allow, signal, why, exit_path, sense]:
                self.contact(k, beast, partner, action, allows=allow, signal=signal,
                             motive=why, way_out=exit_path, sense=sense)
            case ["together", k, action, sense, result]:
                self.together(k, action, sense=sense, result=result)
            case ["arrange", k, body, carers, dict() as plan, agreement, booking]:
                self.arrange(k, body, carers, CarePlan(**plan), agreement=agreement, booking=booking)
            case ["conclude", k, outcome, commitments, courses]:
                self.conclude(k, outcome=outcome, commitments=commitments, courses=courses)
            case ["attune", k, first, second, sense, sensation]:
                self.attune(k, first, second, sense=sense, sensation=sensation)
            case ["interfere", k, blocked, reason]:
                self.interfere(k, blocked, reason=reason)
            case ["ring", k, sender]:
                if not self.ring(k, sender):
                    raise ValueError("the note could not cross")
            case ["roll", k, guardian, reader, names, duty, delay, sense]:
                self.read_roll(k, guardian, reader, names, duty=duty, delay=_number(delay), sense=sense)
            case _:
                raise ValueError("invalid companion event")
