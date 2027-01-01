"""A place at the breakfast table in Tern Harbour.

The household is a recognised local community. Knowledge of a trade, the
right to use a bench and the title to the tools on it have separate owners.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from .background import Rehearse
from .geography import label
from .harvest import Crop
from .identity import Body, Community, Person, Practice
from .markets import Ware
from .personality import Goal, Temperament


# These are local possibilities for members of the three home trades. Even a
# young helper can have done this work. None of it licenses independent practice.
WORK = {
    "ferry": (("mending torn mesh", 5), ("sorting the dawn catch", 4),
              ("tying cork floats by touch", 2)),
    "kiln": (("wedging clay", 5), ("checking cup rims", 4), ("painting maker marks", 2)),
    "clinic": (("folding paper packets", 5), ("airing the drying screens", 4),
               ("copying delivery tallies", 2)),
}
STATUS = {
    "ferry": (("Fishing household renting a berth", 6), ("Family with a share in a boat", 3),
              ("Fishing household with a winter mooring", 1)),
    "kiln": (("Potters sharing a firing chamber", 6), ("Potters with a stall at Bell Market", 3),
             ("A pottery household on the port guild roll", 1)),
    "clinic": (("Dispensary family renting a drying yard", 6), ("Herbalists with a garden", 3),
               ("Dispensary household supplying the river guild", 1)),
}
COINS = {
    "ferry": (("0", 2), ("3", 6), ("6", 2)),
    "kiln": (("1", 3), ("4", 5), ("8", 2)),
    "clinic": (("2", 4), ("5", 5), ("9", 1)),
}


@dataclass(frozen=True, slots=True)
class Hearth:
    lines: Mapping[str, str]
    moment: str
    company: tuple[tuple[str, str], ...]
    subject: str


@dataclass(frozen=True, slots=True)
class _Home:
    name: str
    aunt: str
    cousin: str
    trade: str
    custom: str
    duty: str
    bench: str
    kit: str
    breakfast: str
    heirloom: str
    practice: str
    ambition: str
    moment: str
    question: str


_HOMES = {
    "ferry": _Home(
        "The Red Float household", "Auntie Song", "Ji", "net making",
        "One red cork goes on each new net for the fish clever enough to get away.",
        "The nets need spreading to dry before the sun gets high.", "rope bench",
        "coils of waxed line", "ginger rice ball", "whalebone netting shuttle",
        "tying a release knot with one hand", "Show the punt crews a knot that opens under load.",
        "A fish slaps the floorboards overhead. Through a hole in the net loft's ceiling "
        "hangs the tail of a silver carp. A red float taps against the roof tiles.",
        "the storm caught us a fish on the roof. If I cut that net it'll land in the "
        "neighbour's chimney. Any ideas?"),
    "kiln": _Home(
        "The Two Swallows household", "Auntie Yue", "Min", "porcelain finishing",
        "Each firing ends with a cup set aside for a caller who arrives empty-handed.",
        "The family wants the fired cups sorted before the porters come.", "glazing bench",
        "sticks of marking chalk", "chestnut rice cake", "agate burnisher",
        "turning a cup against a fixed thumb", "Win the right to finish the wedding cups.",
        "Eleven cups stand upside down on the drying board. Each wears a blue swallow. "
        "On the twelfth, two birds huddle under a single wing. A drop hits the board "
        "from a broken tile. The two little beaks open together.",
        "I painted twelve swallows yesterday. How many do you see?"),
    "clinic": _Home(
        "The Rain Cup household", "Auntie Tao", "Ran", "dispensary bookkeeping",
        "The first folded packet of spring holds a poem for the last customer of the day.",
        "The family wants the paper wrappings clear of the damp floor.", "folding bench",
        "squares of oiled paper", "plum rice roll", "brass seal of the rain cup",
        "folding a receipt around a single grain of rice", "Earn a place at the festival paper fair.",
        "Rain has washed the ink off a row of delivery slips. On the sill a wet sparrow "
        "cocks its head. In a very good imitation of your aunt it says, “Paid in full.” "
        "A second bird answers from inside the cash drawer.",
        "would you mind watching that one on the sill while I find out who's in my drawer?"),
}


def family(c, household):
    """Register the home before the keeper places the player there."""
    h = _HOMES[household]
    c.people.add_community("hearth", Community(
        h.name, places=(household,), sustenance=h.trade, languages=("Harbour speech",),
        customs=(h.custom,), households="The household recognises those on its meal roll."),
        reason="The spring roll of Tern Harbour.")


def _relatives(c, who, profile, h):
    site, age = profile["household"], int(profile["age"])
    for key, name, years, occupation in (
        ("aunt", h.aunt, age + 18, h.trade),
        ("cousin", h.cousin, age + 3, "Household assistant"),
    ):
        c.people.add_person(key, Person(
            name, homes=(site,), communities=("tern", "hearth"), households=("hearth",),
            languages=("Harbour speech",), occupations=(occupation,)),
            Body("Human", senses=("sight", "hearing", "touch", "smell", "taste")), place=site)
        c.longevity.register(key, years, reason="Years on the spring roll.")
        c.progression.establish(key, 0, basis="No established cultivation.")
        c.souls.trace(key, key, basis="One member of the household.")
        c.households.recognise("hearth", key, who, key, evidence="The household meal roll.")
        c.tell(key, "household", h.name, f"{profile['name']} goes by {profile['address']} here.")
    c.people.set_practice("aunt", h.trade, Practice(True, teaching=True, available=True),
                          reason="Runs the household bench and teaches its craft.")
    c.social.record("aunt", who, "work", "Familiar with " + profile["work"],
                    reason="Has seen the work at home.")
    c.social.record("cousin", who, "rivalry", "Wants to impress a familiar observer",
                    reason="Hopes to be the first in the family to demonstrate a new trick.")
    c.relationships.follow("aunt", "cousin")
    c.personality.set("aunt", Temperament(("family", "craft")),
                      reason="Keeps a place at the bench for everyone on the roll.")
    c.personality.set("cousin", Temperament(("recognition", "craft")),
                      reason="Wants a piece of work to show under a personal name.")
    c.training.begin("home-craft", "cousin", h.ambition, steps=("first try", "public showing"))
    exercise = Rehearse("home-craft", h.practice, 6, "first try")
    c.personality.pursue("first-light", "cousin", site,
                         (Goal(h.ambition, "recognition", (exercise,), target=1),),
                         first=c.reading("sky") + 9, reason="A quiet spell before the shop opens.")


def _possessions(c, who, place, h, coins):
    if coins:
        c.markets.fund(who, coins, "Personal money in the inside pocket.")
    c.harvest.reap("kit", Crop(
        h.kit, "piece", place, who, 1, 2, h.name, h.aunt, who,
        "No claim", "Given outright from household stores.", weight=1))
    c.harvest.reap("steamer", Crop(
        h.breakfast, "portion", place, "aunt", 1, 3, h.name, h.aunt, h.name,
        "One portion per person", "The household provides breakfast.", shelf_life=240, weight=1))
    c.harvest.allocate("steamer", "breakfast", 1, holder=who, reason="Your wrapped share.")
    c.markets.register("heirloom", Ware(h.heirloom, "Polished from use", place, "aunt", "aunt"),
                       reason="Inherited by the keeper of the bench.")
    c.keeping.entrust("heirloom", "aunt", "cousin", terms="Keep it here. Return it before noon.",
                      before=12 * 60)
    c.households.divide("hearth", {"use bench": who, "lend heirloom": "aunt"},
                        evidence="The family grants bench access separately from the tools.")


def home(c, who, profile):
    """Finish a fresh household and return public details for the opening scene."""
    site = profile["household"]
    h = _HOMES[site]
    address = label(profile["address"])
    coins = int(profile["coins"])
    age = int(profile["age"])
    label(profile["work"])
    if (coins < 0 or c.markets.entries(who) or not 12 <= age <= 60
            or c.people.owner(who) != who or c.people.person(who).name != profile["name"]
            or c.longevity.exposure(who).age != age or c.people.community("hearth").name != h.name):
        raise ValueError("use this household's starting person and a fresh nonnegative purse")
    if c.reading("sky") >= 720:
        raise ValueError("the loan must begin before noon")
    c.scenes.unused("first-words")
    c.harvest._present(who, site)
    c.scenes._listener(who, "hearing")
    _relatives(c, who, profile, h)
    _possessions(c, who, site, h, coins)
    lines = {
        "Family": (f"You share a home with {h.aunt} and your cousin {h.cousin}. "
                   f"On the spring roll your family is listed as {h.name}."),
        "Reputation": f"Known at home for {profile['work']}.",
        "Important Items": f"At dawn you received two {h.kit}.",
        "Household rights": (f"You may use the {h.bench}. {h.aunt} owns the {h.heirloom}. "
                             f"{h.cousin} borrowed it this morning, due back by noon."),
        "Meals": f"{h.aunt} has wrapped a {h.breakfast} for you.",
        "Home duties": h.duty,
    }
    c.scenes.say("first-words", "aunt", "morning", f"{address}, {h.question}",
                 source=h.aunt, to=(who,), witnesses=("cousin",))
    return Hearth(MappingProxyType(lines), h.moment, (("aunt", h.aunt), ("cousin", h.cousin)),
                  "morning")
