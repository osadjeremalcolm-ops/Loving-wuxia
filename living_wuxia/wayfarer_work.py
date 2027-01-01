"""Deliberate work along the roads. The existing turn watch owns elapsed time."""

from dataclasses import asdict, dataclass

from .geography import label
from .routines import Routine
from .turn_tasks import _attendance, _free, _same
from .wayfarer_wilds import can_gather, gather


_WORK = {"survey": (6, "Examine the line of markers."),
         "gather": (4, "Gather one ripe portion and leave at least one."),
         "rest": (30, "Rest here for half an hour.")}


@dataclass(frozen=True, slots=True)
class Fieldwork:
    task: str
    site: str

    def __post_init__(self):
        object.__setattr__(self, "task", label(self.task))
        object.__setattr__(self, "site", label(self.site))
        if self.task not in _WORK:
            raise ValueError("unknown field activity")

    @property
    def description(self):
        return _WORK[self.task][1]

    def bind(self, c, body):
        from .exploration import stride
        here = c.atlas.place(self.site)
        land = c.exploration.land(self.site)
        if here.world != "sky" or (self.task != "rest" and (not land or land.wild != self.site)):
            raise ValueError("work from the actual feeding ground")
        return body, c.people.owner(body), stride(c, body)

    def check(self, c, body, binding):
        self.validate(c, body, binding, start=c.reading("sky"))
        if self.task == "gather" and not can_gather(c, c.exploration.land(self.site), body):
            raise ValueError("there is no spare ripe portion to take here")
        return _WORK[self.task][0]

    def validate(self, c, body, binding, *, start):
        _same(self.bind(c, body), binding)
        c.harvest._present(body, self.site)
        c.endurance.require(body, self.task)
        if c.history.reading_at("sky", c.atlas.arrived(body)) > start:
            raise ValueError("remain at the site for the whole activity")
        _free(c, binding[1], "sky", start, start + _WORK[self.task][0])
        if self.task == "survey" and ("sight" not in c.people.body(body).senses
                                       or not c.people.mind(binding[1]).can_sense(body)):
            raise ValueError("use a search method available to this observer")

    def finish(self, c, body, event, binding, *, start):
        self.validate(c, body, binding, start=start)
        _, owner, rate = binding
        elapsed = _WORK[self.task][0]
        if c.reading("sky") != start + elapsed:
            raise ValueError("finish the full activity first")
        land = c.exploration.land(self.site)
        visit = _attendance(c, event, Routine("sky", self.description, start, elapsed,
                                              place=self.site, participants=(owner,)))
        if self.task == "gather":
            # A competing animal can take a portion while this watch runs.
            if not can_gather(c, land, body):
                c.calendar.add(*visit)
                return "There is no longer a spare portion. The last growth stays here.", "blocked"
            lot = gather(c, land, body, event)
            item = c.harvest.crop(lot.crop).name
            c.tell(owner, "gathering", land.wild_name, "Collected one portion of " + item + ".")
            return f"You gather one portion of {item}.", "success"
        c.calendar.add(*visit)
        if self.task == "rest":
            pool = c.reserves.get(body, "stamina")
            if pool.amount < pool.capacity:
                c.reserves.recover(body, "stamina", 6, reason="Half an hour off the road.")
            current = c.reserves.get(body, "stamina")
            old = c.atlas.budgets(body).get("walk", 0)
            allowance = min(current.amount * rate, old + 6 * rate)
            if allowance > old:
                c.atlas.set_budget(body, "walk", allowance, reason="Rested for thirty minutes.")
            return (f"After half an hour your stamina is {current.amount} of {current.capacity}. "
                    f"Walking allowance · {max(old, allowance)} min."), "success"
        mark = land.prefix + "/mark"
        row = c.surveys.examine(body, "markers", kind="trace", target=mark,
                                extent="The visible row of markers.", method="Follow the marks.",
                                senses=("sight",), examined=(mark,), context=("close inspection",),
                                basis="Six minutes examining the ground here.")
        if row.result != "present":
            return "The line breaks off. The ground gives you no clear answer.", "success"
        clue = c.traces.get(mark).sign.detail
        if land.bypass:
            c.atlas.report(owner, land.prefix + "/cut", "Followed the line of markers.")
            if c.atlas.conditions(land.prefix + "/cut").closed:
                clue += " The steps are closed."
            else:
                clue += " The steps were built for a traveller with one light load."
        return clue, "success"

    def record(self):
        return asdict(self)

    @classmethod
    def read(cls, record):
        return cls(**record)
