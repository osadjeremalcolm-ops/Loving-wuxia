"""Read-only checks for a playable journal, including interrupted player turns."""

from dataclasses import dataclass
import json

from .chronicle import Chronicle, _unique_fields


@dataclass(frozen=True, slots=True)
class CampaignCheck:
    """Counts and the kind of stopping point. No testimony, instructions or private notes."""

    version: str
    events: int
    panels: int
    stop: str

    def render(self):
        return (f"Verified {self.version} · {self.events} events · {self.panels} player panels\n"
                f"Stopping point · {self.stop}\n"
                "Scene, pending actions, folio and both briefings matched after replay.")


def _views(c):
    turn = c.turns.current()
    panels = {k: p.render(width=28) for k, p in c.panels.book().items()}
    return {
        "scene": c.scenes.resume().render(),
        "panels": panels,
        "folio": c.panels.folio(),
        "player briefing": c.continuity.player().render(),
        "keeper briefing": c.continuity.keeper().render(),
        "invitation": c.requests.pending(),
        "turn": (turn, c.turns.pending(turn) if turn else ()),
        "watch": c.intervals.current(),
        "due decisions": c.intervals.due(),
    }


def verify_campaign(journal: str) -> CampaignCheck:
    """Replay on isolated copies. Never advance a watch, accept an offer or draw a face."""
    data = json.loads(journal, object_pairs_hook=_unique_fields)
    # Some adapters decode fields in place. Compare against the original wire values.
    first = Chronicle.loads(journal)
    compact = first.dumps(compact=True)
    saved = json.loads(compact)
    if json.dumps(data["events"], sort_keys=True) != json.dumps(saved["events"], sort_keys=True):
        raise ValueError("the recorded events changed during replay")
    again = Chronicle.loads(compact)
    before = _views(first)
    after = _views(again)
    for key in before:
        if before[key] != after[key]:
            raise ValueError(f"the {key} changed during replay")
    if first.dumps(compact=True) != compact or again.dumps(compact=True) != compact:
        raise ValueError("the journal changed during the check")
    if before["invitation"]:
        stop = "open invitation"
    elif before["turn"][0]:
        stop = "unfinished turn"
    elif before["watch"]:
        stop = "watch"
    else:
        stop = "scene"
    return CampaignCheck(saved["format"], len(saved["events"]), len(before["panels"]), stop)
