"""Ink Fan. Two rulings at the Cinnabar Kiln sect's Festival of Moths."""

from .background import Ambition, Cross, Interpret, Invite, PreservePart, Rehearse, Relay, Study
from .chronicle import Chronicle
from .cultivation import Finding
from .geography import Place
from .identity import Body, Community, Person
from .legacies import Legacy
from .progression import Demonstration
from .reserves import Reserve
from .simulation import After


def ink_fan():
    """Stop at Yan's first request. Both rulings belong to the seal keeper."""
    c, noon = Chronicle(), 720
    c.add_world("sky", reading=noon)
    c.atlas.add_place("court", Place("sky", "Ash Court", landmarks=(
        "A brass bell inside a hoop of paper moths", "A pendulum blade", "A wall of unfired tiles")))
    for key, name in (("keeper", "Seal keeper"), ("yan", "Yan")):
        c.people.add_person(key, Person(name), Body("Human", senses=("sight", "hearing", "touch")),
                            place="court")
    for key, name in (("kiln", "Cinnabar Kiln"), ("novices", "First Apron Hall")):
        c.people.add_community(key, Community(name, places=("court",)), reason="The festival roll")

    c.progression.establish("yan", 2, basis="Six years tempering fan ribs in the kiln draught.")
    c.reserves.set("yan", "qi", Reserve(5, 5, 3), reason="The morning's five measured breaths.")
    c.training.begin("moth", "yan", "Gather the kiln draught between two iron ribs",
                     target=3, steps=("part the ash",))
    c.training.begin("guard", "yan", "Stop a cut on the flat of a closed fan", steps=("brake",))
    c.training.begin("thumb", "yan", "Change hands behind the silk", steps=("release",))
    c.cultivation.prepare("bell", "yan", "court", "moth", "thread the paper hoop",
        "a scorched channel in the thumb", pool="qi", cost=3, findings=(
            Finding("the ash cut", "success", Demonstration(
                "Yan gathers a strand of qi and rings the bell through the hoop. No moth stirs. "
                "With the fan closed, she gathers the strand again.",
                "The kiln bell trial", "independent", "She can gather qi with either hand empty."),
                "Yan enters Qi Gathering.", functions=("gather a thread",)),))

    # The fragment in the hinge can be read once. A public drill uses the blades alone.
    c.legacies.preserve("hinge", Legacy(
        "The Ink Fan", "Master Luo", "The hidden change of grip", "Teach a small hand",
        "Her daughter Yan", "Warm the pivot with a thumb", "The ink vanishes on cooling",
        ("grip",)), place="court", uses=1)
    c.households.divide("kiln", {"legacy/hinge": "yan"}, evidence="Master Luo's inventory")
    c.legacies.access("hinge", "yan", "grip", granted=True, reason="Her mother's private bequest")

    def task(action, aim):
        return Ambition("yan", "court", aim, (action,), target=1)

    def follow(key, cause, delay, action, aim):
        c.simulation.follow(key, cause, task(action, aim), delay=delay, reason=aim)

    def question(topic, words):
        return Invite("keeper", topic, words, "Yan")

    def close(key, cause, verse):
        # Yan remembers all four lines. Only the one she actually recites reaches the keeper.
        topic = f"verse/{key}"
        c.tell("yan", topic, "Master Luo", verse)
        follow(key, After(cause), 1, Relay("keeper", topic, "Yan"),
               "Give the seal keeper one line of Mother's kiln song.")

    first = question("fan",
        "Seal keeper, may I take Mother's iron fan into the ring for the ash cut? "
        "If the ring stays shut to me, I'll use my one private reading of the ink in its hinge.")
    c.background.plan("fan", task(first, "Enter the festival under Mother's name."),
                      first=noon + 1, reason="The first drum opens the ash ring.")

    follow("cut", After("fan", result="accepted"), 4,
           Rehearse("moth", "the ash cut", 4, "part the ash", pool="qi", cost=2),
           "Open a clean furrow in the ash without touching the ground.")
    follow("trial", After("cut"), 1, question("trial",
        "The cut held. Two breaths gone, three left. May I spend all three on the Qi Gathering "
        "trial? One slip at the bell could burn my thumb channel. I can finish with a closed "
        "guard instead."), "Ask for the bell before the last drum.")
    follow("ring", After("trial", result="accepted"), 1, Cross("bell"),
           "Send one thread through the moths and gather it again barehanded.")
    close("chime", "ring", "The bell has found a voice. Count the moths, child. Every wing is still.")
    follow("brake", After("trial", result="declined"), 3,
           Rehearse("guard", "the closed guard", 3, "brake", pool="qi", cost=1),
           "Brake the returning blade on the flat of the fan.")
    close("hush", "brake", "Leave the bell asleep. A blade that stops a hair from silk is sharp enough.")

    mark = "Two black thumbprints meet on opposite sides of the pivot."
    gloss = "Let the left thumb go before the right closes. The fan turns on its own weight."
    follow("warm", After("fan", result="declined"), 3,
           Study("hinge", "grip", "sight", mark, 3), "Warm the pivot until the ink comes up.")
    follow("read", After("warm"), 2, Interpret("hinge", "grip", mark, gloss, 2),
           "Compare the prints with the worn spot on the pin.")
    follow("tile", After("read"), 1, question("tile",
        "Two thumbprints, then the ink was gone. I think Mother let go with one hand before "
        "the other closed. May I cut my reading into a lesson tile for First Apron Hall? "
        "The clay will hold for three rubbings. Otherwise I'll try the change in private."),
        "Ask before putting a personal reading in the novices' hall.")
    follow("inscribe", After("tile", result="accepted"), 4,
           PreservePart("kiln", "hinge", "grip", "lesson", 4, uses=3, branch="novices"),
           "Cut the change of grip into soft clay under Yan's own name.")
    close("clay", "inscribe", "Three sheets to the tile, three hands to the fan. Let the smallest go first.")
    follow("turn", After("tile", result="declined"), 3,
           Rehearse("thumb", "the hidden change", 3, "release", pool="qi", cost=1),
           "Try the change behind the silk screen without making a copy.")
    close("silk", "turn", "The fan has changed hands. Even the shadow on the silk missed it.")

    c.requests.frame("trial",
        "The iron ribs snap shut. A single furrow runs through the ash, so straight that "
        "the brass bell at its far end seems threaded on a string. Yan flexes her thumb.")
    c.requests.frame("tile",
        "Yan comes out from behind the silk screen with a black crescent under her nail. "
        "She sets a tile cutter on the table, handle turned towards herself.")
    c.requests.frame("chime",
        "One clear note sounds inside the hoop. The paper wings hang perfectly still. "
        "Yan puts the fan down. Between her empty hands a fine strand of ash rises again.")
    c.requests.frame("hush",
        "Yan catches the pendulum blade on the flat of the closed fan. A thread of white "
        "silk settles across its edge, still in one piece. The bell makes no sound.")
    c.requests.frame("clay",
        "The cutter rasps through red clay. Yan scores two small arcs beside a drawing of "
        "the hinge, signs her own name and sets the tile on the novices' shelf.")
    c.requests.frame("silk",
        "The screen folds back. Yan steps out with the fan in her other hand and puts the "
        "cutter back in its leather loop. The clay is smooth.")

    c.intervals.begin("festival", "keeper", noon + 15, activity="The Festival of Moths",
                      limits="Only the seal keeper can permit a trial or a new inscription.",
                      interrupt_for="A petition at the seal table")
    stop = c.background.run()
    if stop.reason != "question" or stop.due != ("review/fan/1",):
        raise RuntimeError("Yan has yet to reach the seal table.")
    c.scenes.pause("keeper",
        "The first drum shakes a ring of kiln ash from the rafters. A brass bell hangs inside "
        "a hoop of paper moths. Yan lays a black iron fan across the seal table. A strip of "
        "white mourning silk is still knotted through its pivot.",
        location="Cinnabar Kiln · Ash Court", company=(("yan", "Yan"),), last="fan",
        awaiting="What do you say to Yan?")
    return c
