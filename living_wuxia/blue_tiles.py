"""XIV.5. An honest witness knows the colour of the sleeve that struck a roof."""

from .chronicle import Chronicle
from .geography import Place
from .identity import Body, Person
from .institutions import Institution
from .justice import Suit


def blue_tiles() -> Chronicle:
    c = Chronicle()
    c.add_world("shore")
    c.atlas.add_place("court", Place("shore", "The common yard beneath Blue Tile Inn"))
    for key, name in (("tenant", "Miao"), ("disciple", "Fen"), ("keeper", "Uncle Shun"),
                      ("judge", "Lo"), ("elder", "Sho"), ("clerk", "Sister Tao")):
        c.people.add_person(key, Person(name), Body("Human", senses=("sight", "hearing")),
                            place="court")
    for key, chair, purpose, custom in (
        ("leases", "judge", "Protect rented rooms", "Hear every paying tenant."),
        ("arena", "elder", "Keep honour between schools", "Only seconds may testify."),
        ("appeals", "clerk", "Review the winter leases", "Hear exhibits afresh."),
    ):
        c.institutions.found(key, Institution(
            key.title(), "Bench", "court", purpose, "Stall dues", "The people of the yard", custom),
            founder=chair, powers=("judge", "execute"), reason="The first day of the winter term.")
    c.markets.fund("disciple", 40, "Travelling allowance.")
    c.establish("impact", "A blue banner wrapped itself around the scabbard. Its iron frog hit first.")
    for key, forum, party, rule, standard, demand, defence, appeal in (
        ("rain", "leases", "tenant", "A guest must make a room dry again.",
         "A more likely cause", "Thirty copper for repairs.", "The beam was split.", "appeals"),
        ("insult", "arena", "keeper", "No drawn sword after the bow.",
         "Two seconds must agree", "A public bow.", "The blade stayed sheathed.", ""),
    ):
        c.justice.file(key, Suit("last bow", "court", forum, party, "disciple",
                                 rule, standard, demand, defence, appeal))
    c.tell("tenant", "rent", "A wet pillow", "Three drops fall from the same nail.")
    c.tell("tenant", "proof", "Uncle Shun",
           "The bell stayed quiet. I swore I saw his blue sleeve hit the beam.")
    c.tell("tenant", "time", "The tiler", "I can still fetch the small ladder before dark.")
    return c


def hear_bell(c):
    c.justice._check_exhibit("rain", "sound", "judge")
    index = len(c.known("judge", "bell"))
    c.tell("judge", "bell", "The attending bell keeper",
           "The witness said the sleeve struck first. The clapper did not stir.")
    return c.justice.enter("rain", "sound", recipient="judge", subject="bell", index=index,
                           question="Did the speaker knowingly misstate what he saw?",
                           limits="The bell does not test the view from the stall.", admitted=True)


def first_award(c):
    return c.justice.decide("rain", by="judge", based_on=("sound",),
                            finding="The guest is responsible for damage from the exchange.",
                            reason="He offered to repair the contact damage under his lease.",
                            award=30, order="Stretch an oilcloth over the bed.")


def hear_tiler(c):
    c.institutions.require("appeals", "clerk", "judge")
    index = len(c.known("clerk", "beam"))
    c.justice.appeal("rain", by="disciple", grounds="The earlier split is visible beneath the tar.")
    c.tell("clerk", "beam", "The tiler", "Only twelve copper of this work is fresh.")
    c.justice.enter("rain", "wood", recipient="clerk", subject="beam", index=index,
                    question="How old is the break?", limits="No view of the fight.", admitted=True)
    return c.justice.decide("rain", by="clerk", based_on=("wood",), award=12,
                            finding="Allow the new work alone.",
                            reason="The tar follows the split underneath the recent break.")
