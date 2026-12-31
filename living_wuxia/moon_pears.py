"""Optional VIII.6 opening. The keeper has promised all twenty-four."""

from .chronicle import Chronicle
from .gates import Gate
from .geography import Place
from .harvest import Crop, Store
from .identity import Body, Community, Person
from .interiors import Interior
from .routes import Passage
from .services import Service


def moon_pears() -> Chronicle:
    """At the first lift, with both local shares delivered and the gate empty."""
    c = Chronicle()
    c.add_world("sky")
    c.add_world("spring", rate=2, parent="sky")
    c.atlas.add_place("quay", Place(
        "sky", "White Ladle Quay",
        description="The handle of an old ladle passes through the table. Its bowl faces up. "
                    "A strip of thin paper runs along the rim to catch the first drop of juice.",
    ))
    c.atlas.add_place("orchard", Place(
        "spring", "The Eight Beds",
        description="One white flower on each pear opens as it ripens. Petals on the ground "
                    "mean you can smell the whole orchard from the village.",
        landmarks=("The inverted bowl", "Six racks over warm stone", "A root with a door"),
    ))
    p = c.people
    p.add_community("pickers", Community(
        "The Long Aprons", places=("orchard",),
        beginnings="Two families once took turns sleeping under the trees to catch the fruit.",
        customs=("A cut from a picking hook gives the injured hand first claim on light work.",),
        institutions=("The rack tenders choose who works the warm stone each morning.",),
    ), reason="The pickers have come to take their share")
    human = Body("Human", senses=("sight", "touch", "smell", "hearing"))
    p.add_person("tang", Person(
        "Tang Huan", occupations=("Cultivator", "Maker of ladles"),
        development="She gave the harvest key to a resident after sleeping through a late frost.",
    ), human, place="quay")
    p.add_person("keeper", Person(
        "Bei", homes=("orchard",), occupations=("Keeper of the harvest key",),
        development="This is Bei's first sale on a personal seal. The old keeper kept a spare "
                    "seal with the ferryman, a precaution no one has explained.",
    ), human, place="orchard")
    p.add_person("aunt", Person(
        "Auntie Yi", homes=("orchard",), communities=("pickers",),
        occupations=("Rack tender",), familiar_skills=("Peeling fruit in a single turn",),
        development="She keeps a row of dried petals for children to float in the ditch.",
    ), human, place="orchard")
    p.add_person("root", Person(
        "Four Knocks", homes=("orchard",), occupations=("Keeper of the grafts",),
        development="She would like a seedling of her own to keep at the door.",
    ), Body("Root spirit", senses=("pressure", "warmth", "hearing")), place="orchard")
    p.add_person("buyer", Person(
        "Cai Jin", occupations=("Cook for the night boats",),
        development="Cai has hired a musician for the first departure of each crew.",
    ), human, place="quay")
    c.interiors.found("spring", Interior(
        "orchard", "The white rim of Tang's ladle", "A spring rising through porous silver",
        extent="Eight pear beds, a village and a wet meadow within an hour's walk.",
        renewal="The root spirits bed fresh stones in the spring each winter.",
        strain="A crack along the handle has slowed the lift.",
        dependencies=("Silver stones from outside",), spirits=("root",),
        contingency="The village holds three winters of stones in a covered pit.",
    ), founder="tang", reason="Tang worked a hollow into a ladle wherever a drop would cling")
    c.link("pear-gate", Passage("spring", "sky", period=60, opening_duration=5))
    c.gates.open("pear-gate", Gate(
        "orchard", "quay", modes=("cargo",), capacity=9, unit="basket",
    ), reason="One row fits under the repaired rim each time the ladle turns")
    c.services.set("drying", Service(
        "orchard", "Dry pear slices on the warm stone", provider="aunt", capacity=6,
        terms="Six baskets in a batch. Ask the tender before setting anything down.",
    ), reason="Yi has the morning shift")
    c.harvest.set_store("cupboard", Store(
        "orchard", "Six shallow shelves cut into the cool side of the stone.", weight_limit=18,
    ), reason="Each shelf bears a three-jin basket")
    c.harvest.reap("pears", Crop(
        "Moon pears", "basket", "orchard", "keeper", beds=8, per_bed=5,
        planted_by="Four Knocks and her sisters", worked_by="The Long Aprons",
        owner="The holder of the harvest key after division",
        owed="Four to the roots, twelve to the pickers and twenty-four promised to Cai Jin.",
        control="Bei can lift the baskets. The rack tenders can refuse a drying.",
        shelf_life=240, weight=3, sensitive_to=("wood smoke",),
    ))
    c.harvest.allocate("pears", "compact", 4, holder="root",
                       reason="The old compact returns one basket for every pair of beds")
    c.harvest.allocate("pears", "families", 12, holder="aunt",
                       reason="Six baskets for each picking household")
    c.social.propose("dry", "aunt", ("keeper", "aunt"),
                     "Leave the last six on my racks and give us the peel for winter tea.")
    c.social.answer("dry", "aunt", "accept")
    c.establish("blue-thread", "Cai tied six blue knots for crews delayed by fog. He can "
                "take dried fruit for those crews if he receives word on the first lift.")
    c.tell("buyer", "boats", "The pilot's morning tally",
           "Six crews are still up the bend. We heard the bells just after dawn.")
    c.tell("keeper", "order", "Bei's seal on yesterday's order",
           "Twenty-four baskets of fresh moon pears for Cai Jin at White Ladle Quay.")
    c.tell("keeper", "lift", "Four Knocks",
           "I can feel the crack with my teeth. Nine fit now. Two lifts before the fruit turns.")
    c.tell("keeper", "dry", "Auntie Yi",
           "Give me the peel and I'll dry the last six. Quick, Bei. What goes up first?")
    return c
