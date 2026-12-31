"""The Willowwake panel job before the crew chooses how to carry the load."""

from dataclasses import replace

from .chronicle import Chronicle
from .escorts import Escort
from .examples import reed_sky
from .geography import Route
from .identity import Body, Person
from .routines import Routine


def glazed_panels() -> Chronicle:
    """Begin at 05:30. Cart time, fees and the two appointments are local examples."""
    c = reed_sky()
    c.advance(330)
    atlas = c.atlas
    atlas.add_route("cart", Route(
        "willowwake", "quay", mode="cart", duration=420, distance=26, capacity=2,
        description="A padded frame on the south road. The ford crosses loose gravel.",
    ))
    atlas.revise_route("flight", replace(atlas.route("flight"), excludes=("broad-frame",)),
                       reason="The sword offered this morning cannot balance even one panel.")
    human = Body("Human", senses=("sight", "hearing"))
    for key, name, trade, site in (
        ("seller", "Aunt Qiu", "Panel seller", "willowwake"),
        ("reed", "Captain Reed", "Escort captain", "willowwake"),
        ("plum", "Little Plum", "Second watch", "willowwake"),
        ("swift", "Yan Swift", "Sword courier", "willowwake"),
        ("carpenter", "Zhu", "Carpenter", "quay"),
        ("stage", "Old Yu", "Theatre manager", "quay"),
    ):
        c.people.add_person(key, Person(name, occupations=(trade,)), human, place=site)
    atlas.set_budget("swift", "flight", 30, reason="One letter across twenty km at 40 km/h")
    c.calendar.add("fitting", Routine(
        "sky", "Fit the stops before Zhu leaves for a wedding", 540, 300,
        place="quay", participants=("carpenter",),
    ))
    c.calendar.add("rehearsal", Routine(
        "sky", "First rehearsal with the lit screens", 1080, 120,
        place="quay", participants=("stage",),
    ))
    terms = Escort(
        "seller", "willowwake", "quay", 1080, ("reed", "plum"), ("boat", "cart"),
        authority=("reed", "seller"), tags=("broad-frame",),
        declared=("The open deck takes spray.", "Rain may cut the south ford."),
        wishes="Deliver both panels upright before rehearsal. Yu wants to light them from behind.",
        provisions="Qiu packed rice cakes. The theatre offers supper and a night on the mat loft.",
        delays="Qiu covers weather delays. The crew covers its own detours.",
        losses="Neither panel may be lost. Show Yu any chips before fitting.",
        payment="Qiu prepaid the escort house twelve strings for the pair.",
        proof="Bring Yu's signed tally with the condition of each panel.",
    )
    c.escorts.open("panels", terms, {"sun": "Dry, whole", "moon": "Dry, whole"}, private=(
        "The paper hinges on Moon are still tacky. A wet wrapping could lift the gilt.",
        "The awning passenger needs space for one basket when her mother boards at dawn.",
    ))
    for guard in terms.crew:
        c.tell(guard, "panels", "Qiu at the loading rack",
               "Both upright before six this evening. Get Yu's tally. Reed can change course. "
               "The deck takes spray and rain threatens the ford.")
        atlas.report(guard, "boat", "The dawn crew offers uncovered space for two.")
        atlas.report(guard, "cart", "The carter knows a seven-hour haul in fair weather.")
    c.tell("reed", "panels", "Zhu's note",
           "Have the frame loaded by two at the latest. I'm due at a wedding then. "
           "Send word if you'll need someone else to fit the stops.")
    c.tell("reed", "panels", "Yan Swift",
           "I can take a letter in half an hour. That frame won't balance on my sword.")
    return c
