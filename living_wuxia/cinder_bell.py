"""The Cinder Bell. One witness, two readings and five swords at a ruined kiln."""

from .background import (Ambition, Back, Challenge, Compact, Disclose, Gather, Invite,
                         Join, Launch, Ratify, Recount, Resolve, Scout, Seal, Sponsor)
from .chronicle import Chronicle
from .geography import Place
from .identity import Body, Person
from .institutions import Institution
from .motives import Heard, Affiliation, View
from .personality import Goal, Temperament
from .relationships import Response


def before_council(*, believe=True):
    """Only En's prior assessment of Zhi differs between the two openings."""
    if type(believe) is not bool:
        raise TypeError("choose how En regards Zhi's testimony")
    c = Chronicle()
    dawn = 6 * 60
    c.add_world("ridge", reading=dawn)
    c.atlas.add_place("kiln", Place("ridge", "Abandoned bell kiln"))
    c.atlas.add_place("gate", Place("ridge", "Shrine at Soot Pass"))
    human = Body("Human", senses=("sight", "hearing"))
    c.people.add_person("keeper", Person("Keeper of Soot Pass"), human, place="gate")
    for name in ("Lan", "Fu", "Rou", "Zhi", "En"):
        c.people.add_person(name.lower(), Person(name), human, place="kiln",
                            capacity=2 if name == "Rou" else 1)
    c.people.attach("rou", "shadow", Body("A sword shadow", senses=("hearing", "sight")),
                    place="gate", reason="Rou left her sword at the shrine under your care.")
    c.people.attend("rou", ("rou", "shadow"))

    def plan(at, name, actor, action, reason):
        c.background.plan(name, Ambition(actor, "kiln", reason, (action,)),
                          first=dawn + at, reason=reason)

    def school(name, form, purpose, support):
        return Institution(name, form, "kiln", purpose, support,
                           "Families displaced by the ash tide", "One sword, one voice")

    c.groups.prepare("bell", school("Cinder Bell", "Sword school", "Guard the pass",
                                    "Escort fees"), kind="society", capacity=5)
    c.groups.prepare("open", school("Open Gate", "Faction", "Teach the displaced",
                                    "Members' spare time"), kind="faction", origin="bell")
    c.groups.prepare("reed", school("Reed Scabbard", "Wandering school", "Free lessons",
                                    "Two travelling teachers"), kind="splinter", origin="bell")

    def answer(leader, group, actor, words):
        return Join(leader, group, "accept", "Count my sword in.", actor.title(), terms=words)

    first = "Found Cinder Bell with me? I'll keep the school seal until the vote."
    plan(1, "found", "lan", Gather("fu", "bell", first, "Lan"), "Keep the old road open.")
    plan(2, "sign", "fu", answer("lan", "bell", "fu", first), "Put the escort fees to work.")
    terms = "Take a place at Cinder Bell and a turn on the pass?"
    for at, recruit, craft in ((3, "rou", "sword"), (5, "zhi", "tracking"), (7, "en", "casting")):
        c.social.record("lan", recruit, craft, "proven", reason="Worked together on the ash road.")
        plan(at, f"find-{craft}", "lan", Scout("bell", craft, "proven", terms, "Lan"),
             f"Find a trusted hand at {craft}.")
        plan(at + 1, f"sign-{craft}", recruit, answer("lan", "bell", recruit, terms),
             "Guard the road through winter.")

    cause = "Will you stand with me inside the school for free instruction?"
    plan(9, "cause", "rou", Gather("zhi", "open", cause, "Rou"), "Teach the kiln families.")
    plan(10, "second", "zhi", answer("rou", "open", "zhi", cause), "My first lesson was a gift.")
    oil = "Oil for the beacon"
    plan(11, "beacon", "lan", Launch("bell", "oil", "en", oil, 6), "The beacon must burn tonight.")
    for at, who in ((12, "fu"), (13, "rou")):
        c.markets.fund(who, 4, "Escort wages")
        plan(at, f"give-{who}", who, Sponsor("en", 3, oil, keep=1, group="bell", aim="oil"),
             "Keep the last copper for supper.")

    c.social.confide("tunnel", "fu", "lan", "The potters' children sleep in the dry flue.",
                     understood="Keep the hiding place between us.", source="Fu")
    c.social.record("en", "lan", "discretion", "trusted", reason="Kept our accounts private.")
    c.social.record("en", "zhi", "testimony", "reliable" if believe else "doubtful",
                    reason="En remembers how Zhi gave evidence at the charcoal trial.")
    c.relationships.watch("en", Response(
        "report", "discretion", "unsafe", "Zhi heard Lan expose the refuge.",
        toward="lan", via="zhi", previous="trusted", subject="warning",
        when=(View("zhi", "testimony", "reliable"),)))
    plan(14, "breach", "lan", Disclose("zhi", "tunnel", "Lan"), "Ask the tracker to check the flue.")
    plan(15, "warn", "zhi", Recount("en", "lan", "disclosure", "warning",
         "Lan told me where the children hide. Fu asked her to keep it quiet.", "Zhi",
         on_subject="tunnel"), "Warn the bell founder without naming the hiding place.")

    keep = "Keep the paid escort school. Buy winter grain first."
    change = "Open the courtyard to every child of the kiln."
    plan(16, "stand", "lan", Challenge("bell", keep), "The pass must pay for its guards.")
    plan(17, "contest", "rou", Challenge("bell", change), "A lesson costs no grain.")
    plan(18, "fees", "fu", Back("bell", "lan", keep), "Feed five households.")
    plan(19, "lessons", "zhi", Back("bell", "rou", change), "Keep the promise to the families.")
    c.personality.set("en", Temperament(("safety", "continuity")), reason="Protect the refuge.")
    c.personality.pursue("fifth", "en", "kiln", (
        Goal("Replace Lan", "safety", (Back("bell", "rou", change),),
             requires=(View("lan", "discretion", "unsafe"),)),
        Goal("Retain Lan", "continuity", (Back("bell", "lan", keep),)),
    ), first=dawn + 20, reason="En casts the fifth sword.")
    plan(21, "count", "rou", Resolve("bell"), "Read the five marks on the slate.")

    c.personality.set("rou", Temperament(("teach", "depart")), reason="Teach before the snow.")
    close = "End Open Gate. Leave the oil with En."
    c.personality.pursue("close", "rou", "kiln", (
        Goal("Wind up the faction", "depart", (Compact("open", "release", "dissolve", close),),
             requires=(Heard("activity/count/1", statement="3 of 5 members of bell chose lan."),)),
    ), first=dawn + 22, reason="Lan held the seal. Ask Zhi whether to take the road.")
    plan(23, "release", "zhi", Ratify("open", "release", "accept", terms=close),
         "End the faction before seeking a new home.")
    plan(24, "seal", "rou", Seal("open", "release"), "Return the faction tablets.")
    leave = "Leave Cinder Bell with me and found Reed Scabbard? No claim on the school stores."
    c.personality.pursue("part", "rou", "kiln", (
        Goal("Teach on the road", "depart", (Gather("zhi", "reed", leave, "Rou"),),
             requires=(Heard("activity/close/1", source="release"),)),
    ), first=dawn + 25, reason="Take only our own swords.")
    plan(26, "road", "zhi", answer("rou", "reed", "zhi", leave), "A reed mat makes a fine school.")

    c.personality.pursue("shrine", "shadow", "gate", (
        Goal("Ring the school bell", "teach", (Invite("keeper", "request",
             "Cinder Bell chose me. Will you ring the bronze bell for our first free lesson?",
             "Rou"),), requires=(Affiliation("bell", "leader"),)),
        Goal("Borrow a courtyard", "depart", (Invite("keeper", "request",
             "Zhi and I have left Cinder Bell. May we teach under your peach tree until it snows?",
             "Rou"),), requires=(Affiliation("reed", "leader"), Affiliation("bell", "departed"))),
    ), first=dawn + 30, reason="Ask the keeper of the pass before taking the courtyard.")
    c.intervals.begin("watch", "keeper", dawn + 40, activity="Clean the shrine steps.",
                      limits="Stay at the gate.", interrupt_for="A visitor speaks.")
    return c


def cinder_bell(*, believe=True):
    c = before_council(believe=believe)
    if c.background.run().due != ("review/shrine/1",):
        raise RuntimeError("The keeper has yet to receive a question.")
    c.scenes.pause("keeper", "A line of ash crawls uphill against your broom. At the peach tree "
                   "it rises into the shape of a woman. The sword hanging above the shrine door "
                   "gives a single, clear note.",
                   location="Soot Pass · The Cinder Bell", company=(("shadow", "Rou's sword shadow"),),
                   last="request", awaiting="What do you say or do?")
    return c
