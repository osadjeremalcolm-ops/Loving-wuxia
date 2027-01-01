"""XIII.1, 7. Evidence lives at a place. An account can survive its disappearance."""

from dataclasses import asdict, dataclass, replace
from fractions import Fraction

from .channels import _number
from .geography import label
from .identity import _Record
from .routes import minutes
from .training import _distinct


@dataclass(frozen=True, slots=True)
class SignOfPassage(_Record):
    """Keep the sign itself separate from its private origin and possible conclusions."""

    source: str
    detail: str
    sense: str
    cause: str
    requires: tuple[str, ...] = ()
    hidden_by: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class Trace:
    site: str
    world: str
    local: Fraction
    expires: Fraction | None
    sign: SignOfPassage
    maker: str | None
    identity: str | None
    removed: str = ""


@dataclass(frozen=True, slots=True)
class Search:
    when: Fraction
    local: Fraction
    observer: str
    body: str
    site: str
    subject: str
    method: str
    senses: tuple[str, ...]
    context: tuple[str, ...]
    examined: tuple[str, ...]
    found: tuple[str, ...]
    spent: Fraction


class Traces:
    def __init__(self, session):
        self._session = session
        self._marks: dict[str, Trace] = {}
        self._visits: list[Search] = []

    def _log(self, *event):
        self._session._journal.append(["trace", *event])

    def get(self, key) -> Trace:
        return self._marks[label(key)]

    def leave(self, key, site, sign: SignOfPassage, *, maker=None, life=None) -> Trace:
        """A present body can leave many signs. A fallen tree may leave one too."""
        key, site = label(key), label(site)
        if key.startswith("notice/"):
            seed = self._session.adventures._waiting.get(key[len("notice/"):])
            if seed and seed.notice:
                raise ValueError("this sign is reserved for a future opening")
        if key in self._marks or not isinstance(sign, SignOfPassage):
            raise ValueError("identify a new sign")
        c, identity = self._session, None
        world = c.atlas.place(site).world
        c.interiors._require(world)
        if maker is not None:
            maker = label(maker)
            identity = c.people.owner(maker)
            if c.atlas.position(maker) != site or c.people.experience(identity).state == "ended":
                raise ValueError("use the actual site and time of this sign")
        local = c.reading(world)
        if life is not None:
            life = minutes(life, positive=True)
        row = Trace(site, world, local, None if life is None else local + life,
                    sign, maker, identity)
        self._marks[key] = row
        self._log("leave", key, site, asdict(sign), maker, life)
        return row

    def intact(self, key) -> bool:
        mark = self.get(key)
        c = self._session
        return (not mark.removed and c.interiors.active(mark.world)
                and (mark.expires is None or c.reading(mark.world) < mark.expires))

    def erase(self, key, *, reason):
        key, reason = label(key), label(reason)
        if not self.intact(key):
            raise ValueError("that sign has already gone")
        self._marks[key] = replace(self.get(key), removed=reason)
        self._log("erase", key, reason)

    def search(self, body, subject, *, method, senses, examined, context=(), spent=0) -> Search:
        """The keeper selects the ground covered. Judge an uninterrupted look at its end."""
        row = self._search(body, subject, method=method, senses=senses, examined=examined,
                           context=context, spent=spent)
        self._log("search", row.body, row.subject, row.method, row.senses, row.examined,
                  row.context, row.spent)
        return row

    def _perceptible(self, key, senses, context):
        sign = self.get(key).sign
        return (sign.sense in senses and set(sign.requires) <= set(context)
                and not set(sign.hidden_by) & set(context))

    def _search(self, body, subject, *, method, senses, examined, context, spent) -> Search:
        """A survey can own the same observation and its single time debit."""
        body, subject, method = map(label, (body, subject, method))
        senses, examined, context = map(_distinct, (senses, examined, context))
        c = self._session
        observer = c.people.owner(body)
        site = c.atlas.position(body)
        c.harvest._present(body, site)
        if (not senses or not set(senses) <= set(c.people.body(body).senses)
                or not c.people.mind(observer).can_sense(body)):
            raise ValueError("the searcher must actually have these senses")
        if any(self.get(k).site != site for k in examined):
            raise ValueError("search the ground the observer can reach")
        world = c.atlas.place(site).world
        spent = minutes(spent)
        if spent:
            duration = c.reference_duration(world, spent)
            c.intervals.require_clear(duration)
            c._advance(duration)
        found = []
        for key in examined:
            sign = self.get(key).sign
            if self.intact(key) and self._perceptible(key, senses, context):
                c._receive(observer, subject, sign.source, sign.detail)
                found.append(key)
        row = Search(c.now, c.reading(world), observer, body, site, subject, method,
                     senses, context, examined, tuple(found), spent)
        self._visits.append(row)
        return row

    def visits(self, observer, subject=None) -> tuple[Search, ...]:
        observer = label(observer)
        return tuple(row for row in self._visits if row.observer == observer
                     and (subject is None or row.subject == subject))

    def makers(self, observer, subject) -> frozenset[str]:
        """GM only. Distinct actual individuals behind examined signs, excluding rumours."""
        return frozenset(self.get(k).identity for row in self.visits(observer, label(subject))
                         for k in row.found if self.get(k).identity is not None)

    def _replay(self, event):
        match event:
            case ["leave", key, site, dict() as data, maker, life]:
                self.leave(key, site, SignOfPassage(**data), maker=maker,
                           life=None if life is None else _number(life))
            case ["erase", key, reason]:
                self.erase(key, reason=reason)
            case ["search", body, subject, method, senses, examined, context, spent]:
                self.search(body, subject, method=method, senses=senses, examined=examined,
                            context=context, spent=_number(spent))
            case _:
                raise ValueError("invalid search event")
