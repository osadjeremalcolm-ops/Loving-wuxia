"""XV.6 and 11. One relative owns the sign. The teacher owns her back."""

from .beasts import Beast, Species
from .chronicle import Chronicle
from .geography import Place, Route
from .identity import Body, Community, Person
from .legacies import Legacy
from .professions import CraftLesson


def walking_forge() -> Chronicle:
    c = Chronicle()
    c.add_world("marsh")
    c.atlas.add_place("green", Place("marsh", "Cart green"))
    c.atlas.add_place("mud", Place("marsh", "The warm mud"))
    c.atlas.add_route("track", Route("green", "mud", duration=12))
    c.people.add_community("shop", Community("The wheelwrights", places=("green",)),
                           reason="The guild recognises the shop sign.")
    for key, name in (("cousin", "May"), ("drover", "Fang")):
        c.people.add_person(key, Person(name), Body("Human", senses=("sight", "touch")),
                            place="green")
    c.people.add_person("teacher", Person("Auntie Nine"),
                        Body("Bellows tortoise", senses=("touch", "hearing")), place="green")
    c.beasts.describe("bellows", Species(
        "Bellows tortoise", "Warm reeds", "Tremors in the kiln floor", "Over wet ground",
        "Half buried in marsh clay", "Sheds a layer of fired tile", "Copies a repeated tap",
        "Each shell plate can keep a different heat."))
    c.beasts.identify("teacher", Beast(
        "bellows", "Old", "Counts the uneven beats in a wheel", "Particular about noise",
        "Her former partner taught her to listen to the cart.", "See the reeds flower.",
        "A road so dry her belly will crack."))
    c.households.divide("shop", {"sign": "cousin"}, evidence="The former smith's will.")
    c.households.owe("rims", "shop", "drover", 3, unit="wheel rim",
                     terms="Three fitted rims before the reed market.", evidence="A split tally.")
    c.legacies.preserve("heat", Legacy(
        "The walking forge", "Auntie Nine", "Anneals a rim on a moving back",
        "Keep a wheel round in deep mud.", "The person she chooses", "An answered tap",
        "Auntie teaches one plate at a time.", ("rim",)), place="green", instructor="teacher")
    c.companions.contact("ride", "teacher", "cousin", "carry the forge", allows=False,
                         signal="Nine tips the saddle into a ditch.", sense="sight",
                         motive="The harness chafes.", way_out="The mud track is open.")
    c.legacies.access("heat", "cousin", "rim", granted=False, by="teacher",
                      reason="May tried to mount the forge before saying good morning.")
    c.establish("cart", "Nine heard the cracked hoof behind the cart long before Fang did.")
    c.tell("cousin", "tally", "Fang", "Your aunt promised me three wheel rims by market day.")
    c.tell("cousin", "sign", "A boy holding a ladder",
           "Where do you want the sign if the shop keeps walking?")
    return c


def lesson(c):
    """After a fresh invitation, a pupil can observe from the ground."""
    if ("cool" in c.professions.portfolio("cousin") or c.legacies.loss("heat", "rim")
            or "touch" not in c.people.body("cousin").senses):
        raise ValueError("the instructor needs a new demonstration or another approach")
    response = c.companions.response("tap")
    if (response.beast, response.partner) != ("teacher", "cousin"):
        raise ValueError("the invitation must be to this pupil")
    contact = c.companions.together("tap", "show one rim", sense="touch",
                                    result="Nine raises the coolest plate.")
    c.legacies.access("heat", "cousin", "rim", granted=True, by="teacher", reason=contact.result)
    c.legacies.study("heat", "cousin", "rim", sense="touch",
                     observation="The seam cools before the rim.",
                     meaning="Turn the seam away from the wet edge.")
    c.legacies.access("heat", "cousin", "rim", granted=False, by="teacher",
                      reason="Nine hurries off. This invitation was for one demonstration.")
    return c.professions.record("cool", "cousin", CraftLesson(
        "wheel rims", "observed", "Find a cool seam", "A willing teacher on wet ground",
        "May points to the seam.", "How quickly to turn a loaded wheel"), mentor="teacher")
