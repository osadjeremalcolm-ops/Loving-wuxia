"""XI.3 and XI.10. An elective office, with a physical slate at the group's seat.

Candidates sign for themselves. Members can change their backing until the
count. The keeper sees the whole record. No news is sent to absent members.
"""

from dataclasses import dataclass, replace
from fractions import Fraction

from .background_groups import _claims, _rolls, _sense
from .geography import _fields, label


@dataclass(frozen=True, slots=True)
class Ballot:
    when: Fraction
    event: str
    voter: str
    candidate: str
    reason: str
    platform: str = ""  # A candidacy includes the candidate's own first vote.


@dataclass(frozen=True, slots=True)
class Contest:
    electorate: frozenset[str]
    incumbent: str | None
    posts: tuple
    ballots: tuple[Ballot, ...]
    closed: Fraction | None = None
    winner: str | None = None
    counted_by: str = ""

    @property
    def candidates(self):
        return {v.voter: v.platform for v in self.ballots if v.platform}

    @property
    def support(self):
        return {v.voter: v.candidate for v in self.ballots}

    @property
    def majority(self):
        counts = {}
        for person in self.support.values():
            counts[person] = counts.get(person, 0) + 1
            if counts[person] * 2 > len(self.electorate):
                return person
        return None


class Council:
    """A standing opportunity to challenge the mandate. Scheduled acts own replay."""

    def __init__(self, session):
        self._session = session
        self._rounds = {}

    def history(self, group):
        """Includes superseded contests. Only current() can supply a live count."""
        return tuple(self._rounds.get(label(group), ()))

    def _roll(self, group):
        c = self._session
        # A departure and return can yield exactly the same set of people in
        # the same minute. Use the positions of their actual appointments.
        members = c.groups.members(group)
        posts = _rolls(c, (group,)) + (len(c.organisations._rolls.get(group, ())),)
        spec = c.groups.spec(group)
        if spec.kind == "faction":
            parent = c.institutions.roll(spec.origin)
            posts += (tuple(i for i, r in enumerate(parent)
                            if r.person in members and r.until is None),)
        return members, c.groups.leader(group), posts

    def current(self, group):
        group = label(group)
        rounds = self._rounds.get(group)
        if (not rounds or rounds[-1].closed is not None or not self._session.groups.active(group)
                or self._session.organisations._groups(group)):
            return None
        last = rounds[-1]
        if (last.electorate, last.incumbent, last.posts) == self._roll(group):
            return last
        return None

    def _vote(self, group, ballot):
        current = self.current(group)
        if current is None:
            current = Contest(*self._roll(group), ())
            self._rounds.setdefault(group, []).append(current)
        self._rounds[group][-1] = replace(current, ballots=(*current.ballots, ballot))


class _AtSeat:
    __slots__ = ()

    def validate(self, c, body, place):
        if c.groups.seat(self.group) != place:
            raise ValueError("use the group's seat for the election")

    def _issue(self, c, body, place, protected):
        owner = c.people.owner(body)
        if owner in protected:
            return "The member keeps their own choice."
        if (not c.groups.active(self.group) or place != c.groups.seat(self.group)
                or owner not in c.groups.members(self.group)):
            return "Only a current member may act at the group's seat."
        if c.organisations._groups(self.group):
            return "Establish representation for the unnamed members before an election."
        try:
            c.harvest._present(body, place)
        except (KeyError, ValueError):
            return "The member is absent from the council."
        if not _sense(c, body):
            return "The member cannot consult the slate."
        return ""

    def claims(self, c, body, place):
        return tuple(_claims(c, self.group))

    def _check(self, c, body, place):
        if issue := self.blocked(c, body, place, c.background.protected()):
            raise ValueError(issue)


@dataclass(frozen=True, slots=True)
class Challenge(_AtSeat):
    """Stand for office and personally sign the first vote for this platform."""

    group: str
    platform: str

    def __post_init__(self):
        _fields(self, required=("group", "platform"))

    def prompt(self, c, owner):
        contest = c.groups.council.current(self.group)
        if owner in c.groups.members(self.group) and (not contest or owner not in contest.candidates):
            return f"{owner} can offer a platform to {self.group}."
        return ""

    def blocked(self, c, body, place, protected):
        if issue := self._issue(c, body, place, protected):
            return issue
        contest = c.groups.council.current(self.group)
        if contest and c.people.owner(body) in contest.candidates:
            return "This candidate has already declared a platform."
        return ""

    def apply(self, c, body, place, key, reason):
        self._check(c, body, place)
        owner = c.people.owner(body)
        ballot = Ballot(c.now, key, owner, owner, reason, self.platform)
        c.groups.council._vote(self.group, ballot)
        return f"{owner} stood for leadership of {self.group} and signed their own ballot."


@dataclass(frozen=True, slots=True)
class Back(_AtSeat):
    """A standing preference for a candidate, optionally conditional on exact terms."""

    group: str
    candidate: str
    platform: str = ""

    def __post_init__(self):
        _fields(self, required=("group", "candidate"))
        if self.platform != "":
            object.__setattr__(self, "platform", label(self.platform))

    def validate(self, c, body, place):
        super(Back, self).validate(c, body, place)
        c.people.person(self.candidate)

    def prompt(self, c, owner):
        contest = c.groups.council.current(self.group)
        if not contest or owner not in contest.electorate:
            return ""
        platform = contest.candidates.get(self.candidate)
        if (not platform or (self.platform and self.platform != platform)
                or contest.support.get(owner) == self.candidate):
            return ""
        return f"At the council seat {self.candidate} stands for “{platform}”."

    def blocked(self, c, body, place, protected):
        if issue := self._issue(c, body, place, protected):
            return issue
        if not self.prompt(c, c.people.owner(body)):
            return "There is no matching candidacy for a fresh ballot."
        return ""

    def apply(self, c, body, place, key, reason):
        self._check(c, body, place)
        owner = c.people.owner(body)
        contest = c.groups.council.current(self.group)
        c.people.perceive(body, _sense(c, body), contest.ballots[0].event,
                          c.people.person(self.candidate).name, contest.candidates[self.candidate])
        ballot = Ballot(c.now, key, owner, self.candidate, reason)
        c.groups.council._vote(self.group, ballot)
        return f"{owner} backed {self.candidate} in {self.group}."


@dataclass(frozen=True, slots=True)
class Resolve(_AtSeat):
    """Count the current slate. A tie or an absent majority leaves it open."""

    group: str

    def __post_init__(self):
        _fields(self, required=("group",))

    def prompt(self, c, owner):
        contest = c.groups.council.current(self.group)
        if contest and owner in contest.electorate and contest.majority:
            return f"{owner} can count the ballots at the seat of {self.group}."
        return ""

    def claims(self, c, body, place):
        claims = list(_claims(c, self.group))
        if contest := c.groups.council.current(self.group):
            claims.extend(f"person/{p}" for p in (contest.incumbent, contest.majority) if p)
        return tuple(claims)

    def reserved(self, c, protected):
        contest = c.groups.council.current(self.group)
        return bool(contest and (contest.majority in protected or any(
            r.person in protected and r.role == "leader" and r.until is None
            for r in c.institutions.roll(self.group))))

    def blocked(self, c, body, place, protected):
        if issue := self._issue(c, body, place, protected):
            return issue
        contest = c.groups.council.current(self.group)
        if not contest or not contest.majority:
            return "A majority of all current members has yet to choose a leader."
        if self.reserved(c, protected):
            return "This change of office needs a personal ruling."
        incumbents = [r for r in c.institutions.roll(self.group)
                      if r.role == "leader" and r.until is None]
        if (len(incumbents) > 1 or c.admissions.managed(self.group, "leader")
                or any(r.duties or r.powers != c.groups.powers for r in incumbents)):
            return "An existing procedure needs to settle this office."
        return ""

    def apply(self, c, body, place, key, reason):
        self._check(c, body, place)
        owner = c.people.owner(body)
        council = c.groups.council
        contest = council.current(self.group)
        winner = contest.majority
        supporters = sum(candidate == winner for candidate in contest.support.values())
        finding = f"{supporters} of {len(contest.electorate)} members of {self.group} chose {winner}."
        c.institutions._seat_leader(self.group, winner, by=owner, reason=f"{finding} {reason}")
        c.groups._record(self.group, "elect", winner, reason, other=owner)
        council._rounds[self.group][-1] = replace(contest, closed=c.now, winner=winner,
                                                 counted_by=owner)
        c.people.perceive(body, _sense(c, body), key, "Council count", finding)
        return finding


ACTIONS = (Challenge, Back, Resolve)
