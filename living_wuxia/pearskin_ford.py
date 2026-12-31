"""XIV.7. One timber stack, two promises and two different winter counts."""

from .census import Census, Change
from .chronicle import Chronicle
from .districts import Stage, Works
from .geography import Claim, Place
from .harvest import Crop
from .identity import Body, Person
from .services import Service


def pearskin_ford() -> Chronicle:
    c = Chronicle()
    c.add_world("banks")
    c.atlas.add_place("ford", Place("banks", "Pearskin Ford"))
    c.atlas.set_claim("strand", Claim("ford", "Sixteen hearths", "Dry wool on the high bank"),
                      reason="The market has met here every autumn for sixty years.")
    c.people.add_person("sawyer", Person("Rao"), Body("Human", senses=("sight",)), place="ford")
    c.harvest.reap("roof", Crop("Straight fir", "beam", "ford", "sawyer", 3, 4, "The old forester",
                                "Rao's crew", "The village", "Two petitions", "The mill key"))
    c.services.set("mill", Service("ford", "Raise a frame", provider="sawyer"),
                   reason="Rao's apprentices have returned.")
    for key, title in (("loft", "Wool shed with a loft"), ("room", "School on the strand")):
        c.districts.propose(key, Works("ford", title, "A vote of the hearths",
                                     "Carriers and children", "Wash lime into the footings"))
    for series, count, unit in (("hearths", 16, "households"), ("bowls", 57, "individuals")):
        c.censuses.record(series, "ford", Census(count), boundary="The high bank", meaning=unit,
                          source="The assembly's count after the autumn market")
    c.tell("teacher", "timber", "Rao",
           "Twelve straight beams. Enough for one building. How high do you need the ceiling?")
    c.tell("teacher", "shed", "A pupil", "I could practise my sums on the bales.")
    c.establish("purple", "The wool buyer has seen the pale mud fix an imperial purple.")
    return c


def frame(c: Chronicle, key="loft"):
    c.districts.begin(key, Stage("Raise the frame", "mill", "Lime footings on the strand",
                                 6 * 1440, stock=(("roof", 12),)))


def share(c: Chronicle):
    frame(c)
    c.advance(6 * 1440)
    c.districts.finish("loft", "Outside stairs, shutters and a ban on lamps before dusk.",
                       uses=("morning lessons", "wool storage"), review=365 * 1440)
    c.services.set("storage", Service("ford", "Dry storage per bale", 2, capacity=24),
                   reason="An aisle is left open for the pupils.")


def winter(c: Chronicle):
    c.advance(60 * 1440)
    for series, settled, left, guests in (("hearths", 2, 1, 1), ("bowls", 8 + 3, 4, 2)):
        c.censuses.project(series, Change(settled=settled, left=left, overnight_guests=guests),
                           source="Two sorting families settle. One leaves for grazing. Two visit together.")


def bypass(c: Chronicle):
    c.services.set("storage", Service("ford", "Dry storage per bale", 2, capacity=0),
                   reason="Wool carriers take the bypass. The school takes over both floors.")
    c.districts.begin("loft", Stage("Fit railings", "mill", "Reuse the sorting benches", 180))
    c.advance(180)
    c.districts.finish("loft", "Rain on the roof drowns out the youngest reader.",
                       uses=("morning lessons", "evening staff practice"))
