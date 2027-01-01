"""Day labour and school decisions on the same clock as other player work."""

from dataclasses import asdict, dataclass

from . import sovereign_courts as courts
from . import sovereign_houses as schools
from .background_careers import _occupied
from .geography import label
from .routines import Routine
from .sovereign_lands import DAY
from .turn_tasks import _attendance, _free, _same


def shift(realm, site):
    if site == realm.city:
        return "Sort the relay bags", 4
    if site == realm.seat:
        return "Pair the customs tallies", 5
    return "Wash the teaching slates", 6


def _ticket(site, owner, start):
    return f"{site}/shift/{start // DAY}/{owner}"


def hiring(c, realm, site, owner, start):
    return (c.institutions.active(realm.prefix + "/court")
            and c.markets.spendable(site + "/bureau") >= shift(realm, site)[1]
            and _ticket(site, owner, start) not in c.calendar._versions)


@dataclass(frozen=True, slots=True)
class CityTask:
    task: str
    site: str
    order: str = ""

    def __post_init__(self):
        label(self.site)
        if self.task not in ("work", "petition", "accept", "decline", "trial", "audit", "deliver", "read"):
            raise ValueError("unknown city activity")
        if not isinstance(self.order, str) or (self.task == "trial") != (self.order != ""):
            raise ValueError("give the slip order only for a trial")

    @property
    def duration(self):
        return {"work": 90, "trial": 30, "audit": 30, "read": 30}.get(self.task, 0)

    def bind(self, c, body):
        realm = c.civilisations.at(self.site)
        if not realm:
            raise ValueError("choose a city office")
        return body, c.people.owner(body), realm.prefix

    def check(self, c, body, binding):
        self.validate(c, body, binding, start=c.reading("sky"))
        return self.duration

    def validate(self, c, body, binding, *, start):
        _same(self.bind(c, body), binding)
        owner = binding[1]
        c.harvest._present(body, self.site)
        c.endurance.require(body, self.task)
        if c.history.reading_at("sky", c.atlas.arrived(body)) > start:
            raise ValueError("stay here for the whole activity")
        if self.duration:
            _free(c, owner, "sky", start, start + self.duration)
        elif _occupied(c, owner, self.site, 0):
            raise ValueError("this appointment conflicts with another commitment")
        realm = c.civilisations.at(self.site)
        if self.task == "work":
            if not hiring(c, realm, self.site, owner, start):
                raise ValueError("no funded shift remains for you here today")
        elif self.task in ("audit", "deliver"):
            courts.check_errand(c, realm, body, self.task)
        else:
            schools.check(c, realm, body, self.task, self.order)

    def finish(self, c, body, event, binding, *, start):
        self.validate(c, body, binding, start=start)
        if c.reading("sky") != start + self.duration:
            raise ValueError("finish the authorised activity first")
        realm = c.civilisations.at(self.site)
        owner = binding[1]
        if self.task == "work":
            job, wage = shift(realm, self.site)
            ticket = _ticket(self.site, owner, start)
            duty = Routine("sky", job, start, self.duration, place=self.site, participants=(owner,))
            c.calendar.add(*_attendance(c, ticket, duty))
            c.markets.pay(self.site + "/bureau", body, wage, job)
            text = f"{job} · the clerk counts out {wage} copper."
        elif self.task in ("trial", "audit", "read"):
            job = {"trial": "Restore the torn chart", "audit": "Witness the sealed audit",
                   "read": "Study the licensed text"}[self.task]
            duty = Routine("sky", job, start, self.duration, place=self.site,
                           participants=(owner,))
            visit = _attendance(c, event, duty)
            if self.task == "trial":
                text = schools.trial(c, realm, body, self.order)
            elif self.task == "read":
                text = schools.read(c, realm, body)
            else:
                text = courts.errand(c, realm, body, self.task)
            c.calendar.add(*visit)
        elif self.task == "deliver":
            text = courts.errand(c, realm, body, self.task)
        elif self.task == "petition":
            text = schools.petition(c, realm, body)
        else:
            text = schools.answer(c, realm, body, self.task == "accept")
        c.tell(owner, "city", c.atlas.place(self.site).name, text)
        return text, "success"

    def record(self):
        return asdict(self)

    @classmethod
    def read(cls, record):
        return cls(**record)
