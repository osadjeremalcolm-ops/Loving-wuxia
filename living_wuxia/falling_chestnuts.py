"""XI.1 and XI.11–14. Who owns the three steps that turn a horse?"""

from dataclasses import replace

from .chronicle import Chronicle
from .geography import Place
from .harvest import Crop
from .identity import Body, Person
from .institutions import Institution
from .martial import Art
from .routines import Routine


def falling_chestnuts() -> Chronicle:
    c = Chronicle()
    c.add_world("plain", reading=9 * 60)
    c.atlas.add_place("yard", Place("plain", "House of Falling Chestnuts"))
    c.atlas.add_place("stable", Place("plain", "The breeders' yard", parent="yard"))
    for who, name, job in (("head", "Xu", "House head"), ("aunt", "Da", "Keeper of accounts"),
                           ("teacher", "Hai", "Staff instructor"), ("breeder", "Su", "Breeder"),
                           ("pupil", "Yan", "Groom")):
        c.people.add_person(who, Person(name, occupations=(job,)),
                            Body("Human", senses=("sight", "hearing")), place="stable")
    i = c.institutions
    i.found("house", Institution(
        "House of Falling Chestnuts", "A school belonging to the horse road", "yard",
        "Keep children safe when horses break loose.", "A share of the chestnut crop",
        "Forty households along the old road",
        "Send every breeder a pot of honeyed chestnuts at first frost.",
        teaching="The three steps and a fourth turn with a pole.",
        origins="The founders turned a cavalry column with wooden poles.",
    ), founder="head", reason="Xu opens the new yard.", powers=("appoint", "dismiss", "reform"))
    i.grant("house", "aunt", "keeper", by="head", powers=("judge",),
            reason="Both teaching lines accept Da as reader of old agreements.")
    i.grant("house", "teacher", "instructor", by="head", powers=("teach",),
            reason="Hai can turn a mare away from a crying child.")
    i.grant("house", "pupil", "outer", by="head", reason="Yan keeps the stable clean.")
    c.martial.teach("dance", Art(
        "The Three Steps", "Turn a horse's head.", "A light hand and an open path.",
        "Cross, plant, turn.", "Leave room for the hind feet.",
        "Settle a crowded yard.", "The horse needs a way out.",
    ), origin="The breeders taught the dance long before the new yard opened.")
    c.martial.demonstrate("pupil", "dance", "Yan turns Su's mare in the fair ring.",
                          level="Skilled", witnesses=("breeder",))
    c.martial.teach("pole", Art(
        "Falling Chestnuts", "Turn the following file.", "A pole across the stirrups.",
        "Add a fourth turn to the dance.", "Leave the first rider a path.",
        "Break up a charge.", "The pole must clear the second saddle.",
    ), origin="The school diagram adds a pole and a fourth turn.", parent="dance")
    c.harvest.reap("nuts", Crop("Honeyed chestnuts", "pot", "stable", "aunt", 4, 5,
                               "The stable families", "Su and Yan", "The school", "The breeders",
                               "Da keeps the winter pots."))
    c.calendar.add("hearing", Routine("plain", "Read the old agreement", 600, 45,
                                      place="stable", participants=("aunt", "teacher", "pupil")))
    c.establish("book", "Three years of horse hire paid in honey. Su taught Yan the dance first.")
    c.social.propose("school", "breeder", ("teacher", "breeder", "pupil"),
                     "Use the stable as a separate school for grooms. Bring only the dance. "
                     "Four pots go with the children and sixteen stay for the old promises.")
    c.social.answer("school", "breeder", "accept")
    c.tell("pupil", "accusation", "Hai",
           "The head says you taught a reserved turn at the fair. Da will hear us at ten.")
    c.tell("pupil", "yard", "Su",
           "I taught you three steps before you met Hai. We could teach those here ourselves.")
    c.tell("pupil", "seal", "In the stable", "A chestnut leaf is pressed into the old pay book.")
    return c


def read_book(c: Chronicle):
    """Bring the material before the hearing closes. The accused learns only what Da reads."""
    if not c.calendar.active("hearing", place="stable"):
        raise ValueError("the old agreement is heard between ten and a quarter to eleven")
    c.institutions.require("house", "aunt", "judge")
    for who, sense in (("aunt", "sight"), ("pupil", "hearing")):
        c.people._check_travel(who)
        if c.atlas.position(who) != "stable" or sense not in c.people.body(who).senses:
            raise ValueError("the public reading needs both people at the stable")
    c.people.perceive("aunt", "sight", "ledger", "The breeders' accounts", c.fact("book"))
    c.people.perceive("pupil", "hearing", "ledger", "Da",
                      "The old dance was taught for hire. Only the pole diagram was reserved.")


def ruling(c: Chronicle, *, uphold: bool):
    """The keeper chooses how Da rules. A finding alone cannot remove someone's skill."""
    if type(uphold) is not bool or not c.calendar.active("hearing", place="stable"):
        raise ValueError("give the ruling during the hearing")
    if c.atlas.position("aunt") != "stable":
        raise ValueError("Da must be present")
    evidence = ("Hai's description of the fair",)
    if c.known("aunt", "ledger"):
        evidence += ("The three years of wages",)
    return c.institutions.decide(
        "fair", "house", by="aunt", power="judge", question="Did the groom teach a reserved turn?",
        procedure="Da hears the parties and reports to the head.", evidence=evidence,
        result="Recommend removal." if uphold else "Clear Yan and correct the notice.",
        reason="The fourth turn was alleged." if uphold else "No witness saw the pole diagram.",
        private="Xu pays for the keeper's grandchildren." if uphold else "",
        implementation="dismiss" if uphold else "reform")


def break_away(c: Chronicle):
    """A negotiated division of people, teaching, stores and ground."""
    i, h = c.institutions, c.harvest
    if (not c.social.agreed("school") or h.available("nuts") < 20
            or h.lot("nuts").place != "stable" or "teacher" not in i.members("house", "instructor")
            or "pupil" not in i.members("house", "outer")):
        raise ValueError("settle the agreement, stock and membership before this division")
    i.require("house", "head", "reform")
    for who in ("teacher", "breeder", "pupil"):
        c.people._check_travel(who)
        if c.atlas.position(who) != "stable":
            raise ValueError("meet in the breeders' yard")
    h._new("share")
    i.found("stable", Institution(
        "The Open Rein", "A courtyard school", "stable", "Teach the breeders' dance.",
        "Four winter pots and the use of Su's yard.", "The grooms' children",
        "Everyone leads a horse to water before class.", teaching="The Three Steps",
    ), founder="teacher", reason="Su lends the yard.", powers=("appoint", "teach", "reform"))
    i.leave("house", "teacher", "instructor", by="teacher", reason="Teach the stable children.",
            surviving=("Return the staff diagram.",))
    i.leave("house", "pupil", "outer", by="pupil", reason="Leave with Hai.",
            surviving=("Keep the old stable clean until the first frost.",))
    i.grant("stable", "pupil", "assistant", by="teacher", agreement="school",
            reason="Yan has already led the dance at the fair.")
    h.allocate("nuts", "share", 4, holder="teacher", reason="Four winter pots for the new yard.")
    i.revise("house", replace(i.get("house"), constraints="No instructor for the autumn column."),
             by="head", action="schism", related="stable", reason="The two yards divide.",
             effects=("Sixteen pots remain for the breeders.", "Both attend the spring funeral."))
