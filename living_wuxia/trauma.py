"""Same-site injury comparisons. Unknown anatomy keeps the keeper's own label."""

from dataclasses import dataclass

# An entire limb can overlap one of its parts. A wrist and a shoulder remain
# separate sites even though either can put the same hand out of action.
_REGIONS = {
    "arm": ("arm", "forearm", "wrist", "elbow", "shoulder", "hand", "thumb", "finger", "bicep"),
    "leg": ("leg", "foot", "ankle", "knee", "hip", "thigh", "shin", "calf"),
}
_PARTS = {part: group for group, parts in _REGIONS.items() for part in parts}
_ALIASES = {"palm": "hand", "fist": "hand", "fingers": "finger", "biceps": "bicep"}


def location(site):
    words = " ".join(site.casefold().replace("-", " ").replace("_", " ").split())
    pieces = words.replace("fore arm", "forearm").split()
    side = next((s for s in ("left", "right") if s in pieces), "")
    for word in pieces:
        part = _ALIASES.get(word, word)
        if part in _PARTS:
            return side, _PARTS[part], part
    return "", "", words


def overlaps(first, second):
    s, group, part = location(first)
    t, other, zone = location(second)
    return (s == t and group == other and
            (part == zone or part == group or zone == other))


def functions(site):
    side, region, _ = location(site)
    if region == "arm":
        return ((side + " grip").strip(),)
    if region == "leg":
        return ("step", "balance")
    return ()


@dataclass(frozen=True, slots=True)
class Brace:
    incident: str
    uses: tuple[str, ...]
    revision: int
    form: int
