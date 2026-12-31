"""XV.6. A single sensory impression survives in a dancer's old sleeve."""

from .chronicle import Chronicle
from .geography import Place
from .identity import Body, Person
from .legacies import Legacy
from .martial import Art


def borrowed_elbow() -> Chronicle:
    c = Chronicle()
    c.add_world("theatre")
    c.atlas.add_place("wing", Place("theatre", "The wing above the rain curtain"))
    c.people.add_person("guest", Person("Hua"), Body("Human", senses=("touch", "hearing")),
                        place="wing")
    c.people.add_person("dancer", Person("Lan the Elder"),
                        Body("Sevenfold wing", senses=("hearing",), traits=("seven hinges",)),
                        place="wing")
    c.social.propose("gift", "dancer", ("guest", "dancer"),
                     "Receive my last memory of crossing the rain curtain.",
                     consequences="The cloth will empty. Your old arm may feel strange forever.")
    c.social.answer("gift", "dancer", "accept")
    c.legacies.preserve("rain", Legacy(
        "The rain curtain", "Lan", "Danced above the open theatre for forty years",
        "Preserve a farewell.", "Someone who comes to listen",
        "An informed exchange of assent", "The sleeve can be emptied once.", ("lift",)),
        place="wing", agreement="gift", uses=1)
    c.legacies.access("rain", "guest", "lift", by="dancer", granted=True,
                      reason="Hua waited until after the last curtain call.")
    c.martial.teach("wing", Art(
        "Lift by seven", "Glide across the rain", "Ride air on the seventh fold",
        "Rotate one hinge after another", "Trace a wet eave", "No splash below",
        "Collapses without all seven hinges", traits=("seven hinges",), senses=("touch",)),
        origin="Lan's rehearsal with the old crane troupe.")
    c.establish("wing", "Lan wears the memory of a crane. The seventh fold belongs to a wing.")
    c.tell("guest", "offer", "Lan", "The seventh joint is the one that wants to laugh.")
    p = c.social.proposal("gift")
    c.tell("guest", "offer", "Lan", p.terms + " " + p.consequences)
    return c


def receive(c):
    """Try the offered memory with the answers still in force at this instant."""
    return c.legacies.study("rain", "guest", "lift", sense="touch",
                            observation="For one beat the wrist lies six bends from the shoulder.",
                            meaning="Let the last hinge lift first and the rest follow.")
