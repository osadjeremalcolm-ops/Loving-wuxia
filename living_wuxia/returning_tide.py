"""A Great Sect with three Expansion practitioners and one place on the night boat."""

from dataclasses import dataclass
from fractions import Fraction

from .admissions import Opening, Standard
from .census import Census, Count
from .examples import reed_sky
from .geography import Place
from .identity import Body, Person, Practice
from .institutions import Institution
from .organisation_scale import KINGDOM_AFFILIATIONS
from .organisations import MemberGroup
from .rosters import Allocation, Facility, Shift


@dataclass(frozen=True, slots=True)
class TeachingRoll:
    role: str
    members: int
    yearly: int

    @property
    def mean_years(self):
        """At steady membership. A particular disciple may leave at any time."""
        return Fraction(self.members, self.yearly)


COURSES = (TeachingRoll("outer disciple", 9000, 1500),
           TeachingRoll("inner disciple", 1800, 180),
           TeachingRoll("core disciple", 300, 15))
APPLICATIONS = Count(15_000, 40_000)
PERSONAL = Count(5, 30)
LEGACY = Count(0, 3)

# One illustrative distribution across posts. The margins are the S8.5
# membership and cultivation tables. No row defines an admission requirement.
# Columns run from conventional membership (zero) through Expansion (seven).
_ASSIGNMENTS = (
    ("outer disciple", (0, 5400, 3000, 600)),
    ("inner disciple", (0, 200, 650, 900, 50)),
    ("core disciple", (0, 0, 0, 100, 170, 30)),
    ("instructor", (0, 40, 80, 360, 20)),
    ("officer", (0, 60, 70, 165, 5)),
    ("elder", (0, 0, 0, 0, 55, 29, 6)),
    ("grand elder", (0, 0, 0, 0, 0, 1, 6, 2)),
    ("sect master", (0, 0, 0, 0, 0, 0, 0, 1)),
    ("support", (3000,)),
)
LOCATION = "Returning Tide Sect · The night boat"
COMPANY = (("dai", "Instructor Dai"), ("an", "An"))
START = 18 * 60


def _roll(c):
    people = (
        ("zhu", "Sect Master Zhu", 7, "The estuary grew a second shore."),
        ("dai", "Instructor Dai", 3, "A current remains after the ferry docks."),
        ("lin", "Lin", 2, "The return through the forearms stays clear under load."),
        ("an", "An", 3, "A reserve lasts through the flood tide."),
    )
    for key, name, rank, basis in people:
        c.people.add_person(key, Person(name, homes=("jetty",)),
                            Body("Human", senses=("sight", "hearing", "touch")), place="jetty")
        c.progression.establish(key, rank, basis=basis)
        c.practitioners.track("estuary", key, martial=True, source="The ferry register")
    i, o = c.institutions, c.organisations
    i.found("tide", Institution(
        "Returning Tide Sect", "Cultivation sect", "jetty", "Keep the storm ferries running",
        "Ferry dues and the salt estates", "Crews, repair yards and their households",
        "A teacher takes the last oar when a pupil tires.", teaching="The weight of water"),
        founder="zhu", powers=("appoint", "dismiss", "allocate", "assign", "examine", "reform"),
        reason="Zhu brought the scattered ferry houses under one charter.")
    i.grant("tide", "zhu", "sect master", by="zhu", reason="Election by the captains")
    i.assess("tide", "Great Sect", evaluator="Estuary court", field="River defence",
             evidence=("Three Expansion practitioners", "Five provincial ferry lines"))
    groups = [MemberGroup(role, rank, n, "jetty")
              for role, ranks in _ASSIGNMENTS for rank, n in enumerate(ranks)
              if n and role != "sect master"]
    o.census("tide", groups, source="All stations combined at the jetty register, excluding Zhu")
    for person, role in (("dai", "instructor"), ("lin", "outer disciple"), ("an", "outer disciple")):
        o.identify("tide", MemberGroup(role, c.progression.get(person).rank, 1, "jetty"), person,
                   by="zhu", evidence="The name matches the crew register.")
    for person, *_ in people:
        o.affiliate(person, "tide", evidence="Chosen house on the river roll")
    i.grant("tide", "dai", "night pilot", by="zhu", powers=("teach",),
            reason="Dai alone has come back from the border ferries.")
    c.people.set_practice("dai", "night crossing", Practice(True, teaching=True, available=True),
                          reason="The captains renewed Dai's licence.")


def _class(c):
    r, a = c.rosters, c.admissions
    r.provide("skiff", "tide", Facility("jetty", "One practice skiff", ("double sweep",)),
              by="zhu", reason="The carpenter has fitted a second sweep.")
    lesson = Shift("night", "jetty", START + 30, 90, "night crossing", "teach", 1,
                   willing=("dai",), needs=("double sweep",))
    r.book("tide", Allocation(lesson, ("dai",), "skiff"), by="zhu",
           reason="Dai can take one pupil in the remaining skiff.")
    a.publish("rope", "tide", Standard("The deaf crossing", ("land by touch",),
                                        "A mooring made in fog"), by="zhu")
    a.open("inner", "tide", Opening("inner disciple", 1801, "Night tuition",
           "Stand the night ferry watch through flood season.", ("serve at the lower landing",),
           "One extra place this season", requires=("rope",)), by="zhu")
    c.organisations.support("inner", beds=1801, meals=1810, teaching=1800,
                            bookings={"night": 1}, evidence="Extra bunk and a staffed night boat")
    for pupil in ("lin", "an"):
        a.assess("rope", pupil, by="zhu", evidence="A dry knot on the third post",
                 reason="Dai witnessed a blind landing.", credit=("land by touch",))
        a.invite(pupil, "inner", pupil, by="zhu")
    c.social.answer(a.offer("an").proposal, "an", "accept")


def returning_tide():
    """Stop with both qualified, An willing and Lin still free to answer."""
    c = reed_sky(cosmology=True)
    c.atlas.add_place("kingdom", Place("sky", "The estuary kingdom", parent="long-loom"))
    c.atlas.add_place("jetty", Place("sky", "Returning Tide", parent="kingdom"))
    c.censuses.record("estuary", "kingdom", Census(30_000_000), boundary="Kingdom",
                      meaning="Usual residents", source="The latest kingdom survey")
    c.population.link("estuary", "long-loom", source="The mainland and all river islands")
    # Use S5's ordinary shares for the two thresholds unspecified by S8.17.
    total, *upper = map(sum, zip(*KINGDOM_AFFILIATIONS.values()))
    thresholds = (total, total // 4, total // 20, *upper, 0)
    ranks = tuple(a - b for a, b in zip(thresholds, thresholds[1:]))
    c.practitioners.classify("estuary", ranks, source="River census and the two lower estimates")
    c.advance(START)
    _roll(c)
    _class(c)
    c.scenes.say("watch", "an", "boat",
                 "I said yes. If you take it, will you show me how to hear the third post?",
                 source="An", to=("lin",), witnesses=("dai",))
    c.scenes.pause("lin", "The skiff has two sweeps. Dai sits at one. You and An both passed "
                   "the blind landing. The captains have offered you first refusal on the "
                   "one extra inner place. It comes with the lower night watch all flood season. "
                   "Your family runs the dawn ferry.",
                   location=LOCATION, company=COMPANY, last="boat",
                   awaiting="Dai holds out the other sweep. What do you say?")
    return c


def _take_watch(c, accept):
    """Two possible continuations after the council has committed to its decision."""
    if c.scenes.resume("lin").last is None or c.now != START:
        raise ValueError("return to the offer at dusk")
    a = c.admissions
    pupil = "lin" if accept else "an"
    if not a.vacancies("inner") or not a.qualified("rope", pupil):
        raise ValueError("reopen the question of the night place")
    c.social.answer(a.offer("lin").proposal, "lin", "accept" if accept else "decline")
    if not accept:
        a.decide("lin", "refuse", by="zhu", reason="Lin declined the watch.")
    a.decide(pupil, "appoint", by="zhu", reason="The captains confirm the night watch.")
    c.institutions.leave("tide", pupil, "outer disciple", by=pupil,
                         reason="The old berth goes back to the outer court.")
    if accept:
        a.decide("an", "defer", by="zhu", reason="The teaching boat is full.")
    words = ("You take the sweep. An steps back onto the jetty, still waiting for your answer."
             if accept else "An takes the sweep. Dai turns to you. ‘Will you give us a line?’")
    return c.scenes.pause("lin", words, location=LOCATION, company=COMPANY)


def take_watch(c):
    return _take_watch(c, True)


def keep_dawn(c):
    return _take_watch(c, False)
