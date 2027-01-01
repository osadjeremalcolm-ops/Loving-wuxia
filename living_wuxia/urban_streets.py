"""Permanent addresses, residents and short walks within a Long Meridian city."""

from dataclasses import dataclass
from random import Random

from .geography import Place, Route
from .identity import Person, Practice
from .origin_peoples import KIN, body
from .personality import Temperament


@dataclass(frozen=True, slots=True)
class Town:
    hub: str
    nation: str
    seed: str
    form: str
    language: str
    motif: str
    size: str

    @property
    def prefix(self):
        return self.hub + "/ward"

    def site(self, name):
        return self.hub if name == "station" else self.prefix + "/" + name


def resident(c, town, key, site, job, *, skill=None, teaching=False, rank=0,
             motives=("work", "family")):
    """A named life occupies a place in the existing population."""
    who, home = town.prefix + "/" + key, town.site(site)
    rng = Random(town.seed + "/residents/" + key)
    surname = rng.choice(("Fu", "Shi", "Hong", "Dong", "Liu", "Ren", "Jia", "Li", "Han",
                          "Chu", "Sun", "Guo", "Lan", "Ye", "Kong", "Ruan", "Zou", "Wen"))
    given = rng.choice(("Rong", "An", "Hui", "Xiu", "Ying", "Zhi", "Fei", "Fen", "Nuo", "Hai",
                        "Han", "Lian", "Qiao", "Mei", "Ning", "Jian", "Yan", "Qin", "Miao"))
    form = town.form if rng.randrange(2) else rng.choice(tuple(KIN))
    kin = KIN[form]
    skill = skill or job
    person = Person(surname + " " + given, homes=(home,), languages=(town.language,),
                    occupations=(job,), familiar_skills=(skill,))
    c.people.add_person(who, person, body(dict(people=form, appearance=rng.choice(kin.appearances))),
                        place=home, reason="Resident of the street.")
    c.longevity.register(who, rng.randint(kin.teacher if teaching else kin.adult, kin.elder),
                         reason="At registration.")
    c.souls.trace(who, who, basis="One independent life.")
    c.personality.set(who, Temperament(motives), reason="Terms of the household register.")
    c.people.set_practice(who, skill, Practice(True, teaching=teaching, available=True),
                          reason="Local occupation.")
    if rank:
        c.progression.establish(who, rank, functions=(skill,), basis="Witnessed before taking office.")
    else:
        c.progression.establish(who, 0, basis="No attested realm on the street roll.")
    return who


# The public map distinguishes residential, trading and teaching streets.
# The bank is a surveyed plot until a working arcade is certified.
LANES = {"quay": ("inn", "homes", "stage"),
         "bazaar": ("auction", "alley", "watch"),
         "terrace": ("guild", "compound", "hall")}
SITES = (*LANES, "bank", *(k for group in LANES.values() for k in group))
MOVES = ("streets", "station", *SITES)
_THEMES = {
    "Salt": ("Shipwrights patch the embankment with hulls drawn up from the tide.",
             "Merchants weigh the wind with strings of old sailcloth.",
             "White grains of salt mark out the lines of a practice court."),
    "Apricot": ("A line of blossom runs from the water steps to the highest roof.",
                "The cloth stalls sell sleeves dyed with last year's stones.",
                "One tree has a branch grafted by every graduating class."),
    "Star": ("A drowned observatory keeps time with the rising water.",
             "A hundred empty brass bowls catch the first light of the stars.",
             "The stairs have been cut to match the sweep of the winter sky."),
    "Cicada": ("Every mooring post has a tiny jade shell nailed to it.",
               "The sellers call out in the silences between insect songs.",
               "A wall of hollow bamboo turns the wind into the hum of summer."),
    "Ember": ("Warm water trickles down from the glassworks in clay pipes.",
              "Each night the stallholders bank the same fire in a different stove.",
              "Black tiles hold the heat of the training yard long after sunset."),
    "Paper": ("At dawn the river is white with letters folded into boats.",
              "Customers leave little paper figures to keep their place in line.",
              "The names on the gates are written on discarded examination scripts."),
}
_LOCALES = {
    "quay": ("Quay", "Landing", "Water Steps"),
    "bazaar": ("Bazaar", "Weighhouse Street", "Exchange"),
    "terrace": ("Terrace", "Scholars' Rise", "Upper Walk"),
    "inn": ("Half Moon Inn", "Resting Oar", "Second Bowl"),
    "homes": ("Swallow Court", "Rear Courtyards", "Families' Row"),
    "stage": ("Ballad Steps", "Puppet Square", "Three Strings Theatre"),
    "auction": ("Stone Exchange", "Nine Lamps Auction", "Hall of Bids"),
    "alley": ("Needle Lane", "Umbrella Lane", "Shaded Cut"),
    "watch": ("Seal Office", "Watch House", "Inspectors' Gate"),
    "guild": ("Trades Court", "Apprentices' Alley", "Guild Arcade"),
    "compound": ("Outer Compound", "Lineage Gate", "Readers' Garden"),
    "hall": ("Teaching Court", "Practice Hall", "Quiet Yard"),
    "bank": ("Arcade", "Covered Walk", "River Gallery"),
}
_SIGNS = {
    "inn": "Steam clouds the menu board. A second tally lists rooms upstairs.",
    "homes": "Brass key plates hang beside the household register.",
    "stage": "A circle of benches faces the boards. A table near the front is set for two.",
    "auction": "The auction clerk tests spirit stones in a cradle of black iron.",
    "alley": "An awning hangs inside out above two faded certificates.",
    "watch": "A clerk keeps separate books for complaints and proven claims.",
    "guild": "Tools hang in order from the simplest repair to the most exacting.",
    "compound": "A reader checks the seals of those who ask to take a lesson.",
    "hall": "From the courtyard you can hear a slow count repeated over and over.",
    "bank": "The water steps lead to a long line of shuttered stalls.",
}


def generate(realm, hub):
    size = {realm.city: "city", realm.seat: "seat", realm.metropolis: "metropolis"}[hub]
    # Draw without replacement in geographical order, including unvisited cities.
    # The order of the player's visits cannot alter the character of the next ward.
    themes = list(_THEMES)
    for tier in ("city", "seat", "metropolis"):
        seed = realm.seed + "/streets/" + tier
        motif = themes.pop(Random(seed).randrange(len(themes)))
        if tier == size:
            return Town(hub, realm.prefix, seed, realm.form, realm.language, motif, size)


def parent(name):
    return next((district for district, venues in LANES.items() if name in venues), "station")


def route_id(town, origin, destination):
    return f"{town.prefix}/walk/{origin}/{destination}"


def streets(town):
    # In a metropolis these are neighbouring blocks of one landing district.
    scale = {"city": 0, "seat": 1, "metropolis": 2}[town.size]
    for a, b, minutes in (
        ("station", "quay", 4), ("quay", "bazaar", 6), ("bazaar", "terrace", 7),
        ("quay", "bank", 2), ("bank", "terrace", 2),
        *((district, site, i + 2) for district, sites in LANES.items()
          for i, site in enumerate(sites)),
    ):
        for src, dest in ((a, b), (b, a)):
            key = route_id(town, src, dest)
            yield key, Route(town.site(src), town.site(dest), duration=minutes + scale,
                             capacity=8, description="Public footway")


def lay_out(c, town):
    rng = Random(town.seed + "/streets")
    details = {**_SIGNS, **dict(zip(LANES, _THEMES[town.motif]))}
    for code in SITES:
        name = town.motif + " " + rng.choice(_LOCALES[code])
        c.atlas.add_place(town.site(code), Place("sky", name, parent=town.site(parent(code)),
                                                 description=details[code]))
    for key, route in streets(town):
        c.atlas.add_route(key, route)
