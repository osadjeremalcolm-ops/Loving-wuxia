"""Keeper examples for IX.8. Each application has particular means and limits."""

from difflib import SequenceMatcher

from .arts import Ability
from .chronicle import Chronicle
from .gates import Gate
from .geography import Place
from .identity import Body, Person
from .interiors import Habitat, Interior
from .paths import Dao
from .reserves import Reserve
from .routes import Passage


def travelling_coat() -> Chronicle:
    """A road, its imprint and an actual piece of a second world."""
    c = Chronicle()
    c.add_world("pass")
    c.add_world("lining", 4, parent="pass")
    c.atlas.add_place("yard", Place("pass", "The yard of Half a House"))
    c.atlas.add_place("lip", Place("pass", "South lip of the chasm", parent="yard"))
    c.atlas.add_place("far", Place("pass", "The orphaned kitchen"))
    c.atlas.add_place("stitch", Place("lining", "The road sewn in indigo"))
    c.people.add_person("courier", Person(
        "Fan Sha", occupations=("Mountain courier",),
        development="Sha stitched the road home in the dark after each delivery.",
    ), Body("Human", senses=("touch", "sight", "hearing")), place="yard")
    c.people.add_person("cook", Person("Ning", occupations=("Innkeeper",)),
                        Body("Human", senses=("sight", "hearing")), place="far")
    c.progression.establish("courier", 12, basis="A donkey crossed on an actual inner road.",
                            functions=("recall a grade", "lend a road"))
    c.paths.define("road", Dao(
        "The Way Underfoot", "A road remembers each change of weight.",
        "Walk both ways at every crossing.", "The return through the soles.",
        "Marks laid down before a slide may lead over an edge.",
    ))
    c.reserves.set("courier", "thread", Reserve(5, 5, 4), reason="Five turns on the bobbin.")
    c.interiors.found("lining", Interior(
        "stitch", "Twice-turned hem", "The wearer's returning step",
        contingency="A severed stitch drops any borrowed section back into the coat.",
    ), founder="courier", reason="A footpath appeared behind the final knot.")
    c.interiors.habitat("stitch", Habitat(("stone",), laws=("weight borne by indigo",)),
                        reason="A handcart rolled across the lining without sinking.")
    c.link("seam", Passage("lining", "pass", period=60, opening_duration=12))
    c.gates.open("seam", Gate("stitch", "yard", ("power",), capacity=1),
                 reason="One road can be laid before the bobbin has to cool.")
    c.arts.define("feel", Ability(
        "The Falling Stitch", "A blind descent", "Pinch the blue seam.",
        "A stitched road beneath the feet", "Feel its old descent in the finger.",
        "One free hand.", "Until the seam slips.", "A washout changes the road.",
        "Learn from an answering footstep.", requires=("road underfoot",),
        senses=("touch",), path="road",
    ))
    c.arts.define("grade", Ability(
        "Long Climb", "The return journey", "Tilt the shoulders into the remembered climb.",
        "The courtyard under the hem", "The yard takes on the slope of the climb.",
        "Spend one turn of thread.", "As long as the incline is held in mind.",
        "A defender can rush downhill.", "Find the slope that settles a cart.",
        area=True, focus=True, functions=("recall a grade",), establishes=("uphill",),
        path="road",
    ), parent="feel", costs={"thread": 1})
    c.arts.define("span", Ability(
        "The Half House Road", "A stitch crossed by a donkey", "Unwind a bend from the lining.",
        "The gap in the yard", "A real part of the indigo road bears a load.",
        "Four turns of thread.", "Until attention or the seam breaks.",
        "A deep cut in the road stays in the lining.", "Make a junction maintained by two inns.",
        functions=("lend a road",), conduit="seam", area=True, focus=True,
        establishes=("weight borne by indigo",), path="road",
    ), parent="grade", costs={"thread": 4})
    for key, deed in (("feel", "Found the turn in the dark."),
                      ("grade", "Made the uphill cart roll back."),
                      ("span", "Brought a donkey across between two roofs.")):
        c.arts.learn("courier", key, evidence=deed)
    c.establish("bridge", "A loose stone in the indigo bend will tilt under the second axle.")
    c.tell("courier", "gap", "Ning, shouting from the kitchen",
           "The yard fell away. I've got the wedding noodles on two carts and a hungry bride.")
    c.tell("courier", "thread", "A hand in your coat",
           "Five turns. The seam will stay open for twelve minutes. You tested one donkey.")
    return c


def red_ink() -> Chronicle:
    """Two lines of testimony, both actually read. A difference has no inherent verdict."""
    c = Chronicle()
    c.add_world("city")
    c.atlas.add_place("desk", Place("city", "The side window of the civil court"))
    c.people.add_person("scribe", Person("Lan Wu", occupations=("Copyist",)),
                        Body("Human", senses=("sight",)), place="desk")
    c.reserves.set("scribe", "ink", Reserve(2, 2, 1), reason="Two beads left in the stone.")
    c.arts.define("compare", Ability(
        "Rain of Red Ink", "Wu's first spoiled examination copy", "Hold both lines in mind.",
        "Two observed passages", "A bead marks a difference.", "A bead for a comparison.",
        "Just long enough to show a witness.", "Many differences obscure the page.",
        "Compare two performances of a sword turn.", senses=("sight",),
        requires=("both accounts remembered",),
    ), costs={"ink": 1})
    c.arts.learn("scribe", "compare", evidence="Found the substituted name in a lease.")
    c.establish("copy", "The ferry master changed the landing after the first letter went out.")
    c.tell("scribe", "crossing", "Letter signed in vermilion",
           "Take the new bride to the north stairs before the tide.")
    c.tell("scribe", "crossing", "A slip in the oarlock",
           "Take the new bride to the west stairs before the tide.")
    return c


def compare_lines(c: Chronicle, use: str, subject: str, first: int, second: int):
    """This trained use compares remembered words, preserving punctuation."""
    accounts = c.known("scribe", subject)
    if first == second or any(type(i) is not int or not 0 <= i < len(accounts)
                              for i in (first, second)):
        raise ValueError("choose two observed accounts")
    a, b = (accounts[i].statement.split() for i in (first, second))
    changes = tuple((" ".join(a[i:j]), " ".join(b[k:m]))
                    for kind, i, j, k, m in SequenceMatcher(None, a, b, autojunk=False).get_opcodes()
                    if kind != "equal")
    sign = "No red." if not changes else "Red at " + ", ".join(
        f"“{left}” beside “{right}”" for left, right in changes) + "."
    c.arts.invoke(use, "compare", "scribe", target=f"{subject} · {first} and {second}",
                  result=sign, duration=0, conditions=("both accounts remembered",))
    c.people.perceive("scribe", "sight", "beads", "The edge of the inkstone", sign)
    return changes


def returning_flock() -> Chronicle:
    """The wind remembers a wing. An awakened crane can answer for herself."""
    c = Chronicle()
    c.add_world("fen")
    c.add_world("marsh", 2, parent="fen")
    c.atlas.add_place("ford", Place("fen", "The last wet ford"))
    c.atlas.add_place("reeds", Place("marsh", "The reed beds"))
    c.people.add_person("herder", Person("Su Nao", occupations=("Marsh herder",)),
                        Body("Human", senses=("hearing", "touch")), place="ford")
    c.people.add_person("crane", Person(
        "Broken Comb", loyalties=("The birds still learning to fly",),
    ), Body("Awakened crane", senses=("sight", "wind"), traits=("wings",)), place="ford")
    c.interiors.found("marsh", Interior(
        "reeds", "Circle of hollow reeds", "Runoff from the inner hills",
        renewal="New whistles grow each spring in the shallows.",
    ), founder="herder", reason="One wing lingered in the wind after the last crane left.")
    c.interiors.habitat("reeds", Habitat(
        ("shallow water", "nesting room", "small fish"), occupants=("reed cutters",),
    ), reason="The cutters found minnows between the roots.")
    for key, a, b, here, there in (("in", "fen", "marsh", "ford", "reeds"),
                                  ("out", "marsh", "fen", "reeds", "ford")):
        c.link(key, Passage(a, b))
        c.gates.open(key, Gate(here, there, ("body",)), reason="An arch of reeds bends both ways.")
    c.social.propose("flight", "herder", ("herder", "crane"),
                     "Signal each turn. Lead the walkers while both of us agree to fly.")
    c.social.answer("flight", "herder", "accept")
    c.arts.define("wing", Ability(
        "The Returning Wing", "Breath held in a reed", "Play the last note backwards.",
        "A wingbeat still in the air", "Recall the last gust.", "Keep a reed to the lips.",
        "One breath.", "A second gust can scatter the first.", "Turn a reed fire's smoke.",
        requires=("recent wingbeat",), senses=("hearing",),
    ))
    c.arts.define("flight", Ability(
        "The Returning Flock", "A crane answered the reed.", "Repeat each signal at the ford.",
        "The walkers behind the flock", "Keep the fog open in their wake.",
        "Keep one hand on the reed.", "While the partners keep signalling.",
        "A pursuer can follow the same wake.", "Offer a route to a dry-season refuge.",
        focus=True, compact="flight", requires=("signal heard",), occupies=("reed hand",),
    ), parent="wing")
    c.arts.learn("herder", "wing", evidence="A reed fire bent away from the nest.")
    c.arts.learn("herder", "flight", evidence="Led the ferry hands through spring fog together.")
    c.tell("crane", "ford", "High above the road",
           "A second rider is hiding in the wake of the first.")
    c.tell("herder", "ford", "Broken Comb",
           "I will show you the way down. Who is that on the horse behind you?")
    return c


def guest_house() -> Chronicle:
    """IX.9. A ward on the drawing of steel and a second working on the lantern."""
    c = Chronicle()
    c.add_world("coast")
    c.atlas.add_place("house", Place("coast", "The house of the west window"))
    c.atlas.add_place("room", Place("coast", "Supper room", parent="house"))
    c.atlas.add_place("roof", Place("coast", "An awning outside the house"))
    for key, name, place in (("host", "Aunt Fei", "house"), ("guest", "Cheng", "room"),
                             ("guard", "Han Yue", "room")):
        c.people.add_person(key, Person(name), Body("Human", senses=("sight", "hearing")),
                            place=place)
    c.paths.define("part", Dao(
        "North Window", "A sword parts what has been joined.", "Part two floating leaves.",
        "The wrist's turn", "The sword must find the join.",
    ))
    c.paths.define("keep", Dao(
        "Painted Door", "An edge draws a boundary around something worth keeping.",
        "Keep a lantern lit among a hundred sleeves.", "The wrist's turn",
        "The keeper must recognise what belongs inside.",
    ))
    c.arts.define("supper", Ability(
        "No Drawn Steel", "Twelve generations of innkeepers",
        "Tie a knot as each guest takes a seat.", "Steel drawn within the threshold",
        "A blade so marked cannot wound a seated guest.", "A knot of silk for each place.",
        "While the knots remain.", "Anything loose at the setting of the table is unmarked.",
        "Extend the rule to a guest standing to leave.", area=True, path="keep",
    ))
    c.arts.define("lamp", Ability(
        "The Cut Between Lights", "A swordsman's service as a wick trimmer",
        "Turn the edge towards the tall flame.", "The join between two tongues of fire",
        "Separate a flame without cooling it.", "An unbroken line of sight.",
        "While the wrist holds the turn.", "A sleeve across the wick hides the join.",
        "Divide the two flames in a reflection.", senses=("sight",), focus=True, path="part",
    ))
    c.arts.learn("host", "supper", evidence="Fei sheltered the last party during a duel.")
    c.arts.learn("guard", "lamp", evidence="Han lit the entire shrine from one flame.")
    c.arts.invoke("knot", "supper", "host", target="The guest places",
                  result="The knots tighten with each new blade drawn.")
    c.arts.invoke("turn", "lamp", "guard", target="The two flames",
                  result="The flame stretches towards the blade.")
    c.establish("blade", "The kitchen knife lay loose when Fei set the table.")
    c.tell("guest", "meal", "Aunt Fei",
           "So long as you're seated, no steel drawn in my house can wound you.")
    c.tell("guest", "meal", "At the end of the table",
           "A knife lies beside the melon. The guard draws his sabre towards the lamp.")
    return c


def last_thread() -> Chronicle:
    """IX.13. A specific, earned skill gives the mender reason to set terms."""
    c = Chronicle()
    c.add_world("lane")
    c.atlas.add_place("shop", Place("lane", "The sleeve shop", landmarks=("One padded stool",)))
    c.people.add_person("mender", Person(
        "Pang Yi", occupations=("Cloth mender",),
        development="Yi remembers a dozen weddings by the way the bride asked to sit.",
    ), Body("Human", senses=("touch", "sight"), traits=("steady fingers",)), place="shop")
    c.people.add_person("visitor", Person("Lord Xin", occupations=("Keeper of a ruined sky",)),
                        Body("Immortal", senses=("sight",)), place="shop")
    c.progression.establish("visitor", 19, basis="Xin returns each time the winter stars set.")
    c.progression.establish("mender", 0, basis="A lifetime at the bench.")
    c.arts.define("thread", Ability(
        "The Last Thread", "An inherited wedding robe with a hundred later seams",
        "Spread the work on the knee. Turn the hem with the little finger.",
        "A surviving piece of the first maker's weaving",
        "Find the last thread touched by that maker.", "A quiet hand on the cloth.",
        "The thread stays where it was found.", "A replacement hem may have no such thread.",
        "Distinguish a maker's last touch from a later repair.", traits=("steady fingers",),
        senses=("touch",), requires=("woven", "within reach", "original thread"),
    ))
    c.arts.learn("mender", "thread", evidence="Found the founding panel beneath six new collars.")
    c.social.propose("estate", "visitor", ("visitor", "mender"),
                     "Teach me to find my teacher's last stitch. Take the apricot estate.")
    c.social.answer("estate", "visitor", "accept")
    c.establish("fragment", "Xin has only a cast of the pattern in blue glass.")
    c.tell("mender", "robe", "The bride's grandmother",
           "You found our first collar. Could you leave the little scorch mark in?")
    c.tell("mender", "offer", "Lord Xin",
           "My teacher made a sky. I'll give you the apricot estate if you show me her last stitch.")
    return c
