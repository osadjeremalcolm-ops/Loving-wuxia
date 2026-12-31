"""XI.15. Four guides already passed. Xiong has a turn left to teach."""

from dataclasses import replace

from .admissions import Finding, Opening, Standard
from .chronicle import Chronicle
from .geography import Place
from .identity import Body, Person, Practice
from .institutions import Institution

_TASKS = ("lead the crossing", "account for the party", "teach a false turn")


def lantern_court() -> Chronicle:
    c = Chronicle()
    c.add_world("wood", reading=5 * 60)
    c.atlas.add_place("yard", Place("wood", "The Lantern Court of Nine Tails",
                                    landmarks=("A map table made from a mulberry stump",)))
    for who, name, aim in (
        ("keeper", "Mao Lu", "Find people who will take the cold watch after she retires."),
        ("tutor", "Teacher Shi", "Teach one safe road to children who cannot read yet."),
        ("xiong", "Little Xiong", "Bring in enough silver to buy a second pair of night glasses."),
        ("yue", "Widow Yue", "Meet the potter's fee until her daughter's apprenticeship ends."),
        ("sui", "Sui", "Write directions that work even for a human nose."),
        ("mei", "Mei", "Display the court's mark over her night stall. Keep the stall."),
        ("ren", "Old Ren", "Learn shrine work while someone else keeps the accounts."),
        ("reed", "Reed", "Lead her first crossing on foot without her father's help."),
    ):
        form = (Body("Fox", senses=("sight", "hearing", "scent")) if who == "sui"
                else Body("Human", senses=("sight", "hearing", "touch")))
        c.people.add_person(who, Person(name, development=aim), form, place="yard")
    i, a = c.institutions, c.admissions
    i.found("court", Institution(
        "Lantern Court", "The night school at Nine Tails", "yard",
        "Lead the wood's travellers home after the lamps divide each road.",
        "Each caravan pays for a night of guidance.", "Families walking back from market",
        "The last person in each party tells a joke before the final count.",
        teaching="Cover a lamp and watch which of two shadows vanishes.",
    ), founder="keeper", reason="The road families named Mao keeper.", powers=("appoint",))
    i.grant("court", "tutor", "crossing examiner", by="keeper",
            powers=("examine",), reason="Shi wrote the illustrated directions.")
    i.grant("court", "xiong", "outer disciple", by="keeper",
            duties=("Polish the covered lamps.",), reason="A winter of day lessons.")
    a.publish("crossing", "court", Standard(
        "Lantern Court crossing certificate", _TASKS,
        "Witnesses to a safe return and a lesson the next guide can follow on foot.",
    ), by="tutor")
    for who, proof in (
        ("yue", "Taught the turn by the knock of two loose boughs."),
        ("sui", "Marked the places where a human should cover the lamp."),
        ("mei", "Used two paper cutouts of her stall to teach the turn."),
        ("ren", "Led the novice back to the tree in daylight and repeated the lesson."),
    ):
        a.assess("crossing", who, by="tutor", credit=_TASKS, witnesses=("reed",),
                 evidence=f"Returned with the full party and gave the count. {proof}",
                 reason="Reed found the return path with the lamp.")
        c.people.set_practice(who, "night guidance", Practice(True, travelling=True),
                              reason="Completed the crossing and taught a successor.")
    a.assess("crossing", "xiong", by="tutor", credit=_TASKS[:2], witnesses=("reed",),
             evidence="Led all six back by guiding them from above. Named all six at the gate.",
             reason="Reed could see neither the high fork nor the lamps from that angle.")
    a.open("pay", "court", Opening(
        "paid guide", 2, "The two retiring guides' stipends",
        "A silver string every fifth dawn. Keep your private pupils and send money home.",
        ("Take the cold watch.", "Escort the market party."), "Mao's noon sitting",
        requires=("crossing",), powers=("guide",),
    ), by="keeper")
    a.open("shrine", "court", Opening(
        "shrine apprentice", 1, "The shrine keeper will lodge one apprentice.",
        "Lodging and lamp oil. No wage.", ("Keep the outlying shrine's books.",),
        "On the keeper's next visit", requires=("crossing",),
    ), by="keeper")
    a.open("line", "court", Opening(
        "inner disciple", 1, "Invitation into the inner lineage",
        "Two private lessons a week. No promise of a paid watch.",
        ("Take a novice through the wood each month.",), "After the autumn gathering",
        requires=("crossing",),
    ), by="keeper")
    c.social.record("yue", "sui", "friendship", "Saves the crisp end of every bun for Sui.",
                    reason="Sui walked her daughter all the way to the pottery.")
    c.establish("chalk", "Shi keeps a second map in the lining of his cap. It shows no fork.")
    c.tell("xiong", "board", "From the court board",
           "Four certificates already sealed. Mao has two paid posts to fill at noon. "
           "The shrine offers a bed and no pay. The inner line meets after autumn gathering.")
    c.tell("xiong", "turn", "Teacher Shi",
           "All six back and six names right. Those marks stand. But you flew above the fork. "
           "How is Reed to find the way down here on her own two feet?")
    c.tell("xiong", "map", "Reed",
           "I can draw the road in ash if you'll hold the lamp. Or we could go back together.")
    return c


def explain_on_map(c: Chronicle, *, accepted: bool = True) -> Finding:
    """One attempted lesson. Shi can still ask for a walk if the display failed to convince."""
    a, p = c.admissions, c.people
    if type(accepted) is not bool or a.missing("crossing", "xiong") != _TASKS[2:]:
        raise ValueError("begin with only the explanation outstanding")
    c.institutions.require("court", "tutor", "examine")
    for who in ("tutor", "xiong", "reed"):
        if (c.atlas.position(who) != "yard" or not p._active(who).mind.can_direct(who)
                or not p.mind(who).can_sense(who) or "sight" not in p.body(who).senses):
            raise ValueError("the demonstration needs all three at the ash map")
    if "hearing" not in p.body("xiong").senses:
        raise ValueError("this continuation includes Shi's spoken verdict")
    c.advance(c.reference_duration("wood", 5))
    proof = ("Reed hid the little flame with a cup and walked two fingers to the true road."
             if accepted else "Reed followed the longer shadow as soon as the cup came away.")
    reason = ("Reed can show the turn herself. You have your certificate." if accepted else
              "Show Reed where to stand when she uncovers the flame. Try it at the actual fork.")
    result = a.assess("crossing", "xiong", by="tutor", credit=_TASKS[2:] if accepted else (),
                      evidence=proof, reason=reason, witnesses=("reed",))
    p.perceive("xiong", "sight", "lesson", "On the ash map", proof)
    p.perceive("xiong", "hearing", "lesson", "Teacher Shi", reason)
    if accepted:
        try:
            previous = p.practice("xiong", "night guidance")
        except KeyError:
            previous = Practice(False)
        p.set_practice("xiong", "night guidance", replace(previous, qualified=True, travelling=True),
                       reason="His flight and count stand. Reed repeated the new lesson.")
    return result
