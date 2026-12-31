"""Local news and inquiries driven by an individual's own received accounts."""

from dataclasses import KW_ONLY, dataclass

from .geography import _fields, label


def _latest(c, observer, subject):
    """Cite the original account index, skipping receipts for one's own speech."""
    received = c.scenes.received(observer, subject)
    return received[-1] if received else (None, None)


def _check(action, c, body, place):
    c.harvest._present(body, place)
    if issue := action.blocked(c, body, place, c.background.protected()):
        raise ValueError(issue)


@dataclass(frozen=True, slots=True)
class Relay:
    """Repeat a report in a real conversation, with public attribution.

    Optional filters guard the newest account on this subject. An old report
    cannot be fished out from underneath a correction by specifying its source.
    A keeper handles traced confidences through the social book separately.
    """

    guest: str
    subject: str
    source: str
    _: KW_ONLY
    from_source: str = ""
    statement: str = ""

    def __post_init__(self):
        _fields(self, required=("guest", "subject", "source"))
        if self.from_source != "":
            object.__setattr__(self, "from_source", label(self.from_source))
        if self.statement != "":
            label(self.statement)  # Preserve exact speech, including any surrounding spaces.

    def prompt(self, c, owner):
        _, report = _latest(c, owner, self.subject)
        if (not report or (self.from_source and self.from_source != report.source)
                or (self.statement and self.statement != report.statement)):
            return ""
        return f"{owner} received “{report.statement}” from {report.source} at {report.received}."

    def validate(self, c, body, place):
        if c.people.owner(self.guest) == c.people.owner(body):
            raise ValueError("choose a different listener")

    def blocked(self, c, body, place, protected):
        speaker = c.people.owner(body)
        if speaker in protected:
            return "The speaker retains their decision."
        _, report = _latest(c, speaker, self.subject)
        if report is None:
            return "The speaker has received no such report."
        if ((self.from_source and self.from_source != report.source)
                or (self.statement and self.statement != report.statement)):
            return "The latest report differs from the one to be repeated."
        try:
            trace = c.social.trace(self.subject)
        except KeyError:
            trace = ()
        if any(d.observer == speaker and d.statement == report.statement for d in trace):
            return "A confidence needs a separate disclosure decision."
        try:
            listener = c.scenes._listener(self.guest, "hearing")
            if listener == speaker or c.atlas.position(self.guest) != place:
                return "The intended listener must be here."
        except (KeyError, ValueError):
            return "The intended listener cannot hear the report."
        # Only use words the two exchanged. A guest may already know this
        # independently, but the speaker cannot inspect their private memory.
        for pair in ((speaker, listener), (listener, speaker)):
            if any(self.subject in topics and report.statement == words
                   for topics, words in c.scenes._past_words.get(pair, ())):
                return "They already exchanged these words."
        return ""

    def claims(self, c, body, place):
        return (f"person/{c.people.owner(self.guest)}",)

    def apply(self, c, body, place, key, reason):
        _check(self, c, body, place)
        _, report = _latest(c, c.people.owner(body), self.subject)
        attribution = f"{self.source}, quoting {report.source}"
        c.scenes.say(key, body, self.subject, report.statement, source=attribution, to=(self.guest,))
        return f"Relayed {self.subject} to {self.guest}. Source recorded as {attribution}."


@dataclass(frozen=True, slots=True)
class Investigate:
    """Follow up the latest received account at its site, without taking a place.

    Even a mistaken or outdated report can motivate an inquiry. The state of
    the opening is recorded privately on arrival. Its answers remain open.
    """

    lead: str
    belief: str
    intent: str

    def __post_init__(self):
        _fields(self, required=("lead", "belief", "intent"))

    def prompt(self, c, owner):
        _, report = _latest(c, owner, c.leads.get(self.lead).offer.subject)
        if not report or any((i.received, i.source, i.statement) ==
                             (report.received, report.source, report.statement)
                             for i in c.leads.choices(self.lead, owner)):
            return ""
        return f"{owner} received “{report.statement}” from {report.source} at {report.received}."

    def validate(self, c, body, place):
        if c.leads.get(self.lead).offer.place != place:
            raise ValueError("make the inquiry at the site of the opportunity")

    def blocked(self, c, body, place, protected):
        observer = c.people.owner(body)
        if observer in protected:
            return "The investigator retains their decision."
        need = c.leads.get(self.lead).offer
        if place != need.place:
            return "The inquiry belongs at another site."
        _, report = _latest(c, observer, need.subject)
        if report is None:
            return "The investigator has received no report on this subject."
        if not self.prompt(c, observer):
            return "This person has already considered this report."
        return ""

    def claims(self, c, body, place):
        return (f"lead/{self.lead}",)

    def apply(self, c, body, place, key, reason):
        _check(self, c, body, place)
        site = c.leads.get(self.lead).offer
        observer = c.people.owner(body)
        index, _ = _latest(c, observer, site.subject)
        c.leads.interest(self.lead, observer, index=index, belief=self.belief, intent=self.intent)
        c.leads.encounter(self.lead, body, approach=self.intent,
                          outcome="Asked about the report. No decision recorded.")
        return f"{observer} made an inquiry about {self.lead}. No place taken."


ACTIONS = (Relay, Investigate)
