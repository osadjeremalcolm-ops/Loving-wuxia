"""Witnessed trade work and practical study under a city's existing licences."""

from dataclasses import dataclass
from random import Random

from .institutions import Institution
from .professions import CraftLesson
from .routines import Routine
from .sovereign_lands import DAY
from .urban_streets import resident


ACTIONS = {
    "apprentice": (0, "Take an apprenticeship at the guild bench."),
    "observe": (30, "Watch the master's demonstration."),
    "assist": (30, "Complete the supervised sample."),
    "prove": (30, "Submit an independent sample."),
    "commission": (60, "Complete an order from the guild book."),
    "prepare": (0, "Arrange a licensed exercise at the compound."),
    "drill": (30, "Test a reading of the leaf in the practice hall."),
}
_STEPS = ("observe", "assist", "prove")
_HALL = "Supervision of practice models"


@dataclass(frozen=True, slots=True)
class _Trade:
    skill: str
    task: str
    lesson: str
    question: str
    options: tuple[str, str]
    answer: str
    test: str
    limit: str


_TRADES = {t.skill: t for t in (
    _Trade("Rain cape stitching", "Join two reedcloth panels",
           "Lay each higher row over the one below it so the water runs off.",
           "Which row should cover the seam?", ("upper", "lower"), "upper",
           "The lining stays dry under the test shower.", "No storm sails or large canopies."),
    _Trade("Lyre bridge fitting", "Seat a new bridge on a practice lyre",
           "Listen for a buzz. A rocking foot needs a thin shim before the strings go on.",
           "One foot lifts under pressure. Shim it or tighten the string?", ("tighten", "shim"), "shim",
           "Both feet stay flat and the string rings clear.", "Practice lyres with wooden bridges only."),
    _Trade("Moon paper sizing", "Prepare a sheet for the night scribes",
           "Wet sizing traps the luminous ink in beads. Wait until the shine fades.",
           "The surface still gleams. What next?", ("ink", "wait"), "wait",
           "The test stroke glows from end to end.", "Small sheets for the night desk only."),
    _Trade("Incense seal packing", "Lay a continuous ash clock in a bronze tray",
           "Even a hairline gap will stop a burning trail. Patch breaks with loose powder.",
           "A crescent of bare bronze shows. Patch the gap or press the rest?", ("patch", "press"), "patch",
           "The trail burns to the last turn.", "Ordinary household timings only."),
)}

# Each reading is a claim about the small model in front of the student.
# The legacy keeps their interpretation separate from the original page.
_EXERCISES = {
    "Needle Rain": (
        ("What should go through each ring?", "thread", "shadow", "shadow",
         "The shadow can cross all three eyes while their rims stay wet."),
        ("What colour marks the bank before the repair?", "indigo", "gold", "indigo",
         "The painted line predates the gold seam."),
        ("Which stream needs a head start?", "near", "far", "far",
         "Giving the far stream an extra breath quiets the basin.")),
    "Ashen Wing": (
        ("Fold the wing beside the candle or the one across the bird?", "beside", "across", "beside",
         "The outer wing catches the sill draught."),
        ("What distinguishes a working hinge from painted black?", "soot", "shadow", "soot",
         "A used vent leaves a trace inside the hinge."),
        ("Where should the hot current turn?", "tips", "brazier", "brazier",
         "The return path carries heat away from the feathers.")),
    "Hearing the Hollow": (
        ("How do you isolate the older note?", "cover", "open", "cover",
         "Covering the split removes the second voice."),
        ("Which mark means a deliberate rest?", "holes", "crescent", "crescent",
         "The crescent belongs to the score. The holes belong to the shutter."),
        ("When should the answering note begin?", "last", "first", "last",
         "The final falling dot marks the returning pulse.")),
    "Snow Bridge": (
        ("Which trail bends to spare the grain?", "wider", "narrower", "wider",
         "The wider track avoids the marked grain."),
        ("Where does a notch survive the scraping?", "year", "tip", "year",
         "The surviving notch sits beneath the original year."),
        ("Which bank thaws first?", "far", "near", "near",
         "The near end thaws after the traveller clears it.")),
}
_SCHOOLS = (("academy", "primer", "yard primer"), ("archive", "legacy", "copyist's register"),
            ("inner", "commentary", "inner commentary"))


def setup(c, town):
    p = town.prefix
    skill = Random(town.seed + "/bench").choice(tuple(_TRADES))
    mentor = resident(c, town, "foreman", "guild", "Bench master", skill=skill, teaching=True,
                      motives=("workmanship", "passing on the craft"))
    guild = Institution(town.motif + " Bench Guild", "craft guild", town.site("guild"),
                        "Certify one task at a time.", "Orders from local households", "Apprentices",
                        "A witness signs the worker's own piece.", teaching=skill)
    c.institutions.found(p + "/bench", guild, founder=mentor, powers=("appoint", "dismiss", "witness"),
                         reason="The makers entrust their orders to this bench.")
    c.markets.fund(p + "/bench", 40, "Five household orders at eight copper each.")
    instructor = resident(c, town, "demonstrator", "hall", "Practice attendant", skill=_HALL,
                          teaching=True, motives=("patience", "care of the teaching equipment"))
    for key, place, worker in (("hours", "guild", mentor), ("lessons", "hall", instructor)):
        c.calendar.add(p + "/" + key, Routine("sky", "Open bench" if key == "hours" else _HALL,
                       360, 960, period=DAY, participants=(worker,), place=town.site(place), welcome=True))


def _start(c, body):
    span = c.intervals.current()
    return span.start if span and span.body == body else c.reading("sky")


def _attend(c, town, body, action, skill, *, start=None):
    hall = action == "drill"
    hours = town.prefix + ("/lessons" if hall else "/hours")
    worker = town.prefix + ("/demonstrator" if hall else "/foreman")
    site = c.atlas.position(body)
    if start is None:
        start = _start(c, body)
    end = start + max(1, ACTIONS[action][0])
    shift = c.calendar.next(hours, start, participant=worker)
    if (not shift or shift.routine.place != site or not shift.routine.welcome
            or not shift.start <= start < end <= shift.end
            or c.calendar.busy(worker, "sky", start, end, serving=(hours,))
            or any(book.busy(worker, "sky", start, end) for book in (c.rosters, c.forces, c.districts))):
        raise ValueError("Choose a full session within the instructor's open hours.")
    if (worker == c.people.owner(body) or c.people._owners.get(worker) != worker
            or c.atlas.position(worker) != site or not c.people.mind(worker).can_direct(worker)
            or not c.people.mind(worker).can_sense(worker) or c.turns.travelling(worker)
            or c.history.reading_at("sky", c.atlas.arrived(worker)) > start
            or worker not in c.people.specialists(skill, among=(worker,), teaching=True, available=True)):
        raise ValueError("The instructor cannot supervise this session here.")
    if not hall:
        c.institutions.require(town.prefix + "/bench", worker, "witness")
    return worker


def _trade(c, town):
    guild = c.institutions.get(town.prefix + "/bench")
    if guild.seat != town.site("guild") or guild.teaching not in _TRADES:
        raise ValueError("The bench now works under a different charter.")
    return _TRADES[guild.teaching]


def _check_trade(c, town, body, action, option, *, start=None):
    who, office = c.people.owner(body), town.prefix + "/bench"
    trade = _trade(c, town)
    master = _attend(c, town, body, action, trade.skill, start=start)
    key = office + "/" + who
    if (action == "prove" and option not in trade.options) or (action != "prove" and option):
        raise ValueError("Only the independent sample needs one of the listed treatments.")
    if action == "apprentice":
        c.institutions.require(office, master, "appoint")
        if key in c.training.courses(who) or c.institutions.roles(office, who):
            raise ValueError("You have already taken a place at this bench.")
        return
    if key not in c.training.courses(who) or c.training.blockers(key):
        raise ValueError("You need an unobstructed apprenticeship here.")
    course = c.training.get(key)
    if course.goal != trade.skill:
        raise ValueError("The current bench teaches another trade.")
    if action == "commission":
        c.institutions.require(office, who, "take orders")
        if (course.remaining or who not in c.people.specialists(trade.skill, among=(who,))
                or c.markets.spendable(office) < 8):
            raise ValueError("A qualified worker and a funded order are required.")
    else:
        c.institutions.require(office, who, "learn")
        if (who not in c.institutions.members(office, "apprentice")
                or not course.remaining or action != course.remaining[0]):
            raise ValueError("Take the next unfinished apprenticeship step.")
        if action == "prove":
            for power in ("appoint", "dismiss"):
                c.institutions.require(office, master, power)
            if who in c.institutions.members(office, "journeyman"):
                raise ValueError("The journeyman's entry is already signed.")


def _lessons(c, town, who):
    """Only locally held, read and currently licensed material can be demonstrated."""
    art = c.institutions.get(town.nation + "/academy").teaching
    if art not in _EXERCISES:
        return
    for i, (code, material, page) in enumerate(_SCHOOLS):
        school = town.nation + "/" + code
        source = town.nation + "/" + material
        if (c.institutions.get(school).seat != town.hub
                or not c.institutions.has(school, who, "read " + page)
                or not c.legacies.admitted(source, who, page) or c.legacies.loss(source, page)):
            continue
        seen = [n for n, g in enumerate(c.legacies.glimpses(source, who)) if g.part == page]
        if seen:
            yield code, source, seen[-1], _EXERCISES[art][i]


def _lesson(c, town, body, action, option):
    who = c.people.owner(body)
    for code, source, index, exercise in _lessons(c, town, who):
        if action == "prepare" and option and option != code:
            continue
        key = town.prefix + "/model/" + who + "/" + code
        exists = key in c.training.courses(who)
        if action == "prepare" and not exists:
            return key, code, source, index, exercise
        if action == "drill" and exists and c.training.get(key).remaining:
            return key, code, source, index, exercise
    raise ValueError("Read a licensed local page, then prepare its model at the compound.")


def check(c, town, body, action, option):
    if not isinstance(action, str) or action not in ACTIONS or not isinstance(option, str):
        raise ValueError("Choose a registered lesson.")
    place = {"prepare": "compound", "drill": "hall"}.get(action, "guild")
    c.harvest._present(body, town.site(place))
    if not c.people.mind(c.people.owner(body)).can_sense(body):
        raise ValueError("Attend the demonstration in a sensing body.")
    if action in ("prepare", "drill"):
        key, _, _, _, exercise = _lesson(c, town, body, action, option)
        if action == "drill":
            c.endurance.require(body, "practice")
            _attend(c, town, body, action, _HALL)
            if option not in exercise[1:3] or c.training.blockers(key):
                raise ValueError("Resolve any obstacles and choose one treatment on the board.")
    else:
        _check_trade(c, town, body, action, option)


def _teach(c, town, body, action, option, event):
    who, office = c.people.owner(body), town.prefix + "/bench"
    master = town.prefix + "/foreman"
    key, trade = office + "/" + who, _trade(c, town)
    if action == "apprentice":
        c.training.begin(key, who, trade.skill, steps=_STEPS)
        c.institutions.grant(office, who, "apprentice", by=master, reason="Requested a training place.",
                             powers=("learn",), duties=("Return all practice pieces.",))
        return f"The guild enters you as an apprentice in {trade.skill}. Start with observe."
    independent = action in ("prove", "commission")
    mode = {"observe": "observed", "assist": "assisted"}.get(action, "independent")
    passed = action != "prove" or option == trade.answer
    result = {"observe": trade.lesson, "assist": "The master steadies the sample. " + trade.lesson,
              "prove": trade.test if passed else "The sample fails inspection. " + trade.lesson,
              "commission": trade.test + " The customer accepts the order."}[action]
    task = trade.task + (f" · {option}" if option else "")
    lesson = CraftLesson(trade.skill, mode, task, "Guild tools and prepared materials", result,
                         trade.limit, correction="" if passed else trade.lesson)
    completed = (action,) if passed and action in _STEPS else ()
    c.training.record(key, task, spent=ACTIONS[action][0], conditions=lesson.conditions,
                      guidance=None if independent else trade.lesson, completed=completed,
                      retained=(result,) if passed else ())
    c.professions.record(event, body, lesson, course=key, mentor=None if independent else master,
                         witnesses=(master,))
    if action == "prove" and passed:
        evidence = tuple(k for k in c.professions.portfolio(who, trade.skill)
                         if c.professions.get(k).course == key)
        scope = c.professions.assess(who, trade.skill, mode, evidence=evidence,
                                     reliable=trade.task, limits=trade.limit)
        if who not in c.people.specialists(trade.skill, among=(who,)):
            c.people.set_practice(who, trade.skill, scope.practice(), reason="Witnessed guild sample.")
        c.institutions.leave(office, who, "apprentice", by=master, reason="Completed the samples.")
        c.institutions.grant(office, who, "journeyman", by=master, powers=("take orders",),
                             reason="The independent piece passed inspection.")
        result += " You can now take paid orders with commission."
    elif action == "commission":
        c.markets.pay(office, body, 8, "Delivery of the household order.")
        result += " You receive eight copper."
    return result


def finish(c, town, body, action, option, event, *, start):
    check(c, town, body, action, option)
    if start + ACTIONS[action][0] != c.reading("sky"):
        raise ValueError("Complete the whole exercise first.")
    if action not in ("prepare", "drill"):
        if event in c.professions._records:
            raise ValueError("This exercise is already in the portfolio.")
        return _teach(c, town, body, action, option, event)
    who = c.people.owner(body)
    key, code, source, index, exercise = _lesson(c, town, body, action, option)
    question, a, b, answer, meaning = exercise
    if action == "prepare":
        c.training.begin(key, who, question, steps=("test the reading",))
        return f"The {code} model is ready. Visit the hall. {question} Try --way drill --option {a} or {b}."
    passed = option == answer
    c.training.record(key, question + " · " + option, spent=30, conditions="A small supervised model.",
                      completed=("test the reading",) if passed else (), retained=(meaning,) if passed else ())
    if not passed:
        return "The model contradicts your reading. Review the page and try again."
    c.legacies.reflect(source, who, index, reason="Tested on the teaching model.", meaning=meaning)
    return meaning + " The attendant records the successful demonstration."


def guide(c, town, body):
    site, who = c.atlas.position(body), c.people.owner(body)
    if site == town.site("guild"):
        office = town.prefix + "/bench"
        if not c.institutions.active(office):
            return ("The guild has closed.",)
        guild = c.institutions.get(office)
        trade = _TRADES.get(guild.teaching)
        if not trade or guild.seat != site:
            return ("The charter has changed.",)
        rows = [f"{guild.name} · {trade.skill} · 06:00–22:00."]
        if not c.calendar.active(town.prefix + "/hours"):
            return (*rows, "The shutters are closed.")
        key = office + "/" + who
        if key not in c.training.courses(who):
            rows.append("apprentice  ·  Learn at the guild bench. Return all practice pieces.")
        elif c.training.blockers(key):
            rows.append("Your apprenticeship is on hold.")
        elif c.institutions.has(office, who, "learn") and c.training.get(key).remaining:
            way = c.training.get(key).remaining[0]
            rows.append(f"{way}  ·  {trade.task}, 30 min")
            if way == "prove":
                rows.append(f"{trade.question} Use --option {' or '.join(trade.options)}.")
        elif c.institutions.has(office, who, "take orders") and c.markets.spendable(office) >= 8:
            rows.append("commission  ·  Complete one paid order, 60 min for 8 copper.")
        return tuple(rows)
    if site == town.site("compound"):
        rows = [f"prepare --option {code}  ·  Prepare a model of your licensed reading."
                for code, *_ in _lessons(c, town, who)
                if town.prefix + "/model/" + who + "/" + code not in c.training.courses(who)]
        if rows:
            return tuple(rows)
        if any(_lessons(c, town, who)):
            return ("Your models have been prepared. Visit the hall to test an unfinished reading.",)
        return ("A local appointment and a reading at the main desk precede model practice.",)
    if site == town.site("hall"):
        try:
            *_, exercise = _lesson(c, town, body, "drill", "")
        except ValueError:
            return ("Prepare a licensed exercise at the compound first.",)
        return (f"{exercise[0]} Use --way drill --option {exercise[1]} or {exercise[2]} · 30 min · 06:00–22:00.",)
    return ()
