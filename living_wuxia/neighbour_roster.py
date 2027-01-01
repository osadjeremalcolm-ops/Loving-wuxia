"""The six named lives on a landing's letter round. All are existing residents."""

from random import Random

from .background import SettleHome, Traverse
from .identity import Person, Practice
from .motives import View
from .origin_peoples import KIN, body
from .personality import Experience, Goal, Reaction, Temperament
from .sovereign_lands import DAY
from .urban_streets import route_id

# The surname of the two generations is shared. A partner keeps their own name.
_FAMILIES = ("Zhu", "Dou", "Lu", "Shen", "Ding", "Wei", "Qian", "Cheng", "Xu", "Jin",
             "Lin", "Meng", "Mu", "Zhuo", "Luo", "Xiang", "Tang", "Qiu", "Liao")
_NAMES = ("Hong", "Yue", "Nian", "Shu", "Wei", "Su", "Lan", "Xiao", "Lin", "Ru",
          "Xuan", "Xing", "Man", "Dong", "Xin", "Tong", "Qing", "Yun", "Fen")

ROLES = {
    "courier": ("quay", "Letter carrier", "Reading river marks", ("enterprise", "roots", "work")),
    "elder": ("homes", "Genealogist", "Reading seal script", ("family", "duty")),
    "heir": ("homes", "Copyist", "Making ink rubbings", ("family", "duty")),
    "partner": ("homes", "Bookbinder", "Stitching spines", ("family", "independence")),
    "seeker": ("hall", "Practice pupil", "Counting breaths", ("cultivation", "duty")),
    "artisan": ("guild", "Bench worker", "Sorting wood", ("craft", "income")),
}
_VOICES = {
    "honour": "If I give you my word, you can take it to the magistrate.",
    "curiosity": "I used to unpick every knot in the house just to learn how it held.",
    "privacy": "I'll speak for myself. Leave other people's names out of it.",
}
_STORIES = {
    "courier": (
        ("I used to sort letters on a ferry by the scent of the paper.",
         "I want a desk of my own where anyone can dictate a letter for a copper."),
        ("My first job was tracing the new channels after a flood.",
         "I mean to find an address for every boat family, even those that drift.")),
    "elder": (
        ("I was raised in a shrine where only the eldest child's name went on the wall.",
         "I want every child in our register to have a line of their own."),
        ("I once spent a winter matching washed-out seals to their owners.",
         "I'd like the next keeper to learn the names by ear as well as by ink.")),
    "heir": (
        ("I grew up making rubbings for families who could afford no stone.",
         "I plan to keep a second copy of the register above the flood line."),
        ("I spent my first wages buying a stranger's family book back from a paper mill.",
         "I want to reunite a whole shelf of loose pages with their families.")),
    "partner": (
        ("I learned binding from an aunt who sewed maps into the hems of coats.",
         "I want a workshop where my own seal goes on the cover."),
        ("I was apprenticed to an itinerant seller of opera books.",
         "I want to bind a songbook that lies open in a strong wind.")),
    "seeker": (
        ("I was the one who struck the time board for the night watch.",
         "I want to hear the change in a breath before a blow lands."),
        ("I learned counting from a diver who came up with a pearl in each fist.",
         "One day I mean to cross the winter current on one steady breath.")),
    "artisan": (
        ("I sorted wood by the pitch it made when struck.",
         "I want a journeyman's wage and the right to sign my own work."),
        ("My family travelled from fair to fair repairing folding stalls.",
         "I want a bench that stays in the same place from year to year.")),
}

_RUN = "Carry the morning letters"
_RETURN = "Bring the basket home"
_MOVE = "Take a room above the market"


def _register(c, town, role, surname, given, observer):
    site, job, skill, priorities = ROLES[role]
    rng = Random(town.seed + "/neighbours/" + role)
    manner = rng.choice(("curiosity", "privacy", "honour"))
    if role in ("partner", "courier") and not rng.randrange(2):
        priorities = (priorities[1], priorities[0], *priorities[2:])
    story, ambition = rng.choice(_STORIES[role])
    form = town.form if role in ("elder", "heir") or rng.randrange(2) else rng.choice(tuple(KIN))
    kin = KIN[form]
    age = (kin.elder + rng.randrange(5) if role == "elder"
           else rng.randint(kin.adult, kin.teacher))
    home = town.site(site)
    who = town.prefix + "/" + role
    person = Person(surname + " " + given, homes=(home,), languages=(town.language,),
                    origin=c.atlas.place(town.hub).name, upbringing=(story,),
                    occupations=(job,), familiar_skills=(skill,), development=ambition)
    c.people.add_person(who, person, body(dict(people=form, appearance=rng.choice(kin.appearances))),
                        place=home, reason="A name on the local letter round.")
    c.longevity.register(who, age, reason="Years lived before the first letter round.")
    c.souls.trace(who, who, basis="An independent resident.")
    reactions = ()
    if role == "courier":
        reactions = (
            Reaction("A friend is counting on me here.", (View(observer, "friendship", "friend"),),
                     prefer=("roots",), avoid=("enterprise",)),
            Reaction("I want a different doorstep.", (View(observer, "friendship", "grudge"),),
                     prefer=("enterprise",)),
        )
    c.personality.set(who, Temperament((*priorities, manner), reactions),
                      reason="What matters to this resident at the start of the round.")
    c.people.set_practice(who, skill, Practice(True, available=True), reason=story)
    c.progression.establish(who, 0, basis="No completed realm in the initial record.")
    return who


def create(c, town, observer):
    rng = Random(town.seed + "/letter-round")
    surnames = rng.sample(_FAMILIES, len(ROLES))
    names = rng.sample(_NAMES, len(ROLES))
    cast = {}
    for role, surname, given in zip(ROLES, surnames, names):
        if role == "heir":
            surname = c.people.person(cast["elder"]).name.split()[0]
        cast[role] = _register(c, town, role, surname, given, observer)
    series = town.hub + "/residents"
    if c.practitioners._current(series):
        for who in cast.values():
            c.practitioners.track(series, who, martial=(who == cast["seeker"]),
                                  source="On the local letter round.")
    _round(c, town, cast["courier"])
    return cast


def _round(c, town, who):
    """Four outward runs. On the fourth afternoon the carrier can change residence."""
    quay, bazaar = town.site("quay"), town.site("bazaar")
    now = c.reading("sky")
    first = now // DAY * DAY + 480
    if first <= now:
        first += DAY

    def walk(a, b):
        key = route_id(town, a, b)
        return Traverse(key, town.site(b), c.atlas.route(key).duration)

    outward, back = walk("quay", "bazaar"), walk("bazaar", "quay")
    c.atlas.set_budget(who, "walk", 4 * (outward.minutes + back.minutes),
                       reason="Four days on the letter round.")
    c.personality.pursue(who + "/letters", who, quay, (Goal(_RUN, "work", (outward,)),),
                         first=first + outward.minutes, period=DAY,
                         through=first + outward.minutes + 3 * DAY,
                         reason="Collect letters from the boats at eight.")
    afternoon = first + 420 + back.minutes
    c.personality.pursue(who + "/basket", who, bazaar, (Goal(_RETURN, "work", (back,)),),
                         first=afternoon, period=DAY, through=afternoon + 2 * DAY,
                         reason="Take the empty basket back at three.")
    c.personality.pursue(who + "/lodgings", who, bazaar, (
        Goal(_MOVE, "enterprise", (SettleHome(bazaar, leave=quay),),
             requires=(Experience(_RUN, "success", 3),)),
        Goal(_RETURN, "roots", (back,)),
    ), first=afternoon + 3 * DAY, reason="Weigh the market room against going home.")


def introduction(c, who):
    # Share only chosen public details. Leave later private keeper notes alone.
    profile = c.people.person_history(who)[0].record
    manner = c.personality.profiles(who)[0].temperament.priorities[-1]
    return f"“{profile.upbringing[0]} {profile.development} {_VOICES[manner]}”"


def round_news(c, who):
    successes = len(c.personality.memory(who, _RUN, "success"))
    if c.personality.memory(who, _MOVE, "success"):
        return ("“I took the room above the market. Send my letters there now.”",)
    if c.personality.history(who + "/lodgings"):
        return (f"“I made {successes} morning runs. I kept my old address.”",)
    return ("“Four mornings on the letter round, then I decide where to live. "
            "I leave the quay at eight and the bazaar at three.”",)
