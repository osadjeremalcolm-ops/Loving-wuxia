"""A faster calendar does not widen a gate. Play from inside the garden."""

from fractions import Fraction

from .arts import Ability
from .census import Census
from .cosmology import WorldProfile
from .examples import reed_sky
from .gates import Gate
from .geography import Place
from .harvest import Crop
from .identity import Body, Community, Person
from .inner_trade import InnerFarm, export, pick
from .interiors import Habitat, Interior
from .reserves import Reserve
from .routes import Passage
from .seasons import DAY
from .services import Service


SEASON = 90 * DAY
FARM = InnerFarm("moonwort", Crop(
    "Moonwort", "basket", "beds", "lan", 8, 10, "The eight gardens", "The terrace crews",
    "The growers", "Fifty for the households and ten for seed", "Lan keeps the gate tally"),
    SEASON, 50, 10, needs=("spring water",), laws=("returning dew",),
    km2_per_bed=Fraction(1, 100))
LOCATION = "The fourth opening · Six Harvests"
COMPANY = (("ya", "Gardener Ya"),)


def garden():
    """The agreement at planting time. A visitor to Willowwake holds the garden."""
    c = reed_sky(cosmology=True)
    c.add_world("garden", parent="sky")
    c.atlas.add_place("beds", Place("garden", "The eight terraces"))
    c.people.add_community("growers", Community(
        "The eight gardens", places=("beds",),
        institutions=("The crews elect a keeper to assign the last lift each season.",)),
        reason="Eight willow seals in the tally house")
    for person, name, place in (("xu", "Master Xu", "willowwake"),
                                ("min", "Apothecary Min", "willowwake"),
                                ("lan", "Lan", "beds"), ("ya", "Gardener Ya", "beds")):
        local = place == "beds"
        record = Person(name, homes=("beds",) if local else (),
                        communities=("growers",) if local else ())
        c.people.add_person(person, record, Body("Human", senses=("sight", "hearing", "touch")),
                            place=place)
    c.longevity.register("lan", 23, reason="First year as keeper")
    c.longevity.register("xu", 420, reason="Anniversary of the spring's first turning")
    c.progression.establish("xu", 8, basis="The spring returns to its own core.",
                            functions=("turn the spring",))
    c.reserves.set("xu", "qi", Reserve(8, 8, 3), reason="Before winding the spring")
    c.interiors.found("garden", Interior(
        "beds", "The underside of a silver willow leaf", "A spring under the terraces",
        governments=("growers",), renewal="The wheel runs on returning dew.",
        contingency="Pin the wheel to match the outer seasons if the spring dries."),
        founder="xu", reason="A willow cutting rooted on the inside of the leaf.")
    c.cosmos.chart("garden", WorldProfile(
        "Six Harvests", "Xu's willow", "The deep spring", laws=("returning dew",)),
        parent="sky", reason="The willow feeds from a Reed Sky river.")
    c.interiors.habitat("beds", Habitat(conditions=("spring water",), cycle="90-day rotation"),
                        reason="All eight terraces draw from the spring.")
    c.inner_worlds.survey("garden", 360, plots={"beds": Fraction(8, 100)},
                          evidence="The crews chained eight hectares along the south bank.")
    c.inner_worlds.plant(FARM, evidence="The crews planted the eight beds together.")
    c.services.set("racks", Service("beds", "Dry the surplus", provider="ya", capacity=20),
                   reason="The crews share the drying racks between pickings.")
    c.censuses.record("gardens", "beds", Census(2400), boundary="The whole inner valley",
                      meaning="Usual residents", source="New Year hearth roll")
    c.population.link("gardens", settlements=8, source="The eight seals")
    c.practitioners.classify("gardens", (87, 19, 4, 2, 0, 1), source="Local practice halls")
    c.progression.establish("ya", 6, basis="A lasting island under a single green shoot.",
                            functions=("root a cutting",))
    c.practitioners.track("gardens", "ya", martial=False, source="Spring hall")
    c.add_world("shoot", 2, parent="garden")
    c.atlas.add_place("islet", Place("shoot", "The root island"))
    c.interiors.found("shoot", Interior("islet", "A young leaf", "The first green root"),
                      founder="ya", reason="Mud held its shape through a winter under the shoot.")
    c.cosmos.chart("shoot", WorldProfile("Root Island", "Ya's first cutting", "The spring"),
                   parent="garden", reason="The shoot drinks from the terrace.")
    c.inner_worlds.survey("shoot", Fraction(1, 10_000),
                          evidence="Ten metres each way. Paired buds mark two dawns per valley day.")
    c.inner_worlds.retime("garden", 6, body="xu", function="turn the spring", costs={"qi": 3},
                          support="Six vanes catch the returning dew. The crews tend the wheel.")
    quarter = SEASON // 4
    c.link("bough", Passage("garden", "sky", first_opening=quarter, period=quarter,
                             opening_duration=1))
    c.gates.open("bough", Gate("beds", "willowwake", ("cargo", "power"), capacity=12, unit="basket"),
                 reason="Each silver leaf lifts a basket before the branch bends.")
    c.arts.define("screen", Ability(
        "Curtain of Eight Rains", "Silver willow", "Draw dew across the gate",
        "One exposed bank", "Catch loose soil in a net of roots", "One leaf and two qi",
        "While the branch reaches outside", "Cut the hanging roots", "Learn to turn a flood",
        conduit="bough", functions=("turn the spring",)), costs={"qi": 2})
    c.inner_worlds.bind("screen", Fraction(8, 100), conditions=("spring water",),
                        evidence="Each of the eight wet hectares lends a single root.")
    c.arts.learn("xu", "screen", evidence="Xu held a crumbling ferry step at the last flood.")
    return c


def _lift(c, source, key):
    export(c, c.inner_worlds.farm("moonwort"), source, key, 12, gate="bough", recipient="min",
           evidence="The crews authorised a delivery to the Willowwake dispensary.")


def six_harvests():
    """Play six confirmed local pickings and three agreed lifts. Stop at the fourth."""
    c = garden()
    dates = {i * SEASON // 6 for i in range(1, 7)}
    windows = {i * SEASON // 4 for i in range(1, 5)}
    source = None
    for date in sorted(dates | windows):
        c.advance(date - c.now)
        if date in dates:
            if source is not None:
                c.harvest.preserve(source, workshop="racks", shelf_life=8 * SEASON,
                                   method="Rack-dried moonwort")
            source = pick(c, c.inner_worlds.farm("moonwort"),
                          evidence="Eight crews set down ten baskets apiece.", seed_keeper="ya")
            c.harvest.use(source + " residents", 50, reason="The households put up winter tea.")
            c.harvest.use(source + " seed", 10, reason="Ya replants the eight beds.")
        if date in windows and date < SEASON:
            key = f"lift-{date * 4 // SEASON}"
            _lift(c, source, key)
            c.harvest.receive(key)
    c.interiors.record("garden", "beds", "A slip has torn open the lower bank.",
                       cause="The water rose behind the new cut.")
    c.scenes.say("roots", "ya", "bank", "Give me twelve with the roots still wet. "
                 "I can stitch the bank before the spring eats it.",
                 source="Gardener Ya", to=("lan",))
    c.scenes.pause("lan", "The silver branch dips into reach. Min has the first thirty-six "
                   "baskets. Twelve more will fill the dispensary order. The older cuttings "
                   "have dried on the racks. Only twenty still have living roots. "
                   "Ya holds out both mud-streaked hands.",
                   location=LOCATION, company=COMPANY, last="bank",
                   awaiting="The branch will lift in six local minutes. What do you do?")
    return c


def _fresh(c):
    if c.scenes.resume("lan").last is None or c.now != SEASON:
        raise ValueError("return to the fourth opening")
    return f"{FARM.key} @ {c.reading('garden')}"


def fill_order(c):
    """Lan sends the last twelve. Min still has to collect them on the far side."""
    _lift(c, _fresh(c), "lift-4")
    return c.scenes.pause("lan", "Twelve baskets vanish through the leaf. Ya counts the "
                          "eight left and looks down at the breach. Water is running through.",
                          location=LOCATION, company=COMPANY, awaiting="Where do you start?")


def mend_bank(c):
    """Lan gives Ya the living roots. Let the crew attempt the repair in play."""
    c.harvest.allocate(_fresh(c), "bank-roots", 12, holder="ya",
                       reason="Lan releases the wet roots to the lower bank crew.")
    return c.scenes.pause("lan", "Ya shoulders the first two baskets. Eight remain beside "
                          "the open branch. You can hear the bank giving way below.",
                          location=LOCATION, company=COMPANY, awaiting="What do you send?")
