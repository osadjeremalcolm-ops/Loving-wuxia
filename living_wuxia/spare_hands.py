"""XI.10. Two pairs, two crossings and a scout with a different question."""

from .bouts import Terms
from .chronicle import Chronicle
from .geography import Environment, Place, label
from .identity import Body, Person
from .institutions import Institution
from .routines import Routine

_PAIRS = {"blade": "Sun", "porter": "Sun", "cousin": "Heron", "dyer": "Heron"}


def spare_hands() -> Chronicle:
    c = Chronicle()
    c.add_world("brook", reading=8 * 60)
    c.atlas.add_place("ford", Place("brook", "Willow Ford"))
    c.atlas.set_environment("rain", Environment(
        "ford", "Cold rain", "The paper roof is beginning to bow.", "A storm over the mill.",
    ), reason="The first procession boats have taken shelter under the willows.")
    for key, name, work, motive in (
        ("blade", "Lin Xue", "Swordswoman of Six Courts", "Keep a clean ribbon record."),
        ("porter", "Pi", "Pupil of Shoulder Hill", "Win a procession sash for his mother."),
        ("cousin", "Lin Bing", "Fencer of the Narrow Yard", "Make Xue ask for a lesson."),
        ("dyer", "Zhen", "Silk dyer of White Steps", "Find out how wet the paper can get."),
        ("judge", "Qin", "Marshal of the river procession", "Find reliable partners."),
        ("scout", "Stone Ear", "Escort recruiter", "Find a bearer for a glass passenger."),
        ("vendor", "Madam Tong", "Fish seller", "Watch the two cousins race to the ribbon."),
    ):
        c.people.add_person(key, Person(name, occupations=(work,), development=motive),
                            Body("Human", senses=("hearing", "sight", "touch")), place="ford")
    c.institutions.found("parade", Institution(
        "Gathering of Spare Hands", "River festival", "ford", "Choose the procession bearers.",
        "Boat dues and a levy of rice paper.", "The keepers of six portable shrines.",
        "A bearer from each of two different schools must share the poles.",
    ), founder="judge", powers=("judge", "award"), reason="The boat families name Qin marshal.")
    c.bouts.challenge("pavilion", "blade", "cousin", Terms(
        "ford", "Two crossings at Willow Ford",
        "Keep the ribbon under your own roof and take it from the other pair.",
        "Footwork, empty hands and the two carrying poles.",
        "Weapons and direct strikes. The pair tearing the pavilion forfeits that crossing.",
        "Raise an open palm to yield. The bathhouse tends falls. Rest eight minutes between runs.",
        "Two marks win the lead sashes. A split gives each pair one procession day.", "judge",
    ), companions=("porter", "dyer"))
    for who in ("cousin", "porter", "dyer"):
        c.bouts.answer("pavilion", who, "accept")
    c.tell("blade", "draw", "Qin at the starting stones",
           "Sun carries the paper pavilion out. Heron carries a fresh one back. Take the "
           "ribbon or get your roof home with it. Tear the paper and your pair loses the run.")
    c.tell("blade", "rules", "The bathhouse notice",
           "Hands, footwork and poles. No weapons or blows. Palm up to yield. We tend falls. "
           "Eight minutes to rest between runs. Win both for the lead sashes or share the days.")
    c.tell("blade", "partner", "Pi, your partner",
           "Feel how heavy the roof is getting? I can see your cousin through the paper. "
           "She'll take the ribbon if we rush. Are you in?")
    return c


def _witness(c, who, sense):
    p = c.people
    if (c.atlas.position(who) != "ford" or not p._active(who).mind.can_direct(who)
            or sense not in p.body(who).senses):
        raise ValueError("check the observer's presence and senses at the ford")


def _free(read, key):
    try:
        read(key)
    except KeyError:
        return
    raise ValueError("the contest has changed")


def passage(c: Chronicle, *, ribbon_taken: bool, detail: str, torn_by=None, scout=False):
    """Record the keeper's ruling after the actual action. An observed tear takes priority."""
    detail = label(detail)
    if type(ribbon_taken) is not bool or type(scout) is not bool:
        raise TypeError("specify the ribbon and who saw the run")
    if torn_by is not None and label(torn_by) not in _PAIRS:
        raise ValueError("identify the participant responsible for the tear")
    i = c.institutions
    i.require("parade", "judge", "judge")
    _witness(c, "judge", "sight")
    if scout:
        _witness(c, "scout", "sight")
    try:
        first = i.decision("outward")
    except KeyError:
        first = None
    if first is None:
        _free(c.calendar.routine, "drying")
        leg, bearers, challengers = "outward", "Sun", "Heron"
    else:
        rest = c.calendar.routine("drying")
        if (first.institution != "parade" or first.result not in ("Sun", "Heron")
                or c.reading("brook") < rest.start + 8):
            raise ValueError("finish the first crossing and eight local minutes of rest")
        i.require("parade", "judge", "award")
        _free(i.decision, "sashes")
        leg, bearers, challengers = "return", "Heron", "Sun"
    _free(i.decision, leg)
    if torn_by is not None:
        winner = challengers if _PAIRS[label(torn_by)] == bearers else bearers
        reason = f"{c.people.person(label(torn_by)).name} tore the paper."
    else:
        winner = challengers if ribbon_taken else bearers
        reason = "The ribbon changed hands." if ribbon_taken else "The ribbon stayed in place."
    witnesses = ("judge", "scout") if scout else ("judge",)
    action, actor = "move", None
    if first is not None:
        if first.result == winner:
            action, actor = "win", "blade" if winner == "Sun" else "cousin"
        else:
            action = "draw"
    c.bouts.exchange("pavilion", action, detail, position=leg, actor=actor, witnesses=witnesses)
    ruling = i.decide(leg, "parade", by="judge", power="judge", question="Who earns the mark?",
                      procedure=f"{bearers} carried. A tear overrides the ribbon.",
                      result=winner, reason=reason, evidence=(detail,))
    if first is None:
        c.calendar.add("drying", Routine("brook", "Drying interval", c.reading("brook"), 8,
                                         place="ford", participants=tuple(_PAIRS)))
    else:
        i.decide("sashes", "parade", by="judge", power="award", question="Who leads?",
                 procedure="Two crossings, one mark apiece.",
                 result=winner if actor else "One day each", reason=f"{first.result}, then {winner}.",
                 implementation="award")
    if scout:
        c.people.perceive("scout", "sight", leg, "From the willow roots", detail)
    for who in (*_PAIRS, "vendor"):
        if (c.atlas.position(who) == "ford" and c.people.experience(who).state == "active"
                and c.people.mind(who).can_sense(who) and "hearing" in c.people.body(who).senses):
            c.people.perceive(who, "hearing", leg, "Qin", f"A mark to {winner}. {reason}")
    return ruling


def invite(c: Chronicle, who: str, *, reason: str):
    """A private offer to one participant after Stone Ear has witnessed a crossing."""
    who, reason = label(who), label(reason)
    if who not in _PAIRS or not any(
            "scout" in step.witnesses for step in c.bouts.get("pavilion").exchanges):
        raise ValueError("the scout needs a witnessed performance")
    _witness(c, "scout", "sight")
    _witness(c, who, "hearing")
    terms = "Will you carry a glass passenger to the ferry for three strings of cash?"
    c.social.propose("escort", "scout", ("scout", who), terms)
    c.social.record("scout", who, "escort", "Worth an offer", reason=reason)
    c.social.answer("escort", "scout", "accept")
    c.people.perceive(who, "hearing", "escort", "Stone Ear, quietly", terms)
