"""A single physical delivery can feed roots or a cultivator, never both."""

from dataclasses import KW_ONLY, dataclass
from fractions import Fraction

from .background_careers import _occupied
from .background_news import _check, _latest
from .background_refining import _Refining
from .geography import _fields, label
from .harvest import _count
from .routes import minutes


def _site(c, vein, place):
    c.atlas.vein(vein)
    if c.atlas._sites[vein] != place:
        raise ValueError("use the vein's own site")


def _component(name):
    return name.replace("%", "%25").replace("/", "%2F")


@dataclass(frozen=True, slots=True)
class SetDraw:
    """Change one branch. The atlas still apportions the actual flow among all draws."""

    vein: str
    branch: str
    rate: int | Fraction
    _: KW_ONLY
    house: str = ""
    institution: str = ""
    motion: str = ""

    def __post_init__(self):
        _fields(self, required=("vein", "branch"))
        for name in ("house", "institution", "motion"):
            if getattr(self, name) != "":
                _fields(self, required=(name,))
        if bool(self.house) == bool(self.institution) or self.motion and self.house:
            raise ValueError("identify a household or an institution, with motions for courts only")
        value = Fraction(self.rate) if isinstance(self.rate, str) else self.rate
        object.__setattr__(self, "rate", minutes(value, "branch rate"))

    @property
    def office(self):
        return f"water/{_component(self.vein)}/{_component(self.branch)}"

    @property
    def terms(self):
        return f"Set {self.office} to {self.rate} qi per local minute."

    def validate(self, c, body, place):
        _site(c, self.vein, place)
        if self.house:
            c.people.community(self.house)
        else:
            c.institutions.get(self.institution)
            if self.motion:
                c.courts.get(self.institution)

    def claims(self, c, body, place):
        yield f"rate/{len(self.vein)}/{self.vein}/{self.branch}"
        if self.house:
            yield f"read/right/{len(self.house)}/{self.house}/{self.office}"
        else:
            yield f"read/court/{self.institution}/{self.office}"
        if self.motion:
            yield f"read/motion/{self.motion}"

    def prompt(self, c, owner):
        if not self.motion:
            return self.terms
        _, report = _latest(c, owner, f"ruling/{self.motion}")
        if report and report.statement == self.terms:
            return report.statement
        return ""

    def _mandate(self, c, owner):
        if not c.institutions.has(self.institution, owner, self.office):
            return "No current power to set this branch."
        scope = self.institution, self.office
        procedures = c.courts._procedures.get(scope, ())
        if not self.motion:
            return "A vote is required for this branch." if procedures else ""
        motion = c.courts._motions.get(self.motion)
        if (not motion or not motion.passed or (motion.polity, motion.scope) != scope
                or motion.text != self.terms or motion.procedure != procedures[-1]
                or self.motion in c.atlas._enacted_draws):
            return "No unused ruling on these terms under the current procedure."
        if any(other.passed and (other.polity, other.scope) == scope
               and other.closed > motion.closed for other in c.courts._motions.values()):
            return "A later ruling supersedes these terms."
        _, report = _latest(c, owner, f"ruling/{self.motion}")
        if not self.prompt(c, owner) or report.received < motion.closed:
            return "The operator has not received this ruling."
        return ""

    def blocked(self, c, body, place, protected):
        owner = c.people.owner(body)
        if owner in protected:
            return "The operator retains this decision."
        try:
            c.harvest._present(body, place)
            c.endurance.require(body, "draw")
            if _occupied(c, owner, place, 0):
                return "The operator is occupied."
            if self.house:
                if not c.households.can_act(self.house, self.office, owner, place=place):
                    return "This person does not hold the right to the branch."
            elif issue := self._mandate(c, owner):
                return issue
        except (ValueError, KeyError):
            return "The operator or authority is unavailable."
        if c.atlas.demands(self.vein).get(self.branch, 0) == self.rate:
            return "This branch already has that rate."
        return ""

    def apply(self, c, body, place, key, reason):
        self.validate(c, body, place)
        _check(self, c, body, place)
        updated = c.atlas.demands(self.vein)
        updated[self.branch] = self.rate
        c.atlas.set_draw(self.vein, updated, reason=reason)
        if self.motion:
            c.atlas._enacted_draws.add(self.motion)
        c.tell(c.people.owner(body), self.office, key, self.terms)
        return self.terms


@dataclass(frozen=True, slots=True)
class ChannelQi(_Refining):
    """Take only unspent qi delivered during a completed local sitting."""

    vein: str
    branch: str
    amount: int
    pool: str
    yielded: int
    method: str
    minutes: int
    _: KW_ONLY
    cost_pool: str = ""
    cost: int = 0

    def __post_init__(self):
        _fields(self, required=("vein", "branch"))
        self._terms(_count(self.amount))

    def validate(self, c, body, place):
        _site(c, self.vein, place)
        _Refining.validate(self, c, body, place)

    def claims(self, c, body, place):
        return (f"draw/{len(self.vein)}/{self.vein}/{self.branch}",)

    def _supply(self, c, body, place, world, start):
        owner = c.people.owner(body)
        try:
            uses = dict.fromkeys(("refine", self.method))
            earliest = max(c.background._last_present.get(owner, 0),
                           c.endurance.usable_since(body, *uses),
                           c.reserves.history(body, self.pool)[-1].when)
            if self.cost:
                earliest = max(earliest, c.reserves.history(body, self.cost_pool)[-1].when)
            if c.history.reading_at(world, earliest) > start:
                return "Allow a whole sitting after the last interruption."
            amount, _ = c.reserves._available(self.vein, self.branch, self.amount, start)
        except (ValueError, KeyError):
            return "No full sitting at an established vein."
        if amount < self.amount:
            return "Insufficient unclaimed delivery during this sitting."
        return ""

    def _input(self, c, body, key, reason):
        now = c.reading(c.atlas.place(c.atlas.position(body)).world)
        c.reserves._draw(body, key, self.vein, self.branch, self.amount, since=now - self.minutes)
        return key, self.amount

    def apply(self, c, body, place, key, reason):
        self.validate(c, body, place)
        if (body, label(key)) in c.reserves._lots:
            raise ValueError("the new intake key is already in use")
        return _Refining.apply(self, c, body, place, key, reason)


ACTIONS = (SetDraw, ChannelQi)
