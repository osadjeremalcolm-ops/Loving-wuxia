"""Two finite ambitions. A guild order and the final tests of an established practice."""

from dataclasses import dataclass
from random import Random

from .background_careers import Rehearse, _occupied
from .cultivation import Finding
from .geography import label
from .martial import Art, MASTERY
from .progression import Demonstration
from .routines import Routine
from .sovereign_lands import DAY


@dataclass(frozen=True, slots=True)
class GuildShift:
    """Follow the same lessons, supervision and funded orders as a visiting apprentice."""

    task: str
    tutor: str

    def __post_init__(self):
        label(self.tutor)
        if self.task not in ("apprentice", "observe", "assist", "prove", "commission"):
            raise ValueError("choose a guild undertaking")

    @property
    def minutes(self):
        from .urban_careers import ACTIONS
        return ACTIONS[self.task][0]

    def validate(self, c, body, place):
        town = c.urban.at(place)
        if not town or place != town.site("guild") or self.tutor != town.prefix + "/foreman":
            raise ValueError("choose the bench and its appointed witness")

    def reserved(self, c, protected):
        return self.tutor in protected

    def claims(self, c, body, place):
        prefix = c.urban.at(place).prefix
        return (f"person/{prefix}/foreman", f"fund/{prefix}/bench")

    def _answer(self, c, town):
        from .urban_careers import _trade
        return _trade(c, town).answer if self.task == "prove" else ""

    def blocked(self, c, body, place, protected):
        from .urban_careers import _check_trade
        town, who = c.urban.at(place), c.people.owner(body)
        if who in protected or self.reserved(c, protected):
            return "The worker and instructor must both be free to choose."
        if not c.people.mind(who).can_sense(body):
            return "The worker cannot observe this demonstration."
        if (key := c.turns.current()) and (pending := c.turns.pending(key)):
            action = pending[0].action
            if (getattr(action, "site", None) == place
                    and getattr(action, "task", "") in ("observe", "assist", "prove", "commission")):
                return "The instructor is supervising another sample."
        if _occupied(c, who, place, self.minutes):
            return "Another appointment conflicts with this shift."
        start = c.reading("sky") - self.minutes
        try:
            since = max(c.atlas.arrived(body), c.endurance.usable_since(body, self.task),
                        c.background._last_present.get(who, 0))
            if c.history.reading_at("sky", since) > start:
                return "The worker needs the whole session at the bench."
            _check_trade(c, town, body, self.task, self._answer(c, town), start=start)
            role = {"apprentice": "apprentice", "prove": "journeyman"}.get(self.task)
            if role and c.admissions.managed(town.prefix + "/bench", role):
                return "The bench now requires a separate application."
            if self.minutes:
                course = town.prefix + "/bench/" + who
                if c.training.available(course) < self.minutes:
                    return "This lesson needs uncommitted time."
        except (KeyError, ValueError) as exc:
            return str(exc)
        return ""

    def apply(self, c, body, place, key, reason):
        from .urban_careers import _teach
        town, who = c.urban.at(place), c.people.owner(body)
        if self.minutes:
            c.calendar.add("background/lesson/" + key, Routine(
                "sky", "Guild bench", c.reading("sky") - self.minutes, self.minutes,
                place=place, participants=(who,)))
        _teach(c, town, body, self.task, self._answer(c, town), key)
        return f"{c.people.person(who).name} · Guild bench · {self.task}"


@dataclass(frozen=True, slots=True, kw_only=True)
class HallExercise(Rehearse):
    """Record only the technique shown in this completed bout, separately from rank."""

    art: str
    level: str

    def __post_init__(self):
        super(HallExercise, self).__post_init__()
        label(self.art)
        if self.level not in MASTERY[:2] or not self.step:
            raise ValueError("name an introductory demonstration and its step")

    def validate(self, c, body, place):
        super(HallExercise, self).validate(c, body, place)
        c.martial.teaching(self.art)

    def blocked(self, c, body, place, protected):
        if issue := super(HallExercise, self).blocked(c, body, place, protected):
            return issue
        if c.training.get(self.course).remaining[0] != self.step:
            return "The earlier exercise is still unfinished."
        try:
            since = c.endurance.usable_since(body, "practice", self.art)
        except ValueError as exc:
            return str(exc)
        world = c.atlas.place(place).world
        if c.reading(world) - c.history.reading_at(world, since) < self.minutes:
            return "The whole exercise must follow recovery."
        if not c.martial.assess(body, self.art).possible:
            return "This form cannot perform the exercise."
        return ""

    def apply(self, c, body, place, key, reason):
        report = super(HallExercise, self).apply(c, body, place, key, reason)
        who = c.people.owner(body)
        old = c.martial.mastery(who, self.art)
        level = self.level if not old or MASTERY.index(old) < MASTERY.index(self.level) else None
        c.martial.demonstrate(who, self.art, self.work, level=level)
        return report


_FORMS = (
    Art("Willow Ferry", "Stay upright on a pitching deck.", "Yield with the first roll.",
        "Turn across the second roll.", "Settle a cup on a tilting plank.",
        "The cup stays level after the rocking plank is exchanged for a rolling drum.",
        "The turn needs room and a firm surface."),
    Art("Silent Kiln", "Secure a fragile load.", "Spread the shock of a sudden stop.",
        "Fold inward as the load lands.", "Catch a fired cup on a thin tray.",
        "The rim stays whole after a heavier cup falls from an unfamiliar height.",
        "The catch cannot absorb a weapon blow."),
    Art("Egrets at Dusk", "Land quietly.", "Dissipate the fall in a shallow arc.",
        "Lower the centre before contact.", "Drop onto a rack of loose tiles.",
        "The landing stays silent after the tiles are replaced with shell chimes.",
        "A loose surface can still give way."),
)


def setup(c, town, cast):
    from .background import Cross
    from .personality import Experience, Goal
    worker, pupil = cast["artisan"], cast["seeker"]
    first = c.reading("sky") // DAY * DAY + 9 * 60
    if first <= c.reading("sky"):
        first += DAY
    goals = []
    for task, aim in (("apprentice", "Enter the guild"),
                      ("observe", "Watch the master"),
                      ("assist", "Make a guided sample"),
                      ("prove", "Qualify as a journeyman"),
                      ("commission", "Earn a first paid order")):
        motive = "income" if task == "commission" else "craft"
        shift = GuildShift(task, town.prefix + "/foreman")
        requires = (Experience(goals[-1].aim, "success"),) if goals else ()
        goals.append(Goal(aim, motive, (shift,), target=1, requires=requires))
    c.personality.pursue(worker + "/order", worker, town.site("guild"), tuple(goals),
                         first=first, period=DAY, through=first + 7 * DAY,
                         reason="Put an independent piece before the bench master.")

    art = Random(town.seed + "/hall").choice(_FORMS)
    form, course, trial = pupil + "/form", pupil + "/practice", pupil + "/test"
    site = town.site("hall")
    c.martial.teach(form, art, origin="A working art adapted by the city's carriers.")
    c.training.begin(course, pupil, art.name, target=1, steps=("control", "transfer"))
    proof = Demonstration(art.strength, "Unassisted test on fresh equipment.", "independent",
                          "The trained response holds without the practice apparatus.")
    result = Finding(art.strength, "success", proof, proof.retained, functions=(art.name,))
    c.cultivation.prepare(trial, pupil, site, course, art.name, "A strain under sudden load.",
                          findings=(result,))
    drills = (HallExercise(course, art.drill, 45, step="control", art=form, level="Novice"),
              HallExercise(course, art.strength, 45, step="transfer", art=form, level="Familiar"))
    aims = (Goal("Control the movement", "cultivation", (drills[0],), target=1),
            Goal("Adapt to fresh equipment", "cultivation", (drills[1],), target=1,
                 requires=(Experience("Control the movement", "success"),)),
            Goal("Enter Body Tempering", "cultivation", (Cross(trial),), target=1))
    # This resident already spent years learning the method. These opportunities
    # concern the last test of lasting refinement, not a rate for beginners.
    at = first + 60
    c.personality.pursue(pupil + "/crossing", pupil, site, aims, first=at, period=2 * DAY,
                         through=at + 10 * DAY,
                         reason="Test years of conditioning away from the old supports.")


def details(c, town, who):
    """What a present resident can choose to show, without revealing private plans."""
    if who == town.prefix + "/seeker":
        key = who + "/form"
        art = c.martial.teaching(key).art
        level = c.martial.mastery(who, key) or "untested"
        realm = c.progression.get(who).current
        standing = realm.name if realm else "no confirmed refinement"
        if realm and art.name in c.progression.available(who):
            news = f"“{art.strength} I can still do it after a night away.”"
        elif level == "untested":
            news = "“Years of conditioning, and now they want to see what I can do without help.”"
        else:
            news = f"“{art.drill} That's the exercise. {art.limitation}”"
        return (f"{art.name} · {level} · {standing}. {news}",)
    if who == town.prefix + "/artisan":
        office = town.prefix + "/bench"
        if not c.institutions.active(office):
            return ("The bench has closed.",)
        trade = c.institutions.get(office).teaching
        if who in c.institutions.members(office, "journeyman"):
            delivered = c.personality.memory(who, "Earn a first paid order", "success")
            news = ("“My first piece went out under my own name. Eight copper.”" if delivered
                    else "“At last I can sign my own work. Now I need a customer.”")
            return (f"Journeyman at the bench · {trade}. {news}",)
        if who in c.institutions.members(office, "apprentice"):
            return (f"Guild apprentice · {trade}. “The master wants to see me work alone.”",)
        return ("“I’m still waiting for a place on the guild roll.”",)
    return ()
