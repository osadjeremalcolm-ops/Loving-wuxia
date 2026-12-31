"""X.7. Two sources for the same supper. The scribe's judgement belongs to the player."""

from .chronicle import Chronicle
from .geography import Place, label
from .identity import Body, Person
from .ordeals import Hazard, Ordeal, OrdealStep
from .souls import Safeguard, Support

SUPPER = 18 * 60


def sixth_place(*, visitor: bool = False) -> Chronicle:
    """Choose the source privately. A genuine visitor may still be mistaken about Yan."""
    if type(visitor) is not bool:
        raise TypeError("choose whether an independent visitor is present")
    c = Chronicle()
    c.add_world("ferry", reading=SUPPER)
    c.atlas.add_place("hall", Place("ferry", "Ferry School supper room",
                                    landmarks=("A floury board across two boat trestles",)))
    c.people.add_person("scribe", Person(
        "Ji", occupations=("Recorder of the ferry watch",),
        development="Ji learned to remember a page by assigning each line a smell.",
    ), Body("Human", senses=("sight", "hearing", "smell", "touch")), place="hall")
    c.people.add_person("cook", Person(
        "Aunt Pan", occupations=("Keeper of the school kitchen",),
        development="She counts each bowl before washing it. Clay is dear on this bank.",
    ), Body("Human", senses=("sight", "touch", "hearing")), place="hall")
    c.people.add_person("teacher", Person("Master Dun", occupations=("Ferryman",)),
                        Body("Human", senses=("hearing",)), place="hall")
    c.tell("teacher", "seat", "At the old trestles",
           "Yan always left a place for the person still on watch.")
    c.souls.trace("master", "teacher", basis="Dun's last breath under the trestles.")
    if visitor:
        c.souls.provide("spoon", Support("The master's horn spoon",
                                         "It bears a tooth mark from every winter.", place="hall"))
        c.souls.prepare("return", "master", Safeguard(
            "ghost", "spoon", "supper gong", "Take shape in the steam above the spoon.",
            memories=(0,),
        ))
    c.souls.die("master", cause="A wound taken in the crossing", remains="Dun under a sailcloth",
                continuation="The last breath catches in the spoon." if visitor else None)
    if visitor:
        c.souls.intervene("return", trigger="supper gong", result="Steam gathers into hands.",
                          successor="guest", person=Person("The guest at the trestles"),
                          body=Body("A steam ghost", senses=("hearing", "touch"),
                                    traits=("Can lift a bowl while the broth steams.",)))
    cause = ("The bitter orange smoke conceals a visitor able to move a real bowl." if visitor else
             "The bitter orange smoke calls up Ji's scent exercise from the last supper with Yan.")
    c.establish("source", cause)
    c.ordeals.begin("supper", Ordeal(
        "hall", cause, "Dun sets down a sixth bowl and asks for Yan.",
        "Ji sees the figure. The oil beneath the broth threatens everyone at the board.",
        "An unattended pan can spit burning oil over the watch ledger.",
        "Bank the coals or move the pan. The ledger can wait.",
        aid="Pan can count the impressions left by the bowls without hearing Ji's account.",
        origin="A visitor in the steam" if visitor else "A memory recalled by scent",
        duration="The likeness is visible while the hot broth gives off steam and smoke.",
    ), hazards=(Hazard("oil", "hall", "Oil is beginning to smoke in the lower pan.",
                       ("the ferry watch ledger", "the diners"), due=SUPPER + 3),))
    c.tell("scribe", "watch", "The watch ledger under your elbow",
           "Four hands have written ‘traitor’ beside Yan’s name. The space for your hand "
           "is still clean. Yan cut the ferry rope. From here no one saw the far bank.")
    c.tell("scribe", "bowl", "At the sound of the supper gong",
           "Dun lies dead under the sailcloth. At the same instant your master stands in "
           "the steam and sets a sixth bowl beside the five. ‘And what is Yan to eat?’")
    c.tell("scribe", "scent", "A sharp smell off the brazier",
           "The old lesson was to fasten a memory to a scent. A curl of peel blackens "
           "under the broth. Three minutes at most before the oil spits across the ledger.")
    c.tell("scribe", "board", "At the trestles",
           "Flour lies thick over the supper board. Pan is counting out washing tokens "
           "behind the screen, one for each bowl.")
    c.tell("cook", "tokens", "Behind the screen",
           "Five tokens laid out before the gong. Only two clean bowls left on the shelf.")
    return c


def _present(c, who, *senses):
    c.people._check_travel(who)
    if (c.atlas.position(who) != "hall" or not c.people.mind(who).can_sense(who)
            or not set(senses).issubset(c.people.body(who).senses)):
        raise ValueError("check the witness and their senses in the supper room")


def _at_table(c, minutes):
    history = c.ordeals.history("supper")
    current = history[-1]
    if (tuple(h.step for h in history) not in (("onset",), ("onset", "count"))
            or current.outcome != "open" or current.hazards != history[0].hazards
            or (current.step == "count" and current.body != "cook")
            or c.reading("ferry") + minutes >= SUPPER + 3):
        raise ValueError("resolve the changed supper at the table")
    _present(c, "scribe", "sight")
    guest = c.souls.get("master")
    if guest.person == "guest":
        if guest.state != "embodied":
            raise ValueError("the guest has changed")
        _present(c, "guest")
        return True
    return False


def compare_places(c: Chronicle) -> OrdealStep:
    """Ask Pan to count without telling her how many places Ji sees."""
    visitor = _at_table(c, 1)
    if c.ordeals.get("supper").step != "onset":
        raise ValueError("the independent count has already been made")
    _present(c, "cook", "touch", "hearing")
    _present(c, "scribe", "hearing")
    c.advance(c.reference_duration("ferry", 1))
    evidence = ("I traced six rings in the flour. The last bowl slides when I touch it."
                if visitor else "I traced five rings in the flour. The far end is quite smooth.")
    c.people.perceive("cook", "touch", "count", "Fingertips on the board", evidence)
    c.people.perceive("scribe", "hearing", "count", "Aunt Pan", evidence)
    return c.ordeals.turn("supper", "count", change="Pan gives her count.", basis=evidence,
                          body="cook", effects=("The oil is still smoking.",))


def bank_fire(c: Chronicle, *, words: str = "") -> OrdealStep:
    """Cover the coals and let the steam clear. Nothing requires speech or a verdict."""
    visitor = _at_table(c, 1)
    _present(c, "scribe", "touch")
    if words != "":
        words = label(words)
        _present(c, "cook", "hearing")
        if visitor:
            _present(c, "guest", "hearing")
        c.people.perceive("cook", "hearing", "reply", "Ji at the trestles", words)
        if visitor:
            c.people.perceive("guest", "hearing", "reply", "Ji at the trestles", words)
    c.advance(c.reference_duration("ferry", 1))
    last = ("The figure thins to a thread above the horn spoon. A sixth bowl remains."
            if visitor else "The last curl of smoke unravels. Five bowls stand on the board.")
    c.people.perceive("scribe", "sight", "table", "As the steam clears", last)
    return c.ordeals.turn(
        "supper", "ashes", change="Ji covers the coals.", body="scribe",
        basis="The oil stops smoking before it can catch.", clear=("oil",), outcome="ended",
        effects=(last, "The watch ledger survives. Yan's actions on the far bank remain unknown."),
    )
