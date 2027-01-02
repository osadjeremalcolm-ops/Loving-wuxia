"""Small charters at the city compound. Each has a single real roll and treasury."""

from dataclasses import dataclass, replace

from . import sect_council, sect_estate, sect_politics, sect_roster
from .geography import label
from .identity import Community
from .institutions import Institution
from .legacies import Legacy
from .martial import Art
from .organisations import MemberGroup
from .urban_streets import resident


_FORMS = {
    "jade": Art("Jade Lock", "Break the pull of a rising current.", "Turn the load across the flow.",
                "Spiral round the fixed point.", "Guide a drifting reed through the lock.",
                "The reed passes the gate without splitting.", "Needs a stable point of contact."),
    "ember": Art("Coal Beneath Snow", "Slow a sudden rush.", "Spend the impulse in a long curve.",
                 "Wheel away from the leading edge.", "Turn a loaded barrow on a strip of ash.",
                 "The wheel leaves one clean arc.", "A second rush can overtake the turn."),
    "banner": Art("Threading the Mooring Ring", "Take up slack without a jolt.",
                  "Follow the line into tension.", "Recede with the first pull, then turn across it.",
                  "Draw a wet cord through a suspended ring without making the bell sound.",
                  "The bell stays silent when the direction of pull changes.",
                  "A cut line gives no warning."),
}
_NAMES = {"jade": "Jade Sluice Sect", "ember": "Ember Stair Sect"}
PART = "first rubbing"


def _officer(c, town, code, post):
    skill = _FORMS[code].name
    aims = ("teaching", "stewardship", "peace", "honour")
    if post == "archive":
        aims = ("stewardship", "teaching", "honour", "peace")
    elif code == "ember" and post == "master":
        aims = ("honour", "teaching", "stewardship", "peace")
    who = resident(c, town, code + "-" + post, "compound", post + " of " + _NAMES[code],
                   rank=3 if post == "master" else 2, skill=skill, teaching=True, motives=aims)
    series = town.hub + "/residents"
    if c.practitioners._current(series):
        c.practitioners.track(series, who, martial=True, source="Named by the two teaching lines.")
    return who


def _charter(c, town, code, master, name, kind):
    s, site = town.prefix + "/" + code, town.site("compound")
    art = _FORMS[code]
    tradition = ("The ancestral seal and the teaching seat pass separately." if kind == "clan"
                 else "A pupil may leave with their own road art.")
    c.people.add_community(s, Community(name, places=(site,), languages=(town.language,),
                                       customs=(tradition,), institutions=(s,)),
                           reason="The seal is lodged at the lineage gate.")
    profile = Institution(name, kind, site, "Pass on " + art.name, "Rents and workshop orders",
                          "Residents and local pupils", tradition, teaching=art.name, community=s)
    office = c.institutions
    office.found(s, profile, founder=master, powers=("appoint",), reason="Open the charter.")
    office.grant(s, master, "sect master", by=master, powers=sect_council.POWERS,
                 reason="The first holder accepts the seal.")
    office.leave(s, master, "founder", by=master, reason="The founding mandate is spent.")
    office.grant(s, master, "founder", by=master, reason="Keep the name without executive powers.")
    if kind == "clan":
        c.households.divide(s, {"ancestral seal": master, "legacy/" + s + "/manual": master}, evidence="Deposited with the founder.")
        founder = c.people.person(master)
        c.people.revise_person(master, replace(founder, households=(*founder.households, s)),
                               reason="First entry in an independent clan register.")
    c.martial.teach(s + "/form", art, origin="The school rubbing of " + name)
    manual = Legacy(art.name, name, art.purpose, "Teach an exercise without giving away a road art.",
                    "Licensed readers", "The school seal", "A raised line under an oilskin.", (PART,))
    c.legacies.preserve(s + "/manual", manual, place=site)
    c.legacies.access(s + "/manual", master, PART, granted=True, by=master,
                      reason="Custody of the first rubbing.")
    groups = ()
    if code != "banner":
        c.markets.fund(s, 24 if code == "jade" else 14, "Balance from earlier commissions.")
        c.martial.demonstrate(master, s + "/form", art.strength, level="Expert")
        for post in ("gate", "archive"):
            elder = _officer(c, town, code, post)
            office.grant(s, elder, "elder", by=master, powers=("teach", post + " seal"),
                         reason="Represent the " + post + " line.")
            c.martial.demonstrate(elder, s + "/form", art.strength, level="Skilled")
            c.legacies.access(s + "/manual", elder, PART, granted=True, by=master,
                              reason="Custody of the first rubbing.")
        groups = (MemberGroup("novices", 1, 9, site), MemberGroup("watch", 0, 5, site))
    c.organisations.census(s, groups, source="Resident complement excluding named officers.")
    sect_roster.open_places(c, town, s, master)
    sect_estate.setup(c, town, s)


@dataclass(frozen=True, slots=True)
class Review:
    name: str
    standing: str
    members: int
    strongest: int
    treasury: int
    territory: tuple
    facilities: tuple
    allies: tuple
    sources: int
    watch: int
    pupils: int

    def evidence(self):
        return (f"Roll {self.members}", f"Highest attested realm {self.strongest}",
                f"Available copper {self.treasury}", f"Leased plots {len(self.territory)}",
                f"Working facilities {len(self.facilities)}", f"Allies {len(self.allies)}",
                f"Surviving readings {self.sources}", f"Watch {self.watch}", f"Pupils {self.pupils}")


class Sects:
    def __init__(self, session):
        self._session = session
        self._hubs = {}

    def history(self):
        return tuple(self._hubs)

    def schools(self, hub):
        return self._hubs.get(label(hub), ())

    def _register(self, hub, codes):
        c = self._session
        town = c.urban.at(hub + "/ward/compound")
        if not town or town.hub != hub or tuple(codes) != (
                ("banner",) if self.schools(hub) else ("jade", "ember")):
            raise ValueError("record the two schools before founding a local banner")
        added = []
        for code in codes:
            s = town.prefix + "/" + code
            profile = c.institutions.get(s)
            if (s in self.schools(hub) or profile.community != s
                    or profile.seat != town.site("compound") or not c.institutions.active(s)
                    or c.admissions.school(s + "/intake") != s
                    or c.legacies.place(s + "/manual") != profile.seat
                    or c.martial.teaching(s + "/form").art.name != profile.teaching
                    or c.institutions.members(s, "sect master") != {c.institutions.history(s)[0].by}
                    or "court" not in sect_estate.territory(c, s)):
                raise ValueError("the school records disagree")
            added.append(s)
        self._hubs[hub] = (*self.schools(hub), *added)
        c._journal.append(["sects", "register", hub, list(codes)])

    def _replay(self, event):
        match event:
            case ["register", str() as hub, list() as codes]:
                self._register(hub, codes)
            case _:
                raise ValueError("unknown school event")

    def _open(self, town, body, action, option):
        c = self._session
        if not town or c.atlas.position(body) != town.site("compound"):
            raise ValueError("go to the compound on the teaching terrace")
        if action == "convene":
            if option or self.schools(town.hub):
                raise ValueError("convene once at this gate without an option")
            for code, name in _NAMES.items():
                _charter(c, town, code, _officer(c, town, code, "master"), name, "sect")
            sect_roster.setup(c, town)
            sect_council.setup(c, town, c.people.owner(body))
            sect_politics.setup(c, town)
            self._register(town.hub, ("jade", "ember"))
            self._estates(town)
            return
        if len(self.schools(town.hub)) != 2:
            raise ValueError("convene first and found only one charter at this gate")
        if any(c.people.owner(body) in c.institutions.members(s) for s in self.schools(town.hub)):
            raise ValueError("leave the rival school before taking a new charter")
        kind, sep, title = option.partition("=")
        if (kind not in ("sect", "clan") or sep and (
                not title.strip() or title != title.strip() or not title.isprintable() or len(title) > 60)):
            raise ValueError("use sect or clan, optionally followed by = and a name of up to 60 characters")
        name = title or town.motif + " Returning Tide " + kind.title()
        if name.casefold() in {s.casefold() for s in _NAMES.values()}:
            raise ValueError("choose a name distinct from the two existing schools")
        c.markets.pay(body, town.prefix + "/banner", 20, "Capital deposited under the new charter.")
        _charter(c, town, "banner", c.people.owner(body), name, kind)
        self._register(town.hub, ("banner",))
        self._estates(town)

    def _estates(self, town):
        c = self._session
        if c.economy.keys():
            for school in self.schools(town.hub):
                if school not in c.estates.keys():
                    c.estates.establish(school, school, town.site("compound"), kind="city",
                                        reason="Survey the existing leased fixtures.")

    def review(self, school):
        """Keeper's local assessment. Public titles and foreign claims remain independent."""
        from .organisation_scale import SECT_SCALES
        c = self._session
        name = c.institutions.get(school).name
        if not any(school in schools for schools in self._hubs.values()):
            raise ValueError("review a charter registered at a teaching gate")
        if not c.institutions.active(school):
            return Review(name, "Dissolved", 0, 0, 0, (), (), (), 0, 0, 0)
        roll = c.organisations.report(school)
        leases = sect_estate.territory(c, school)
        buildings = sect_estate.facilities(c, school)
        allies = sect_politics.allies(c, school)
        cash = c.markets.spendable(school)
        pupils = sum(g.people for g in roll.groups if g.role == "novices")
        pupils += len(set().union(*(c.institutions.members(school, role)
                      for role in ("outer disciple", "inner disciple", "core disciple"))))
        watch = sect_politics.watch(c, school) + sum(g.people for g in roll.groups if g.role == "watch")
        source = school + "/manual"
        intact = (not c.legacies.loss(source, PART) and c.legacies.remaining(source) != 0
                  and c.legacies.place(source) == c.institutions.get(school).seat)
        extra = school + "/commentary"
        research = (extra in c.legacies._sources and not c.legacies.loss(extra, PART)
                    and c.legacies.place(extra) == c.institutions.get(school).seat)
        strong = roll.strongest or 0
        # Names on the roll count once regardless of the number of posts.
        # The Scale VIII size/realm bands are evidence, never a self-awarded title.
        support = sum((cash >= 2, len(leases) >= 2, bool(buildings), bool(allies),
                       intact, bool(watch), bool(pupils)))
        title = "Unranked"
        if not leases or sect_estate.arrears(c, school):
            title = "In default"
        elif len(c.institutions.members(school, "sect master")) != 1:
            title = "Vacant or contested"
        elif intact and buildings and pupils and support >= 5:
            for tier in SECT_SCALES:
                if tier.standing in roll.comparisons and strong >= tier.experts[0]:
                    # Wider claims require all seven forms of support and
                    # separate corroboration from outside this compound.
                    if tier is SECT_SCALES[0] or support == 7 and any(
                            assessment.standing == tier.standing and assessment.field != "Ward review"
                            for assessment in c.institutions.standings(school)):
                        title = tier.standing
        return Review(name, title, roll.direct, strong, cash, leases, buildings,
                      allies, int(intact) + int(research), watch, pupils)
