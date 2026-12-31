"""XIV.2, 4, 16. The string crosses the floor twice and catches a councillor."""

from .chronicle import Chronicle
from .courts import Polity
from .geography import Place
from .identity import Body, Person
from .institutions import Institution


def carved_fish() -> Chronicle:
    c = Chronicle()
    c.add_world("coast")
    c.atlas.add_place("barge", Place("coast", "The council barge with a glass keel"))
    for who, name, form in (("pilot", "Auntie Ran", "Human"), ("clerk", "Lo", "Human"),
                            ("farmer", "Jiu", "Human"), ("boat", "Nan", "Seal walker"),
                            ("diver", "Mother of Lanterns", "Lamp squid"),
                            ("dock", "Stone", "Human"), ("child", "Pear", "Human")):
        c.people.add_person(who, Person(name), Body(form, senses=("sight",)), place="barge")
    i, p = c.institutions, c.courts
    i.found("republic", Institution(
        "Three Waterlines", "Republic", "barge", "Keep three kinds of home habitable.",
        "House and berth fees", "Residents ashore, afloat and beneath",
        "Those changing form choose their chamber once a tide year."),
        founder="clerk", powers=("appoint", "procedure", "table"),
        reason="The new barge hosts the spring sitting.")
    for who, seat in (("farmer", "land"), ("boat", "surface"), ("diver", "depths")):
        i.grant("republic", who, "speaker", by="clerk", powers=(seat,),
                reason="The chamber sends its sealed answer through one voice.")
    p.charter("republic", Polity(
        "Neighbours choose their own speakers.", "The barge follows the harbour tide.",
        "A storm suspends sittings.", "Each chamber replaces its own speaker."))
    p.procedure("republic", "harbour", ("land", "surface", "depths"), by="clerk",
                reason="Harbour law requires all three waterlines.")
    p.organise("shoal", "republic", "A fee for every forced change of berth.")
    p.participate("shoal", "pilot", "join", interest="One annual fee for a home vessel.",
                  action="String a fish against each receipt.")
    p.participate("shoal", "dock", "join", interest="Keep the repairing crews paid.",
                  action="Tow the wooden shoal to the hearing.")
    p.move("cap", "republic", "harbour", "Each home vessel shall pay once a year.",
           by="clerk", fallback="Pay for every change of berth.")
    p.vote("cap", "land", "yes", by="farmer", reason="The islanders already pay yearly.")
    p.vote("cap", "surface", "yes", by="boat", reason="The current changed twice last week.")
    c.establish("bed", "The depths chamber wants relief for anchor damage.")
    c.tell("pilot", "shoal", "Pear", "Mama, I need two hands for the painted fish. Take the end?")
    c.tell("pilot", "question", "Stone", "I signed. Help me show them what pays for a new piling.")
    c.tell("pilot", "vote", "Lo", "Two seals. The third speaker wants you under the glass.")
    return c


def leave_shoal(c):
    return c.courts.participate("shoal", "pilot", "withdraw",
                                interest="Move the house to a sheltered reach.",
                                action="Leave the receipts with Stone.")


def second_reading(c):
    """The first bill fails. A new text goes to all three chambers afresh."""
    p = c.courts
    if p.motion("cap").closed is not None or not p.motion("cap").needed:
        raise ValueError("this alternative assumes a stalled first reading")
    p.vote("cap", "depths", "no", by="diver", reason="The anchors still catch the egg nets.")
    p.close("cap", by="clerk", reason="The afternoon tide turns.")
    return p.move("nets", "republic", "harbour",
                  "One yearly home fee. The deep anchorage pays by weight for nets and repairs.",
                  by="clerk", fallback="The old tariff survives.")
