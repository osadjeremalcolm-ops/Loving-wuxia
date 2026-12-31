"""XV.9. The guest who recognises a workshop may bring next week's sound."""

from .chronicle import Chronicle
from .geography import Place, label
from .identity import Body, Person
from .routines import Routine


WEEK = 7 * 1440


def listening_hall() -> Chronicle:
    c = Chronicle()
    c.add_world("city")
    c.atlas.add_place("hall", Place("city", "Hall of Blue Silk"))
    for key, name in (("listener", "Gan"), ("host", "White Plum"), ("weaver", "Tu")):
        c.people.add_person(key, Person(name), Body("Human", senses=("hearing",)), place="hall")
    c.calendar.add("song", Routine("city", "A workshop behind a screen", 0, 60,
                                   period=WEEK, place="hall", welcome=True))
    c.gatherings.record("blue", "listener", "hall", purpose="Hear a whole room in one song.",
                        activity="Sit by the screen.", result="The first note rattles the tea.")
    c.establish("workshop", "Tu plays a cracked shuttle alongside a sound one. Two different woods.")
    c.people.perceive("listener", "hearing", "sound", "Behind the silk",
                      "A double knock. The second sound returns half a breath too early.")
    c.tell("listener", "guess", "White Plum",
           "Where did you last hear that? Get it right and you can bring a sound next week.")
    return c


def guess(c, answer, *, recognised, judgement):
    """Resolve recognition in the fiction. Several descriptions could be accurate."""
    answer, judgement = label(answer), label(judgement)
    g = c.gatherings
    g._here("hall", "host", "listener")
    if (type(recognised) is not bool or len(g.history("blue")) != 1 or
            c.reading("city") >= WEEK or not c.calendar.active("song", place="hall")):
        raise ValueError("the first performance has one open invitation")
    if recognised:
        c.social.propose("next", "host", ("listener",), "Bring a sound to next week's gathering.")
    return g.record("blue", "listener", "hall", purpose="Place the sound.",
                    activity=answer, result=judgement, fulfilled=recognised)


def bring(c, sound):
    now = c.reading("city")
    c.gatherings._here("hall", "host", "listener")
    if (len(c.gatherings.history("blue")) != 2 or not c.gatherings.history("blue")[-1].fulfilled
            or not WEEK <= now < 2 * WEEK or not c.calendar.active("song", place="hall")
            or not c.social.agreed("next")):
        raise ValueError("check the invitation, the answer and the gathering time")
    return c.gatherings.record("blue", "listener", "hall", purpose="Offer the room one sound.",
                               activity=sound, result="The room falls silent.", fulfilled=True)
