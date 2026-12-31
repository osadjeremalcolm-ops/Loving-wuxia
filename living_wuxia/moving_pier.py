"""XI.5. A mirror held over still water and a test on the moving pier."""

from .admissions import Finding, Opening, Standard
from .chronicle import Chronicle
from .geography import Place
from .identity import Body, Person
from .institutions import Institution
from .roots import RootTest, SpiritRoot


def moving_pier() -> Chronicle:
    c = Chronicle()
    c.add_world("lake", reading=9 * 60)
    c.atlas.add_place("pier", Place("lake", "The moving pier",
                                     landmarks=("A lake mirror slung between brass floats",)))
    for key, name, trade, aim in (
        ("applicant", "Luo Fan", "Tally writer", "Keep sending money to the family boat."),
        ("keeper", "Aunt Liu", "Mirror keeper", "Find a pilot to take the spring tide."),
        ("examiner", "Ku Cheng", "Provincial examiner", "Keep every court to one procedure."),
        ("porter", "Zhao", "Basket porter", "Earn a place before his village's purse runs out."),
    ):
        c.people.add_person(key, Person(name, occupations=(trade,), development=aim),
                            Body("Human", senses=("sight", "hearing", "touch")), place="pier")
    i, a = c.institutions, c.admissions
    i.found("lake", Institution(
        "Reed Pilots", "A school kept by lake households", "pier",
        "Train pilots for the spring crossing.", "Fish dues on the ferry stairs.",
        "Three villages cut off at high water",
        "The new pilots hang their first broken pole from the rafters.",
        teaching="Take the boat around a submerged post by following the slack water.",
    ), founder="keeper", powers=("appoint", "examine"), reason="Liu built the first floats.")
    i.grant("lake", "examiner", "visiting assessor", by="keeper", powers=("examine",),
            reason="The province pays for a pilot's bed.")
    a.publish("intake", "lake", Standard(
        "Intake at the oar", ("draw lake qi",),
        "A visible ripple under the mirror, at rest or under a working oar.",
    ), by="keeper")
    a.open("bed", "lake", Opening(
        "resident pilot pupil", 1, "The spring intake",
        "Tuition and injury care paid. Sleep on the pier. No wages. Return the sash to leave.",
        ("Wake for the dawn watch.", "Mend one basket a week."), "The noon tide",
        requires=("intake",),
    ), by="keeper")
    a.open("sums", "lake", Opening(
        "day tutor", 1, "An exchange with the ferry clerk",
        "Two coppers a morning, free to send home. Dinner on the pier. Sleep at home.",
        ("Teach the children to count ferry loads.",), "Any day before the boats leave",
    ), by="keeper")
    c.roots.set_root("applicant", SpiritRoot(
        ("water",), "Good", "A fine fork at the heel", "Draws on each change of direction.",
        latent="A hidden fold can form a third fin.", concealed_by="It opens in deep water only.",
    ), cause="Fan grew up walking a line of swaying boats.")
    r = c.roots
    r.offer("still", "applicant", "examiner", RootTest(
        "Lake mirror", "Hold both feet still.", "Intake in a resting stance",
        "Direction never changes.",
    ))
    r.answer("still", "accept")
    r.examine("still", "A single line of light lies straight across the bowl.",
              interpretation="No visible intake at rest.", confidence="Clear water")
    r.disclose("still", "applicant", source="Ku's slip", fields=("observation", "interpretation"))
    r.disclose("still", "keeper", source="Ku's slip")
    a.assess("intake", "applicant", by="examiner", evidence=r.report("still").observation,
             reason="I saw no ripple at rest.", witnesses=("applicant",))
    r.offer("swing", "applicant", "keeper", RootTest(
        "Lake mirror", "Take an oar and turn with the boards.", "Intake on the turn",
        "The mirror shows surface movement only.",
    ))
    a.invite("berth", "bed", "applicant", by="keeper")
    a.invite("work", "sums", "applicant", by="keeper")
    c.tell("applicant", "bed", "Zhao",
           "They've one empty bed. I can pay my boatman to wait until noon. After that I walk.")
    c.tell("applicant", "terms", "The board",
           "Dawn watch and one basket to mend each week. Meals, lessons and care for injuries. "
           "No wage. Hand back the sash and you can go.")
    c.tell("applicant", "sums", "The ferry clerk",
           "I'd pay two coppers a morning if you'll teach the little ones sums. Take them home "
           "after dinner, the coppers I mean. I've enough children to count as it is.")
    c.tell("applicant", "oar", "Aunt Liu",
           "That mirror's only seen you standing still. Shall I untie the pier so you can try "
           "with an oar? It'll show the surface ripple when you turn.")
    return c


def take_oar(c: Chronicle, *, recognised: bool = True) -> Finding:
    """Play out an agreed demonstration and one possible response from the deciding examiner."""
    if type(recognised) is not bool or c.admissions.qualified("intake", "applicant"):
        raise ValueError("start with the disputed result")
    by = "keeper" if recognised else "examiner"
    c.institutions.require("lake", by, "examine")
    for who in ("applicant", "examiner", "keeper"):
        if (c.atlas.position(who) != "pier" or not c.people._active(who).mind.can_direct(who)
                or "sight" not in c.people.body(who).senses):
            raise ValueError("the full demonstration needs both witnesses and Fan at the pier")
    r = c.roots
    result = r.examine("swing", "Each turn pulls a crescent across the bowl.",
                       interpretation="Intake at the turn.", confidence="Repeated on both tacks")
    r.disclose("swing", "examiner", source="Liu's copy")
    r.disclose("swing", "applicant", source="Liu's copy",
               fields=("observation", "interpretation", "limit"))
    decision = c.admissions.assess(
        "intake", "applicant", by=by, evidence=result.observation,
        credit=("draw lake qi",) if recognised else (), witnesses=("applicant", "examiner", "keeper"),
        reason=("The board accepts a working oar." if recognised
                else "Bring me the same result on still water."),
        private=None if recognised else "Ku fears a review of last year's rejected applicants.",
    )
    c.people.perceive("applicant", "sight", "decision", "The written ruling", decision.reason)
    return decision
