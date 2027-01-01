"""XIV.12–14. Physical barriers and overlapping claims at named posts.

A field finding can support one change on the map. History is rebuilt by the
background actions, while the atlas owns the current route effects and claims.
"""

from dataclasses import KW_ONLY, dataclass, replace
from fractions import Fraction

from .background_diplomacy import knows_accord
from .background_news import _check, _latest
from .geography import Claim, Environment, _fields, label
from .harvest import _count
from .training import _distinct


@dataclass(frozen=True, slots=True)
class PostChange:
    when: Fraction
    officer: str
    party: str
    claim: Claim
    barrier: Environment
    command: str
    guards: tuple[str, ...]
    event: str
    cause: str
    released: bool = False


def _key(post):
    return f"post/{post}"


class Frontiers:
    def __init__(self, session):
        self._session = session
        self._changes = {}
        self._used = set()

    def history(self, post):
        return tuple(self._changes.get(label(post), ()))

    def current(self, post):
        """Never treat a keeper's independent change to the map as our own barrier."""
        post = label(post)
        rows = self._changes.get(post)
        if rows:
            row = rows[-1]
            atlas = self._session.atlas
            if (not row.released and atlas._claims.get(_key(post)) == row.claim
                    and atlas._effects.get(_key(post)) == row.barrier):
                return row
        return None

    def staff(self, post):
        """Which members of this detail are still assigned, alive and here?"""
        row = self.current(post)
        if not row:
            return ()
        roll = self._session.forces.roll(row.command)
        return tuple(mark for mark in row.guards
                     if roll[mark].unavailable == _key(post)
                     and roll[mark].state == "present" and roll[mark].place == row.claim.place)

    def _record(self, post, row):
        c = self._session
        tag = _key(post)
        marks = self.staff(post) if row.released else row.guards
        roll = c.forces.roll(row.command)
        for mark in marks:
            duty = replace(roll[mark], unavailable="" if row.released else tag)
            c.forces.account(row.command, (mark,), duty, evidence=row.cause)
        c.atlas.set_claim(tag, None if row.released else row.claim, reason=row.cause)
        c.atlas.set_environment(tag, None if row.released else row.barrier, reason=row.cause)
        self._changes.setdefault(post, []).append(row)
        c.tell(row.officer, tag, row.party, row.cause)


@dataclass(frozen=True, slots=True)
class HoldPost:
    """Place a barrier after a specific, successful finding at the actual site."""

    post: str
    party: str
    command: str
    objective: str
    answer: str
    routes: tuple[str, ...]
    sign: str
    _: KW_ONLY
    turn: int = 1
    revision: int = 0
    guards: int = 1
    delay: int = 0
    layer: str = "surface"

    def __post_init__(self):
        _fields(self, required=("post", "party", "command", "objective", "answer", "sign", "layer"))
        object.__setattr__(self, "routes", _distinct(self.routes))
        if not self.routes:
            raise ValueError("name the crossings affected by this post")
        _count(self.guards)
        _count(self.turn)
        _count(self.revision, zero=True)
        _count(self.delay, zero=True)

    def validate(self, c, body, place):
        c.institutions.get(self.party)
        task = c.forces.objective(self.objective)
        if (task.place != place or self.command not in task.commands
                or c.forces.command(self.command).leader != c.people.owner(body)):
            raise ValueError("use the leader and site of this objective")
        for key in self.routes:
            route = c.atlas.route(key)
            if place not in (route.origin, route.destination):
                raise ValueError("limit the barrier to roads touching the post")

    def claims(self, c, body, place):
        return (_key(self.post), f"objective/{self.objective}", f"command/{self.command}",
                *(f"route/{route}" for route in self.routes))

    def prompt(self, c, owner):
        _, report = _latest(c, owner, f"field/{self.objective}")
        if report and report.source == self.command and report.statement == self.answer:
            return self.answer
        return ""

    def blocked(self, c, body, place, protected):
        owner = c.people.owner(body)
        try:
            c.endurance.require(body, "command")
        except ValueError as exc:
            return str(exc)
        if (owner in protected or owner in c.forces._owners
                or not c.institutions.has(self.party, owner, f"command/{self.command}")):
            return "The commissioned leader must still hold command."
        rows = c.frontiers.history(self.post)
        tag = _key(self.post)
        if (len(rows) != self.revision or tag in c.atlas._claims or tag in c.atlas._effects
                or rows and (not rows[-1].released or rows[-1].claim.place != place)):
            return "The post has changed or the barrier is already in place."
        turns = c.forces.history(self.objective)
        ref = self.objective, self.turn
        if (not self.prompt(c, owner) or len(turns) != self.turn or turns[-1].answer != self.answer
                or c.forces._operations.get(ref) != (self.party, self.command, True)
                or ref in c.frontiers._used or rows and turns[-1].when <= rows[-1].when):
            return "Require a fresh successful finding by this command."
        if len(self._detail(c, place)) < self.guards:
            return "Insufficient ready guards at the actual post."
        return ""

    def _detail(self, c, place):
        # Named people need separate voluntary assignments.
        ready = c.forces.present(self.command, place, ready=True)
        return tuple(sorted(ready.difference(c.people._people, c.people._bodies)))[:self.guards]

    def apply(self, c, body, place, key, reason):
        self.validate(c, body, place)
        _check(self, c, body, place)
        claim = Claim(place, self.party, "Control of passage", self.layer, self.sign)
        barrier = Environment(place, "Barrier", self.sign, reason, self.routes,
                              closed=not self.delay, delay=self.delay)
        row = PostChange(c.now, c.people.owner(body), self.party, claim, barrier, self.command,
                         self._detail(c, place), key, reason)
        c.frontiers._record(self.post, row)
        c.frontiers._used.add((self.objective, self.turn))
        return f"{self.sign} {reason}"


@dataclass(frozen=True, slots=True)
class OpenPost:
    """Carry out a treaty locally or lift a post under delegated domestic authority."""

    post: str
    party: str
    revision: int
    _: KW_ONLY
    treaty: str = ""
    conditions: tuple[str, ...] = ()

    def __post_init__(self):
        _fields(self, required=("post", "party"))
        _count(self.revision)
        object.__setattr__(self, "conditions", _distinct(self.conditions))
        if self.treaty != "" or self.conditions:
            _fields(self, required=("treaty",))

    def validate(self, c, body, place):
        c.institutions.get(self.party)

    def claims(self, c, body, place):
        row = c.frontiers.current(self.post)
        claims = [_key(self.post)]
        if self.treaty:
            claims.append(f"treaty/{self.treaty}")
        if row:
            claims.append(f"command/{row.command}")
            claims.extend(f"route/{r}" for r in row.barrier.routes)
        return tuple(claims)

    def prompt(self, c, owner):
        if not self.treaty:
            return f"Consider lifting {_key(self.post)}."
        _, report = _latest(c, owner, f"accord/{self.treaty}")
        return report.statement if report else ""

    def blocked(self, c, body, place, protected):
        owner = c.people.owner(body)
        row = c.frontiers.current(self.post)
        if (not row or row.claim.place != place or row.party != self.party
                or len(c.frontiers.history(self.post)) != self.revision):
            return "There is no matching barrier under this party here."
        power = "implement" if self.treaty else "withdraw"
        try:
            c.endurance.require(body, "command")
        except ValueError as exc:
            return str(exc)
        if owner in protected or not c.institutions.has(self.party, owner, f"{power}/{self.post}"):
            return "The officer lacks authority over this crossing."
        if self.treaty and (not knows_accord(c, owner, self.treaty)
                or self.treaty not in c.diplomacy.between(self.party)
                or not c.diplomacy.covers(self.treaty, place, _key(self.post),
                                          conditions=self.conditions)):
            return "Need a received, signed agreement covering this post and these conditions."
        return ""

    def apply(self, c, body, place, key, reason):
        _check(self, c, body, place)
        old = c.frontiers.current(self.post)
        row = replace(old, when=c.now, officer=c.people.owner(body), event=key, cause=reason,
                      released=True)
        c.frontiers._record(self.post, row)
        return f"Lifted the barrier at {self.post}. {reason}"


ACTIONS = (HoldPost, OpenPost)
