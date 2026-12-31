"""XI.12–13. An adopted reader, a bloodline key and an offer at the summer reunion."""

from .chronicle import Chronicle
from .geography import Place
from .gifts import Gift
from .identity import Body, Community, Person
from .institutions import Institution


def summer_silk() -> Chronicle:
    c = Chronicle()
    c.add_world("dyers")
    c.atlas.add_place("loft", Place("dyers", "The old loom loft"))
    c.atlas.add_place("dock", Place("dyers", "Mapmakers' Landing"))
    p, h = c.people, c.households
    p.add_community("mu", Community(
        "The Mu of Long Shuttle Lane", places=("loft",),
        recognition="Anyone entered in the summer book may read the names at the reunion.",
        customs=("Fold a square of silk around a spoonful of ice before the first dance.",),
    ), reason="A reel under every household altar.")
    p.add_community("chart", Community("The Deng boat families", places=("dock",)),
                    reason="Two boats tied to the same post.")
    for key, name, work, wish in (
        ("mother", "Mu Lan", "Retired dyer", "Teach her brother's children the ice dance."),
        ("reader", "Mu Wei", "Reader of the old court tongue", "Finish the tide atlas."),
        ("cousin", "Mu Gu", "Keeper of the loom", "Keep the apprentices through winter."),
        ("pilot", "Deng Shan", "Survey captain", "Chart a safe route through the salt reed."),
    ):
        p.add_person(key, Person(name, occupations=(work,), development=wish,
                                 communities=("chart" if key == "pilot" else "mu",),
                                 languages=("River speech", "Ivory court") if key == "reader"
                                 else ("River speech",)),
                     Body("Human", senses=("hearing", "sight", "touch")), place="loft")
    h.recognise("mu", "reader", "mother", "adopted daughter",
                evidence="Lan and Wei sewed their names onto the same leaf of the summer book.")
    h.recognise("chart", "reader", "mother", "adopted daughter", accepted=False,
                evidence="The boat auditor wants the missing half of the adoption seal.")
    h.divide("mu", {"looms": "mother", "names": "reader", "dowry": "reader"},
             evidence="Lan sets aside four bolts for Wei. Only Wei may spend them.")
    c.institutions.found("school", Institution(
        "The Summer Loom", "Workshop school", "loft", "Train net weavers.",
        "Boat families buy winter nets.", "Nine apprentices.", "Dance with ice in both hands.",
        community="mu",
    ), founder="cousin", powers=("teach", "appoint"), reason="Lan lends Gu her smallest loom.")
    c.gifts.grant("thumb", "cousin", Gift(
        "Shuttle whorl", "Bloodline", "The elder Mu branch", "Left thumb",
        "Feel the grain in a thread.", "Wake the recording in the shuttle.",
        "One court phrase for each turn of the wheel.", "Find the lost final turn.",
        expressions=("wake the shuttle",),
    ), reason="Gu's whorl aligned with the old lacquer.")
    c.establish("spindle", "The old court word for a loom lent to a daughter also means shelter.")
    home = dict(residence="The survey boat, returning each summer.",
                succession="Seek registration on both banks. Each household decides separately.")
    c.social.propose("boat", "pilot", ("reader", "pilot"),
                     "Marry this summer. Live aboard my survey boat. Register any children "
                     "on both banks. Keep your four bolts and the right to read the names.",
                     consequences=h.marriage_terms("reader", "pilot", **home))
    h.negotiate("boat", "reader", "pilot", **home)
    c.social.answer("boat", "pilot", "accept")
    c.social.record("reader", "pilot", "work", "An excellent survey partner.",
                    reason="Shan marked the depth at every turn of the shoal.")
    c.tell("reader", "boat", "Shan folds the tide chart",
           "Come aboard as my spouse this summer. Both banks for the children, if they'll "
           "have us. Your silk stays yours. I'll bring you back to read the names.")
    c.tell("reader", "loft", "Your cousin, ice running down his elbows",
           "Mother says your silk will feed nine apprentices through winter. Did you offer it?")
    c.tell("reader", "reel", "The summer book",
           "One page is sewn shut. Gu holds the blood key. You alone can read the court tongue.")
    return c


def hear_shuttle(c: Chronicle):
    """Gu agrees to wake one recorded phrase. It can be heard without being understood."""
    p = c.people
    if (any(c.atlas.position(who) != "loft" for who in ("reader", "cousin"))
            or not p._active("cousin").mind.can_direct("cousin")
            or "wake the shuttle" not in c.gifts.expressions("cousin")
            or not p._active("reader").mind.can_sense("reader")
            or "hearing" not in p.body("reader").senses):
        raise ValueError("the whorl and a listener must reach the working loom")
    for who in ("cousin", "reader"):
        if "hearing" in p.body(who).senses and p.mind(who).can_sense(who):
            text = ("Daughters may ask for shelter even after crossing the water."
                    if "Ivory court" in p.person(who).languages
                    else "Four long syllables. The last one repeats.")
            p.perceive(who, "hearing", "shuttle", "The old shuttle", text)


def wedding(c: Chronicle):
    """One possible decision. A spouse gains no right to the four bolts by this ceremony."""
    if any(c.atlas.position(who) != "loft" or not c.people.mind(who).can_direct(who)
           for who in ("reader", "pilot")):
        raise ValueError("both partners must be here to make the vows")
    return c.households.marry("boat", evidence="Wei and Shan tie their chart cords at the loom.")
