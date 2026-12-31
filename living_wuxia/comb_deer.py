"""XIII.13. Last year's eighteen become this year's impossible order for ten."""

from .chronicle import Chronicle
from .geography import Claim, Place
from .identity import Body, Person
from .interiors import Habitat
from .services import Service
from .wilds import Ecology, TreasureSource


YEAR = 365 * 1440
FINE = "Clear comb fan"
DULL = "Rain-dulled comb fan"


def comb_deer() -> Chronicle:
    c = Chronicle()
    c.add_world("lake")
    c.atlas.add_place("ring", Place("lake", "The resin trees at the meeting ground"))
    c.atlas.set_claim("deer", Claim("ring", "The autumn herd", "Resin marks", layer="trees"),
                      reason="Three valleys recognise the herd's meeting place.")
    c.interiors.habitat("ring", Habitat(("marked trunks", "deer return")),
                        reason="Twelve mature trees hold the resin marks.")
    w = c.wilds
    w.add("trees", Ecology("ring", "Resin wood", "Catch the scent of a passing flank",
                           "A place to gather each autumn"))
    w.add("deer", Ecology("ring", "Comb deer", "Read the resin", "Shed mineral hair", ("trees",)))
    w.register("fans", TreasureSource(
        "deer", "fan", "The meeting ground is older than the temple.",
        "Five bands split the light in a clear fan.", "Mineral hair separates colours.",
        "Wrap before the first hard rain.", "The herd keeps the marked trees.",
        needs=("marked trunks", "deer return"),
    ), renewal=YEAR)
    w.season("fans", FINE, 18, evidence="Eighteen usable fans under twelve trees.")
    w.change("fans", FINE, 18, reason="Last year's shipment left the valley before the frost.")
    c.advance(YEAR)
    for who, name in (("maker", "Yan"), ("rival", "Hao"), ("carter", "Tu")):
        c.people.add_person(who, Person(name), Body("Human", senses=("sight",)), place="ring")
    w.disturb("wind", "trees", "Winter gale", "Four trees lie across the stream.")
    w.disturb("late", "deer", "The familiar path is blocked.", "The herd arrives late.", via="wind")
    w.season("fans", FINE, 9, evidence="Nine fans on the ground before the first rain.")
    w.change("fans", FINE, 3, into=DULL, reason="Water joins the bands on three exposed fans.")
    w.gather("fans", FINE, "hao", 2, collector="rival", owner="rival", method="Lift fallen fans",
             remains="All eight standing trees still carry the scent.")
    c.services.set("hao", Service("ring", FINE, 15, provider="rival"),
                   reason="Hao might part with both for thirty copper.")
    c.markets.bind_stock("hao", "hao", "Only what he collected this morning.")
    c.markets.fund("maker", 30, "A season's buying allowance")
    c.establish("bundle", "Hao wrapped two behind the shrine before the rain started.")
    c.tell("maker", "order", "Tu's letter",
           "The observatory wants ten clear fans. Shall I wait for your answer?")
    c.tell("maker", "trees", "The grove",
           "Eight trunks stand. A pair of wet footprints ends in a dry patch beneath the shrine.")
    return c


def lift(c: Chronicle):
    return c.wilds.gather("fans", FINE, "yan", 4, collector="maker", owner="maker",
                          method="Pick up intact fans", remains="Scent trees untouched")


def cut(c: Chronicle):
    """If the marked trees are felled, a temporary absence can become permanent."""
    c.wilds.disturb("lost", "trees", "Every marked tree is cut.", "Wet stumps in a circle.")
    c.wilds.disturb("gone", "deer", "No meeting scent remains.", "Tracks cross the pass.",
                    via="lost", blocks=True)
    c.interiors.habitat("ring", Habitat(("stumps",)), reason="The herd follows the old path west.")
