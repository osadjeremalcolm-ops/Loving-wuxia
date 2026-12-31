"""XVII.8. A courier, eight measured steps and a coat full of escaping wind."""

from fractions import Fraction

from .channels import Channel, Current
from .chronicle import Chronicle
from .endurance import Injury, Pace
from .geography import Place
from .identity import Body, Person
from .reserves import Reserve


def wind_steps():
    c = Chronicle()
    c.add_world("pass", reading=479)
    c.atlas.add_place("roof", Place("pass", "Sunblind Pass · The first roof"))
    c.people.add_person("courier", Person("Shan"), Body(
        "Kite kin", senses=("sight", "hearing", "air"), traits=("Shoulder vents",)),
        place="roof")
    c.people.add_person("tailor", Person("Aunt Feng"), Body(
        "Human", senses=("sight", "hearing")), place="roof")
    c.reserves.set("courier", "wind", Reserve(8, 8, 2, centre="Kite heart"),
                   reason="Eight ordinary glides from rest. Two measures in one breath.")
    c.channels.set("courier", "sole", Channel(
        "Kite heart", "Heel", 2, "Release along the sole.", opening="independent"),
        reason="Tested on a moving roof.")
    for cost, name in ((1, "First glide"), (1, "Second glide"), (2, "Double turn")):
        c.channels.use("courier", (Current(("sole",), cost),), costs={"wind": cost}, reason=name)
        c.advance(Fraction(1, 3))
    c.endurance.injure("courier", "vent", Injury(
        "Left shoulder vent", "A long whistle even in still air.",
        "A crossed gust tore the silver lining during the turn.",
        "The left vent cannot hold an overhead bank. Straight glides still work.",
        "Banking on it could peel the lining off.", "Aunt Feng has pinned the silk flat.",
        "Try a grounded fill after the seam has been rewoven.", blocked=("left bank",)),
        evidence="The lining and the crosswind are caught on the same pin.")
    c.people.perceive("courier", "air", "shoulder", "Your left shoulder",
                      "Air leaks through the fold when you lift it.")
    c.intervals.begin("shelter", "courier", 490, activity="Shield the loose mail.",
                      limits="Keep it still while Aunt Feng ties the bundle.",
                      interrupt_for="A second gust or trouble with the vent.")
    c.endurance.step("current", Pace("courier", "wind", 10, draw=1, uses=("shield",)),
                     reason="A light current over the papers for ten minutes.")
    c.intervals.end("The string is fast.")
    c.intervals.begin("rest", "courier", 530, activity="Sit under the awning.",
                      limits="Forty quiet minutes.", interrupt_for="A call for the mail.")
    c.endurance.step("seated", Pace("courier", "wind", 20, restore=1),
                     reason="The seated method in the lee of the great sail.")
    c.intervals.end("Time to check the vent.")
    c.tell("courier", "wind", "The kite heart", "Five measures left. Two in a breath.")
    c.scenes.say("offer", "tailor", "seam",
                 "I can sew it shut till you get home. How many left turns on your way?",
                 source="Aunt Feng", to=("courier",))
    c.scenes.pause("courier", "The bundle lies safe between your feet. The pin whistles "
                   "when you shrug. You have five wind steps in reserve.",
                   location="Sunblind Pass · The first roof", company=(("tailor", "Aunt Feng"),),
                   last="seam")
    return c
