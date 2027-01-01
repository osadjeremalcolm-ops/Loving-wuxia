"""XIII.7, 14–17. Follow one life, its range, encounters and physical evidence."""

from dataclasses import KW_ONLY, dataclass, replace

from .background_journey import Traverse
from .background_news import _check
from .background_social import _Pair
from .background_trade import _purse
from .geography import _fields
from .harvest import _count
from .hunts import Lure
from .training import _distinct


def _animal(c, body):
    if c.people.owner(body) != body:
        raise ValueError("choose the beast's own primary body")
    c.beasts.get(body)


def _range(action):
    _fields(action, required=("tenure",))
    object.__setattr__(action, "habits", _distinct(action.habits))
    if type(action.seeking) is not bool:
        raise TypeError("specify whether this beast is hunting")


def _track(c, animal, area, action, reason):
    c.hunts.track(animal, area, action.tenure, habits=action.habits,
                  seeking=action.seeking, reason=reason)
    c.tell(animal, f"range/{animal}", area, action.tenure)


@dataclass(frozen=True, slots=True, kw_only=True)
class Migrate(Traverse):
    """Take one real leg and adopt a new range. Check the motive at the start.

    A pressure that clears during the trip can still have caused the move.
    A shortage uses the latest established count, never an unrecorded yield.
    """

    member: str = ""
    pressure: str = ""
    shortage: str = ""
    grade: str = ""
    minimum: int = 1
    tenure: str = "visitor"
    habits: tuple[str, ...] = ()
    seeking: bool = False

    def __post_init__(self):
        Traverse.__post_init__(self)
        _range(self)
        _count(self.minimum)
        if self.member != "" or self.pressure != "":
            _fields(self, required=("member",))
        if self.pressure != "":
            _fields(self, required=("pressure",))
        if self.shortage != "" or self.grade != "" or self.minimum != 1:
            _fields(self, required=("shortage", "grade"))

    def validate(self, c, body, place):
        Traverse.validate(self, c, body, place)
        _animal(c, body)
        if self.member and c.wilds.member(self.member).place != place:
            raise ValueError("use the disturbance in this animal's local habitat")
        if self.shortage:
            source = c.wilds.source(self.shortage)
            if c.wilds.member(source.member).place != place:
                raise ValueError("the source must be at the start of the journey")

    def claims(self, c, body, place):
        yield from Traverse.claims(self, c, body, place)
        if self.member:
            yield f"read/habitat/{self.member}"
        if self.shortage:
            yield f"read/wild/{self.shortage}"

    def _motive(self, c):
        origin = c.atlas.route(self.route).origin
        start = c.reading(c.atlas.place(origin).world) - self.minutes
        if self.member:
            if not any(p.member == self.member and (not self.pressure or k == self.pressure)
                       and p.local_start <= start and (p.local_end is None or start < p.local_end)
                       for k, p in c.wilds._pressures.items()):
                return False
        if self.shortage:
            yields = c.wilds.history(self.shortage)
            if (not yields or (self.shortage, self.grade) not in c.wilds._grade_since
                    or c.wilds._changed[self.shortage] > start
                    or yields[-1].available(self.grade) >= self.minimum):
                return False
        return True

    def prompt(self, c, owner):
        return Traverse.prompt(self, c, owner) if self._motive(c) else ""

    def _journey(self, c, body, place, protected):
        if not self._motive(c):
            raise ValueError("No qualifying local pressure or shortage at the start.")
        return Traverse._journey(self, c, body, place, protected)

    def apply(self, c, body, place, key, reason):
        trip = Traverse.apply(self, c, body, place, key, reason)
        _track(c, body, self.destination, self, reason)
        return f"{trip} Entered the range as {self.tenure}."


@dataclass(frozen=True, slots=True)
class SetRange:
    """Settle, begin a hunt or abandon one in the present district."""

    tenure: str
    _: KW_ONLY
    habits: tuple[str, ...] = ()
    seeking: bool = False
    area: str = ""
    territory: bool | None = None

    def __post_init__(self):
        _range(self)
        if self.territory is not None and type(self.territory) is not bool:
            raise TypeError("specify whether to retain this district as territory")
        if self.area != "":
            _fields(self, required=("area",))

    def validate(self, c, body, place):
        _animal(c, body)
        if self.area and not c.atlas.contains(self.area, place):
            raise ValueError("select a district containing the animal")

    def blocked(self, c, body, place, protected):
        if body in protected or self.area and not c.atlas.contains(self.area, place):
            return "Check the district and the animal's own choice."
        if self.territory is not None:
            established = (self.area or place) in c.beasts.get(body).territory
            if established != self.territory:
                return ""
        try:
            last = c.hunts.history(body)[-1]
        except KeyError:
            return ""
        if (last.area, last.tenure, last.habits, last.seeking) == (
                self.area or place, self.tenure, self.habits, self.seeking):
            return "This range and behaviour are already recorded."
        return ""

    def apply(self, c, body, place, key, reason):
        self.validate(c, body, place)
        _check(self, c, body, place)
        area = self.area or place
        beast = c.beasts.get(body)
        if self.territory is not None and self.territory != (area in beast.territory):
            territory = ((*beast.territory, area) if self.territory
                         else tuple(p for p in beast.territory if p != area))
            c.beasts.revise(body, replace(beast, territory=territory), reason=reason)
        _track(c, body, area, self, reason)
        return f"{body} became a {self.tenure} in {area}."


@dataclass(frozen=True, slots=True)
class SightBeast:
    """The witness receives only the sign. The private sighting names the life."""

    animal: str
    sense: str
    subject: str
    source: str
    sign: str

    def __post_init__(self):
        _fields(self, required=("animal", "sense", "subject", "source", "sign"))

    def validate(self, c, body, place):
        c.beasts.get(self.animal)
        if c.people.owner(body) == self.animal:
            raise ValueError("observe a different individual")

    def claims(self, c, body, place):
        return (f"person/{self.animal}",)

    def reserved(self, c, protected):
        return self.animal in protected

    def blocked(self, c, body, place, protected):
        if c.people.owner(body) in protected or self.reserved(c, protected):
            return "The encounter needs a personal ruling."
        try:
            c.hunts._observer(self.animal, body, self.sense)
            if c.people.owner(self.animal) != self.animal:
                return "Another person now occupies that form."
        except (KeyError, ValueError):
            return "This sign is outside the witness's present senses."
        return ""

    def apply(self, c, body, place, key, reason):
        _check(self, c, body, place)
        c.hunts.observe(self.animal, body, self.sense, subject=self.subject,
                        source=self.source, sign=self.sign)
        c.background._last_present[self.animal] = c.now
        return self.sign


@dataclass(frozen=True, slots=True)
class Pounce:
    """One adjudicated release. On protected targets a review stops before release."""

    method: str
    lures: tuple[Lure, ...]
    outcomes: tuple[str, ...]
    _: KW_ONLY
    success: bool = False
    review: bool = False
    turn: int = 1
    consequence: str | None = None

    def __post_init__(self):
        _fields(self, required=("method",), names=("outcomes",))
        if self.consequence is not None:
            _fields(self, required=("consequence",))
        lures = tuple(Lure(**v) if isinstance(v, dict) else v for v in self.lures)
        if not lures or not all(type(lure) is Lure for lure in lures):
            raise ValueError("use real detectable subjects")
        _distinct(lure.subject for lure in lures)
        object.__setattr__(self, "lures", lures)
        _count(self.turn)
        if type(self.success) is not bool or type(self.review) is not bool:
            raise TypeError("give a finding and whether to pause")
        if len(self.outcomes) != len(lures):
            raise ValueError("specify the finding for each subject")

    def validate(self, c, body, place):
        _animal(c, body)
        for lure in self.lures:
            if c.people.owner(lure.body) != lure.body or lure.body == body:
                raise ValueError("identify another person's primary body")

    def claims(self, c, body, place):
        return tuple(f"person/{obj.body}" for obj in self.lures)

    def reserved(self, c, protected):
        return any(obj.body in protected for obj in self.lures)

    def succeeds(self, c):
        return self.success and not self.reserved(c, c.background.protected())

    def prompt(self, c, owner):
        if len(c.hunts.strikes(owner)) + 1 != self.turn:
            return ""
        try:
            row = c.hunts.history(owner)[-1]
            if not row.seeking:
                return ""
            if any(c.atlas.position(obj.body) != c.atlas.position(owner) for obj in self.lures):
                return ""
        except KeyError:
            return ""
        return f"{owner} is seeking prey in {row.area}."

    def blocked(self, c, body, place, protected):
        if body in protected or self.reserved(c, protected) and not self.review:
            return "The encounter requires a personal decision."
        if not self.prompt(c, body):
            return "No such local hunting opportunity."
        try:
            self.validate(c, body, place)
            for obj in self.lures:
                if c.people.experience(obj.body).state == "ended":
                    return "A life in this encounter has ended."
            c.endurance.require(body, *dict.fromkeys(("hunt", self.method)))
            c.hunts.check(body, self.method, self.lures, consequence=self.consequence)
        except (KeyError, ValueError):
            return "The individual, cues, conditions or reserves no longer support this release."
        return ""

    def apply(self, c, body, place, key, reason):
        _check(self, c, body, place)
        if self.reserved(c, c.background.protected()):
            return "A predator is in position. Resolve the encounter before any release."
        c.hunts.strike(body, self.method, self.lures, outcomes=self.outcomes,
                       consequence=self.consequence)
        for obj in self.lures:
            c.background._last_present[obj.body] = c.now
        return " ".join(self.outcomes)


@dataclass(frozen=True, slots=True)
class RecoverProof:
    """A prior recorded death and recoverable remains are both required."""

    animal: str
    evidence: str

    def __post_init__(self):
        _fields(self, required=("animal", "evidence"))

    def validate(self, c, body, place):
        c.beasts.get(self.animal)
        if c.people.owner(body) != body or body == self.animal:
            raise ValueError("recover the proof with another person's primary body")

    def claims(self, c, body, place):
        return (f"trophy/{self.animal}",)

    def reserved(self, c, protected):
        return self.animal in protected

    def blocked(self, c, body, place, protected):
        if body in protected or self.reserved(c, protected):
            return "The recovery needs a personal ruling."
        try:
            c.hunts.remains(self.animal)
            c.hunts._proof(self.animal, body, self.evidence)
        except (KeyError, ValueError):
            return "No unclaimed proof can be recovered here."
        return ""

    def apply(self, c, body, place, key, reason):
        _check(self, c, body, place)
        c.hunts.collect(self.animal, body, evidence=self.evidence)
        return f"Recovered proof of {self.animal}."


@dataclass(frozen=True, slots=True)
class PayBounty(_Pair):
    """The sponsor, or an officer of a sponsoring institution, inspects the proof."""

    bounty: str
    animal: str
    guest: str
    judgement: str
    _: KW_ONLY
    keep: int = 0

    def __post_init__(self):
        _fields(self, required=("bounty", "animal", "guest", "judgement"))
        _count(self.keep, zero=True)

    def validate(self, c, body, place):
        _Pair.validate(self, c, body, place)
        c.beasts.get(self.animal)
        c.hunts.notice(self.bounty)
        if c.people.owner(self.guest) != self.guest:
            raise ValueError("bring the hunter's primary body to present the proof")

    def claims(self, c, body, place):
        sponsor = c.hunts.notice(self.bounty).sponsor
        return (*_Pair.claims(self, c, body, place), f"trophy/{self.animal}",
                f"account/{sponsor}", f"account/{self.guest}")

    def reserved(self, c, protected):
        return any(key in protected for key in (
            self.guest, self.animal, c.hunts.notice(self.bounty).sponsor))

    def blocked(self, c, body, place, protected):
        if self.reserved(c, protected):
            return "A participant retains this choice."
        if issue := self._available(c, body, place, protected, talk=False, attending=True):
            return issue
        owner = c.people.owner(body)
        try:
            notice, trophy = c.hunts._payable(self.bounty, self.animal)
            if trophy.hunter != self.guest or notice.sponsor == self.guest:
                return "The original hunter must present the proof to a separate sponsor."
            if notice.sponsor != owner:
                if notice.sponsor in c.people._people:
                    return "Only the sponsor can pay from this purse."
                c.institutions.require(notice.sponsor, owner, f"bounty/{self.bounty}")
        except (KeyError, ValueError):
            return "Check the authority, local proof and bounty terms."
        return _purse(c, notice.sponsor, protected, notice.reward, self.keep)

    def apply(self, c, body, place, key, reason):
        self._check(c, body, place)
        c.hunts.pay(self.bounty, self.animal, judgement=self.judgement)
        return f"Paid the reward for {self.animal} to {self.guest}."


ACTIONS = (Migrate, SetRange, SightBeast, Pounce, RecoverProof, PayBounty)
