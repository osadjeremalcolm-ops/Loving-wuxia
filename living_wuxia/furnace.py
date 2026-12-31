"""Two glaziers, a scarce delivery of fuel and two different bottlenecks."""

from .channels import Channel, Current
from .chronicle import Chronicle
from .geography import Place
from .gifts import Gift
from .identity import Body, Person
from .martial import Art
from .reserves import Reserve
from .roots import SpiritRoot

WARM = Current(("feed", "warm"), 2, "warmth", art="glaze")
COOL = Current(("feed", "cool"), 2, "fragrance")
CINDERS = Current(("embers",), 1)


def last_coals() -> Chronicle:
    """A Heaven Fire apprentice and a Common Fire keeper on the same commission."""
    c = Chronicle()
    c.add_world("kilns", reading=5 * 60)
    c.atlas.add_place("firebox", Place(
        "kilns", "Dawn Glaze Workshop", landmarks=("Seven empty coal baskets",),
        description="The firing door has a little mica eye at the height of a seated child.",
    ))
    c.martial.teach("glaze", Art(
        "The Falling Red", "Read the glaze", "Feed warmth on the falling heat",
        "Turn the cup before the rim darkens", "Fire two matched cups together",
        "A clean edge even on thin clay", "Tricky under another person's flame",
        senses=("sight",), requires=("visible glaze",),
    ), origin="A workshop that makes cups for the winter tea fair")
    for key, name, grade, refinement, effect, level, achievement in (
        ("junior", "Min Xiu", "Heaven", "Draw scattered heat", "Gather the last coals",
         "Familiar", "Matched two rims beside a teacher."),
        ("senior", "Old Ge", "Common", "Take heat from a steady fire", "Hold a sinking flame",
         "Expert", "Recognised the drop through three unfamiliar firing doors."),
    ):
        c.people.add_person(key, Person(name, occupations=("Glazier",)),
                            Body("Human", senses=("sight", "touch")), place="firebox")
        responses = ("hearth heat", "scattered heat") if key == "junior" else ("hearth heat",)
        c.roots.set_root(key, SpiritRoot(("Fire",), grade, refinement, effect,
                                       responses=responses),
                         cause="The first winter at this kiln")
        c.channels.set(key, "embers", Channel(
            "coals", "field", 1, "Gather scattered warmth", "independent",
            responses=("scattered heat",), requires=("live embers",),
        ), reason="Both have learnt the gathering posture")
        c.martial.demonstrate(key, "glaze", achievement, level=level)
        c.reserves.set(key, "heat", Reserve(2, 8, 4, "Lower field"),
                       reason="A little warmth remains from the last firing")
        c.reserves.set(key, "focus", Reserve(4, 4, 2, "Attention"),
                       reason="Rested before the commission")
        c.channels.set(key, "feed", Channel("field", "fork", 2, "Feed the fire", "independent"),
                       reason="Both have a single narrow feed")
        c.channels.set(key, "warm", Channel("fork", "cup", 2, "Warm one rim", "independent"),
                       reason="The ordinary workshop method")
        c.tell(key, "commission", "A tea merchant",
               "My sister can tell our cups apart by touch. Can you make a pair that fools her?")
    c.gifts.grant("furnaces", "junior", Gift(
        "Ninefold Furnace Body", "constitution", "Revealed in the first kiln trial",
        "Two mature chambers beside the lower field", "Keep a cool scent apart from heat",
        "Prepare two ingredients at once", "Both chambers currently share one feed",
        "Train a second approach to the cool chamber", expressions=("separate fragrance",),
    ), reason="After the firing the scent in the second chamber was still fresh")
    c.channels.set("junior", "cool", Channel(
        "fork", "scent", 2, "Keep the fragrance cool", "independent",
        gifts=("separate fragrance",),
    ), reason="The second chamber has matured")
    c.tell("junior", "commission", "Old Ge",
           "The coal cart is late. I can read the rim if you can keep that last coal bright.")
    return c
