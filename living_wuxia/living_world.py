"""Materialise only the places reached. All opening resources have a named source."""

from .admissions import Opening
from .background import Ambition
from .economy import DAY
from .harvest import Crop, _count
from .living_enterprise import Stewardship


def appoint(c, estate, body, supplier, *, reason, refine=False, period=DAY, market="", kitchen=0):
    """Recurring decisions run in the ordinary background interval machinery."""
    site = c.estates.get(estate)
    now = c.reading(c.atlas.place(site.place).world)
    act = Stewardship(estate, supplier, refine, market, kitchen)
    ambition = Ambition(body, site.place, "Tend the holding and meet its bills.", (act,))
    c.background.plan(estate + "/stewardship", ambition, first=now + period,
                      period=period, reason=reason)


def provisions(c, key, seller, quantity, *, freight=0):
    e = c.economy
    place = e.get(key).place
    why = "Rice merchant's opening store after the last delivery."
    name = key + "/rice"
    c.harvest.reap(name, Crop("Hulled rice", "daily portion", place, seller, 1, quantity,
                              "District growers", "Mill crew", c.people.owner(seller),
                              "Delivery cleared", why, shelf_life=120 * DAY, weight=1))
    e.revise(key, "grain", normal=quantity, freight=freight,
             reason="Number of portions normally on hand and last recorded cartage.")
    e.offer(key, "grain", name, seller=seller, reason=why)


def roadside(c, land):
    e, p = c.economy, land.prefix
    body, key = p + "/vendor", p + "/exchange"
    size = ("hamlet", "village", "town").index(land.size)
    e.open(key, land.town, reason="A local counter on the wayfarer's route.",
           price_level=(92, 96, 100)[size], wage_level=(85, 95, 105)[size])
    provisions(c, key, body, 10 * (1 + size), freight=int(land.minutes >= 18))
    c.estates.seed(body, body, land.town, members=size + 1, seed=land.seed, kind="business")
    c.markets.fund(body, e.wage(key), "The merchant's opening labour purse.")


def bootstrap(c, p, b, loc, family, org):
    seed = p["world-seed"]
    tier = ("isolated", "village", "town", "city", "metropolis", "capital").index(loc["settlement"])
    # A district counter samples one named neighbourhood, never the entire census.
    base = dict(price_level=(90, 95, 100, 110, 125, 120)[tier],
                wage_level=(80, 90, 100, 115, 125, 135)[tier],
                reason="Local leases and ordinary pay in " + loc["district"])
    prices = dict(b.get("economy", {}))
    stock = _count(prices.pop("portions", 16 + tier * 12))
    freight = prices.pop("freight", int(loc["biome"] in ("heights", "steppe")))
    capital = prices.pop("capital", None)
    public = prices.pop("public_fund", None)
    relief = _count(prices.pop("relief", 2), zero=True)
    base.update(prices)
    for key, place in (("district", "market"), ("neighbourhood", "home"), ("outskirts", "beyond")):
        c.economy.open(key, place, **base)
    provisions(c, "district", "vendor", stock, freight=freight)
    for item in ("herb", "greens", "pill"):
        c.economy.revise("neighbourhood", item, normal=max(4, stock // 2),
                         reason="Seasonal trade at neighbouring estate gates.")
    wage = c.economy.wage("district")
    capital = wage * (2 + tier) if capital is None else _count(capital, zero=True)
    public = wage * (5 + tier * 2) if public is None else _count(public, zero=True)
    if capital:
        c.markets.fund("vendor", capital, "Opening working capital of the provision merchant.")
    if public:
        c.markets.fund("polity", public, "Prior district dues carried forward for public works.")

    sites = dict(b.get("estates", {}))

    def add(key, place, kind, members, body=None):
        fields = sites.pop(key, {})
        if not isinstance(fields, dict) or set(fields) - {"buildings", "vein", "reason", "refine"}:
            raise ValueError("give a local inventory, vein survey and work mandate")
        if kind == "founder" and (fields.get("buildings") or fields.get("refine")):
            raise ValueError("the new founder has no working premises or retainers")
        why = fields.get("reason", "Local survey at entry in " + loc["district"])
        if "buildings" in fields:
            c.estates.establish(key, key, place, kind=kind, buildings=fields["buildings"],
                                custodian=body, reason=why)
        else:
            c.estates.seed(key, key, place, kind=kind, members=members, seed=seed,
                           reason=why, custodian=body)
        spring = fields.get("vein")
        if isinstance(spring, dict):
            c.husbandry.link(key, reason=why, **spring)
            uses = {k: 1 for k in ("garden", "chamber", "furnace", "formation")
                    if c.estates.capacity(key, k)}
            if uses:
                c.husbandry.allocate(key, uses, reason=why)
            spring = False
        local = body if body and c.atlas.position(body) == place else None
        c.husbandry.seed(key, local, members=members, seed=seed, kind=kind, vein=spring)
        if local and local != "player":
            refine = fields.get("refine", kind in ("clan", "sect"))
            market = "neighbourhood" if kind in ("clan", "sect") else ""
            period = DAY if c.husbandry.plots(key) or refine else 30 * DAY
            kitchen = relief if kind == "civic" else 0
            if kitchen:
                period, market = 7 * DAY, "district"
            appoint(c, key, local, "maintenance/" + loc["district"], reason=why, refine=refine,
                    period=period, market=market, kitchen=kitchen)

    add("vendor", "market", "business", tier + 1, "vendor")
    add("polity", "market", "civic", min(1000, loc["population"]), "steward")
    if family["kind"] != "none":
        add("hearth", "home", "home", 1 + len(family["members"]),
            c.households.holder("hearth", "treasury"))
    for key, branch in (("birth-clan", org["clan"]), ("sect", org["sect"])):
        if not branch:
            continue
        if branch["kind"] == "founder":
            add("founding", c.institutions.get("founding").seat, "founder", 1, "player")
            c.estates.link("founding", "founding/intake", teachers=1)
            continue
        n, teacher = branch["members"], key + "/teacher"
        add(key, "home", "clan" if key == "birth-clan" else "sect", n, teacher)
        places = max(1, n // 10)
        opening = key + "/intake"
        c.admissions.open(opening, key, Opening(
            "visiting pupil", places, "Apply to the instructor", "Requires agreement and lodging.",
            (), "Seats on the active branch register."), by=teacher)
        c.estates.link(key, opening, teachers=min(places, 8))
    if sites:
        raise ValueError("no such estate in this origin · " + ", ".join(sorted(sites)))


def landing(c, realm, site, size):
    """A city broker, its existing commission workshop and the district counter."""
    body, key = site + "/vendor", site + "/exchange"
    c.economy.open(key, site, reason="Guild rates at the landing in " + realm.name,
                   price_level=(105, 120, 130)[size], wage_level=(110, 125, 140)[size])
    provisions(c, key, body, 40 + 20 * size)
    c.markets.fund(body, c.economy.wage(key) * (size + 2), "Opening day-labour purse.")
    for who in (body, site + "/maker"):
        c.estates.seed(who, who, site, members=3 * (size + 1), seed=realm.seed, kind="business")


def local_brief(c, body, focus):
    """Private guidance. Spare the GM a global inventory or hidden-price search."""
    here = c.atlas.position(body)
    e = c.economy
    for key in e.keys():
        if e.get(key).place != here and key not in focus:
            continue
        rice = e.quote(key, "grain")
        yield (f"{key} · porter {e.wage(key)} copper/day · rice {rice.unit}/portion "
               f"· listed {rice.supply} · funded demand {rice.orders} · {rice.reason}")
        for product in ("greens", "herb", "pill"):
            if e.stock(key, product) or product in focus:
                q = e.quote(key, product)
                yield f"{product} · reference {q.unit} copper · listed {q.supply} · {q.reason}"
    for key in c.estates.keys():
        site = c.estates.get(key)
        if site.place != here and key not in focus:
            continue
        report = c.estates.report(key)
        facilities = ", ".join(f"{b.kind} {b.available} Q{b.effective}" for b in report.facilities)
        book = e.statement(site.owner, since=max(0, c.now - 30 * DAY))
        msg = (f"{key} · roll {report.members} · {facilities or 'no working installations'}"
               f" · spendable {book.available} · last 30 common days in {book.received} out {book.paid}"
               f" · upkeep {report.monthly}/month"
               f" · overdue {report.arrears} · fresh lots {len(c.husbandry.stock(key))}")
        if spring := c.husbandry.spring(key):
            msg += f" · {spring.affinity} vein grade {spring.grade} at {spring.condition}%"
        if (opening := key + "/intake") in c.admissions._openings:
            s = c.organisations.intake(opening)
            msg += f" · {s.vacancies} possible entrants · limited by {', '.join(s.limits)}"
        if report.works:
            msg += " · building " + ", ".join(report.works)
        yield msg
        for job, item in c.fabrication._jobs.items():
            if item.estate == key and (job in focus or item.state == "working"):
                yield f"{job} · {item.recipe.name} · {item.state} · {item.duration} min"
