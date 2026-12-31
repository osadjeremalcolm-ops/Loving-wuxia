"""XVI.14. A saved game from the previous chapter still has one opening move."""

from .last_court import first_move, last_court


def at_board(c):
    """Retain the existing parcel, court assessment, game and accounts."""
    c.harvest._present("child", "tower")
    if (c.markets.ware("parcel").condition != "Sleeve open"
            or c.leads.meetings("play") or not c.known("child", "board")
            or c.scenes.history("child")):
        raise ValueError("recover the current move at this table")
    c.scenes.pause("child", "A girl holds out a handful of beans. The street is still dark.",
                   location="Library of the Blue Bell", last="board",
                   company=(("porter", "Old An"),), awaiting="The first move is yours.")
    return c


def bean_lantern():
    return at_board(last_court())


def move(c, *, choice):
    c.scenes.resume("child")
    c.harvest._present("porter", "tower")
    c.scenes._listener("child", "hearing")
    c.scenes.unused("taste")
    first_move(c, move=choice)
    c.scenes.say("taste", "porter", "board", "Does it smell like bread to you?",
                 source="Old An", to=("child",))
    return c.scenes.pause("child", c.known("child", "game")[-1].statement,
                          location="Library of the Blue Bell", last="board")
