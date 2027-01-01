"""XI.12–13. A personal answer, a public ceremony and a household ruling are separate."""

from dataclasses import KW_ONLY, dataclass, replace

from .background_news import _check
from .background_social import _Pair
from .geography import _fields
from .lineages import Birth


def _family(c, a, b):
    for key in c.households._between.get(frozenset((a, b)), ()):
        yield key, c.households._questions[key], c.social.proposal(key)


def _latest(c, key):
    return {entry.person: entry.decision for entry in c.social.answers(key)}


class _Together(_Pair):
    __slots__ = ()

    def reserved(self, c, protected):
        return c.people._owners.get(self.guest) in protected

    def claims(self, c, body, place):
        return (*_Pair.claims(self, c, body, place), f"agreement/{self.proposal}")


class _Offer(_Pair):
    __slots__ = ()

    def reserved(self, c, protected):
        return not self.review and c.people._owners.get(self.guest) in protected

    def _previous(self, c, owner):
        other = c.people.owner(self.guest)
        if isinstance(self, OfferKinship):
            rows = c.households.kin_history(self.house, other, owner, self.relation)
            if rows and rows[-1].accepted:
                return "The household already recognises this tie."
        for key, old, proposal in _family(c, owner, other):
            if type(self) is not type(old):
                continue
            if isinstance(self, OfferMarriage):
                current = c.households.match(key)
                if current.ended is not None:
                    continue
                if current.celebrated is not None:
                    return "The existing marriage has yet to end."
                same = (self.residence, self.succession) == (old.residence, old.succession)
            else:
                if (self.house, self.relation, owner) != (old.house, old.relation, proposal.proposer):
                    continue
                if proposal.consequences != old.binding(c, owner, other):
                    continue
                same = self.duties == old.duties
            if same:
                return "These terms were already offered."
            if not {"decline", "withdraw"}.intersection(_latest(c, key).values()):
                return "A previous arrangement is still open."
        return ""

    def prompt(self, c, owner):
        if self.guest not in c.people._owners or self._previous(c, owner):
            return ""
        return self.terms

    def blocked(self, c, body, place, protected):
        # A reviewed offer can reach a player. It never supplies the player's answer.
        if self.review:
            protected = protected - {c.people.owner(self.guest)}
        if issue := self._available(c, body, place, protected, talk=True, attending=True):
            return issue
        return self._previous(c, c.people.owner(body))

    def apply(self, c, body, place, key, reason):
        self._check(c, body, place)
        c.scenes.unused(key)
        owner, other = c.people.owner(body), c.people.owner(self.guest)
        h = c.households
        if isinstance(self, OfferMarriage):
            consequences = h.marriage_terms(owner, other, residence=self.residence,
                                            succession=self.succession)
        else:
            consequences = self.binding(c, owner, other)
        c.social.propose(key, owner, (owner, other), self.terms, consequences=consequences)
        if isinstance(self, OfferMarriage):
            h.negotiate(key, owner, other, residence=self.residence, succession=self.succession)
        c.social.answer(key, owner, "accept")
        speech = self.spoken(c) if isinstance(self, OfferKinship) else self.terms
        c.scenes.say(key, body, f"family/{key}", speech, source=self.source,
                     to=(self.guest,), recognised_by=(other,))
        h._questions[key] = self
        h._between.setdefault(frozenset((owner, other)), []).append(key)
        return f"{owner} made the offer {key}. {other} has yet to answer."


@dataclass(frozen=True, slots=True)
class OfferMarriage(_Offer):
    """Offer specific living arrangements and succession terms without conveying title."""

    guest: str
    residence: str
    succession: str
    words: str
    source: str
    _: KW_ONLY
    review: bool = False

    def __post_init__(self):
        _fields(self, required=("guest", "residence", "succession", "words", "source"))
        if type(self.review) is not bool:
            raise TypeError("state whether to pause after speaking")

    @property
    def terms(self):
        return f"{self.words}\nResidence — {self.residence}\nSuccession — {self.succession}"


@dataclass(frozen=True, slots=True)
class OfferKinship(_Offer):
    """Invite the guest to petition as the speaker's foster, adopted or sworn relative."""

    guest: str
    house: str
    relation: str
    duties: str
    words: str
    source: str
    _: KW_ONLY
    review: bool = False

    def __post_init__(self):
        _fields(self, required=("guest", "house", "relation", "duties", "words", "source"))
        if type(self.review) is not bool:
            raise TypeError("state whether to pause after speaking")

    def validate(self, c, body, place):
        _Pair.validate(self, c, body, place)
        c.people.community(self.house)

    def binding(self, c, owner, other):
        # A ruling retires a petition even when it is reversed in the same minute.
        rows = c.households.kin_history(self.house, other, owner, self.relation)
        return f"Petition for kinship {(self.house, other, owner, self.relation, len(rows))!r}"

    def claims(self, c, body, place):
        yield from _Pair.claims(self, c, body, place)
        yield f"read/kin/{len(self.house)}/{self.house}/{c.people.owner(body)}"

    def spoken(self, c):
        name = c.people.community(self.house).name
        return f"{self.words}\nHouse — {name}\nRelation — {self.relation}\nDuties — {self.duties}"

    @property
    def terms(self):
        return f"{self.words}\nHouse — {self.house}\nRelation — {self.relation}\nDuties — {self.duties}"


@dataclass(frozen=True, slots=True)
class AnswerFamily(_Together):
    """Answer exact terms in person. A later change of mind names the earlier answer."""

    guest: str
    proposal: str
    decision: str
    words: str
    source: str
    _: KW_ONLY
    terms: str
    previous: str = ""

    def __post_init__(self):
        _fields(self, required=("guest", "proposal", "decision", "words", "source", "terms"))
        if self.decision not in ("accept", "decline", "undecided", "withdraw"):
            raise ValueError("give an explicit answer")
        if self.previous not in ("", "accept", "undecided") or self.decision == self.previous:
            raise ValueError("an answer must be new and cannot reverse a closed refusal")
        if self.decision == "withdraw" and not self.previous:
            raise ValueError("there must be a prior answer to withdraw")

    def claims(self, c, body, place):
        yield from _Together.claims(self, c, body, place)
        offer = c.households._questions.get(self.proposal)
        if isinstance(offer, OfferKinship):
            yield f"read/kin/{len(offer.house)}/{offer.house}/{c.people.owner(body)}"

    def prompt(self, c, owner):
        offer = c.households._questions.get(self.proposal)
        if offer is None or self.terms != offer.terms:
            return ""
        p = c.social.proposal(self.proposal)
        if (set(p.participants) != {owner, c.people._owners.get(self.guest)}
                or owner not in c.scenes._heard[self.proposal]):
            return ""
        latest = _latest(c, self.proposal)
        if latest.get(owner, "") != self.previous or {"decline", "withdraw"}.intersection(latest.values()):
            return ""
        if (isinstance(offer, OfferMarriage)
                and c.households.match(self.proposal).celebrated is not None):
            return ""
        if isinstance(offer, OfferKinship):
            if p.consequences != offer.binding(c, *p.participants):
                return ""
        return c.scenes.speech(self.proposal).words

    def blocked(self, c, body, place, protected):
        if issue := self._available(c, body, place, protected, talk=True, attending=True):
            return issue
        if not self.prompt(c, c.people.owner(body)):
            return "No matching proposal awaits this answer."
        return ""

    def apply(self, c, body, place, key, reason):
        self._check(c, body, place)
        c.scenes.unused(key)
        owner = c.people.owner(body)
        c.social.answer(self.proposal, owner, self.decision)
        c.scenes.say(key, body, f"family/{self.proposal}", self.words, source=self.source,
                     to=(self.guest,), recognised_by=(c.people.owner(self.guest),))
        return f"{owner} answered {self.proposal} with {self.decision}."


class _Marriage(_Together):
    __slots__ = ()

    def reserved(self, c, protected):
        if _Together.reserved(self, c, protected):
            return True
        if isinstance(self, CelebrateMarriage) and self.proposal in c.households._matches:
            return bool(protected.intersection(c.social.proposal(self.proposal).participants))
        return False

    def blocked(self, c, body, place, protected):
        if issue := self._available(c, body, place, protected, talk=False, attending=True):
            return issue
        try:
            match = c.households.match(self.proposal)
        except KeyError:
            return "No such marriage negotiation."
        pair = {c.people.owner(body), c.people.owner(self.guest)}
        if pair != set(match.partners):
            return "Only the two named partners can take this step."
        if isinstance(self, CelebrateMarriage):
            if match.celebrated is not None or not c.social.agreed(self.proposal):
                return "A fresh ceremony needs continuing agreement from all parties."
            if self.reserved(c, protected):
                return "A sponsor retains a personal decision."
        elif match.celebrated is None or match.ended is not None:
            return "No current union under this agreement."
        return ""


@dataclass(frozen=True, slots=True)
class CelebrateMarriage(_Marriage):
    guest: str
    proposal: str
    evidence: str

    def __post_init__(self):
        _fields(self, required=("guest", "proposal", "evidence"))

    def apply(self, c, body, place, key, reason):
        self._check(c, body, place)
        c.households.marry(self.proposal, evidence=self.evidence)
        return self.evidence


@dataclass(frozen=True, slots=True)
class SeparateMarriage(_Marriage):
    """Record a separation where the keeper has established the right to leave."""

    guest: str
    proposal: str
    cause: str

    def __post_init__(self):
        _fields(self, required=("guest", "proposal", "cause"))

    def apply(self, c, body, place, key, reason):
        self._check(c, body, place)
        c.households.dissolve(self.proposal, cause=self.cause)
        return self.cause


@dataclass(frozen=True, slots=True)
class RecogniseKin:
    """A holder of the household's register can rule on a tie, including a petition."""

    house: str
    authority: str
    person: str
    relative: str
    relation: str
    evidence: str
    _: KW_ONLY
    accepted: bool = True
    agreement: str = ""
    birth: str = ""

    def __post_init__(self):
        _fields(self, required=("house", "authority", "person", "relative", "relation", "evidence"))
        for name in ("agreement", "birth"):
            if getattr(self, name) != "":
                _fields(self, required=(name,))
        if self.agreement and self.birth:
            raise ValueError("rule on a petition or a reported birth separately")
        if self.person == self.relative:
            raise ValueError("name two different people")
        if type(self.accepted) is not bool:
            raise TypeError("state the finding of the household")

    def validate(self, c, body, place):
        c.people.community(self.house)
        if self.birth:
            entry = c.lineages.get(self.birth).change
            if (not isinstance(entry, Birth) or self.person != entry.person
                    or self.relative not in entry.parents):
                raise ValueError("name the child and a parent from this birth")
        else:
            c.social._pair(self.person, self.relative)

    def _office(self, c):
        # A designated registrar takes precedence even during a vacancy.
        try:
            c.households.holder(self.house, "register")
        except KeyError:
            return self.authority
        return "register"

    def claims(self, c, body, place):
        yield f"read/right/{len(self.house)}/{self.house}/{self._office(c)}"
        for who in (self.person, self.relative):
            yield f"kin/{len(self.house)}/{self.house}/{who}"
        if self.agreement:
            yield f"read/agreement/{self.agreement}"
            yield f"read/person/{self.relative}"
        if self.agreement or self.birth:
            yield f"read/person/{self.person}"

    def reserved(self, c, protected):
        return self.person in protected or self.relative in protected

    def blocked(self, c, body, place, protected):
        owner, h = c.people.owner(body), c.households
        if owner in protected or self.reserved(c, protected):
            return "A participant retains this decision."
        try:
            if (self.authority != self._office(c)
                    or not h.can_act(self.house, self.authority, owner, place=place)):
                return "The household register is in other hands."
        except KeyError:
            return "The household has granted no such authority."
        if self.birth:
            rows = c.background.history(self.birth)
            if not rows or not rows[0].successes:
                return "The scheduled birth has yet to be established."
            descent = c.lineages.descent(self.person)
            if not descent.born or self.relative not in descent.parents:
                return "This record does not establish the named parent."
        history = h.kin_history(self.house, self.person, self.relative, self.relation)
        if history and history[-1].accepted == self.accepted:
            return "This ruling is already on record."
        petitions = {key: (offer, p) for key, offer, p in _family(c, self.relative, self.person)
                     if isinstance(offer, OfferKinship) and p.proposer == self.relative
                     and (offer.house, offer.relation) == (self.house, self.relation)}
        if self.agreement:
            if self.agreement not in petitions:
                return "No petition for this exact tie."
            offer, proposal = petitions[self.agreement]
            if (proposal.consequences != offer.binding(c, self.relative, self.person)
                    or not c.social.agreed(self.agreement)):
                return "No joint petition for this exact tie."
            if any(c.people.experience(p).state == "ended" for p in (self.relative, self.person)):
                return "A living petition requires both parties."
        elif self.accepted and petitions:
            return "Resolve the petition on its actual terms."
        return ""

    def apply(self, c, body, place, key, reason):
        _check(self, c, body, place)
        c.households.recognise(self.house, self.person, self.relative, self.relation,
                               accepted=self.accepted, evidence=self.evidence)
        return self.evidence


@dataclass(frozen=True, slots=True)
class SettleHome:
    """Declare residence after arrival. A household affiliation needs the actual tie."""

    home: str
    _: KW_ONLY
    leave: str = ""
    house: str = ""
    relative: str = ""
    relation: str = ""

    def __post_init__(self):
        _fields(self, required=("home",))
        if self.leave != "":
            _fields(self, required=("leave",))
        if (self.house, self.relative, self.relation) != ("", "", ""):
            _fields(self, required=("house", "relative", "relation"))
        if self.home == self.leave:
            raise ValueError("choose distinct old and new homes")

    def validate(self, c, body, place):
        if not c.atlas.contains(self.home, place):
            raise ValueError("take up residence in this area only after arrival")
        if self.leave:
            c.atlas.place(self.leave)
        if self.house:
            c.people.community(self.house)
            c.social._pair(c.people.owner(body), self.relative)

    def claims(self, c, body, place):
        if self.house:
            yield f"read/kin/{len(self.house)}/{self.house}/{c.people.owner(body)}"

    def blocked(self, c, body, place, protected):
        owner = c.people.owner(body)
        if owner in protected:
            return "The person retains this decision."
        person = c.people.person(owner)
        if self.leave and self.leave not in person.homes:
            return "The named former home is no longer theirs."
        if self.house:
            community = c.people.community(self.house)
            if community.places and not any(c.atlas.contains(p, place) for p in community.places):
                return "This place is outside the household's established sites."
            ties = c.households.kin_history(self.house, owner, self.relative, self.relation)
            if not ties or not ties[-1].accepted:
                return "This household has yet to recognise the tie."
        if self.home in person.homes and not self.leave and (
                not self.house or self.house in person.households):
            return "The household and residence are already on record."
        return ""

    def apply(self, c, body, place, key, reason):
        self.validate(c, body, place)
        _check(self, c, body, place)
        owner = c.people.owner(body)
        p = c.people.person(owner)
        homes = tuple(home for home in p.homes if home != self.leave)
        households = (*p.households, self.house) if self.house else p.households
        c.people.revise_person(owner, replace(p, homes=(*homes, self.home), households=households),
                               reason=reason)
        return f"{owner} settled at {self.home}."


ACTIONS = (OfferMarriage, OfferKinship, AnswerFamily, CelebrateMarriage, SeparateMarriage,
           RecogniseKin, SettleHome)
