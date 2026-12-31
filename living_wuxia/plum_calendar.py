"""XVI.9. Twenty springs within the seed, ten winters at a friend's door."""

from .chronicle import Chronicle
from .gates import Gate
from .geography import Place
from .identity import Body, Person
from .interiors import Interior
from .intervals import Turning
from .routes import Passage


YEAR = 365 * 1440


def plum_calendar():
    c = Chronicle()
    c.add_world("vale")
    c.add_world("seed", 2, parent="vale")
    c.atlas.add_place("store", Place("seed", "The store beneath the kernel"))
    c.atlas.add_place("sill", Place("vale", "The almond seller's door"))
    for key, name, place, age in (("guest", "Nie", "store", 28),
                                  ("friend", "Song", "sill", 31),
                                  ("painter", "Nine Reds", "sill", 34)):
        c.people.add_person(key, Person(name), Body("Human", senses=("sight",)), place=place)
        c.longevity.register(key, age, reason="The almond seller's family register.")
    c.interiors.found("seed", Interior("store", "A cracked plum stone",
                      "The spring sends up one garden of grain for every bloom."),
                      founder="guest", reason="A legacy of the kernel keepers.")
    c.link("sprout", Passage("seed", "vale", first_opening=10 * YEAR))
    c.gates.open("sprout", Gate("store", "sill", ("body",)),
                 reason="When the outer tree bears a second crown.")
    c.training.begin("bloom", "guest", "Keep a second garden alive through a dry spring.",
                     steps=("Root in wet wood", "Bloom on dry wood"))
    c.intervals.schedule("paint", Turning("vale", YEAR, "The almond seller renews the paint",
                                          "What colour is the door?", YEAR, 10 * YEAR))
    c.intervals.schedule("vow", Turning("vale", 4 * YEAR, "Nine Reds has a question for Song",
                                        "Do they want a household together?"))
    c.intervals.schedule("trees", Turning("seed", 10 * YEAR, "A decade of grafts",
                                          "What lived?", 10 * YEAR, 20 * YEAR))
    c.establish("private", "Song would consider a second wedding if she kept the almond stall.")
    c.tell("guest", "door", "Song's farewell", "I'll paint it green so you can find us.")
    c.tell("guest", "seed", "The two rings of the stone", "Two springs here to one in the vale.")
    return c


def winters(c, *, marry):
    """One possible long order. The independent household decision belongs to the keeper."""
    if type(marry) is not bool or c.reading("seed") or c.reading("vale") or c.ratio(
            "vale", "seed") != 2:
        raise ValueError("review the two seasons and the household first")
    if marry:
        for person in ("painter", "friend"):
            c.harvest._present(person, "sill")
    i = c.intervals
    i.begin("tend", "guest", 20 * YEAR, activity="Stay for twenty harvests.",
            limits="Maintain the grain bed and test the grafts.",
            interrupt_for="A failed crop or a danger to the gardener.")
    for point in i.walk():
        if set(point.due) - {"paint", "trees", "vow"}:
            return i.current()
        if "paint" in point.due:
            colour = "green" if c.reading("vale") < 9 * YEAR else "gold"
            i.resolve("paint", colour)
        if "vow" in point.due:
            if marry:
                pair = ("painter", "friend")
                for person in pair:
                    c.harvest._present(person, "sill")
                terms = dict(residence="Above the stall", succession="The stall stays Song's")
                c.social.propose("home", "painter", pair, "Keep the almond stall together.",
                                 consequences=c.households.marriage_terms(*pair, **terms))
                c.households.negotiate("home", *pair, **terms)
                for person in pair:
                    c.social.answer("home", person, "accept")
                c.households.marry("home", evidence="The winter register.")
            i.resolve("vow", "A winter wedding." if marry else "They keep separate homes.")
        if "trees" in point.due:
            steps = () if i.history("trees") else ("Root in wet wood",)
            c.training.record("bloom", "Graft onto the test trees.", spent=100 * 60 * 10,
                              conditions="Ten springs. Rain at each flowering.", completed=steps)
            i.resolve("trees", "The wet grafts take. Dry flowering remains untested.")
    return i.end("The second crown has reached the sill.")


def return_home(c):
    if c.intervals.span("tend").ended is None or not c.intervals.history("paint"):
        raise ValueError("settle the gardener's work and the outer winters first")
    colour = c.intervals.history("paint")[-1].outcome
    c.gates.cross("sprout", "guest", anchor="The second crown", exit_plan="Rest in the market",
                  reason="Step out of the plum stone.")
    c.tell("guest", "door", "The old almond stall", f"The door is {colour}.")
