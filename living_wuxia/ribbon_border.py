"""XIV.3 and VIII.12. Who can grant passage across a tortoise's shell?"""

from .diplomacy import Compact, Mandate
from .inner_scenes import funeral_embassy
from .institutions import Institution


def ribbon_border():
    c = funeral_embassy()
    for key, who, seat, name, power, aim in (
        ("house", "heir", "beach", "House Yu", "gifts", "Bury a bell at each harbour."),
        ("bearer", "shell", "beach", "The Road of Scales", "transport", "Swim before winter."),
        ("boats", "envoy", "pier", "Twelve Soundings", "hear", "Keep the wheels free."),
    ):
        c.institutions.found(key, Institution(
            name, "Delegation", seat, aim, "The anchorage", "Children of the boat crews",
            "Each delegation names its own speaker."), founder=who, powers=(power,),
            reason="The funeral brings together three authorities.")
    c.diplomacy.draft("bells", Compact(
        "Old Apricot will carry the mourning bells to the border on her next inward tide.",
        ("beach",), ("mourning bell",), "Count the knots in the ribbon.",
        "Return the bells to their maker's house.", channel="inland"),
        (Mandate("house", "gifts", "Send the bells", "Be seen to give", "Shorten the ribbon"),
         Mandate("bearer", "transport", "One crossing", "Leave in summer", "Wait one tide")))
    for party, who in (("house", "heir"), ("bearer", "shell")):
        c.diplomacy.sign("bells", party, by=who, basis="The two speakers exchange white threads.")
    c.establish("wheel", "The boat crews have converted the family shrine into a wheel house.")
    c.tell("heir", "passage", "Old Apricot", "Three scales, love. Which three bells go first?")
    c.tell("heir", "landing", "Ho Lam", "Whose hands do you expect to take them at the pier?")
    return c
