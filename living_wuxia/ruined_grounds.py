"""A new school on an older school's ground, independent of the city charters."""

from .admissions import Opening
from .districts import Works
from .geography import Claim, label
from .identity import Community
from .institutions import Institution
from .surveys import Site


_RUINS = {
    "quince": ("Plum Mirror Sect", "A pear tree has grown through the bronze mirror stand."),
    "basin": ("Salt Rein Sect", "A white tide line crosses the tethering stones."),
    "crown": ("Ebb Pearl Sect", "Tiny shells fill the strokes of the gate inscription."),
    "roof": ("White Cinder Sect", "Seven thumbprints show in the glaze of a fallen roof tile."),
    "tables": ("Wind Pennant Sect", "A torn pennant snaps its last knot against the mast."),
    "grove": ("Root Lantern Sect", "A root has curled through all three rings of a lamp."),
}
_RIGHT = "Use the outer court and repair the east bay."


def establish(c, p, *, predecessor=None, ruined=True):
    """Set the opening facts. The player has made no offer or commitment to rebuild."""
    site = "beyond"
    c.harvest._present("player", site)
    name = label(p["school"])
    ground = c.atlas.place(site).name
    if ruined:
        previous, trace = predecessor or _RUINS[p["origin"]]
        if name.casefold() == previous.casefold():
            previous = "Three Rains Sect"
        history = f"The broken name board reads {previous}."
        damage = "The east roof has fallen. No dry sleeping place remains."
        right = _RIGHT
        origins = f"Founded independently of {previous}."
        beginnings = f"A new school in the abandoned outer court at {ground}."
        record = Site(f"Former practice court of {previous}.", damage,
                      "The outer court was deserted when the founder arrived.", trace,
                      "The last rafter hangs by a cracked peg.")
    else:
        if predecessor is not None:
            raise ValueError("an open court has no ruined school")
        history = "A fresh sign marks the bounds of a new school."
        trace = "The survey pegs still carry the district seal."
        damage = "The floor is level but there are no buildings or beds."
        right = "Use the outer court for practice."
        origins = f"The first charter at {ground}."
        beginnings = f"A new school on open ground at {ground}."
        record = Site("Open practice court.", damage, "Only the founding master.", trace,
                      "The court offers no shelter from the weather.")
    notice = right + " The grant conveys no title to the land, vaults or teachings."

    # A site record survives changes of occupant. No old register, debt, seal,
    # treasure, manual or teaching licence passes to a new charter by proximity.
    c.surveys.describe(site, record, reason=history)
    c.people.add_community("founding", Community(
        name, places=(site,), languages=(p["language"],), institutions=("founding",),
        beginnings=beginnings),
        reason="The new name is written beside the old gate.")
    c.institutions.found("founding", Institution(
        name, "sect", site, "Teach cultivation.", "No established income.",
        "No dependants at founding.", "Keep a separate roll for the new school.",
        origins=origins, constraints=notice, community="founding"),
        founder="player", reason="The founder signed the first line of an empty roll.",
        powers=("appoint",))
    c.institutions.grant("founding", "player", "sect master", by="player",
                         powers=("appoint", "dismiss", "examine", "admit", "teach",
                                 "spend", "reform", "repair", "allocate", "assign", "review"),
                         reason="The sole founder holds the teaching seat.")
    c.institutions.leave("founding", "player", "founder", by="player",
                         reason="The first appointment exhausts the founding mandate.")
    c.institutions.grant("founding", "player", "founder", by="player",
                         reason="Keep the historical name without a second source of authority.")
    c.organisations.census("founding", (), source="No unnamed disciples, staff or retainers.")
    c.organisations.affiliate("player", "founding", evidence="The sole name on the founding roll.")
    c.atlas.set_claim("founding/ground", Claim(site, "founding", right, "sect grounds", notice),
                      reason="District notice on the outer gate.")
    if ruined:
        c.districts.propose("founding/roof", Works(
            site, "East bay roof", right, "People entering the outer court.",
            "Check the surviving rafters and inspect the roof after heavy rain."))

    # A first place can be discussed. Appointment still requires both an
    # agreement and actual provision, including a teacher and daily support.
    c.admissions.open("founding/intake", "founding", Opening(
        "outer disciple", 1, "Personal invitation", "Join by mutual consent.", (),
        "First intake at the outer court."), by="player")
    c.organisations.support("founding/intake", beds=0, meals=0, teaching=0,
                            evidence="No dry beds, ration commitments or classes arranged.")
    return {
        "Sect": name,
        "Grounds": f"Outer court at {ground}. {history} {trace}",
        "Rights": notice,
        "Roll at founding": "Only your name as founding master. No disciples, staff or sect funds.",
        "Condition on arrival": damage,
    }


def begin_repair(c, stage, *, by):
    """Check the current mandate before committing the keeper's actual crew and materials."""
    c.institutions.require("founding", by, "repair")
    site = c.districts.site("founding/roof").place
    deed = c.atlas.claims(site, "sect grounds").get("founding/ground")
    if not deed or deed.holder != "founding" or deed.interest != _RIGHT:
        raise ValueError("restore permission to repair the east bay first")
    return c.districts.begin("founding/roof", stage)
