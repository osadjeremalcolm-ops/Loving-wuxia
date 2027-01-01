"""XI.12–13. Household recognition, divided rights, family claims and marriage.

Each house is a Community. A recognised tie grants no skill, bloodline, seat
or control of property. Each of those requires its own evidence.
"""

from collections.abc import Mapping
from dataclasses import dataclass, replace
from fractions import Fraction

from .geography import label
from .harvest import _count


@dataclass(frozen=True, slots=True)
class Kinship:
    when: Fraction
    house: str
    person: str
    relative: str
    relation: str
    accepted: bool
    evidence: str


@dataclass(frozen=True, slots=True)
class Division:
    """One ruling changes only the named interests. None leaves an interest vacant."""

    when: Fraction
    house: str
    changes: tuple[tuple[str, str | None], ...]
    evidence: str


@dataclass(frozen=True, slots=True)
class Settlement:
    when: Fraction
    quantity: int
    evidence: str
    receipt: str | None


@dataclass(frozen=True, slots=True)
class FamilyClaim:
    """The house remains liable across divisions. A crop pledge names one picking."""

    when: Fraction
    house: str
    creditor: str
    quantity: int
    unit: str
    terms: str
    evidence: str
    crop: str | None
    payments: tuple[Settlement, ...] = ()

    @property
    def remaining(self) -> int:
        return self.quantity - sum(entry.quantity for entry in self.payments)


@dataclass(frozen=True, slots=True)
class Marriage:
    """Residence and succession describe the proposed terms, even after a refusal."""

    proposal: str
    partners: tuple[str, str]
    residence: str
    succession: str
    celebrated: Fraction | None = None
    evidence: str = ""
    ended: Fraction | None = None
    cause: str = ""


class Households:
    def __init__(self, session):
        self._session = session
        self._ties: dict[tuple[str, ...], list[Kinship]] = {}
        self._history: dict[str, list[Division]] = {}
        self._rights: dict[str, dict[str, str | None]] = {}
        self._claims: dict[str, FamilyClaim] = {}
        self._pledged: dict[str, int] = {}
        self._receipts: set[str] = set()
        self._partly_paid: set[str] = set()
        self._matches: dict[str, Marriage] = {}
        # Rebuilt by the original family exchanges on replay. A prospective
        # spouse never needs a scan of unrelated petitions or market deals.
        self._questions = {}
        self._between = {}

    def _log(self, *event):
        self._session._journal.append(["household", *event])

    def _house(self, house):
        house = label(house)
        self._session.people.community(house)
        return house

    def recognise(self, house: str, person: str, relative: str, relation: str, *,
                  evidence: str, accepted=True) -> Kinship:
        """Record the house's reading of a tie, including a refusal or later reversal."""
        house = self._house(house)
        person, relative = self._session.social._pair(person, relative)
        relation, evidence = label(relation), label(evidence)
        if type(accepted) is not bool:
            raise TypeError("specify whether this household recognises the relation")
        key = house, person, relative, relation
        entry = Kinship(self._session.now, *key, accepted, evidence)
        self._ties.setdefault(key, []).append(entry)
        self._log("kin", *key, evidence, accepted)
        return entry

    def kin_history(self, house: str, person: str, relative: str, relation: str):
        key = self._house(house), label(person), label(relative), label(relation)
        return tuple(self._ties.get(key, ()))

    def kin(self, house: str, person: str) -> tuple[Kinship, ...]:
        house, person = self._house(house), label(person)
        self._session.people.person(person)
        return tuple(entries[-1] for (home, a, b, _), entries in self._ties.items()
                     if home == house and person in (a, b) and entries[-1].accepted)

    def divide(self, house: str, rights: Mapping[str, str | None], *, evidence: str) -> Division:
        """Record an established ruling. A vacant office and an absent heir differ."""
        house, evidence = self._house(house), label(evidence)
        if not isinstance(rights, Mapping) or not rights:
            raise ValueError("name the interests being assigned")
        changes = {}
        for right, who in rights.items():
            right = label(right)
            if right in changes:
                raise ValueError("assign each interest once in this ruling")
            if who is not None:
                who = label(who)
                if self._session.people.experience(who).state == "ended":
                    raise ValueError("resolve the deceased person's estate first")
            changes[right] = who
        entry = Division(self._session.now, house, tuple(changes.items()), evidence)
        self._history.setdefault(house, []).append(entry)
        self._rights.setdefault(house, {}).update(changes)
        self._log("divide", house, changes, evidence)
        return entry

    def divisions(self, house: str) -> tuple[Division, ...]:
        return tuple(self._history.get(self._house(house), ()))

    def holder(self, house: str, right: str) -> str | None:
        return self._rights[self._house(house)][label(right)]

    def can_act(self, house: str, right: str, person: str, *, place=None) -> bool:
        """An active holder needs a controllable body at the requested place."""
        person, c = label(person), self._session
        if place is not None:
            place = label(place)
            c.atlas.place(place)
        if self.holder(house, right) != person or c.people.experience(person).state != "active":
            return False
        return any(place is None or c.atlas.position(body) == place
                   for body in c.people.mind(person).focus)

    def owe(self, key: str, house: str, creditor: str, quantity: int, *, unit: str,
            terms: str, evidence: str, crop=None) -> FamilyClaim:
        key, house, creditor = label(key), self._house(house), label(creditor)
        if key in self._claims:
            raise ValueError("claim already registered")
        self._session.people.person(creditor)
        unit, terms, evidence = map(label, (unit, terms, evidence))
        if crop is not None:
            crop = label(crop)
        item = FamilyClaim(self._session.now, house, creditor, _count(quantity),
                           unit, terms, evidence, crop)
        self._claims[key] = item
        self._pledged[key] = len(self._session._journal)
        self._log("owe", key, house, creditor, quantity, unit, terms, evidence, crop)
        return item

    def claim(self, key: str) -> FamilyClaim:
        return self._claims[label(key)]

    def unpaid(self, house: str) -> tuple[str, ...]:
        house = self._house(house)
        return tuple(k for k, item in self._claims.items() if item.house == house and item.remaining)

    def _sources(self, receipt):
        """Splitting or shipping a delivery cannot make those same baskets payable twice."""
        while (source := self._session.harvest.history(receipt)[0].related) is not None:
            yield source
            receipt = source

    def settle(self, key: str, quantity: int, *, evidence: str, receipt=None) -> FamilyClaim:
        """Record an actual payment. A pledged crop needs its own allocated lot.

        The keeper establishes other deliveries in the fiction. A division or a
        promise to pay never clears a claim by itself.
        """
        key, evidence = label(key), label(evidence)
        item, c = self.claim(key), self._session
        if _count(quantity) > item.remaining:
            raise ValueError("payment exceeds the outstanding claim")
        if item.crop is not None:
            receipt = label(receipt)
            first = c.harvest.history(receipt)[0]
            lot = first.lot
            sources = set(self._sources(receipt))
            if (receipt in self._receipts or receipt in self._partly_paid
                    or not self._receipts.isdisjoint(sources)
                    or first.action != "allocate"
                    or c.harvest.allocation_index(receipt) <= self._pledged[key]
                    or lot.crop != item.crop or c.harvest.crop(lot.crop).unit != item.unit
                    or lot.quantity != quantity or c.people.owner(lot.holder) != item.creditor
                    or c.people.owner(c.harvest.lot(first.related).holder) == item.creditor):
                raise ValueError("need an unused allocation of the promised crop to the creditor")
        elif receipt is not None:
            raise ValueError("a crop receipt needs a crop pledge")
        payment = Settlement(c.now, quantity, evidence, receipt)
        result = replace(item, payments=(*item.payments, payment))
        self._claims[key] = result
        if receipt is not None:
            self._receipts.add(receipt)
            self._partly_paid.update(sources)
        self._log("settle", key, quantity, evidence, receipt)
        return result

    @staticmethod
    def marriage_terms(first: str, second: str, *, residence: str, succession: str) -> str:
        """Attach this question to the proposal before collecting either partner's answer."""
        first, second, residence, succession = map(label, (first, second, residence, succession))
        return f"Marriage of {first} and {second}\nResidence — {residence}\nSuccession — {succession}"

    def negotiate(self, proposal: str, first: str, second: str, *, residence: str,
                  succession: str) -> Marriage:
        """Bind both partners to this question before anyone answers it."""
        proposal, residence, succession = map(label, (proposal, residence, succession))
        social = self._session.social
        pair = social._pair(first, second)
        terms = self.marriage_terms(*pair, residence=residence, succession=succession)
        offer = social.proposal(proposal)
        if (proposal in self._matches or social.answers(proposal) or offer.consequences != terms
                or not set(pair).issubset(offer.participants)):
            raise ValueError("both partners must be parties to a fresh proposal")
        match = Marriage(proposal, pair, residence, succession)
        self._matches[proposal] = match
        self._log("negotiate", proposal, *pair, residence, succession)
        return match

    def match(self, proposal: str) -> Marriage:
        return self._matches[label(proposal)]

    def marry(self, proposal: str, *, evidence: str) -> Marriage:
        """Record a wedding. Feelings, residence, kinship rulings and property stay separate."""
        proposal, evidence = label(proposal), label(evidence)
        old, c = self.match(proposal), self._session
        if old.celebrated is not None or not c.social.agreed(proposal):
            raise ValueError("the partners and any sponsors must still agree to these terms")
        for person in old.partners:
            c.people._active(person)
        entry = replace(old, celebrated=c.now, evidence=evidence)
        self._matches[proposal] = entry
        self._log("marry", proposal, evidence)
        return entry

    def dissolve(self, proposal: str, *, cause: str) -> Marriage:
        proposal, cause = label(proposal), label(cause)
        old = self.match(proposal)
        if old.celebrated is None or old.ended is not None:
            raise ValueError("no current marriage under this agreement")
        entry = replace(old, ended=self._session.now, cause=cause)
        self._matches[proposal] = entry
        self._log("dissolve", proposal, cause)
        return entry

    def _replay(self, event):
        match event:
            case ["kin", h, p, r, relation, evidence, accepted]:
                self.recognise(h, p, r, relation, evidence=evidence, accepted=accepted)
            case ["divide", h, dict() as rights, evidence]:
                self.divide(h, rights, evidence=evidence)
            case ["owe", key, h, who, n, unit, terms, evidence, crop]:
                self.owe(key, h, who, n, unit=unit, terms=terms, evidence=evidence, crop=crop)
            case ["settle", key, n, evidence, receipt]:
                self.settle(key, n, evidence=evidence, receipt=receipt)
            case ["negotiate", proposal, a, b, home, succession]:
                self.negotiate(proposal, a, b, residence=home, succession=succession)
            case ["marry", proposal, evidence]:
                self.marry(proposal, evidence=evidence)
            case ["dissolve", proposal, cause]:
                self.dissolve(proposal, cause=cause)
            case _:
                raise ValueError("unknown household event")
