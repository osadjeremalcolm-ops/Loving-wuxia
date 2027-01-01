"""Public transport along the Long Meridian, with persistent states on both banks."""

from dataclasses import asdict

from .geography import label
from .origin_peoples import KIN
from .sovereign_courts import border_open, court_view, govern
from .sovereign_houses import check as school_check, houses, houses_view
from .sovereign_lands import CONTINENT, Nation, classify, continent, feeder, generate, lines, settle
from .sovereign_trade import commerce, offers, trade_view
from .sovereign_work import CityTask, hiring, shift

RIDES = ("city", "capital", "metropolis", "east", "west", "local")
ACTIVITIES = ("petition", "trial", "accept", "decline", "work", "audit", "deliver", "read")


class Civilisations:
    def __init__(self, session):
        self._session = session
        self._states = {}
        self._sites = {}
        self._borders = {}
        self._stations = {}

    def at(self, site):
        return self._sites.get(label(site))

    def history(self):
        return tuple(self._states.values())

    def closed(self, key):
        connection = self._borders.get(key)
        return connection is not None and not border_open(self._session, *connection)

    def _register(self, realm):
        c = self._session
        realm.validate(c.exploration._seed)
        parent = self._states[realm.inland] if realm.index else None
        if (realm.index in self._states
                or c.people.body(realm.prefix + "/ruler").form != KIN[realm.form].name
                or (parent and realm.language != parent.language)
                or sum(r.area for r in self.history()) + realm.area > c.regions.get(CONTINENT).area_km2
                or c.people.community(realm.prefix + "/citizens").languages != (realm.language,)
                or c.institutions.get(realm.prefix + "/court").seat != realm.seat
                or c.institutions.get(realm.prefix + "/academy").seat != realm.city
                or c.institutions.get(realm.prefix + "/archive").seat != realm.seat
                or c.institutions.get(realm.prefix + "/inner").seat != (realm.metropolis or realm.seat)):
            raise ValueError("country does not agree with the founding register")
        roll = realm.prefix + "/residents"
        for place, name, number, series, above in (
            (realm.territory, realm.name, realm.population, roll, CONTINENT),
            (realm.city, realm.city_name, realm.provincial, realm.city + "/residents", roll),
            (realm.seat, realm.seat_name, realm.capital, realm.seat + "/residents", roll),
            (realm.metropolis, realm.centre_name, realm.centre, (realm.metropolis or "") + "/residents", roll),
        ):
            if not place:
                continue
            entry = c.censuses.latest(series)
            if (entry.place != place or entry.totals.residents.low != number
                    or number != entry.totals.residents.high or c.atlas.place(place).name != name
                    or c.atlas.place(place).parent != (CONTINENT if above == CONTINENT else realm.territory)
                    or c.population.membership(series).parent != above):
                raise ValueError("a city disagrees with its census or territory")
        routes = tuple(lines(realm, parent))
        if any(c.atlas.route(key) != route for key, route in routes):
            raise ValueError("the frontier routes do not match the survey")
        for key, route in routes:
            if parent and parent.seat in (route.origin, route.destination):
                self._borders[key] = realm, parent
        self._states[realm.index] = realm
        self._sites.update(dict.fromkeys(realm.sites, realm))
        c._journal.append(["civilisation", "register", asdict(realm)])

    def _station(self, town):
        c = self._session
        local = c.exploration.land(town)
        if not local or town != local.town or town in self._stations:
            raise ValueError("choose a new district station")
        for key, route in feeder(local, self._states[0]):
            if c.atlas.route(key) != route:
                raise ValueError("this station does not serve the provincial city")
        self._stations[town] = local
        c._journal.append(["civilisation", "station", town])

    def _replay(self, event):
        match event:
            case ["register", dict() as data]:
                self._register(Nation(**data))
            case ["station", str() as site]:
                self._station(site)
            case _:
                raise ValueError("unknown civilisation event")

    def _found(self, index, parent=None, local=None):
        c = self._session
        if not parent:
            continent(c)
        realm = generate(c.exploration._seed, index, (parent or local).language)
        settle(c, realm)
        for key, route in lines(realm, parent):
            c.atlas.add_route(key, route)
        govern(c, realm, parent)
        houses(c, realm, local)
        self._register(realm)
        commerce(c, realm, parent)
        classify(c, realm)
        return realm

    def _services(self, site):
        """Unsurveyed links have no key. Merely consulting the board creates nothing."""
        realm = self.at(site)
        if not realm:
            land = self._session.exploration.land(site)
            if land and site == land.town:
                yield "city", land.prefix + "/relay" if site in self._stations else None
            return
        p = realm.prefix
        if site == realm.seat:
            yield "city", p + "/province"
            if realm.metropolis:
                yield "metropolis", p + "/ascent"
            for way, delta in (("east", 1), ("west", -1)):
                peer = self._states.get(realm.index + delta)
                if not peer:
                    yield way, None
                elif peer.index == realm.inland:
                    yield way, p + "/inward"
                else:
                    yield way, peer.prefix + "/outward"
        elif site == realm.city:
            yield "capital", p + "/capital"
            if not realm.index:
                for land in self._stations.values():
                    yield "local", land.prefix + "/local"
        else:
            yield "capital", p + "/descent"

    def _route(self, site, way, line):
        c = self._session
        keys = [key for code, key in self._services(site) if code == way]
        if not keys or (line is not None and (way != "local" or type(line) is not int
                                               or not 1 <= line <= len(keys))):
            raise ValueError("choose an available service and district line")
        if len(keys) > 1 and line is None:
            raise ValueError("choose a district with --line from the departure board")
        key = keys[(line or 1) - 1]
        if key:
            return key
        if way == "city":
            land = c.exploration.land(site)
            hub = self._states.get(0) or self._found(0, local=land)
            for key, route in feeder(land, hub):
                c.atlas.add_route(key, route)
            self._station(site)
            return land.prefix + "/relay"
        parent = self.at(site)
        peer = self._found(parent.index + (1 if way == "east" else -1), parent)
        return peer.prefix + "/outward"

    def _notices(self, site):
        c = self._session
        realm = self.at(site)
        # The printed returns are dated. Later migration does not silently update the board.
        city = c.censuses.history(site + "/residents")[0].totals.residents.low
        census = (f"Opening roll · {city:,} here of {realm.population:,} in "
                  f"{c.atlas.place(realm.territory).name} · {realm.area:,} km² of territory.")
        return (census, court_view(c, realm, site), houses_view(c, realm, site), trade_view(c, realm, site))

    def observe(self, owner, site):
        c = self._session
        realm = self.at(site)
        for _, key in self._services(site):
            if key:
                c.atlas.report(owner, key, "Posted on the public departure board.")
        title = ("Provincial city" if site == realm.city else
                 "Capital" if site == realm.seat else "Cultivation metropolis")
        place = c.atlas.place(site)
        text = "\n".join(filter(None, (f"{title} · {c.atlas.place(CONTINENT).name}",
                                       place.description, *self._notices(site))))
        c.tell(owner, "wayside", place.name, text)
        return text

    def welcome(self, body):
        """Stop at one public desk. The examiner speaks once and cannot sign for the visitor."""
        c = self._session
        owner, site = c.people.owner(body), c.atlas.position(body)
        realm = self.at(site)
        if site == realm.city:
            key, desk = "/preceptor", "/academy"
            line = "The rain loosened the paste on our chart. Which strip would you put first?"
        elif site == realm.seat:
            key, desk = "/custodian", "/archive"
            line = "One branch has the archive key, the other has the rents. Whose copy would you trust?"
        else:
            key, desk = "/master", "/inner"
            line = "If your teacher and the oldest surviving copy disagree, which one do you follow?"
        speaker = realm.prefix + key
        subject = site + "/welcome"
        if (c.known(owner, subject) or c.atlas._positions.get(speaker) != site
                or c.people._owners.get(speaker) != speaker
                or c.people.experience(speaker).state != "active"
                or not c.people.mind(speaker).can_direct(speaker)
                or not c.people.mind(owner).can_sense(body)
                or "hearing" not in c.people.body(body).senses
                or realm.language not in c.people.person(owner).languages
                or not c.institutions.has(realm.prefix + desk, speaker, "examine")):
            return (), None
        name = c.people.person(speaker).name
        c.scenes.say(subject + "/" + str(len(c._journal)), speaker, subject, line,
                     source=name, to=(body,), about=("wayside",))
        return ((speaker, name),), subject

    def guide(self, body):
        c = self._session
        owner, site = c.people.owner(body), c.atlas.position(body)
        realm = self.at(site)
        if realm:
            yield from filter(None, self._notices(site))
            try:
                school_check(c, realm, body, "read")
            except ValueError:
                pass
            else:
                yield "read  ·  Study a licensed page under supervision, 30 min"
            if hiring(c, realm, site, owner, c.reading("sky")):
                name, wage = shift(realm, site)
                yield f"work  ·  {name}, 90 min for {wage} copper"
            for item in offers(c, realm, site):
                way = "buy" if item.stall == site + "/stall" else "import"
                yield f"{way}  ·  One {item.name}, {item.price} copper"
        number = 0
        now = c.reading("sky")
        for way, key in self._services(site):
            if way == "local":
                number += 1
                way += f" --line {number}"
            if not key:
                if way == "city":
                    yield "city  ·  Long Meridian relay at 07:00 and 19:00 · 12 h · load 6"
                else:
                    yield f"{way}  ·  Continental cloud ferry at 08:00 · 24–46 h · load 6"
                continue
            route, condition = c.atlas.route(key), c.atlas.conditions(key)
            name = c.atlas.place(route.destination).name
            if condition.closed:
                yield f"{way}  ·  {name} · closed"
                continue
            departure = route.next_departure(now)
            room = route.capacity - c.atlas._sailings.get((key, departure), 0)
            yield (f"{way}  ·  {name} · {route.description} · wait {departure - now} min"
                   f" · passage {route.duration + condition.delay} min · load left {room}")

    def step(self, body, way, carry, limit, line, order):
        from .turns import Buy, Clause, Pace, Step, Travel
        c = self._session
        site = c.atlas.position(body)
        realm = self.at(site)
        if way in RIDES:
            key = self._route(site, way, line)
            action = Travel(key, carry=carry, limit=limit)
            action.check(c, body, action.bind(c, body))
            route = c.atlas.route(key)
            name = c.atlas.place(route.destination).name
            return Step(Clause("act", f"Take the {route.description} to {name}."), action, location=name)
        if carry or limit is not None or not realm:
            raise ValueError("choose a local activity here without journey options")
        if way in ("buy", "import"):
            suffix = "/stall" if way == "buy" else "/imports"
            for row in offers(c, realm, site):
                if row.stall == site + suffix:
                    action = Buy(row.stall, row.vendor, row.stock, 1, row.price)
                    action.check(c, body, action.bind(c, body))
                    return Step(Clause("act", f"Buy one {row.name} for {row.price} copper."), action)
            raise ValueError("that counter has no goods to sell")
        action = CityTask(way, site, order)
        duration = action.check(c, body, action.bind(c, body))
        paces = ()
        if duration:
            if c.reserves.get(body, "stamina").amount * 30 < duration:
                raise ValueError("rest before starting this work")
            paces = (Pace(body, "stamina", 30, draw=1),)
        words = {"work": shift(realm, site)[0], "petition": "Petition for a place",
                 "trial": "Present the chart in order " + order, "accept": "Accept the offered terms",
                 "decline": "Decline the invitation", "audit": "Take the sealed audit",
                 "read": "Study the licensed text", "deliver": "Present the audit to the regent"}[way]
        return Step(Clause("act", words + "."), action, paces=paces)
