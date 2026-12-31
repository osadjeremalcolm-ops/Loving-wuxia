"""XV.9. Every table gets the same unfinished story."""

from .chronicle import Chronicle
from .geography import Place
from .identity import Body, Person


def borrowed_endings() -> Chronicle:
    c = Chronicle()
    c.add_world("lanes", reading=19 * 60)
    c.atlas.add_place("inn", Place("lanes", "The Jar of Apricots"))
    for key, name in (("brewer", "Chi"), ("tailor", "Broad Hem"), ("judge", "Judge Su"),
                      ("host", "Iron Tongue"), ("reader", "Bi"), ("widow", "Madam Wei")):
        c.people.add_person(key, Person(name), Body("Human", senses=("hearing",)), place="inn")
    g = c.gatherings
    g.announce("tale", "inn", "Whose ending should Iron Tongue tell again?",
               opens=1440 + 19 * 60, closes=1440 + 21 * 60)
    g.perform("tale", "tailor", "The prince sews his father a coat from his own banners.")
    g.perform("tale", "judge", "The executioner runs away to make silk flowers.")
    c.establish("coat", "Madam Wei kept the real prince in her laundry cart for three days.")
    c.tell("brewer", "tale", "Iron Tongue",
           "The prince arrives at the gallows in his wedding clothes. I have lost the last page.")
    c.tell("brewer", "table", "Bi", "Our turn, Chi. Get us a free dinner tomorrow.")
    c.tell("brewer", "table", "Madam Wei",
           "Have a good look at the coat up there before you say anything.")
    return c


def ask_about_coat(c):
    c.gatherings._here("inn", "widow", "brewer")
    c.social.confide("embroidery", "widow", "brewer",
                     "I mended that coat. His wife's name is sewn into the cuff. Leave it there.",
                     understood="Keep her name out of tonight's telling.", source="Madam Wei")
