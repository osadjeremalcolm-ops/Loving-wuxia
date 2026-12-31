"""XIV.14. The conquered house, the displaced house and the place a key fits."""

from .census import Census, Change
from .chronicle import Chronicle
from .districts import Stage, Works
from .geography import Claim, Place
from .identity import Body, Community, Person
from .services import Service


def porcelain_keys() -> Chronicle:
    c = Chronicle()
    c.add_world("plain")
    c.atlas.add_place("kiln", Place("plain", "Blue Kiln Street"))
    c.atlas.add_place("baths", Place("plain", "The abandoned south baths"))
    c.atlas.set_claim("return", Claim("kiln", "The twenty locksmiths", "Home and workshop"),
                      reason="Keys carry the prints of those who fired them.")
    c.atlas.set_claim("garrison", Claim("kiln", "The new governor", "Winter quarters"),
                      reason="The landing is needed for the watch.")
    c.people.add_community("bai", Community("Bai household", ("kiln", "baths")),
                           reason="A displaced family still claims the kiln.")
    c.people.add_person("potter", Person("Bai", communities=("bai",)),
                        Body("Human", senses=("touch",)), place="baths")
    c.households.divide("bai", {"speak at the hearing": "potter", "sell the kiln": None},
                        evidence="The family chooses a speaker and leaves the future open.")
    c.services.set("tile", Service("baths", "Patch tile", provider="potter"),
                   reason="Bai has found a workable glaze in the ashes.")
    d = c.districts
    d.assign("kiln", "hear claims", "guild", evidence="Twice a week in the master kiln.")
    d.assign("kiln", "draw water", "washerwomen", evidence="The spring charter.")
    d.assign("kiln", "hear claims", None, evidence="The masters leave by boat.")
    d.assign("kiln", "guard the landing", "watch", evidence="A boat turns back at a challenge.")
    d.propose("hall", Works("baths", "Reopen the tile hall", "A lease until first snow",
                            "The locksmiths and the former bath workers", "Flush the pipes monthly"))
    c.censuses.record("street", "kiln", Census(72, absent=23), boundary="Old street limits",
                      meaning="Residents including those away", source="Head count at the landing")
    c.censuses.record("host", "baths", Census(34, overnight_guests=22), boundary="Bath precinct",
                      meaning="Residents and overnight guests", source="Count at the meal")
    c.tell("potter", "keys", "A locksmith",
           "I saved twenty clay keys. When I lay them on the floor there is a gap for a door.")
    c.tell("potter", "beds", "Bath keeper",
           "Twenty beds if you fix the roof. There are twenty-two of you. Where is my sister?")
    c.establish("secret", "Under the new moon the kiln is a doorway if fired with both families' clay.")
    return c


def roof(c: Chronicle):
    c.districts.begin("hall", Stage("Patch the roof", "tile", "Refire the broken tiles", 420))
    c.advance(420)
    c.districts.finish("hall", "A dry hall remains when the rain comes.", uses=("roofed beds",))
    c.services.set("beds", Service("baths", "Roofed bed", capacity=20),
                   reason="Two places must stay clear for the hot pipes.")


def settle(c: Chronicle):
    """Four choose a new home. Eighteen still visit. One is still missing."""
    if c.censuses.history("host")[-1].totals.overnight_guests.low != 22:
        raise ValueError("reconcile the visitors before changing their residence")
    c.censuses.project("street", Change(left=4, absent_removed=4),
                       source="Four people transfer their residence by choice.")
    c.censuses.project("host", Change(settled=4, overnight_guests=18),
                       source="The four join the precinct. The same 56 are present at supper.")
    c.districts.assign("kiln", "hear claims", "boat court",
                       evidence="The old guild sits on a moored barge once each month.")
