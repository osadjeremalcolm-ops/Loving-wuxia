"""Translate penetration and contact into the campaign's existing injury ledger."""

from dataclasses import dataclass
from .endurance import Injury
from .protection import Interception
from .trauma import location

_SIGNS = {
    "blunt": ("swelling under the skin", "balance"),
    "slash": ("an open cut", "exertion"),
    "pierce": ("a deep puncture", "exertion"),
    "internal": ("a broken breathing rhythm", "refine"),
    "elemental": ("a spreading elemental lesion", "exertion"),
    "spiritual": ("a wavering spiritual presence", "invoke"),
    "meridian": ("interrupted circulation", "invoke"),
    "poison": ("shaking and loss of strength", "refine"),
    "mental": ("an inability to hold focus", "concentration"),
    "spatial": ("disorientation with each step", "step"),
    "dao": ("a faltering connection to the law", "invoke"),
    "causal": ("a break in the thread of intent", "invoke"),
}


@dataclass(frozen=True)
class Impact:
    body: str
    kind: str
    zone: str
    force: int
    resistance: int
    protection: int
    severity: str
    injury: str = ""
    blocked: tuple[str, ...] = ()
    reinforced: int = 0
    warded: int = 0
    interception: Interception | None = None


def pressure(force, resistance, shell, margin):
    return max(0, force + 2 + (4 if margin >= 9 else 2 if margin >= 5 else 0) - resistance - shell)


def apply(c, event, body, move, force, resistance, protection, penetration, margin, training, *,
          fight=None, reinforced=0, actor="", committed=None, incoming=0):
    shell = max(0, protection - penetration)
    depth = pressure(force, resistance, shell, margin)
    sign, use = _SIGNS[move.kind]
    base = (body, move.kind, move.zone, force, resistance, shell)
    if training or move.tactic == "touch":
        return Impact(*base, "touch")
    warded = 0
    interception = None
    if fight and fight.enduring:
        reinforced = min(max(0, depth), reinforced)
        depth -= reinforced
        warded = c.defences._absorb(fight, body, move.kind, depth)
        depth -= warded
        if fight.attrition and depth > 0 and c.formations._protected:
            screened = c.formations._shield(fight, body, move.kind, depth, event)
            warded += screened
            depth -= screened
        if fight.attrition and depth > 0:
            interception = c.protection.intercept(fight, body, move, depth, actor, committed, incoming)
            if interception:
                depth = interception.remaining
    if depth <= 0:
        return Impact(*base, "absorbed", reinforced=reinforced, warded=warded,
                      interception=interception)
    severity = "critical" if depth >= 9 else "serious" if depth >= 5 else "wound" if depth >= 2 else "graze"
    blocked = []
    zone = move.zone.casefold().split()
    arms = ("wrist", "arm", "hand", "shoulder", "elbow")
    legs = ("foot", "ankle", "knee", "leg", "hip")
    if fight and fight.enduring:
        zone = move.zone.casefold().replace("-", " ").replace("_", " ").split()
        arms += ("forearm", "bicep", "fingers", "finger")
        legs += ("thigh", "shin", "calf")
    arm = any(k in zone for k in arms)
    leg = any(k in zone for k in legs)
    if fight and fight.attrition:
        _, region, _ = location(move.zone)
        arm, leg = region == "arm", region == "leg"
    if depth >= 2:
        if arm:
            side = next((s for s in ("left", "right") if s in zone), "")
            blocked.append((side + " grip").strip())
        elif leg:
            blocked.extend(("step", "balance"))
        else:
            blocked.append(use)
        if move.kind == "meridian":
            blocked.extend(("invoke", "refine"))
        if depth >= 5:
            blocked.extend((use, "exertion"))
        # A ruined limb disables that limb. A decisive breach or cumulative trauma
        # can still put a battle-ready cultivator out of the fight entirely.
        local = (fight and fight.enduring and depth < 14 and (arm or leg)
                 and c.methods.profile(body).rank >= 4)
        if depth >= 9 and not local:
            blocked.append("combat")
    functions = tuple(dict.fromkeys(blocked))
    function = "Impaired uses · " + ", ".join(functions) if functions else "Pain under pressure"
    wound = Injury(move.zone, sign, move.kind + " · " + move.intent, function,
                   "Immediate danger" if depth >= 9 else "Further strain can aggravate the damage",
                   "Stabilise and assess the affected function", "Check before returning to use",
                   functions)
    c.endurance.injure(body, event, wound, evidence=f"{severity} · {move.kind} at {move.zone}")
    return Impact(*base, severity, event, functions, reinforced, warded, interception)
