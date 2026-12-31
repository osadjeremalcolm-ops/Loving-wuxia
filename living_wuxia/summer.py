"""Optional IV.13–16 opening. A cold floor, a private request and an empty chair."""

from .chronicle import Chronicle
from .culture import Custom
from .geography import Place, Route
from .identity import Body, Community, Person, Practice
from .routines import Routine
from .services import Service

_DAY = 24 * 60
_EVENING = 18 * 60


def little_summer() -> Chronicle:
    """Begin at 18:00 on day six. The six-day round and 365-day year are local choices."""
    c = Chronicle()
    opening = 5 * _DAY + _EVENING
    c.add_world("coast", reading=opening)
    atlas = c.atlas
    atlas.add_place("harbour", Place("coast", "Winter Harbour"))
    atlas.add_place("summer", Place(
        "coast", "The Little Summer", parent="harbour",
        description="Low tables above a public oven. The seat over the flue has a "
                    "polished hollow where generations of cold feet have rubbed it.",
        landmarks=("Nan's basket of parcel wrappers", "A book under a table"),
    ))
    atlas.add_place("shop", Place(
        "coast", "Diao's workshop", parent="harbour",
        description="A broad shutter beside the bench opens onto the quay.",
    ))
    atlas.add_place("studio", Place("coast", "The Drawing School", parent="harbour"))
    atlas.add_route("to-shop", Route("summer", "shop", duration=10,
                                     description="Follow the quay past the ice sheds."))
    atlas.add_route("to-summer", Route("shop", "summer", duration=10))
    atlas.add_route("to-school", Route("summer", "studio", duration=15))
    atlas.add_route("from-school", Route("studio", "summer", duration=15))

    c.people.add_community("regulars", Community(
        "Regulars of the Little Summer", places=("summer",),
        learning="An hour reading letters aloud to willing customers earns an inkstone loan.",
        customs=("Some friends picnic in coats on cleaning nights.",
                 "At the first deep freeze, regulars bring paper for a folded picture."),
    ), reason="The family rents the floor by the table")
    human = Body("Human", senses=("sight", "hearing"))
    regular = ("regulars",)
    c.people.add_person("nan", Person(
        "Hua Nan", communities=regular, occupations=("Doorkeeper",),
        familiar_skills=("Drawing faces from memory on parcel wrappers",),
        development="She still admires her former master. She left when he kept "
                    "correcting her pictures with his own brush.",
    ), human, place="summer")
    c.people.add_person("diao", Person(
        "Diao", communities=regular, occupations=("Silversmith",),
        development="His sister takes their cart on evenings when he stays at the shop.",
    ), Body("Otter", senses=("sight", "hearing", "smell")), place="shop")
    c.people.set_practice("diao", "clasps", Practice(
        True, notes="His silver clasps lie flat even on a thick winter collar.",
    ), reason="The regulars bring him their winter coats")
    c.people.add_person("father", Person(
        "Old Luo", communities=regular, households=("Baker's father",),
        familiar_skills=("Guessing what Diao has hidden under a teacup",),
    ), human, place="summer")
    c.people.add_person("reader", Person(
        "Qiu Lan", communities=regular, households=("Retired sword teacher's daughter",),
        occupations=("Teacher of adult readers",),
    ), human, place="summer")
    c.people.add_person("customer", Person("Min", occupations=("Net maker",)),
                        human, place="summer")
    c.people.add_person("guest", Person("A traveller"), human, place="summer")
    c.people.add_person("master", Person("Master Yan", occupations=("Drawing teacher",)),
                        human, place="studio")

    cal = c.calendar
    cal.add("clasps", Routine("coast", "Silver clasps on a ragged black scarf",
                              _EVENING, 180, 3 * _DAY, "summer", ("diao",)))
    cal.add("cleaning", Routine("coast", "Fire out for flue cleaning",
                                opening, 180, 6 * _DAY, "summer"))
    cal.add("cold", Routine("coast", "Floor cold until the first batch",
                            opening, 11 * 60, 6 * _DAY, "summer"))
    cal.add("reading", Routine("coast", "Evening reading class",
                               _DAY + _EVENING, 120, 6 * _DAY, "summer", ("reader",)))
    anniversary = 7 * _DAY + 8 * 60
    cal.add("anniversary", Routine("coast", "Nan's first drawing lesson",
                                   anniversary, 60, 365 * _DAY, participants=("nan",),
                                   welcome=False))
    cal.remember("nan", "anniversary", anniversary, source="Date on my first practice sheet",
                 welcome=False, note="I want that first hour to draw in peace.")
    c.services.set("display", Service(
        "summer", "View the silver clasps", provider="diao", hours=("clasps",),
        terms="Diao quotes a price after seeing the coat.",
    ), reason="Diao borrows the family cart on two evenings each round")
    c.services.set("floor", Service(
        "summer", "Warm floor and a low table", price=2, closures=("cleaning", "cold"),
        terms="One table for the evening.",
    ), reason="Winter floor rent")
    c.services.set("inkstone", Service(
        "summer", "Borrow an inkstone", provider="nan", capacity=1,
        terms="Read letters aloud for an hour for customers who ask.",
    ), reason="Nan keeps one stone for the house")
    c.culture.assign("regulars", "door key", "nan", active=True, reason="Keeper of the door")
    c.culture.record("picnic", Custom(
        "regulars", "custom", "On cleaning nights Nan sometimes invites friends to eat in coats.",
    ), source="The family above the oven")
    c.culture.record("brush", Custom(
        "regulars", "preference", "Ask before correcting a drawing with your own brush.",
        holder="nan",
    ), source="What Nan wished someone had told her master")
    c.social.record("nan", "diao", "games", "I save him a seat for the guessing game.",
                    reason="He still lets Old Luo guess twice whenever the kettle whistles.")
    # Nan's written request has reached the bench. The shutter and the book are in play.
    c.social.confide("sketch", "nan", "diao",
                     "Could this clasp actually close? Please keep my sketch in your shop.",
                     understood="The paper must stay inside. I can study it at the bench.",
                     source="Nan")
    return c
