"""A natal cultivation lineage can span many independent working households."""

from dataclasses import dataclass, replace
from random import Random

from .identity import Community, Person, Practice
from .institutions import Institution
from .legacies import Legacy
from .martial import Art
from .organisation_scale import organisation_bands
from .organisations import MemberGroup
from .origin_peoples import KIN, body
from .origin_regions import REGIONS
from .personality import Temperament
from .reserves import Reserve


CLAN = "birth-clan"
PARENT = "clan-parent"
MANUAL = CLAN + "/manual"
FORM = CLAN + "/form"
OUTER, INNER = "outer leaf", "inner leaf"


@dataclass(frozen=True, slots=True)
class _Tradition:
    art: Art
    equipment: str
    question: str
    binding: str
    duty: str


_LINES = {
    "quince": _Tradition(Art(
        "The Returning Weight", "Divert a pull without disturbing the load beside it.",
        "Yield until the cord goes slack, then guide the returning weight sideways.",
        "Move with the first swing and turn just before the line tightens.",
        "Shift one hanging weight without setting the second one swinging.",
        "The second cord hangs straight through a complete return.",
        "A concealed change of load can spoil the timing."),
        "hangs two small weights from the same crossbar.",
        "can you move the first weight without waking the second?",
        "Two leaves stitched with a weight cord.",
        "Replace a frayed practice cord before the next family lesson."),
    "basin": _Tradition(Art(
        "The Quiet Remount", "Check a sudden pull without a hard stop.",
        "Turn the pull across a loop of felt.", "Give the loop back a little at a time.",
        "Catch a rolling spool inside a loose rein before it touches the brass stud.",
        "The spool stops without snapping the rein taut.", "Wet felt grips too soon."),
        "unrolls a felt track. A brass stud at the end bears a dozen dents.",
        "want to try stopping the spool before I hear the brass ring?",
        "Two hide leaves laced with horsehair.",
        "Brush the grit out of the felt before rolling it up."),
    "crown": _Tradition(Art(
        "Pearl in the Ebb", "Cross an opposing current with a single push.",
        "Borrow the returning wave.", "Slip across the seam when the foam parts.",
        "Send a floating pearl through the arch as the tide turns.",
        "The pearl crosses without striking either pillar.", "Still water gives no return."),
        "tips a tray of water. A pearl of white cork circles a tiny coral arch.",
        "shall we see if you can send the pearl through on the ebb?",
        "Two waxed leaves under a shell clasp.",
        "Rinse the salt off the coral arch after practice."),
    "roof": _Tradition(Art(
        "Cinder Screen", "Deflect a gust away from a fragile flame.",
        "Split the draught around a curved tile.", "Turn the tile as the shutters lift.",
        "Keep an ash circle intact when the vent opens.",
        "The circle holds through the first gust.", "A second vent can reverse the draught."),
        "draws a ring in grey ash and props a curved tile beside the rattling vent.",
        "will you try to keep that ring whole when I lift the shutter?",
        "Two clay leaves joined by bronze rings.",
        "Check the practice tile for cracks before the shutters open."),
    "tables": _Tradition(Art(
        "Cupfall", "Catch a falling load without breaking its tether.",
        "Yield along the ribbon.", "Follow the cup down and carry it into an arc.",
        "Stop a falling cup above the padded floor without tearing its ribbon.",
        "The cup hangs clear and the ribbon stays whole.", "A snag can break the ribbon."),
        "hangs a red cup above a straw mat. Its paper ribbon flutters in the crosswind.",
        "would you like to try catching the cup by that ribbon?",
        "Two reed leaves bound with the first cup ribbon.",
        "Replace torn ribbons in the practice gallery."),
    "grove": _Tradition(Art(
        "The Listening Root", "Locate a moving source through connected timber.",
        "Trace vibrations through a branching board.", "Turn toward the last clear pulse.",
        "Find the path of a seed rolling under three cedar boards.",
        "The turn matches the seed before it emerges.", "A loose joint throws a false echo."),
        "rolls a seed under three cedar boards. A soft click runs along the grain.",
        "care to tell me which board the seed will come out under?",
        "Two bark leaves sewn with flax.",
        "Check the joints between the sounding boards before practice."),
}


def lesson(p, parent):
    line = _LINES[p["origin"]]
    where = " beside the cords" if p["origin"] == "quince" else ""
    description = (f"Your parent, {parent}, {line.equipment} "
                   f"The outer leaf of {line.art.name} lies open{where}. "
                   "The inner leaf is still tied shut.")
    return description, f"{p['address']}, {line.question}"


def _parent(c, p, art):
    """The local roll determines the named relative. The player's talents stay independent."""
    kin = KIN[p["people"]]
    rng = Random(f"parent/{p['origin']}/{p['clan']}/{p['name']}")
    names = tuple(name for name in REGIONS[p["origin"]].names if name != p["name"])
    name = rng.choice(names)
    role = rng.choice(("cord maker", "hall instructor", "caravan guard"))
    age = int(p["age"]) + rng.randint(kin.adult, kin.teacher + 5)
    rank = rng.choice((1, 2, 2, 3))
    person = Person(name, homes=("home",), communities=("locals", CLAN), households=(CLAN,),
                    languages=(p["language"],), ancestry=(kin.name, p["clan"]),
                    occupations=(role,), familiar_skills=(art.name,))
    form = body(dict(people=p["people"], appearance=rng.choice(kin.appearances)))
    reason = "The local branch records the birth parent and their practice at home."
    c.people.add_person(PARENT, person, form, place="home", reason=reason)
    c.longevity.register(PARENT, age, reason=reason)
    c.souls.trace(PARENT, PARENT, basis=reason)
    priorities = rng.choice((("family", "teaching"), ("craft", "family")))
    c.personality.set(PARENT, Temperament(priorities), reason=reason)
    c.relationships.follow(PARENT)
    c.people.set_practice(PARENT, art.name, Practice(True, teaching=True, available=True),
                          reason="Can teach the first exercise to members of this branch.")
    c.progression.establish(PARENT, rank, functions=(art.name,),
                            basis="The branch witnessed the parent's independent demonstration.")
    c.reserves.set(PARENT, "stamina", Reserve(16, 16, 2), reason="Rested before the first lesson.")
    if rank == 3:
        c.reserves.set(PARENT, "qi", Reserve(2, 3, 1, centre=kin.centre),
                       reason="A retained current after the morning circuit.")
    return name, role


def _manual(c, name, keeper, line):
    """A reading licence leaves practice, comprehension and teaching to later play."""
    art = line.art
    c.martial.teach(FORM, art, origin=name)
    c.martial.demonstrate(PARENT, FORM, art.strength, level="Skilled")
    c.legacies.preserve(MANUAL, Legacy(
        art.name, name, art.purpose, art.drill,
        "Branch kin", "The household register", line.binding,
        (OUTER, INNER)), place="home")
    for who, parts in ((PARENT, (OUTER, INNER)), ("player", (OUTER,))):
        for part in parts:
            c.legacies.access(MANUAL, who, part, granted=True, by=keeper,
                              reason="Access entered in the local branch register.")


def establish(c, p):
    """Materialise an existing lineage before the first scene, without advancing a clock."""
    name, count = p["clan"], int(p["clan_size"])
    if count < 2:
        raise ValueError("the family register must include the parent and child")
    keeper = PARENT if count == 2 else "elder"
    line = _LINES[p["origin"]]
    art = line.art
    custom = "Learners care for the equipment they practise with."
    support = "A share of the carrying fees from each branch."
    c.people.add_community(CLAN, Community(
        name, languages=(p["language"],), places=("home", "region"), sustenance=support,
        customs=(custom,), households="The birth register links separately governed hearths.",
        institutions=(CLAN,), learning=art.name), reason="The branch keeps the local register.")
    parent, role = _parent(c, p, art)
    evidence = f"The original birth entry names {parent} as a parent of {p['name']}."
    player = c.people.person("player")
    c.people.revise_person("player", replace(
        player, households=(*player.households, CLAN), communities=(*player.communities, CLAN),
        ancestry=(*player.ancestry, name)), reason=evidence)
    c.lineages.record("player", (PARENT,), reason=evidence)
    c.households.recognise(CLAN, PARENT, "player", "birth parent", evidence=evidence)
    c.institutions.found(CLAN, Institution(
        name, "clan", "home", "Pass on the family exercise.", support, "Registered branches",
        custom, teaching=art.name, community=CLAN), founder=keeper, powers=("appoint", "spend"),
        reason="The keeper constituted the local branch register.")
    c.institutions.grant(CLAN, PARENT, role, by=keeper, powers=("teach",),
                         reason="The branch accepts a demonstration of the family form.")
    c.institutions.grant(CLAN, "player", "registered kin", by=keeper, duties=(line.duty,),
                         powers=("consult the birth register",), reason=evidence)
    c.households.divide(CLAN, {"ancestral seal": keeper, "legacy/" + MANUAL: PARENT},
                        evidence="The keeper holds the seal and the instructor keeps the manual.")
    # Named records already contribute to the roll. Distant kin are not
    # additional residents of the starting district or a force present at the gate.
    other = count - len(c.institutions.members(CLAN))
    pupils, guides = other // 8, other // 40
    groups = (("branch kin", 0, other - pupils - guides), ("pupils", 1, pupils),
              ("instructors", 2, guides))
    c.organisations.census(CLAN, tuple(MemberGroup(role, rank, n, "region")
                                       for role, rank, n in groups if n),
                           source="Regional register excluding named residents.")
    _manual(c, name, keeper, line)
    bands = organisation_bands("clan", count)
    scale = f"{bands[-1].name} · " if bands else ""
    return {
        "Family · Birth clan": f"{name} · {scale}{count:,} registered across the branches.",
        "Family · Parent": f"{parent}, {role} and teacher of {art.name}.",
        "Household rights · Clan": "You may consult the birth register and read the outer leaf "
                                   f"of {art.name} at home.",
        "Home duties · Clan": line.duty,
    }
