"""XII.18. Three wild geese wait for a second party of bathers."""

from .chronicle import Chronicle
from .creation import Design, Finish, Material
from .geography import Place
from .harvest import Crop
from .identity import Body, Person
from .markets import TradeNote
from .professions import CraftLesson


BRIEF = ("blank at rest", "geese in steam", "clear before thirty minutes")


def winter_geese() -> Chronicle:
    c = Chronicle()
    c.add_world("basin")
    c.atlas.add_place("bath", Place("basin", "The Winter Bathhouse"))
    for who, name, job in (("client", "Qiu", "Bath keeper"), ("painter", "Cheng", "Painter"),
                           ("paper", "Jia", "Paper maker"), ("scribe", "Hu", "Inscriptionist"),
                           ("teacher", "Lady Tu", "Fan painter"), ("actor", "Pine", "Actor")):
        c.people.add_person(who, Person(name, occupations=(job,)),
                            Body("Human", senses=("sight", "hearing")), place="bath")
    c.markets.fund("client", 100, "The takings from the first snow.")
    c.markets.advance("screen", TradeNote(
        "client", "painter", 40, 100, "basin", 1440,
        "Forty for the trial even if it fails. Sixty on acceptance of a full screen by dawn. "
        "Steam must reveal geese on blank paper. The flock must clear in under thirty minutes.",
    ))
    c.markets.pay("painter", "paper", 12, "One swatch and Jia's help.")
    c.markets.pay("painter", "scribe", 8, "Hu's fee for three dry strokes.")
    c.harvest.reap("pith", Crop("Pith sheets", "swatch", "bath", "paper", 1, 3,
                                "Jia", "Jia", "Jia", "One paid sample", "Jia"))
    c.creation.plan("sample", "painter", Design(
        "Three wild geese on a palm-sized swatch", "client", BRIEF,
        "Damp darkens the paper around the lines Hu keeps dry.",
        "One pith swatch and three strokes beneath the kettle", rights="Cheng keeps the swatch.",
    ), collaborators=("paper", "scribe"))
    c.creation.apply("sample", "pith", 1, Material(
        "Holds moisture longer at the edges.", "A veil of short fibres",
        "Heat yellows the sheet.", "Face of the trial screen", "No offcut",
    ))
    c.advance(20)
    c.creation.finish("sample", Finish(
        "An ascending wedge, with the lowest bird turning back.",
        "A continuous white stroke keeps each wing legible through a second wetting.",
        quality=4, power="Uncommon", limits=("Palm-sized trial",), signature="A flying seal",
    ))
    c.advance(60)
    c.creation.test("sample", "Two turns of the bathhouse clock", met=BRIEF[:2], failed=BRIEF[2:],
                    evidence="The last tail feather vanishes after a full hour.",
                    witnesses=("client", "teacher", "paper", "scribe"))
    p = c.professions
    p.record("flight", "painter", CraftLesson(
        "steam composition", "independent", "Suggest a flock with three brush lines.",
        "Pale marks against wet pith", "All three birds read from the door.",
        "The angle across a folding screen",
    ), witnesses=("client", "teacher"), creation="sample")
    p.record("grain", "paper", CraftLesson(
        "paper sizing", "independent", "Check the edge after a second wetting.",
        "Steam from a copper kettle", "The margin stays dark longest.",
        "Whether a thinner margin curls",
    ), witnesses=("scribe",), creation="sample")
    p.record("line", "scribe", CraftLesson(
        "dry stroke", "independent", "Bind the edges of each line.",
        "Three strokes on a swatch", "The tips survive the second steaming.",
        "Whether a gap in the binding would let the wing fade sooner",
    ), witnesses=("paper",), creation="sample")
    c.establish("actor", "Pine is the theatre buyer. The final act lasts exactly one hour.")
    c.tell("painter", "agreement", "Qiu",
           "I paid forty copper for the trial after seeing your fans. Sixty more for the screen.")
    c.tell("painter", "test", "The bathhouse clock",
           "Three white geese turn above the door. The next bathers have already come and gone.")
    c.tell("painter", "screen", "Qiu",
           "I want each group to find the birds for themselves. Can we get it under half an hour?")
    return c


def offer_screen(c: Chronicle, key: str):
    """Put a proven, full-sized work before Qiu. Leave the answer and payment open."""
    work = c.creation.get(key)
    if (work.design.recipient != "client" or work.maker != "painter" or work.holder != "painter"
            or not {*BRIEF, "full size"}.issubset(work.design.essentials)
            or not c.creation.proven(key) or not c.markets.outstanding("screen")):
        raise ValueError("bring a proven full screen to the unpaid order")
    for who in ("painter", "client"):
        c.harvest._present(who, "bath")
    c.social.propose("delivery", "painter", ("painter", "client"),
                     f"Accept {key} for the remaining {c.markets.outstanding('screen')} copper.")
    return c.social.proposal("delivery")
