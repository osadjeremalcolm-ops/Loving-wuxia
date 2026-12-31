"""XVI.12. One morning of a south road courier, just before the ferry."""

from .chronicle import Chronicle
from .escorts import Escort
from .geography import Place, Route
from .identity import Body, Person
from .roots import SpiritRoot


LOAD = ("ash", "parcel")


def willow_courier():
    c = Chronicle()
    c.add_world("willow", reading=560)
    c.atlas.add_place("south", Place("willow", "South landing"))
    c.atlas.add_place("ox", Place("willow", "White Ox landing"))
    c.atlas.add_route("ferry", Route("south", "ox", "boat", duration=15, capacity=2,
                                     departures=(570, 630), period=1440))
    c.lives.begin("yan", "Couriers of the middle reach", concept="An experienced runner")
    c.lives.choose("yan", "name", "Lu Yan", reason="Returning character concept")
    c.lives.enter("yan", Person("Lu Yan", occupations=("Courier",), homes=("south",),
                                familiar_skills=("Seal reading", "Ash staff")),
                  Body("Human", senses=("sight", "hearing", "touch"),
                       conditions=("Tender right palm",)), place="south",
                  reason="The first run after a hard fall.")
    c.roots.set_root("yan", SpiritRoot(("Water",), "Good", "Slow at the wrist",
                     "The cup trembles.", latent="A second tide before winter.",
                     concealed_by="The examination lasted one morning."),
                     cause="The morning register")
    c.people.add_person("wen", Person("Aunt Wen"), Body("Human"), place="south")
    c.escorts.open("morning", Escort(
        "wen", "south", "ox", 650, ("yan",), ("ferry",),
        wishes="Wen lends the staff until nightfall. Deliver only the parcel."),
        {"ash": "Sanded haft", "parcel": "Seal unbroken"},
        private=("There is a hollow beneath the seal.",))
    c.markets.fund("yan", 26, "Two days' wages")
    for field, detail in (
        ("Name", "Lu Yan"), ("Age", "19"), ("Route", "Courier for the south road"),
        ("Landing", "Willowwake ◇ South landing"), ("Season", "Early summer"),
        ("Realm", "Meridian Opening"), ("Cultivation Progress", "Two stable routes"),
        ("Wrist", "Right route unreliable under load"), ("Spirit Root", "Water"),
        ("Root Quality", "Good"), ("Overall Potential", "Unassessed"),
        ("Dao Comprehension", "No claim yet"), ("Strength", "Carries a full frame"),
        ("Constitution", "Fit for the ordinary route"), ("Speed", "Quick on open ground"),
        ("Perception", "Trained ear for river traffic"), ("Stamina", "Rested"),
        ("Qi", "Replenished"), ("Palm", "Right palm tender under pressure"),
        ("Main Weapon", "Borrowed ash staff"), ("Martial Arts", "Swallow Step · Familiar"),
        ("Technique Mastery", "Skilled in short guard"), ("Seal reading", "Apprentice"),
        ("Alchemy", "Untrained"), ("Artifact Refining", "Untrained"),
        ("Formation", "Untrained"), ("Medicine", "Untrained"),
        ("Spirit Stones", "None carried"), ("Important Items", "Sealed parcel for delivery"),
        ("Staff", "Return to Wen by nightfall"), ("Allies", "Aunt Wen of the ropewalk"),
        ("Rivals", "Qiao of the north landing"), ("Reputation", "Delivers in hard rain"),
        ("Ferry", "Next departure at 09:30"),
    ):
        test = field in ("Spirit Root", "Root Quality")
        c.tell("yan", field, "Wen" if test else "Morning record", detail)
        c.lives.pin("yan", field, field, index=0, evidence="tested" if test else "known")
    return c


def cross(c):
    """Only after the player orders noodles and agrees to take the first boat."""
    plan = c.escorts.plan("morning", "yan", LOAD, modes=("boat",))
    if (not plan or len(plan.legs) != 1 or plan.legs[0].departure != 570
            or plan.legs[0].arrival != 585 or c.reading("willow") + 6 > 570
            or c.expeditions.vehicle("ferry") is not None or c.markets.spendable("yan") < 5):
        raise ValueError("settle the changed crossing before spending")
    since = len(c.markets.entries("yan"))
    c.markets.pay("yan", "stall", 3, "One bowl")
    c.advance(c.reference_duration("willow", 6))
    c.markets.pay("yan", "crew", 2, "Morning crossing")
    c.escorts.travel("morning", "yan", LOAD, plan.legs[0])
    if any(row.field == "Ferry" for row in c.lives.lines("yan")):
        c.lives.unpin("yan", "Ferry")
    c.tell("yan", "Landing", "The quay sign", "White Ox landing")
    c.lives.pin("yan", "Landing", "Landing", index=len(c.known("yan", "Landing")) - 1,
                evidence="known")
    return c.lives.receipt("yan", "Crossing  ·  White Ox landing", since=since,
                           captions=("Noodles", "Ferry"), clock=True)
