"""Player observations for Inner Worlds, companions and the surrounding world."""

from collections import Counter

from .panel_layout import Section


def _readings(c, who, *topics):
    """Keep both the public wording and the evidence grade chosen for this observer."""
    rows = []
    for line in c.lives.lines(who):
        field, _, detail = line.field.partition(" · ")
        if field.casefold() in topics:
            rows.append((detail or field, line.reading))
    if rows:
        yield Section("Recorded observations", tuple(rows))


def _clock(local):
    hour, minute = divmod(int(local) % 1440, 60)
    return f"{hour:02d}:{minute:02d}"


def inner(c):
    """The keeper can compare clocks. Custody grants no census or event history."""
    who = c.scenes.player()
    here = c.atlas.place(c.atlas.position(c.scenes.body())).world
    sections = []
    for key, history in c.interiors._history.items():
        entry = history[-1]
        if entry.host != who:
            continue
        role = "Founder and keeper" if entry.founder == who else "Entrusted keeper"
        clock = c._clocks[key]
        rows = [("Custody", role), ("Interior time", _clock(c.reading(key)))]
        if key == here:
            rows.append(("Location", "Within this world"))
        if clock.parent:
            rows.append(("Inner minutes per outer minute", str(clock.rate)))
        if here != key and here != clock.parent:
            rows.append(("Inner minutes per minute here", str(c.ratio(here, key))))
        # A handover starts a new stretch of custody, even for a returning founder.
        start = next(row.local for row in reversed(history) if row.kind in ("found", "entrust"))
        rows.append(("Time in your care", f"{c.reading(key) - start} local min"))
        sections.append(Section(f"Held world {len(sections) + 1}", tuple(rows)))
    for pact in c.pacts._pacts.values():
        if who in (pact.by, pact.delegate):
            # Ratification does not prove the gate is still open.
            sections.append(Section("Passage agreement", (
                ("Role at signing", "Delegate" if pact.delegate == who else "Signatory"),
                ("Uses agreed", " · ".join(pact.modes)),
            )))
    sections.extend(_readings(c, who, "inner world", "inner worlds"))
    return tuple(sections)


def beasts(c):
    """A perceived cue is evidence of an encounter, never proof of consent."""
    who = c.scenes.player()
    book = c.companions
    sections = []
    signs = Counter()
    shared = Counter()
    for contact in book._contacts.values():
        if who == contact.identities[1] and contact.sense:
            signs[contact.sense] += 1
            if contact.result:
                shared[contact.action] += 1
    if signs:
        sections.append(Section("Signs witnessed", tuple(
            (sense.title(), str(count)) for sense, count in signs.items())))
    if shared:
        sections.append(Section("Completed together", tuple(
            (action, f"× {count}") for action, count in shared.items())))

    for stay in book._stays.values():
        if who not in stay.carers and not (who == stay.ward and
                who in c.social.proposal(stay.agreement).participants):
            continue
        care = stay.plan
        rows = [("Your role", "Carer" if who in stay.carers else "Receiving care"),
                ("Stay", "Concluded" if stay.until is not None else "Arranged"),
                ("Food", care.nourishment), ("Shelter", care.shelter),
                ("Exercise", care.exercise), ("Company", care.company),
                ("Departure", care.departure)]
        sections.append(Section("Care terms", tuple(rows)))

    links = [("Attuned through", link.sense) for link in book._bells.values()
             if who in link.identities]
    if links:
        # A silent bell cannot distinguish interference, distance and sleep.
        notes = len(c.scenes._topics.get(who, {}).get("bell", ()))
        sections.append(Section("Bell links", (*links, ("Notes recalled", str(notes)))))
    for history in book._rolls.values():
        last = next((r for r in reversed(history) if who in (r.guardian, r.reader)), None)
        if last:
            sections.append(Section("Last roll witnessed", (
                ("Your role", "Guardian" if last.guardian == who else "Reader"),
                ("Names read", str(len(last.names))),
                ("Time of reading", _clock(last.local)),
            )))
    sections.extend(_readings(c, who, "spirit beast", "beast", "companion"))
    return tuple(sections)


def _timing(report, local):
    route, conditions = report.route, report.conditions
    if conditions.closed:
        return "Closed"
    start = route.next_departure(local)
    if start is None:
        return "No later departure listed"
    parts = []
    if start > local:
        parts.append(f"Wait {start - local} min")
    if route.duration is not None:
        parts.append(f"{route.duration + conditions.delay} min")
    else:
        parts.append("Duration unknown")
        if conditions.delay:
            parts.append(f"+{conditions.delay} min delay")
    return " · ".join(parts)


def _roads(c, who, body, site, now):
    # Keep the last report, even when a live route has since been changed.
    # Use names actually seen on visits, never a new name on the keeper's map.
    signs = {key: way.title() for way, key in c.urban._walks.get(site, {}).items()}
    count = 0
    for (observer, key), reports in c.atlas._reports.items():
        if observer != who:
            continue
        report = reports[-1]
        if report.route.origin != site:
            continue
        count += 1
        visit = c.continuity._visits.get((who, body, report.route.destination))
        name = visit[1].location if visit else signs.get(key, f"Route {count}")
        yield name, _timing(report, now)


def world(c):
    """The actual scene, prior visits and the observer's last route reports."""
    who, body, scene = c.scenes.player(), c.scenes.body(), c.scenes.resume()
    site = c.atlas.position(body)
    travelling = c.turns.travelling(body)
    if travelling:
        elapsed = c.intervals.current().elapsed
        rows = [("On the road", f"{elapsed} min")]
    else:
        arrived = c.history.reading_at(c.atlas.place(site).world, c.atlas.arrived(body))
        rows = [("Time here", f"{scene.local - arrived} min")]
    if scene.company:
        rows.append(("In view", " · ".join(scene.company)))
    if previous := c.continuity._previous:
        rows.append(("Last visit", f"{_clock(previous.local)} · {scene.local - previous.local} min ago"))
    sections = [Section("Surroundings", tuple(rows))]
    if not travelling:
        reports = tuple(_roads(c, who, body, site, scene.local))
        if reports:
            sections.append(Section("Last route reports", reports))
    sections.extend(_readings(c, who, "world event", "world", "route", "weather"))
    return tuple(sections)
