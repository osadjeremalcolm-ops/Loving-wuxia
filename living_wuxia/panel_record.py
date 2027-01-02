"""Sections 47 and 50. Personal readings, possessions and unfinished business."""

from .context_turn import snapshot
from .creation import QUALITY
from .lives import _GROUPS
from .panel_layout import Section, meter


def _pins(c, *names):
    return tuple((line.field.split(" · ", 1)[-1], line.reading)
                 for line in c.lives.lines(c.scenes.player())
                 if any(line.field == k or line.field.startswith(k + " · ") for k in names))


def _means(work):
    if work.purse is not None:
        yield "Purse", f"{work.purse} copper"
        if work.spendable != work.purse:
            yield "Spendable", f"{work.spendable} copper"


def _vitals(work):
    for name, amount, capacity in work.reserves:
        yield name.title(), meter(amount, capacity)
    for sign in work.injuries:
        yield "Injury", sign


def _tasks(work):
    if work.status == "active":
        yield f"Step {work.completed + 1}/{work.total}", work.activity
    elif work.status == "watch":
        yield "Watch", work.activity
    if work.left is not None:
        yield "Elapsed", f"{work.elapsed} min"
        yield "Remaining", f"{work.left} min" if work.left else "Time elapsed, outcome pending"
    if work.request:
        yield "Invitation", {
            "reply": "Open · ask, accept or decline",
            "asked": "Question asked · decision open",
            "clarified": "Clarified · decision open",
            "pending": "Recover the original exchange",
        }[work.request]


def _identity(c):
    return c.lives._display(c.scenes.player())


def overview(c):
    work, fields = snapshot(c), _identity(c)
    rows = [(k, fields[k]) for k in ("Age", "Realm", "Cultivation method", "Spirit Root") if k in fields]
    rows.extend(_vitals(work))
    rows.extend(_means(work))
    if work.goods:
        rows.append(("In transit" if work.travelling else "In hand",
                     " · ".join(f"{name} × {n}" for name, n in work.goods[:3])))
        if len(work.goods) > 3:
            rows.append(("Inventory", f"{len(work.goods) - 3} more entries"))
    sections = [Section(fields.get("Name", "Current condition"), tuple(rows))] if rows else []
    pending = list(_tasks(work))
    threads = c.continuity.threads()
    if threads:
        pending.append(("Open threads", str(len(threads))))
    if pending:
        sections.append(Section("In progress", tuple(pending)))
    return tuple(sections)


def body(c):
    fields = _identity(c)
    work = snapshot(c)
    rows = list(_vitals(work))
    shown = {k for k, _ in rows}
    for key in ("Strength", "Constitution", "Speed", "Perception", "Stamina", "Qi", "Health",
                "Health at dawn", "Appearance"):
        if key in fields and key not in shown:
            rows.append((key, fields[key]))
    rows.extend(_pins(c, "Body", "Injury", "Recovery"))
    return (Section("Condition", tuple(rows)),) if rows else ()


def character(c):
    """Every original field remains available. Keep historical notes separate."""
    fields, work = _identity(c), snapshot(c)
    fields.update(_means(work))
    vitals = tuple(_vitals(work))
    # A player who has never tested their aptitude gets no value from the GM's draw.
    for name, value in vitals:
        if name != "Injury":
            fields[name] = value
    acquired = [(c.martial.teaching(art).art.name, c.martial.mastery(person, art))
                for person, art in c.martial._evidence if person == c.scenes.player()]
    demonstrated = [(form, level) for form, level in acquired if level]
    if demonstrated:
        fields.setdefault("Martial Arts", " · ".join(form for form, _ in demonstrated))
        levels = " · ".join(f"{form} ({level})" for form, level in demonstrated)
        fields["Technique Mastery"] = " · ".join(filter(None, (fields.get("Technique Mastery"), levels)))
    sections = []
    for title, keys in _GROUPS:
        rows = [(key, fields.pop(key, "Unassessed")) for key in keys]
        if title == "Foundation" and "Cultivation method" in fields:
            rows.append(("Cultivation method", fields.pop("Cultivation method")))
        if title == "Body":
            rows.extend((k, v) for k, v in vitals if k == "Injury")
        if title == "Resources" and work.goods:
            label = "In transit" if work.travelling else "In hand"
            rows.extend((label, f"{name} × {count}") for name, count in work.goods)
        sections.append(Section(title, tuple(rows)))
    if fields:
        sections.append(Section("Other readings", tuple(fields.items())))
    return tuple(sections)


def _manifest(c, work):
    """During a crossing the manifest supersedes the origin's unsplit stock."""
    if work.travelling:
        for key, units in c.turns.pending(c.turns.current())[0].action.carry:
            yield c.harvest.lot(key), units, "In transit"
        return
    body = c.scenes.body()
    place = c.atlas.position(body)
    for key in c.harvest._history:
        lot = c.harvest.lot(key)
        if lot.holder == body and lot.quantity and lot.place == place and lot.store is None:
            status = ("Spoiled" if c.harvest.spoiled(key) else
                      "In hand" if c.harvest.available(key) else "Unavailable")
            yield lot, lot.quantity, status


def _appraisal(c, key, body):
    # The latest repair may be another artisan's private work. Only the first
    # finish at the player's own bench is sufficient evidence by itself.
    if key not in c.creation._works or c.people.owner(body) != body:
        return ()
    work = c.creation.get(key)
    if work.maker != body or len(work.finishes) != 1:
        return ()
    f = work.finish
    rows = [("Origin", "Your own work"), ("Use", work.design.idea)]
    if f.quality:
        rows.append(("Quality", f"{QUALITY[f.quality - 1]} · {f.quality}/5"))
    if f.power:
        rows.append(("Power", f.power))
    rows.extend(("Limit", v) for v in f.limits)
    return tuple(rows)


def inventory(c):
    work, body, owner = snapshot(c), c.scenes.body(), c.scenes.player()
    cash = tuple(_means(work))
    sections = [Section("Funds", cash)] if cash else []
    if not work.travelling:
        from .market_tasks import offers
        public = tuple((a.task.title(), a.description) for a in offers(c, body))
        if public:
            sections.append(Section("At the counter", public))
    for lot, n, state in _manifest(c, work):
        crop = c.harvest.crop(lot.crop)
        rows = [(state, f"{n} × {crop.unit}")]
        if crop.weight is not None:
            rows.append(("Load", str(n * crop.weight)))
        sections.append(Section(crop.name, tuple(rows)))
    if not work.travelling:
        for key, item in c.markets._goods.items():
            if item.holder != body or item.place != c.atlas.position(body) or c.markets.listing(key):
                continue
            status = "Your property" if item.owner == owner else "In your keeping"
            rows = [("Custody", status), ("Condition", item.condition)]
            loan = c.keeping.current(key)
            if loan and loan.borrower == owner:
                rows.append(("Terms", loan.terms))
                if loan.before is not None:
                    left = loan.before - c.reading(loan.clock)
                    due = f"Under {left} min on the lender’s clock" if left > 0 else "Overdue"
                    rows.append(("Return", due))
            rows.extend(_appraisal(c, key, body))
            sections.append(Section(item.name, tuple(rows)))
        for key, item in c.creation._works.items():
            if (key in c.creation._marketed or item.holder != body or not item.finish):
                continue
            readings = _appraisal(c, key, body)
            if key in c.creation._batches:
                servings = c.creation.batch(key).remaining
                if not servings:
                    continue
                readings += (("Servings left", str(servings)),)
            if readings:
                sections.append(Section("Workshop piece", readings))
    papers = sum(c.letters.carrier(k) == body for k in c.letters._custody)
    if papers:
        sections.append(Section("Correspondence", (("Papers carried", str(papers)),)))
    evidence = _pins(c, "Item", "Inventory", "Appraisal", "Spirit Stones")
    if evidence:
        sections.append(Section("Recorded appraisals", evidence))
    return tuple(sections)


def quests(c):
    ctime = snapshot(c)
    pending = tuple(_tasks(ctime))
    sections = [Section("Current instruction", pending)] if pending else []
    for t in c.continuity.threads():
        rows = [("Marked at", t.location)]
        if t.due is not None:
            left = t.due - c.reading(t.world)
            state = "Shown" if t.notified is not None else f"{left} min left there" if left > 0 else "Due"
            rows.append(("Reminder", state))
        sections.append(Section(t.key, tuple(rows)))
    for job in c.commissions._jobs.values():
        if c.scenes.player() not in job.party:
            continue
        order = job.warrants[-1]
        if order.agreement and c.social.agreed(order.agreement):
            brief = order.brief
            rows = (("Task", brief.request), ("Conduct", brief.conduct),
                    ("Provision", brief.provision), ("Fulfilment", brief.fulfilment))
        elif order.duty:
            rows = (("Duty", order.duty),)
        else:
            continue
        sections.append(Section("Field assignment", rows))
    pinned = _pins(c, "Home duties", "Quest", "Opportunity", "Commitment")
    if pinned:
        sections.append(Section("Recorded commitments", pinned))
    return tuple(sections)


def npc(c):
    # A displayed name does not identify a disguised body. Never fetch its profile.
    names = tuple(("Present", name) for name in c.scenes.resume().company)
    sections = [Section("In view", names)] if names else []
    readings = _pins(c, "NPC", "Acquaintance")
    if readings:
        sections.append(Section("Personal observations", readings))
    return tuple(sections)
