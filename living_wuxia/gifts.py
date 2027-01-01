"""Private records of embodied gifts, their expressions and their provenance."""

from dataclasses import asdict, dataclass
from fractions import Fraction

from .geography import _labels, label
from .identity import _Record


@dataclass(frozen=True, slots=True)
class Gift(_Record):
    """One actual inheritance, constitution, innate gift or attached treasure.

    Expressions are the reachable effects of this manifestation. Trained use
    and later development are possibilities. Only explicitly listed impressions
    can be copied. Dormancy is a cause, such as an unbroken seal.
    """

    name: str
    kind: str
    origin: str
    seat: str
    passive: str
    trained: str
    limit: str
    development: str
    expressions: tuple[str, ...] = ()
    dormant: str = ""
    traits: tuple[str, ...] = ()
    permission: str = ""
    cost: str = ""
    impressions: tuple[str, ...] = ()
    movable: bool = False

    def __post_init__(self):
        _Record.__post_init__(self)
        if not set(self.impressions).issubset(self.expressions):
            raise ValueError("name only impressions carried by this gift")


@dataclass(frozen=True, slots=True)
class GiftChange:
    """Owner and donor name the actual people at this point in the story."""

    when: Fraction
    action: str
    body: str
    owner: str
    gift: Gift
    reason: str
    source: str | None = None
    donor_body: str | None = None
    donor: str | None = None
    permission: str = ""
    cost: str = ""
    agreement: str | None = None


class Gifts:
    """Track a gift by one stable key even through changes of form and owner."""

    def __init__(self, session):
        self._session = session
        self._history: dict[str, list[GiftChange]] = {}
        self._offers = {}

    def history(self, key: str) -> tuple[GiftChange, ...]:
        return tuple(self._history[label(key)])

    def get(self, key: str) -> Gift:
        return self._history[label(key)][-1].gift

    def holder(self, key: str) -> str:
        return self._history[label(key)][-1].body

    def owner(self, key: str) -> str:
        """Resolve current ownership again after separation or loss of a vessel."""
        return self._session.people.owner(self.holder(key))

    def held(self, body: str) -> tuple[str, ...]:
        body = label(body)
        self._session.people.owner(body)
        return tuple(k for k, changes in self._history.items() if changes[-1].body == body)

    def _available(self, key: str) -> tuple[str, ...]:
        gift = self.get(key)
        if gift.dormant or not set(gift.traits).issubset(
                self._session.people.body(self.holder(key)).traits):
            return ()
        return gift.expressions

    def expressions(self, body: str) -> frozenset[str]:
        """Physical prerequisites only. Check attention, skill and circumstances separately."""
        return frozenset(effect for key in self.held(body) for effect in self._available(key))

    def _record(self, key, entry, *fields) -> GiftChange:
        if entry.agreement is not None:
            del self._offers[entry.agreement]
        self._history.setdefault(key, []).append(entry)
        self._session._journal.append(["gift", entry.action, *fields])
        return entry

    def grant(self, key: str, body: str, gift: Gift, *, reason: str) -> GiftChange:
        """Establish a new instance, including a child's actual inherited expression."""
        key, body, reason = map(label, (key, body, reason))
        if key in self._history or key in self._session.lineages._sources or not isinstance(gift, Gift):
            raise ValueError("supply a fresh key and a Gift")
        owner = self._session.people.owner(body)
        entry = GiftChange(self._session.now, "grant", body, owner, gift, reason)
        return self._record(key, entry, key, body, asdict(gift), reason)

    def change(self, key: str, gift: Gift, *, reason: str) -> GiftChange:
        """Record a correction, awakening, loss of function or further development."""
        key, reason = label(key), label(reason)
        if not isinstance(gift, Gift):
            raise TypeError("expected a Gift")
        entry = GiftChange(self._session.now, "change", self.holder(key), self.owner(key),
                           gift, reason)
        return self._record(key, entry, key, asdict(gift), reason)

    def _scope(self, source, body, impressions):
        return (source, len(self._history[source]), self.owner(source), body,
                self._session.people.owner(body), frozenset(impressions))

    def bind(self, agreement: str, source: str, body: str, *, impressions=()) -> None:
        """Before answers, tie a proposal to one move or one specified copy.

        An empty list means moving the original. A change of source, donor or
        recipient calls for a new proposal. The GM supplies the spoken terms.
        """
        agreement, source, body = map(label, (agreement, source, body))
        impressions = tuple(dict.fromkeys(_labels(impressions)))
        gift = self.get(source)
        if impressions:
            if not set(impressions).issubset(gift.impressions):
                raise ValueError("these impressions cannot be separated")
        elif not gift.movable or body == self.holder(source):
            raise ValueError("requires a separable gift and a different vessel")
        social = self._session.social
        parties = social.proposal(agreement).participants
        if agreement in self._offers or social.answers(agreement):
            raise ValueError("bind a fresh proposal before any answer")
        if not {self.owner(source), self._session.people.owner(body)}.issubset(parties):
            raise ValueError("both owners must be able to answer")
        self._offers[agreement] = self._scope(source, body, impressions)
        self._session._journal.append(["gift", "bind", agreement, source, body, impressions])

    def _transmission(self, action, source, body, gift, permission, cost, reason, agreement):
        c = self._session
        donor, owner = self.owner(source), c.people.owner(body)
        if agreement is not None:
            agreement = label(agreement)
            effects = gift.expressions if action == "copy" else ()
            if (self._offers.get(agreement) != self._scope(source, body, effects)
                    or not c.social.agreed(agreement)):
                raise ValueError("requires an accepted proposal for this exact transfer")
        return GiftChange(c.now, action, body, owner, gift, label(reason),
                          source, self.holder(source), donor, label(permission), label(cost),
                          agreement)

    def move(self, key: str, body: str, *, permission: str, cost: str, reason: str,
             agreement: str | None = None) -> GiftChange:
        """Move the one object. The GM records authority and cost even without consent.

        A named agreement requires actual assent. It never enacts a transfer
        on its own. The keeper decides how and where the transfer is possible.
        """
        key, body = label(key), label(body)
        gift = self.get(key)
        if not gift.movable or body == self.holder(key):
            raise ValueError("requires a separable gift and a different vessel")
        entry = self._transmission("move", key, body, gift, permission, cost, reason, agreement)
        return self._record(key, entry, key, body, entry.permission, entry.cost, entry.reason,
                            entry.agreement)

    def copy(self, source: str, key: str, body: str, gift: Gift, *, permission: str,
             cost: str, reason: str, agreement: str | None = None) -> GiftChange:
        """Create only a specified impression. No original, skill or social office moves."""
        source, key, body = map(label, (source, key, body))
        if (key in self._history or key in self._session.lineages._sources
                or not isinstance(gift, Gift) or gift.kind != "impression"):
            raise ValueError("supply a fresh key and an impression")
        available = set(self.get(source).impressions).intersection(self._available(source))
        if not gift.expressions or not available.issuperset(gift.expressions):
            raise ValueError("only currently accessible, separable impressions can be copied")
        entry = self._transmission("copy", source, body, gift, permission, cost, reason, agreement)
        return self._record(key, entry, source, key, body, asdict(gift), entry.permission,
                            entry.cost, entry.reason, entry.agreement)

    def _replay(self, event):
        match event:
            case ["grant", key, body, dict() as gift, reason]:
                self.grant(key, body, Gift(**gift), reason=reason)
            case ["change", key, dict() as gift, reason]:
                self.change(key, Gift(**gift), reason=reason)
            case ["bind", agreement, source, body, impressions]:
                self.bind(agreement, source, body, impressions=impressions)
            case ["move", key, body, permission, cost, reason, agreement]:
                self.move(key, body, permission=permission, cost=cost, reason=reason,
                          agreement=agreement)
            case ["copy", source, key, body, dict() as gift, permission, cost, reason, agreement]:
                self.copy(source, key, body, Gift(**gift), permission=permission, cost=cost,
                          reason=reason, agreement=agreement)
            case _:
                raise ValueError("unknown gift event")
