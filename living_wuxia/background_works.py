"""XIV.6–7, 14. A promise, the builder's work, inspection and local service."""

from dataclasses import KW_ONLY, dataclass

from .background_news import _check
from .background_trade import Disburse
from .districts import Stage
from .geography import _fields, label
from .harvest import _count
from .routines import Routine
from .training import _distinct
from .workshops import _pairs


def _local(c, site, place):
    if c.districts.site(site).place != place:
        raise ValueError("the work must take place at this site")


def _authorised(c, bill, body, power):
    office = c.districts.fund(bill.fund).custodian
    return c.institutions.has(office, c.people.owner(body), power)


def _previous(c, site, previous):
    work = c.districts.history(site)
    if not previous:
        return not work
    return bool(work and work[-1].finished is not None and previous in work[-1].stage.bills)


@dataclass(frozen=True, slots=True)
class AwardWorks:
    """Reserve the full copper price of one crew's offer for one stage."""

    site: str
    fund: str
    crew: str
    amount: int
    power: str
    _: KW_ONLY
    motion: str = ""
    scope: str = ""
    keep: int = 0
    previous: str = ""
    upkeep: bool = False

    def __post_init__(self):
        _fields(self, required=("site", "fund", "crew", "power"))
        if self.motion != "" or self.scope != "":
            _fields(self, required=("motion", "scope"))
        if type(self.upkeep) is not bool:
            raise TypeError("choose whether the project is due for upkeep")
        if self.previous != "" or self.upkeep:
            _fields(self, required=("previous",))
        _count(self.amount)
        _count(self.keep, zero=True)

    @property
    def terms(self):
        kind = "upkeep" if self.upkeep else "work"
        prior = f" after {self.previous!r}" if self.previous else ""
        return (f"Reserve {self.amount} copper from {self.fund!r} for {self.crew!r} "
                f"to undertake {kind} at {self.site!r}{prior}.")

    def validate(self, c, body, place):
        _local(c, self.site, place)
        fund = c.districts.fund(self.fund)
        c.institutions.get(fund.custodian)
        if fund.place != place or c.services.quote(self.crew).service.place != place:
            raise ValueError("choose local funds and a local crew")
        if self.motion:
            c.courts.get(fund.custodian)

    def reserved(self, c, protected):
        return self.fund in protected or c.services.quote(self.crew).service.provider in protected

    def claims(self, c, body, place):
        claims = (f"site/{self.site}", f"account/{self.fund}", f"quote/{self.crew}")
        if provider := c.services.quote(self.crew).service.provider:
            claims += (f"person/{provider}",)
        return (*claims, f"motion/{self.motion}") if self.motion else claims

    def _assent(self, c, office):
        if not self.motion:
            return True
        try:
            row = c.courts.motion(self.motion)
        except KeyError:
            return False
        return (row.polity == office and row.scope == self.scope and row.passed
                and row.text == self.terms
                and c.institutions.get(office).seat == c.districts.site(self.site).place)

    def prompt(self, c, owner):
        office = c.districts.fund(self.fund).custodian
        if (not _previous(c, self.site, self.previous) or not self._assent(c, office)
                or self.upkeep and not c.districts.due(self.site)):
            return ""
        return self.terms

    def blocked(self, c, body, place, protected):
        who = c.people.owner(body)
        if who in protected or self.reserved(c, protected):
            return "The parties retain this decision."
        d = c.districts
        fund = d.fund(self.fund)
        if not c.institutions.has(fund.custodian, who, self.power):
            return "The signatory lacks current authority over this fund."
        if not self.prompt(c, who):
            return "Wait for the authorised stage or its review date."
        if any((job.site == self.site and key not in d._charged)
               or (self.motion and job.motion == self.motion)
               for key, (job, _) in d._awards.items()):
            return "Work is already funded or the vote has been used."
        quote = c.services.quote(self.crew)
        offer = quote.service
        if (not quote.possible or offer.place != place or not offer.provider
                or offer.provider in (self.fund, who) or offer.provider in d._funds
                or self.crew in c.markets._stock
                or offer.unit != "copper" or quote.total != self.amount):
            return "No matching independent local crew has offered this price."
        if fund.purpose not in (None, self.site) or d.free(self.fund) < self.amount + self.keep:
            return "The purpose or available balance of the fund prevents this award."
        return ""

    def apply(self, c, body, place, key, reason):
        self.validate(c, body, place)
        _check(self, c, body, place)
        key = label(key)
        service = c.services.quote(self.crew).service
        authority = f"{c.people.owner(body)} under {self.power}. {reason}"
        if self.motion:
            authority += f" Motion {self.motion}."
        c.districts.commit(key, self.fund, service.provider, self.site, self.amount,
                           authority=authority)
        c.districts._awards[key] = self, service
        return f"Reserved {self.amount} copper for {self.site} under {key}."


class _Stage:
    __slots__ = ()

    def validate(self, c, body, place):
        _local(c, self.site, place)

    def _bill(self, c):
        row = c.districts._awards.get(self.award)
        if row and row[0].site == self.site:
            return c.districts.bill(self.award)
        return None

    def claims(self, c, body, place):
        return f"site/{self.site}", f"bill/{self.award}"

    def reserved(self, c, protected):
        bill = self._bill(c)
        return bool(bill and (bill.fund in protected or bill.recipient in protected))


@dataclass(frozen=True, slots=True)
class BeginWorks(_Stage):
    """The named provider starts a shift using their own accessible stock."""

    site: str
    award: str
    task: str
    method: str
    duration: int
    _: KW_ONLY
    stock: tuple[tuple[str, int], ...] = ()

    def __post_init__(self):
        _fields(self, required=("site", "award", "task", "method"))
        _count(self.duration)
        object.__setattr__(self, "stock", _pairs(self.stock))

    def claims(self, c, body, place):
        claims = (*_Stage.claims(self, c, body, place), *(f"lot/{lot}" for lot, _ in self.stock))
        if bill := self._bill(c):
            return (*claims, f"account/{bill.fund}")
        return claims

    def prompt(self, c, owner):
        bill = self._bill(c)
        if not bill or bill.recipient != owner or self.award in c.districts._charged:
            return ""
        return f"{bill.amount} copper committed for {self.site}."

    def _stage(self, c):
        job, _ = c.districts._awards[self.award]
        return Stage(self.task, job.crew, self.method, self.duration, self.stock, (self.award,))

    def blocked(self, c, body, place, protected):
        owner = c.people.owner(body)
        if owner in protected or self.reserved(c, protected):
            return "The crew retains its decision."
        if not self.prompt(c, owner):
            return "No matching unused award for this provider."
        job, offer = c.districts._awards[self.award]
        if (not _previous(c, self.site, job.previous)
                or c.services.quote(job.crew).service != offer or job.crew in c.markets._stock):
            return "The work or the offer has changed."
        bill = self._bill(c)
        if bill.outstanding and (bill.terms or c.districts.free(bill.fund) < 0):
            return "Review the deferred payment or deficit before committing labour."
        if f"background/works/{self.award}" in c.calendar._versions:
            return "The shift identifier is already in use."
        try:
            c.endurance.require(body, *dict.fromkeys(("construction", self.task)))
            if any(c.harvest.lot(lot).holder != body for lot, _ in self.stock):
                return "Only commit the builder's own materials."
            c.districts._check_stage(self.site, self._stage(c))
        except KeyError:
            return "The expected materials have not arrived."
        except ValueError as exc:
            return str(exc)
        return ""

    def apply(self, c, body, place, key, reason):
        self.validate(c, body, place)
        _check(self, c, body, place)
        work = c.districts.begin(self.site, self._stage(c))
        world = c.atlas.place(place).world
        c.calendar.add(f"background/works/{self.award}", Routine(
            world, self.task, work.started, self.duration, place=place, participants=(work.provider,)))
        c.districts._started_by[self.award] = body
        return f"Began {self.task} at {self.site} for {self.duration} local minutes."


@dataclass(frozen=True, slots=True)
class InspectWorks(_Stage):
    """Record what the stage actually left standing. The pay claim survives failure."""

    site: str
    award: str
    finding: str
    power: str
    _: KW_ONLY
    uses: tuple[str, ...] = ()
    review_in: int | None = None
    interrupted: bool = False

    def __post_init__(self):
        _fields(self, required=("site", "award", "finding", "power"))
        object.__setattr__(self, "uses", _distinct(self.uses))
        if self.review_in is not None:
            _count(self.review_in)
        if type(self.interrupted) is not bool:
            raise TypeError("choose whether work was interrupted")

    def prompt(self, c, owner):
        history = c.districts.history(self.site)
        if (not history or history[-1].finished is not None
                or self.award not in history[-1].stage.bills
                or self.award not in c.districts._started_by):
            return ""
        return f"{history[-1].stage.task} began at {history[-1].started}."

    def claims(self, c, body, place):
        claims = _Stage.claims(self, c, body, place)
        if bill := self._bill(c):
            return (*claims, f"person/{bill.recipient}")
        return claims

    def blocked(self, c, body, place, protected):
        bill = self._bill(c)
        owner = c.people.owner(body)
        if not bill or not self.prompt(c, owner):
            return "No such stage awaits inspection."
        if owner in protected or self.reserved(c, protected):
            return "A protected party must decide."
        if owner == bill.recipient or not _authorised(c, bill, body, self.power):
            return "An independent authorised inspector must make this finding."
        world = c.atlas.place(place).world
        work = c.districts.history(self.site)[-1]
        if self.interrupted:
            if self.uses and c.reading(world) <= work.started:
                return "No work has elapsed to establish these uses."
            return ""
        if c.reading(world) < work.started + work.stage.duration:
            return "The work needs more local time."
        shift = c.calendar.next(f"background/works/{self.award}", work.started)
        if (not shift or shift.start != work.started or shift.end < work.started + work.stage.duration
                or work.provider not in shift.routine.participants):
            return "The builder's shift ended early."
        builder = c.districts._started_by[self.award]
        try:
            c.harvest._present(builder, place)
            since = c.endurance.usable_since(builder, *dict.fromkeys(("construction", work.stage.task)))
            if (c.people.owner(builder) != work.provider
                    or c.history.reading_at(world, max(since, c.atlas.arrived(builder))) > work.started):
                return "The original builder could not work the whole shift."
        except (KeyError, ValueError):
            return "Check the builder's absence or injury."
        return ""

    def apply(self, c, body, place, key, reason):
        self.validate(c, body, place)
        _check(self, c, body, place)
        now = c.districts._local(place)
        review = None if self.review_in is None else now + self.review_in
        routine = f"background/works/{self.award}"
        if self.interrupted and c.calendar.active(routine):
            c.calendar.finish(routine, reason=self.finding)
        c.districts.finish(self.site, self.finding, uses=self.uses, review=review,
                           interrupted=self.interrupted)
        return f"Inspected {self.site}. {self.finding}"


@dataclass(frozen=True, slots=True)
class PayCrew:
    """Permit a payment plan before the corresponding award exists."""

    award: str
    power: str

    def __post_init__(self):
        _fields(self, required=("award", "power"))

    def validate(self, c, body, place):
        c.atlas.place(place)

    def claims(self, c, body, place):
        if self.award not in c.districts._awards:
            return (f"bill/{self.award}",)
        return Disburse(self.award, self.power).claims(c, body, place)

    def reserved(self, c, protected):
        if self.award not in c.districts._awards:
            return False
        bill = c.districts.bill(self.award)
        return bill.fund in protected or bill.recipient in protected

    def prompt(self, c, owner):
        if self.award in c.districts._awards:
            bill = c.districts.bill(self.award)
            if bill.outstanding and any(w.finished is not None and self.award in w.stage.bills
                                        for w in c.districts.history(bill.purpose)):
                return f"{bill.outstanding} copper owed for {bill.purpose}."
        return ""

    def blocked(self, c, body, place, protected):
        if not self.prompt(c, c.people.owner(body)):
            return "No inspected work awaiting payment."
        pay = Disburse(self.award, self.power)
        try:
            pay.validate(c, body, place)
        except ValueError as exc:
            return str(exc)
        if c.districts.bill(self.award).recipient == c.people.owner(body):
            return "The recipient cannot sign their own payment."
        return pay.blocked(c, body, place, protected)

    def apply(self, c, body, place, key, reason):
        _check(self, c, body, place)
        return Disburse(self.award, self.power).apply(c, body, place, key, reason)


@dataclass(frozen=True, slots=True)
class TendWorks(_Stage):
    """An authorised caretaker volunteers for a proven local use at a vacant post."""

    site: str
    award: str
    duty: str
    power: str

    def __post_init__(self):
        _fields(self, required=("site", "award", "duty", "power"))

    def claims(self, c, body, place):
        return (*_Stage.claims(self, c, body, place), f"duty/{place}/{self.duty}")

    def prompt(self, c, owner):
        history = c.districts.history(self.site)
        if not history or self.award not in history[-1].stage.bills or self.duty not in history[-1].uses:
            return ""
        return f"{self.site} supports {self.duty}."

    def blocked(self, c, body, place, protected):
        owner = c.people.owner(body)
        bill = self._bill(c)
        if not bill or not self.prompt(c, owner):
            return "The last inspection did not establish this use."
        if owner in protected or not _authorised(c, bill, body, self.power):
            return "The keeper needs current authority."
        posts = c.districts.succession(place, self.duty)
        if posts and posts[-1].keeper is not None:
            return "Someone already holds this duty."
        try:
            c.endurance.require(body, self.duty)
        except ValueError as exc:
            return str(exc)
        return ""

    def apply(self, c, body, place, key, reason):
        self.validate(c, body, place)
        _check(self, c, body, place)
        post = c.districts.assign(place, self.duty, c.people.owner(body), evidence=reason)
        office = c.districts.fund(self._bill(c).fund).custodian
        c.districts._caretakers[self.site, self.duty] = post, body, office, self.power
        return f"Took responsibility for {self.duty} at {self.site}."


ACTIONS = (AwardWorks, BeginWorks, InspectWorks, PayCrew, TendWorks)
