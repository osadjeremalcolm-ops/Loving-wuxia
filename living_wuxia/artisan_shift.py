"""One NPC work order, called by local stewardship after tending the fields."""

from .fabrication import Recipe


def shift(c, estate, body):
    """Settle yesterday's firing, then attempt at most one paid firing today.

    The steward keeps physical custody. This routine cannot spend player funds,
    sell goods, displace an existing commitment or choose a risky dose.
    """
    site = c.estates.get(estate)
    artisan = c.people.owner(body)
    if "player" in (artisan, site.owner, site.custodian) or artisan == site.owner:
        return ""
    if not c.estates._active(estate):
        return ""
    report = []
    clock = c.reading(c.atlas.place(site.place).world)
    prefix = f"dispensary/{estate}/{body}/"
    f = c.fabrication
    for key, job in tuple(f._jobs.items()):
        if (job.estate != estate or job.maker != body or job.state != "working"
                or not key.startswith(prefix)):
            continue
        if clock < job.local + job.duration:
            return ""
        try:
            finished = f.finish(key)
        except ValueError:
            return "Reed tonic awaits review of the interrupted firing."
        report.append(f"{key} · reed tonic × {finished.yield_count}, quality {finished.quality}/5.")
    key = f"{prefix}{clock // 1440}"
    if (key in f._jobs or not c.estates.can_spend(estate, site.custodian)
            or f._vacant(estate, "furnace") < 1):
        return " ".join(report)
    stock = set(c.husbandry.stock(estate))
    reed = next((row for row in c.husbandry.yields(estate)
                 if row.name == "Spirit reed" and row.lot in stock
                 and c.harvest.lot(row.lot).holder == body), None)
    if not reed:
        return " ".join(report)
    # A specialist's hour at the prevailing skilled wage, ten copper at par.
    market = next((m for m in c.economy.keys() if c.economy.get(m).place == site.place), None)
    wage = c.economy.wage(market, "smith", minutes=60) if market else 10
    if c.markets.spendable(site.owner) < wage:
        report.append("Reed tonic awaits the furnace wage.")
        return " ".join(report)
    skill = 4 if artisan in c.people.specialists("alchemy") else 2
    try:
        job = f.begin(key, estate, body,
                      Recipe("pill", "Reed tonic", "Settle scattered qi", difficulty=1),
                      inputs={reed.lot: 1}, skill=skill, material=reed.quality,
                      wage=wage, by=site.custodian, commission=True, evidence="Dispensary rota. Single-stem decoction.")
    except ValueError:
        report.append("Reed tonic awaits a free artisan and usable supplies.")
    else:
        report.append(f"{key} · furnace reserved for {job.duration} minutes, wage {wage} copper.")
    return " ".join(report)
