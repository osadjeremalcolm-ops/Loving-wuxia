"""One measured return of qi. Wild blooms and people share the same spring."""

from dataclasses import asdict, dataclass
from fractions import Fraction

from .endurance import Pace
from .geography import label
from .harvest import Crop
from .routines import Routine
from .sovereign_work import shift
from .turn_tasks import _attendance, _free, _same
from .urban_house import _quote

_GATHER = "gather and retain qi"
_USES = ("practice", "meditate", "qi", _GATHER)


@dataclass(frozen=True, slots=True)
class QuietQuote:
    minutes: int
    stamina: int
    price: int
    spendable: int
    provider: str | None
    wage: int | None
    cones: int | None

    @property
    def shifts(self):
        """Equivalent fraction of the local posted shift, no promise of employment."""
        return Fraction(self.price, self.wage) if self.wage else None

    @property
    def affordable(self):
        return self.spendable >= self.price


def _supply(site, host):
    # Count one box only when the first room is used, including at older inns.
    return Crop("Reed dew incense", "cone", site, host, 1, 4, "Spring reed growers",
                "The innkeeper", host, "Paid on delivery", "One box for the quiet room")


def _room(c, site, start, end):
    town = c.urban.at(site)
    if not town or town.site("inn") != site:
        raise ValueError("Visit the inn to use its quiet room.")
    service = _quote(c, town, "/bed", "/host", site)
    if not service:
        raise ValueError("The guest loft is closed.")
    host = service.service.provider
    if (c.history.reading_at("sky", c.atlas.arrived(host)) > start
            or host in c.background.protected()):
        raise ValueError("The innkeeper must be here for the session.")
    _free(c, host, "sky", start, end)
    key = site + "/reed-dew"
    box = _supply(site, host)
    if key in c.harvest._history:
        lot = c.harvest.lot(key)
        count = c.harvest.available(key)
        if (lot.crop != key or c.harvest.crop(key) != box or lot.place != site
                or lot.holder != host or not count):
            raise ValueError("The innkeeper has no more reed dew incense here.")
    else:
        c.harvest._new(key)
        count = box.total
    realm = c.civilisations.at(town.hub)
    return host, shift(realm, town.hub)[1], count


def _spring(c, owner, site, start, end):
    land = c.exploration.land(site)
    if not land or site != land.wild or not any(
            row.search.site == site and row.search.local <= start and row.result == "present"
            and row.target == land.prefix + "/mark" for row in c.surveys.findings(owner, "markers")):
        raise ValueError("Survey the markers at this spring first.")
    vein = land.prefix + "/vein"
    # Exclude old deliveries, even after a dry spell. The forecast reserves nothing.
    delivered, _ = c.reserves._available(vein, "spring", 2, since=start)
    future = c.atlas.vein(vein).advance(end - c.reading("sky"), c.atlas.demands(vein))
    if delivered + future.delivered.get("spring", 0) < 2:
        raise ValueError("The spring cannot supply two fresh measures during this watch.")


@dataclass(frozen=True, slots=True)
class QuietPractice:
    site: str
    option: str = ""

    def __post_init__(self):
        object.__setattr__(self, "site", label(self.site))
        if self.option not in ("", "room"):
            raise ValueError("Choose the surveyed spring or --option room at an inn.")

    @property
    def duration(self):
        return 15 if self.option else 45

    @property
    def stamina(self):
        return 1 if self.option else 2

    def pace(self, body):
        uses = (*_USES, "trade") if self.option else _USES
        return Pace(body, "stamina", self.duration, draw=self.stamina, uses=uses)

    def bind(self, c, body):
        return body, c.people.owner(body), self.site, self.option

    def _offer(self, c, body, start):
        c.harvest._present(body, self.site)
        owner = c.people.owner(body)
        end = start + self.duration
        _free(c, owner, "sky", start, end)
        if owner not in c.progression._history or _GATHER not in c.progression.get(owner).functions:
            raise ValueError("First demonstrate how to gather and retain qi independently.")
        since = max(c.atlas.arrived(body), c.endurance.usable_since(body, *self.pace(body).uses),
                    c.progression.available_since(owner, _GATHER))
        if c.history.reading_at("sky", since) > start:
            raise ValueError("Maintain the practice in this body throughout the session.")
        try:
            pool = c.reserves.get(body, "qi")
        except KeyError:
            raise ValueError("This body lacks a qi reserve.") from None
        if pool.innate or pool.amount >= pool.capacity:
            raise ValueError("Only an unfilled ordinary qi reserve can receive a return.")
        cash = c.markets.spendable(owner)
        if self.option:
            host, wage, cones = _room(c, self.site, start, end)
            return QuietQuote(self.duration, self.stamina, 2, cash, host, wage, cones)
        _spring(c, owner, self.site, start, end)
        return QuietQuote(self.duration, self.stamina, 0, cash, None, None, None)

    def validate(self, c, body, binding, *, start):
        _same(self.bind(c, body), binding)
        offer = self._offer(c, body, start)
        if offer.provider:
            c.markets._check(binding[1], offer.provider, offer.price)
        pace = self.pace(body)
        remaining = start + self.duration - c.reading("sky")
        stamina, _ = c.endurance._supply(pace)
        if stamina.amount < remaining * pace.draw / pace.per:
            raise ValueError("Rest before attempting this practice.")
        return offer

    def check(self, c, body, binding):
        self.validate(c, body, binding, start=c.reading("sky"))
        return self.duration

    def finish(self, c, body, event, binding, *, start):
        offer = self.validate(c, body, binding, start=start)
        if c.reading("sky") != start + self.duration:
            raise ValueError("Complete the session first.")
        active = c.turns.current()
        if (not active or c.turns.event(active) != event or c.turns.pending(active)[0].action != self
                or c.turns.get(active).body != body):
            raise ValueError("Complete this practice through its own paid watch.")
        participants = (binding[1], offer.provider) if offer.provider else (binding[1],)
        visit = _attendance(c, event, Routine("sky", "Gather and retain qi", start, self.duration,
                                              place=self.site, participants=participants))
        if (body, event) in c.reserves._lots:
            raise ValueError("This intake is already recorded.")
        if offer.provider:
            key = self.site + "/reed-dew"
            if key not in c.harvest._history:
                c.harvest.reap(key, _supply(self.site, offer.provider))
            left = c.harvest.use(key, 1, reason="Burn one measured cone for the quiet room.")
            c.markets.pay(binding[1], offer.provider, offer.price, "Quiet room and reed dew incense.")
            c.reserves.intake(body, event, 2, source=key)
            text = f"The innkeeper takes {offer.price} copper. Cones left · {left.quantity}."
        else:
            vein = c.exploration.land(self.site).prefix + "/vein"
            c.reserves._draw(body, event, vein, "spring", 2, since=start)
            text = "Two measures of the spring's flow pass through your hands."
        gain = c.reserves.refine(body, event, "qi", 2, method="Gather and retain qi", yielded=1)
        c.calendar.add(*visit)
        return f"{text} Qi restored · {gain.delta}.", "success"

    def record(self):
        return asdict(self)

    @classmethod
    def read(cls, record):
        return cls(**record)


def quiet_quote(c, body, option=""):
    """Inspect available supply and spendable money before committing to a watch."""
    action = QuietPractice(c.atlas.position(body), option)
    return action._offer(c, body, c.reading("sky"))


def quiet_step(c, body, option=""):
    from .turns import Clause, Step
    action = QuietPractice(c.atlas.position(body), option)
    action.check(c, body, action.bind(c, body))
    words = "Meditate in the inn's quiet room." if option else "Meditate at the surveyed spring."
    return Step(Clause("act", words), action, paces=(action.pace(body),))


def quiet_guide(c, body):
    option = "room" if c.urban.at(c.atlas.position(body)) else ""
    try:
        offer = quiet_quote(c, body, option)
    except (KeyError, ValueError):
        return
    if option:
        yield (f"meditate --option room  ·  {offer.cones} cones left · {offer.price} copper "
               f"({offer.shifts} of the local shift wage) · {offer.spendable} spendable · "
               f"{offer.minutes} min · {offer.stamina} stamina · up to 1 qi")
    else:
        yield (f"meditate  ·  Two measures shared with the wild crop · {offer.minutes} min · "
               f"{offer.stamina} stamina · up to 1 qi")
