"""A dormant family gift needs its own evidence, bearer, time and payment."""

from dataclasses import KW_ONLY, dataclass, replace

from .background_inheritance import _book, _window
from .background_news import _check, _latest
from .geography import _fields
from .harvest import _count


@dataclass(frozen=True, slots=True)
class AwakenBlood:
    """Attempt a keeper-adjudicated awakening from a particular experienced cue."""

    key: str
    seal: str
    subject: str
    cue: str
    minutes: int
    finding: str
    _: KW_ONLY
    pool: str = ""
    cost: int = 0
    years: int = 0
    opened: bool = True

    def __post_init__(self):
        _fields(self, required=("key", "seal", "subject", "cue", "finding"))
        _count(self.minutes)
        _count(self.years, zero=True)
        _count(self.cost, zero=True)
        if type(self.opened) is not bool:
            raise TypeError("a finding must say whether the seal opened")
        if self.pool != "":
            _fields(self, required=("pool",))
        if bool(self.pool) != bool(self.cost):
            raise ValueError("give the reserve and cost together")

    def validate(self, c, body, place):
        if c.people.owner(body) != body:
            raise ValueError("choose this descendant's own body")

    def claims(self, c, body, place):
        return (f"gift/{self.key}",)

    def prompt(self, c, owner):
        index, report = _latest(c, owner, self.subject)
        if (report and report.statement == self.cue
                and (owner, self.key, self.subject, index) not in c.lineages._attempts):
            return report.statement
        return ""

    def blocked(self, c, body, place, protected):
        if body in protected or c.people.owner(body) != body:
            return "The bearer retains this choice."
        if not self.prompt(c, body):
            return "A fresh experience is required for this attempt."
        try:
            source = c.lineages.source(self.key)
            gift = c.gifts.get(self.key)
            history = c.gifts.history(self.key)
            if (not source.carried or history[0].owner != body or c.gifts.holder(self.key) != body
                    or gift.dormant != self.seal or not set(gift.traits) <= set(c.people.body(body).traits)):
                return "This is not the inherited, sealed gift in this form."
            if self.years and c.longevity.exposure(body).age < self.years:
                return "The bearer is still too young for this particular opening."
            if self.pool:
                c.reserves.check(body, {self.pool: self.cost})
            _, report = _latest(c, body, self.subject)
            since = max(report.received, history[-1].when, c.people.body_history(body)[-1].when,
                        c.background._last_present.get(body, 0))
            return _window(c, body, place, protected, self.minutes, since, "awaken", self.key)
        except (KeyError, ValueError):
            return "The lineage, form, age or required reserve is unconfirmed."

    def succeeds(self, c):
        return self.opened

    def apply(self, c, body, place, key, reason):
        _check(self, c, body, place)
        index, _ = _latest(c, body, self.subject)
        _book(c, key, place, self.minutes, "Test the inherited seal", body)
        if self.pool:
            c.reserves.spend(body, {self.pool: self.cost}, reason=reason)
        if self.opened:
            c.gifts.change(self.key, replace(c.gifts.get(self.key), dormant=""), reason=self.finding)
        c.lineages._attempts.add((body, self.key, self.subject, index))
        c.tell(body, f"awakening/{self.key}", key, self.finding)
        return self.finding
