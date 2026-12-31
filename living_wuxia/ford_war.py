"""Warm Ford's two seasonal levies. The annual comparison owns the clock."""

from dataclasses import dataclass

from .era_scale import DAY
from .forces import Command, Objective, Standing


@dataclass(frozen=True, slots=True)
class WarYear:
    """New losses and surviving strength before any final discharge."""

    issued: int
    dead: int
    closed: bool
    ready: int


def campaign(c, year, *, grain, steward, tutor) -> WarYear:
    """Resolve one year's orders using the same outside levy until peace.

    These are fixed incidents for the comparison at Warm Ford. Each week
    begun without an escort costs one guard on a relief run. On the two
    longest sieges a guard is killed cutting the boom even with full stores.
    """
    if type(year) is not int:
        raise ValueError("supply a whole campaign year")
    if 53 <= year <= 57:
        first, orders, captain = 53, (28, 32, 36, 32, 28), "Captain of the Salt Steps"
    elif 145 <= year <= 150:
        first, orders, captain = 145, (30, 34, 36, 35, 32, 28), "Captain of the Nine Weirs"
    else:
        raise ValueError("Warm Ford has no levy this year")
    key = f"ford-{first}"
    f, h = c.forces, c.harvest
    try:
        past = f.history(key)
    except KeyError:
        past = ()
    if len(past) != year - first:
        raise ValueError("resolve each year of the levy once, in order")
    lot = h.lot(grain)
    if (lot.place != "ford" or lot.holder != steward or lot.preparation is not None
            or h.crop(lot.crop).unit != "daily portion"):
        raise ValueError("use the steward's unprepared daily portions at Warm Ford")
    for body in (steward, tutor):
        h._present(body, "ford")

    ordered = orders[year - first]
    f.engage(tutor, "Keep the warning lamps alight above the steam.", authority=captain,
             until=c.now + c.reference_duration("sky", ordered * DAY),
             recovery=c.reference_duration("sky", 2 * DAY), willing=True)
    if year == first:
        f.commission(key, Command(
            captain, "Escort grain boats through the shallows.", "Guard both banks.",
            "Recall the boats if either bank loses its watch.",
            "Two watches of sixteen and eight relief hands.", "The steward issues dry grain."),
            promised=40)
        f.muster(key, tuple(f"{key}-{n:02}" for n in range(1, 41)), "ford",
                 reason="Forty guards arrive from outside the district.")
        f.ask(key, Objective("ford", "Can the grain boats trade this season?", (key,),
                             "Both banks need sixteen guards and food for the full watch."))

    mouths, available = f.portions(key, grain)
    days = min(ordered, available)
    if days:
        f.issue(key, grain, days, reason=f"Warm Ford, year {year}. Supply both banks.")
    guards = sorted(f.present(key, "ford", ready=True))
    relief = (ordered - days + 6) // 7
    boom = int(ordered == 36)
    losses = relief + boom
    if losses:
        f.account(key, guards[:losses], Standing("dead", "ford"),
                  evidence=f"The clerk receives {relief} seals from the relief runs "
                           f"and {boom} from the crew cutting the boom.")
    ready = f.tally(key).ready
    closed = days < ordered or ready < 32
    f.assess(key, "Recall the boats." if closed else "Keep both banks open.",
             reason=f"Year {year}. Rations for {days} of {ordered} days. "
                    f"{losses} killed, {ready} ready.",
             consequence="Trade stops for the season." if closed else "The grain boats pass.")
    if year == first + len(orders) - 1:
        f.account(key, guards[losses:], Standing("discharged"),
                  evidence="At peace the survivors take their seals home.")
    return WarYear(mouths * days, losses, closed, ready)
