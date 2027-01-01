"""A waterfront extension with a public fund, a real crew and a reversible loss of use."""

from .districts import PublicFund, Stage, Works
from .geography import Environment, label
from .routines import Routine
from .services import Service
from .sovereign_lands import DAY
from .urban_streets import resident, route_id

ACTIONS = {
    "sponsor": (0, "Fund the posted work on the river arcade."),
    "inspect": (0, "Attend the public inspection of the arcade."),
    "portage": (60, "Unload a merchant's cargo at the river arcade."),
}
# Cost to the patron, local minutes of crew time and task.
_JOBS = {
    "surveyed": (12, 120, "Fit the raised deck and its first stalls"),
    "declining": (4, 45, "Clear the channels and oil the pile heads"),
    "damaged": (8, 90, "Splice the two split pilings"),
    "destroyed": (16, 180, "Salvage the beams and rebuild the arcade"),
}


def _barrier(c, town, kind, reason):
    """Inbound only. Keep both ways out for workers and stranded visitors."""
    routes = tuple(route_id(town, origin, "bank") for origin in ("quay", "terrace"))
    site = town.site("bank")
    key = town.prefix + "/barricade"
    effect = None
    if kind:
        sign = {"surveyed": "Survey ropes mark an empty stretch of bank.",
                "works": "The trestles are in use by the pile crew.",
                "damaged": "The deck sags over two split pilings.",
                "destroyed": "A broken line of stumps ends in open water."}[kind]
        effect = Environment(site, kind, sign, reason, routes=routes, closed=True)
    c.atlas.set_environment(key, effect, reason=reason)


def setup(c, town):
    p = town.prefix
    quay = town.site("quay")
    crew = resident(c, town, "wright", "quay", "Pile master", motives=("safety", "tide"))
    clerk = resident(c, town, "clerk", "quay", "River assessor", motives=("safety", "public access"))
    c.calendar.add(p + "/roll-call", Routine("sky", "Read the mooring roll", 330, 30,
                                           DAY, quay, (clerk,), True))
    c.districts.propose(p + "/arcade", Works(
        quay, town.motif + " River Arcade", "A public right of way between the stairs and the quay",
        "Porters, boat families and the city grain market", "Review the pile heads every seven days."))
    c.districts.open(p + "/subscriptions", PublicFund(quay, town.nation + "/court", p + "/arcade"))
    c.services.set(p + "/crew", Service(quay, "Fit or repair the deck", provider=crew),
                   reason="The pile crew accepts the published schedule of rates.")
    c.markets.fund(p + "/grain", 84, "Six shipments with porter wages and local craft orders.")
    _barrier(c, town, "surveyed", "No deck has been built here.")


def status(c, town):
    p = town.prefix
    history = c.districts.history(p + "/arcade")
    if history and history[-1].finished is None:
        return "building"
    barrier = c.atlas.environments(town.site("bank")).get(p + "/barricade")
    if barrier:
        return barrier.kind
    return "declining" if c.districts.due(p + "/arcade") else "prosperous"


def damage(c, town, *, reason, destroyed=False):
    """Keeper finding on actual damage. Passing a review date alone cannot raze a street."""
    reason = label(reason)
    standing = ("prosperous", "declining")
    if type(destroyed) is not bool or status(c, town) not in (standing + ("damaged",) if destroyed else standing):
        raise ValueError("record a new loss on a standing arcade")
    _barrier(c, town, "destroyed" if destroyed else "damaged", reason)
    c.districts.assign(town.site("bank"), "grain landing", None, evidence=reason)


def _shift(town, start):
    return f"{town.prefix}/portage/{start // DAY}"


def _available(c, town, start):
    # A shift ending at the inspection boundary still earns its wage.
    return (status(c, town) in ("prosperous", "declining")
            and c.markets.spendable(town.prefix + "/grain") >= 14
            and _shift(town, start) not in c.calendar._versions
            and c.districts.history(town.prefix + "/arcade")[-1].review >= start + 60)


def guide(c, town, body):
    here, p = c.atlas.position(body), town.prefix
    if here not in (town.site("bank"), town.site("terrace"), town.site("quay")):
        return ()
    state = status(c, town)
    now = c.reading("sky")
    lines = [f"River arcade  ·  {state}"]
    if state == "prosperous":
        left = c.districts.history(p + "/arcade")[-1].review - now
        lines.append(f"Grain landing open · next review in {left} min.")
        if here == town.site("bank") and _available(c, town, now):
            lines.append("portage  ·  Unload grain for 6 copper, 60 min. One shift today.")
            lines.append("Each delivery also funds one order at the guild.")
    elif here == town.site("quay"):
        if state == "building":
            row = c.districts.history(p + "/arcade")[-1]
            left = row.started + row.stage.duration - now
            lines.append(f"Inspection due in {left} min." if left > 0 else
                         "inspect  ·  Attend the load test and release the crew's pay.")
        else:
            amount, duration, title = _JOBS[state]
            lines.append(f"sponsor  ·  {title}, {amount} copper · crew time {duration} min")
    else:
        lines.append("The quay office handles subscriptions and inspections.")
    return tuple(lines)


def check(c, town, body, action, option):
    p = town.prefix
    if option or action not in ACTIONS:
        raise ValueError("choose a public works activity without a further option")
    if action == "portage":
        c.harvest._present(body, town.site("bank"))
        span = c.intervals.current()
        start = span.start if span and span.body == body else c.reading("sky")
        if not _available(c, town, start):
            raise ValueError("there is no funded porter shift available here")
        return
    c.harvest._present(body, town.site("quay"))
    c.harvest._present(p + "/clerk", town.site("quay"))
    if not c.institutions.active(town.nation + "/court"):
        raise ValueError("the court has suspended work on the landing")
    state = status(c, town)
    if action == "sponsor":
        if state not in _JOBS:
            raise ValueError("no new subscription is due")
        amount, duration, task = _JOBS[state]
        c.harvest._present(p + "/wright", town.site("quay"))
        c.markets._check(body, p + "/subscriptions", amount)
        if c.services.quote(p + "/crew").service.provider != p + "/wright":
            raise ValueError("the contracted crew is no longer available")
        c.districts._check_stage(p + "/arcade", Stage(task, p + "/crew", "Brace both ends", duration))
    else:
        if state != "building":
            raise ValueError("there is no work to inspect")
        record = c.districts.history(p + "/arcade")[-1]
        if c.reading("sky") < record.started + record.stage.duration:
            raise ValueError("the crew has not finished yet")
        if (len(record.stage.bills) != 1 or record.provider != p + "/wright"
                or record.stage.task not in {task for _, _, task in _JOBS.values()}):
            raise ValueError("resolve the changed work order with the keeper")


def finish(c, town, body, action, option, event, *, start):
    check(c, town, body, action, option)
    p, d = town.prefix, c.districts
    project, purse = p + "/arcade", p + "/subscriptions"
    if action == "sponsor":
        amount, duration, task = _JOBS[status(c, town)]
        bill = event + "/crew"
        d.collect(purse, body, amount, basis=task)
        d.commit(bill, purse, p + "/wright", project, amount, authority="Open subscription charter.")
        d.begin(project, Stage(task, p + "/crew", "Brace both ends", duration, bills=(bill,)))
        _barrier(c, town, "works", task)
        return (f"The assessor reserves {amount} copper for the pile crew. Return to the quay "
                f"in {duration} min to inspect the work.")
    if action == "portage":
        c.calendar.add(_shift(town, start), Routine("sky", "Grain shipment", start, 60,
                                                   place=town.site("bank")))
        c.markets.pay(p + "/grain", body, 6, "Landed one consignment before review.")
        c.markets.pay(p + "/grain", p + "/bench", 8, "Market order from the incoming grain convoy.")
        return ("The grain goes under cover. The merchants pay you six copper and place an "
                "eight-copper order with the guild.")
    row = d.history(project)[-1]
    builder = row.provider
    present = (c.atlas.position(builder) == town.site("quay")
               and c.history.reading_at("sky", c.atlas.arrived(builder)) <= row.started
               and c.people.experience(builder).state == "active")
    bill, = row.stage.bills
    due = d.bill(bill).outstanding
    if due:
        d.pay(bill, due, receipt="Crew wages and materials under the subscription charter.")
    if not present:
        d.finish(project, "The crew left before inspection.", interrupted=True)
        prior = next(k for k, (_, _, task) in _JOBS.items() if task == row.stage.task)
        _barrier(c, town, "damaged" if prior == "declining" else prior,
                 "The assessor found no certified deck.")
        return "The crew left. Costs stand, and the assessor cannot open the landing."
    d.finish(project, "A laden grain cart clears the span.", uses=("footway", "grain landing"),
             review=start + 7 * DAY)
    d.assign(town.site("bank"), "grain landing", p + "/clerk", evidence="Witnessed load test.")
    _barrier(c, town, None, "The assessor lifts the ropes after the load test.")
    return "The arcade opens between quay and terrace. Grain shifts resume. Review in seven days."
