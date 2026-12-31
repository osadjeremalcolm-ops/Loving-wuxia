"""X.3 and X.5. Deeds, outstanding relations, particular honours and their anchors."""

from dataclasses import asdict, dataclass, replace
from fractions import Fraction

from .geography import label
from .identity import _Record


@dataclass(frozen=True, slots=True)
class Deed:
    when: Fraction
    local: Fraction
    place: str
    actor: str
    action: str
    intention: str


@dataclass(frozen=True, slots=True)
class Tie:
    when: Fraction
    deed: str
    affected: str
    effect: str
    responsibility: str
    outstanding: str
    settled: Fraction | None = None
    reason: str = ""


@dataclass(frozen=True, slots=True)
class Merit:
    """One recognised benefit, in its own units. Keep each grant distinct."""

    when: Fraction
    deed: str
    by: str
    benefit: str
    holder: str
    remaining: int
    transferable: bool
    reason: str


@dataclass(frozen=True, slots=True)
class Binding(_Record):
    """The keeper determines whether the named conditions really apply."""

    kind: str
    source: str
    anchor: str
    trigger: str
    effect: str
    support: str
    release: str
    duration: str
    reach: str
    exceptions: str = ""


@dataclass(frozen=True, slots=True)
class Invocation:
    when: Fraction
    target: str
    result: str


@dataclass(frozen=True, slots=True)
class Bond:
    when: Fraction
    rule: Binding
    proposal: str | None
    tie: str | None
    invocations: tuple[Invocation, ...] = ()
    released: Fraction | None = None
    reason: str = ""


def _units(uses):
    if type(uses) is not int or uses <= 0:
        raise ValueError("specify a positive number of uses")


def _new(key, registry):
    key = label(key)
    if key in registry:
        raise ValueError("duplicate record")
    return key


class Karma:
    """Private evidence. Use Social for divergent views and tell for actual accounts."""

    def __init__(self, session):
        self._session = session
        self._deeds: dict[str, Deed] = {}
        self._ties: dict[str, Tie] = {}
        self._grants: dict[str, list[Merit]] = {}
        self._bonds: dict[str, Bond] = {}

    def _log(self, *event):
        self._session._journal.append(["karma", *event])

    def record(self, key: str, actor: str, action: str, *, place: str, intention: str) -> Deed:
        key = _new(key, self._deeds)
        c = self._session
        actor, action, place, intention = map(label, (actor, action, place, intention))
        c.people.person(actor)
        world = c.atlas.place(place).world
        c.interiors._require(world)
        entry = Deed(c.now, c.reading(world), place, actor, action, intention)
        self._deeds[key] = entry
        self._log("record", key, actor, action, place, intention)
        return entry

    def deed(self, key: str) -> Deed:
        return self._deeds[label(key)]

    def tie(self, key: str, deed: str, affected: str, *, effect: str, responsibility: str,
            outstanding: str) -> Tie:
        key = _new(key, self._ties)
        deed, affected, effect, responsibility, outstanding = map(
            label, (deed, affected, effect, responsibility, outstanding))
        self.deed(deed)
        self._session.people.person(affected)
        t = Tie(self._session.now, deed, affected, effect, responsibility, outstanding)
        self._ties[key] = t
        self._log("tie", key, deed, affected, effect, responsibility, outstanding)
        return t

    def relation(self, key: str) -> Tie:
        return self._ties[label(key)]

    def unresolved(self, person: str) -> tuple[str, ...]:
        person = label(person)
        self._session.people.person(person)
        return tuple(k for k, t in self._ties.items() if t.settled is None
                     and person in (t.affected, self.deed(t.deed).actor))

    def settle(self, key: str, *, reason: str) -> Tie:
        key, reason = label(key), label(reason)
        old = self.relation(key)
        if old.settled is not None:
            raise ValueError("already settled")
        entry = replace(old, settled=self._session.now, reason=reason)
        self._ties[key] = entry
        self._log("settle", key, reason)
        return entry

    def award(self, key: str, deed: str, holder: str, *, by: str, benefit: str, uses=1,
              transferable=False) -> Merit:
        key = _new(key, self._grants)
        deed, holder, by, benefit = map(label, (deed, holder, by, benefit))
        self.deed(deed)
        self._session.people.person(holder)
        _units(uses)
        if type(transferable) is not bool:
            raise TypeError("specify whether a grant may pass to another person")
        grant = Merit(self._session.now, deed, by, benefit, holder, uses, transferable, "Award")
        self._grants[key] = [grant]
        self._log("award", key, deed, holder, by, benefit, uses, transferable)
        return grant

    def merit(self, key: str) -> Merit:
        return self._grants[label(key)][-1]

    def merit_history(self, key: str) -> tuple[Merit, ...]:
        return tuple(self._grants[label(key)])

    def _held(self, key, holder):
        grant = self.merit(key)
        if grant.holder != holder or not grant.remaining:
            raise ValueError("no such remaining benefit in this person's hands")
        self._session.people._active(holder)
        return grant

    def draw(self, key: str, holder: str, uses: int, *, reason: str) -> Merit:
        key, holder, reason = map(label, (key, holder, reason))
        _units(uses)
        old = self._held(key, holder)
        if uses > old.remaining:
            raise ValueError("insufficient uses of this grant")
        entry = replace(old, when=self._session.now, remaining=old.remaining - uses, reason=reason)
        self._grants[key].append(entry)
        self._log("draw", key, holder, uses, reason)
        return entry

    def transfer(self, key: str, holder: str, recipient: str, *, reason: str) -> Merit:
        """Transfer the unspent remainder as a whole."""
        key, holder, recipient, reason = map(label, (key, holder, recipient, reason))
        old = self._held(key, holder)
        self._session.people.person(recipient)
        if holder == recipient or not old.transferable:
            raise ValueError("cannot transfer this grant")
        entry = replace(old, when=self._session.now, holder=recipient, reason=reason)
        self._grants[key].append(entry)
        self._log("transfer", key, holder, recipient, reason)
        return entry

    def bind(self, key: str, rule: Binding, *, proposal=None, tie=None) -> Bond:
        """Assent is checked at the swearing. Later release follows the recorded mechanism."""
        key = _new(key, self._bonds)
        if not isinstance(rule, Binding) or rule.kind not in ("oath", "thread", "blessing", "curse"):
            raise ValueError("expected an oath, thread, blessing or curse")
        if rule.kind == "thread" and tie is None:
            raise ValueError("a karmic thread needs an actual relation")
        if tie is not None:
            tie = label(tie)
            self.relation(tie)
        if rule.kind == "oath":
            proposal = label(proposal)
            self._session.martial.terms(proposal)
            if not self._session.social.agreed(proposal):
                raise ValueError("the exact terms need everyone's assent")
        elif proposal is not None:
            raise ValueError("use proposal for sworn terms only")
        item = Bond(self._session.now, rule, proposal, tie)
        self._bonds[key] = item
        self._log("bind", key, asdict(rule), proposal, tie)
        return item

    def binding(self, key: str) -> Bond:
        return self._bonds[label(key)]

    def active(self, key: str) -> bool:
        return self.binding(key).released is None

    def invoke(self, key: str, target: str, *, anchor: str, trigger: str, result: str) -> Invocation:
        key, target, anchor, trigger, result = map(label, (key, target, anchor, trigger, result))
        old = self.binding(key)
        self._session.people.person(target)
        if not self.active(key) or (anchor, trigger) != (old.rule.anchor, old.rule.trigger):
            raise ValueError("the active bond must match both anchor and occasion")
        event = Invocation(self._session.now, target, result)
        self._bonds[key] = replace(old, invocations=old.invocations + (event,))
        self._log("invoke", key, target, anchor, trigger, result)
        return event

    def release(self, key: str, *, reason: str) -> Bond:
        key, reason = label(key), label(reason)
        if not self.active(key):
            raise ValueError("already released")
        item = replace(self.binding(key), released=self._session.now, reason=reason)
        self._bonds[key] = item
        self._log("release", key, reason)
        return item

    def _replay(self, event):
        match event:
            case ["record", key, actor, action, place, why]:
                self.record(key, actor, action, place=place, intention=why)
            case ["tie", key, deed, affected, effect, responsibility, outstanding]:
                self.tie(key, deed, affected, effect=effect, responsibility=responsibility,
                         outstanding=outstanding)
            case ["settle", key, why]:
                self.settle(key, reason=why)
            case ["award", key, deed, who, by, benefit, uses, transferable]:
                self.award(key, deed, who, by=by, benefit=benefit, uses=uses,
                           transferable=transferable)
            case ["draw", key, who, uses, why]:
                self.draw(key, who, uses, reason=why)
            case ["transfer", key, who, recipient, why]:
                self.transfer(key, who, recipient, reason=why)
            case ["bind", key, dict() as data, proposal, tie]:
                self.bind(key, Binding(**data), proposal=proposal, tie=tie)
            case ["invoke", key, who, anchor, trigger, result]:
                self.invoke(key, who, anchor=anchor, trigger=trigger, result=result)
            case ["release", key, why]:
                self.release(key, reason=why)
            case _:
                raise ValueError("invalid karma event")
