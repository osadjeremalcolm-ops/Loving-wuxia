"""XII.7. The oldest map of the harbour survives on the back of a funeral banner."""

from .chronicle import Chronicle
from .commissions import Commission
from .geography import Place
from .identity import Body, Person
from .institutions import Institution
from .professions import CraftLesson


def missing_reef() -> Chronicle:
    c = Chronicle()
    c.add_world("tide")
    c.atlas.add_place("stairs", Place("tide", "Steps to the Tide Master's home"))
    for who, name, job in (("pilot", "Luo", "Harbour pilot"), ("porter", "Kuo", "Merchant"),
                           ("dyer", "Xue", "Banner dyer"), ("chief", "Foam", "Pilot captain")):
        senses = ("touch", "hearing") if who == "chief" else ("sight", "touch", "hearing")
        c.people.add_person(who, Person(name, occupations=(job,)), Body("Human", senses=senses),
                            place="stairs")
    c.institutions.found("oars", Institution(
        "Seven Oars", "Pilot house", "stairs", "Mark a channel for the first winter convoy.",
        "Convoy fees", "The harbour wards", "Tap the depth on the rail.",
    ), founder="chief", powers=("appoint", "assign"), reason="The pilots share one skiff.")
    c.institutions.grant("oars", "pilot", "sounder", by="chief", duties=("survey",),
                         reason="Luo takes the lead line.")
    c.commissions.assign("channel", "oars", ("pilot",), Commission(
        "porter", "stairs", "Find a passage for the grain boats.", "The rowers",
        "A skiff and line", "Warn the convoy before declaring the channel.",
        "The boats draw eight feet.", "Compare the tide and a fresh sounding.",
    ), by="chief", duty="survey", reason="No convoy has entered since the quake.")
    c.letters.write("knots", "chief", "depth", "Ten feet below the stone mouth at low water.",
                    source="Foam's old tide diary, knotted hemp")
    c.letters.deliver("knots", ("pilot",))
    c.letters.write("staff", "porter", "depth", "Seven feet below the mouth at dawn today.",
                    source="Kuo's painted sounding pole")
    c.letters.deliver("staff", ("pilot",))
    c.establish("quake", "The quake lifted the harbour floor and both stone lips by three feet.")
    c.tell("pilot", "channel", "Captain Foam",
           "Eight feet of boat below the water. I want a fresh sounding before we bring them in.")
    c.tell("pilot", "map", "Kuo",
           "The funeral banner shows two mouths. Which one did your captain mean?")
    c.professions.record("dye", "dyer", CraftLesson(
        "date banners", "independent", "Inspect the red streamers.",
        "A black edge under the hems", "The strait was still a royal burial ground.",
        "Whether the painter ever saw the second mouth",
    ), witnesses=("porter",))
    return c


def compare_depths(c: Chronicle):
    """Examine the two records. Further soundings and advice remain possible."""
    rows = c.known("pilot", "depth")
    if (not all(c.letters.edition(key).source in {a.source for a in rows}
                for key in ("knots", "staff"))
            or c.atlas.position("pilot") != "stairs" or c.atlas.position("chief") != "stairs"):
        raise ValueError("compare both accounts on the steps with Foam")
    item = c.professions.record("tides", "pilot", CraftLesson(
        "compare soundings", "independent", "Check the two readings before fixing a route.",
        "One measurement at dawn, one at low water",
        "Neither the hour nor the reference stone can yet be matched.",
        "The present low-water depth at either mouth",
        source="Foam's knots and Kuo's sounding pole",
    ), assignment="channel", witnesses=("chief",))
    c.commissions.record("channel", "stairs", item.lesson.result, witnesses=("pilot", "chief"))
    c.tell("pilot", "survey", "Your comparison", item.lesson.result)
    return item
