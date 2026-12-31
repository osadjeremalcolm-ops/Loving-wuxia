"""A separate, optional dawn scene at Willowwake. No response has been decided."""

from .chronicle import Chronicle
from .culture import Custom
from .examples import reed_sky
from .identity import Body, Community, Person
from .services import Service


def empty_oar() -> Chronicle:
    c = reed_sky()
    c.advance(6 * 60)
    p, k = c.people, c.culture
    p.add_community("oar", Community(
        "Keepers of the Empty Oar", places=("willowwake",),
        institutions=("Rescue house", "Blanket room"),
        learning="A novice learns the weight of a wet rope before the morning recitation.",
    ), reason="Families on both banks supply the rescue house")
    body = Body("Human", senses=("sight", "hearing", "touch"))
    p.add_person("mei", Person(
        "Auntie Mei", homes=("willowwake",), communities=("oar",),
        occupations=("Keeper of the blankets",), familiar_skills=("Reading the river ice",),
    ), body, place="willowwake")
    p.add_person("lu", Person(
        "Lu", homes=("willowwake",), communities=("oar",), occupations=("Novice",),
    ), body, place="willowwake")
    p.add_person("guest", Person("A traveller"), body, place="willowwake")
    k.record("shore", Custom(
        "oar", "rite", "Leave a bowl at the water's edge for those lost without a name.",
        materials=("bowl", "wick", "oil"),
    ), source="The morning duty book")
    k.record("mei-view", Custom(
        "oar", "personal belief", "A dry blanket answers the living. The rest I cannot say.",
        holder="mei",
    ), source="Mei's private notes")
    k.record("lu-view", Custom(
        "oar", "personal belief", "Someone should ask the drowned what they want.", holder="lu",
    ), source="Lu's letter home")
    k.assign("oar", "blanket room key", "mei", active=True, reason="Dawn watch")
    k.assign("oar", "rope duty", "lu", active=True, reason="The usual watchman is in mourning")
    k.hold_rite("dawn", "shore", "willowwake", participants=("mei", "lu"),
                supplied=("bowl", "wick"), intention="Remember those who could not be named",
                observed="The bowl is in place. The lamp is dark.")
    c.establish("jar", "Last night's rescuers used the last lamp oil.")
    c.tell("guest", "bank", "From the ferry steps", "There is a bowl and an unlit lamp.")
    c.services.set("noodles", Service("willowwake", "Wheat noodles with pickled shoots", 3),
                   reason="A plain bowl at this stall costs three coppers")
    c.social.propose("watch", "mei", ("lu", "guest"),
                     "One watches the rope while the other brings oil from the stall.")
    for listener in ("lu", "guest"):
        c.tell(listener, "watch", "Mei", c.social.proposal("watch").terms)
    return c
