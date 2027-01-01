"""A reproducible, playable campaign with two independent answers to a courier's question."""

from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory

from .archives import Archive, compare_checkpoints
from .campaign import new_campaign
from .directions import Clause
from .endurance import Pace
from .era_scale import DAY
from .rulings import Factor
from .save_files import read_journal, save_new
from .turn_checks import Attempt
from .turns import Step
from .verification import CampaignCheck, verify_campaign
from .wayfarer_trade import offers


@dataclass(frozen=True, slots=True)
class _Opening:
    form: str
    training: str
    road: str
    spar: int
    drill: int
    unaided_address: str


# Fixed inputs only. The same rules as in free play settle the exchange and the watch.
OPENINGS = {
    "tern": _Opening("", "", "net", 1, 5, "quay"),
    "quince": _Opening("fox", "practitioner", "pear", 6, 7, "bazaar"),
    "basin": _Opening("human", "teacher", "dust", 9, 9, "quay"),
    "crown": _Opening("eel", "adept", "kelp", 10, 11, "bazaar"),
    "roof": _Opening("ember", "untrained", "flame", 14, 13, "quay"),
    "tables": _Opening("crane", "initiate", "wing", 17, 15, "bazaar"),
    "grove": _Opening("sapling", "adept", "sprout", 20, 17, "bazaar"),
}


@dataclass(frozen=True, slots=True)
class Playtest:
    origin: str
    spar: str
    practice: str
    price: int
    courier: str
    unaided_address: str
    check: CampaignCheck

    def render(self):
        return (f"{self.origin} · spar {self.spar} · practice {self.practice} · "
                f"purchase {self.price} copper · {self.check.events} events\n"
                f"  {self.courier} after 90 days · {self.unaided_address} without help "
                "· quay after two shared watches")


def _require(condition, stage):
    # Release checks must still run when launched with python -O.
    if not condition:
        raise ValueError(f"campaign check failed during {stage}")


class _Road:
    def __init__(self, book, point):
        self.book = book
        self.point = point

    def play(self, action, *, retry=False, **options):
        before = self.point
        request = f"road/{before.revision}"
        result = self.book.play(before, request, action, **options)
        _require(not result.repeated and result.point.revision == before.revision + 1, action)
        if retry:
            repeated = self.book.play(before, request, action, **options)
            _require(repeated.repeated and repeated.point == result.point, "retry")
        self.point = result.point

    def go(self, way, **options):
        self.play("journey", way=way, **options)

    def turn(self, key, step):
        self.play("turn", key=key, words=step.clause.text, steps=[step.record()],
                  limits="Only this step, then stop.")

    def reopen(self):
        p = self.point
        self.book = Archive(self.book.path, p.campaign, rules=p.rules, branch=p.branch)
        actual = self.book.load()
        _require(actual == p, "cold archive restore")
        return actual.session()


def _lesson(road, life, opening):
    partner = "housemate" if opening.form else "cousin"
    goal = "Slip past the practice guard to catch the red cord."
    touch = Attempt(goal, "The cord comes free.", opponent=partner,
                    scale="One friendly exchange.", stake="Take the loose cord.",
                    danger="Lose your footing.", partial="Only one thread comes free.",
                    failure="Your partner keeps the cord.",
                    terms=(Factor("preparation", 1, "I saw how it was tied."),),
                    defence=(Factor("circumstances", 1, "The post protects the left side."),))
    stamina = life.reserves.get("player", "stamina").amount
    road.turn("cord", Step(Clause("act", goal), touch, duration=1, face=opening.spar,
                           paces=(Pace("player", "stamina", 1, draw=2),)))
    road.play("remember", key="Listen for the ferry bell", after=5)
    drill = road.point.session().balance.step("player", mode="brisk", face=opening.drill)
    road.turn("lesson", drill)
    stopped = road.reopen()
    _require(stopped.intervals.current() and stopped.intervals.current().elapsed == 5
             and not stopped.turns.history("lesson"), "interrupted drill")
    road.play("continue", retry=True)
    c = road.point.session()
    _require(c.now == 16 and c.training.get("foundation").spent == 15
             and c.reserves.get("player", "stamina").amount == stamina - 5, "lesson costs")
    spar, = c.turns.history("cord")
    lesson, = c.turns.history("lesson")
    _require((spar.face, lesson.face) == (opening.spar, opening.drill), "recorded dice")
    return spar.result, lesson.result


def _market(road, opening):
    road.go("rest")
    road.go("low", seed=opening.road)
    before = road.point.session()
    land = before.exploration.land(before.atlas.position("player"))
    item = next((row for row in offers(before, land) if row.stall.endswith("/stall")), None)
    _require(item is not None, "opening market stock")
    road.go("buy", retry=True)
    after = road.point.session()
    _require(before.markets.balance("player") - after.markets.balance("player") == item.price
             and before.harvest.available(item.stock) - after.harvest.available(item.stock) == 1
             and any(name == item.name and n == 1 for _, name, n in after.exploration.pack()),
             "one purchase at the quoted price")
    road.go("city")
    road.go("streets")
    # Let the porter finish work and start both letter rounds at the same local hour.
    wait = (18 * 60 - road.point.session().reading("sky")) % DAY
    if wait:
        road.go("wait", option=str(wait))
    road.go("meet")
    road.go("talk", option="courier")
    road.play("speak", words="Do you ever write to yourself?")
    return item.price


def _rains(road, help_out, expected):
    for evening in range(2):
        if evening:
            road.go("wait", option=str(DAY))
        if help_out:
            road.go("lendhand", option="courier")
        else:
            road.go("rest")
    road.go("homes")
    before = road.point.session()
    town = before.urban.at(before.atlas.position("player"))
    cast = before.neighbours.residents(town.hub)
    courier, pupil = cast["courier"], cast["seeker"]
    road.play("remember", key="Check the river mark", after=43 * DAY)
    goal = "Stay with the letter keepers through the rains."
    stay = Attempt(goal, "The rains have passed.", basis="The family offered a room for the season.")
    road.turn("rains", Step(Clause("act", goal), stay, duration=90 * DAY))
    mid = road.reopen()
    _require(mid.now - before.now == 43 * DAY and mid.turns.current() == "rains"
             and mid.intervals.current() and mid.intervals.current().elapsed == 43 * DAY
             and "Check the river mark" in mid.scenes.resume().render(), "day 43 reminder")
    road.play("continue", retry=True)
    c = road.reopen()
    _require(c.now - before.now == 90 * DAY and not c.turns.current()
             and len(c.turns.history("rains")) == 1, "90-day stay")
    friend = c.social.standing(courier, "player").get("friendship") == "friend"
    _require(friend == help_out and len(c.personality.history(courier + "/lodgings")) == 1
             and c.people.person(courier).homes == (town.site(expected),), "courier's choice")
    _require(c.progression.get(pupil).rank == 1 and c.progression.available(pupil),
             "independent pupil's advancement")
    return c, courier


def playtest(origin):
    """Return the keeper's report and a detached, playable Chronicle. No existing save is opened."""
    if origin not in OPENINGS:
        raise ValueError("choose one starting district for the playtest")
    opening = OPENINGS[origin]
    choices = dict(coins=24)
    if opening.form:
        choices.update(people=opening.form, training=opening.training)
    life = new_campaign(origin=origin, choices=choices, seed=4)
    with TemporaryDirectory() as folder:
        book = Archive(Path(folder) / "letters.db", origin, rules="Scale IX")
        road = _Road(book, book.start(life))
        spar, practice = _lesson(road, life, opening)
        price = _market(road, opening)
        junction = road.point
        other = book.fork(junction, "rest")
        alone = _Road(other, other.load())
        alternate, _ = _rains(alone, False, opening.unaided_address)
        _require(book.load() == junction, "branch isolation")
        together, courier = _rains(road, True, "quay")
        _require(together.now == alternate.now, "equal time on both branches")
        split = compare_checkpoints(alone.point, road.point)
        _require(split.competing and split.shared == len(junction.events)
                 and book.load(junction.revision) == junction, "branch history")
        road.go("quay")
        road.go("talk", option="courier")
        session = road.reopen()
        _require(session.scenes.addressed().body == courier, "return conversation")
        save = Path(folder) / "return.json.gz"
        save_new(session, save)
        raw = read_journal(save)
        _require(raw == session.dumps(compact=True), "compressed save")
        check = verify_campaign(raw)
        result = Playtest(origin, spar, practice, price, session.people.person(courier).name,
                          opening.unaided_address, check)
        return result, session
