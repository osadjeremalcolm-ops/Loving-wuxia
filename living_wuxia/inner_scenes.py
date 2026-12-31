"""Two-sided openings for VIII.12 and VIII.16. Each stops at a live choice."""

from .bouts import Terms
from .chronicle import Chronicle
from .gates import Gate
from .geography import Claim, Place
from .identity import Body, Community, Person
from .interiors import Habitat, Interior
from .reserves import Reserve
from .routes import Passage
from .routines import Routine
from .seasons import DAY, YEAR
from .split_fruit import split_fruit


_HUMAN = Body("Human", senses=("sight", "touch", "hearing"))


def funeral_embassy() -> Chronicle:
    """A gate is failing at the funeral of a cultivator whose world survives."""
    c = Chronicle()
    c.add_world("sea")
    c.add_world("sound", 3, parent="sea")
    c.atlas.add_place("beach", Place("sea", "Warm Sand", landmarks=("A nest of cracked shells",)))
    c.atlas.add_place("pier", Place("sound", "Pier of Bells",
                                    landmarks=("A bench reserved for foreign admirals",)))
    p = c.people
    p.add_community("ports", Community(
        "Twelve Soundings", places=("pier",), languages=("Boat signs",),
        institutions=("A boat from each town sits in council at the spring tide.",),
        customs=("A defeated captain gives the length of his mast in white ribbon.",),
    ), reason="The tides run through twelve harbour mouths.")
    for key, name, occupation in (("ancestor", "Yu Di", "Maker of boat bells"),
                                  ("heir", "Yu Nian", "Pilgrim"),
                                  ("escort", "Su Ban", "Courier of mourning gifts")):
        p.add_person(key, Person(name, occupations=(occupation,)), _HUMAN, place="beach")
    p.add_person("shell", Person(
        "Old Apricot", homes=("beach",), occupations=("Gate bearer",),
        development="She can find the sand where she hatched by the warmth on her lower shell.",
    ), Body("Sea tortoise", senses=("sight", "hearing", "warmth")), place="beach")
    p.add_person("envoy", Person(
        "Ho Lam", communities=("ports",), languages=("Boat signs", "Coastal"),
        loyalties=("The twelve crews who bought the tide wheels together",),
    ), _HUMAN, place="pier")
    c.interiors.found("sound", Interior(
        "pier", "Twelve bells share a single note.", "Yu Di sounds the bells every night.",
        governments=("ports",), dependencies=("Yu Di to sound the bells",),
        contingency="Each port has a tide wheel and one new bronze tongue.",
    ), founder="ancestor", reason="A bell held the wash of a harbour after the tide withdrew.")
    c.advance(2 * DAY)
    c.interiors.release("sound", support="The tide wheels ring the bells in succession.",
                        dependencies=("Open channels beneath the twelve wheels",),
                        reason="For six nights the old bell maker has listened in silence.")
    p.set_state("ancestor", "ended", reason="Yu Di dies at the ebb.")
    c.atlas.set_claim("inheritance", Claim("pier", "Yu Nian", "Hereditary rights to the pier"),
                      reason="The pier is named in the family will.")
    c.atlas.set_claim("berths", Claim("pier", "Twelve Soundings", "The crews own every berth"),
                      reason="The building accounts name all twelve crews.")
    for key, origin, destination, here, there in (
        ("inland", "sea", "sound", "beach", "pier"),
        ("seaward", "sound", "sea", "pier", "beach"),
    ):
        c.link(key, Passage(origin, destination))
        c.gates.open(key, Gate(here, there, ("body", "cargo", "voice"), capacity=3),
                     reason="Three clear scales along this edge of Old Apricot's shell.")
    c.gates.cross("seaward", "envoy", anchor="The bronze tongues stay on the boats.",
                  exit_plan="Return on a free scale before the tortoise swims.",
                  reason="Offer condolences and negotiate the first border.")
    c.social.propose("pier", "heir", ("heir", "envoy", "shell"),
                     "Carry the family seal to the pier and seat Yu Nian as harbour master.")
    c.social.answer("pier", "heir", "accept")
    c.social.answer("pier", "envoy", "decline")
    c.social.answer("pier", "shell", "undecided")
    c.tell("envoy", "ribbon", "The first captain",
           "If they offer us a mast length, find out whether they know what they are offering.")
    c.tell("escort", "parcel", "Yu Nian",
           "A bell for each town. Grandfather always tied white ribbon round a mourning gift.")
    c.tell("escort", "border", "Ho Lam",
           "I came to mourn a friend. The boats sent me to ask where your waters end.")
    c.tell("escort", "tide", "Old Apricot",
           "Rub the sand under my chin, would you? I mean to swim this summer. It is my last.")
    return c


def ordinary_light() -> Chronicle:
    """A decade of the same festival. A reflected lantern only carries colour."""
    c = Chronicle()
    c.add_world("hill")
    c.add_world("harbour", parent="hill")
    c.atlas.add_place("tea", Place("hill", "The kettle stone"))
    c.atlas.add_place("bridge", Place("harbour", "The bridge where the river bends"))
    c.people.add_person("owner", Person("Song Qi", occupations=("Tea seller",)), _HUMAN,
                        place="tea")
    c.people.add_person("maker", Person("Little Ge", occupations=("Lantern maker",)),
                        _HUMAN, place="bridge")
    c.longevity.register("maker", 8, reason="First year trusted to hang a light alone")
    c.interiors.found("harbour", Interior(
        "bridge", "The rim of a tea bowl", "Water returns under the bridge at every ebb.",
        reach="The bowl catches the colour of a light hung under the middle arch.",
    ), founder="owner", reason="Qi learned to pour without breaking the reflection of a bridge.")
    c.calendar.add("lights", Routine("harbour", "Hang a light for the boats", 0, 60, YEAR,
                                     place="bridge", participants=("maker",)))
    c.link("colour", Passage("harbour", "hill", period=YEAR, opening_duration=60))
    c.gates.open("colour", Gate("bridge", "tea", ("sense",), capacity=1),
                 reason="The first cup of the festival holds one colour until it cools.")
    reflections = (
        "A warm red circle floats in the first cup.",
        "Red again. You tip the bowl and the colour climbs.",
        "The tea goes ruby as the first star rises.",
        "A red ring lingers on the lip.",
        "Two cups poured from one pot. Only the first glows red.",
        "The new glaze looks almost black under the red.",
        "Red, even through a skin of cold tea.",
        "You can see the red through the thin wall of the cup.",
        "A drop on your thumb shines as red as the tea.",
        "Green. A drop on your thumb shines green too.",
    )
    for year, colour in enumerate(reflections):
        if year:
            c.advance(YEAR)
        if year == 9:
            c.interiors.record("harbour", "bridge", "Ge hangs a lantern of green silk.",
                               cause="A dyer pays her apprentices in the colours they mix.")
            c.tell("maker", "colour", "Master Luo",
                   "You can have the whole bolt. Nobody else wants green that loud.")
        c.gates.send("colour", "maker", "owner", colour,
                     subject="lamp", source=f"Festival cup {year + 1}", sense="sight", mode="sense")
    return c


def winter_sun() -> Chronicle:
    """Two heat requests, three generations and a choice made on the ground."""
    c = Chronicle()
    c.add_world("city")
    c.add_world("terraces", 3 * 365, parent="city")
    c.atlas.add_place("kiln", Place("city", "Hearth of the Yellow Ward"))
    c.atlas.add_place("sundial", Place("terraces", "The Twelve Noon Steps"))
    c.people.add_person("alchemist", Person("Bao Li", occupations=("Furnace attendant",)),
                        _HUMAN, place="kiln")
    c.people.add_person("doctor", Person("Yan Qing", occupations=("Ward physician",)),
                        _HUMAN, place="kiln")
    c.people.add_community("canals", Community(
        "The Stair Farmers", places=("sundial",), institutions=("The canal subscribers",),
        customs=("Keep a stalk from the first warm harvest under every new roof.",),
    ), reason="The upper terraces divided the cost by the hours each sluice ran.")
    c.interiors.found("terraces", Interior(
        "sundial", "A disk of thinning amber", "A white sun caught in the kiln lid",
        governments=("canals",), renewal="The sun stores a second summer in thirty local years.",
        will="Preserve the longest day, even if the night that follows must last a season.",
    ), founder="alchemist", reason="The white flame kept shining through a sealed lid.")
    c.link("heat", Passage("terraces", "city", period=30 * DAY, opening_duration=60))
    c.gates.open("heat", Gate("sundial", "kiln", ("power",), capacity=4),
                 reason="Four mirrored tiles under the kiln lid can each carry a ray.")
    c.gates.conduct("heat", "power", 4, effect="Enough heat for the first batch",
                    reason="The ward has exhausted its supply.")
    c.interiors.habitat("sundial", Habitat(("daylight",), cycle="Snow at noon"),
                        reason="Drawing all four rays left light without warmth.")
    c.tell("alchemist", "first", "The ward physician",
           "The first batch lasted. In thirty days I shall need as much again.")
    c.calendar.add("order", Routine("city", "Physician seeks another supplier", 30 * DAY + 45,
                                    60, place="kiln", participants=("doctor",)))
    c.advance(10 * DAY)
    c.interiors.habitat("sundial", Habitat(("daylight", "stored warmth"), cycle="Thaw"),
                        reason="The amber fills over thirty local years.")
    c.interiors.record("terraces", "sundial", "A canal toll will pay for a second rim of mirrors.",
                       cause="The first generation of subscribers kept the frozen seed jars.")
    c.advance(10 * DAY)
    c.interiors.record("terraces", "sundial", "Two mirrors turned inward hold the noon heat.",
                       cause="The children of the subscribers finish the first working array.")
    c.advance(10 * DAY)
    c.people.add_person("keeper", Person(
        "Ma Zhu", communities=("canals",), occupations=("Keeper of noon",),
        development="Her grandmother collected the first toll in seed jars.",
    ), _HUMAN, place="sundial")
    c.reserves.set("keeper", "rays", Reserve(4, 4, 4, "mirror handles"),
                   reason="The keepers can release the four stored rays in any combination.")
    c.gates.close("heat", reason="The third generation turned all four mirrors toward the fields.")
    c.calendar.add("test", Routine("terraces", "Test the rim through the coldest night",
                                   c.reading("terraces") + DAY, 12 * 60, place="sundial",
                                   participants=("keeper",)))
    c.tell("keeper", "test", "The astronomers",
           "In a day we try it on the barley. That woman in the drawings might be a furnace god.")
    c.tell("alchemist", "lid", "At the kiln", "Four bright squares on the lid. All four are cold.")
    c.tell("alchemist", "order", "Yan Qing",
           "How much will you have for me? I can still send up the hill for the rest.")
    return c


def red_flakes() -> Chronicle:
    """The sword is in use. The keeper is already at work on the other side."""
    c = split_fruit()
    p = c.people
    p.add_person("judge", Person("Aunt Shi", occupations=("Keeper of the yard",)),
                 _HUMAN, place="yard")
    p.attach("owner", "image", Body("Reflection in a copper blade", senses=("sight", "hearing")),
             place="orchard", reason="The keeper set a scrap of the original blade in a tree.")
    c.bouts.challenge("sleeve", "owner", "rider", Terms(
        "yard", "Open the dyers' fair", "Lift a silk loop from the other sleeve",
        "Blunt blades and footwork", "Touching skin with the point",
        "A torn cuff or a bruised wrist", "The winner names the fair colour", "judge",
    ))
    for who in ("owner", "rider"):
        c.bouts.answer("sleeve", who, "accept")
    c.bouts.start("sleeve", position="Liu Min's point has just passed beneath the loop.")
    p.direct("owner", "Flat of the blade against the back of the wrist")
    c.link("frost", Passage("vale", "coast"))
    c.gates.open("frost", Gate("orchard", "yard", ("signal",)),
                 reason="A copper inlay on the sword shares the colour of the orchard gauge.")
    c.establish("flakes", "Qiao Yun scraped the gauge to test its failing connection. "
                "Six new trees have split. A seventh is splitting.")
    c.interiors.record("vale", "orchard", "The keepers prop six branches and fetch more cloth.",
                       cause="The first frost has climbed the new row before harvest.",
                       effects=("Qiao Yun has orders to cut the copper if the frost follows it.",))
    c.tell("keeper", "gauge", "A hand on the inlay",
           "Cold all the way to the blade. There is just enough cloth to save the seventh.")
    c.tell("owner", "loop", "Aunt Shi", "One loop wins the colour. Keep the point off the wrist.")
    c.tell("owner", "gauge", "The orchard agreement",
           "A solid red line means the new trees split early. We settled on no other sign.")
    c.gates.send("frost", "keeper", "owner",
                 "Three red flakes shake loose from your sword. The third catches on Liu Min's loop.",
                 subject="gauge", source="Copper inlay", sense="sight")
    return c
