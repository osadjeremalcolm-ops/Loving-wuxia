"""Six local mornings on the Reed Sky. Each can run without a viewpoint."""

from dataclasses import dataclass
from fractions import Fraction
from types import MappingProxyType

from .background import Ambition, Haul, Purchase, ReadSign, RestoreHabitat
from .ecology import Bloom
from .era_scale import DAY, YEAR
from .geography import Place, Route
from .harvest import Crop
from .identity import Body, Community, Person
from .motives import Heard
from .personality import Goal, Temperament
from .routines import Routine
from .services import Service
from .simulation import After
from .wilds import Ecology, TreasureSource


@dataclass(frozen=True, slots=True, kw_only=True)
class Habitat:
    """One seasonal harvest at risk. The watch's report may be out of date."""

    species: str
    role: str
    damage: str
    sign: str
    repair: str
    minutes: int
    grade: str
    maturity: str
    use: str
    reserve: str
    wait: int
    yield_size: int


@dataclass(frozen=True, slots=True, kw_only=True)
class Region:
    name: str
    land: str
    language: str
    history: str
    ago: int
    record: str
    custom: str
    festival: str
    day: int
    work: tuple[str, ...]
    names: tuple[str, ...]
    home: str
    market: str
    beyond: str
    lane: str
    walk: int
    tag: str
    shortcut: str
    path: str
    haul: int
    return_period: int | None
    vendor: str
    carrier: str
    trade: str
    good: str
    price: int
    stock: int
    need: int
    personal: str
    habitat: Habitat


REGIONS = MappingProxyType({
    "quince": Region(
        name="Bitter Quince", land="Long Loom", language="Orchard speech",
        history="A potter copied the scent of a founding fox onto a hundred beads. "
                "Three houses took to naming each child's first teacher at the gate. "
                "The fourth still sends a clerk with a county seal.",
        ago=87, record="The potter's fine, scratched on the gate of the public change house.",
        custom="At the Spring Unmasking you may borrow a robe in any size. "
               "In the root beds, keep the shape you arrived in.",
        festival="Spring Unmasking", day=17,
        work=("grafting quince", "glazing scent beads", "fitting stage robes"),
        names=("Luo Min", "Shi Tao", "Small Pear", "Lan Zhi", "Song Yu", "Huan"),
        home="Glaze Court", market="Plum-Stone Exchange", beyond="Witness Orchard",
        lane="The lane curves round the root beds. Borrowed robes dry on the outer wall.",
        walk=6, tag="narrow-footing",
        shortcut="Cross the finger-wide cap of the old orchard wall above the beds.",
        path="Padded planks span the feeder roots. The growers limit the weight on each.",
        haul=11, return_period=None, vendor="Gu Rou", carrier="Lan Li", trade="Grafting tutor",
        good="Roll of mulberry cloth", price=2, stock=5, need=3,
        personal="Buy a single roll to reline the puppet trunk.",
        habitat=Habitat(
            species="Glass bees", role="The first queens pollinate bitter quince on cold mornings.",
            damage="Frost split the woven roof above three winter hives.",
            sign="In each of the three hives the bees are massed on the one dry comb.",
            repair="Lash cloth over each split without covering the flight holes.",
            minutes=19, grade="Clear comb wax", use="Holds an orchard scent through firing.",
            maturity="The white caps turn clear and curl away from the full cells.",
            reserve="Leave every brood comb and take only the new cappings.",
            wait=3 * DAY, yield_size=5)),
    "basin": Region(
        name="Seven Wells", land="Long Loom", language="Basin cant",
        history="When the salt lake swallowed the winter road, seven riding wards cut a new "
                "circuit through red grass. The riders who stayed to tend the wells kept a "
                "seat at the pass election.",
        ago=136, record="The circuit carved on a saddle tree with seven tally holes.",
        custom="For the Thaw Ride each child ties a red thread to the next well's marker. "
               "The old hands find their way back by touch in the dust.",
        festival="Thaw Ride", day=43,
        work=("cutting ice", "felting saddle pads", "leading remounts"),
        names=("Kelu", "Red Mane", "Tugan", "Yan Xia", "Sura", "Stone Ears"),
        home="Felt Crescent", market="The Salt Ring", beyond="Foal Well",
        lane="Felt windbreaks follow the old shore past the tethering posts.",
        walk=9, tag="flight",
        shortcut="Ride the rising air over the salt gullies to the open patch behind the pens.",
        path="A narrow hide bridge takes one laden traveller across the thaw channel.",
        haul=23, return_period=None, vendor="Yu Te", carrier="Orun", trade="Well tender",
        good="Willow hurdle", price=3, stock=6, need=4,
        personal="Prop up the windward side of the lambing tent with one hurdle.",
        habitat=Habitat(
            species="Copper rushes", role="Dense stems catch blowing salt above the foaling pool.",
            damage="The remount herd broke through the fence at four bends.",
            sign="Hoofprints fill four gaps where the grass is cropped to wet stubble.",
            repair="Drive a willow hurdle across each gap to keep the herd on the high track.",
            minutes=46, grade="Copper rush pith", use="Swells at the smell of fresh water.",
            maturity="A second copper ring forms above the lowest joint.",
            reserve="Take only side stems above the salt line and leave the wet margin intact.",
            wait=19 * DAY, yield_size=7)),
    "crown": Region(
        name="Eel Crown", land="Orchard Sea", language="Current speech",
        history="A winter speaker lost the living crown halfway through a speech on fosterage. "
                "The pale eels slipped into a warm well beside the door. The next assembly "
                "put every brazier the same distance from the dais.",
        ago=32, record="Two rival accounts set in shell on the well rim.",
        custom="On Fry Night each river floats an empty cradle. Anyone willing to foster a "
               "displaced brood ties a knotted cord through the handles.",
        festival="Fry Night", day=68,
        work=("splicing tide ropes", "minding air wells", "marking nursery channels"),
        names=("Jian Yu", "Ni Shui", "Ah Hai", "Three Currents", "Lo", "Warm Stone"),
        home="Half-Tide Court", market="Floating Steps", beyond="Nursery Lock",
        lane="A deep runnel and a dry walkway share the lip of the air wells.",
        walk=8, tag="swim",
        shortcut="Follow the ebb through a low, completely flooded shell arch.",
        path="A floating pontoon carries a trough. The return gate opens on each quarter hour.",
        haul=14, return_period=15, vendor="Wen Pu", carrier="Ning Bo", trade="Lock keeper",
        good="Spun kelp screen", price=2, stock=4, need=2,
        personal="Hang one screen over the air well to catch blown sand.",
        habitat=Habitat(
            species="Lantern shrimp", role="At night their light guides fry to the nursery.",
            damage="Storm grit tore the screens on both nursery intakes.",
            sign="Two pale fans of silt spread through the shrimp beds.",
            repair="Stretch a screen across each intake and sluice the silt out to sea.",
            minutes=24, grade="Lantern shell", use="A shed shell glows faintly in freshwater.",
            maturity="The current lifts a crop of empty shells from the nursery floor.",
            reserve="Collect only hollow moults after the fry have passed.",
            wait=2 * DAY, yield_size=4)),
    "roof": Region(
        name="Red Roof", land="Ember Stair", language="Kiln speech",
        history="The oldest vent cooled enough for a child to touch the grille. Seven "
                "neighbourhoods pooled their embers in a single vault. Their names are "
                "still visible in seven colours on the white tiles above the door.",
        ago=211, record="The tiles of the first vault and a glazier's dated sketch.",
        custom="At the Debate of Colours, critics sit behind smoked glass. Last spring a "
               "human judge spent three days trying to spell one shade of orange.",
        festival="Debate of Colours", day=26,
        work=("sorting kiln tile", "tending vent shutters", "trimming lamp wicks"),
        names=("Qiu Dan", "Yu Shan", "Red Wick", "Little Bell", "He Luo", "Jin Fei"),
        home="Shutter Row", market="White Tile Arcade", beyond="South Ember Vault",
        lane="Roof tiles overlap above the ramps. Damp resting boxes stand clear of the flues.",
        walk=7, tag="ember-flue",
        shortcut="Take a hooded travelling brazier along the hot brick service flue.",
        path="A counterweighted cage descends to the vault. It rises every ten minutes.",
        haul=8, return_period=10, vendor="Bo Yan", carrier="Mei Xue", trade="Vent gardener",
        good="Basket of reed charcoal", price=3, stock=5, need=3,
        personal="Buy one basket to keep the glaze samples warm tonight.",
        habitat=Habitat(
            species="Vermilion lichen", role="A living seal keeps cold air out of the ember bank.",
            damage="The vent has cooled below the three nursery shelves.",
            sign="On each shelf the red edge of the seal is turning grey.",
            repair="Light a charcoal bed under each shelf and rake the heat out to the edges.",
            minutes=32, grade="Vermilion scale", use="A flake darkens before a flame goes out.",
            maturity="A red seam opens and the old grey scales loosen.",
            reserve="Brush only loose scales into a cold bowl, leaving the living seal whole.",
            wait=8 * 60, yield_size=3)),
    "tables": Region(
        name="High Nest Republic", land="Crane Tables", language="Reed calls",
        history="The potters under the rim won the right to send a single delegate with "
                "a bundle of household reeds. The old aerial families still dispute the size "
                "of the bundle. The potters pay for half the ballast.",
        ago=9, record="The reed vote pressed into the rim's last ballast invoice.",
        custom="On Cupfall Day pilots, crane fledglings and children with long fishing lines "
               "compete to catch a falling cup without tearing its ribbon.",
        festival="Cupfall Day", day=101,
        work=("checking ballast", "knotting cup ribbons", "firing nest tiles"),
        names=("High Note", "Yun Zhe", "Lan Yi", "Long Wing", "Qin Fei", "Sai"),
        home="Rim Terrace", market="Ballast Market", beyond="Assembly Nest",
        lane="A covered gallery follows the rim past water jars hung as plumb lines.",
        walk=10, tag="flight",
        shortcut="Glide between the pennants across the gap in the rim.",
        path="A rope cradle takes light loads to the nest. Retrieval runs every twelve minutes.",
        haul=13, return_period=12, vendor="Zhao Wu", carrier="Fu An", trade="Nest rigger",
        good="Reed wind mat", price=2, stock=7, need=4,
        personal="Fit a single wind mat over the workshop door.",
        habitat=Habitat(
            species="Cloud spiders", role="Their webs catch fog for the nest cisterns.",
            damage="A crosswind stripped the wind mats from the four cistern posts.",
            sign="Loose silk whips round all four posts and the drip bowls are dry.",
            repair="Wrap a mat round each post to give the spiders shelter for spinning.",
            minutes=27, grade="Fog silk", use="The thread draws moisture through unglazed clay.",
            maturity="New webs fill the bowls and the spiders drop their old anchor lines.",
            reserve="Gather the old strand under each bowl once a new web holds dew.",
            wait=DAY, yield_size=4)),
    "grove": Region(
        name="Grove That Walks", land="Rain Mirror", language="Sapwood speech",
        history="A market promise reached the eastern roots a season after the timber was "
                "sold. The grove began cutting a second date into each bargain, the day "
                "the speaker last heard from the parent tree.",
        ago=264, record="A double-dated plank kept dry above the oldest nursery.",
        custom="At First Leaf the children carve their names on fallen wood. An independent "
               "sapling may choose a new name and plant the old one under a stone.",
        festival="First Leaf", day=36,
        work=("carving message boards", "carrying pollen", "lining water trenches"),
        names=("Lin Qiao", "Old Rain", "Fang Zhi", "Third Bud", "Wu Ye", "Lian"),
        home="Mobile Nursery", market="Cutwood Market", beyond="East Relay",
        lane="A cedar ramp runs beside damp soil. Travellers rest where roots lift the boards.",
        walk=8, tag="root-grip",
        shortcut="Sink travelling roots into the steep bank and pull straight up to the stalls.",
        path="Thin limestone shelves carry small loads above a disappearing stream.",
        haul=21, return_period=None, vendor="Yu Jian", carrier="Xia Tong", trade="Water steward",
        good="Pad of wet moss", price=2, stock=4, need=3,
        personal="Keep one pad for the cuttings in the nursery window.",
        habitat=Habitat(
            species="Thread fungus", role="Damp threads carry speech between rooted offspring.",
            damage="A sinkhole drained three stretches of the buried relay.",
            sign="Three exposed lengths snap like dry hair when a message passes.",
            repair="Press a dripping pad into each break and cover it with fallen bark.",
            minutes=37, grade="Echo cap", use="A ripe cap repeats the last syllable it heard.",
            maturity="Blue spots appear on the closed caps at the first message after rain.",
            reserve="Cut closed caps above the threads and leave the oldest to shed spores.",
            wait=6 * DAY, yield_size=5)),
})


SURVEYED_LANDS = MappingProxyType({
    "Long Loom": ("major", 61_200_000_000), "Rain Mirror": ("lesser", 18_360_000_000),
    "Ember Stair": ("island", 3_800_000),
})


def _map(c, r):
    a = c.atlas
    a.add_place("region", Place("sky", r.land))
    chart = "The spring survey of the two shores."
    # A local sea lies inside a marine share. A floating island can move over
    # that same water. Neither spends another continental or ocean allocation.
    if r.land == "Orchard Sea":
        c.terrain.measure("region", "area", 24_000_000, unit="km²", reason=chart)
        c.terrain.measure("region", "mean depth", 2, 5, reason=chart)
    elif r.land == "Crane Tables":
        c.terrain.measure("region", "individual island", Fraction(1, 2), 800,
                          unit="km²", reason=chart)
        c.terrain.measure("region", "inhabited islands", 40, 80, unit="count", reason=chart)
        c.terrain.measure("region", "migration", 3000, 8000, reason=chart)
    else:
        tier, area = SURVEYED_LANDS[r.land]
        c.regions.register("region", tier, area, reason=chart)

    a.add_place("district", Place("sky", r.name, parent="region", description=r.history))
    if r.land == "Crane Tables":
        c.terrain.measure("district", "upper face", 61, unit="km²",
                          reason="The ballast office counts the top of this one table.")
    _roads(c, r)


def _roads(c, r):
    a = c.atlas
    for key, name, detail in (("home", r.home, r.lane), ("market", r.market, r.custom),
                              ("beyond", r.beyond, r.habitat.role)):
        a.add_place(key, Place("sky", name, parent="district", description=detail))
    for origin, destination in (("home", "market"), ("market", "home")):
        a.add_route(f"{origin}-{destination}", Route(
            origin, destination, duration=r.walk, description=r.lane))
    a.add_route("shortcut", Route("home", "market", duration=r.walk // 2,
                                  requires=(r.tag,), capacity=3, description=r.shortcut))
    # The outbound carrying limit includes one unit for the traveller.
    a.add_route("market-beyond", Route("market", "beyond", duration=r.haul,
                                       capacity=1 + r.need, description=r.path))
    a.add_route("beyond-market", Route("beyond", "market", duration=r.haul,
                                       departures=(0,) if r.return_period else (),
                                       period=r.return_period, capacity=1 + r.need,
                                       description=r.path))


def _community(c, r):
    c.establish("local-history", r.history)
    c.history.record("local-history", "sky", ago=r.ago, place="district", source=r.record)
    c.people.add_community("locals", Community(
        r.name, places=("district",), languages=(r.language,), beginnings=r.history,
        sustenance=r.habitat.role, customs=(r.custom,),
        learning=f"Apprentices find work {', '.join(r.work[:-1])} and {r.work[-1]}.",
    ), reason=r.record)
    c.calendar.add("festival", Routine("sky", r.festival, (r.day - 1) * DAY + 17 * 60,
                                       3 * 60, period=YEAR, place="market", welcome=True))
    for key, name, site, trade, age in (("vendor", r.vendor, "market", "Stall keeper", 48),
                                        ("carrier", r.carrier, "beyond", r.trade, 34)):
        person = Person(name, homes=(site,), communities=("locals",),
                        languages=(r.language,), occupations=(trade,))
        c.people.add_person(key, person, Body("Human", senses=("sight", "hearing", "touch")),
                            place="market")
        c.longevity.register(key, age, reason="The spring household returns.")


def _supply(c, r):
    h = r.habitat
    c.wilds.add("habitat", Ecology("beyond", h.species, h.role, h.grade))
    c.wilds.register("spring", TreasureSource(
        "habitat", h.grade, h.role, h.maturity, h.use, h.reserve,
        f"The keepers at {r.beyond} have first pick of the spring yield."))
    c.wilds.disturb("damage", "habitat", h.damage, h.sign, blocks=True)
    c.harvest.reap("stock", Crop(r.good, "piece", "market", "vendor", 1, r.stock,
                   r.vendor, r.vendor, r.vendor, "Materials paid for",
                   f"First consignment at {r.market}", weight=1))
    c.services.set("stall", Service("market", r.good, r.price, provider="vendor"),
                   reason="The opening price in copper for one piece.")
    c.markets.bind_stock("stall", "stock", "One physical consignment.")
    c.markets.fund("carrier", r.price * r.need, "Personal savings for the season.")
    c.tell("carrier", "request", "Night watch", h.damage)
    c.personality.set("carrier", Temperament(("repair", "home")),
                      reason=f"Take care of {r.beyond} before buying for home.")

    # An amended report or insufficient stock can divert the same money
    # to a smaller private purchase. Only the complete order sets out.
    c.personality.pursue("supply", "carrier", "market", (
        Goal(f"Collect supplies for {r.beyond}.", "repair",
             (Purchase("stall", "vendor", "stock", r.need, r.need * r.price),),
             requires=(Heard("request", statement=h.damage, source="Night watch"),), target=1),
        Goal(r.personal, "home", (Purchase("stall", "vendor", "stock", 1, r.price),), target=1),
    ), first=392, reason="The stall keeper reaches the next order at 06:32.")
    c.atlas.set_budget("carrier", "walk", r.haul, reason=f"The journey back to {r.beyond}.")
    c.simulation.follow("delivery", After("supply", option=0), Ambition(
        "carrier", "market", f"Bring the supplies to {r.beyond}.",
        (Haul("market-beyond", "beyond", r.haul, stock="activity/supply/1",
              crop="stock", quantity=r.need),), target=1,
    ), delay=r.haul, reason=r.path)
    c.simulation.follow("inspect", After("delivery"), Ambition(
        "carrier", "beyond", "Check the night watch's report.",
        (ReadSign("habitat", "damage"),), target=1,
    ), delay=1, reason=f"Check {r.beyond} for signs of damage.")
    c.simulation.follow("repair", After("inspect"), Ambition(
        "carrier", "beyond", h.repair,
        (RestoreHabitat("habitat", "damage", h.minutes, h.repair,
                        stock="activity/delivery/1", quantity=r.need),), target=1,
    ), delay=h.minutes, reason=h.repair)
    c.simulation.effect("renewal", After("repair"),
                        Bloom("spring", h.grade, h.yield_size), delay=h.wait, reason=h.maturity)


def district(c, origin):
    """Make exactly one origin in an empty chronicle and leave the player unchosen."""
    r = REGIONS[origin]
    c.add_world("sky", reading=380)
    c.cosmos.reed_sky("sky")
    c.surface.measure("sky")
    c.history.reed_sky("sky")
    _map(c, r)
    _community(c, r)
    _supply(c, r)
