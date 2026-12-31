"""XVI.5 and 16. Familiar speech has a different audience at either end of a queue."""

from .chronicle import Chronicle
from .directions import Clause
from .geography import Place
from .identity import Body, Person


def pickle_lots():
    c = Chronicle()
    c.add_world("lane", reading=721)
    c.atlas.add_place("line", Place("lane", "Queue outside the pot kitchen"))
    for who, name in (("guest", "Yao"), ("aunt", "Aunt Pan"), ("judge", "Magistrate Yu")):
        c.people.add_person(who, Person(name), Body("Human", senses=("hearing", "sight")),
                            place="line")
    c.directions.permit("guest", allows=("gist", "gesture"),
                        limits="Usual turns of phrase and small gestures. Stop for any commitment.")
    c.social.record("guest", "aunt", "manner", "Trade jokes over the pickle jar.",
                    reason="Aunt once promised a mountain for finishing the soup.")
    c.social.record("guest", "judge", "manner", "Ask in the language of a formal petition.",
                    reason="Yu played the judge at every school play.")
    c.establish("hunger", "The magistrate has come for the burnt rice at the bottom.")
    c.scenes.say("line", "aunt", "bowl", "Last bowl of broth. Get in line like everybody else.",
                 source="Aunt Pan", to=("guest",), witnesses=("judge",))
    c.tell("guest", "stairs", "An old habit", "Upstairs the latch clicks twice. Someone's hungry.")
    return c


def tease(c):
    """The player supplies the intention. The audience receives only the spoken part."""
    c.directions.plan("tease", "guest", (
        Clause("gist", "Tease Auntie about queuing and ask to take a bowl upstairs.", "aunt"),),
        limits="A request for a bowl. Wait for her answer.",
        intention="Make her laugh without saying who is upstairs.")


def voice(c):
    """An example after reviewing the established relationship and permission."""
    c.directions.ready("tease")
    context = c.scenes.ground("guest", "bowl", listener="aunt")
    if ("manner", "Trade jokes over the pickle jar.") not in context.toward:
        raise ValueError("choose words for the current company")
    return c.directions.speak("tease", "pickles", "bowl", source="Yao",
                              wording="Auntie, do we draw lots for the pickles too? "
                                      "Can I take one up?")
