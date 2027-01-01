"""A reproducible local history ending at Lan Zhi's first disputed delivery."""

from dataclasses import dataclass
from random import Random

from .chronicle import Chronicle
from .era_scale import YEAR
from .examples import reed_sky
from .ford_cultivation import apprentices, firing
from .ford_house import house, stewards
from .ford_school import found_school
from .ford_trade import FARM, FordYear, open_trade, season
from .geography import Place
from .intervals import Turning
from .traces import SignOfPassage


PATHS = ("peace", "war", "stores", "wide", "both")
YEARS = 240
SEED = 51
BELL = "last ferry"
COUNT = "annual weighing"


@dataclass(frozen=True, slots=True)
class Run:
    path: str
    session: Chronicle
    rows: tuple[FordYear, ...]

    def totals(self):
        """Cumulative flows and closing stocks are deliberately separate."""
        wars = [r.war for r in self.rows if r.war]
        return {
            "guards lost": sum(w.dead for w in wars),
            "closed seasons": sum(w.closed for w in wars),
            "levy portions": sum(w.issued for w in wars),
            "kitchen shortfall": sum(r.shortfall for r in self.rows),
            "through gate": sum(r.imported for r in self.rows),
            "grove fodder": sum(FARM.surplus - r.imported for r in self.rows),
            "millet sold": sum(r.sold for r in self.rows),
            "receipts": sum(r.receipts for r in self.rows),
            "closing treasury": self.rows[-1].treasury,
            "closing reserve": self.rows[-1].reserve,
            "pupils admitted": sum(r.school.admitted for r in self.rows),
            "graduated": sum(r.school.graduated for r in self.rows),
            "of those at rank 2": sum(r.school.advanced for r in self.rows),
            "still enrolled": self.rows[-1].school.enrolled,
        }


def _weather(seed, year):
    # One independent draw per local year. Changing a policy cannot change the rain.
    return Random(f"Warm Ford/{seed}/{year}").randint(148, 198)


def _annual(c, row):
    war = row.war
    report = (f"{row.harvest} portions from {row.terraces} plots. "
              f"{row.imported} through the husk. {row.reserve} in store. "
              f"{row.sold} sold for {row.receipts} coppers. {row.treasury} in the treasury. "
              f"{row.school.admitted} pupils admitted. {row.school.graduated} left.")
    if row.shortfall:
        report += f" The ferry kitchens are short by {row.shortfall} portions."
    if war:
        report += f" The levy drew {war.issued} portions and lost {war.dead} guards."
        report += " The boats turned back." if war.closed else " Both watches held."
    c.intervals.resolve(COUNT, report)
    if war or row.year % 30 == 0:
        key = f"ford-year-{row.year}"
        c.establish(key, report)
        c.history.record(key, "sky", place="ford", source="The joint tally at the ford")


def simulate(path="stores", *, years=YEARS, seed=SEED, blight=False, emergency=False) -> Run:
    """Resolve a fresh scenario only. A running campaign is never an input."""
    if type(emergency) is not bool or (emergency and path not in ("stores", "both")):
        raise ValueError("an emergency release needs a bonded loft")
    if type(blight) is not bool:
        raise TypeError("specify whether the three blighted crops are in this history")
    if path not in PATHS or type(seed) is not int or type(years) is not int or not 1 <= years <= YEARS:
        raise ValueError("choose a Warm Ford path, whole weather seed and 1 to 240 years")
    c = reed_sky(cosmology=True)
    c.history.reed_sky("sky")
    c.atlas.add_place("ford", Place("sky", "Warm Ford", parent="middle-reach"))
    house(c, 0)
    apprentices(c)
    found_school(c, "du")
    bonded = path in ("stores", "both")
    open_trade(c, wide=path in ("wide", "both"), stores=bonded)
    c.establish("ford-study", f"Warm Ford comparison {path}, weather record {seed}. "
                f"Blight {blight}. Emergency kitchen releases {emergency}.")
    c.intervals.schedule(COUNT, Turning("sky", YEAR, "First day of the new ferry year",
                                        "What reached the kitchens?", period=YEAR,
                                        through=YEARS * YEAR))
    rows = []
    for y in range(1, years + 1):
        c.intervals.require_clear(YEAR)
        c.advance(YEAR)
        steward = house(c, y)
        war = path != "peace" and (53 <= y <= 57 or 145 <= y <= 150)
        yield_per_plot = _weather(seed, y)
        if blight and 63 <= y <= 65:
            yield_per_plot //= 2
        row = season(c, y, steward, tutor="du", yield_per_plot=yield_per_plot,
                     war=war, stores=bonded, emergency=emergency)
        firing(c, row)
        _annual(c, row)
        rows.append(row)
    if years == YEARS:
        _handover(c, rows[-1])
    return Run(path, c, tuple(rows))


def _handover(c, last):
    who = stewards(c)[-1]
    c.intervals.schedule(BELL, Turning("sky", c.reading("sky") + 8, "The ferry bell",
                                      "Who has the east kitchen's eighty portions?"))
    c.tell(who, "tally", "Your signed receipt",
           f"{last.imported} portions came through the husk. Eighty await the east boat. "
           f"Your reserve holds {last.reserve} portions of millet.")
    c.traces.leave("tool-marks", "ford", SignOfPassage(
        "The shorter stick", "Fine saw marks cross the handle behind the levelling edge.",
        "touch", "A split grip was trimmed before the new season.",
        requires=("bare handle",)))
    c.scenes.say("measure", "lan-8", "sticks",
                 "I taught you to find that nick with your thumb. Try the other stick.",
                 source="Lan Qiu", to=(who,))
    c.scenes.pause(who, "Both sticks bear the nick. One is a finger shorter. "
                   "Your first seal as steward is still wet on the east kitchen’s tally. "
                   "Eighty portions of chestnut bread sit on the landing. "
                   "The boat leaves in eight minutes. Weighing every parcel will take all eight.",
                   location="Warm Ford · First morning of 291 OF", last="sticks",
                   company=(("lan-8", "Lan Qiu"),),
                   awaiting="The boatman holds out his hand. What do you do?")


def respond(c, choice):
    """Two possible player decisions. Stop with the bell due for the keeper."""
    if choice not in ("weigh", "send") or c.scenes.resume("lan-9").local != YEARS * YEAR:
        raise ValueError("return to Lan Zhi's first seal and choose a response")
    if (c.intervals.next_at(BELL) != c.reading("sky") + 8
            or c.harvest.available("last-load") != 80):
        raise ValueError("check the current load and sailing time")
    c.intervals.require_clear(8)
    if choice == "weigh":
        search = c.traces.search("lan-9", "sticks", method="Unwrap the grips and weigh every parcel",
                                 senses=("touch", "sight"), examined=("tool-marks",),
                                 context=("bare handle",), spent=8)
        marks = "You feel saw marks on the shorter handle. " if search.found else ""
        moment = (f"All eighty portions weigh true. {marks}"
                  "The bread is still on the landing when the bell rings.")
    else:
        c.harvest.use("last-load", 80, reason="Lan Zhi releases the bread to the east boat.")
        c.advance(8)
        moment = ("The bell rings with the bread aboard. On the back of the receipt the boatman "
                  "has written the length of the shorter stick.")
    c.tell("lan-9", "receipt", "The east landing", moment)
    return c.scenes.pause("lan-9", moment, location="Warm Ford · The bell",
                          awaiting="Lan Qiu looks to you for the order.")


def comparison(*, seed=SEED, blight=False):
    """Private keeper comparison. Only one full journal is needed at a time."""
    counts = [simulate(path, seed=seed, blight=blight).totals() for path in PATHS]
    rows = ["Warm Ford · 240 years · weather record " + str(seed) + (" · blight" if blight else ""),
            "Measure".ljust(23) + "".join(path.rjust(12) for path in PATHS)]
    for key in counts[0]:
        rows.append(key.ljust(23) + "".join(f"{t[key]:12,}" for t in counts))
    return "\n".join(rows)
