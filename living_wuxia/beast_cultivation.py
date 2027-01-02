"""XL. Native practice is paid by a living beast, once, on its local clock."""

from dataclasses import asdict, dataclass
from fractions import Fraction as F

from .beast_growth import BeastGrowth, NativeBody
from .beasts import ChangePath
from .fabrication import _range
from .geography import label
from .gifts import Gift
from .harvest import _count
from .method_refining import check_work, _check_window
from .path_training import _unsealed_since
from .routes import minutes as duration
from .routines import Routine
from .training import _distinct


MODES = ("intake", "feeding", "sleep", "movement", "moult", "ancestry",
         "predation", "stewardship", "play", "group", "craft", "invention")


@dataclass(frozen=True, slots=True)
class NativePractice:
    body: str
    person: str
    when: F
    mode: str
    minutes: F
    quality: int
    evidence: str
    faculty: str
    independent: bool
    input: str
    consumed: F
    yielded: F
    paid: F
    habitat: str
    partner: str
    repair: str


class BeastCultivation(BeastGrowth):
    def settle(self, body, anatomy: NativeBody, *, evidence, age=0):
        """Age supplies pre-registration local minutes only on the initial assessment."""
        c = self._c
        body, evidence = label(body), label(evidence)
        who = c.beasts._actor(body)
        age = duration(age)
        if not isinstance(anatomy, NativeBody) or c.reserves.get(body, anatomy.pool).innate:
            raise ValueError("name a real replenishable pool")
        if anatomy.pool == "qi" and c.progression.get(who).rank < 2:
            raise ValueError("establish circulation before a native qi outlet")
        first = len(c._journal)
        course = "native/" + body
        if body in self._native:
            self._awake(body)
            if age:
                raise ValueError("age already established")
        elif course in c.training._courses:
            raise ValueError("this course key is already in use")
        if not c.cultivation.get(body):
            c.cultivation.begin(body, path="A beast’s own cultivation", evidence=evidence)
        if body not in self._native:
            c.training.begin(course, who, "Native practice · " + c.beasts.get(who).species)
            self._ages[body] = age
        self._native[body] = who, c.now, anatomy
        self._log(first, "settle", body, asdict(anatomy), evidence, age)
        return self.profile(body)

    def record(self, key):
        return self._records[label(key)]

    def verify(self, body, source, minutes, quality, faculty, independent):
        row = self._records.get(source.removeprefix("beast/"))
        if (not source.startswith("beast/") or not row or row.body != body
                or row.person != self._c.people.owner(body) or row.when != self._c.now
                or (row.minutes, row.quality, row.faculty, row.independent)
                != (minutes, quality, faculty, independent)):
            raise ValueError("settle the beast's actual practice first")

    def _window(self, body, n, mode, elapsed):
        c = self._c
        check_work(c, body, "native/" + body, elapsed)
        who = c.people.owner(body)
        row = c.cultivation.get(body)
        extra = (("absorb", "refine", "circulate") if n.pool == "qi"
                 and mode in ("feeding", "intake", "predation") else ())
        uses = self._uses(n, mode, "practice", row.path, *extra)
        since = max(row.since, self._native[body][1], c.endurance.usable_since(body, *uses),
                    _unsealed_since(c, who, uses))
        _check_window(c, body, elapsed, since)

    def _fuel(self, body, mode, n, lot, quantity, elapsed, quality):
        """Quote in pool units. One feeding unit is one matched unit, never a whole crop."""
        c = self._c
        cap = elapsed * n.intake
        purity = F(1)
        if n.pool == "qi":
            if c.progression.get(c.people.owner(body)).rank < 2:
                raise ValueError("no usable qi route")
            if c.energy.tracked(body):
                p = c.energy.profile(body)
                available = elapsed * 60 * min(p.absorption_per_second, p.circulation)
                cap = available if n.grows else min(cap, available)
                purity = p.purity
            if c.renewal_flow.connected(body):
                raise ValueError("disconnect continuous recovery first")
            _check_window(c, body, elapsed, c.renewal_flow.last_disconnect(body))
        if mode == "intake":
            if c.reserves.remaining(body, lot) < quantity:
                raise ValueError("insufficient remaining intake")
            _check_window(c, body, elapsed, c.reserves.received(body, lot))
        else:
            stock = c.harvest._check(lot, quantity)
            if stock.place != c.atlas.position(body) or stock.holder != body:
                raise ValueError("feed from the beast's actual share")
            if n.diet and c.harvest.crop(stock.crop).name not in n.diet:
                raise ValueError("incompatible food for this body")
            _check_window(c, body, elapsed, c.harvest.history(lot)[-1].when)
            if self.profile(body).digestion_left:
                raise ValueError("wait for the previous meal to settle")
        if quantity > cap:
            raise ValueError("the native organ cannot process this much in the interval")
        return quantity * purity * F(quality, quality + 1)

    def _partner(self, body, mode, contact, sense, start, site, world, minutes):
        c = self._c
        answer = c.companions.response(contact)
        partner = answer.partner
        if answer.beast != body or answer.action != mode or not sense:
            raise ValueError("name the beast's own voluntary exchange for this exercise")
        p = c.people.owner(partner)
        _check_window(c, body, minutes, max(c.atlas.arrived(partner),
                                           c.people.active_since(p, body=partner)))
        if (c.atlas.position(partner) != site or any(
                book.busy(p, world, start, start + minutes)
                for book in (c.calendar, c.rosters, c.districts, c.forces))):
            raise ValueError("the practice partner was unavailable")
        return p

    def practise(self, key, body, mode, *, minutes, evidence, quality=1, faculty="",
                 independent=True, cost=0, lot="", quantity=0, habitat="", contact="",
                 sense="", lesson="", context=(), dao="", repair=""):
        """Settle a just-finished active interval. Use hibernate/wake for sleep.

        Craft and invention here are exercises, e.g. laying a practice web.
        A paid workshop job has its own calendar and contribution.
        """
        c = self._c
        key, body, mode, evidence = map(label, (key, body, mode, evidence))
        who, n = self._awake(body)
        p = self.profile(body)
        source = "beast/" + key
        c.cultivation.check_work(body, source)
        if (mode not in MODES or mode == "sleep" or p.blocked or key in self._torpor
                or key in self._records or source in c.calendar._versions):
            raise ValueError("choose a new active exercise with the native organ available")
        if type(independent) is not bool:
            raise TypeError("specify whether the achievement is independent")
        _range(quality, 0, 5)
        minutes, cost = duration(minutes, positive=True), duration(cost)
        if cost > p.available:
            raise ValueError("exceeds native reserve or safe release")
        if cost:
            c.reserves.check(body, {n.pool: cost})
        faculty, lot, habitat, contact, sense, lesson, dao = (
            label(k) if k != "" else "" for k in (faculty, lot, habitat, contact, sense, lesson, dao))
        if faculty and not quality:
            raise ValueError("a failed exercise cannot establish a new faculty")
        context = _distinct(context)
        self._window(body, n, mode, minutes)
        world = c.atlas.place(c.atlas.position(body)).world
        start = c.reading(world) - minutes
        if repair != "":
            repair = label(repair)
            if (mode != "stewardship" or not habitat or not quality
                    or repair not in c.wilds.active(habitat)
                    or c.wilds.pressure(repair).local_start > start):
                raise ValueError("identify one established local pressure the work relieved")
        site, _ = self._site(body, habitat, start, repair)
        if mode == "stewardship" and not habitat:
            raise ValueError("identify the habitat under care")
        if mode == "ancestry" and not (p.bloodline or c.gifts.held(body)):
            raise ValueError("name a bloodline or inherited gift first")
        if dao and not c.dao.stage(who, dao):
            raise ValueError("that interpretation needs personal comprehension")
        if lesson and c.beasts.missing(lesson, body, context=context):
            raise ValueError("the animal cannot perform the exercise in this form or setting")
        if context and not lesson:
            raise ValueError("context applies to an actual lesson")
        if mode == "group" and (not contact or independent):
            raise ValueError("supply a willing partner and identify the dependence")
        partner = ""
        if contact:
            partner = self._partner(body, mode, contact, sense, start, site, world, minutes)
        elif sense:
            raise ValueError("name the partner supplying the cue")
        if mode == "intake":
            quantity = duration(quantity, positive=True)
        else:
            _count(quantity, zero=True)
        if mode in ("intake", "feeding", "predation"):
            if not lot or not quantity:
                raise ValueError("identify finite input")
            raw = self._fuel(body, mode, n, lot, quantity, minutes, quality)
        else:
            if lot or quantity:
                raise ValueError("use a feeding exercise or supply reserve cost")
            raw = F()
        title = f"{n.organ} · {mode}"
        participants = (who, partner) if partner else (who,)
        interval = Routine(world, title, start, minutes, place=site, participants=participants)
        first = len(c._journal)
        if contact:
            c.companions.together(contact, mode, sense=sense, result=evidence)
        c.calendar.add(source, interval)
        c.training.record("native/" + body, title, spent=minutes, conditions=evidence,
                          retained=(faculty,) if faculty and independent and quality else ())
        if cost:
            c.reserves.spend(body, {n.pool: cost}, reason=evidence)
        received = F()
        if mode == "intake":
            received = c.reserves.refine(body, lot, n.pool, quantity,
                                         method=title, yielded=raw).delta
        elif lot:
            c.harvest.use(lot, quantity, reason=evidence)
            received = c.reserves.recover(body, n.pool, raw, reason=evidence).delta
            self._digest[body] = c.people.experience(who).elapsed + n.digestion * quantity
        if repair:
            c.wilds.resolve(repair, evidence)
        row = NativePractice(body, who, c.now, mode, minutes, quality, evidence, faculty,
                             independent, lot, F(quantity), received, cost, habitat, partner, repair)
        self._records[key] = row
        c.cultivation.work(body, source, minutes=minutes, evidence=evidence,
                           quality=quality, faculty=faculty, independent=independent)
        self._log(first, "practise", key, body, mode,
                  dict(minutes=minutes, evidence=evidence, quality=quality, faculty=faculty,
                       independent=independent, cost=cost, lot=lot, quantity=quantity, habitat=habitat,
                       contact=contact, sense=sense, lesson=lesson, context=context, dao=dao, repair=repair),
                  received)
        return row

    def use(self, body, lesson, amount, *, context=(), evidence):
        """Spend from a live outlet to perform one learned and repeatable native art."""
        c = self._c
        body, lesson, evidence = map(label, (body, lesson, evidence))
        who, n = self._awake(body)
        amount = duration(amount, positive=True)
        skill = c.beasts.lesson(lesson)
        uses = self._uses(n, skill.behaviour.action)
        if (not skill.reliable or amount > self.profile(body).available
                or c.progression.sealed(who, *uses)):
            raise ValueError("no reliable response within the present outlet")
        c.endurance.require(body, *uses)
        first = len(c._journal)
        row = c.beasts.respond(lesson, body, context=context, attempted=True,
                               outcome=evidence, costs={n.pool: amount})
        self._log(first, "use", body, lesson, amount, row.context, evidence)
        return row

    def _replay(self, event):
        from .background import _wire
        match event:
            case ["settle", body, dict() as data, evidence, age]:
                self.settle(body, NativeBody.read(data), evidence=evidence, age=F(age))
            case ["mature", body, maturity, evidence, floor, awareness]:
                self.mature(body, maturity, evidence=evidence, minimum_lived=F(floor),
                            awareness=awareness)
            case ["hibernate", key, body, elapsed, evidence, commit, habitat]:
                self.hibernate(key, body, minutes=F(elapsed), evidence=evidence,
                               commit=F(commit), habitat=habitat)
            case ["wake", key, evidence, retained]:
                self.wake(key, evidence=evidence, retained=retained)
            case ["branch", key, body, dict() as choices, choice, work, span, lessons]:
                paths = {k: ChangePath(**v) for k, v in choices.items()}
                self.branch(key, body, paths, choice, practice=work, interval=F(span), lessons=lessons)
            case ["inherit", key, evolution, dict() as data, evidence]:
                self.inherit(key, evolution, Gift(**data), evidence=evidence)
            case ["practise", key, body, mode, dict() as data, _]:
                args = dict(data, minutes=F(data["minutes"]), cost=F(data["cost"]))
                if mode == "intake":
                    args["quantity"] = F(data["quantity"])
                self.practise(key, body, mode, **args)
            case ["use", body, lesson, amount, context, evidence]:
                self.use(body, lesson, F(amount), context=context, evidence=evidence)
            case _:
                raise ValueError("unknown native practice event")
        if _wire(self._c._journal[-1][1:]) != _wire(event):
            raise ValueError("native practice result differs on replay")
