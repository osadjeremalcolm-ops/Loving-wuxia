"""Seat-local sponsorships. Only copper actually handed over advances a drive."""

from dataclasses import dataclass, replace
from fractions import Fraction

from .background_groups import _claims, _sense
from .background_social import Support, _Pair
from .geography import _fields, label
from .harvest import _count


@dataclass(frozen=True, slots=True)
class Contribution:
    when: Fraction
    giver: str
    amount: int
    event: str


@dataclass(frozen=True, slots=True)
class Drive:
    when: Fraction
    leader: str
    recipient: str
    purpose: str
    target: int
    event: str
    gifts: tuple[Contribution, ...] = ()

    @property
    def paid(self):
        return sum(g.amount for g in self.gifts)

    @property
    def remaining(self):
        return self.target - self.paid

    @property
    def complete(self):
        return self.remaining == 0


class Aims:
    """Private receipts, reconstructed by replaying the original scheduled decisions."""

    def __init__(self, session):
        self._session = session
        self._drives = {}

    def get(self, group, aim) -> Drive:
        return self._drives[label(group), label(aim)]

    def _post(self, group, aim, drive, *witnesses):
        c = self._session
        for body in witnesses:
            c.people.perceive(body, _sense(c, body), drive.event, c.institutions.get(group).name,
                              f"{drive.purpose} has received {drive.paid} of {drive.target} copper.")
        self._drives[group, aim] = drive


@dataclass(frozen=True, slots=True)
class Launch(_Pair):
    """Open a voluntary collection with the intended recipient at the seat."""

    group: str
    aim: str
    guest: str
    purpose: str
    target: int

    def __post_init__(self):
        _fields(self, required=("group", "aim", "guest", "purpose"))
        _count(self.target)

    def validate(self, c, body, place):
        super(Launch, self).validate(c, body, place)
        if place != c.groups.seat(self.group):
            raise ValueError("open the drive at the group's seat")

    def prompt(self, c, owner):
        if (c.groups.active(self.group) and c.groups.leader(self.group) == owner
                and (self.group, self.aim) not in c.groups.aims._drives):
            return f"{owner} can call for support for {self.purpose}."
        return ""

    def blocked(self, c, body, place, protected):
        if issue := self._available(c, body, place, protected, talk=False, attending=True):
            return issue
        if c.people.owner(self.guest) in c.districts._funds:
            return "Public accounts use an appropriation."
        if not _sense(c, self.guest):
            return "The recipient must be able to see or hear the terms."
        if place != c.groups.seat(self.group) or not self.prompt(c, c.people.owner(body)):
            return "Only the current leader can open a fresh drive at the group's seat."
        return ""

    def claims(self, c, body, place):
        return (*_claims(c, self.group), *super(Launch, self).claims(c, body, place))

    def apply(self, c, body, place, key, reason):
        self._check(c, body, place)
        leader, recipient = c.people.owner(body), c.people.owner(self.guest)
        drive = Drive(c.now, leader, recipient, self.purpose, self.target, key)
        c.groups.aims._post(self.group, self.aim, drive, self.guest)
        return f"{leader} opened {self.aim} for {recipient} with a target of {self.target} copper."


@dataclass(frozen=True, slots=True, kw_only=True)
class Sponsor(Support):
    """A member gives a particular sum directly to the named beneficiary."""

    group: str
    aim: str

    def __post_init__(self):
        super(Sponsor, self).__post_init__()
        _fields(self, required=("group", "aim"))

    def validate(self, c, body, place):
        super(Sponsor, self).validate(c, body, place)
        if place != c.groups.seat(self.group):
            raise ValueError("consult the collection at the group's seat")

    def prompt(self, c, owner):
        drive = c.groups.aims._drives.get((self.group, self.aim))
        if (drive and not drive.complete and drive.purpose == self.reason
                and c.groups.active(self.group) and owner in c.groups.members(self.group)
                and c.people._owners.get(self.guest) == drive.recipient):
            return f"The local collection for {drive.purpose} still needs {drive.remaining} copper."
        return ""

    def blocked(self, c, body, place, protected):
        if issue := super(Sponsor, self).blocked(c, body, place, protected):
            return issue
        if place != c.groups.seat(self.group) or not self.prompt(c, c.people.owner(body)):
            return "No matching collection is open here to this member."
        if not _sense(c, body) or not _sense(c, self.guest):
            return "Both parties need to see or hear the terms."
        if self.amount > c.groups.aims.get(self.group, self.aim).remaining:
            return "This gift would exceed the target."
        return ""

    def claims(self, c, body, place):
        return (*_claims(c, self.group), *super(Sponsor, self).claims(c, body, place))

    def apply(self, c, body, place, key, reason):
        outcome = super(Sponsor, self).apply(c, body, place, key, reason)
        drive = c.groups.aims.get(self.group, self.aim)
        gift = Contribution(c.now, c.people.owner(body), self.amount, key)
        updated = replace(drive, gifts=(*drive.gifts, gift))
        c.groups.aims._post(self.group, self.aim, updated, body, self.guest)
        return f"{outcome} {self.aim} has received {updated.paid} of {drive.target} copper."


ACTIONS = (Launch, Sponsor)
