"""A painted diagram and a night on a working punt, as in VI.11–12."""

from .channels import Channel, Current
from .chronicle import Chronicle
from .examples import reed_sky
from .geography import Place, Route
from .identity import Body, Community, Person
from .martial import Art
from .reserves import Reserve

ROADS = ("root", "crook", "sweep", "door", "eel", "bend")
PUNT = ("firm footing", "pole")
DRIVE = Current(ROADS[:3], 2, "drive", art="punt")


def oar_house() -> Chronicle:
    """First night shift, before the keeper decides what to do about the log."""
    c = reed_sky()
    c.advance(20 * 60)
    c.atlas.add_place("shed", Place("sky", "Painted Oar House", parent="willowwake",
                      landmarks=("An oar with bright seams down the length of the blade",)))
    c.atlas.add_place("punt", Place("sky", "Night punt", parent="willowwake",
                      landmarks=("A white bowl at the stern", "A loop of dry reeds")))
    for key, start, end in (("board", "shed", "punt"), ("land", "punt", "shed")):
        c.atlas.add_route(key, Route(start, end, duration=2))
    p = c.people
    p.add_community("house", Community(
        "Painted Oar House", places=("shed", "punt"),
        recognition="Carry the six roads under load and show a clean return for the badge.",
        sustenance="The night fishery hires each crew for a share of the catch.",
    ), reason="Night crews keep their own teaching diagram")
    form = Body("Human", traits=("grip",), senses=("hearing", "touch", "sight"))
    for key, name, work, habit, place in (
        ("keeper", "Tan Su", "Punt keeper", "Hears a fish knock through the pole", "punt"),
        ("aunt", "Tan Bo", "Net mender", "Loosens the oarlock when bark floats by", "punt"),
        ("teacher", "Master He", "Ferryman", "Can guide the Little Door by touch", "shed"),
    ):
        p.add_person(key, Person(name, communities=("house",), occupations=(work,),
                                 familiar_skills=(habit,)), form, place=place)
    c.establish("old-lock", "Tan Bo has used a hinged oarlock here for forty years.")
    c.martial.teach("punt", Art(
        "Still Bow Stroke", "Steer past sleepers", "Carry the turn through the waist",
        "Set the foot before sweeping", "Keep a floating wick alight", "A silent long arc",
        "The blade cannot turn through a snag", traits=("grip",), requires=PUNT,
    ), origin="Night crews bringing the morning catch home")
    c.martial.demonstrate("keeper", "punt", "Steered between the nets in a crosswind.",
                          level="Skilled", witnesses=("aunt",))
    diagram = {
        "root": Channel("field", "foot", 4, "Steady the punt", "independent",
                        requires=("firm footing",)),
        "crook": Channel("foot", "waist", 3, "Receive the pressure", "independent"),
        "sweep": Channel("waist", "hand", 3, "Drive the blade", "independent",
                         rhythm="A long arc", conflicts=(("drive", "listen"),)),
        "door": Channel("hand", "grip", 1, "Hear the grain", "assisted",
                        requires=("responsive wood",)),
        "eel": Channel("grip", "ribs", 1, "Take feedback around the ribs", "independent"),
        "bend": Channel("ribs", "field", 1, "Return without disturbing the first ripple"),
        "cuff": Channel("ribs", "wet reeds", 1, "Disperse a small shock", "external",
                        supply="reeds"),
    }
    for key, road in diagram.items():
        c.channels.set("keeper", key, road, reason="Last trial on the night punt")
    for name, pool in (
        ("qi", Reserve(8, 10, 3, "Gathering field")),
        ("stamina", Reserve(6, 8, 4, "Working shoulder")),
        ("reeds", Reserve(1, 1, 1, "One dry cuff")),
    ):
        c.reserves.set("keeper", name, pool, reason="At the start of the watch")
    c.tell("keeper", "shift", "Last night's trial",
           "You can plant, turn, sweep and feel a knock. The dry cuff takes one light return.")
    c.tell("keeper", "shift", "Tan Bo",
           "“Bark on the water.” She drops her net. A log is drifting into the planted pole.")
    return c


def night_shift(c: Chronicle, shock=1, *, commit=False):
    """Compare anticipated loads or commit one GM-resolved shift with a reed cuff."""
    currents = (DRIVE, Current(("eel", "cuff"), shock, "feedback"))
    costs = {"qi": 2, "stamina": 1}
    if commit:
        return c.channels.use("keeper", currents, conditions=PUNT, costs=costs,
                              reason="Steered the punt and dispersed feedback in the cuff")
    return c.channels.preview("keeper", currents, conditions=PUNT, costs=costs)
