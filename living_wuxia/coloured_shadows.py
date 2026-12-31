"""XV.10 and 15. Three kinds of colour and no patron waiting for a picture."""

from .chronicle import Chronicle
from .geography import Place, Route, label
from .identity import Body, Person


DAY = 1440


def coloured_shadows() -> Chronicle:
    c = Chronicle()
    c.add_world("hills")
    for key, name in (("red", "The cliff of pale stone"), ("blue", "The drying wall"),
                      ("palm", "The spring beneath an overturned bowl")):
        c.atlas.add_place(key, Place("hills", name))
    for start, end, time in (("red", "blue", 150), ("blue", "palm", 220)):
        for a, b in ((start, end), (end, start)):
            c.atlas.add_route(a + "-" + b, Route(a, b, duration=time))
    c.people.add_person("painter", Person("Tao", occupations=("Painter of family screens",)),
                        Body("Human", senses=("sight", "hearing")), place="red")
    c.people.add_person("host", Person("Little Bowl"), Body("River spirit", senses=("hearing",)),
                        place="palm")
    c.establish("secret", "Little Bowl catches the breath between verses in a fold of the palm."
                " The colour lasts until the teller closes the story or opens that hand.")
    c.gatherings.record("shade", "painter", "red", purpose="Find out what colour a shadow can be.",
                        activity="Lay a white cuff beneath the cliff.",
                        result="Red on the cuff and red under my nails.")
    c.people.perceive("painter", "sight", "cliff", "The first wash of dawn",
                      "A red shadow runs up your sleeve. The stone above you is almost white.")
    c.tell("painter", "season", "The woman at the tea stand",
           "If you want that colour to stay put, ask to see the blue wall in the next valley.")
    return c


def wall(c):
    """Travel to the wall and stay long enough to lift the hand again."""
    trip = c.atlas.plan("red", "blue", actor="painter", allowed_routes=("red-blue",))
    if not trip or c.atlas.position("painter") != "red":
        raise ValueError("the east path needs to be open")
    c.atlas.travel("painter", trip.legs[0])
    c.advance(c.reference_duration("hills", 3))
    return c.gatherings.record("shade", "painter", "blue", purpose="Make the colour stay.",
                               activity="Hold a hand between the sun and the mineral wash.",
                               result="Five blue fingers stay on the wall when the hand lifts.")


def sit(c, story):
    """After an agreed visit. The host can decline, and nothing compels a lesson."""
    story = label(story)
    c.gatherings._here("palm", "host", "painter")
    c.social.record("host", "painter", "company", "Come back in autumn.",
                    reason="Tao put down the brush to hear the ending.")
    return c.gatherings.record("shade", "painter", "palm", purpose="Watch the colour leave.",
                               activity=story, result="A green shadow uncurls from the palm.",
                               fulfilled=True)
