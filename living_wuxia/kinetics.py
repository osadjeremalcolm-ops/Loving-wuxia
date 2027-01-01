"""Scale VI. Reference loads and movement under favourable conditions.

Use local time for both motion and response. A flight example describes a
trained method. The keeper still establishes access, a route and its costs.
"""

from dataclasses import dataclass
from fractions import Fraction

from .realms import realm
from .routes import minutes


@dataclass(frozen=True, slots=True)
class Kinetics:
    """The two lifting bands express supported mass in kilograms at ordinary gravity."""

    rank: int
    lift_kg: tuple[int, int] | None
    reinforced_kg: tuple[int, int] | None
    sustained_kmh: int | None
    burst_kmh: int | None
    reaction_us: int | Fraction | None
    flight: str
    guidance: str = ""


def _tonnes(low, high):
    return low * 1_000, high * 1_000


KINETICS = (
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
    Kinetics(17, None, None, None, None, None, "Travel through the cultivated Dao.",
             "Use World Lord or greater as a comparison. Establish what the Dao supports."),
    Kinetics(18, None, None, None, None, None, "New spatial or conceptual connections.",
             "Establish the applicable law and how it changes the conditions of movement."),
    Kinetics(19, None, None, None, None, None, "Cosmic travel through hostile regions of existence.",
             "Establish what this embodiment can bear and how it survives the crossing."),
    Kinetics(20, None, None, None, None, None, "Movement beyond a specifically transcended condition.",
             "Identify which ordinary constraints of space and sequence still apply."),
    Kinetics(21, None, None, None, None, None, "Travel between paired anchors of a law.",
             "Check which burdens the thread carries and whether the far anchor still holds."),
    Kinetics(22, None, None, None, None, None, "Reroute a crossing through a surviving star.",
             "A detour inherits the capacity and travel time of its narrowest connections."),
    Kinetics(23, None, None, None, None, None, "Steer a convoy on a diverted stellar tide.",
             "Reserve enough current for the return and account for downstream traffic."),
    Kinetics(24, None, None, None, None, None, "Time a crossing between asynchronous Star Seas.",
             "Check both arrival clocks again after a change of rate."),
    Kinetics(25, None, None, None, None, None, "Grant passage under a universe's exception.",
             "Trace the full boundary and identify who can move once the exception ends."),
    Kinetics(26, None, None, None, None, None, "Translate a mode of travel across universes.",
             "Determine how propulsion and life support survive the receiving laws."),
    Kinetics(27, None, None, None, None, None, "Carry a traveller through cosmic renewal.",
             "An enduring destination still requires proof that the traveller endured too."),
    Kinetics(28, None, None, None, None, None, "Relay a vessel between multiverses.",
             "Ensure each handover has a host and a means of receiving the vessel."),
    Kinetics(29, None, None, None, None, None, "Carry ordered space into the Unformed Expanse.",
             "Establish how a route can be measured when even sequence depends on the seed."),
    Kinetics(30, None, None, None, None, None, "Found paths that descendant skies can extend.",
             "Determine which descendants still maintain a road home for their ancestor."),
)


def kinetics(rank: int | str) -> Kinetics:
    """Look up the reference by canonical realm number or name."""
    return KINETICS[realm(rank).rank - 1]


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
