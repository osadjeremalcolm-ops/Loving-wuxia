"""Optional VI.14 scene. Who did the winter spirits promise to visit?"""

from .chronicle import Chronicle
from .geography import Place, Route
from .gifts import Gift, GiftChange
from .identity import Body, Community, Person, Practice


def quiet_hills() -> Chronicle:
    """Before the first snow, with two offers and neither accepted."""
    c = Chronicle()
    c.add_world("hills", reading=16 * 60)
    a, p = c.atlas, c.people
    a.add_place("quiet", Place("hills", "Quiet Hills"))
    a.add_place("old-house", Place(
        "hills", "House under the pear tree", parent="quiet",
        landmarks=("A pot of white beans", "A shelf of bowls set mouth down"),
        description="The table has two sets of legs. One reaches through the floor.",
    ))
    a.add_place("new-house", Place(
        "hills", "Upper house", parent="quiet",
        description="The new hearth has never yet had a winter guest.",
    ))
    a.add_route("uphill", Route("old-house", "new-house", duration=35))
    a.add_route("downhill", Route("new-house", "old-house", duration=25))
    p.add_community("snow-table", Community(
        "Households of the first snow", places=("old-house", "new-house"),
        customs=("One upturned bowl for every guest heard coming under the hill",),
        beginnings="Nine generations have kept a sound in a small pearl.",
        recognition="The households choose a cook at the end of the pear harvest.",
    ), reason="Two houses will lay tables this year")

    household = ("snow-table",)
    senses = ("hearing", "touch", "sight")
    p.add_person("grandmother", Person(
        "Lin Xi", homes=("old-house",), communities=household,
        occupations=("Pear grower",), familiar_skills=("Counting the feet of invisible guests",),
    ), Body("Human", senses=senses, traits=("attuned to the first pearl",)), place="old-house")
    p.add_person("granddaughter", Person(
        "Lin Yan", homes=("new-house",), communities=household,
        occupations=("Roof tiler",), upbringing=("Listened to winter suppers through a floorboard.",),
    ), Body("Human", senses=senses), place="old-house")
    p.add_person("artisan", Person(
        "He Wen", occupations=("Maker of speaking seals",),
        familiar_skills=("Cuts a groove so fine it will play under a barley awn.",),
    ), Body("Human", senses=senses), place="old-house")
    p.set_practice("granddaughter", "listening", Practice(
        True, notes="Can find a loose roof tile by ear in the rain.",
    ), reason="Learnt over eight wet summers")
    p.set_practice("artisan", "wax-cutting", Practice(
        True, available=True, notes="A barley awn and warm beeswax are ready.",
    ), reason="Invited to hear the pearl before the weather turns")
    c.culture.assign("snow-table", "cook", "grandmother", active=True,
                     reason="Chosen at the pear harvest")

    c.gifts.grant("pearl", "grandmother", Gift(
        "Pearl of the first snow", "treasure", "First snowfall kept for nine generations",
        "A small pearl worn against the ear",
        "A rising phrase when the first snow settles.",
        "Hear winter spirits approaching before their feet touch the floor.",
        "Without it Lin Xi cannot hear those guests on the road.",
        "Try listening in the upper house before setting a second table.",
        expressions=("snowfall", "winter-spirits"), traits=("attuned to the first pearl",),
        permission="Lin Xi permits listening at her hearth.",
        cost="A quiet stretch of the evening.", impressions=("snowfall",), movable=True,
    ), reason="Lin Xi counted last year's guests before they knocked")
    c.tell("grandmother", "invitation", "Her aunt",
           "Cut the pearl and no winter guest will come here again.")
    c.tell("granddaughter", "invitation", "The family account",
           "The promise was made in this room. Nobody wrote down to whom.")
    c.tell("artisan", "wax", "A speaking seal made for a shepherd",
           "A wax groove kept a whistle. The sheep did not follow it.")
    c.social.propose("inheritance", "grandmother", ("grandmother", "granddaughter"),
                     "Take the pearl itself to the upper house before the first snow.",
                     consequences="Lin Xi will need another way to count her guests.")
    c.gifts.bind("inheritance", "pearl", "granddaughter")
    c.social.propose("wax", "artisan", ("artisan", "grandmother", "granddaughter"),
                     "Cut one copy of the tune in wax for Lin Yan. Leave the pearl intact.")
    c.gifts.bind("wax", "pearl", "granddaughter", impressions=("snowfall",))
    c.tell("grandmother", "wish", "Lin Yan",
           "Keep the pearl for your own supper. I only came to ask for the tune.")
    return c


def cut_wax(c: Chronicle) -> GiftChange:
    """Record a successful, agreed cut. Resolve the guests' response in play."""
    if c.gifts.holder("pearl") != "grandmother":
        raise ValueError("the pearl has changed hands")
    for person in ("artisan", "grandmother", "granddaughter"):
        if (not c.people._active(person).mind.can_direct(person)
                or c.atlas.position(person) != "old-house"):
            raise ValueError("the three must be present at the hearth")
    return c.gifts.copy("pearl", "wax", "granddaughter", Gift(
        "Wax impression of the first snow", "impression", "He Wen followed the pearl's tune",
        "A groove cut into a thumb of beeswax",
        "The falling snow can be heard beneath a barley awn.",
        "Reproduce the tune at the upper hearth.",
        "The wax softens beside the fire.",
        "Try a colder room or a second kind of stylus.",
        expressions=("snowfall",), permission="For Lin Yan's own hearth.",
        cost="Playing it wears the groove.", movable=True,
    ), permission="All three agreed to copy the melody alone.", agreement="wax",
       cost="One thumb of beeswax and the artisan's labour.",
       reason="The awn sounds the last note. The pearl remains whole.")
