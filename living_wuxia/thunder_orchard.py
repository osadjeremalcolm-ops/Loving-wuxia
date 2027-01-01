"""The fifth apricot. A pair left on the bough will swallow the cliff's echo."""

from .background import (Ambition, Forage, Haul, Invite, Migrate, ReadSign, RestoreHabitat,
                         SeekGoods, Shop, SightBeast, StockStall)
from .beasts import Beast, Species
from .chronicle import Chronicle
from .commerce import Market
from .ecology import Bloom, Disturbance, Weathering
from .geography import Place, Route
from .identity import Body, Person
from .motives import Heard
from .personality import Experience, Goal, Temperament
from .veins import Vein
from .wilds import Ecology, TreasureSource


def before_picking(*, fifth=False):
    """Vary only the size of Lu's harvest. He has a standing order for four."""
    if type(fifth) is not bool:
        raise TypeError("choose whether Lu takes the fifth apricot")
    c = Chronicle()
    dawn = 360
    c.add_world("vale", reading=dawn)
    c.atlas.add_place("grove", Place("vale", "Thunder Orchard"))
    c.atlas.add_place("town", Place("vale", "Bell Street"))
    c.atlas.add_route("road", Route("grove", "town", duration=4, capacity=6))
    c.atlas.add_route("air", Route("grove", "town", mode="fly", duration=5))
    for who, name, site in (("lu", "Lu", "grove"), ("su", "Gardener Su", "grove"),
                            ("reed", "Bent Reed", "grove"), ("mei", "Mei", "town"),
                            ("keeper", "Keeper of the bronze bells", "town")):
        form = "Drumwing" if who == "reed" else "Human"
        c.people.add_person(who, Person(name), Body(form, senses=("sight", "hearing")), place=site)
    c.atlas.set_budget("lu", "walk", 4, reason="A single loaded descent")
    c.atlas.set_budget("reed", "fly", 5, reason="Glide on the valley wind")
    c.beasts.describe("wing", Species(
        "Drumwing heron", "Silver minnows", "Hears a frog's pulse", "Glides", "One leg tucked",
        "Nests in pairs", "Remembers tunes", "Stores echoes in its crop", habitat="Quiet cliffs"))
    c.beasts.identify("reed", Beast(
        "wing", "Adult", "Counts beats", "Shy", "Once nested beneath a cracked gong",
        "Find a quiet eave", "A peal at close quarters", territory=("grove",)))
    c.hunts.track("reed", "grove", "resident", habits=("Folds its wings at dawn",),
                  reason="The old nest still holds.")

    c.wilds.add("canopy", Ecology("grove", "Hush trees", "Catch thunder in pairs", "Quiet air"))
    c.wilds.add("roost", Ecology("grove", "Cliff nests", "Shelter young", "Guano", ("canopy",)))
    c.wilds.register("tree", TreasureSource(
        "canopy", "fruit", "A graft from the bell foundry", "Cold dew", "Swallows echoes",
        "Wrap in felt", "The gardeners share the harvest"), renewal=18)
    c.atlas.add_vein("root", "grove", Vein(24, 24, 2, 4))
    c.atlas.set_draw("root", {"orchard": 2, "kiln": 2}, reason="The kiln fires at sunrise.")
    c.ecology.schedule("buds", Bloom("tree", "Green fruit", 6, vein="root", branch="orchard",
                                     per_unit=2), first=dawn + 6, period=26, through=dawn + 32,
                       reason="Six cups open when the root pulse comes.")
    c.ecology.schedule("ripe", Weathering("tree", "Green fruit", into="Hush apricot", age=2,
                                          undisturbed=True), first=dawn + 8,
                       reason="Two minutes of dew close the seams.")
    c.ecology.connect("echo", "canopy", Disturbance(
        "roost", "Stone flakes drum on the cliff path.", duration=14, routes=("road",), closed=True),
        lag=3, reason="The returning echo shakes loose the shale beneath the nests.")
    c.ecology.schedule("fall", Weathering("tree", "Hush apricot"), first=dawn + 30,
                       reason="The last ripe skins burst as the sun reaches the bough.")

    def plan(at, key, actor, place, action, reason):
        c.background.plan(key, Ambition(actor, place, reason, (action,), target=1),
                          first=dawn + at, reason=reason)

    plan(11, "pick", "lu", "grove", Forage(
        "tree", "Hush apricot", 5 if fifth else 4, 3, "Clip the stalks", "Leave the blossoms",
        threshold=1, sign="A single fruit hums out of tune.", weight=1, shelf_life=90),
        "Pick for the bell school.")
    plan(13, "listen", "su", "grove", ReadSign("canopy", "activity/pick/1", sense="hearing"),
         "Listen for an unpaired fruit.")
    plan(19, "mend", "su", "grove", RestoreHabitat(
        "canopy", "activity/pick/1", 5, "hanging a hollow clay fruit beside the last one"),
        "Catch the next echo before it leaves the orchard.")
    plan(21, "flight", "reed", "grove", Migrate(
        "air", "town", 5, mode="fly", member="roost", habits=("Hides behind a bell rope",)),
        "Flee a shaking ledge.")
    sign = "A white heron crouches under the bell, wings over its ears."
    plan(23, "watch", "mei", "town", SightBeast("reed", "sight", "eaves", "Mei", sign),
         "Check the rafters before practice.")

    c.markets.fund("mei", 40, "Four pupils each contributed ten copper.")
    c.commerce.open("market", Market("town", "Hush apricot", "fruit", 10, 8, 12, 1, 5),
                    source="The bell school pays by the fruit.")
    c.commerce.stall("basket", "market", "lu", terms="Four fruits in felt")
    plan(10, "order", "mei", "town", SeekGoods("market", 4, 10, 20), "Order four practice mutes.")
    plan(20, "haul", "lu", "grove", Haul(
        "road", "town", 4, stock="activity/pick/1", crop="activity/pick/1", quantity=4),
        "Carry the order down the cliff path.")
    plan(22, "display", "lu", "town", StockStall("basket", "activity/haul/1"), "Unwrap the fruit.")
    c.personality.set("mei", Temperament(("protect", "music")), reason="Teach with a gentle hand.")
    aim = "Buy the fruit"
    c.personality.pursue("buy", "mei", "town", (
        Goal(aim, "music", (Shop("market"),)),
    ), first=dawn + 24, reason="Mute the four smallest bells for beginners.")
    c.personality.pursue("request", "mei", "town", (
        Goal("Shelter the bird", "protect", (Invite("keeper", "bells",
             "There's a heron under the bronze bell. May I bind the clappers until it leaves?",
             "Mei"),), requires=(Heard("eaves", statement=sign),)),
        Goal("Practise in silence", "music", (Invite("keeper", "bells",
             "I've got four hush apricots. Will you play the fifth bell so the children can follow?",
             "Mei"),), requires=(Experience(aim, "success"),)),
    ), first=dawn + 34, reason="Only the keeper may change the morning peal.")
    c.intervals.begin("dawn", "keeper", dawn + 60, activity="Polish the bronze bells.",
                      limits="Stay at the shrine.", interrupt_for="A request about the peal.")
    return c


def thunder_orchard(*, fifth=False):
    c = before_picking(fifth=fifth)
    if c.background.run().due != ("review/request/1",):
        raise RuntimeError("Mei has yet to bring a question to the keeper.")
    c.scenes.pause("keeper", "Four children wait barefoot on the cold tiles. Mei catches the "
                   "end of the bell rope before it can brush your shoulder.",
                   location="Bell Street · Morning practice", company=(("mei", "Mei"),),
                   last="bells", awaiting="What do you say or do?")
    return c
