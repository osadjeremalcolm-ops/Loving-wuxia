"""XV.9. Victory on the mat and a second invitation are separate results."""

from .bouts import Terms
from .chronicle import Chronicle
from .geography import Place
from .identity import Body, Person


SCHOOLS = (
    ("jar", "Nine Jars", "Carry tea down a moving staircase.", "How to let a full cup fall."),
    ("mantis", "North Mantis", "Pin a leaf by its shadow.", "Loosen a grasp with two fingers."),
    ("rain", "High Rain", "Catch a bell without ringing it.", "A first safe landing in loose dust."),
)


def three_courts() -> Chronicle:
    c = Chronicle()
    c.add_world("square")
    c.atlas.add_place("mats", Place("square", "Three courtyards sharing a single mulberry"))
    for key, name in (("pupil", "Pip"), ("father", "Old Lan"), ("judge", "Young Lei"),
                      *((key, name) for key, name, _, _ in SCHOOLS),
                      ("first", "Ash"), ("second", "Salt"), ("third", "Grain")):
        c.people.add_person(key, Person(name), Body("Human", senses=("sight", "touch")), place="mats")
    g = c.gatherings
    g.announce("lesson", "mats", "Which teacher should the town invite back?", opens=180, closes=240)
    for (key, _, display, lesson), guest in zip(SCHOOLS, ("first", "second", "third")):
        g.record("display-" + key, key, "mats", purpose="Open the school to visitors.",
                 activity=display, result="The front bench rises to see.", fulfilled=True)
        g.perform("lesson", key, lesson)
        terms = Terms("mats", "Open match", "Take the strip of silk from the belt",
                      "Open hands below the shoulders. Rest between attempts.",
                      "No strikes, weapons, qi or other aids. Stop on withdrawal.",
                      "A fall onto the mat.", "A painted fan", "judge")
        c.bouts.challenge(key, key, guest, terms)
    c.establish("future", "High Rain's teacher will retire after this gathering unless invited back.")
    c.tell("pupil", "class", "Old Lan",
           "Show me those dusty hands. Did you try the landing or just fall out of that tree?")
    c.tell("pupil", "vote", "Young Lei",
           "One pebble for the lesson you want again. The matches are for fans.")
    return c


def fan(c, school, winner):
    """One example of an agreed, uninterrupted match, following a decision by both parties."""
    bout = c.bouts.get(school)
    if bout.status != "offered" or winner not in bout.parties[:2] or c.social.answers(bout.proposal):
        raise ValueError("play an altered challenge directly through bouts")
    c.gatherings._here("mats", *bout.parties, bout.terms.judge)
    for person in bout.parties:
        c.bouts.answer(school, person, "accept")
    c.bouts.start(school, position="One arm's length apart beneath the mulberry.")
    return c.bouts.exchange(school, "win", "The judge sees the strip in an open hand.",
                            actor=winner)
