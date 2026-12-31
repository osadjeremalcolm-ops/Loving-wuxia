"""XIV.2–4, 8 and 16. What does a recognised ambassador cost the harbour?"""

from .carved_fish import carved_fish
from .diplomacy import Compact, Mandate
from .identity import Body, Person
from .institutions import Institution


def serpent_dock():
    c = carved_fish()
    c.people.add_person("guest", Person("Lady of Nine Sounds", occupations=("River envoy",)),
                        Body("Sea serpent", senses=("pressure", "hearing")), place="barge")
    i = c.institutions
    i.found("choir", Institution(
        "Nine Sounds", "Spawning council", "barge", "Keep a sounding lane for the young.",
        "Pearls grown in the pauses between bells", "The returning shoal",
        "An envoy must carry one note from each river."),
        founder="guest", powers=("safe conduct",), reason="The ninth river has finally thawed.")
    i.grant("republic", "clerk", "treaty clerk", by="clerk", powers=("sign",),
            reason="The chambers entrust Lo with the pearl stamp.")
    text = "Give the brood safe passage under the barge in exchange for a clear eastern lane."
    c.courts.move("lane", "republic", "harbour", text, by="clerk",
                  fallback="The small dock keeps its toll.")
    c.diplomacy.draft("song", Compact(
        text, ("barge",), ("brood",), "Both banks must hear the ninth note.",
        "The speakers meet again at the nursery.", exceptions=("armed escort",)),
        (Mandate("republic", "sign", "Open the east", "Break the dock monopoly",
                 "Give up the noon tide", motion="lane"),
         Mandate("choir", "safe conduct", "Silence the chains", "Save the young",
                 "Take only one lane")))
    c.diplomacy.sign("song", "choir", by="guest", basis="Her ninth note cracks the inkstone.")
    c.establish("ear", "The hatchlings navigate by the chain noise that hurts their elders.")
    c.tell("boat", "sound", "Through the glass",
           "Eight notes lift your whiskers. A ninth splits the black stone on Lo’s desk.")
    c.tell("boat", "vote", "Lo", "Does an envoy count as a storm? The little dock wants triple.")
    return c


def three_seals(c):
    """Use only after the three speakers have agreed to the same wording."""
    votes = (("land", "farmer", "The east takes grain barges."),
             ("surface", "boat", "The small dock can no longer set our price."),
             ("depths", "diver", "The young can pass without an escort."))
    motion = c.courts.motion("lane")
    if motion.votes or motion.closed is not None or c.diplomacy.pending("song") != ("republic",):
        raise ValueError("continue an altered hearing one vote at a time")
    for seat, voice, _ in votes:
        c.institutions.require("republic", voice, seat)
    for power in ("procedure", "sign"):
        c.institutions.require("republic", "clerk", power)
    for seat, voice, reason in votes:
        c.courts.vote("lane", seat, "yes", by=voice, reason=reason)
    c.courts.close("lane", by="clerk", reason="The barge is still afloat.")
    return c.diplomacy.sign("song", "republic", by="clerk", basis="All three seals on the glass.")
