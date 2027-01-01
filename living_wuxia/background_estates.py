"""XI.12–13. A claim, an actual succession and a payment are separate acts."""

from dataclasses import KW_ONLY, dataclass

from .background_news import _check
from .background_social import _Pair
from .background_trade import _purse
from .geography import _fields, label
from .harvest import _count


def _right(house, right):
    return f"right/{len(house)}/{house}/{right}"


def _revision(c, house, right):
    """Only a fresh ruling on this interest invalidates its old deed."""
    return sum(any(name == right for name, _ in entry.changes)
               for entry in c.households.divisions(house))


def _office(c, house, special, general):
    # Even a vacant special appointment overrides the general power.
    try:
        c.households.holder(house, special)
    except KeyError:
        return general
    return special


def _holds(c, house, office, person, place):
    try:
        return c.households.can_act(house, office, person, place=place)
    except KeyError:
        return False


class _Right:
    __slots__ = ()

    def __post_init__(self):
        _fields(self, required=("house", "right", "evidence"))
        if self.predecessor != "":
            _fields(self, required=("predecessor",))

    def validate(self, c, body, place):
        c.households.holder(self.house, self.right)
        if self.predecessor:
            c.people.person(self.predecessor)

    def _office(self, c):
        if self.predecessor and c.people.experience(self.predecessor).state != "ended":
            return self.right
        return _office(c, self.house, f"succession/{self.right}", "succession")

    def _authorised(self, c, person, place):
        holder = c.households.holder(self.house, self.right)
        return ((holder or "") == self.predecessor
                and _holds(c, self.house, self._office(c), person, place))

    def reserved(self, c, protected):
        return self.predecessor in protected or getattr(self, "guest", "") in protected

    def _reads(self, c):
        if self.predecessor:
            yield f"read/person/{self.predecessor}"
        if (office := self._office(c)) != self.right:
            yield f"read/{_right(self.house, office)}"

    def claims(self, c, body, place):
        yield _right(self.house, self.right)
        yield from self._reads(c)


class _Hearing(_Right, _Pair):
    __slots__ = ()

    def __post_init__(self):
        _Right.__post_init__(self)
        _fields(self, required=("guest",))

    def validate(self, c, body, place):
        _Right.validate(self, c, body, place)
        _Pair.validate(self, c, body, place)
        if c.people.owner(body) != body or c.people.owner(self.guest) != self.guest:
            raise ValueError("bring each party's own primary body")

    def _hearing(self, c, body, place, protected, judge):
        if self.reserved(c, protected):
            return "A party retains this decision."
        if issue := self._available(c, body, place, protected, talk=True, attending=True):
            return issue
        if not self._authorised(c, judge, place):
            return "The holder has changed or the adjudicator lacks current authority."
        return ""


@dataclass(frozen=True, slots=True)
class ClaimRight(_Hearing):
    """Petition the holder or executor for one named interest. A vacancy uses ''."""

    house: str
    right: str
    predecessor: str
    guest: str
    evidence: str
    _: KW_ONLY
    relative: str = ""
    relation: str = ""

    def __post_init__(self):
        _Hearing.__post_init__(self)
        if self.relative != "" or self.relation != "":
            _fields(self, required=("relative", "relation"))

    def validate(self, c, body, place):
        _Hearing.validate(self, c, body, place)
        if self.relative:
            c.social._pair(body, self.relative)
        if self.predecessor == body:
            raise ValueError("the claimant already holds this interest")

    def _kin(self, owner):
        if self.relative:
            for person in (owner, self.relative):
                yield f"read/kin/{len(self.house)}/{self.house}/{person}"

    def claims(self, c, body, place):
        yield from _Pair.claims(self, c, body, place)
        yield from self._kin(body)
        yield f"read/{_right(self.house, self.right)}"
        yield from self._reads(c)

    def _terms(self, c, owner):
        office = self._office(c)
        tie = ()
        if self.relative:
            rows = c.households.kin_history(self.house, owner, self.relative, self.relation)
            if not rows or not rows[-1].accepted:
                return ""
            tie = (self.relative, self.relation, len(rows))
        # A division and a later reversal can occur within one local minute.
        deed = (self.house, self.right, self.predecessor, _revision(c, self.house, self.right),
                office, _revision(c, self.house, office), tie)
        return f"Petition for a single house interest {deed!r}."

    def prompt(self, c, owner):
        terms = self._terms(c, owner)
        if not terms:
            return ""
        for offer in c.social._proposals.values():
            if (offer.proposer == owner and offer.participants == (owner, self.guest)
                    and offer.terms == self.evidence and offer.consequences == terms):
                return ""
        return self.evidence

    def blocked(self, c, body, place, protected):
        if issue := self._hearing(c, body, place, protected, self.guest):
            return issue
        if not self.prompt(c, body):
            return "The tie is unrecognised or this claim has already been heard."
        return ""

    def apply(self, c, body, place, key, reason):
        self.validate(c, body, place)
        self._check(c, body, place)
        c.scenes.unused(key)
        c.social.propose(key, body, (body, self.guest), self.evidence,
                         consequences=self._terms(c, body))
        c.social.answer(key, body, "accept")
        c.scenes.say(key, body, _right(self.house, self.right), self.evidence,
                     source=c.people.person(body).name, to=(self.guest,))
        return f"{body} claimed {self.right} under {key}. Await a decision."


@dataclass(frozen=True, slots=True)
class JudgeRight(_Hearing):
    """Answer a specific open petition and, on assent, transfer just its right."""

    house: str
    right: str
    predecessor: str
    guest: str
    petition: str
    evidence: str
    _: KW_ONLY
    grant: bool = True
    clear: bool = False

    def __post_init__(self):
        _Hearing.__post_init__(self)
        _fields(self, required=("petition",))
        if type(self.grant) is not bool or type(self.clear) is not bool:
            raise TypeError("choose the ruling and whether debts prevent a grant")

    def _petition(self, c):
        plan, _, _ = self.petition.removeprefix("activity/").rpartition("/")
        if plan in c.background._decisions:
            for row in reversed(c.background.history(plan)):
                if row.event == self.petition and isinstance(row.choice.action, ClaimRight):
                    return row.choice.action
        return None

    def claims(self, c, body, place):
        yield from _Right.claims(self, c, body, place)
        yield from _Pair.claims(self, c, body, place)
        yield f"agreement/{self.petition}"
        if claim := self._petition(c):
            yield from claim._kin(self.guest)
        if self.grant and self.clear:
            for key in c.households.unpaid(self.house):
                yield f"read/family-claim/{key}"

    def prompt(self, c, owner):
        claim = self._petition(c)
        if not claim or (claim.house, claim.right, claim.predecessor, claim.guest) != (
                self.house, self.right, self.predecessor, owner):
            return ""
        proposal = c.social.proposal(self.petition)
        answers = c.social.answers(self.petition)
        if (proposal.participants != (self.guest, owner) or len(answers) != 1
                or answers[0].decision != "accept"
                or proposal.consequences != claim._terms(c, self.guest)):
            return ""
        return proposal.terms

    def blocked(self, c, body, place, protected):
        if issue := self._hearing(c, body, place, protected, body):
            return issue
        if not self.prompt(c, body):
            return "No matching open petition under the current deed and recognised ties."
        if self.grant and self.clear and c.households.unpaid(self.house):
            return "Outstanding family claims prevent this grant."
        return ""

    def apply(self, c, body, place, key, reason):
        self.validate(c, body, place)
        self._check(c, body, place)
        c.scenes.unused(key)
        c.social.answer(self.petition, body, "accept" if self.grant else "decline")
        if self.grant:
            c.households.divide(self.house, {self.right: self.guest}, evidence=self.evidence)
        c.scenes.say(key, body, _right(self.house, self.right), self.evidence,
                     source=c.people.person(body).name, to=(self.guest,))
        result = "granted" if self.grant else "refused"
        return f"{body} {result} {self.guest}'s petition {self.petition} for {self.right}."


@dataclass(frozen=True, slots=True)
class VacateRight(_Right):
    """Relinquish a living holder's own interest or record an authorised vacancy."""

    house: str
    right: str
    predecessor: str
    evidence: str

    def __post_init__(self):
        _Right.__post_init__(self)
        _fields(self, required=("predecessor",))

    def blocked(self, c, body, place, protected):
        who = c.people.owner(body)
        if who in protected or self.reserved(c, protected) or not self._authorised(c, who, place):
            return "Only the holder or the deceased's authorised successor may vacate the right."
        return ""

    def apply(self, c, body, place, key, reason):
        _check(self, c, body, place)
        c.households.divide(self.house, {self.right: None}, evidence=self.evidence)
        return f"Left {self.right} vacant in {self.house}."


@dataclass(frozen=True, slots=True)
class PayHouseDebt(_Pair):
    """A responsible holder pays personal copper or hands over actual pledged stock."""

    claim: str
    guest: str
    quantity: int
    _: KW_ONLY
    stock: str = ""
    keep: int = 0

    def __post_init__(self):
        _fields(self, required=("claim", "guest"))
        if self.stock != "":
            _fields(self, required=("stock",))
        _count(self.quantity)
        _count(self.keep, zero=True)

    def validate(self, c, body, place):
        _Pair.validate(self, c, body, place)
        row = c.households.claim(self.claim)
        if row.creditor != c.people.owner(self.guest):
            raise ValueError("deliver to the named creditor")
        if (row.crop is not None) != bool(self.stock) or (not self.stock and row.unit != "copper"):
            raise ValueError("pay in copper or supply the pledged crop")

    def _office(self, c):
        house = c.households.claim(self.claim).house
        return _office(c, house, f"pay/{self.claim}", "treasury")

    def reserved(self, c, protected):
        return c.households.claim(self.claim).creditor in protected

    def claims(self, c, body, place):
        row = c.households.claim(self.claim)
        yield from _Pair.claims(self, c, body, place)
        yield f"read/{_right(row.house, self._office(c))}"
        yield f"family-claim/{self.claim}"
        if self.stock:
            yield f"lot/{self.stock}"
        else:
            yield f"account/{c.people.owner(body)}"
            yield f"account/{row.creditor}"

    def prompt(self, c, owner):
        row = c.households.claim(self.claim)
        return row.terms if row.remaining else ""

    def blocked(self, c, body, place, protected):
        if issue := self._available(c, body, place, protected, talk=False, attending=True):
            return issue
        owner, row = c.people.owner(body), c.households.claim(self.claim)
        if not _holds(c, row.house, self._office(c), owner, place):
            return "The responsible holder must decide how to pay this claim."
        if row.remaining < self.quantity:
            return "The payment exceeds the remaining obligation."
        if not self.stock:
            return _purse(c, owner, protected, self.quantity, self.keep)
        try:
            lot = c.harvest._check(self.stock, self.quantity + self.keep)
        except (KeyError, ValueError):
            return "There is too little accessible fresh stock."
        if ((lot.holder, lot.place, lot.crop) != (body, place, row.crop)
                or c.harvest.crop(lot.crop).unit != row.unit or lot.preparation is not None):
            return "Hand over the correct unprepared crop from this payer's own keeping."
        if (self.stock in c.households._receipts
                or not c.households._receipts.isdisjoint(c.households._sources(self.stock))):
            return "This share has already settled a household claim."
        return ""

    def apply(self, c, body, place, key, reason):
        self.validate(c, body, place)
        self._check(c, body, place)
        reason = label(reason)
        if self.stock:
            c.harvest.allocate(self.stock, key, self.quantity, holder=self.guest, reason=reason)
        else:
            c.markets.pay(c.people.owner(body), c.people.owner(self.guest), self.quantity, reason)
        row = c.households.settle(self.claim, self.quantity, evidence=reason,
                                  receipt=key if self.stock else None)
        return f"Paid {self.quantity} {row.unit} against {self.claim}. {row.remaining} remain."


ACTIONS = (ClaimRight, JudgeRight, VacateRight, PayHouseDebt)
