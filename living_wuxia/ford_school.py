"""The Reed Pole school at Warm Ford. A keeper calls once per local year."""

from dataclasses import dataclass

from .identity import Body, Person, Practice
from .institutions import Institution
from .lifetime_scale import assess_lifetime
from .organisations import MemberGroup
from .rosters import Allocation, Shift


ASSISTANT = "suyin"
SKILL = "the returning reed"


@dataclass(frozen=True, slots=True)
class SchoolYear:
    admitted: int
    graduated: int
    advanced: int  # Of the departing class, those who demonstrated Meridian Opening.
    enrolled: int  # Pupils still studying, excluding both teachers.


def found_school(c, tutor):
    """Start with two teachers drawn from the Middle Reach and an empty pupil roll."""
    school = Institution("Reed Pole", "sect", "ford", "Keep the winter crossing open",
                         "Ferry dues", "Boat crews and their apprentices",
                         "The teacher takes the upstream end of the pole.", teaching=SKILL)
    c.institutions.found("reeds", school, founder=tutor, powers=("appoint", "assign", "teach"),
                         reason="The ferrymen offered the old sounding shed for lessons.")
    c.people.add_person(ASSISTANT, Person("Su Yin", homes=("ford",)), Body("Human"), place="ford")
    c.progression.establish(ASSISTANT, 4, basis="Her foundation restores itself after a cold plunge.")
    c.practitioners.track("middle-reach", ASSISTANT, martial=False, source="Ferry household roll")
    c.longevity.register(ASSISTANT, 28, reason="Warm Ford birth register")
    assess_lifetime(c, ASSISTANT, 280, reason="Her foundation renews even through winter duty.")
    c.institutions.grant("reeds", ASSISTANT, "assistant", by=tutor, powers=("teach", "assign"),
                         reason="Su Yin may take a pair of pupils when the founder is away.")
    for teacher in (tutor, ASSISTANT):
        c.people.set_practice(teacher, SKILL, Practice(True, teaching=True, available=True),
                              reason="Taught the ferry crew to vent a current through wet reed.")
    c.organisations.census("reeds", (), source="Both teachers named. No apprentices yet.")


def _class(year):
    return f"reed apprentices of year {year}"


def school_year(c, year, *, tutor, places):
    """Book the annual pole trial and a new class. No clock movement.

    Places cover new pupils only. At the start of their sixth year, older
    pupils attempt an unaided return. In this scenario one in each complete
    pair demonstrates it with the founder watching, one in three with Su Yin.
    An unwitnessed trial leaves the recorded rank unchanged. Everyone leaves
    after six full years, including those who retained Body Tempering.
    """
    if type(year) is not int or year < 1 or type(places) is not int or not 0 <= places <= 6:
        raise ValueError("supply a positive school year and zero to six new places")
    shift = Shift(f"reed trial {year}", "ford", c.reading("sky"), 60, SKILL, "teach", 1,
                  willing=(tutor, ASSISTANT))
    hands, _ = c.rosters.options("reeds", shift)
    teacher = next((p for p in hands if c.people.practice(p, SKILL).teaching
                    and c.institutions.has("reeds", p, "assign")), None)
    capacity = {tutor: 6, ASSISTANT: 2, None: 0}
    admitted = min(places, capacity[teacher])
    groups = c.organisations.report("reeds").groups
    leaving = [g for g in groups if g.role == _class(year - 6)]
    graduated = sum(g.people for g in leaving)
    advanced = sum(g.people for g in leaving if g.rank == 2)
    final = _class(year - 5)
    tested = sum(g.people for g in groups if g.role == final and g.rank == 1)
    passed = 0
    trial = "No examiner was available." if tested else ""
    if teacher and (admitted or tested):
        c.rosters.book("reeds", Allocation(shift, (teacher,)), by=teacher,
                       reason="Watch the upstream pole trial and hear new applicants.")
        passed = tested // (2 if teacher == tutor else 3)
        if tested:
            trial = (f"{c.people.person(teacher).name} saw {passed} of {tested} "
                     "return a current through the pole unaided.")

    remove, add = list(leaving), []
    if passed:
        remove.append(MemberGroup(final, 1, passed, "ford"))
        add.append(MemberGroup(final, 2, passed, "ford"))
    if admitted:
        add.append(MemberGroup(_class(year), 1, admitted, "ford"))
    if remove or add:
        c.organisations.change("reeds", remove=remove, add=add, evidence=(
            f"Year {year}. {admitted} entered, {graduated} left, "
            f"{advanced} at Meridian Opening. {trial}"))
    classes = {_class(y) for y in range(year - 5, year + 1)}
    enrolled = sum(g.people for g in c.organisations.report("reeds").groups if g.role in classes)
    return SchoolYear(admitted, graduated, advanced, enrolled)
