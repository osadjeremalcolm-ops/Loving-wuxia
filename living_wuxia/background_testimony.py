"""An intentional breach of confidence, and a witness choosing to tell their story."""

from dataclasses import KW_ONLY, dataclass

from .background_social import _Pair
from .geography import _fields, label


@dataclass(frozen=True, slots=True)
class Disclose(_Pair):
    """Repeat a confidence beyond its circle. The keeper expressly allows this breach."""

    guest: str
    confidence: str
    source: str

    def __post_init__(self):
        _fields(self, required=("guest", "confidence", "source"))

    def validate(self, c, body, place):
        super(Disclose, self).validate(c, body, place)
        item = c.social.confidence(self.confidence)
        if c.people.owner(body) != item.listener:
            raise ValueError("only the original confidant can make this disclosure")
        if c.people.owner(self.guest) in item.circle:
            raise ValueError("choose someone outside the circle")

    def blocked(self, c, body, place, protected):
        if issue := self._available(c, body, place, protected, talk=True):
            return issue
        item = c.social.confidence(self.confidence)
        source, guest = c.people.owner(body), c.people.owner(self.guest)
        if source != item.listener or guest in item.circle:
            return "This is no longer the agreed pair."
        if any(d.speaker == source and d.observer == guest and d.previous == 0
               for d in c.social.trace(self.confidence)):
            return "The confidant already told this person."
        return ""

    def apply(self, c, body, place, key, reason):
        self._check(c, body, place)
        item = c.social.confidence(self.confidence)
        c.social.relay(self.confidence, c.people.owner(body), c.people.owner(self.guest),
                       item.request, source=self.source, previous=0)
        return f"{body} repeated a confidence to {self.guest} outside its circle."


@dataclass(frozen=True, slots=True)
class Recount(_Pair):
    """Tell a third person about one's own encounter. The telling may be biased."""

    guest: str
    about: str
    event: str
    subject: str
    words: str
    source: str
    _: KW_ONLY
    on_subject: str = ""
    origin: str = ""

    def __post_init__(self):
        _fields(self, required=("guest", "about", "event", "subject", "source"))
        label(self.words)
        for key in ("on_subject", "origin"):
            if (value := getattr(self, key)) != "":
                object.__setattr__(self, key, label(value))

    def validate(self, c, body, place):
        super(Recount, self).validate(c, body, place)
        c.people.person(self.about)
        if self.about in (c.people.owner(body), c.people.owner(self.guest)):
            raise ValueError("tell a third party about another person")
        if self.event not in c.relationships.firsthand:
            raise ValueError("choose a directly witnessed interaction")

    def incident(self, c, owner):
        return next((m for m in reversed(c.relationships.history(owner, self.about))
                     if m.event == self.event
                     and (not self.on_subject or self.on_subject == m.subject)
                     and (not self.origin or self.origin == m.origin)), None)

    def prompt(self, c, owner):
        memory = self.incident(c, owner)
        if memory is None:
            return ""
        try:
            guest = c.people.owner(self.guest)
        except KeyError:
            return ""
        if c.relationships.told(owner, guest, memory.origin):
            return ""
        return f"{owner} remembers {memory.event} with {self.about} at {memory.when}."

    def blocked(self, c, body, place, protected):
        if issue := self._available(c, body, place, protected, talk=True):
            return issue
        if not self.prompt(c, c.people.owner(body)):
            return "There is no new firsthand encounter to describe."
        return ""

    def apply(self, c, body, place, key, reason):
        self._check(c, body, place)
        c.scenes.say(key, body, self.subject, self.words, source=self.source, to=(self.guest,))
        return f"{body} gave {self.guest} an account of {self.subject}."


ACTIONS = (Disclose, Recount)
