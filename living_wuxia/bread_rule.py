"""XVII.13 and 20. Carry a particular library game forward from XIV–XVI."""

from .bean_lantern import bean_lantern, move


def two_copies(c):
    """After the first move, on the player's instruction to write down this house rule."""
    stop = c.scenes.resume("child")
    if (not c.leads.meetings("play") or not stop.last or stop.last.source != "Old An"
            or stop.last.statement != c.scenes.speech("taste").words):
        raise ValueError("return to the first loaf before teaching this version")
    for body in ("child", "porter", "librarian"):
        c.harvest._present(body, "tower")
    c.rulings.direct("bakery", "child", "Write our rule on a loan slip",
                     basis="The book has a stack of slips. The children have agreed a house rule.")
    c.letters.write("slip", "child", "bakery", "The loser chooses a street. The baker walks first.",
                    source="Shu's slip")
    c.letters.deliver("slip", ("porter",))
    c.rulings.settle("bakery", "An can teach the written version. The map is unchanged.")
    c.advance(12)
    c.letters.write("lid", "porter", "bakery", "The loser chooses a street and walks first.",
                    source="An's version on the tin lid", previous="slip")
    c.letters.deliver("lid", ("librarian",))
    c.scenes.say("turn", "librarian", "bakery", "So when do I get to move the baker?",
                 source="Teacher Red", to=("child",))
    return c.scenes.pause("child", "Teacher Red is holding the tin of beans. She has a second "
                          "little loaf balanced on her thumbnail.",
                          location="Library of the Blue Bell", last="bakery")


def bread_rule():
    c = bean_lantern()
    move(c, choice="Wake the baker with the cooked bean.")
    two_copies(c)
    return c
