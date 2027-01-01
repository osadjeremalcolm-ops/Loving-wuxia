"""One consequential exchange. Public intent and private response stay separate."""

from dataclasses import asdict, dataclass
from fractions import Fraction

from .geography import _fields, label
from .harvest import _count
from .training import _distinct

KINDS = ("blunt", "slash", "pierce", "internal", "elemental", "spiritual",
         "meridian", "poison", "mental", "spatial", "dao", "causal")
ATTACKS = ("attack", "touch", "feint", "bind", "disarm", "advance", "withdraw",
           "surrender", "interrupt", "break", "rescue", "escape")
RESPONSES = ("guard", "evade", "parry", "counter", "hold", "yield", "retreat")
CLOSE = ("attack", "touch", "bind", "disarm", "interrupt", "break", "rescue")
MS = 60_000
US = 60_000_000


def _integer(n, lo, hi):
    if type(n) is not int or not lo <= n <= hi:
        raise ValueError(f"expected an integer from {lo} to {hi}")
    return n


def _optional(row, *keys):
    for k in keys:
        value = getattr(row, k)
        if value != "":
            object.__setattr__(row, k, label(value))


@dataclass(frozen=True, slots=True)
class Ground:
    """A local line of movement through a three-dimensional site, in millimetres."""
    name: str
    visibility_mm: int = 100_000
    footing: int = 0
    escape_mm: int = 3000
    conditions: tuple[str, ...] = ()

    def __post_init__(self):
        _fields(self, required=("name",))
        _count(self.visibility_mm, zero=True)
        _count(self.escape_mm)
        _integer(self.footing, -2, 2)
        object.__setattr__(self, "conditions", _distinct(self.conditions))


@dataclass(frozen=True, slots=True)
class Move:
    """A choice the GM has interpreted. All bonuses come from live records or evidence."""
    intent: str
    tactic: str = "attack"
    action: str = "strike"
    kind: str = "blunt"
    zone: str = "torso"
    weapon: str = ""
    art: str = ""
    pill: str = ""
    formation: str = ""
    mount: str = ""
    hunt: str = ""
    allies: tuple[str, ...] = ()
    advance_mm: int = 0
    commitment: int = 1
    intensity: str = "intense"
    conditions: tuple[str, ...] = ()
    uses: tuple[str, ...] = ()
    edge: int = 0
    evidence: str = ""
    working: str = ""
    rescue: str = ""
    estate: str = ""
    facility: str = ""
    signal: str = ""
    concealed: bool = False

    def __post_init__(self):
        _fields(self, required=("intent", "tactic", "action", "kind", "zone"))
        _optional(self, "weapon", "art", "pill", "formation", "mount", "hunt", "evidence",
                  "working", "rescue", "estate", "facility", "signal")
        if self.tactic not in ATTACKS + RESPONSES or self.kind not in KINDS:
            raise ValueError("choose a combat objective and damage family")
        if self.intensity not in ("intense", "prolonged"):
            raise ValueError("choose an intense or prolonged effort")
        _count(self.advance_mm, zero=True)
        _integer(self.commitment, 0, 2)
        _integer(self.edge, -2, 2)
        if type(self.concealed) is not bool or (self.edge or self.concealed) and not self.evidence:
            raise ValueError("give evidence for the advantage, limitation or concealment")
        for name in ("conditions", "uses", "allies"):
            object.__setattr__(self, name, _distinct(getattr(self, name)))
        if ((self.tactic == "interrupt") != bool(self.working)
                or (self.tactic == "rescue") != bool(self.rescue)
                or (self.tactic == "break") != bool(self.estate and self.facility)
                or bool(self.estate) != bool(self.facility)):
            raise ValueError("name the specific commitment, companion or installation at stake")
        if self.tactic in ("yield", "surrender", "hold") and (
                self.weapon or self.art or self.pill or self.formation or self.mount or self.hunt
                or self.allies or self.advance_mm or self.edge):
            raise ValueError("a passive response cannot activate a method or move")


def response(tactic):
    return Move("Answer the opening.", tactic=tactic, action=tactic)


@dataclass(frozen=True, slots=True)
class Fighter:
    body: str
    at_mm: int = 0
    altitude_mm: int = 0
    facing: str = ""
    goal: str = "survive"
    team: str = ""
    armour: str = ""
    poise: int = 0
    cover: int = 0
    alert: bool = True
    benchmark: int = 0
    options: tuple[Move, ...] = ()
    nerve: int = 0
    hand: str = "right"

    def __post_init__(self):
        _fields(self, required=("body", "goal"))
        _optional(self, "team", "armour", "facing")
        if type(self.at_mm) is not int or type(self.altitude_mm) is not int:
            raise ValueError("give signed positions in millimetres")
        if type(self.alert) is not bool or self.hand not in ("left", "right"):
            raise ValueError("identify the ready hand and state of alertness")
        _integer(self.poise, -2, 2)
        _integer(self.nerve, -2, 2)
        _integer(self.cover, 0, 2)
        _count(self.benchmark, zero=True)
        choices = tuple(self.options)
        if any(type(m) is not Move or m.tactic not in RESPONSES for m in choices):
            raise ValueError("choose actual responses for this participant")
        object.__setattr__(self, "options", choices)

    @classmethod
    def read(cls, record):
        return cls(**{**record, "options": tuple(Move(**m) for m in record["options"])})


@dataclass(frozen=True, slots=True)
class Position:
    entrant: Fighter
    ready_at: Fraction = Fraction()
    opening: int = 0
    bound_by: str = ""
    lost: tuple[str, ...] = ()
    status: str = "engaged"

    @property
    def body(self):
        return self.entrant.body


@dataclass(frozen=True, slots=True)
class ExchangeAction:
    """The plan binds the opponent's independent choice, never a copied modifier."""
    encounter: str
    actor: str
    target: str
    move: Move
    reply: Move
    elapsed_ms: int = 0
    warning_ms: int = 0
    evidence: str = ""

    def __post_init__(self):
        _fields(self, required=("encounter", "actor", "target"))
        _optional(self, "evidence")
        if self.actor == self.target or type(self.move) is not Move or type(self.reply) is not Move:
            raise ValueError("a combat exchange needs two distinct participants")
        if self.move.tactic not in ATTACKS or self.reply.tactic not in RESPONSES:
            raise ValueError("separate the initiating choice and the answer")
        if self.reply.advance_mm and self.reply.tactic not in ("retreat", "evade"):
            raise ValueError("only a moving defence can give ground")
        if _count(self.warning_ms, zero=True) and not self.evidence:
            raise ValueError("identify the cue that gave advance warning")
        _count(self.elapsed_ms, zero=True)

    def record(self):
        return asdict(self)

    @classmethod
    def read(cls, record):
        return cls(**{**record, "move": Move(**record["move"]), "reply": Move(**record["reply"])})

    def bind(self, c, body):
        if body not in (self.actor, self.target):
            raise ValueError("the viewpoint must participate in this exchange")
        fight = c.combat.get(self.encounter)
        return (c.people.owner(self.actor), c.people.owner(self.target), fight.revision)

    def check(self, c, body, binding):
        if tuple(binding) != self.bind(c, body):
            raise ValueError("the participants or encounter have changed")
        return c.combat.assess(self).duration

    def validate(self, c, body, binding, *, start):
        if tuple(binding) != self.bind(c, body):
            raise ValueError("the participants or encounter have changed")
        row = c.combat.assess(self, start=start)
        span = c.intervals.current()
        if span and (start != span.start or span.until != start + row.duration):
            raise ValueError("timing has changed. Reassess the exchange")
        return row

    def finish(self, c, body, event, binding, *, start, face=None):
        row = self.validate(c, body, binding, start=start)
        if c.reading(row.world) != start + row.duration:
            raise ValueError("the exchange is still in progress")
        return c.combat._finish(event, self, row, face, body)
