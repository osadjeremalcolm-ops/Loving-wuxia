"""Replayable play requests. Only the game engine can touch the retained working session."""

from dataclasses import dataclass, field
from fractions import Fraction
import json
from typing import TYPE_CHECKING

from .geography import label
from .routes import minutes

if TYPE_CHECKING:
    from .archives import Checkpoint


@dataclass(frozen=True, slots=True)
class Playback:
    """The current private revision and the text safe to put in front of its player."""

    point: "Checkpoint" = field(repr=False)
    text: str = field(repr=False)
    repeated: bool = False


def instruction(action, options):
    """Freeze the caller's data, including exact words, before taking the archive lock."""
    if not isinstance(action, str):
        raise TypeError("choose an action by name")
    action = label(action)
    if action == "remember" and options.get("after") is not None:
        options = dict(options, after=str(minutes(options["after"], positive=True)))
    return json.dumps([action, options], ensure_ascii=False, allow_nan=False,
                      sort_keys=True, separators=(",", ":"))


def execute(c, request):
    """Only named game operations, with detached JSON values and no injected callbacks."""
    action, options = json.loads(request)
    if action == "journey":
        c.exploration._play(**options)
    elif action == "turn":
        c.turns.submit(**options)
    elif action == "continue":
        c.requests.play_on(**options)
    elif action == "reply":
        c.requests.turn(**options)
    elif action == "clarify":
        c.requests.clarify(**options)
    elif action == "speak":
        c.turns.respond(f"message/{len(c._journal)}", **options)
    elif action == "remember":
        if options.get("after") is not None:
            options["after"] = Fraction(options["after"])
        c.continuity.remember(**options)
    elif action == "dismiss":
        c.continuity.dismiss(**options)
    elif action == "revisit":
        c.continuity.revisit(**options)
    else:
        raise ValueError("unknown play request")
