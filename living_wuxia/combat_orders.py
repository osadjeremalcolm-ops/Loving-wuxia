"""Optional priorities for an autonomous working. The next exchange still owns contact."""

from dataclasses import dataclass

from .combat_moves import Move, response
from .combat_resolution import readable_move, separation
from .geography import label


@dataclass(frozen=True, slots=True)
class Command:
    target: str
    priorities: tuple[tuple[str, Move], ...]
    evidence: str


def command(c, fight, key, target, priorities, evidence):
    """Validate the permissions once. Timing, range and cost are checked on each use."""
    work = c.arts.get(key)
    body = work.body
    target, evidence = label(target), label(evidence)
    source, foe = fight.positions[body], fight.positions[target]
    if (body == target or foe.status != "engaged" or c.people.owner(target) != fight.owners[target]
            or source.entrant.team and source.entrant.team == foe.entrant.team):
        raise ValueError("name one engaged opponent for this working")
    if not priorities:
        raise ValueError("give the working at least one priority")
    allowed = {
        "threat": ("guard", "parry", "counter"),
        "repair": ("guard", "parry", "bind", "interrupt", "attack"),
        "disrupt": ("interrupt",),
        "opening": ("attack", "bind", "touch"),
        "pursue": ("attack", "bind", "touch"),
    }
    rules = []
    for cue, move in priorities:
        if (type(move) is not Move or move.tactic not in allowed.get(cue, ())
                or move.weapon or move.pill or move.mount or move.hunt
                or move.allies or move.advance_mm or move.edge or move.concealed
                or move.evidence or move.conditions):
            raise ValueError("order a bound release with a matching cue")
        if move.formation:
            # A swarm can use its owner's existing projection. It cannot enlist a formation.
            _, data, _ = c.battlefields._get(move.formation, body, move.action, ("domain",))
            c.battlefields._domain(data, body, fight.site)
        rule = c.expressions._rules.get(move.art)
        if (not rule or rule[0].working != work.ability
                or move.art not in c.arts.repertoire(work.person)):
            raise ValueError("use a learned release bound to this working")
        if move.working:
            victim = c.arts.get(move.working)
            if victim.body != target or victim.place != fight.site or not c.arts.active(move.working):
                raise ValueError("name an identified hostile working here")
        rules.append((cue, move))
    return Command(target, tuple(rules), evidence)


def choose(c, fight, body, target, order, incoming, timing):
    """Only the fighter's own repair and readable combat cues can trigger a release."""
    here, there = fight.positions[body], fight.positions[target]
    if (order.target != target or there.status != "engaged"
            or c.people.owner(target) != fight.owners[target]
            or incoming and incoming.tactic == "surrender"):
        return None
    if not readable_move(c, fight, here.entrant, target, incoming or response("hold"),
                         separation(here.entrant, there.entrant)):
        return None
    for cue, move in order.priorities:
        answering = move.tactic in ("guard", "parry", "counter")
        if (answering != (incoming is not None)
                or cue == "repair" and not c.regeneration.busy(body)
                or cue == "opening" and not there.opening):
            continue
        try:
            if answering:
                row = c.combat.preview(fight.key, target, body, incoming, reply=move, **timing)
                if (row.counter_exposed or move.tactic == "counter" and not row.counter
                        or move.tactic == "parry" and row.lead_us < 0):
                    continue
            else:
                # Check the action in isolation. The real opponent still gets a decision.
                row = c.combat.preview(fight.key, body, target, move, reply=response("hold"), **timing)
                if row.exposed:
                    continue
        except (KeyError, ValueError):
            continue
        return move
    return None
