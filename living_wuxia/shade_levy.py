"""XIII.17 and XIV.5–6. Who buys the shade after the bounty is paid?"""

from .districts import PublicFund
from .five_outlines import five_outlines, take_visitor
from .identity import Body, Person
from .institutions import Institution
from .justice import Suit


def convene(c):
    """Continue an established visitor hunt with its existing payment and survivors."""
    if c.hunts.trophy("thread").bounty != "levy":
        raise ValueError("the case concerns the receipt for Thread")
    c.people.add_person("reeve", Person("Stone Wen"), Body("Human", senses=("hearing",)),
                        place="ford")
    c.institutions.found("bench", Institution(
        "Painted Awning Bench", "Rate court", "ford", "Hear challenges to a levy",
        "One empty bench on every ferry", "Boat families", "Read the offer aloud twice."),
        founder="reeve", powers=("judge", "execute"), reason="A crowd has come for a refund.")
    c.districts.open("court", PublicFund("ford", "Wen"))
    c.justice.file("refund", Suit(
        "Thread", "ford", "bench", "court", "hunter", "The posted conditions govern the bounty.",
        "A named receipt with a witness", "Return the eighty copper.", "I did as they asked."))
    c.establish("cloth", "The sailmaker will accept an old robe in payment for one awning.")
    c.tell("reeve", "rates", "Old Peng",
           "Four jaws left. I can still point to the one that takes boats.")
    c.tell("reeve", "rates", "The sailmaker",
           "A plain awning is forty. I can cover nine boats tonight. What have you got?")
    return c


def shade_levy():
    c = five_outlines()
    take_visitor(c)
    c.hunts.pay("levy", "thread", judgement="The lower plate matches the offer.")
    return convene(c)


def honour_receipt(c):
    c.justice._check_exhibit("refund", "notice", "reeve")
    index = len(c.known("reeve", "terms"))
    c.tell("reeve", "terms", "Crier", c.hunts.notice("levy").terms)
    c.justice.enter("refund", "notice", recipient="reeve", subject="terms", index=index,
                    question="Which jaw was required?", limits="No evidence of safety.", admitted=True)
    return c.justice.decide("refund", by="reeve", finding="Let the payment stand.",
                            reason="The court paid for a jaw.", based_on=("notice",))
