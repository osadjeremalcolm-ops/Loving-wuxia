"""A living spring, its edible crop and a free-ranging spirit beast.

The first survey establishes one standing yield and two future opportunities
to fruit. Future formations compete with cultivators for delivered qi. A return
visit reads the established habitat and the actual stock left there.
"""

from dataclasses import dataclass
from fractions import Fraction
from random import Random

from .background import Ambition, EatShare, Forage, SetRange
from .background_careers import _occupied
from .beasts import Beast, Species
from .ecology import Bloom, Disturbance, Weathering
from .era_scale import DAY
from .harvest import _count
from .identity import Body, Person
from .routines import Routine
from .simulation import After
from .veins import Vein
from .wilds import Ecology, TreasureSource


@dataclass(frozen=True, slots=True)
class _Bed:
    role: str
    activity: str
    grade: str
    unit: str
    ripe: str
    use: str
    loss: str
    animals: tuple[str, str]
    movement: str
    sense: str
    qi: str
    renewal_days: int


_BEDS = {
    "orchard": _Bed(
        "Twin-shadow pear trees", "Pale flowers open under the fallen petals.",
        "Two-shadow pear", "pear", "The fruit casts a second shadow against the light.",
        "Fresh juice holds a fleeting illusion on a glazed surface.",
        "Light passes straight through the empty fruit spurs.",
        ("Painted marten", "Ribbon squirrel"), "Runs upside down under a bough",
        "scent", "Cast a second shadow on wet bark after feeding.", 7),
    "steppe": _Bed(
        "Drum grass", "Hollow stems knock together in the rising wind.",
        "Hoof millet", "head", "The grain heads shake a moment before each footfall.",
        "A layer of whole grain under a floor mat magnifies the tremor of a step.",
        "A long strip of grass stands still even under passing feet.",
        ("Wind hare", "Dust antelope"), "Leaps a full body length above the grass",
        "ground vibration", "Read an approaching footfall through a patch of drum grass.", 3),
    "tidal": _Bed(
        "Salt lantern beds", "Pearls of air bead on the fronds between waves.",
        "Tide bladder", "bladder", "Silver bladders float on strings of red kelp.",
        "A sealed bladder saves one exhalation for a diver.",
        "Red strands trail loose in the foam.",
        ("Shell otter", "Pearl terrapin"), "Paddles a ring around the fronds",
        "water vibration", "Store a spare breath behind the tongue while diving.", 2),
    "kiln": _Bed(
        "Cinder fig roots", "New bark peels from the black rock above the vents.",
        "Coalheart fig", "fig", "A bead of red sap shines through each dark skin.",
        "A dried fig can keep the heart of a small furnace warm overnight.",
        "Cold ash gathers in the hollows where the fruit hung.",
        ("Ash gecko", "Kiln mouse"), "Clambers over the brightest seams of rock",
        "radiant heat", "Bank heat beneath the skin against the cold night.", 9),
    "heights": _Bed(
        "Cloud thistles", "Fine silk stretches from spine to spine over the drop.",
        "Suspended dew", "drop", "Round drops hang just above the silk.",
        "A drop caught in a hollow reed keeps its tip pointing skyward.",
        "The silk lies flat on the stones.",
        ("Pennant swift", "Blue kite"), "Wheels past the rim on a rising current",
        "air pressure", "Right the body in a crosswind with a dew drop at the throat.", 4),
    "forest": _Bed(
        "Weaver fungus", "Threads of green light cross the damp leaf mould.",
        "Knotted veil", "cap", "White caps unfold in the shape of tiny open palms.",
        "The whole veil binds two strips of fresh bark as they grow.",
        "The green filaments fray into loose ends.",
        ("Lantern boar", "Root badger"), "Turns over a sod with its snout",
        "scent", "Seal a narrow cut with a film of green sap.", 6),
    "river": _Bed(
        "River mirrors", "A row of flat leaves turns against the current.",
        "Mirror lotus", "pod", "The pods reflect the sky even in shade.",
        "A crushed pod outlines the edge of a distortion in reflected light.",
        "Silt settles over the vacant stems.",
        ("Reed duck", "Flute goose"), "Dives until only its tail breaks the surface",
        "water vibration", "See bends in reflected light in a patch of still water.", 5),
    "karst": _Bed(
        "Stone milk fungus", "A milky crust grows around the mouths of dripping cracks.",
        "Echo curd", "flake", "Thin flakes shiver in time with falling water.",
        "The flakes hold the pitch of the last note sounded close to them.",
        "Bare limestone breaks the sound into a ragged echo.",
        ("Porcelain bat", "Bell moth"), "Flutters along the limestone ribs",
        "echo", "Repeat a falling drop at exactly its original pitch.", 12),
}


def _resident(c, land, bed, rng, now):
    p = land.prefix
    who, species = p + "/beast", p + "/species"
    kind = rng.choice(bed.animals)
    c.beasts.describe(species, Species(
        kind, bed.grade, bed.sense, bed.movement, "Leeward shelter",
        "Raises young near the spring", "Remembers feeding places after long absences",
        bed.qi, habitat=bed.role))
    c.people.add_person(who, Person(rng.choice(("White Brow", "Long Song", "Quick Rain")),
                                   homes=(land.wild,)),
                        Body(kind, senses=("sight", "hearing", bed.sense), needs=(bed.grade, "rest")),
                        place=land.wild)
    c.longevity.register(who, rng.randint(2, 12), reason="Growth marks on an adult visitor.")
    c.souls.trace(who, who, basis="One independent life around the spring.")
    c.beasts.identify(who, Beast(
        species, "Adult", "Recognises the signs of a ripe crop",
        rng.choice(("Cautious around strangers", "Territorial at feeding time",
                    "Follows the sound of unfamiliar voices")),
        "Returned to the spring after a lean season.", "Feed before the crop fades.",
        "Smoke blowing across the spring", territory=(land.wild,)))
    c.hunts.track(who, land.wild, "resident", habits=(bed.movement,),
                  reason="Tracks at the edge of the spring.")

    # A traveller can get there first. The animal can then seek a new feeding
    # place even though no keeper has ordered it to abandon its range.
    feed = p + "/feed"
    meal = Forage(p + "/source", bed.grade, 1, 3, "Take one ripe portion.",
                  "Leave the last portion in place.", keep=1, weight=1, shelf_life=DAY)
    scout = SetRange("scout", habits=("Searches the margins of the spring",), seeking=True)
    c.background.plan(feed, Ambition(
        who, land.wild, "Find food at the spring.", (meal, scout), target=1),
        first=now + rng.randint(47, 75), reason="The feeding hour draws near.")
    c.simulation.follow(p + "/eat", After(feed, option=0), Ambition(
        who, land.wild, "Eat the gathered portion.",
        (EatShare("activity/" + feed + "/1", bed.grade, 1),), target=1),
        delay=2, reason="Consume the portion before it spoils.")


def seed_wilds(c, land):
    """Establish one surveyed habitat without moving a visitor or advancing time."""
    p, bed = land.prefix, _BEDS[land.biome]
    rng = Random(land.seed + "/wilds")
    now = c.reading(c.atlas.place(land.wild).world)
    habitat, shelter, vein, source = (p + "/" + s for s in ("habitat", "shelter", "vein", "source"))
    # Older, more heavily worked margins have fewer undisturbed fruiting sites.
    count = rng.randint(3, 5) + {"hamlet": 2, "village": 1, "town": 0}[land.size]
    interval = bed.renewal_days * DAY
    seep = rng.choice((
        "The spring rises through a ring of stone bowls, each worn to a different depth.",
        "Water drips from a broken tile marked with an old boundary seal.",
        "The spring vanishes into a hairline crack and reappears six paces away.",
        "Small black snails trace the waterline of the spring in silver.",
    ))
    c.wilds.add(habitat, Ecology(land.wild, bed.role, f"{seep} {bed.activity}", bed.grade))
    c.wilds.add(shelter, Ecology(land.wild, "Spring shelter", "Cover near the feeding ground",
                                 "Seeds carried to new ground", (habitat,)))
    c.wilds.register(source, TreasureSource(
        habitat, bed.unit, "Fed by the spring beneath " + land.wild_name, bed.ripe, bed.use,
        "Leave the last portion to seed the next crop.",
        f"Gatherers from {land.town_name} share the ripe crop and protect the last portion."),
        renewal=interval)
    c.wilds.season(source, bed.grade, count, evidence=bed.ripe)
    capacity = rng.randint(4, 12)
    c.atlas.add_vein(vein, land.wild, Vein(rng.randint(1, capacity), capacity, Fraction(1, 4), 1))
    c.atlas.set_draw(vein, {"spring": Fraction(1, 4)}, reason="The feeding ground draws from the seep.")
    # Clear only the ungathered portion. The final crop stays on the books for
    # the keeper to adjudicate after the two observed cycles.
    c.ecology.schedule(p + "/fall", Weathering(source, bed.grade), first=now + interval * 3 // 4,
                       period=interval, through=now + interval * 2,
                       reason="The old crop falls and leaves fresh seed.")
    c.ecology.schedule(p + "/renewal", Bloom(
        source, bed.grade, count, vein=vein, branch="spring", per_unit=interval // (4 * count)),
        first=now + interval, period=interval, through=now + interval * 2, reason=bed.ripe)
    c.ecology.connect(p + "/exposure", habitat, Disturbance(
        shelter, "Loose cover blows across the empty feeding ground.", duration=DAY),
        lag=9, reason="The shelter loses its anchorage.")
    _resident(c, land, bed, rng, now)


def wild_view(c, land):
    """Visible signs at the site. The caller determines who can observe it."""
    p = land.prefix
    source, habitat, animal = p + "/source", p + "/habitat", p + "/beast"
    lines = [c.wilds.member(habitat).activity]
    stock = c.wilds.history(source)[-1]
    if stock.available(c.wilds.member(habitat).returns):
        lines.append(c.wilds.source(source).maturity)
    else:
        lines.append("The feeding ground has no ripe crop in sight.")
    for member in (habitat, p + "/shelter"):
        lines.extend(c.wilds.pressure(key).sign for key in c.wilds.active(member))
    if animal in c.hunts.living(land.wild, present=True) and not c.turns.travelling(animal):
        kind = c.people.body(animal).form
        article = "An" if kind[0].lower() in "aeiou" else "A"
        species = c.beasts.species(c.beasts.get(animal).species)
        if c.hunts.history(animal)[-1].seeking:
            movement = "searches the edges of the spring"
        elif kind == species.name:
            movement = species.movement.lower()
        else:
            movement = "moves beside the spring"
        lines.append(f"{article} {kind.lower()} {movement}.")
    return " ".join(lines)


def forage(c, land, *, quantity=1, keep=1):
    """A proposed collection, also usable as a background action by other actors."""
    p = land.prefix
    source = p + "/source"
    member = c.wilds.member(c.wilds.source(source).member)
    if member.place != land.wild:
        raise ValueError("use the surveyed feeding ground")
    return Forage(source, member.returns, quantity, 4 * _count(quantity),
                  "Lift a ripe portion clear of its bed.", "Leave the growing bed in place.",
                  keep=keep, shelf_life=DAY, weight=1, sign=_BEDS[land.biome].loss)


def can_gather(c, land, body, *, quantity=1, keep=1):
    """Check present access. Stock and conditions can still change during work."""
    action = forage(c, land, quantity=quantity, keep=keep)
    if c.turns.travelling(body):
        return False
    try:
        c.harvest._present(body, land.wild)
        c.endurance.require(body, "forage", action.method)
    except (KeyError, ValueError):
        return False
    return c.wilds.history(action.source)[-1].available(action.grade) >= quantity + keep


def gather(c, land, body, lot, *, quantity=1, keep=1):
    """Settle an explicitly authorised, already elapsed player gathering interval."""
    action = forage(c, land, quantity=quantity, keep=keep)
    if not can_gather(c, land, body, quantity=quantity, keep=keep):
        raise ValueError("gather only an available portion at this spring")
    owner = c.people.owner(body)
    world = c.atlas.place(land.wild).world
    start = c.reading(world) - action.minutes
    since = max(c.atlas.arrived(body), c.endurance.usable_since(body, "forage", action.method))
    if (start < c.history.reading_at(world, since)
            or start < c.wilds._grade_since[action.source, action.grade]
            or _occupied(c, owner, land.wild, action.minutes)):
        raise ValueError("allow a full interval of gathering at this spring")
    lot = c.harvest._new(lot)
    left = c.wilds.history(action.source)[-1].available(action.grade) - quantity
    if not left and lot in c.wilds._pressures:
        raise ValueError("use a new disturbance record for the last portion")
    c.calendar.add("gather/" + lot, Routine(world, action.method, start, action.minutes,
                                           place=land.wild, participants=(owner,)))
    result = c.wilds.gather(action.source, action.grade, lot, quantity, collector=body,
                            method=action.method, owner=owner, remains=action.remains,
                            shelf_life=action.shelf_life, weight=action.weight)
    if not left:
        c.wilds.disturb(lot, land.prefix + "/habitat", "The last portion was taken.",
                        action.sign, blocks=True)
    return result
