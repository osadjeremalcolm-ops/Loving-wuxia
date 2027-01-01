"""Scale VI estimates of reach, sensing and authority for a suitable technique.

Each band describes how far different exponents might reach. A shorter
distance than its low end is still in range. Checking the geometry conveys
no information to a character and never establishes a hit, a law or a ward.
"""

from dataclasses import dataclass
from fractions import Fraction

from .realms import realm
from .routes import minutes


@dataclass(frozen=True, slots=True)
class ReachCheck:
    """Coverage of a circular target at each end of the chosen range band."""

    nearest_m: Fraction
    farthest_m: Fraction
    at_low: str
    at_high: str


@dataclass(frozen=True, slots=True)
class Reach:
    rank: int
    attack_m: tuple[int, int] | None
    detail_m: tuple[int, int] | None
    detection_m: int | None
    domain_m: tuple[int, int] | None
    prepared_m: tuple[int, int] | None
    defence: str
    strike: str
    exceptional: str
    authority: str
    guidance: str

    @property
    def impact_m(self) -> tuple[int, int]:
        """Radius of physical disruption for a broad release on unprotected terrain."""
        if self.rank > len(_IMPACT):
            low = _IMPACT[-1][0] * 10 ** (self.rank - len(_IMPACT))
            return low, 10 * low
        return _IMPACT[self.rank - 1]

    def band(self, kind: str) -> tuple[int, int] | None:
        """Return ordinary limits in metres, or None where a limit needs evidence."""
        match kind:
            case "attack":
                return self.attack_m
            case "impact":
                return self.impact_m
            case "detail":
                return self.detail_m
            case "detection":
                return None if self.detection_m is None else (self.detection_m, self.detection_m)
            case "domain":
                return self.domain_m
            case "prepared":
                return self.prepared_m
            case _:
                raise ValueError("choose attack, impact, detail, detection, domain or prepared")

    def assess(self, kind, distance_m, *, radius_m=0, limit_m=None) -> ReachCheck:
        """Compare a point or disk with the reference band or a specific art's reach.

        Measure the centre from the origin. A tangent touches only part of a
        nonzero target. Distances here assume a common space and an open path.
        """
        band = self.band(kind)
        centre = minutes(distance_m, "distance in metres")
        radius = minutes(radius_m, "target radius in metres")
        near = max(Fraction(0), centre - radius)
        far = centre + radius
        if limit_m is not None:
            limit = minutes(limit_m, "established reach in metres")
            band = limit, limit

        def coverage(limit):
            if far <= limit:
                return "full"
            return "partial" if near <= limit else "outside"

        if band is None:
            return ReachCheck(near, far, "unknown", "unknown")
        return ReachCheck(near, far, coverage(band[0]), coverage(band[1]))


def _km(low, high):
    return low * 1_000, high * 1_000


# Physical footprint of one broad release, in metres. A directed strike can
# concentrate the same work at a point. This band neither creates an area
# attack nor establishes that the attacker can reach or destroy a given place.
_IMPACT = (
    (1, 2), (1, 5), (5, 15), (15, 50), (50, 200), (200, 500), (500, 2_000),
    _km(2, 10), _km(10, 50), _km(50, 200), _km(200, 500), _km(500, 2_000),
    _km(2_000, 10_000), _km(10_000, 50_000), _km(50_000, 200_000), _km(200_000, 2_000_000),
)


# A single detection figure covers an exceptional disturbance. Examining a
# chosen place in detail and projecting power there are separate questions.
REACH = (
    Reach(
        1, (0, 0), None, None, None, None,
        "Resist falls and blunt force. Ordinary weapons can still wound.",
        "Break timber, doors or masonry.",
        "Collapse a small structure.",
        "Control footing, balance and the immediate surroundings.",
        "Contact requires a physical path. Establish what the sharpened senses can detect.",
    ),
    Reach(
        2, (1, 5), (3, 10), 30, None, None,
        "Reinforce the body or redirect a blow.",
        "Shatter stone, reinforced walls or heavy weapons.",
        "Bring down a substantial building.",
        "Carry force through surfaces and along a path of movement.",
        "Check where the current leaves the body and what conducts it.",
    ),
    Reach(
        3, (10, 50), (20, 100), 500, None, None,
        "Coat the body in qi against incoming projectiles.",
        "Breach a fortified gate or devastate a courtyard.",
        "Destroy a fortified compound.",
        "Move nearby objects or elements through qi.",
        "Sensing the gate shake may give no view of the courtyard behind it.",
    ),
    Reach(
        4, (100, 500), (200, 1_000), 5_000, (5, 30), (100, 500),
        "Combine bodily reinforcement with a barrier.",
        "Demolish buildings or fortifications.",
        "Devastate several streets or a small fortress.",
        "Hold a protective field, fly or sustain an external influence.",
        "A ward can cover one cart while its outer warning threads span the road.",
    ),
    Reach(
        5, (500, 2_000), _km(1, 5), 25_000, (20, 100), _km(1, 5),
        "Absorb force through a cultivated defensive principle.",
        "Destroy substantial fortifications.",
        "Devastate a settlement or large fortress.",
        "Sustain the first persistent internal relationship.",
        "Establish how the seed expresses its particular quality outside the body.",
    ),
    Reach(
        6, _km(2, 10), _km(5, 20), 100_000, (100, 500), _km(5, 20),
        "Redirect or distribute an incoming attack.",
        "Devastate a town district or military formation.",
        "Destroy a town or small city.",
        "Maintain a genuine internal space with specialised connections.",
        "Check the passage between internal space and the place of release.",
    ),
    Reach(
        7, _km(10, 50), _km(20, 100), 500_000, (500, 2_000), _km(20, 100),
        "Use several defensive environments.",
        "Ruin a city or fracture a hill.",
        "Destroy a large city or small mountain.",
        "Connect different internal environments.",
        "Follow the route between environments and establish which links are intact.",
    ),
    Reach(
        8, _km(50, 200), _km(100, 500), 2_500_000, _km(1, 10), _km(100, 500),
        "Maintain persistent barriers and reconstructive circulation.",
        "Shatter mountain peaks or extensive fortifications.",
        "Destroy a mountain or devastate a metropolitan region.",
        "Support extensive internal systems and external works.",
        "Locate the source of renewal for each distant installation.",
    ),
    Reach(
        9, _km(200, 1_000), _km(500, 2_000), None, _km(5, 50), _km(500, 2_000),
        "Coordinate an independent defensive response.",
        "Devastate a mountain valley or large territory.",
        "Destroy multiple mountains or a major mountain region.",
        "Delegate environmental responses to the awakened spirit.",
        "Establish the spirit's means and actual range for detecting a disturbance.",
    ),
    Reach(
        10, _km(2_000, 10_000), _km(2_000, 10_000), 250_000_000,
        _km(10, 100), _km(2_000, 10_000),
        "Defend through a particular cultivated law.",
        "Reshape extensive landscapes.",
        "Devastate a province or a regional mountain system.",
        "Establish a genuine law.",
        "Specify the conditions under which the law operates.",
    ),
    Reach(
        11, _km(5_000, 20_000), _km(10_000, 50_000), 250_000_000,
        _km(50, 500), _km(10_000, 50_000),
        "Change the conditions a hostile technique requires.",
        "Overwhelm an extensive territory through external laws.",
        "Ruin a substantial kingdom.",
        "Extend personal law into external territory.",
        "Distinguish a concentrated domain from its outer prepared works.",
    ),
    Reach(
        12, _km(20_000, 100_000), _km(50_000, 200_000), 1_000_000_000,
        _km(200, 2_000), _km(50_000, 200_000),
        "Manifest protective terrain and barriers.",
        "Manifest mountains, seas or destructive internal phenomena.",
        "Devastate multiple kingdoms or a major geographical region.",
        "Manifest features of the Inner World externally.",
        "Identify what holds the terrain in place when attention moves elsewhere.",
    ),
    Reach(
        13, _km(100_000, 500_000), _km(200_000, 1_000_000), 5_000_000_000,
        _km(1_000, 10_000), _km(200_000, 2_000_000),
        "Keep defensive systems renewing themselves.",
        "Set a self-sustaining regional catastrophe in motion.",
        "Transform or devastate an enormous continental region.",
        "Establish a self-renewing external environment.",
        "Separate the first disturbance from consequences spreading under their own power.",
    ),
    Reach(
        14, _km(500_000, 2_000_000), _km(1_000_000, 5_000_000), None,
        _km(5_000, 50_000), None,
        "Isolate a catastrophe within an independent world.",
        "Fracture continental territories through world power.",
        "Destroy smaller continents or destabilise a minor world.",
        "Maintain an independent world.",
        "Prepared influence can span continental territories. Major disturbances can register worldwide.",
    ),
    Reach(
        15, _km(2_000_000, 10_000_000), _km(5_000_000, 20_000_000), None,
        _km(20_000, 200_000), None,
        "Distribute a catastrophe among compatible environments.",
        "Destroy extensive continental systems.",
        "Destroy an independent Lesser World.",
        "Coordinate multiple environments and laws.",
        "Multiple continents can share a prepared work. Detection may follow interworld disturbances.",
    ),
    Reach(
        16, None, None, None, None, None,
        "Draw protection from a bonded world.",
        "Manipulate a world's foundations within established authority.",
        "Destroy, preserve or fundamentally transform a world.",
        "Exercise authority through a world bond.",
        "Direct attacks follow established connections. Examine the bonded world, detect "
        "disturbances through linked worlds and establish the local combat radius separately.",
    ),
    Reach(
        17, None, None, None, None, None,
        "Protect what the cultivated principle sustains.",
        "Extend a developed principle across worlds.",
        "Devastate multiple connected worlds or stellar systems.",
        "Carry a particular Dao across realities.",
        "Trace attacks and perception through expressions of the Dao across worlds. "
        "A disturbance can register across a world cluster where that Dao reaches.",
    ),
    Reach(
        18, None, None, None, None, None,
        "Transform the laws underlying an attack.",
        "Change fundamental relationships between laws.",
        "Destroy numerous worlds or destabilise a Star Sea.",
        "Create new governing relationships.",
        "Trace cosmological connections and governing principles. Prepared influence may span "
        "cosmic territories and a disruption may register across a Star Sea or beyond.",
    ),
    Reach(
        19, None, None, None, None, None,
        "Preserve continuity through physical destruction.",
        "Sustain existence through cosmic destruction.",
        "Devastate or reconstruct universal structures with suitable authority.",
        "Continue when conventional supports collapse.",
        "Establish the particular means of cosmic action and perception. An internal creation "
        "may span a universe. Detection can extend between universes.",
    ),
    Reach(
        20, None, None, None, None, None,
        "Outlast an attack that depends on an overcome condition.",
        "Operate beyond a specific fundamental condition of reality.",
        "Create, destroy or transform realities and potentially entire multiverses.",
        "Transcend a named condition and establish what still binds the practitioner.",
        "Define access separately for each affected reality. Multiple independent realities "
        "may be within the reach of a prepared work.",
    ),
    Reach(
        21, None, None, None, None, None,
        "Share one defence between attuned anchors.",
        "Carry the edge of a cut to its paired mark.",
        "Hold a crossing open between two collapsing orders.",
        "Give a named law a second place of operation.",
        "The thread can report a broken seal while concealing the hand that broke it.",
    ),
    Reach(
        22, None, None, None, None, None,
        "Route a ward around the loss of a star.",
        "Turn a pursuer's binding back through a surviving branch.",
        "Isolate a hostile node while its cluster continues to exchange supplies.",
        "Keep an exchange intact through a change of route.",
        "Confirm signals at each branch. A delayed echo can imitate a second attack.",
    ),
    Reach(
        23, None, None, None, None, None,
        "Spread a surge across the safe channels of a Star Sea.",
        "Divert the stellar current feeding a siege.",
        "Turn a migration of stars away from several inhabited clusters.",
        "Govern the distribution and return of a shared tide.",
        "A disturbance travels with the current. Establish what upstream observers learn.",
    ),
    Reach(
        24, None, None, None, None, None,
        "Synchronise a ward across Star Seas with different clocks.",
        "Break the timing of a volley from several histories.",
        "Coordinate the simultaneous release of a seal held across many Star Seas.",
        "Maintain a common reference while local rates change.",
        "A precise date for a distant explosion still needs a report of the explosion.",
    ),
    Reach(
        25, None, None, None, None, None,
        "Shelter named lives under a universal exception.",
        "Withdraw a hostile fleet's right of transit at the boundary.",
        "Exclude a propagating calamity from the participating orders of a universe.",
        "Enforce a bounded exception across Star Seas.",
        "Map exemptions and jurisdictions. Unconnected sanctuaries can remain unseen.",
    ),
    Reach(
        26, None, None, None, None, None,
        "Preserve a defence in a universe where its original form cannot exist.",
        "Follow a hostile covenant into its translated form and invoke its release.",
        "Carry a quarantine between universes governed by incompatible laws.",
        "Preserve a chosen invariant through translation and return.",
        "Check which features a translated warning can still convey.",
    ),
    Reach(
        27, None, None, None, None, None,
        "Shelter a witnessed continuity through the end of an order.",
        "Sever the means by which a pursuing curse enters the next cycle.",
        "Carry a sanctuary through dissolution into a new cosmic age.",
        "Distinguish what was carried forward from what was born anew.",
        "Trace the surviving witnesses. An intact record may describe a lost person.",
    ),
    Reach(
        28, None, None, None, None, None,
        "Pass a threatened host into the keeping of another multiverse.",
        "Intercept an invasion at a dependent relay.",
        "Preserve a chain of refuge despite the loss of a multiverse between shores.",
        "Relay exchanges across independent creations.",
        "Identify the reporting shore and every handover between observer and recipient.",
    ),
    Reach(
        29, None, None, None, None, None,
        "Hold a pocket of sequence in the Unformed Expanse.",
        "Bind an invading force to the first distinction inside the seed.",
        "Give a stranded creation a place where cause can again precede effect.",
        "Sustain the first repeatable relation in an unformed region.",
        "A reliable observation inside the seed ends where its order fails.",
    ),
    Reach(
        30, None, None, None, None, None,
        "Give a threatened heaven its own independent means of renewal.",
        "Cut off a captor's power over a dependent creation by making it self-sustaining.",
        "Found a lineage of realities whose descendants can originate further heavens.",
        "Make an order capable of surviving and reproducing beyond its founder.",
        "An independent descendant may deny even the founder knowledge of its past.",
    ),
)


def reach(rank: int | str) -> Reach:
    """Look up a realm by rank or its exact common name."""
    return REACH[realm(rank).rank - 1]
