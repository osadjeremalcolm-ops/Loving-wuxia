"""Scale VI. Compare a sustained effort with a demonstrated combat pace.

Use the keeper's local clock for each body and the existing interval for the
shared stopping point. The duration of a fight and proof of a repair stay with
the keeper. A reserve can refill while its owner's arm is still injured.
"""

from dataclasses import KW_ONLY, dataclass
from types import MappingProxyType

from .endurance import Effort, Pace
from .geography import Number, _fields, label
from .realms import realm
from .reserves import Reserve
from .routes import minutes


@dataclass(frozen=True, slots=True)
class Tempo:
    """Illustrative durations. Months and longer depend on the local calendar."""

    rank: int
    intense: str
    prolonged: str
    recovery: str
    intense_minutes: tuple[int, int] | None = None
    prolonged_minutes: tuple[int, int] | None = None


_DAY = 24 * 60
_WEEK = 7 * _DAY
TEMPOS = (
    Tempo(1, "5–15 minutes", "30 minutes–2 hours",
          "Rapid recovery from ordinary fatigue and minor damage.", (5, 15), (30, 120)),
    Tempo(2, "10–30 minutes", "1–4 hours",
          "Improved circulation accelerates muscle and tissue recovery.", (10, 30), (60, 240)),
    Tempo(3, "20–60 minutes", "2–8 hours",
          "Wound stabilisation and qi-assisted healing.", (20, 60), (120, 480)),
    Tempo(4, "1–3 hours", "6–24 hours",
          "Significant tissue repair and restored circulation.", (60, 180), (360, _DAY)),
    Tempo(5, "2–5 hours", "12 hours–2 days",
          "Preservation of bodily patterns and specialised reconstruction.",
          (120, 300), (720, 2 * _DAY)),
    Tempo(6, "3–8 hours", "1–4 days",
          "Restorative properties of an internal environment.", (180, 480), (_DAY, 4 * _DAY)),
    Tempo(7, "6–16 hours", "2–7 days",
          "Regeneration through multiple spiritual and biological cycles.",
          (360, 960), (2 * _DAY, _WEEK)),
    Tempo(8, "12–36 hours", "4–14 days",
          "Reconstruction of damaged channels and severe injuries through intact patterns.",
          (720, 2160), (4 * _DAY, 2 * _WEEK)),
    Tempo(9, "1–3 days", "1–4 weeks",
          "Independently coordinated healing, including during unconsciousness.",
          (_DAY, 3 * _DAY), (_WEEK, 4 * _WEEK)),
    Tempo(10, "2–5 days", "2–8 weeks",
          "Specialised regenerative laws.", (2 * _DAY, 5 * _DAY), (2 * _WEEK, 8 * _WEEK)),
    Tempo(11, "3–10 days", "1–3 months",
          "Sustained external and internal restorative environments.", (3 * _DAY, 10 * _DAY)),
    Tempo(12, "1–3 weeks", "2–6 months",
          "Manifestation of healing environments and reconstruction of extensive bodily damage.",
          (_WEEK, 3 * _WEEK)),
    Tempo(13, "2–8 weeks", "6 months–2 years",
          "Self-renewing regenerative systems.", (2 * _WEEK, 8 * _WEEK)),
    Tempo(14, "1–6 months", "Years",
          "Rebuilding severely damaged bodies through independent world support."),
    Tempo(15, "3–12 months", "Years to decades",
          "Multiple persistent means of reconstruction."),
    Tempo(16, "Years under favourable conditions", "Decades to centuries",
          "Reconstruction of physical existence through a surviving world bond."),
    Tempo(17, "Dependent on Dao renewal", "Centuries to millennia",
          "Preservation or reconstruction through the cultivated Dao."),
    Tempo(18, "Dependent on established laws", "Millennia or longer",
          "Extraordinary renewal and continuity."),
    Tempo(19, "Dependent on continuity and renewal", "Entire historical ages",
          "Return through an established means of surviving physical destruction."),
    Tempo(20, "Individually established", "Potentially beyond ordinary time",
          "Existence beyond particular survival conditions."),
    Tempo(21, "One exchange under strain", "While the anchors sustain their bond",
          "Renew a frayed thread by matching the two ends to a surviving pattern."),
    Tempo(22, "A shift of the active route", "Across successive stellar alignments",
          "Recover through an intact node after isolating the failing branch."),
    Tempo(23, "A crest of the stellar tide", "Across the seasons of a Star Sea",
          "Return spent force with the ebb, allowing for what other users draw."),
    Tempo(24, "A meeting of independent clocks", "Through repeated changes of rate",
          "Reconcile the hours each manifestation has actually had to mend."),
    Tempo(25, "A challenge at the boundary", "During the life of a maintained exception",
          "Renew through a sanctuary still subject to the sovereign's order."),
    Tempo(26, "One translation between heavens", "While the invariant can return",
          "Reconstitute what survived the return journey between laws."),
    Tempo(27, "A passage through dissolution", "Over witnessed cycles of creation",
          "Trace what was preserved through renewal before attempting restoration."),
    Tempo(28, "A handover between shores", "Across independent cosmic histories",
          "Transfer care to an intact host that can receive the wounded form."),
    Tempo(29, "One reliable sequence in the seed", "While the first order sustains sequence",
          "Restore enough order for the next act of repair to follow the first."),
    Tempo(30, "The separation of a new heaven", "Across generations of independent creation",
          "Identify a surviving relation through which the founder can personally recover."),
)


def tempo(rank: int | str) -> Tempo:
    return TEMPOS[realm(rank).rank - 1]


@dataclass(frozen=True, slots=True)
class ReserveStyle:
    """Same-realm examples in personal measures. Cost per use, recovery per minute."""

    capacity: int
    output: int
    cost: int
    recovery: int

    def reserve(self, amount=None):
        return Reserve(self.capacity if amount is None else amount, self.capacity, self.output)

    def pace(self, body, pool, *, cycle, use, recovering=False):
        """Spread one ordinary use across a cycle only for continuous work."""
        if type(recovering) is not bool:
            raise TypeError("state whether a source is restoring this reserve")
        cycle = minutes(cycle, "cycle", positive=True)
        return Pace(body, pool, per=cycle, draw=self.cost, uses=(use,),
                    restore=cycle * self.recovery if recovering else 0)


STYLES = MappingProxyType({
    "endurance": ReserveStyle(2_000, 80, 40, 12),
    "explosive": ReserveStyle(800, 300, 60, 5),
    "control": ReserveStyle(1_200, 120, 20, 10),
})


@dataclass(frozen=True, slots=True)
class CombatPace:
    """A voluntary effort calibrated from a full store without replenishment.

    Choose 'low' or 'high' for one endpoint of a realm estimate, or supply
    a demonstrated full-store duration in local minutes. Restore is the
    supported gain per cycle. Use an ordinary Pace for fixed costs or rest.
    """

    body: str
    pool: str
    intensity: str
    _: KW_ONLY
    cycle: Number
    use: str
    benchmark: str | Number
    restore: Number = 0
    function: str | None = None
    consequence: str | None = None

    def __post_init__(self):
        _fields(self, required=("body", "pool", "intensity", "use"))
        if self.intensity not in ("intense", "prolonged"):
            raise ValueError("select intense or prolonged effort")
        if isinstance(self.benchmark, str):
            if self.benchmark not in ("low", "high"):
                raise ValueError("choose low, high or a demonstrated duration")
        else:
            object.__setattr__(self, "benchmark", minutes(self.benchmark, "duration", positive=True))
        object.__setattr__(self, "cycle", minutes(self.cycle, "cycle", positive=True))
        object.__setattr__(self, "restore", minutes(self.restore, "recovery"))
        if self.function is not None:
            object.__setattr__(self, "function", label(self.function))
        if self.consequence is not None:
            object.__setattr__(self, "consequence", label(self.consequence))

    def _resolve(self, c):
        who = c.people.owner(self.body)
        rank = c.progression.get(who).rank
        duration = self.benchmark
        if isinstance(duration, str):
            profile = tempo(rank)
            bounds = (profile.intense_minutes if self.intensity == "intense"
                      else profile.prolonged_minutes)
            if bounds is None:
                raise ValueError("establish a local duration for this calendar or method")
            duration = bounds[0 if duration == "low" else 1]
        capacity = c.reserves.get(self.body, self.pool).capacity
        if not capacity:
            raise ValueError("a full-store comparison needs positive capacity")
        uses = (self.use,)
        expiry = None
        if self.function:
            expiry = c.progression.available_until(who, self.function)
            if self.function != self.use:
                uses += (self.function,)
        return Pace(self.body, self.pool, self.cycle, draw=capacity * self.cycle / duration,
                    restore=self.restore, uses=uses, consequence=self.consequence), expiry


def _prepare(c, paces, until):
    span = c.intervals._active()
    end = span.until if until is None else minutes(until)
    if end > span.until:
        raise ValueError("stay within the agreed interval")
    resolved = []
    for item in paces:
        if isinstance(item, CombatPace):
            item, expiry = item._resolve(c)
            if expiry is not None:
                end = min(end, c.reading(span.world) + (expiry - c.now) * c._rates()[span.world])
        resolved.append(item)
    return resolved, end


def preview_tempo(c, *paces: CombatPace | Pace, until=None) -> Effort:
    """Compare current capabilities, restoration, injury and the next interruption."""
    resolved, end = _prepare(c, paces, until)
    return c.endurance.preview(*resolved, until=end)


def sustain_tempo(c, key, *paces: CombatPace | Pace, reason, until=None) -> Effort:
    """Recheck before committing one shared interval to the existing effort book."""
    resolved, end = _prepare(c, paces, until)
    return c.endurance.step(key, *resolved, reason=reason, until=end)
