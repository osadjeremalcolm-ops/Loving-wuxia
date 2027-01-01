"""Scale VI. Reference loads and movement under favourable conditions.

Use local time for both motion and response. A flight example describes a
trained method. The keeper still establishes access, a route and its costs.
"""

from dataclasses import dataclass, replace
from fractions import Fraction

from .realms import realm
from .routes import minutes


@dataclass(frozen=True, slots=True)
class Kinetics:
    """The two lifting bands express supported mass in kilograms at ordinary gravity."""

    rank: int
    lift_kg: tuple[int, int]
    reinforced_kg: tuple[int, int]
    sustained_kmh: int
    burst_kmh: int
    reaction_us: int | Fraction
    flight: str
    guidance: str = ""


def _tonnes(low, high):
    return low * 1_000, high * 1_000


# Historical encounters committed their local clock to these reference speeds.
# They retain their timing after loading, even inside a mixed-version campaign.
_HISTORICAL = (
    Kinetics(1, (300, 500), (500, 800), 12, 55, 90_000,
             "Extraordinary jumps and acrobatics."),
    Kinetics(2, (800, 1_500), (2_000, 4_000), 22, 100, 50_000,
             "Wall running, accelerated leaps and controlled descents."),
    Kinetics(3, _tonnes(2, 5), _tonnes(8, 15), 36, 180, 25_000,
             "Steps on water or air, brief suspension and assisted flight."),
    Kinetics(4, _tonnes(8, 20), _tonnes(40, 100), 80, 400, 12_000,
             "Reliable flight on a sword or another suitable artefact."),
    Kinetics(5, _tonnes(30, 80), _tonnes(150, 500), 180, 900, 5_000,
             "Independent flight."),
    Kinetics(6, _tonnes(100, 300), _tonnes(1_000, 3_000), 400, 2_000, 2_000,
             "Sustained personal flight with limited room for passengers."),
    Kinetics(7, _tonnes(400, 1_000), _tonnes(5_000, 15_000), 900, 4_500, 800,
             "Longer flights, tighter manoeuvres and protection from the elements."),
    Kinetics(8, _tonnes(2_000, 5_000), _tonnes(25_000, 75_000), 2_000, 10_000, 400,
             "High-altitude, long-distance flight."),
    Kinetics(9, _tonnes(8_000, 20_000), _tonnes(100_000, 300_000), 4_000, 20_000, 180,
             "Responsive flight, delegated control and defensive manoeuvres."),
    Kinetics(10, _tonnes(30_000, 100_000), _tonnes(500_000, 2_000_000), 8_000, 40_000, 80,
             "Travel by a specialised law or an established connection."),
    Kinetics(11, _tonnes(150_000, 500_000), _tonnes(2_000_000, 10_000_000), 16_000, 80_000, 40,
             "Enhanced movement within manifested authority."),
    Kinetics(12, _tonnes(1_000_000, 5_000_000), _tonnes(10_000_000, 100_000_000),
             36_000, 180_000, 20, "Travel between features of manifested geography."),
    Kinetics(13, _tonnes(5_000_000, 25_000_000), _tonnes(100_000_000, 1_000_000_000),
             80_000, 400_000, 8, "Large-scale atmospheric transport and sustained sky routes."),
    Kinetics(14, _tonnes(50_000_000, 250_000_000), _tonnes(1_000_000_000, 10_000_000_000),
             180_000, 900_000, 4, "Independent spatial crossings."),
    Kinetics(15, _tonnes(500_000_000, 5_000_000_000), _tonnes(10_000_000_000, 100_000_000_000),
             400_000, 2_000_000, 2, "Interworld travel with substantial populations."),
    Kinetics(16, _tonnes(5_000_000_000, 50_000_000_000),
             _tonnes(100_000_000_000, 1_000_000_000_000), 1_000_000, 5_000_000, Fraction(4, 5),
             "Movement between established territories through a world bond."),
)

# A local, unwarped body moves on its own clock. Long-distance shortcuts and
# motion of an entire universe require an actual art, anchor or connection.
# Each row gives unassisted and reinforced supported tonnes, sustained km/h
# and response in microseconds. Bursts through XVI use five times travel pace.
_EMBODIED = (
    # V–VIII. The inner seed, a stable world, exchange and a working core.
    ((40, 100), (250, 800), 200, 4_000),
    ((200, 600), (2_000, 8_000), 600, 1_200),
    ((1_000, 3_000), (20_000, 80_000), 1_800, 400),
    ((5_000, 15_000), (200_000, 800_000), 5_000, 150),
    # IX–XII. The world spirit, an applied law, a domain and manifestation.
    ((30_000, 100_000), (2_000_000, 8_000_000), 15_000, 50),
    ((200_000, 600_000), (20_000_000, 80_000_000), 45_000, 15),
    ((1_500_000, 5_000_000), (200_000_000, 1_000_000_000), 120_000, 5),
    ((20_000_000, 100_000_000), (5_000_000_000, 25_000_000_000), 400_000, 2),
    # XIII–XVI. Holding an entire structure takes a distributed support.
    ((10**9, 5 * 10**9), (10**11, 10**12), 1_200_000, Fraction(1, 2)),
    ((10**11, 5 * 10**11), (10**13, 10**14), 4_000_000, Fraction(1, 5)),
    ((10**13, 5 * 10**13), (10**15, 10**16), 12_000_000, Fraction(1, 20)),
    ((10**15, 5 * 10**15), (10**18, 10**19), 40_000_000, Fraction(1, 50)),
)

# XVII–XXX. The same finite manifestation is compared in ordinary space.
# Transit through authority has its own clock. Increasing the range of a law
# does not turn it into a speed or allow a body to stand in two places.
_UPPER_BURST = (300, 420, 540, 650, 740, 810, 860, 900, 930, 950, 970, 985, 995, 1_000)


def _embodied(row):
    if row.rank <= 4:
        return row
    load, reinforced, pace, delay = _EMBODIED[row.rank - 5]
    return replace(row, lift_kg=_tonnes(*load), reinforced_kg=_tonnes(*reinforced),
                   sustained_kmh=pace, burst_kmh=5 * pace, reaction_us=delay)


def _upper(rank, flight, guidance):
    burst = _UPPER_BURST[rank - 17] * 1_000_000
    mass = 10 ** (rank + 2)
    return Kinetics(rank, (mass, 5 * mass), (1_000 * mass, 10_000 * mass),
                    burst // 5, burst, Fraction(1, 50 * 2 ** (rank - 16)), flight, guidance)


KINETICS = tuple(map(_embodied, _HISTORICAL)) + (
    _upper(17, "Travel through the cultivated Dao.",
             "Use World Lord or greater as a comparison. Establish what the Dao supports."),
    _upper(18, "New spatial or conceptual connections.",
             "Establish the applicable law and how it changes the conditions of movement."),
    _upper(19, "Cosmic travel through hostile regions of existence.",
             "Establish what this embodiment can bear and how it survives the crossing."),
    _upper(20, "Movement beyond a specifically transcended condition.",
             "Identify which ordinary constraints of space and sequence still apply."),
    _upper(21, "Travel between paired anchors of a law.",
             "Check which burdens the thread carries and whether the far anchor still holds."),
    _upper(22, "Reroute a crossing through a surviving star.",
             "A detour inherits the capacity and travel time of its narrowest connections."),
    _upper(23, "Steer a convoy on a diverted stellar tide.",
             "Reserve enough current for the return and account for downstream traffic."),
    _upper(24, "Time a crossing between asynchronous Star Seas.",
             "Check both arrival clocks again after a change of rate."),
    _upper(25, "Grant passage under a universe's exception.",
             "Trace the full boundary and identify who can move once the exception ends."),
    _upper(26, "Translate a mode of travel across universes.",
             "Determine how propulsion and life support survive the receiving laws."),
    _upper(27, "Carry a traveller through cosmic renewal.",
             "An enduring destination still requires proof that the traveller endured too."),
    _upper(28, "Relay a vessel between multiverses.",
             "Ensure each handover has a host and a means of receiving the vessel."),
    _upper(29, "Carry ordered space into the Unformed Expanse.",
             "Establish how a route can be measured when even sequence depends on the seed."),
    _upper(30, "Found paths that descendant skies can extend.",
             "Determine which descendants still maintain a road home for their ancestor."),
)


def kinetics(rank: int | str, *, legacy=False) -> Kinetics:
    """Look up the reference by canonical realm number or name."""
    if type(legacy) is not bool:
        raise TypeError("identify a historical or current comparison")
    index = realm(rank).rank - 1
    if legacy:
        return _HISTORICAL[min(index, len(_HISTORICAL) - 1)]
    return KINETICS[index]


def transit_minutes(distance_m: int | Fraction, kmh: int | Fraction) -> Fraction:
    """Local minutes at constant speed, excluding time to launch, turn or stop."""
    distance = minutes(distance_m, "distance in metres")
    speed = minutes(kmh, "speed in km/h", positive=True)
    return distance * 60 / (speed * 1_000)


def reaction_window(distance_m: int | Fraction, incoming_kmh: int | Fraction,
                    reaction_us: int | Fraction, *, warning_us: int | Fraction = 0) -> Fraction:
    """Signed microseconds left after the initial response to a perceived cue.

    A prior warning gives a head start. A negative value measures lateness.
    Even with time left, a defence takes time to execute and a means to act.
    """
    incoming = transit_minutes(distance_m, incoming_kmh) * 60_000_000
    warning = minutes(warning_us, "prior warning in microseconds")
    delay = minutes(reaction_us, "reaction delay in microseconds")
    return incoming + warning - delay
