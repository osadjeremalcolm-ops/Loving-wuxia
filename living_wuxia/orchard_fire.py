"""X.3. A winter lodging, a burnt roof and the name a boy chose to carry."""

from .chronicle import Chronicle
from .geography import Place
from .identity import Body, Person
from .karma import Binding
from .seasons import DAY


def orchard_fire() -> Chronicle:
    c = Chronicle()
    c.add_world("valley")
    c.atlas.add_place("orchard", Place("valley", "The Pear Orchard",
                                      landmarks=("A soot-black gutter", "An unlit gate lamp")))
    for key, name, work in (("sword", "Yan Su", "Travelling swordswoman"),
                            ("boy", "Lu Ming", "Apprentice grafter"),
                            ("gran", "Old Lu", "Lamp maker"),
                            ("grower", "Ma Chun", "Orchard owner"),
                            ("neighbour", "Tao", "Sandal maker")):
        c.people.add_person(key, Person(name, occupations=(work,)),
                            Body("Human", senses=("sight", "hearing")), place="orchard")
    k = c.karma
    k.record("raid", "sword", "Drive the raiders away from the grafting shed.",
             place="orchard", intention="Get Ming down from the loft alive.")
    k.tie("roof", "raid", "neighbour", effect="A roof burned while Su fought.",
          responsibility="The fire's origin is disputed.", outstanding="Three rafters and thatch")
    k.tie("lodging", "raid", "grower", effect="The pear stock survived.",
          responsibility="Ma credits Su.", outstanding="A winter's lodging offered")
    k.tie("rescue", "raid", "boy", effect="Ming escaped the shed.",
          responsibility="Su carried him.", outstanding="He wants to repay her.")
    c.establish("spark", "A raider kicked a burning sandal from the brazier into the thatch.")
    k.bind("cinders", Binding(
        "thread", "The old law of embers", "soot-black gutter", "rain on soot",
        "The first spark's journey appears on wet iron.", "Unwashed ash",
        "Sweep out the gutter.", "Until the ash is gone", "The wet length of the gutter",
    ), tie="roof")
    c.advance(3 * DAY)
    k.award("grain", "raid", "sword", by="The famine court",
            benefit="One sack from the court granary", uses=3, transferable=True)
    c.advance(17 * DAY)
    k.record("name", "boy", "Ming takes the surname Yan at the winter meal.",
             place="orchard", intention="Keep the name of the woman who carried him out.")
    c.people.revise_person("boy", Person(
        "Yan Ming", ancestry=("Lu",), occupations=("Apprentice grafter",),
        households=("Yan", "Lu"),
    ), reason="Ming signs both pages of the family book.")
    k.tie("surname", "name", "gran", effect="Her son's name is absent from the new seal.",
          responsibility="She thinks Su asked for it.", outstanding="She wants the old seal kept.")
    c.social.record("gran", "sword", "family", "Grateful and angry in equal measure",
                    reason="She thinks the rescue came at the price of her son's name.")
    k.bind("lamp", Binding(
        "blessing", "The keeper of the Yan gate", "gate lamp", "fog",
        "A recognised member of the household sees a clear path.",
        "Oil offered each winter", "Return the gate key.", "Until the winter oil runs dry",
        "As far as the last pear tree", exceptions="The keeper must recognise the traveller.",
    ))
    c.tell("sword", "lodging", "Ma Chun",
           "Your room is yours until the pears flower again. I fixed that shutter.")
    c.tell("sword", "roof", "Tao",
           "I need three rafters. If I wait for a ruling I'll sleep under snow.")
    c.tell("sword", "name", "Ming",
           "Gran's bringing both seals. Does your lamp know me yet?")
    c.tell("gran", "name", "A cousin in the rafters",
           "I heard the swordswoman wanted the boy to change it.")
    return c


def first_rain(c: Chronicle):
    """Su turns to inspect the gutter as the rain begins."""
    p = c.people
    mind = p._active("sword").mind
    if (c.atlas.position("sword") != "orchard" or "sight" not in p.body("sword").senses
            or not mind.can_direct("sword")):
        raise ValueError("Su needs a view of the gutter")
    trace = c.karma.invoke("cinders", "sword", anchor="soot-black gutter", trigger="rain on soot",
                           result=c.fact("spark"))
    p.perceive("sword", "sight", "roof", "Rain on the gutter", trace.result)
    c.karma.release("cinders", reason="The last of the ash washes away.")
