"""Continue a particular invitation at the instant when the player heard it."""

from dataclasses import asdict, dataclass
from fractions import Fraction

from .background import Invite, Relay, _wire
from .geography import label
from .training import _distinct


@dataclass(frozen=True, slots=True)
class Pending:
    """Keeper reference. Speaker and guest are bodies, not public names."""

    review: str
    plan: str
    event: str
    speaker: str
    guest: str
    subject: str
    words: str
    source: str


@dataclass(frozen=True, slots=True)
class Reply:
    when: Fraction
    review: str
    event: str
    line: str
    body: str
    person: str
    decision: str
    words: str
    source: str
    witnesses: tuple[str, ...]
    recognised_by: tuple[str, ...]


class Requests:
    def __init__(self, session):
        self._session = session
        self._history = {}
        self._lines = {}
        self._frames = {}
        self._clarifications = {}

    def history(self, review):
        """The player's side of this exchange, including questions left open."""
        return tuple(self._history.get(label(review), ()))

    def by_line(self, key):
        return self._lines[label(key)]

    def current(self, key):
        """A withdrawal or a later answer permanently supersedes this particular reply."""
        row = self.by_line(key)
        answers = self._session.social.answers(row.event)
        return (row.decision != "ask" and len(answers) == 2
                and answers[-1].person == row.person and answers[-1].decision == row.decision)

    def _check(self, review):
        c = self._session
        span = c.intervals._active()
        if not review.startswith("review/"):
            raise ValueError("select an invitation review")
        plan, _, _ = review[len("review/"):].rpartition("/")
        rows = c.background._decisions.get(plan)
        if not rows or rows[-1].review != review or not isinstance(rows[-1].choice.action, Invite):
            raise ValueError("this review is not a spoken invitation")
        d = rows[-1]
        action = d.choice.action
        guest = action.guest
        revision = c.background._plans[plan][d.revision - 1]
        speaker = revision.ambition.body
        sender, player = revision.owner, span.person
        if (d.when != c.now or c.intervals.next_at(review) != d.local
                or c.reading(c.intervals.get(review).world) != d.local):
            raise ValueError("the invitation is closed or no longer due at this instant")
        if (span.body != guest or revision.contacts[d.choice.index] != player
                or c.people.owner(guest) != player or c.people.owner(speaker) != sender):
            raise ValueError("the same participants must be present in the original bodies")
        offer = c.social.proposal(d.event)
        answers = c.social.answers(d.event)
        if (offer.proposer != sender or offer.participants != (sender, player)
                or offer.terms != label(action.words) or len(answers) != 1
                or answers[0].person != sender or answers[0].decision != "accept"):
            raise ValueError("the proposal has already been answered or withdrawn")
        line = c.scenes.speech(d.event)
        if ((line.body, line.to, line.subject, line.words, line.source, line.place)
                != (speaker, (guest,), action.subject, action.words, action.source,
                    revision.ambition.place)):
            raise ValueError("the exchange no longer matches this invitation")
        c.harvest._present(guest, line.place)
        if c.atlas.position(speaker) != line.place:
            raise ValueError("the speaker is no longer here")
        c.scenes._listener(speaker, "hearing")
        return Pending(review, plan, d.event, speaker, guest, line.subject, line.words, line.source), d

    def pending(self):
        """Only invitations the current player can answer here, never every due decision."""
        c = self._session
        if c.intervals.current() is None:
            return ()
        offers = []
        for key in c.intervals.due():
            if key.startswith("review/"):
                try:
                    offer, _ = self._check(key)
                except (ValueError, KeyError):
                    continue
                offers.append(offer)
        return tuple(offers)

    def reply(self, review, body, decision, words, *, source, witnesses=(), recognised_by=()):
        """Speak as the guest. Consent is explicit, separate from any promised performance."""
        c = self._session
        review, body, source = map(label, (review, body, source))
        label(words)  # Keep the line exactly as spoken.
        if decision not in ("ask", "accept", "decline"):
            raise ValueError("ask without deciding, accept the exact terms, or decline")
        offer, original = self._check(review)
        if body != offer.guest:
            raise ValueError("only the invited body can answer")
        witnesses, recognised_by = _distinct(witnesses), _distinct(recognised_by)
        person = c.people.owner(body)
        if any(c.people.owner(other) == person for other in witnesses):
            raise ValueError("the speaker is not their own witness")
        line = f"reply/{offer.event}/{len(self._history.get(review, ())) + 1}"
        row = Reply(c.now, review, offer.event, line, body, person, decision, words, source,
                    witnesses, recognised_by)
        start = len(c._journal)
        before = c.simulation._capture(offer.plan)
        # Scenes checks the complete audience and the speech key before writing.
        c.scenes.say(line, body, offer.subject, words, source=source, to=(offer.speaker,),
                     witnesses=witnesses, recognised_by=recognised_by)
        self._history.setdefault(review, []).append(row)
        self._lines[line] = row
        receipt = asdict(row)
        if decision != "ask":
            c.social.answer(offer.event, person, decision)
            result = "accepted" if decision == "accept" else "declined"
            speaker = c.people.owner(offer.speaker)
            if speaker in recognised_by:
                memory = c.relationships._observe(
                    f"speech/{line}", speaker, person, result, offer.subject, words, person)
                if memory:
                    receipt["reaction"] = asdict(memory)
            c.intervals.resolve(review, f"{person} {result} {offer.event}.")
            c.simulation._match(original, before, (result,), line, receipt)
        for other in (body, offer.speaker, *witnesses):
            c.background._last_present[c.people.owner(other)] = c.now
        c._journal[start:] = [["requests", "reply", receipt, c._journal[start:]]]
        return row

    def frame(self, plan, moment):
        """Prepare public narration for delivery of one specific invitation or relay."""
        c = self._session
        plan, moment = label(plan), label(moment)
        if plan in self._frames:
            raise ValueError("this plan already has a scene")
        if plan in c.background._plans:
            row = c.background.revisions(plan)[-1]
        else:
            row = c.simulation.get(plan)
        job = getattr(row, "ambition", None)
        if (not job or len(job.options) != 1 or not isinstance(job.options[0], (Invite, Relay))):
            raise ValueError("frame a single invitation or relay")
        self._frames[plan] = (job, row.owner, row.contacts, moment)
        c._journal.append(["requests", "frame", plan, moment])

    def _moment(self, decision):
        c = self._session
        activation = c.simulation._started.get(decision.key)
        frame = self._frames.get(decision.key)
        if frame is None and activation:
            frame = self._frames.get(activation.rule)
        if frame:
            row = c.background._plans[decision.key][decision.revision - 1]
            if (row.ambition, row.owner, row.contacts) == frame[:3]:
                return frame[-1]
        return "Someone has a question for you." if isinstance(decision.choice.action, Invite) else (
            "A message reaches you.")

    def _view(self):
        c = self._session
        span = c.intervals._active()
        still = c.scenes.resume(span.person)
        if c.scenes.body() != span.body or c.people.owner(span.body) != span.person:
            raise ValueError("return to the body that began the watch")
        return span, still

    def _displayed(self):
        span, still = self._view()
        for offer in self.pending():
            rows = self.history(offer.review)
            key = rows[-1].line if rows else offer.event
            key = self._clarifications.get(key, key)
            if still.last is self._session.scenes._receipts[key, span.person]:
                return span, still, offer
        raise ValueError("show the exact open invitation before answering it")

    def clarify(self, words):
        """GM speech in answer to the latest question. The original terms remain in force."""
        c = self._session
        span, still, offer = self._displayed()
        self._clarify(offer, words)
        return c.scenes.pause(span.body, f"Original offer · {offer.words}", location=still.location,
                              last=offer.subject, awaiting="What do you say or do?")

    def _clarify(self, offer, words):
        c = self._session
        rows = self.history(offer.review)
        if not rows or rows[-1].line in self._clarifications:
            raise ValueError("the guest must ask a question before a clarification")
        question = rows[-1].line
        if c.people.owner(offer.speaker) in c.background.protected():
            raise ValueError("the original speaker retains their own decisions")
        key = f"clarification/{question}"
        start = len(c._journal)
        c.scenes.say(key, offer.speaker, offer.subject, words, source=offer.source,
                     to=(offer.guest,))
        self._clarifications[question] = key
        c._journal[start:] = [["requests", "clarify", question, words, c._journal[start:]]]

    def turn(self, decision, words, *, source="You", advance=False):
        """Answer only the offer on display. Leave a new player-facing stopping point."""
        if type(advance) is not bool or (advance and decision == "ask"):
            raise ValueError("keep the watch at the question until an explicit decision")
        c = self._session
        span, still, offer = self._displayed()
        others = tuple(k for k in c.intervals.due() if k != offer.review)
        if advance and (span.paused or (not c.turns.current() and c.reading(span.world) >= span.until)
                        or c.background._stop(others)):
            raise ValueError("answer without advancing at a pause, endpoint or tied invitation")
        self.reply(offer.review, span.body, decision, words, source=source)
        if decision == "ask":
            moment = f"{offer.source} — {offer.words}"
            awaiting = "The offer is still open. What do you say or do?"
        else:
            moment = "You accept the offer." if decision == "accept" else "You decline the offer."
            awaiting = "What do you do next?"
        stop = c.scenes.pause(span.body, moment, location=still.location, last=offer.subject,
                              awaiting=awaiting)
        return self.play_on() if advance else stop

    def play_on(self, *, limit=256):
        """Continue only the authorised watch. Never print a private decision or priority."""
        c = self._session
        if self.pending():
            raise ValueError("the player still has an open invitation")
        if active := c.turns.current():
            return c.turns.play(active, limit=limit)
        span, still = self._view()
        # The last instant can have more work than fits in a single batch.
        # Finish only what is due there, without authorising another minute.
        now, due = c.reading(span.world), c.intervals.due()
        if (span.paused or now > span.until
                or (now == span.until and not due and c.continuity._delay(span.person) != 0)):
            raise ValueError("this watch is paused or has reached its end")
        if c.background._stop(due):
            raise ValueError("the current turning needs a ruling before the watch can continue")
        cut = c.recap.mark(span.person)
        batch = c.background.run(limit=limit)
        incoming = c.recap.observer(span.person, cut)
        if batch.reason == "question" and batch.decisions and incoming:
            d = batch.decisions[-1]
            a = d.choice.action
            if (d.review in batch.due and isinstance(a, (Invite, Relay)) and a.guest == span.body
                    and c.scenes._receipts.get((d.event, span.person)) is incoming[-1]):
                return c.scenes.pause(span.body, self._moment(d), location=still.location,
                                      last=a.subject, awaiting="What do you say or do?")
        if batch.reason == "endpoint":
            moment = "The time you set aside has passed."
        elif batch.reason == "limit":
            moment = "The watch is still in progress."
        elif batch.reason == "reminder":
            moment = "You can continue this watch from here."
        else:
            moment = "The watch pauses here for the game master."
        if batch.reminders:
            moment = "\n".join((*batch.reminders, moment))
        return c.scenes.pause(span.body, moment, location=still.location,
                              last=incoming[-1].subject if incoming else None,
                              awaiting="What do you do next?")

    def _replay(self, details):
        match details:
            case ["clarify", _, words, list()]:
                _, _, offer = self._displayed()
                self._clarify(offer, words)
            case ["frame", plan, moment]:
                self.frame(plan, moment)
            case ["reply", dict() as record, list()]:
                self.reply(record["review"], record["body"], record["decision"], record["words"],
                           source=record["source"], witnesses=record["witnesses"],
                           recognised_by=record["recognised_by"])
            case _:
                raise ValueError("unknown exchange")
        if _wire(self._session._journal[-1][1:]) != _wire(details):
            raise ValueError("reply or consequences differ from the original exchange")
