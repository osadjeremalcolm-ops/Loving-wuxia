"""Public obligations, local works and the hands that actually keep a place going.

A fund uses the market purse of the same name. A promise encumbers the
balance without moving the cash. A creditor may explicitly release the
reservation until a later date. On that date the full unpaid amount counts
again even when the result is a deficit.
"""

from dataclasses import asdict, dataclass, replace
from fractions import Fraction

from .geography import Number, _fields, _labels, label
from .harvest import _count, _exact
from .routes import minutes
from .workshops import _pairs


@dataclass(frozen=True, slots=True)
class PublicFund:
    place: str
    custodian: str
    purpose: str | None = None

    def __post_init__(self):
        _fields(self, required=("place", "custodian"))
        if self.purpose is not None:
            _fields(self, required=("purpose",))


@dataclass(frozen=True, slots=True)
class Appropriation:
    fund: str
    recipient: str
    purpose: str
    amount: int
    due: Fraction
    authority: str
    paid: int = 0
    terms: str | None = None

    @property
    def outstanding(self) -> int:
        return self.amount - self.paid


@dataclass(frozen=True, slots=True)
class Works:
    place: str
    title: str
    rights: str
    affected: str
    upkeep: str

    def __post_init__(self):
        _fields(self, required=("place", "title", "rights", "affected", "upkeep"))


@dataclass(frozen=True, slots=True)
class Stage:
    """Crew names a local service. Each stock input names an exact lot."""

    task: str
    crew: str
    method: str
    duration: Number
    stock: tuple[tuple[str, int], ...] = ()
    bills: tuple[str, ...] = ()

    def __post_init__(self):
        _fields(self, required=("task", "crew", "method"), names=("bills",))
        object.__setattr__(self, "duration", minutes(self.duration))
        object.__setattr__(self, "stock", _pairs(self.stock))
        if len(set(self.bills)) != len(self.bills):
            raise ValueError("count a promise only once")


@dataclass(frozen=True, slots=True)
class Building:
    stage: Stage
    started: Fraction
    provider: str | None = None
    finished: Fraction | None = None
    finding: str = ""
    uses: tuple[str, ...] = ()
    review: Fraction | None = None
    interrupted: bool = False


@dataclass(frozen=True, slots=True)
class DistrictService:
    when: Fraction
    keeper: str | None
    evidence: str


class Districts:
    def __init__(self, session):
        self._session = session
        self._funds = {}
        self._bills = {}
        self._sites = {}
        self._work = {}
        self._charged = set()
        self._appointments = {}
        # Background decisions rebuild these links to public records on replay.
        self._awards = {}
        self._started_by = {}
        self._caretakers = {}

    def _log(self, *event):
        self._session._journal.append(["district", *event])

    def _local(self, place):
        return self._session.reading(self._session.atlas.place(place).world)

    def open(self, key: str, fund: PublicFund):
        key = label(key)
        if not isinstance(fund, PublicFund) or key in self._funds:
            raise ValueError("expected a fresh public account")
        self._local(fund.place)
        if self._session.commerce.held(key):
            raise ValueError("release this person's live orders before converting the account")
        self._funds[key] = fund
        self._log("open", key, asdict(fund))

    def fund(self, key: str) -> PublicFund:
        return self._funds[label(key)]

    def collect(self, key: str, payer: str, gross: int, *, basis: str,
                share=0, local=None, loss=0) -> int:
        """A tracked payer remits the full assessment. Only the net arrives."""
        key, payer, basis = map(label, (key, payer, basis))
        self.fund(key)
        net = _count(gross) - _count(share, zero=True) - _count(loss, zero=True)
        if net < 0 or bool(share) != (local is not None):
            raise ValueError("account for the retained share and actual loss")
        if local is not None:
            local = label(local)
            if local in (payer, key):
                raise ValueError("name a distinct local account")
        if payer in self._funds:
            raise ValueError("pay transfers from public funds through an appropriation")
        markets = self._session.markets
        markets._check(payer, key, gross)
        if share:
            markets._post(payer, local, share, f"Local share of {basis}")
        if loss:
            markets._post(payer, None, loss, f"Lost in transit from {basis}")
        if net:
            markets._post(payer, key, net, basis)
        self._log("collect", key, payer, gross, basis, share, local, loss)
        return net

    def bill(self, key: str) -> Appropriation:
        return self._bills[label(key)]

    def owing(self, fund: str, *, due_only=False) -> tuple[str, ...]:
        fund = label(fund)
        now = self._local(self.fund(fund).place)
        return tuple(k for k, b in self._bills.items() if b.fund == fund and b.outstanding
                     and (not due_only or b.due <= now))

    def free(self, fund: str, *, include_deferred=False) -> int:
        fund = label(fund)
        now = self._local(self.fund(fund).place)
        return self._session.markets.balance(fund) - sum(
            b.outstanding for b in self._bills.values() if b.fund == fund
            and (include_deferred or b.terms is None or now >= b.due))

    def _spendable(self, payer, refund):
        """Ordinary commerce may spend only uncommitted, unrestricted cash."""
        payer = label(payer)
        if payer not in self._funds:
            return (self._session.markets.balance(payer) + refund
                    - self._session.commerce.held(payer))
        if self.fund(payer).purpose is not None:
            return 0
        return max(0, self.free(payer) + refund)

    def commit(self, key: str, fund: str, recipient: str, purpose: str, amount: int, *,
               authority: str, due: Number | None = None) -> Appropriation:
        key, fund, recipient, purpose, authority = map(
            label, (key, fund, recipient, purpose, authority))
        account = self.fund(fund)
        now = self._local(account.place)
        due = now if due is None else minutes(due)
        if key in self._bills or recipient == fund or due < now:
            raise ValueError("expected a new payment to another account from today onward")
        if account.purpose is not None and account.purpose != purpose:
            raise ValueError("purpose outside this fund's terms")
        if _count(amount) > self.free(fund):
            raise ValueError("insufficient uncommitted funds")
        bill = Appropriation(fund, recipient, purpose, amount, due, authority)
        self._bills[key] = bill
        self._log("commit", key, fund, recipient, purpose, amount, authority, due)
        return bill

    def defer(self, key: str, due: Number, *, agreement: str) -> Appropriation:
        """The creditor releases the unpaid balance temporarily, including its reserve."""
        key, due, agreement = label(key), minutes(due), label(agreement)
        bill = self.bill(key)
        if not bill.outstanding or due <= max(bill.due, self._local(self.fund(bill.fund).place)):
            raise ValueError("only an outstanding payment can move to a later date")
        self._bills[key] = replace(bill, due=due, terms=agreement)
        self._log("defer", key, due, agreement)
        return self.bill(key)

    def pay(self, key: str, amount: int, *, receipt: str) -> int:
        key, receipt = label(key), label(receipt)
        bill = self.bill(key)
        now = self._local(self.fund(bill.fund).place)
        if _count(amount) > bill.outstanding:
            raise ValueError("payment exceeds unpaid amount")
        if bill.terms and now < bill.due and amount > self.free(bill.fund):
            raise ValueError("early settlement would spend reserved money")
        markets = self._session.markets
        if amount > markets.balance(bill.fund):
            raise ValueError("the promise has fallen due without sufficient cash")
        markets._post(bill.fund, bill.recipient, amount, receipt)
        self._bills[key] = replace(bill, paid=bill.paid + amount)
        self._log("pay", key, amount, receipt)
        return self.bill(key).outstanding

    def propose(self, key: str, plan: Works):
        key = label(key)
        if not isinstance(plan, Works) or key in self._sites:
            raise ValueError("a fresh site record is required")
        self._local(plan.place)
        self._sites[key] = plan
        self._work[key] = []
        self._log("propose", key, asdict(plan))

    def site(self, key: str) -> Works:
        return self._sites[label(key)]

    def history(self, key: str) -> tuple[Building, ...]:
        return tuple(self._work[label(key)])

    def busy(self, person, world, start, end) -> bool:
        """Compare a proposed shift with the remaining time of a named builder."""
        c = self._session
        person, world = label(person), label(world)
        c.people.person(person)
        now = c.reading(world)
        start, end = minutes(start), minutes(end)
        if start >= end:
            raise ValueError("expected a positive interval")
        for key, records in self._work.items():
            if not records or records[-1].finished is not None or records[-1].provider != person:
                continue
            work = records[-1]
            clock = c.atlas.place(self.site(key).place).world
            left = work.started + work.stage.duration - c.reading(clock)
            if max(now, start) < min(end, now + left * c.ratio(clock, world)):
                return True
        return False

    def _check_stage(self, key, stage):
        """Preview exactly the checks used to commit a stage."""
        key = label(key)
        place = self.site(key).place
        c = self._session
        if not isinstance(stage, Stage):
            raise TypeError("expected a Stage")
        crew = c.services.quote(stage.crew)
        if crew.service.place != place or not crew.possible:
            raise ValueError("local workers are unavailable")
        provider = crew.service.provider
        for site, records in self._work.items():
            if records and records[-1].finished is None:
                current = records[-1]
                if (site == key or current.stage.crew == stage.crew
                        or provider is not None and current.provider == provider):
                    raise ValueError("site or crew is already occupied")
        world = c.atlas.place(place).world
        if not c.interiors.active(world):
            raise ValueError("the site has been lost")
        if provider is not None and stage.duration:
            start = c.reading(world)
            if any(owner.busy(provider, world, start, start + stage.duration)
                   for owner in (c.calendar, c.rosters, c.forces)):
                raise ValueError("the builder is committed elsewhere")
        for bill in stage.bills:
            if bill in self._charged or self.bill(bill).purpose != key:
                raise ValueError("the appropriation is taken or for another project")
        for lot, units in stage.stock:
            if c.harvest._check(lot, units).place != place:
                raise ValueError("materials must be on site")
        return Building(stage, self._local(place), provider)

    def begin(self, key: str, stage: Stage) -> Building:
        """One phase of work on a site. Commit named materials and budget evidence once."""
        key = label(key)
        work = self._check_stage(key, stage)
        for lot, units in stage.stock:
            self._session.harvest._use(lot, units, stage.task)
        self._work[key].append(work)
        self._charged.update(stage.bills)
        self._log("begin", key, asdict(stage))
        return work

    def finish(self, key: str, finding: str, *, uses=(), review=None, interrupted=False) -> Building:
        """Report the uses actually demonstrated, including those surviving an interruption."""
        key, finding, uses = label(key), label(finding), _labels(uses)
        now = self._local(self.site(key).place)
        if type(interrupted) is not bool:
            raise TypeError("expected a boolean interruption flag")
        if review is not None:
            review = minutes(review)
            if review <= now:
                raise ValueError("next review must be in the future")
        if not self._work[key] or self._work[key][-1].finished is not None:
            raise ValueError("no work in progress here")
        work = self._work[key][-1]
        if not interrupted and now < work.started + work.stage.duration:
            raise ValueError("work still needs time on the site clock")
        result = replace(work, finished=now, finding=finding, uses=uses, review=review,
                         interrupted=interrupted)
        self._work[key][-1] = result
        self._log("finish", key, finding, uses, review, interrupted)
        return result

    def due(self, key: str) -> bool:
        """An overdue inspection prompts a decision. It never demolishes a building."""
        now = self._local(self.site(key).place)
        records = self.history(key)
        return bool(records and records[-1].review is not None and records[-1].review <= now)

    def assign(self, place: str, duty: str, keeper: str | None, *, evidence: str):
        """Different local functions can change hands or fall vacant independently."""
        place, duty, evidence = map(label, (place, duty, evidence))
        self._local(place)
        keeper = None if keeper is None else label(keeper)
        item = DistrictService(self._session.now, keeper, evidence)
        self._appointments.setdefault((place, duty), []).append(item)
        self._log("assign", place, duty, keeper, evidence)
        return item

    def succession(self, place: str, duty: str) -> tuple[DistrictService, ...]:
        return tuple(self._appointments.get((label(place), label(duty)), ()))

    def on_duty(self, site: str, duty: str) -> str | None:
        """Return the available keeper of a proven use taken up through TendWorks."""
        site, duty = label(site), label(duty)
        place = self.site(site).place
        current = self._caretakers.get((site, duty))
        work = self._work[site]
        if not current or not work or duty not in work[-1].uses:
            return None
        appointment, body, office, power = current
        c = self._session
        person = appointment.keeper
        if (self.succession(place, duty)[-1] is not appointment
                or c.people._owners.get(body) != person
                or not c.institutions.has(office, person, power)):
            return None
        try:
            c.harvest._present(body, place)
            c.endurance.require(body, duty)
        except (KeyError, ValueError):
            return None
        world, now = c.atlas.place(place).world, self._local(place)
        if any(book.busy(person, world, now, now + 1)
               for book in (c.calendar, c.forces, c.rosters, self)):
            return None
        return person

    def _replay(self, event):
        match event:
            case ["open", key, dict() as data]:
                self.open(key, PublicFund(**data))
            case ["collect", key, payer, gross, basis, share, local, loss]:
                self.collect(key, payer, gross, basis=basis, share=share, local=local, loss=loss)
            case ["commit", key, fund, recipient, purpose, amount, authority, due]:
                self.commit(key, fund, recipient, purpose, amount, authority=authority, due=_exact(due))
            case ["defer", key, due, agreement]:
                self.defer(key, _exact(due), agreement=agreement)
            case ["pay", key, amount, receipt]:
                self.pay(key, amount, receipt=receipt)
            case ["propose", key, dict() as data]:
                self.propose(key, Works(**data))
            case ["begin", key, dict() as data]:
                self.begin(key, Stage(**{**data, "duration": _exact(data["duration"])}))
            case ["finish", key, finding, uses, review, interrupted]:
                self.finish(key, finding, uses=uses, review=_exact(review), interrupted=interrupted)
            case ["assign", place, duty, keeper, evidence]:
                self.assign(place, duty, keeper, evidence=evidence)
            case _:
                raise ValueError("unknown district event")
