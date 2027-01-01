"""IV.9 and XVI.6. How witnessed events change one person's view of another.

The social book remains the sole owner of opinions. Reactions are private,
directional and particular to an aspect. Neither an absent friend nor the
opposite party receives the contents of a judgement.
"""

from dataclasses import asdict, dataclass
from fractions import Fraction

from .background import Purchase, Rehearse, _wire
from .background_groups import Gather, Join, Scout
from .background_social import Overture, Respond, Support
from .background_testimony import Disclose, Recount
from .geography import _fields, label
from .harvest import _count
from .motives import Pursuing
from .personality import Condition, _CHECKS, _checked, _decode, _encode, _evidence


_FIRSTHAND = frozenset(("aid", "gave", "offer", "accepted", "declined", "undecided",
                        "joined", "lesson", "student", "sale", "customer",
                        "disclosure", "win", "loss", "draw", "speech"))
_EVENTS = _FIRSTHAND | {"report"}


@dataclass(frozen=True, slots=True)
class Response:
    """A reason to reconsider one aspect after matching, personally experienced events.

    Empty previous means an unset aspect. None explicitly allows any prior
    view. Use a separate rule for each step of a longer relationship.
    """

    event: str
    aspect: str
    view: str
    reason: str
    toward: str = ""
    after: int = 1
    previous: str | None = ""
    subject: str = ""
    within: int | None = None
    gap: int = 0
    via: str = ""
    words: str = ""
    when: tuple[Condition, ...] = ()

    def __post_init__(self):
        _fields(self, required=("event", "aspect", "view", "reason"))
        if self.event not in _EVENTS:
            raise ValueError("choose a witnessed event")
        for name in ("toward", "subject", "via"):
            if (value := getattr(self, name)) != "":
                object.__setattr__(self, name, label(value))
        if self.previous not in (None, ""):
            object.__setattr__(self, "previous", label(self.previous))
        if self.words != "":
            label(self.words)
        if self.via and self.event != "report":
            raise ValueError("only a third-party account has a separate witness")
        _count(self.after)
        _count(self.gap, zero=True)
        if self.within is not None and _count(self.within, zero=True) < (self.after - 1) * self.gap:
            raise ValueError("the evidence cannot fit in that window")
        object.__setattr__(self, "when", _checked(self.when, _CHECKS.values()))

    def _record(self):
        return {**asdict(self), "when": _encode(self.when)}

    @property
    def _family(self):
        return "recognition" if any(isinstance(t, Pursuing) for t in self.when) else "relationships"

    @classmethod
    def _read(cls, record):
        return cls(**{**record, "when": _decode(record["when"], _CHECKS)})


@dataclass(frozen=True, slots=True)
class Shift:
    aspect: str
    previous: str | None
    view: str
    reason: str
    causes: tuple[str, ...]
    evidence: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class Memory:
    when: Fraction
    origin: str
    who: str
    toward: str
    event: str
    subject: str
    detail: str
    initiated_by: str
    shifts: tuple[Shift, ...]
    witness: str | None = None


class Relationships:
    firsthand = _FIRSTHAND

    def __init__(self, session):
        self._session = session
        self._rules = {}
        self._following = set()
        self._history = {}
        self._pending = {}
        self._credited = set()
        self._offers = {}
        self._told = set()
        self._answered = set()

    def follow(self, *people):
        """Keep future firsthand memories without prescribing any change of view."""
        c = self._session
        people = tuple(map(label, people))
        if not people:
            raise ValueError("name at least one observer")
        for person in people:
            c.people.person(person)
        self._following.update(people)
        c._journal.append(["relationships", "follow", people])

    def _tracking(self, person):
        return person in self._following or bool(self._rules.get(person))

    def watch(self, who, response):
        """Register one prospective reaction for an NPC. Earlier history gets no new credit."""
        c, who = self._session, label(who)
        c.people.person(who)
        if who in c.background.protected():
            raise ValueError("the player chooses their own feelings")
        if type(response) is not Response:
            raise TypeError("supply a response")
        for person in (response.toward, response.via):
            if person:
                c.social._pair(who, person)
        if response.via and response.via == response.toward:
            raise ValueError("the witness and the person described must be distinct")
        for condition in response.when:
            condition.validate(c, who)
        rules = self._rules.setdefault(who, [])
        if response in rules:
            raise ValueError("this response is already registered")
        rules.append(response)
        c._journal.append([response._family, "watch", who, response._record()])

    def unwatch(self, who, response, *, reason):
        """Retire a tendency without deleting any memory or changing a present view."""
        who, reason = label(who), label(reason)
        if type(response) is not Response or response not in self._rules.get(who, ()):
            raise ValueError("choose an active response")
        self._rules[who].remove(response)
        if not self._rules[who]:
            del self._rules[who]
        for key in tuple(self._pending):
            if key[0] == who and key[2] == response:
                del self._pending[key]
        self._session._journal.append([response._family, "unwatch", who, response._record(), reason])

    def rules(self, who):
        return tuple(self._rules.get(label(who), ()))

    def history(self, who, toward):
        return tuple(self._history.get(self._session.social._pair(who, toward), ()))

    def offers(self, recipient, sender, subject):
        pair = self._session.social._pair(recipient, sender)
        return tuple(self._offers.get((*pair, label(subject)), ()))

    def answered(self, offer):
        """A reply delivered to the proposer, independent of private decisions."""
        return label(offer) in self._answered

    def told(self, speaker, guest, origin):
        return (speaker, guest, origin) in self._told

    def _consider(self, who, toward, event, subject, detail, origin, witness):
        c = self._session
        rules = self._rules.get(who)
        if not rules:
            return ()
        standing = c.social.standing(who, toward)
        history = c.social.history(who, toward)
        changes = {}
        for rule in rules:
            previous = standing.get(rule.aspect)
            if (rule.event != event or rule.aspect in changes or rule.view == previous
                    or (who, toward, rule.aspect, origin) in self._credited
                    or (rule.previous is not None and rule.previous != (previous or ""))
                    or (rule.toward and rule.toward != toward)
                    or (rule.subject and rule.subject != subject)
                    or (rule.via and rule.via != witness)
                    or (rule.words and rule.words != detail)):
                continue
            evidence = _evidence(c, who, rule.when)
            if evidence is None:
                continue
            # Manual changes and reversals also start a fresh period. Multiple
            # retellings of one incident never become several different deeds.
            revision = sum(change.aspect == rule.aspect for change in history)
            key = (who, toward, rule)
            prior, causes = self._pending.get(key, (revision, ()))
            if prior != revision:
                causes = ()
            if rule.within is not None:
                causes = tuple((at, k) for at, k in causes if c.now - at <= rule.within)
            if rule.within is None and causes and c.now - causes[-1][0] < rule.gap:
                continue
            if any(k == origin for _, k in causes):
                continue
            causes = (*causes, (c.now, origin))
            # With a moving window a visit too near the first may become
            # the earliest usable one after that first visit drops out.
            qualified = []
            for at, source in reversed(causes):
                if not qualified or qualified[-1][0] - at >= rule.gap:
                    qualified.append((at, source))
                    if len(qualified) == rule.after:
                        break
            if len(qualified) < rule.after:
                self._pending[key] = revision, causes
                continue
            self._pending.pop(key, None)
            changes[rule.aspect] = Shift(rule.aspect, previous, rule.view, rule.reason,
                                         tuple(k for _, k in reversed(qualified)), evidence)
        return tuple(changes.values())

    def _observe(self, origin, who, toward, event, subject, detail, actor, *, witness=None):
        c = self._session
        if who in c.background.protected() or c.people.experience(who).state != "active":
            return None
        shifts = self._consider(who, toward, event, subject, detail, origin, witness)
        memory = Memory(c.now, origin, who, toward, event, subject, detail, actor, shifts, witness)
        self._history.setdefault((who, toward), []).append(memory)
        for change in shifts:
            self._credited.update((who, toward, change.aspect, k) for k in change.causes)
            c.social.record(who, toward, change.aspect, change.view,
                            reason=change.reason, initiated_by=actor)
        return memory

    def _after(self, action, body, key):
        c = self._session
        speaker = c.people.owner(body)
        origin = f"action/{key}"
        memories = []

        def record(who, other, kind, subject, detail, **kwargs):
            if isinstance(action, (Rehearse, Purchase)) and not self._tracking(who):
                return
            entry = self._observe(origin, who, other, kind, subject, detail, speaker, **kwargs)
            if entry:
                memories.append(asdict(entry))

        if isinstance(action, Support):
            other = c.people.owner(action.guest)
            detail = f"{action.amount} copper"
            record(other, speaker, "aid", action.reason, detail)
            record(speaker, other, "gave", action.reason, detail)
        elif isinstance(action, (Gather, Scout)):
            invite = c.groups.invitation(key)
            record(invite.listener, speaker, "offer", f"group/{invite.group}", invite.terms)
        elif isinstance(action, Overture):
            other = c.people.owner(action.guest)
            self._offers.setdefault((other, speaker, action.subject), []).append(key)
            record(other, speaker, "offer", action.subject, action.words)
        elif isinstance(action, (Respond, Join)):
            other = c.people.owner(action.guest)
            if isinstance(action, Join):
                subject = f"group/{action.group}"
            else:
                subject = action.subject
                self._answered.add(self.offers(speaker, other, subject)[-1])
            kind = {"accept": "accepted", "decline": "declined", "undecided": "undecided"}
            record(other, speaker, kind[action.decision], subject, action.words)
            if action.decision == "accept":
                record(speaker, other, "joined", subject, action.words)
        elif isinstance(action, Disclose):
            guest = c.people.owner(action.guest)
            detail = c.social.confidence(action.confidence).request
            record(guest, speaker, "disclosure", action.confidence, detail)
        elif isinstance(action, Recount):
            guest = c.people.owner(action.guest)
            origin = action.incident(c, speaker).origin
            self._told.add((speaker, guest, origin))
            record(guest, action.about, "report", action.subject, action.words, witness=speaker)
        elif self._rules or self._following:
            if isinstance(action, Rehearse) and action.tutor:
                teacher = c.people.owner(action.tutor)
                record(speaker, teacher, "lesson", action.skill, action.work)
                record(teacher, speaker, "student", action.skill, action.work)
            elif isinstance(action, Purchase):
                seller = c.people.owner(action.seller)
                record(speaker, seller, "sale", action.quote, action.stock)
                record(seller, speaker, "customer", action.quote, action.stock)
        return memories

    def _wrap(self, start, memories):
        # One journal entry binds the original event to the personal reactions.
        if memories:
            journal = self._session._journal
            journal[start:] = [["relationships", "witness", memories, journal[start:]]]

    def _line(self, key, speech, start, recognised):
        c = self._session
        speaker = c.people.owner(speech.body)
        memories = []
        for who in recognised:
            memory = self._observe(f"speech/{key}", who, speaker, "speech",
                                   speech.subject, speech.words, speaker)
            if memory:
                memories.append(asdict(memory))
        c._journal[start:] = [["relationships", "speech", recognised, memories, c._journal[start:]]]

    def _bout(self, key, bout, start):
        # These live conclusions require both contestants to be present.
        # A walkover, a later ruling or an absent party gets no such inference.
        if bout.outcome not in ("win", "draw"):
            return
        first, second = bout.parties[:2]
        memories = []
        for who, other in ((first, second), (second, first)):
            if not self._tracking(who):
                continue
            event = "draw" if bout.outcome == "draw" else "win" if who == bout.winner else "loss"
            memory = self._observe(f"bout/{key}", who, other, event, key,
                                   bout.exchanges[-1].detail, bout.winner or first)
            if memory:
                memories.append(asdict(memory))
        self._wrap(start, memories)

    def _replay(self, details):
        c = self._session
        match details:
            case ["follow", list() as people]:
                self.follow(*people)
            case ["watch", who, dict() as data]:
                self.watch(who, Response._read(data))
            case ["unwatch", who, dict() as data, reason]:
                self.unwatch(who, Response._read(data), reason=reason)
            case ["speech", list() as recognised, _,
                  [["scene", "say", key, body, subject, words, source, to, heard, about], *_]]:
                c.scenes.say(key, body, subject, words, source=source, to=to, witnesses=heard,
                             about=about, recognised_by=recognised)
            case ["witness", _, [["bout", "exchange", *args], *_]]:
                c.bouts._replay(["exchange", *args])
            case _:
                raise ValueError("unknown relationship event")
        if _wire(c._journal[-1][1:]) != _wire(details):
            raise ValueError("the personal evidence or change of view does not match")
