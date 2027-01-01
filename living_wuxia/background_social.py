"""Ordinary NPC offers, independently chosen replies and voluntary copper aid."""

from dataclasses import KW_ONLY, dataclass

from .background_trade import _purse
from .geography import _fields, label
from .harvest import _count


class _Pair:
    __slots__ = ()

    def validate(self, c, body, place):
        if c.people.owner(self.guest) == c.people.owner(body):
            raise ValueError("choose two different people")

    def _available(self, c, body, place, protected, *, talk, attending=False):
        try:
            first, second = c.people.owner(body), c.people.owner(self.guest)
            if first == second or first in protected or second in protected:
                return "This interaction needs the participants' own decisions."
            c.harvest._present(body, place)
            c.harvest._present(self.guest, place)
            if talk:
                for participant in (body, self.guest):
                    c.scenes._listener(participant, "hearing")
        except (KeyError, ValueError):
            return "Both people must be present and able to take part."
        # A face-to-face negotiation or handover needs a free minute from
        # both people. Merely hearing a witness's account can be passive.
        if attending:
            world = c.atlas.place(place).world
            now = c.reading(world)
            if any(book.busy(second, world, now, now + 1)
                   for book in (c.calendar, c.forces, c.rosters, c.districts)):
                return "The guest has a conflicting duty or recovery period."
        return ""

    def claims(self, c, body, place):
        return (f"person/{c.people.owner(self.guest)}",)

    def _check(self, c, body, place):
        if issue := self.blocked(c, body, place, c.background.protected()):
            raise ValueError(issue)


def _open(c, key, sender, recipient):
    """Silence supplies no answer. A withdrawn or answered invitation is closed."""
    proposal = c.social.proposal(key)
    if (proposal.proposer != sender or proposal.participants != (sender, recipient)
            or proposal.consequences is not None):
        return False
    answers = c.social.answers(key)
    return (len(answers) == 1 and answers[0].person == sender
            and answers[0].decision == "accept")


@dataclass(frozen=True, slots=True)
class Overture(_Pair):
    """Ask a particular NPC about a shared activity without speaking for them."""

    guest: str
    subject: str
    words: str
    source: str

    def __post_init__(self):
        _fields(self, required=("guest", "subject", "source"))
        label(self.words)

    def _previous(self, c, sender, recipient):
        offers = c.relationships.offers(recipient, sender, self.subject)
        if any(c.social.proposal(k).terms == label(self.words) for k in offers):
            return "These terms have already been put to this person."
        if offers and not c.relationships.answered(offers[-1]):
            # A private decision in the social book is not something the
            # proposer heard. Only their own withdrawal ends a silent wait.
            own = next(a for a in reversed(c.social.answers(offers[-1])) if a.person == sender)
            if own.decision != "withdraw":
                return "Their earlier question is still open."
        return ""

    def prompt(self, c, owner):
        """Silence while waiting for a reply is not a fresh personal setback."""
        try:
            recipient = c.people.owner(self.guest)
        except KeyError:
            return ""
        if owner == recipient or self._previous(c, owner, recipient):
            return ""
        return f"{owner} has yet to ask {recipient} about {self.subject} on these terms."

    def blocked(self, c, body, place, protected):
        if issue := self._available(c, body, place, protected, talk=True, attending=True):
            return issue
        return self._previous(c, c.people.owner(body), c.people.owner(self.guest))

    def apply(self, c, body, place, key, reason):
        self._check(c, body, place)
        c.scenes.unused(key)
        sender, recipient = c.people.owner(body), c.people.owner(self.guest)
        c.social.propose(key, sender, (sender, recipient), self.words)
        c.social.answer(key, sender, "accept")
        c.scenes.say(key, body, self.subject, self.words, source=self.source, to=(self.guest,))
        return f"{sender} asked {recipient} about {self.subject}. Only {sender} has answered."


@dataclass(frozen=True, slots=True)
class Respond(_Pair):
    """Reply to a heard, unanswered Overture. A change of terms needs a fresh choice."""

    guest: str
    subject: str
    decision: str
    words: str
    source: str
    _: KW_ONLY
    terms: str = ""

    def __post_init__(self):
        _fields(self, required=("guest", "subject", "decision", "source"))
        label(self.words)
        if self.decision not in ("accept", "decline", "undecided"):
            raise ValueError("choose an explicit reply to the invitation")
        if self.terms != "":
            object.__setattr__(self, "terms", label(self.terms))

    def lookup(self, c, owner):
        """Only the latest offer between these people can still call for a reply."""
        try:
            sender = c.people.owner(self.guest)
        except KeyError:
            return None
        if owner == sender:
            return None
        offers = c.relationships.offers(owner, sender, self.subject)
        if not offers or not _open(c, offers[-1], sender, owner):
            return None
        key = offers[-1]
        proposal = c.social.proposal(key)
        if (len(offers) > 1 and not self.terms) or (self.terms and self.terms != proposal.terms):
            return None
        speech = c.scenes.speech(key)
        if (speech.body != self.guest or speech.subject != self.subject
                or speech.when != proposal.when or label(speech.words) != proposal.terms
                or owner not in c.scenes._heard[key]):
            return None
        if any(r.received == speech.when and r.statement == speech.words
               for _, r in c.scenes.received(owner, self.subject, source=speech.source)):
            return key
        return None

    def prompt(self, c, owner):
        key = self.lookup(c, owner)
        if key is None:
            return ""
        line = c.scenes.speech(key)
        return f"{owner} heard {line.source} ask “{line.words}” at {line.when}."

    def blocked(self, c, body, place, protected):
        if issue := self._available(c, body, place, protected, talk=True, attending=True):
            return issue
        if self.lookup(c, c.people.owner(body)) is None:
            return "There is no matching open offer to answer."
        return ""

    def apply(self, c, body, place, key, reason):
        self._check(c, body, place)
        c.scenes.unused(key)
        owner = c.people.owner(body)
        offer = self.lookup(c, owner)
        c.social.answer(offer, owner, self.decision)
        c.scenes.say(key, body, self.subject, self.words, source=self.source, to=(self.guest,))
        return f"{owner} answered {offer} with {self.decision}."


@dataclass(frozen=True, slots=True)
class Support(_Pair):
    """Give personal funds freely, without inventing a debt or a promise of return."""

    guest: str
    amount: int
    reason: str
    keep: int = 0

    def __post_init__(self):
        _fields(self, required=("guest", "reason"))
        _count(self.amount)
        _count(self.keep, zero=True)

    def blocked(self, c, body, place, protected):
        if issue := self._available(c, body, place, protected, talk=False, attending=True):
            return issue
        if c.people.owner(self.guest) in c.districts._funds:
            return "A public fund requires a contribution."
        return _purse(c, c.people.owner(body), protected, self.amount, self.keep)

    def claims(self, c, body, place):
        receiver = c.people.owner(self.guest)
        return (f"person/{receiver}", f"account/{receiver}", f"account/{c.people.owner(body)}")

    def apply(self, c, body, place, key, reason):
        self._check(c, body, place)
        giver, recipient = c.people.owner(body), c.people.owner(self.guest)
        c.markets.pay(giver, recipient, self.amount, self.reason)
        return f"{giver} gave {recipient} {self.amount} copper for {self.reason}."


ACTIONS = (Overture, Respond, Support)
