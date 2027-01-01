"""Neighbourhood play in an existing province, capital or cultivation metropolis."""

from dataclasses import asdict, dataclass

from . import neighbours, sect_play, urban_careers, urban_house, urban_trades, urban_works
from .background import Ambition, Traverse
from .background_careers import _occupied
from .demography import apportion
from .geography import label
from .routines import Routine
from .sovereign_lands import DAY
from .turn_tasks import _attendance, _free, _same
from .urban_streets import LANES, MOVES, SITES, Town, generate, lay_out, parent, resident, route_id, streets

_MODULES = (urban_house, urban_trades, urban_careers, urban_works)
_TASKS = {key: module for module in (*_MODULES, neighbours, sect_play) for key in module.ACTIONS}
CHOICES = (*MOVES, *_TASKS, "wait")
_LEISURE = ("wait", "meal", "lodge", "sleep")
_GREETINGS = {
    "quay": ("wright", "They want a roof over the river steps. Who should pay when the piles split?"),
    "inn": ("host", "I have a room over the kitchens. Do you mind the sound of chopping at dawn?"),
    "homes": ("landlord", "If I left the old pear tree in your courtyard, would you tend it?"),
    "stage": ("player-of-beans", "Six beans between us. Do you know what the boat beats?"),
    "guild": ("foreman", "Look at the worn handle on that tool. Which hand do you suppose I favour?"),
    "hall": ("demonstrator", "Which part of the text did you find hardest to picture?"),
    "auction": ("auctioneer", "Shall I explain how we test each stone before the sale?"),
    "watch": ("bailiff", "Start with what you saw yourself. What was on the seal?"),
}


def _porter(c, town):
    """A five-day contract. Each morning and evening journey must succeed separately."""
    porter = resident(c, town, "porter", "quay", "Basket porter", motives=("income", "rest"))
    now = c.reading("sky")
    first = (now // DAY) * DAY + 8 * 60
    if first <= now:
        first += DAY
    c.atlas.set_budget(porter, "walk", 100, reason="Five daily journeys out and back.")
    for src, dest, start in (("quay", "bazaar", first), ("bazaar", "quay", first + 540)):
        route = route_id(town, src, dest)
        duration = c.atlas.route(route).duration
        goal = Ambition(porter, town.site(src), "Take the baskets to the market and back.",
                        (Traverse(route, town.site(dest), duration),), target=5)
        at = start + duration
        c.background.plan(porter + "/" + dest, goal, first=at, period=DAY, through=at + 4 * DAY,
                          reason="Five days on the market contract.")


@dataclass(frozen=True, slots=True)
class StreetTask:
    task: str
    site: str
    option: str = ""

    def __post_init__(self):
        label(self.site)
        if not isinstance(self.option, str) or self.task not in (*_TASKS, "wait"):
            raise ValueError("choose a supported street activity")
        if self.task == "wait":
            if (not self.option.isascii() or not self.option.isdecimal()
                    or len(self.option) > 4 or not 1 <= int(self.option) <= DAY):
                raise ValueError("use --option with 1 to 1440 minutes")

    @property
    def duration(self):
        return int(self.option) if self.task == "wait" else _TASKS[self.task].ACTIONS[self.task][0]

    @property
    def description(self):
        if self.task == "wait":
            return f"Wait here for {self.duration} minutes."
        return _TASKS[self.task].ACTIONS[self.task][1]

    def bind(self, c, body):
        town = c.urban.at(self.site)
        if not town:
            raise ValueError("visit a city street before attempting that activity")
        return body, c.people.owner(body), town.prefix

    def check(self, c, body, binding):
        self.validate(c, body, binding, start=c.reading("sky"))
        return self.duration

    def validate(self, c, body, binding, *, start):
        _same(self.bind(c, body), binding)
        c.harvest._present(body, self.site)
        c.endurance.require(body, self.task)
        if c.history.reading_at("sky", c.atlas.arrived(body)) > start:
            raise ValueError("stay at the premises throughout")
        if self.duration:
            _free(c, binding[1], "sky", start, start + self.duration)
        elif _occupied(c, binding[1], self.site, 0):
            raise ValueError("finish the current commitment first")
        if self.task != "wait":
            _TASKS[self.task].check(c, c.urban.at(self.site), body, self.task, self.option)

    def finish(self, c, body, event, binding, *, start):
        self.validate(c, body, binding, start=start)
        if c.reading("sky") != start + self.duration:
            raise ValueError("complete the activity first")
        if self.duration:
            people = neighbours.participants(c, c.urban.at(self.site), binding[1], self.task, self.option)
            visit = _attendance(c, event, Routine("sky", self.description, start, self.duration,
                                                  place=self.site, participants=people))
        if self.task == "wait":
            text = f"You wait {self.duration} minutes."
        else:
            text = _TASKS[self.task].finish(c, c.urban.at(self.site), body, self.task,
                                            self.option, event, start=start)
        if self.duration:
            c.calendar.add(*visit)
        c.tell(binding[1], "street", c.atlas.place(self.site).name, text)
        return text, "success"

    def record(self):
        return asdict(self)

    @classmethod
    def read(cls, record):
        return cls(**record)


class UrbanLife:
    def __init__(self, session):
        self._session = session
        self._towns = {}
        self._sites = {}
        self._walks = {}

    def at(self, site):
        """Only interior streets. The landing keeps its original sovereign services."""
        return self._sites.get(label(site))

    def history(self):
        return tuple(self._towns.values())

    def status(self, hub):
        return urban_works.status(self._session, self._towns[label(hub)])

    def damage(self, hub, *, reason, destroyed=False):
        """Record an adjudicated disaster, retaining wages, claims and routes out."""
        urban_works.damage(self._session, self._towns[label(hub)], reason=reason, destroyed=destroyed)

    def _register(self, town):
        c = self._session
        realm = c.civilisations.at(town.hub)
        if not realm or town.hub in self._towns:
            raise ValueError("expected a fresh city register")
        size = {realm.city: "city", realm.seat: "seat", realm.metropolis: "metropolis"}[town.hub]
        if (town.nation, town.language, town.form, town.size, town.seed) != (
                realm.prefix, realm.language, realm.form, size, realm.seed + "/streets/" + size):
            raise ValueError("this district belongs to another city")
        for code in SITES:
            place = c.atlas.place(town.site(code))
            if (place.parent != town.site(parent(code)) or place.world != "sky"
                    or not place.name.startswith(label(town.motif) + " ")):
                raise ValueError("the streets must belong to their recorded neighbourhoods")
        if (c.institutions.get(town.prefix + "/bench").seat != town.site("guild")
                or c.institutions.get(town.prefix + "/precinct").seat != town.site("watch")
                or c.districts.site(town.prefix + "/arcade").place != town.site("quay")
                or c.atlas.position(town.prefix + "/host") != town.site("inn")):
            raise ValueError("the district offices disagree with the roll")
        for key, route in streets(town):
            if c.atlas.route(key) != route:
                raise ValueError("the recorded street has different endpoints or costs")
            way = "streets" if route.origin == town.hub else route.destination.rsplit("/", 1)[-1]
            if route.destination == town.hub:
                way = "station"
            self._walks.setdefault(route.origin, {})[way] = key
        self._towns[town.hub] = town
        self._sites.update(dict.fromkeys((town.site(k) for k in SITES), town))
        c._journal.append(["urban", "register", asdict(town)])

    def _replay(self, event):
        match event:
            case ["register", dict() as data]:
                self._register(Town(**data))
            case _:
                raise ValueError("unknown urban event")

    def _enter(self, hub):
        c = self._session
        realm = c.civilisations.at(hub)
        if not realm:
            raise ValueError("start at a city landing")
        town = generate(realm, hub)
        lay_out(c, town)
        for module in _MODULES:
            module.setup(c, town)
        _porter(c, town)
        # A street is a portion of one city, never a second settlement.
        key = town.hub + "/residents"
        count = c.population.report(key).residents
        if count.low == count.high:
            weights = {"quay": 12, "bazaar": 9, "terrace": 6,
                       "other neighbourhoods": {"city": 73, "seat": 973, "metropolis": 9973}[town.size]}
            c.population.partition(key, "neighbourhoods", apportion(count, weights),
                                   source="The city landing's ward survey.")
        if c.practitioners._current(key):
            for name in LANES:
                for person in sorted(c.people.residents(town.site(name))):
                    c.practitioners.track(key, person, martial=False, source="Named on the ward roll.")
        self._register(town)

    def _notices(self, town, body):
        for module in _MODULES:
            yield from module.guide(self._session, town, body)

    def guide(self, body):
        c = self._session
        site = c.atlas.position(body)
        town = self.at(site)
        if not town and not c.civilisations.at(site):
            return
        if site not in self._walks:
            yield "streets  ·  Walk to the quay for inns, housing and the stage, 4–6 min"
            yield "The bazaar and the teaching terrace lie beyond the quay."
            return
        if town:
            yield from self._notices(town, body)
            yield from neighbours.guide(c, town, body)
            yield from sect_play.guide(c, town, body)
            if site == town.site("quay"):
                yield "The bazaar leads to the auction, night market and watch."
            if site == town.site("bazaar"):
                yield "The terrace leads to the guild, sect compound and practice hall."
            porter = town.prefix + "/porter"
            if c.atlas.position(porter) == site and c.people.experience(porter).state == "active":
                yield f"{c.people.person(porter).name}, a basket porter, is stacking empty panniers."
        for way, key in self._walks[site].items():
            route = c.atlas.route(key)
            condition = c.atlas.conditions(key)
            toll = "closed" if condition.closed else f"{route.duration + condition.delay} min"
            yield f"{way}  ·  {c.atlas.place(route.destination).name} · {toll}"
        if town:
            yield "wait --option MINUTES  ·  Stay here for up to one day"

    def observe(self, body, site):
        c = self._session
        town, owner = self.at(site), c.people.owner(body)
        for key in self._walks[site].values():
            c.atlas.report(owner, key, "The street sign at the turn.")
        place = c.atlas.place(site)
        text = "\n".join((place.description, *self._notices(town, body)))
        c.tell(owner, "wayside", place.name, text)
        return text

    def welcome(self, body):
        c = self._session
        site, owner = c.atlas.position(body), c.people.owner(body)
        town = self.at(site)
        company, line = neighbours.welcome(c, town, body)
        if line:
            return company, line
        code = site.rsplit("/", 1)[-1]
        if code not in _GREETINGS:
            return (), None
        role, line = _GREETINGS[code]
        person, topic = town.prefix + "/" + role, site + "/welcome"
        shift = {"stage": "table", "auction": "sale-hours", "guild": "hours", "hall": "lessons"}.get(code)
        if (c.known(owner, topic) or c.atlas._positions.get(person) != site
                or c.people._owners.get(person) != person or c.people.experience(person).state != "active"
                or not c.people.mind(person).can_direct(person) or c.turns.travelling(person)
                or not c.people.mind(owner).can_sense(body) or "hearing" not in c.people.body(body).senses
                or town.language not in c.people.person(owner).languages
                or shift and not c.calendar.active(town.prefix + "/" + shift)):
            return (), None
        name = c.people.person(person).name
        c.scenes.say(topic + "/" + str(len(c._journal)), person, topic, line, source=name,
                     to=(body,), about=("wayside",))
        return ((person, name),), topic

    def step(self, body, way, carry, limit, option):
        from .exploration import stride
        from .turns import Clause, Pace, Step, Travel
        c = self._session
        site = c.atlas.position(body)
        if way in MOVES:
            if option:
                raise ValueError("a street needs no further option")
            if way == "streets" and site not in self._towns:
                self._enter(site)
            key = self._walks.get(site, {}).get(way)
            if key is None:
                raise ValueError("choose a connecting street from the local board")
            action = Travel(key, carry=carry, limit=limit)
            duration = action.check(c, body, action.bind(c, body))
            rate = stride(c, body)
            if c.reserves.get(body, "stamina").amount * rate < duration:
                raise ValueError("rest before walking farther")
            name = c.atlas.place(c.atlas.route(key).destination).name
            return Step(Clause("act", f"Walk to {name}."), action, location=name,
                        paces=(Pace(body, "stamina", rate, draw=1),))
        if carry or limit is not None:
            raise ValueError("only journeys take cargo and travel limits")
        if way in ("convene", "found"):
            c.sects._open(self.at(site), body, way, option)
        if way == "meet":
            c.neighbours._found(self.at(site), body)
        action = StreetTask(way, site, option)
        duration = action.check(c, body, action.bind(c, body))
        paces = ()
        if duration and way not in _LEISURE:
            if c.reserves.get(body, "stamina").amount * 30 < duration:
                raise ValueError("rest before this activity")
            paces = (Pace(body, "stamina", 30, draw=1),)
        return Step(Clause("act", action.description), action, paces=paces)
