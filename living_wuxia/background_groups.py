"""Offers to found or join a group, with a reply by the person approached."""

from dataclasses import KW_ONLY, dataclass

from .background_social import _Pair
from .geography import _fields, label


def _seat(c, group, place):
    if c.groups.seat(group) != place:
        raise ValueError("meet at the group's seat")


def _claims(c, group):
    yield f"group/{group}"
    origin = c.groups.spec(group).origin
    if origin:
        yield f"group/{origin}"


def _rolls(c, groups):
    # A post surrendered and taken up again has a new roll index, even if
    # nobody changed names and the two entries were made in the same minute.
    return tuple((len(c.institutions.history(g)),
                  tuple(i for i, post in enumerate(c.institutions.roll(g)) if post.until is None))
                 for g in groups)


def _sense(c, body):
    if not c.people.mind(c.people.owner(body)).can_sense(body):
        return None
    for sense in ("sight", "hearing"):
        if sense in c.people.body(body).senses:
            return sense


def _live(c, invite):
    if not invite:
        return False
    answers = c.social.answers(invite.key)
    return (len(answers) == 1 and answers[0].person == invite.speaker
            and answers[0].decision == "accept" and
            invite.mandate == c.groups._mandate(invite.group, invite.speaker, invite.listener))


@dataclass(frozen=True, slots=True)
class Gather(_Pair):
    guest: str
    group: str
    words: str
    source: str

    def __post_init__(self):
        _fields(self, required=("guest", "group", "source"))
        label(self.words)

    def validate(self, c, body, place):
        super(Gather, self).validate(c, body, place)
        _seat(c, self.group, place)

    def claims(self, c, body, place):
        return (*_claims(c, self.group), f"person/{c.people.owner(self.guest)}")

    def _waiting(self, c, sender, recipient):
        offer = c.groups.latest(self.group, sender, recipient)
        if not offer or offer.mandate != c.groups._mandate(self.group, sender, recipient):
            return ""
        if offer.terms == self.words:
            return "These terms were already offered."
        # A private answer on the social book does not reach the recruiter.
        if offer.key not in c.groups._answered:
            own = next(a for a in reversed(c.social.answers(offer.key)) if a.person == sender)
            if own.decision != "withdraw":
                return "Wait for a reply to the previous offer."
        return ""

    def prompt(self, c, owner):
        recipient = c.people._owners.get(self.guest)
        if not recipient or recipient == owner or self._waiting(c, owner, recipient):
            return ""
        return f"{owner} has fresh terms to put to {recipient}."

    def blocked(self, c, body, place, protected):
        if issue := self._available(c, body, place, protected, talk=True, attending=True):
            return issue
        if place != c.groups.seat(self.group):
            return "The meeting place has changed."
        sender, recipient = c.people.owner(body), c.people.owner(self.guest)
        return (c.groups._eligible(self.group, sender, recipient)
                or self._waiting(c, sender, recipient))

    def apply(self, c, body, place, key, reason):
        self._check(c, body, place)
        c.scenes.unused(key)
        sender, recipient = c.people.owner(body), c.people.owner(self.guest)
        c.social.propose(key, sender, (sender, recipient), self.words)
        c.social.answer(key, sender, "accept")
        c.scenes.say(key, body, f"group/{self.group}", self.words, source=self.source,
                     to=(self.guest,))
        c.groups._invite(key, self.group, body, self.guest, self.words)
        return f"{sender} invited {recipient} to {self.group}. The place is still open."


@dataclass(frozen=True, slots=True)
class Join(_Pair):
    """Accept, defer or decline a specific offer. Leaving another group is opt-in."""

    guest: str
    group: str
    decision: str
    words: str
    source: str
    _: KW_ONLY
    terms: str
    leave: str = ""

    def __post_init__(self):
        _fields(self, required=("guest", "group", "source", "decision"))
        label(self.words)
        label(self.terms)
        if self.decision not in ("accept", "decline", "undecided"):
            raise ValueError("give an explicit answer")
        if self.leave != "":
            _fields(self, required=("leave",))
            if self.decision != "accept" or self.leave == self.group:
                raise ValueError("only resign to join a different group")

    def validate(self, c, body, place):
        super(Join, self).validate(c, body, place)
        _seat(c, self.group, place)
        if self.leave:
            c.groups.spec(self.leave)
            spec = c.groups.spec(self.group)
            if self.leave == spec.origin and spec.kind == "faction":
                raise ValueError("a faction keeps its parent tie")

    def claims(self, c, body, place):
        claims = [*_claims(c, self.group), f"person/{c.people.owner(self.guest)}"]
        if self.leave:
            claims.extend(_claims(c, self.leave))
        return tuple(claims)

    def _pending(self, c, person):
        try:
            sender = c.people.owner(self.guest)
        except KeyError:
            return None
        offer = c.groups.latest(self.group, sender, person)
        if (offer and offer.terms == self.terms and offer.body == self.guest
                and _live(c, offer) and person in c.scenes._heard[offer.key]):
            return offer
        return None

    def prompt(self, c, owner):
        offer = self._pending(c, owner)
        return f"{owner} heard the offer “{offer.terms}”." if offer else ""

    def blocked(self, c, body, place, protected):
        if issue := self._available(c, body, place, protected, talk=True, attending=True):
            return issue
        person = c.people.owner(body)
        offer = self._pending(c, person)
        if not offer or c.groups.seat(self.group) != place:
            return "There is no matching live offer here."
        if self.decision != "accept":
            return ""
        if self.leave:
            if (self.leave == c.groups.spec(self.group).origin
                    and self.group not in c.groups._formed):
                return "The founding agreement already covers both departures."
            if c.groups.seat(self.leave) != place:
                return "Settle the former appointment at its own seat."
            if issue := c.groups._can_leave(self.leave, person):
                return issue
        return c.groups._eligible(self.group, offer.speaker, person)

    def apply(self, c, body, place, key, reason):
        self._check(c, body, place)
        c.scenes.unused(key)
        person = c.people.owner(body)
        offer = self._pending(c, person)
        c.social.answer(offer.key, person, self.decision)
        c.groups._answered.add(offer.key)
        c.scenes.say(key, body, f"group/{self.group}", self.words, source=self.source,
                     to=(self.guest,))
        if self.decision == "accept":
            c.groups._accept(offer, reason, self.leave)
        else:
            c.groups._record(self.group, self.decision, person, reason,
                             other=offer.speaker, proposal=offer.key)
        return f"{person} answered {offer.key} with {self.decision}."


@dataclass(frozen=True, slots=True)
class Leave:
    group: str

    def __post_init__(self):
        _fields(self, required=("group",))

    def validate(self, c, body, place):
        _seat(c, self.group, place)

    def claims(self, c, body, place):
        return tuple(_claims(c, self.group))

    def blocked(self, c, body, place, protected):
        if place != c.groups.seat(self.group):
            return "Resign at the current seat."
        return c.groups._can_leave(self.group, c.people.owner(body))

    def apply(self, c, body, place, key, reason):
        person = c.people.owner(body)
        c.groups._leave(self.group, person, reason)
        return f"{person} resigned from {self.group}."



@dataclass(frozen=True, slots=True)
class Scout:
    """Approach a known person with a particular reputation in the recruiter's eyes.

    Prefer the most recently observed qualifying view. Equal dates use the
    person's key. Only a recognised primary body can be approached this way.
    """

    group: str
    aspect: str
    view: str
    words: str
    source: str

    def __post_init__(self):
        _fields(self, required=("group", "aspect", "view", "source"))
        label(self.words)

    def validate(self, c, body, place):
        _seat(c, self.group, place)

    def _contacts(self, c, owner):
        known = c.network.contacts(owner, aspect=self.aspect, view=self.view, active_only=True)

        def priority(person):
            history = c.social.history(owner, person)
            return next(x.when for x in reversed(history) if x.aspect == self.aspect)

        return sorted(known, key=priority, reverse=True)

    def _select(self, c, body, place, protected):
        for person in self._contacts(c, c.people.owner(body)):
            if c.people._owners.get(person) != person:
                continue
            offer = Gather(person, self.group, self.words, self.source)
            if not offer.blocked(c, body, place, protected):
                return offer
        return None

    def claims(self, c, body, place):
        people = self._contacts(c, c.people.owner(body))
        return (*_claims(c, self.group), *(f"person/{p}" for p in people
                 if c.people._owners.get(p) == p and c.atlas.position(p) == place))

    def blocked(self, c, body, place, protected):
        if not self._select(c, body, place, protected):
            return "No eligible acquaintance can hear this offer here."
        return ""

    def apply(self, c, body, place, key, reason):
        choice = self._select(c, body, place, c.background.protected())
        if choice is None:
            raise ValueError("choose a present acquaintance")
        return choice.apply(c, body, place, key, reason)


ACTIONS = (Gather, Join, Leave, Scout)
