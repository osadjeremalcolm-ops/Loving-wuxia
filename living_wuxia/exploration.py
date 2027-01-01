"""Persistent roads beyond a starting district. A map belongs to its observer."""

from dataclasses import asdict
from fractions import Fraction
from secrets import token_hex

from .civilisations import ACTIVITIES, RIDES
from .urban_life import CHOICES
from .geography import label
from .market_tasks import offers as market_offers
from .harvest import _count
from .origin_peoples import KIN
from .wayfarer_lands import HOME, TERRAINS, Land, connect, generate
from .wayfarer_society import settle, society_view
from .wayfarer_trade import counters, market, market_view, offers
from .wayfarer_wilds import seed_wilds, wild_view


WAYS = ("high", "low", "back", "wild", "town", "cut", "survey", "gather", "rest", "buy", "import", "provisions", "labour", "herb", "greens",
        "guard", "practice", "meditate", "spar", "market", "grounds", "home",
        *RIDES, *ACTIVITIES, *CHOICES)
_GATES = {"ferry", "kiln", "clinic", "weir", "market"}
_LEGS = {"back": "/back", "wild": "/out", "town": "/in", "cut": "/cut"}
_SCHOOLS = ("birth-clan", "sect")
_SPAR = "One friendly bout to first touch at home. Bare hands. I will guard."


_GREETINGS = {
    "orchard": "If two branches grow together, whose family gets the fruit where they meet?",
    "steppe": "The last rider swore he saw two suns over the wells. What did you see?",
    "tidal": "Do you remember which way the water was moving when you set out?",
    "kiln": "Feel the heat through the paving? Can you tell which kiln woke first?",
    "heights": "Did the road sing under you too, or is it only our feet that set it off?",
    "forest": "How far back did you first hear the branches knocking together?",
    "river": "Did you pass the ferryman? He's been looking for a river that moved last winter.",
    "karst": "How many echoes came back when you crossed the hollow ground?",
}


def _home(c, body):
    p = c.lives.current(c.people.owner(body))
    origin = p.get("origin", "tern")
    if ((origin not in HOME and not (origin == "world" and p.get("biome") in TERRAINS))
            or c.atlas.place(c.atlas.position(body)).world != "sky"):
        raise ValueError("start from a resident's district on the Reed Sky")
    return origin


def stride(c, body):
    """Use the opening form's rate only while the traveller still has that form."""
    profile = c.lives.current(c.people.owner(body))
    if profile.get("origin") == "world":
        form, pace = profile["form_name"], int(profile["pace"])
    else:
        kin = KIN[profile.get("people", "human")]
        form, pace = kin.name, kin.minutes_per_effort if "origin" in profile else 5
    if c.people.body(body).form != form or pace < 1:
        raise ValueError("set a pace for the new body through a GM travel step")
    return pace


def _seed(value):
    if type(value) not in (int, str):
        raise ValueError("supply text or an integer for the world seed")
    return label(str(value))


class Exploration:
    """The keeper's founding records are independent of the traveller's itinerary."""

    def __init__(self, session):
        self._session = session
        self._seed = None
        self._lands = {}
        self._branches = {}
        self._sites = {}

    def land(self, place):
        """Original territory, even if its name or government has since changed."""
        return self._sites.get(label(place))

    def history(self):
        return tuple(self._lands.values())

    def _register(self, seed, start, land):
        c = self._session
        if (not isinstance(seed, str) or _seed(seed) != seed or self._seed not in (None, seed)
                or (land.origin not in HOME and land.origin != "world")
                or not land.trail or set(land.trail) - {"h", "l"}
                or land.prefix in self._lands or (start, land.way) in self._branches):
            raise ValueError("invalid or already occupied branch")
        parent = self.land(start)
        if parent:
            if (start != parent.town or land.gate != parent.gate or land.origin != parent.origin
                    or land.trail[:-1] != parent.trail):
                raise ValueError("start at the preceding settlement")
        elif land.gate != start or len(land.trail) != 1:
            raise ValueError("start at a district gate")
        p, a = land.prefix, c.atlas
        roll = c.censuses.latest(p + "/residents")
        if (land.seed != seed + "/" + p or land.biome not in TERRAINS
                or land.form not in TERRAINS[land.biome].forms
                or land.size not in ("town", "village", "hamlet")
                or type(land.bypass) is not bool or type(land.minutes) is not int
                or type(land.approach) is not int or type(land.population) is not int
                or roll.place != land.town or roll.totals.residents.low != land.population
                or c.people.community(p + "/locals").languages != (land.language,)
                or a.place(land.territory).name != land.name
                or a.place(land.town).name != land.town_name
                or a.place(land.wild).name != land.wild_name
                or not all(a.contains(land.territory, place) for place in (land.town, land.wild))
                or (p + "/cut" in a._routes) != land.bypass):
            raise ValueError("the founding record disagrees with the district")
        for key, source, dest, length in (
            ("/road", start, land.town, land.minutes), ("/back", land.town, start, land.minutes),
            ("/out", land.town, land.wild, land.approach), ("/in", land.wild, land.town, land.approach),
        ):
            route = a.route(p + key)
            if (route.origin, route.destination, route.duration) != (source, dest, length):
                raise ValueError("the road does not join the recorded sites")
        land.validate(c)
        self._seed = seed
        self._lands[p] = self._branches[start, land.way] = land
        for site in (land.town, land.wild, land.territory):
            self._sites[site] = land
        c._journal.append(["exploration", "register", seed, start, asdict(land)])

    def _replay(self, event):
        match event:
            case ["register", str() as seed, str() as start, dict() as fields]:
                self._register(seed, start, Land(**fields))
            case _:
                raise ValueError("unknown exploration event")

    def _gate(self, body):
        c = self._session
        site = c.atlas.position(body)
        parent = self.land(site)
        origin = _home(c, body)
        gates = _GATES if origin == "tern" else {"home", "market", "beyond"}
        if not (site == parent.town if parent else site in gates):
            raise ValueError("use the upper and lower roads from a settlement or starting district")
        return origin, site, parent

    def _default_seed(self, body):
        """A universal draft has already drawn a seed for this world."""
        if self._seed is not None:
            return self._seed
        c = self._session
        p = c.lives.current(c.people.owner(body))
        return p["world-seed"] if p.get("origin") == "world" else token_hex(16)

    def _road(self, body, way, seed):
        c = self._session
        origin, start, parent = self._gate(body)
        if seed is not None and self._seed not in (None, _seed(seed)):
            raise ValueError("this world already has a seed")
        existing = self._branches.get((start, way))
        if existing:
            return existing.prefix + "/road"
        world = self._default_seed(body) if seed is None else _seed(seed)
        gate = parent.gate if parent else start
        language = parent.language if parent else c.people.person(c.people.owner(body)).languages[0]
        biome = c.lives.current(c.people.owner(body)).get("biome")
        land = generate(world, origin, gate, language, way, parent, biome=biome)
        connect(c, land, start)
        settle(c, land, parent)
        market(c, land, parent)
        if c.economy.keys():
            from .living_world import roadside
            roadside(c, land)
        seed_wilds(c, land)
        self._register(world, start, land)
        return land.prefix + "/road"

    def _arrive(self, body, key):
        """A completed travel step can add reports. A plan or failed leg cannot."""
        c = self._session
        a = c.atlas
        route = a.route(key)
        land = self.land(route.destination)
        city = c.civilisations.at(route.destination)
        street = c.urban.at(route.destination)
        district = (route.destination in ("home", "market", "beyond")
                    and c.people._owners.get(body) in c.lives._current
                    and c.lives.current(c.people.owner(body)).get("origin") == "world")
        if not (district or street or city or land or self.land(route.origin) or c.civilisations.at(route.origin)):
            return ""
        if (a.position(body) != route.destination or a.previous_position(body) != route.origin
                or a.arrived(body) != c.now):
            raise ValueError("observe only the completed journey")
        owner = c.people.owner(body)
        if not c.people.mind(owner).can_sense(body):
            return ""
        a.report(owner, key, "Travelled this way.")
        here = a.place(route.destination)
        c.tell(owner, "journey", here.name, f"Arrived from {a.place(route.origin).name}.")
        if street and "sight" in c.people.body(body).senses:
            return c.urban.observe(body, route.destination)
        if city and "sight" in c.people.body(body).senses:
            return c.civilisations.observe(owner, route.destination)
        if not land or "sight" not in c.people.body(body).senses:
            return ""
        if route.destination == land.town:
            routes = ("/out", "/back")
            details = (here.description, society_view(c, land), market_view(c, land))
        elif route.destination == land.wild:
            routes = ("/in",)
            details = (here.description if c.traces.intact(land.prefix + "/mark") else "",
                       wild_view(c, land))
        else:
            return ""
        for suffix in routes:
            a.report(owner, land.prefix + suffix, "A sign beside the path.")
        observation = "\n".join(filter(None, details))
        c.tell(owner, "wayside", here.name, observation)
        return observation

    def _welcome(self, body):
        """One local question, only after the traveller has actually stopped here."""
        c = self._session
        site = c.atlas.position(body)
        land = self.land(site)
        if c.urban.at(site):
            return c.urban.welcome(body)
        if c.civilisations.at(site):
            return c.civilisations.welcome(body)
        if not land or site != land.town:
            return (), None
        owner = c.people.owner(body)
        person = land.prefix + "/steward"
        subject = land.prefix + "/welcome"
        if (c.known(owner, subject) or c.atlas._positions.get(person) != site
                or c.people._owners.get(person) != person
                or c.people.experience(person).state != "active"
                or not c.people.mind(person).can_direct(person)
                or not c.people.mind(owner).can_sense(body)
                or "hearing" not in c.people.body(body).senses
                or land.language not in c.people.person(owner).languages
                or not c.institutions.active(land.prefix + "/council")):
            return (), None
        name = c.people.person(person).name
        words = _GREETINGS[land.biome]
        parent = self.land(c.atlas.route(land.prefix + "/back").destination)
        if parent and parent.biome == land.biome:
            neighbour = c.atlas.place(parent.town).name
            if land.way == "high":
                words = f"How was the climb from {neighbour}? Could a loaded pack animal manage it?"
            else:
                words = f"Any word from {neighbour} about sharing the witness shelter?"
        c.scenes.say(subject + "/" + str(len(c._journal)), person, subject, words,
                     source=name, to=(body,), about=("wayside",))
        return ((person, name),), subject

    def _known(self, body):
        c = self._session
        owner, site = c.people.owner(body), c.atlas.position(body)
        land = self.land(site)
        if not c.people.mind(owner).can_sense(body) or "sight" not in c.people.body(body).senses:
            raise ValueError("use a GM travel plan with the senses available to this traveller")
        paths = {}
        if c.civilisations.at(site) or c.urban.at(site):
            return paths
        if land and site == land.wild:
            keys = ("town", "cut")
        elif land and site == land.town:
            keys = ("back", "wild")
        else:
            keys = ()
        for way in keys:
            key = land.prefix + _LEGS[way]
            if c.atlas.reports(owner, key):
                paths[way] = key
        if not land or site == land.town:
            self._gate(body)
            # A founder's grant locates the ruined court on the existing district
            # roads. A traveller needs an actual report for each direction.
            profile = c.lives.current(owner)
            if not land and ("founding" in profile or profile.get("origin") == "world"):
                for way, route in (("market", "beyond-market"), ("grounds", "market-beyond"),
                                   ("home", "market-home"), ("market", "home-market")):
                    if c.atlas.route(route).origin == site and c.atlas.reports(owner, route):
                        paths[way] = route
            for way in ("high", "low"):
                child = self._branches.get((site, way))
                key = child.prefix + "/road" if child else None
                paths[way] = key if key and c.atlas.reports(owner, key) else None
        return paths

    def _offers(self, body, site, land):
        c = self._session
        if land and site == land.town:
            return offers(c, land)
        if site == "market" and c.lives.current(c.people.owner(body)).get("origin") == "world":
            return counters(c, site, ("stall",))
        return ()

    def pack(self):
        """Loose, usable goods in this body's custody at the current stop."""
        c = self._session
        body = c.scenes.body()
        site = c.atlas.position(body)
        result = []
        for key in c.harvest._history:
            lot = c.harvest.lot(key)
            if (lot.place == site and lot.holder == body and lot.store is None
                    and c.harvest.available(key)):
                result.append((key, c.harvest.crop(lot.crop).name, lot.quantity))
        return tuple(result)

    def _teacher(self, body, school, duration=Fraction(1, 60_000)):
        c = self._session
        if (school not in _SCHOOLS or school not in c.institutions._history
                or c.atlas.position(body) != "home"
                or _home(c, body) != "world"):
            raise ValueError("choose a local instructor at your home branch")
        who, teacher = c.people.owner(body), school + "/teacher"
        seat = c.institutions.get(school)
        if teacher not in c.institutions.members(school, "instructor"):
            raise ValueError("the branch has no appointed instructor")
        c.institutions.require(school, teacher, "teach")
        if (who == teacher or seat.seat != "home" or who not in c.institutions.members(school)
                or c.people.owner(teacher) != teacher
                or teacher not in c.people.specialists(seat.teaching, present="home",
                                                       teaching=True, available=True)):
            raise ValueError("the instructor cannot give this lesson here")
        end = c.now + c.reference_duration("sky", duration)
        for actor, use in ((body, "strike"), (teacher, "guard")):
            c.harvest._present(actor, "home")
            c.endurance.require(actor, "practice", "combat", use)
            person = c.people.owner(actor)
            if (c.forces._free(person) > c.now or c.forces._booked(person, "sky", c.now, end)
                    or c.reserves.get(actor, "stamina").amount <= 0):
                raise ValueError("both participants need time and strength to practise")
        return teacher

    def _invitation(self, school):
        c = self._session
        prefix = f"spar/{school}/"
        return next((k for k in reversed(c.social._proposals) if k.startswith(prefix)), "")

    def offer_spar(self, school):
        """GM action. Record this instructor's invitation, leaving the player's answer open."""
        c = self._session
        body = c.scenes.body()
        teacher = self._teacher(body, school)
        if c.turns.current() or c.intervals.current() or c.requests.pending():
            raise ValueError("finish the current instruction before offering a lesson")
        old = self._invitation(school)
        if old in c.combat._fights and not c.combat.get(old).closed:
            raise ValueError("finish the current bout first")
        key = f"spar/{school}/{len(c._journal)}"
        location = c.scenes.resume().location
        name = c.people.person(teacher).name
        cast = dict(c.scenes._company)
        cast[teacher] = name
        c.social.propose(key, teacher, (teacher, c.people.owner(body)), _SPAR)
        c.social.answer(key, teacher, "accept")
        c.scenes.pause(body, f'{name} offers a lesson. “{_SPAR}”', location=location,
                       company=cast.items())
        return key

    def _sparring(self, body):
        """Show only current invitations. Never answer one during a lookup."""
        c = self._session
        if c.atlas.position(body) != "home":
            return
        for school in _SCHOOLS:
            key = self._invitation(school)
            if not key:
                continue
            proposal = c.social.proposal(key)
            who = c.people.owner(body)
            decisions = {r.person: r.decision for r in c.social.answers(key)}
            try:
                teacher = self._teacher(body, school)
            except (KeyError, ValueError):
                continue
            if (proposal.terms != _SPAR or proposal.proposer != teacher
                    or proposal.participants != (teacher, who) or decisions.get(teacher) != "accept"
                    or decisions.get(who) in ("withdraw", "decline")):
                continue
            fight = c.combat._fights.get(key)
            if fight and (fight.closed or set(fight.positions) != {body, teacher}):
                continue
            if any(f.key != key and not f.closed and b in f.positions
                   and f.positions[b].status == "engaged"
                   for f in c.combat._fights.values() for b in (body, teacher)):
                continue
            yield school, key, teacher

    def _spar(self, body, option):
        from .combat_moves import Fighter, Ground, Move, response
        c = self._session
        offers = [row for row in self._sparring(body) if not option or row[0] == option]
        if len(offers) != 1:
            raise ValueError("choose one current invitation from your home instructor")
        school, key, teacher = offers[0]
        if not c.social.agreed(key):
            c.social.answer(key, c.people.owner(body), "accept")
        if key not in c.combat._fights:
            c.combat.open(key, (Fighter(body), Fighter(teacher, at_mm=800)), purpose=_SPAR,
                          ground=Ground(c.atlas.place("home").name), sparring=True, first_touch=True)
        step = c.combat.step(key, body, teacher, Move("Try to touch the instructor's sleeve.",
                            tactic="touch"), reply=response("guard"))
        self._teacher(body, school, c.combat.assess(step.action).duration)
        return step

    def guide(self):
        """Local choices, last known route timings and past visits. Never generate a preview."""
        c = self._session
        body = c.scenes.body()
        if c.turns.current() or c.intervals.current():
            raise ValueError("finish the current work before setting out")
        owner = c.people.owner(body)
        site = c.atlas.position(body)
        a = c.atlas
        land = self.land(site)
        lines = [f"{a.place(site).name}  ◇  Paths",
                 f"Walking allowance  ·  {a.budgets(body).get('walk', 0)} min"]
        for way, key in self._known(body).items():
            if key is None:
                text = ("Follow the upper markers, 13–22 min" if way == "high"
                        else "Follow the lower channel, 8–17 min")
            else:
                report = a.reports(owner, key)[-1]
                text = a.place(report.route.destination).name
                if report.conditions.closed:
                    text += " · reported closed"
                elif report.route.duration:
                    text += f" · last reported {report.route.duration + report.conditions.delay} min"
            lines.append(f"{way}  ·  {text}")
        if land and site == land.wild:
            lines.extend(("survey  ·  Study the markers, 6 min",
                          "gather  ·  Take one ripe portion if available, 4 min"))
        for offer in self._offers(body, site, land):
            way = "import" if offer.stall.endswith("/imports") else "buy"
            lines.append(f"{way}  ·  One {offer.name}, {offer.price} copper")
        lines.extend(a.task + "  ·  " + a.description for a in market_offers(c, body))
        lines.extend(c.civilisations.guide(body))
        lines.extend(c.urban.guide(body))
        from .quiet_practice import quiet_guide
        lines.extend(c.balance.guide(body))
        lines.extend(quiet_guide(c, body))
        for school, key, teacher in self._sparring(body):
            what = "Continue with" if key in c.combat._fights else "Accept the invitation from"
            name = c.people.person(teacher).name
            lines.append(f"spar --option {school}  ·  {what} {name} · bare hands, first touch")
        for intensity in ("intense", "prolonged"):
            try:
                guard = c.combat_balance.guard(body, intensity)
            except (KeyError, ValueError):
                continue
            pace, = guard.paces
            lines.append(f"guard --option {intensity}  ·  1 min · {pace.draw / pace.per} stamina")
        lines.append("rest  ·  Rest here for 30 min")
        for i, (_, name, quantity) in enumerate(self.pack(), 1):
            lines.append(f"Cargo {i}  ·  {name} × {quantity}")
        seen = tuple(dict.fromkeys(row.source for row in c.known(owner, "journey")))
        if seen:
            lines.append("Visited  ·  " + " · ".join(seen))
        return "\n".join(lines)

    def _step(self, body, way, seed, carry, limit, line, order, option):
        from .turns import Buy, Clause, Pace, Step, Travel
        from .wayfarer_work import Fieldwork
        c = self._session
        site = c.atlas.position(body)
        land = self.land(site)
        known = self._known(body)
        if way not in ("high", "low") and seed is not None:
            raise ValueError("supply a seed only when setting out on an upper or lower road")
        if (way != "local" and line is not None) or (way != "trial" and order != ""):
            raise ValueError("use a district line only for local and an order only for trial")
        if way in ("guard", "practice", "meditate", "spar"):
            if carry or limit is not None:
                raise ValueError("cargo and travel limits belong to a journey")
            if way == "guard":
                return c.combat_balance.guard(body, option or "intense")
            if way == "spar":
                return self._spar(body, option)
            if way == "practice":
                return c.balance.step(body, mode=option or "measured")
            from .quiet_practice import quiet_step
            return quiet_step(c, body, option)
        if way in CHOICES:
            return c.urban.step(body, way, carry, limit, option)
        if option != "":
            raise ValueError("this activity takes no option")
        if (way in RIDES or way in ACTIVITIES
                or way in ("buy", "import") and c.civilisations.at(site)):
            return c.civilisations.step(body, way, carry, limit, line, order)
        if way in known:
            key = self._road(body, way, seed) if way in ("high", "low") else known[way]
            action = Travel(key, carry=carry, limit=limit)
            duration = action.check(c, body, action.bind(c, body))
            rate = stride(c, body)
            if c.reserves.get(body, "stamina").amount * rate < duration:
                raise ValueError("rest before attempting this journey")
            name = c.atlas.place(c.atlas.route(key).destination).name
            step = Step(Clause("act", f"Take the {way} path."), action, location=name,
                        paces=(Pace(body, "stamina", rate, draw=1),))
            return step
        if carry or limit is not None:
            raise ValueError("cargo and travel limits belong to a journey")
        if way in ("provisions", "labour", "herb", "greens"):
            for action in market_offers(c, body):
                if way == action.task:
                    action.check(c, body, action.bind(c, body))
                    return Step(Clause("act", action.description), action, paces=action.paces(body))
            raise ValueError("no such offer here")
        if way in ("buy", "import"):
            for item in self._offers(body, site, land):
                if item.stall.endswith("/imports") == (way == "import"):
                    action = Buy(item.stall, item.vendor, item.stock, 1, item.price)
                    action.check(c, body, action.bind(c, body))
                    return Step(Clause("act", f"Buy one {item.name} for {item.price} copper."), action)
            raise ValueError("that counter has no goods to sell")
        if way in ("rest", "survey", "gather"):
            action = Fieldwork(way, site)
            action.check(c, body, action.bind(c, body))
            return Step(Clause("act", action.description), action)
        raise ValueError("choose an available path or activity at this location")

    def go(self, way, *, seed=None, carry=(), limit=None, line=None, order="", option=""):
        """In-place play. Validate a new branch on a copy before adding any records."""
        c = self._session
        way, carry = label(way), tuple(carry)
        site = c.atlas.position(c.scenes.body())
        new_road = way in ("high", "low") and (site, way) not in self._branches
        if new_road and seed is None:
            seed = self._default_seed(c.scenes.body())
        options = dict(seed=seed, carry=carry, limit=limit, line=line, order=order, option=option)
        if (new_road or way in ("meet", "convene", "found", "spar")
                or (way in RIDES and (way, None) in c.civilisations._services(site))
                or (way == "streets" and site not in c.urban._towns)):
            probe = type(c).loads(c.dumps(compact=True))
            probe.exploration._plan(way, **options)
        return self._play(way, **options)

    def _play(self, way, **options):
        """Use on a disposable session, or after an in-place branch was checked."""
        return self._session.turns.play(self._plan(way, **options))

    def _plan(self, way, *, seed=None, carry=(), limit=None, line=None, order="", option=""):
        c = self._session
        body = c.scenes.body()
        way = label(way)
        if c.turns.current() or c.intervals.current() or c.requests.pending():
            raise ValueError("resolve the present work before exploring")
        if way not in WAYS:
            raise ValueError("unknown path")
        if limit is not None:
            _count(limit)
        _home(c, body)
        step = self._step(body, way, seed, carry, limit, line, order, option)
        key = f"path/{len(c._journal)}"
        c.turns.plan(key, body, step.clause.text, (step,), limits="Only this step.")
        return key


def explore(c, way, **options):
    """Run one authorised outing on a private working copy and return its Chronicle."""
    working = type(c).loads(c.dumps(compact=True))
    working.exploration._play(way, **options)
    return working
