"""Optional III.15 example. Only the guides and their pupils are registered."""

from .chronicle import Chronicle
from .geography import Place, Route
from .identity import Body, Community, Person, Practice

SKILL = "herd-call"
_DAY = 24 * 60
_MORNING = 8 * 60

# Home, valley name, three delegates, other guides working close to home.
_DELEGATIONS = (
    ("tea", "Tea Mist", ("Wu Lan", "He Jun", "An Yu"), ("Cao Ming",)),
    ("pears", "White Pear", ("Qin Su", "Luo Mei", "Tang Bei"), ("An Hua",)),
    ("stone", "Singing Stone", ("Xie Ning", "Su Rong", "Qi Lu"), ("He Yang",)),
    ("ash", "Red Ash", ("Yan Ai", "Fu Shun", "Yu Xi"), ("Ma Wen",)),
    ("ponds", "Seven Ponds", ("Li Su", "Nie Jun", "Ke An"), ("Yu Jin", "Tao Si")),
)
_PUPILS = {
    "Wu Lan": "Fan Xin", "He Jun": "Xue Tong", "Qin Su": "Pei An",
    "Xie Ning": "Li Ni", "Yan Ai": "Wen Shu", "Li Su": "Lei Tao",
}
_GUESTS = ("Suri", "Ada", "Kemi")


def _register(c, name, home, here, practice, community="reed-singers"):
    person = Person(name, homes=(home,), communities=(community,),
                    occupations=("Herd caller",))
    c.people.add_person(name, person, Body("Human", senses=("hearing", "sight")), place=here)
    c.people.set_practice(name, SKILL, practice, reason="Opening roll of the gathering")


def six_valleys() -> Chronicle:
    """At 08:00 two free guides could reach the frost herd at 08:30 and 09:15."""
    c = Chronicle()
    c.add_world("sky", reading=_MORNING)
    atlas = c.atlas
    atlas.add_place("valleys", Place("sky", "Six Valleys"))
    for home, title, _, _ in _DELEGATIONS:
        atlas.add_place(home, Place("sky", title, parent="valleys"))
    atlas.add_place("rehearsal", Place(
        "sky", "The Bowl of Voices", parent="stone",
        description="Children float paper antlers on the pond to test the lowest calls.",
    ))
    atlas.add_place("frost", Place("sky", "Frost Gorge", parent="valleys"))
    atlas.add_place("herd", Place(
        "sky", "The Lower Ford", parent="frost",
        description="A skin of ice has trapped the herd's reflection on the wrong bank.",
    ))
    atlas.add_place("plateau", Place("sky", "The High Pastures"))
    c.people.add_community("reed-singers", Community(
        "Reed Singers", places=("valleys",),
        learning="Pupils learn to untie a herd from its reflection, one voice at a time.",
        customs=("At the feast, apprentices imitate their teachers' first mistakes.",),
    ), reason="The valleys share a tradition of guiding the migration")

    for home, _, delegates, working in _DELEGATIONS:
        for name in delegates:
            practice = Practice(True, travelling=True, teaching=name in _PUPILS,
                                notes="Committed to the rehearsal.")
            _register(c, name, home, "rehearsal", practice)
            if name in _PUPILS:
                _register(c, _PUPILS[name], home, "rehearsal",
                          Practice(False, notes=f"Learning the calls from {name}."))
        for name in working:
            _register(c, name, home, home,
                      Practice(True, travelling=True, notes="Guiding another herd."))

    for name, home, title, walk, free in (
        ("Zhu Fen", "mill", "Ice Mill", 10, False),
        ("Lin Yue", "spring", "Warm Spring", 30, True),
        ("Gu Ran", "orchard", "Snow Pear Orchard", 75, True),
    ):
        atlas.add_place(home, Place("sky", title, parent="frost"))
        atlas.add_route(f"{home}-trail", Route(home, "herd", duration=walk))
        duty = "Ready to go." if free else "Holding a calf's reflection until its dam returns."
        _register(c, name, home, home, Practice(True, travelling=True, available=free,
                                              notes=duty))
    return c


def next_feast(c: Chronicle) -> None:
    """Play one optional year from the initial scene, ending with the guests' arrival."""
    if c.reading("sky") != _MORNING:
        raise ValueError("start this example at the first rehearsal")
    c.advance(c.reference_duration("sky", 365 * _DAY))
    for name, home in (("Wu Lan", "tea"), ("Qin Su", "pears")):
        c.atlas.locate(name, home, reason="Now teaching from home")
        c.people.set_practice(name, SKILL, Practice(True, teaching=True),
                              reason="Retired from travelling after the last migration")
    c.people.set_practice("Fan Xin", SKILL, Practice(True, travelling=True),
                          reason="Independently guided the spring crossing")
    c.people.add_community("high-singers", Community(
        "Singers of the High Pastures", places=("plateau",),
        learning="The highlanders pass the call from ridge to ridge.",
    ), reason="The plateau sent guests to the feast")
    for name in _GUESTS:
        _register(c, name, "plateau", "rehearsal",
                  Practice(True, travelling=True, notes="Visiting for one week."),
                  community="high-singers")


def end_feast(c: Chronicle) -> None:
    """Close the example one local week later. Visiting expertise goes home."""
    if c.reading("sky") != _MORNING + 365 * _DAY:
        raise ValueError("run next_feast first")
    c.advance(c.reference_duration("sky", 7 * _DAY))
    for name in _GUESTS:
        c.atlas.locate(name, "plateau", reason="Returned to the high pastures")
