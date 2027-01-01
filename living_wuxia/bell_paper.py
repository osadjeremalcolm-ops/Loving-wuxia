"""The Paper Bell. Two disciples hear the same warning at the plum stakes."""

from .background import Ambition, Invite
from .background_careers import Rehearse
from .background_news import Relay
from .chronicle import Chronicle
from .geography import Place
from .identity import Body, Person
from .motives import Heard, View
from .personality import Experience, Goal, Reaction, Temperament


_WARNING = "A muleteer is tangled in the net under Ash Stair. The rope is fraying."
_RESCUE = "Call out the rope crew."
_PRACTICE = "Keep the paper bell silent over the plum stakes."


def _goals(who, name):
    challenge = ("One stroke for my run? I'm going to make this little bell forget its own name."
                 if who == "min" else
                 "One stroke on the next gust, please. I need to catch the stakes swaying.")
    return (
        Goal(_PRACTICE, "craft", (
            Rehearse(who, "Cross six stakes with a paper bell at the heel", 5),
        ), target=3),
        Goal(_RESCUE, "rescue", (
            Invite("keeper", "bell",
                   "Bo says there's a man in the net under Ash Stair. "
                   "Will you strike three for the ropes? I'll give up my run.", name),
        ), requires=(Heard("stair", statement=_WARNING),)),
        Goal("Ask for a timed run.", "trial", (
            Invite("keeper", "bell", challenge, name),
        ), requires=(Experience(_PRACTICE, "success", count=2),)),
    )


def bell_paper(*, trusts_runner=True) -> Chronicle:
    """Change only Min's opinion of Bo. Let the next request emerge in play."""
    if type(trusts_runner) is not bool:
        raise TypeError("choose whether Min trusts the runner's warnings")
    c = Chronicle()
    dawn = 5 * 60
    c.add_world("valley", reading=dawn)
    c.atlas.add_place("yard", Place("valley", "Ash Stair · Plum Stakes"))
    for who, name in (("keeper", "Gong keeper"), ("bo", "Bo"), ("qiao", "Qiao"), ("min", "Min")):
        c.people.add_person(who, Person(name), Body("Human", senses=("sight", "hearing")),
                            place="yard")

    # Neither account settles what is currently caught beneath the stair.
    c.tell("bo", "stair", "A charcoal porter", _WARNING)
    c.tell("qiao", "effigy", "The examiner",
           "I hung a straw muleteer in the lower net for the rescue trial.")
    c.social.record("bo", "min", "warnings", "reliable", reason="She spotted a rockfall.")
    c.social.record("min", "bo", "warnings", "reliable" if trusts_runner else "doubtful",
                    reason="Min's judgement after the false alarm at West Gate.")
    c.personality.set("qiao", Temperament(
        priorities=("rescue", "craft", "trial"),
        reactions=(Reaction("Qiao suspects the porter saw the examiner's dummy.",
                            when=(Heard("effigy"), Heard("stair", statement=_WARNING)),
                            avoid=("rescue",)),)),
        reason="Qiao has worked on a rope crew and knows how costly a false alarm can be.")
    c.personality.set("min", Temperament(
        priorities=("trial", "craft", "rescue"),
        reactions=(Reaction("Min will forfeit her run on a warning she trusts.",
                            when=(Heard("stair", statement=_WARNING,
                                        source="Bo, quoting A charcoal porter"),
                                  View("bo", "warnings", "reliable")),
                            prefer=("rescue",)),
                   Reaction("Min has stepped out of the trial to call for help.",
                            when=(Experience(_RESCUE, "success"),),
                            avoid=("trial", "craft")))),
        reason="Min needs a qualifying time today to race her elder sister at the pass.")
    for who, name, spacing, delivery in (("qiao", "Qiao", 10, 13), ("min", "Min", 12, 15)):
        c.training.begin(who, who, _PRACTICE)
        c.personality.pursue(who, who, "yard", _goals(who, name), first=dawn + spacing,
                             period=spacing, reason="Take another turn as the stakes come free.")
        c.background.plan(f"whisper-{who}", Ambition(
            "bo", "yard", "Warn the candidates between turns.", (Relay(who, "stair", "Bo"),)),
            first=dawn + delivery, reason="Bo whispers beside the waiting rail.")

    c.intervals.begin("gong", "keeper", dawn + 60, activity="Keep the gong until six.",
                      limits="Leave the mallet on its hook.", interrupt_for="A request to strike.")
    if c.background.run().reason != "question":
        raise RuntimeError("The watch ended without a request at the gong.")
    c.scenes.pause("keeper",
                   "Min catches the paper bell at her ankle just as the bean inside starts "
                   "to rattle. She looks up at the bronze gong. One stroke starts a timed run. "
                   "Three summon the rope crew and close the yard until noon.",
                   location="Ash Stair · The Paper Bell", company=(("min", "Min"),),
                   last="bell", awaiting="What do you say or do?")
    return c
