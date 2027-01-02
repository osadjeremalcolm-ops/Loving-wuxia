"""Recurring, keeper-authored ambitions on the campaign's existing local clocks.

Only named participants run. Plans choose among explicit alternatives using the
current books. An unresolved turning remains a hard boundary across save/load.
"""

import json
from dataclasses import asdict, dataclass
from fractions import Fraction
from itertools import chain

from .background_adventures import ACTIONS as OUTINGS, Approach, Undertake
from .background_careers import ACTIONS as CAREERS, Rehearse, SeekBreakthrough
from .background_conflicts import ACTIONS as CONFLICTS, Petition, Provision, TakeWatch
from .background_court import (ACTIONS as COURT, Ballot, BeginWarrant, CountVotes, Recognise,
                               ReviewWarrant, ShowLetter, TableMotion, TakeSide, WriteWarrant)
from .background_diplomacy import (ACTIONS as DIPLOMACY, CommitAim, EndTreaty, InspectTreaty,
                                   Negotiate, SignTreaty, WeighReports, WithdrawAim)
from .background_military import ACTIONS as MILITARY, FieldAction, March, Muster, StandDown
from .background_works import (ACTIONS as WORKS, AwardWorks, BeginWorks, InspectWorks, PayCrew,
                               TendWorks)
from .background_cultivation import ACTIONS as CROSSINGS, Announce, Cross, Drill
from .background_exploration import ACTIONS as SEARCHES, Search, Survey
from .background_inheritance import ACTIONS as STUDIES, Interpret, Study
from .background_finance import (ACTIONS as FINANCE, Consign, Hammer, OfferBid, Repay, RetractBid,
                                 ReturnLot)
from .background_commerce import (ACTIONS as COUNTERS, ReadBoard, Reprice, SeekGoods, Shop,
                                  StockStall, WithdrawOrder)
from .background_blood import AwakenBlood
from .background_observers import (ACTIONS as OBSERVERS, CheckPassage, CountYield, ReadRuling,
                                   VisitService)
from .background_water import ACTIONS as WATER, ChannelQi, SetDraw
from .background_estates import ACTIONS as ESTATES, ClaimRight, JudgeRight, PayHouseDebt, VacateRight
from .background_family import (ACTIONS as FAMILY, AnswerFamily, CelebrateMarriage, OfferKinship,
                                OfferMarriage, RecogniseKin, SeparateMarriage, SettleHome)
from .background_heritage import (ACTIONS as HERITAGE, GrantPart, LosePart, PreservePart, ReadCopy)
from .lineages import Birth, Development, Passing
from .background_freight import ACTIONS as FREIGHT, Haul
from .background_gathering import ACTIONS as GATHERING, EatShare, Forage, ReadSign, RestoreHabitat
from .background_beasts import (ACTIONS as BEASTS, AnswerCue, BeginChange, LearnCue, MatureBeast,
                                ResolveChange, RingBell, SignalPartner)
from .background_wildlife import (ACTIONS as WILDLIFE, Migrate, PayBounty, Pounce, RecoverProof,
                                  SetRange, SightBeast)
from .ecology import Disturbance, Recover, Bloom, Weathering
from .background_groups import ACTIONS as GROUPS, Gather, Join, Leave, Scout
from .background_journey import ACTIONS as JOURNEYS, Traverse
from .background_insight import ACTIONS as INSIGHT, Reflect
from .background_production import (ACTIONS as PRODUCTION, Deliver, FinishBatch, InspectDelivery,
                                    Invest, Retool, StartBatch)
from .background_recovery import ACTIONS as RECOVERY, Recuperate, Mend
from .background_refining import ACTIONS as REFINING, Refine, Distill
from .background_news import ACTIONS as NEWS, Investigate, Relay
from .background_social import ACTIONS as SOCIAL, Overture, Respond, Support
from .background_testimony import ACTIONS as TESTIMONY, Disclose, Recount
from .background_trade import ACTIONS as TRADE, Contribute, Disburse, Purchase
from .frontiers import ACTIONS as FRONTIERS, HoldPost, OpenPost
from .geography import _fields, label
from .group_aims import ACTIONS as AIMS, Launch, Sponsor
from .group_council import ACTIONS as COUNCIL, Challenge, Back, Resolve
from .group_union import ACTIONS as UNION, Compact, Ratify, Seal
from .harvest import _count, _exact
from .intervals import Turning
from .neighbour_paths import GuildShift, HallExercise
from .sect_council import SeatElder
from .sect_estate import EstateDay
from .living_enterprise import Stewardship
from .sect_politics import WaterWatch
from .sect_roster import TakeSash


@dataclass(frozen=True, slots=True)
class Invite:
    """A particular speaker makes a local offer. The guest has their own choice."""

    guest: str
    subject: str
    words: str
    source: str
    review = True

    def __post_init__(self):
        _fields(self, required=("guest", "subject", "source"))
        label(self.words)

    def validate(self, c, body, place):
        if c.people.owner(self.guest) == c.people.owner(body):
            raise ValueError("invite a different person")

    def blocked(self, c, body, place, protected):
        try:
            listener = c.scenes._listener(self.guest, "hearing")
            if listener == c.people.owner(body) or c.atlas.position(self.guest) != place:
                return "The intended listener must be here."
        except (KeyError, ValueError):
            return "The intended listener cannot hear the offer."
        return ""

    def claims(self, c, body, place):
        return (f"person/{c.people.owner(self.guest)}",)

    def apply(self, c, body, place, key, reason):
        speaker = c.people.owner(body)
        c.social.propose(key, speaker, (speaker, c.people.owner(self.guest)), self.words)
        c.social.answer(key, speaker, "accept")
        c.scenes.say(key, body, self.subject, self.words, source=self.source, to=(self.guest,))
        return f"Offered {key} to {self.guest}. Await their answer."


Action = (Purchase | Contribute | Disburse | Provision | TakeWatch | Petition | Rehearse
          | SeekBreakthrough | Invite | Relay | Investigate | Overture | Respond | Support
          | Disclose | Recount | Gather | Join | Leave | Scout | Launch | Sponsor
          | Challenge | Back | Resolve | Compact | Ratify | Seal
          | Reflect | Refine | Distill | Mend | Recuperate | Drill | Cross | Announce
          | Search | Survey | Study | Interpret | Traverse | Approach | Undertake
          | ReadBoard | Reprice | SeekGoods | Shop | StockStall | WithdrawOrder
          | Haul | Consign | Hammer | OfferBid | Repay | RetractBid | ReturnLot
          | Deliver | FinishBatch | InspectDelivery | Invest | Retool | StartBatch
          | Ballot | BeginWarrant | CountVotes | Recognise | ReviewWarrant | ShowLetter
          | TableMotion | TakeSide | WriteWarrant | CommitAim | EndTreaty | InspectTreaty
          | Negotiate | SignTreaty | WeighReports | WithdrawAim | FieldAction | March
          | Muster | StandDown | AwardWorks | BeginWorks | InspectWorks | PayCrew | TendWorks
          | HoldPost | OpenPost | Forage | ReadSign | EatShare | RestoreHabitat
          | AnswerCue | BeginChange | LearnCue | MatureBeast | ResolveChange | RingBell
          | SignalPartner | Migrate | PayBounty | Pounce | RecoverProof | SetRange | SightBeast
          | AnswerFamily | CelebrateMarriage | OfferKinship | OfferMarriage | RecogniseKin
          | SeparateMarriage | SettleHome | ClaimRight | JudgeRight | PayHouseDebt | VacateRight
          | GrantPart | LosePart | PreservePart | ReadCopy | AwakenBlood
          | CheckPassage | CountYield | ReadRuling | VisitService | ChannelQi | SetDraw
          | GuildShift | HallExercise | EstateDay | SeatElder | WaterWatch | TakeSash | Stewardship)
_SECTS = (EstateDay, SeatElder, WaterWatch, TakeSash)
_NEIGHBOURS = (GuildShift, HallExercise)
_WORLD = (*OBSERVERS, *WATER)
_LINEAGE = (*FAMILY, *ESTATES, *HERITAGE, AwakenBlood)
_WILD = (*GATHERING, *BEASTS, *WILDLIFE)
_POLITICS = (*COURT, *DIPLOMACY, *MILITARY, *WORKS, *FRONTIERS)
_COMMERCE = (*COUNTERS, *FREIGHT, *FINANCE, *PRODUCTION)
_ADVENTURES = (*SEARCHES, *STUDIES, *JOURNEYS, *OUTINGS)
_PRACTICE = (*INSIGHT, *REFINING, *RECOVERY, *CROSSINGS)
_COLLECTIVE = (*GROUPS, *AIMS, *COUNCIL, *UNION)
_ENCOUNTERS = (*SOCIAL, *TESTIMONY)
_OPTIONS = {cls.__name__: cls for cls in (*TRADE, *CONFLICTS, *CAREERS, *NEWS,
                                          *_ENCOUNTERS, *_COLLECTIVE, *_PRACTICE, *_ADVENTURES,
                                          *_COMMERCE, *_POLITICS, *_WILD, *_LINEAGE, *_WORLD,
                                          *_NEIGHBOURS, *_SECTS, Invite, Stewardship)}


@dataclass(frozen=True, slots=True)
class Ambition:
    """Try options in preference order. Only the first choice earns target credit."""

    body: str
    place: str
    aim: str
    options: tuple[Action, ...]
    target: int | None = None
    review_after: int | None = None

    def __post_init__(self):
        _fields(self, required=("body", "place", "aim"))
        options = tuple(self.options)
        if not options or any(type(a) not in _OPTIONS.values() for a in options):
            raise ValueError("choose one or more supported actions")
        object.__setattr__(self, "options", options)
        for count in (self.target, self.review_after):
            if count is not None:
                _count(count)

    def _record(self):
        data = asdict(self)
        data["options"] = [[type(a).__name__, asdict(a)] for a in self.options]
        return data

    @classmethod
    def _read(cls, record):
        fields = dict(record)
        fields["options"] = tuple(_OPTIONS[name](**data) for name, data in fields["options"])
        return cls(**fields)


@dataclass(frozen=True, slots=True)
class Revision:
    when: Fraction
    owner: str
    ambition: Ambition
    reason: str
    contacts: tuple[str | None, ...]


@dataclass(frozen=True, slots=True)
class Choice:
    index: int | None
    action: Action | Bloom | Disturbance | Recover | Weathering | Birth | Development | Passing | None
    obstacles: tuple[str, ...]
    claims: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class Decision:
    key: str
    event: str
    when: Fraction
    local: Fraction
    revision: int
    choice: Choice
    outcome: str
    reason: str
    successes: int
    stalled: int
    review: str | None


@dataclass(frozen=True, slots=True)
class Appointment:
    key: str
    owner: str | None
    aim: str
    world: str
    at: Fraction
    projected: Fraction
    review: str | None


@dataclass(frozen=True, slots=True)
class Batch:
    reason: str
    when: Fraction
    decisions: tuple[Decision, ...]
    due: tuple[str, ...]
    reassess: tuple[str, ...] = ()
    disputed: tuple[str, ...] = ()
    reminders: tuple[str, ...] = ()


def _contact(action):
    for name in ("guest", "tutor", "seller"):
        if body := getattr(action, name, ""):
            return body
    return None


def _wire(data):
    return json.dumps(data, default=str, sort_keys=True, ensure_ascii=False)


class Background:
    def __init__(self, session):
        self._session = session
        self._protected = set()
        self._plans = {}
        self._decisions = {}
        self._last_present = {}
        self._cleared = None

    def _log(self, first, *details):
        # One undo/replay boundary covers the decision and every resulting entry.
        journal = self._session._journal
        family = "background"
        if details[0] in ("plan", "revise"):
            actions = self._plans[details[1]][-1].ambition.options
            if any(type(a) is Stewardship for a in actions):
                family = "enterprise"
            elif any(type(a) in _SECTS for a in actions):
                family = "sect_action"
            elif any(type(a) in _NEIGHBOURS for a in actions):
                family = "neighbour_action"
            elif any(type(a) in _WORLD for a in actions):
                family = "world_action"
            elif any(type(a) in _LINEAGE for a in actions):
                family = "family"
            elif any(type(a) in _WILD for a in actions):
                family = "wildlife"
            elif any(type(a) in _POLITICS for a in actions):
                family = "statecraft"
            elif any(type(a) in _COMMERCE for a in actions):
                family = "trade"
            elif any(type(a) in _ADVENTURES for a in actions):
                family = "excursion"
            elif any(type(a) in _PRACTICE for a in actions):
                family = "practice"
            elif any(type(a) in _COLLECTIVE for a in actions):
                family = "associations"
            elif any(type(a) in _ENCOUNTERS for a in actions):
                family = "encounters"
            elif any(type(a) in NEWS for a in actions):
                family = "news"
        journal[first:] = [[family, *details, journal[first:]]]

    def protect(self, *people):
        """Reserve additional protagonists, including all their present and future bodies."""
        c = self._session
        keys = tuple(map(label, people))
        if not keys:
            raise ValueError("name the people who retain control")
        for person in keys:
            c.people.person(person)
        self._protected.update(keys)
        self._log(len(c._journal), "protect", keys)

    def protected(self):
        c = self._session
        people = self._protected.copy()
        if active := c.turns.current():
            people.add(c.turns.get(active).person)
        if span := c.intervals.current():
            people.add(span.person)
        if c.scenes._stops:
            people.add(c.scenes._stops[-1][1])
        return frozenset(people)

    def agenda(self, *, owner=None, place=None):
        """Keeper view of active plans and unanswered reviews under today's clock rates."""
        c, rows = self._session, []
        rates = c._rates()
        for key, changes in self._plans.items():
            row = changes[-1]
            if owner is not None and row.owner != owner:
                continue
            if place is not None and row.ambition.place != place:
                continue
            world = c.intervals.get(key).world
            decisions = self._decisions[key]
            review = decisions[-1].review if decisions else None
            if review and c.intervals.next_at(review) is None:
                review = None
            at = c.intervals.next_at(review or key)
            if at is not None:
                delay = max(Fraction(), at - c.reading(world)) / rates[world]
                aim = c.intervals.get(review).cause if review else row.ambition.aim
                rows.append(Appointment(key, row.owner, aim, world, at, c.now + delay, review))
        if owner is None:
            changes = ((k, p, c.wilds.member(p.member).place) for k, p in c.ecology._plans.items())
            lives = ((k, p, p.place) for k, p in c.lineages._plans.items())
            for key, process, site in chain(changes, lives):
                if place is not None and site != place:
                    continue
                world = c.intervals.get(key).world
                history = self._decisions[key]
                review = history[-1].review if history else None
                if review and c.intervals.next_at(review) is None:
                    review = None
                at = c.intervals.next_at(review or key)
                if at is not None:
                    delay = max(Fraction(), at - c.reading(world)) / rates[world]
                    rows.append(Appointment(key, None, process.reason, world, at, c.now + delay, review))
        return tuple(sorted(rows, key=lambda x: (x.projected, x.key)))

    def revisions(self, key):
        return tuple(self._plans[label(key)])

    def history(self, key):
        return tuple(self._decisions[label(key)])

    def _revision(self, ambition, reason):
        c = self._session
        if type(ambition) is not Ambition:
            raise TypeError("supply an ambition")
        owner = c.people.owner(ambition.body)
        if owner in self.protected():
            raise ValueError("this person retains their decisions")
        contacts = []
        for action in ambition.options:
            action.validate(c, ambition.body, ambition.place)
            other = _contact(action)
            contacts.append(c.people.owner(other) if other else None)
        return Revision(c.now, owner, ambition, label(reason), tuple(contacts))

    def plan(self, key, ambition, *, first, reason, period=None, through=None):
        """First date and optional recurrence are absolute/local to the named site."""
        c, key = self._session, label(key)
        row = self._revision(ambition, reason)
        world = c.atlas.place(ambition.place).world
        turning = Turning(world, first, ambition.aim, "Which course remains open?", period, through)
        start = len(c._journal)
        c.intervals.schedule(key, turning)
        self._plans[key] = [row]
        self._decisions[key] = []
        self._log(start, "plan", key, ambition._record(), turning.at, turning.period,
                  turning.through, row.reason, row.owner, row.contacts)
        return row

    def revise(self, key, ambition, *, reason):
        """Change priorities for an outstanding plan. Preserve its dates and prior history."""
        c, key = self._session, label(key)
        if key in c.personality._goals:
            raise ValueError("revise these goals together through personality.revise")
        return self._revise(key, ambition, reason=reason)

    def _revise(self, key, ambition, *, reason):
        c = self._session
        old = self._plans[key][-1]
        if c.intervals.next_at(key) is None:
            raise ValueError("the plan has ended")
        row = self._revision(ambition, reason)
        if (row.owner, ambition.body, ambition.place) != (
                old.owner, old.ambition.body, old.ambition.place):
            raise ValueError("use a new plan after a change of actor or site")
        c.simulation._revision(key, row)
        self._plans[key].append(row)
        self._log(len(c._journal), "revise", key, ambition._record(), row.reason,
                  row.owner, row.contacts)
        return row

    def _clock(self, key):
        c = self._session
        if key in c.ecology._plans:
            return c.ecology
        if key in c.lineages._plans:
            return c.lineages
        return None

    def cancel(self, key, *, reason):
        key = label(key)
        if key not in self._plans and not self._clock(key):
            raise KeyError(key)
        start = len(self._session._journal)
        self._session.intervals.withdraw(key, reason=reason)
        self._log(start, "cancel", key, label(reason))

    def _unavailable(self, row, protected):
        c, a = self._session, row.ambition
        if row.owner in protected:
            return "This person retains their decisions."
        try:
            if c.people.owner(a.body) != row.owner:
                return "This body has a different owner."
            c.harvest._present(a.body, a.place)
        except (KeyError, ValueError):
            return "The actor cannot act here in this body."
        world = c.atlas.place(a.place).world
        now = c.reading(world)
        if any(book.busy(row.owner, world, now, now + 1)
               for book in (c.calendar, c.forces, c.rosters, c.districts)):
            return "Another obligation or recovery occupies this person."
        return ""

    def preview(self, key):
        """What would happen here and now? Never step time or reserve resources."""
        key = label(key)
        if clock := self._clock(key):
            event = f"activity/{key}/{len(self._session.intervals._outcomes[key]) + 1}"
            issue, claims = clock._preview(key, event)
            if issue:
                return Choice(None, None, (issue,), claims)
            return Choice(0, clock.get(key).change, (), claims)
        if key in self._session.personality._goals:
            return self._session.personality.consider(key).choice
        row = self._plans[key][-1]
        protected = self.protected()
        if issue := self._unavailable(row, protected) or self._session.simulation._guard(key):
            return Choice(None, None, (issue,), ())
        return self._choose(row, protected, range(len(row.ambition.options)), key=key)

    def _choose(self, row, protected, indexes, *, key):
        c, a = self._session, row.ambition
        claims = {f"person/{row.owner}"}
        obstacles = []
        for i in indexes:
            action = a.options[i]
            body = _contact(action)
            if body and c.people._owners.get(body) != row.contacts[i]:
                obstacles.append("The intended participant has lost or left this body.")
                continue
            # Even an unavailable first choice can change when another plan pays
            # a supplier or spends from the same purse at this exact instant.
            if hasattr(action, "claims"):
                claims.update(action.claims(c, a.body, a.place))
            if (isinstance(action, (_ADVENTURES + _COMMERCE + _POLITICS + _WILD + _LINEAGE
                                    + _WORLD + _NEIGHBOURS + _SECTS))
                    or key in c.simulation._started):
                world = c.atlas.place(a.place).world
                task = (c.adventures.method(action.lead, action.method)
                        if isinstance(action, Undertake) else action)
                if c.reading(world) - c.history.reading_at(world, row.when) < getattr(task, "minutes", 0):
                    obstacles.append("The full activity must follow the decision to pursue it.")
                    continue
            if body and (issue := c.neighbours.obstacle(key, a.place, a.body, body)):
                obstacles.append(issue)
                continue
            if issue := action.blocked(c, a.body, a.place, protected):
                obstacles.append(issue)
                continue
            return Choice(i, action, tuple(obstacles), tuple(sorted(claims)))
        return Choice(None, None, tuple(obstacles), tuple(sorted(claims)))

    def _progress(self, key, *, primary, stalled_now):
        decisions = self._decisions[key]
        successes = stalled = 0
        if decisions and decisions[-1].revision == len(self._plans[key]):
            successes, stalled = decisions[-1].successes, decisions[-1].stalled
        return successes + primary, stalled + 1 if stalled_now else 0

    def _credit(self, action):
        """A failed crossing or missed repetition cannot fulfil an attainment goal."""
        if isinstance(action, Cross):
            finding = action.finding(self._session)
            return bool(finding and finding.outcome == "success")
        if isinstance(action, Drill):
            return action.held
        if isinstance(action, (*OUTINGS, Haul, FinishBatch, FieldAction, Pounce,
                               LearnCue, AnswerCue, ResolveChange, AwakenBlood)):
            return action.succeeds(self._session)
        return True

    def _needs_answer(self, action):
        if isinstance(action, Cross):
            return action.finding(self._session) is None
        if isinstance(action, Relay):
            return self._session.people.owner(action.guest) in self.protected()
        if isinstance(action, Approach):
            return bool(action.question and action.succeeds(self._session))
        return getattr(action, "review", False)

    def _reserved(self, row, index, protected):
        """Reserved consent is not evidence of an in-world refusal."""
        c, a = self._session, row.ambition
        action = a.options[index]
        if hasattr(action, "reserved"):
            return action.reserved(c, protected)
        if isinstance(action, Shop):
            return bool(action._choice(c, a.body, a.place, frozenset())
                        and not action._choice(c, a.body, a.place, protected))
        if isinstance(action, Scout):
            choice = action._select(c, a.body, a.place, frozenset())
            return bool(choice and c.people.owner(choice.guest) in protected)
        if isinstance(action, (Purchase, Rehearse, Mend, Announce, *_ENCOUNTERS, *_COLLECTIVE)):
            return row.contacts[index] in protected
        if isinstance(action, Contribute):
            return action.fund in protected
        if isinstance(action, Disburse):
            bill = c.districts.bill(action.bill)
            return bill.fund in protected or bill.recipient in protected
        if isinstance(action, Provision):
            return bool(protected.intersection(c.forces.present(action.command, a.place)))
        return False

    def _check_keys(self, action, event, review):
        c = self._session
        if review and review in c.intervals._turnings:
            raise ValueError("a turning already uses the review key")
        if isinstance(action, (Purchase, Shop)):
            c.harvest._new(event)
        if isinstance(action, GuildShift) and event in c.professions._records:
            raise ValueError("a portfolio already uses this lesson key")
        if isinstance(action, (Rehearse, GuildShift)):
            if f"background/lesson/{event}" in c.calendar._versions:
                raise ValueError("a routine already uses the lesson key")
        if isinstance(action, Reflect) and f"background/reflection/{event}" in c.calendar._versions:
            raise ValueError("a routine already uses the reflection key")
        if isinstance(action, (Invite, Relay, Overture, Respond, Recount, Gather, Join, Scout, Announce,
                               Negotiate)):
            c.scenes.unused(event)
        if isinstance(action, (Invite, Overture, Gather, Scout, Compact)) and event in c.social._proposals:
            raise ValueError("the invitation already exists")
        if isinstance(action, (SeekBreakthrough, Cross)):
            if event in c.progression._attempts or f"crossing/{event}" in c.social._proposals:
                raise ValueError("the crossing key is taken")
        if isinstance(action, Petition) and event in c.courts._motions:
            raise ValueError("the motion key is taken")

    def act(self, key, *, reason):
        """Give one due ambition precedence by a keeper's explicit, recorded ruling."""
        c, key, reason = self._session, label(key), label(reason)
        span = c.intervals._active()
        if (c.reading(span.world) <= span.until
                and c.intervals.next_at(key) == c.reading(c.intervals.get(key).world)):
            c.reserves._share()
        return self._act(key, reason)

    def _occur(self, key, priority, now, clock):
        """One dated world or life event, sharing the normal decision limit."""
        c = self._session
        process = clock.get(key)
        choice = self.preview(key)
        number = len(c.intervals._outcomes[key]) + 1
        event = f"activity/{key}/{number}"
        previous = self._decisions[key]
        changed = choice.action is not None
        successes = (previous[-1].successes if previous else 0) + changed
        stalled = 0 if changed else (previous[-1].stalled if previous else 0) + 1
        review = f"review/{key}/{number}" if process.review and changed else None
        self._check_keys(choice.action, event, review)
        start = len(c._journal)
        before = c.simulation._capture(key)
        outcome = (choice.action.apply(clock, process, event) if changed
                   else " ".join(choice.obstacles))
        c.intervals.resolve(key, outcome)
        if review:
            c.intervals.schedule(review, Turning(c.intervals.get(key).world, now,
                                                 process.reason, outcome))
        decision = Decision(key, event, c.now, now, 1, choice, outcome,
                            priority or process.reason, successes, stalled, review)
        previous.append(decision)
        receipt = asdict(decision)
        c.simulation._finish(decision, before, changed, receipt)
        self._log(start, "act", key, priority, receipt)
        self._cleared = None
        return decision

    def _act(self, key, priority):
        c = self._session
        span = c.intervals._active()
        world = c.intervals.get(key).world
        now = c.reading(world)
        if ((span.paused and priority is None) or c.reading(span.world) > span.until
                or c.intervals.next_at(key) != now):
            raise ValueError("act at the due instant of an authorised interval")
        if priority is None:
            due = c.intervals.due()
            if (key != due[0] or self._stop(due) or self._disputes(due)):
                raise ValueError("a ruling is needed before automatic action")
        if clock := self._clock(key):
            return self._occur(key, priority, now, clock)
        row = self._plans[key][-1]
        a = row.ambition
        reflection = c.personality.consider(key) if key in c.personality._goals else None
        choice = reflection.choice if reflection else self.preview(key)
        number = len(c.intervals._outcomes[key]) + 1
        event = f"activity/{key}/{number}"
        # A personal goal has its own first choice, independent of its position
        # among the other goals. Ordinary ordered plans retain their old format.
        earned = self._credit(choice.action)
        needs_answer = self._needs_answer(choice.action)
        primary = reflection.primary if reflection else choice.index == 0 and earned
        blocked = ((choice.action is None and (not reflection or bool(reflection.setbacks)))
                   or (not earned and not needs_answer))
        successes, stalled = self._progress(key, primary=primary, stalled_now=blocked)
        completed = reflection.finished if reflection else successes == a.target
        review = None
        if needs_answer or (stalled and a.review_after and stalled % a.review_after == 0):
            review = f"review/{key}/{number}"
        self._check_keys(choice.action, event, review)
        reason = row.reason if priority is None else priority
        start = len(c._journal)
        memories = []
        before = c.simulation._capture(key)
        if choice.action is None:
            outcome = " ".join(choice.obstacles)
        else:
            observed = choice.action
            if isinstance(observed, Shop):
                # Resolve the contact before the purchase consumes the offer.
                _, observed = observed._choice(c, a.body, a.place, self.protected())
            outcome = choice.action.apply(c, a.body, a.place, event, reason)
            if isinstance(choice.action, Rehearse):
                c.cultivation._worked(choice.action.course, a.body, a.place, earned)
            # Instantaneous exchanges also establish where someone still was.
            self._last_present[row.owner] = c.now
            if contact := row.contacts[choice.index]:
                self._last_present[contact] = c.now
            if isinstance(choice.action, Shop):
                self._last_present[c.people.owner(observed.seller)] = c.now
            memories = c.relationships._after(observed, a.body, event)
        c.intervals.resolve(key, outcome)
        if review:
            aim = reflection.aim if reflection and reflection.aim else a.aim
            c.intervals.schedule(review, Turning(world, now, aim, outcome))
        stop = completed or (needs_answer and reflection is None)
        if stop and c.intervals.next_at(key) is not None:
            met = completed and not (reflection and needs_answer)
            c.intervals.withdraw(key, reason="Target met." if met else "Await a fresh decision.")
        decision = Decision(key, event, c.now, now, len(self._plans[key]), choice, outcome,
                            reason, successes, stalled, review)
        self._decisions[key].append(decision)
        receipt = asdict(decision)
        if memories:
            receipt["relationships"] = memories
        if reflection:
            c.personality._remember(key, event, reflection, needs_answer)
            receipt["reflection"] = asdict(reflection)
            del receipt["reflection"]["choice"]  # Stored once on the decision.
        c.simulation._finish(decision, before, earned, receipt)
        self._log(start, "act", key, priority, receipt)
        # Every remaining claim in this tie was disjoint. A new entry (including
        # a manual ruling) or a changed due set invalidates that fact. Recheck
        # each action itself against the live books even on a cleared tie.
        self._cleared = (len(c._journal), due[1:]) if priority is None else None
        return decision

    def _stop(self, due):
        c = self._session
        if any(c.intervals.next_at(k) < c.reading(c.intervals.get(k).world) for k in due):
            return "overdue"
        if any(k not in self._plans and not self._clock(k) for k in due):
            return "question"
        return ""

    def _disputes(self, due):
        if len(due) < 2 or self._cleared == (len(self._session._journal), due):
            return ()
        seen, readers, shared = set(), set(), set()
        journeys, barriers = set(), set()
        for key in due:
            choice = self.preview(key)
            # A flock may respond to one sign together. A simultaneous
            # change to that sign or its source still needs an ordering.
            reads = {k[5:] for k in choice.claims if k.startswith("read/")}
            writes = {k for k in choice.claims if not k.startswith("read/")}
            if isinstance(choice.action, Study):
                legacy = choice.action.legacy
                reads.add(f"legacy-part/{len(legacy)}/{legacy}/{choice.action.part}")
            shared.update(seen & (reads | writes), readers & writes)
            readers.update(reads)
            seen.update(writes)
            # An arriving traveller and a change to the road need ordering.
            # Two independent walkers still share an unlimited road freely.
            if isinstance(choice.action, Traverse):
                journeys.add(f"route/{choice.action.route}")
            if isinstance(choice.action, (*FRONTIERS, Disturbance, Recover, RestoreHabitat)):
                barriers.update(k for k in choice.claims if k.startswith("route/"))
        return tuple(sorted(shared | (journeys & barriers)))

    def run(self, *, watch=(), limit=256):
        """Process authorised time up to the first question, conflict, forecast or cap."""
        _count(limit)
        c, decisions = self._session, []
        if isinstance(watch, str):
            raise TypeError("give a collection of bodies to watch")
        watch = tuple(watch)
        if c.turns._span:
            bound = c.turns.get(c.turns.current()).watch
            watch += tuple(body for body in bound if body not in watch)
        while True:
            span = c.intervals._active()
            due = c.intervals.due()
            if span.paused:
                return Batch("paused", c.now, tuple(decisions), due)
            if c.reading(span.world) > span.until:
                raise ValueError("the authorised interval has passed")
            if reason := self._stop(due):
                return Batch(reason, c.now, tuple(decisions), due)
            at_cap = len(decisions) >= limit
            # Project from the original clock again after every change of rate.
            alarm = c.continuity._delay(span.person)
            checking = bool(c.adventures._waiting or c.ecology._links or c.turns._span
                            or alarm is not None)
            point = c.history.review(watch=watch, proceed=not at_cap and not checking)
            c.reserves._share()
            if point.reassess and point.boundary.when == c.now:
                return Batch("lifespan", c.now, tuple(decisions), c.intervals.due(), point.reassess)
            if checking:
                if c.ecology.refresh() or c.adventures.refresh():
                    # A new visible sign can be a question at this same instant.
                    continue
                # A reminder costs no NPC decision. Once the instant is settled
                # it must still ring if the last decision used the whole batch.
                if alarm == 0 and not due:
                    reason = "endpoint" if c.reading(span.world) == span.until else "reminder"
                    return Batch(reason, c.now, tuple(decisions), (), reminders=c.continuity._ring())
                if point.boundary.duration and not at_cap:
                    delay = c.ecology._delay(c.adventures._delay(point.boundary.duration))
                    if alarm is not None:
                        delay = min(delay, alarm)
                    until = c.reading(span.world) + delay * c._rates()[span.world]
                    if c.turns._span:
                        if not c.turns._advance(until):
                            return Batch("depleted", c.now, tuple(decisions), due)
                    else:
                        c.intervals.step(until=until)
                    continue
            if point.boundary.duration and not at_cap:
                continue
            if not due and c.reading(span.world) == span.until:
                return Batch("endpoint", c.now, tuple(decisions), ())
            if at_cap:
                return Batch("limit", c.now, tuple(decisions), due)
            if disputed := self._disputes(due):
                return Batch("conflict", c.now, tuple(decisions), due, disputed=disputed)
            decisions.append(self._act(due[0], None))

    def _replay(self, details):
        match details:
            case ["protect", list() as people, _]:
                self.protect(*people)
            case ["plan", key, dict() as record, first, period, through, reason, _, _, _]:
                self.plan(key, Ambition._read(record), first=_exact(first),
                          period=_exact(period), through=_exact(through), reason=reason)
            case ["revise", key, dict() as record, reason, _, _, _]:
                self.revise(key, Ambition._read(record), reason=reason)
            case ["cancel", key, reason, _]:
                self.cancel(key, reason=reason)
            case ["act", key, priority, _, _]:
                self._act(label(key), None if priority is None else label(priority))
            case _:
                raise ValueError("unknown background event")
        if _wire(self._session._journal[-1][1:]) != _wire(details):
            raise ValueError("the recorded decision or its consequences disagree with the books")
