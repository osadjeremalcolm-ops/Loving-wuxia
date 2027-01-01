"""Actions at the common teaching gate. All clocks belong to ordinary street turns."""

from . import sect_council, sect_estate, sect_politics, sect_roster, sect_school
from .turn_tasks import _free

_MODULES = (sect_school, sect_council, sect_estate, sect_roster, sect_politics)
_TASKS = {action: module for module in _MODULES for action in module.ACTIONS}
ACTIONS = {
    "convene": (0, "Read the school charters and the coming council docket."),
    "found": (0, "Deposit twenty copper and accept a charter."),
    **{action: module.ACTIONS[action] for action, module in _TASKS.items()},
}


def available(c, town, body, who, duration):
    span = c.intervals.current()
    start = span.start if span and span.body == body else c.reading("sky")
    end = start + duration
    c.harvest._present(who, town.site("compound"))
    if (c.people.owner(who) != who or who in c.background.protected()
            or c.history.reading_at("sky", c.atlas.arrived(who)) > start):
        raise ValueError("meet the independent resident for the entire session")
    for actor in (who, body):
        owner = c.scenes._listener(actor, "hearing")
        since = c.endurance.usable_since(actor, "speech", "hearing")
        if (town.language not in c.people.person(owner).languages
                or c.history.reading_at("sky", since) > start):
            raise ValueError("the speakers need a common language and the whole session")
    _free(c, who, "sky", start, end)
    if any(a.owner and start <= a.at <= end
           and (a.owner == who or who in c.background.revisions(a.key)[-1].contacts)
           for a in c.background.agenda(place=town.site("compound"))):
        raise ValueError("the other participant has an earlier engagement")


def guide(c, town, body):
    if c.atlas.position(body) != town.site("compound"):
        return
    if not c.sects.schools(town.hub):
        yield "convene  ·  Meet the Jade Sluice and Ember Stair schools"
        return
    if len(c.sects.schools(town.hub)) == 2 and not any(
            c.people.owner(body) in c.institutions.members(s) for s in c.sects.schools(town.hub)):
        yield "found --option sect|clan  ·  Deposit 20 copper. Add =NAME to choose a title."
    for module in _MODULES:
        yield from module.guide(c, town, body)


def check(c, town, body, action, option):
    if c.atlas.position(body) != town.site("compound") or not c.sects.schools(town.hub):
        raise ValueError("convene the two schools at the compound first")
    owner = c.people.owner(body)
    if town.language not in c.people.person(owner).languages:
        raise ValueError("the charter requires a reader of the local language")
    if action in _TASKS:
        return _TASKS[action].check(c, town, body, action, option)
    s = town.prefix + "/banner"
    if action == "found":
        c.institutions.require(s, owner, "appoint")


def finish(c, town, body, action, option, event, *, start):
    if action in _TASKS:
        return _TASKS[action].finish(c, town, body, action, option, event, start=start)
    if action == "convene":
        return ("Jade Sluice will choose between the gate and archive elders. Across the yard, "
                "Ember Stair is calling its watch to the sluice. Four travellers await a hearing.")
    s = town.prefix + "/banner"
    if action == "found":
        return f"{c.institutions.get(s).name} opens with twenty copper. The first rubbing is yours to study."
