"""Scale V. Two offers at the lamp yard, with time for one demonstration."""

from .census import Change
from .chronicle import Chronicle
from .examples import reed_sky
from .identity import Body, Person, Practice
from .intervals import Turning
from .services import Service


SKILL = "threading wickfire"
CONTACTS = ("yan", "rong", "wei", "jin")
YARD = "Willowwake · Lamp yard"
START = 17 * 60 + 40
PRIVATE = Service("willowwake", "Private wickfire demonstration", 3, provider="jin",
                  terms="Six minutes behind the screen", capacity=1)


def teachers(c):
    """Keeper's view. The lamp guild asks for Qi Gathering and a teaching practice."""
    return c.practitioners.match("willowwake", 3, SKILL, teaching=True, among=CONTACTS,
                                 function=SKILL)


def wickfire() -> Chronicle:
    """Lin has until the dusk bell to find out why the seventh lamp goes dark."""
    c = reed_sky(cosmology=True)
    c.advance(START)
    for place in ("willowwake", "quay"):
        c.censuses.project(place, Change(newly_absent=1, day_visitors=1),
                           source="Jin and Rong exchanged yards for the day.")
    c.practitioners.carry("willowwake", source="Both teachers keep their original homes.")
    for key, name, home, here, rank, basis in (
        ("lin", "Lin", "willowwake", "willowwake", 2, "Returns a current through the thumb."),
        ("yan", "Aunt Yan", "willowwake", "willowwake", 3, "Keeps a reserve between shifts."),
        ("rong", "Rong", "willowwake", "quay", 3, "Carries a charge from bank to bank."),
        ("wei", "Keeper Wei", "willowwake", "willowwake", 4, "Rebuilds a broken circuit in sleep."),
        ("jin", "Jin of Shell Bell", "quay", "willowwake", 3, "Retains qi between forms."),
    ):
        c.people.add_person(key, Person(name, homes=(home,)),
                            Body("Human", senses=("sight", "hearing")), place=here)
        functions = (SKILL,) if key in CONTACTS else ("return a current through the thumb",)
        c.progression.establish(key, rank, basis=basis, functions=functions)
        # Shell Bell Quay has no rank survey of its own. Jin stays on the
        # enclosing reach's roll even while teaching in Willowwake.
        series = "middle-reach" if home == "quay" else home
        c.practitioners.track(series, key, martial=False, source="The lamp guild's home roll")
    for key in CONTACTS:
        c.people.set_practice(key, SKILL, Practice(True, teaching=key != "wei", available=True),
                              reason="The guild lists Wei for repairs only." if key == "wei"
                              else "Takes pupils at today's lamp yard.")
    c.people.attach("jin", "moth", Body("Paper moth", senses=("sight",)), place="willowwake",
                    passive=True, reason="A second pair of eyes to spot breaks in the flame.")
    c.markets.fund("lin", 5, "Yesterday's lamp trimming")
    c.services.set("private", PRIVATE, reason="Jin's posted price")
    c.intervals.schedule("dusk", Turning("sky", START + 20, "The dusk bell",
                                         "Which lamps will the boat crews take out?"))
    for offer, who, words in (
        ("circle", "yan", "Join the circle, Lin. Eighteen minutes for the whole row, free."),
        ("private", "jin", "Three coppers and I'll show you alone in six minutes. Interested?"),
    ):
        c.social.propose(offer, who, (who, "lin"), words)
        c.social.answer(offer, who, "accept")
        c.scenes.say(offer, who, offer, words, source=c.people.person(who).name, to=("lin",))
    c.scenes.pause("lin", "Six blue flames lean into the rain. Your seventh lamp has gone "
                   "dark again. Twenty minutes to the dusk bell. Aunt Yan offers the whole "
                   "circle an eighteen-minute demonstration for free. A paper moth lands "
                   "on your thumb. Jin blinks when it blinks.",
                   location=YARD, company=(("yan", "Aunt Yan"), ("jin", "Jin of Shell Bell")),
                   last="private")
    return c


def join_circle(c):
    """Watch Yan's public demonstration free of charge."""
    return _watch(c, "circle", "yan", 18,
                  "Yan lets a loop of blue fire sag between the sixth and seventh lamps. "
                  "A gust pulls it taut. The last wick takes light.",
                  "How much slack would you leave for a crosswind?")


def hire_guest(c):
    """Pay Jin for a private demonstration, leaving more time before dusk."""
    return _watch(c, "private", "jin", 6,
                  "Behind the screen, Jin turns a shallow bowl beneath the lamps. The seventh "
                  "wick catches first in the reflection. A heartbeat later it burns above.",
                  "Where did the thread touch the water?")


def _watch(c, offer, who, minutes, observation, question):
    if c.scenes.resume("lin").local != START:
        raise ValueError("recover the opening offers")
    answers = {a.person: a.decision for a in c.social.answers(offer)}
    if answers.get(who) != "accept" or "lin" in answers:
        raise ValueError("confirm the invitation again")
    if who not in teachers(c).present:
        raise ValueError("the instructor cannot demonstrate here now")
    for body in ("lin", who):
        c.harvest._present(body, "willowwake")
    c.scenes._listener("lin", "sight")
    c.scenes._listener("lin", "hearing")
    c.scenes.unused("question")
    duration = c.reference_duration("sky", minutes)
    c.intervals.require_clear(duration)

    if offer == "private":
        if c.services.quote(offer).service != PRIVATE:
            raise ValueError("ask Lin about the changed price or terms")
        c.markets.buy(offer, "lin", who)
    c.social.answer(offer, "lin", "accept")
    c.advance(duration)
    name = c.people.person(who).name
    c.people.perceive("lin", "sight", SKILL, name, observation)
    c.scenes.say("question", who, "wick", question, source=name, to=("lin",))
    return c.scenes.pause("lin", observation, location=YARD, company=((who, name),), last="wick")
