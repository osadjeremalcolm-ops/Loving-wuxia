"""Package XXXVI. Reference lives, never rank or age locks on comprehension."""

from dataclasses import dataclass

from .realms import realm


STAGES = ("Unawakened", "Dao Glimpse", "Dao Understanding", "Dao Intent",
          "Dao Embodiment", "True Meaning", "Dao Law", "Dao Harmony", "Dao Essence",
          "Dao Sovereignty", "Dao Transcendence", "Eternal Dao", "Dao Origin")
DEGREES = ("", "Initial", "Developed", "Profound", "Perfection")
INTENT = ("Unawakened", "Awakened", "Condensed", "Projected", "Manifested",
          "Spiritual", "Inscribed", "Law-Bearing", "Sovereign", "Eternal")
HEART = ("", "Seeking", "Established", "Steadfast", "Illuminated",
         "Self-Sovereign", "Eternal")
CONDITIONS = ("clear", "resolute", "troubled", "shaken", "conflicted", "fractured",
              "corrupted", "recovering")
SOUL = ("", "Imprint", "Condensation", "Embodiment", "Manifestation",
        "Independent", "Eternal")
UNITY = ("", "Fleeting", "Lesser", "Greater", "Perfect", "Natural")
EMBODIMENT = ("", "Imprint", "Tempering", "Transformation", "Integration", "Perfection")
MANIFESTATION = ("", "Emerging", "Developed", "Mature", "Perfected", "Independent")
AUTHORITY = ("", "Personal", "Imbued", "Environmental", "Law", "Domain",
             "World", "Dao", "Cosmic", "Origin")
FAMILIES = ("primordial", "cosmic", "elemental", "natural", "life", "martial",
            "physical", "spiritual", "conceptual", "philosophical", "craft", "civilisation")
FORMS = ("fundamental", "greater", "branch", "composite", "personal", "original")
RELATIONS = ("descent", "overlap", "generation", "resonance", "complementation",
             "restraint", "opposition", "contradiction", "transformation", "synthesis")
SUPPRESSION = ("", "Disturbance", "Hindrance", "Restriction", "Severance", "Domination")
SAVING = (0, 2, 5, 8, 12, 15, 18, 21, 24, 27, 30, 33, 36)
HASTE = (0, 10, 20, 35, 50, 60)


@dataclass(frozen=True, slots=True)
class DaoScale:
    rank: int
    name: str
    stage: tuple[int, int]
    intent: tuple[int, int]
    expression: str


# A continuous example of a guardian's personal sword path. Other schools vary.
_GUIDES = (
    (0, 0, 0, 0, "Find where the pole will split before the bridge gives way."),
    (0, 1, 0, 0, "Take the shock of a parry without losing the person behind you."),
    (0, 1, 0, 0, "Guide the shock into a sound return route."),
    (1, 2, 0, 1, "Leave a thread of protection in a traveller’s walking stick."),
    (1, 3, 1, 2, "Hold the line through a change of blade."),
    (2, 3, 1, 2, "Plant a lasting distinction between escort and passenger."),
    (2, 4, 2, 3, "Grow a sheltered road inside the first valley."),
    (3, 4, 2, 4, "Divert a threat into an empty tributary."),
    (3, 5, 3, 5, "Feed a palace of guardian swords from a stable core."),
    (4, 5, 4, 5, "The world spirit notices a breach while the escort sleeps."),
    (5, 6, 4, 6, "Establish which blows a sworn guardian can receive for another."),
    (6, 6, 4, 6, "Extend that law to a gate supported by living anchors."),
    (6, 7, 5, 7, "Bring the actual sheltered road out over a battlefield."),
    (6, 7, 6, 7, "Renew a roadside sanctuary through a cycle of offerings."),
    (7, 7, 6, 7, "The refuge continues when its founder is cut off."),
    (7, 8, 6, 7, "Reconcile different rules of hospitality between regions."),
    (7, 8, 6, 7, "Take the strain of a siege through a bonded world."),
    (8, 8, 6, 8, "Recognise an escort bond even where travellers are songs."),
    (9, 9, 7, 8, "Make a guardian able to shelter a road that has yet to open."),
    (9, 10, 8, 9, "Preserve the guardian through a supported loss of embodiment."),
    (10, 10, 8, 9, "Overcome the need for the original gate. What still binds the oath?"),
    (10, 10, 8, 9, "Carry escort law to a second anchored shore."),
    (10, 10, 8, 9, "Keep a refuge open through the loss of one supplying shrine."),
    (10, 10, 8, 9, "Supply a distant guardian from a measured reserve."),
    (10, 11, 8, 9, "Bring watches across independent histories under a common law."),
    (10, 11, 8, 9, "Suspend one local exclusion at a sanctuary."),
    (11, 11, 8, 9, "Translate hospitality into a law a foreign sky can recognise."),
    (11, 11, 8, 9, "Carry a paid refuge through the loss of its source."),
    (11, 11, 8, 9, "Relay the guardian’s pledge between independent multiverses."),
    (11, 12, 8, 9, "Distinguish shelter from exposure in a first dependent world."),
    (12, 12, 8, 9, "Found an independent order in which shelter can be freely shared."),
)


def dao_scale(rank: int) -> DaoScale:
    if type(rank) is not int or not 0 <= rank <= 30:
        raise ValueError("choose a mortal or an established cultivation realm")
    lo, hi, a, b, example = _GUIDES[rank]
    return DaoScale(rank, realm(rank).name if rank else "Mortal", (lo, hi), (a, b), example)
