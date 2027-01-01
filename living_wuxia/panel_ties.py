"""XVI.12. A personal place in a house or school is not access to its private roll."""

from . import sect_estate, sect_school, urban_house
from .panel_layout import Section
from .panel_record import _pins


def appointments(c, who):
    """Membership belongs to the player. Do not survey nearby or prospective groups."""
    if c.scenes.player() != who:
        raise ValueError("use the current observer for a panel")
    circles = set(c.groups.affiliations(who))
    job_sites = {t.prefix + "/bench" for t in c.urban.history()}
    if who in c.lives._openings:
        job_sites.add("house-roll")
    for key in c.institutions._rolls:
        if not c.institutions.active(key):
            continue
        if key in c.groups._formed and key not in circles:
            continue
        # A stranger can privately put a person's name on an internal list.
        # Only witnessed enrolments, accepted posts and real player offices count.
        roles = tuple(r for r in c.institutions.roles(key, who)
                      if r.agreement or r.by == who or key in job_sites or key in circles)
        if roles:
            yield key, roles


def _posts(c, who, *, schools):
    wards = {s for hub in c.sects.history() for s in c.sects.schools(hub)}
    for key, roles in appointments(c, who):
        profile = c.institutions.get(key)
        school = key in wards or (key not in c.groups._formed and any(
            term in profile.form.lower().split() for term in ("school", "academy", "sect", "lodge")))
        if school != schools:
            continue
        rows = [("Post", ", ".join(r.role for r in roles))]
        if c.organisations.primary(who) == key:
            rows.append(("Affiliation", "Primary"))
        if key in c.groups._formed:
            spec = c.groups.spec(key)
            if spec.kind == "faction":
                rows.append(("Within", c.institutions.get(spec.origin).name))
        rights = dict.fromkeys(p for r in roles for p in r.powers
                               if "/" not in p and c.institutions.has(key, who, p))
        if rights:
            rows.append(("Authority", ", ".join(rights)))
        rows.extend(("Duty", duty) for duty in dict.fromkeys(d for r in roles for d in r.duties))
        if key in wards:
            rows.extend(_at_gate(c, key, who, spend="spend" in rights))
        yield Section(profile.name, tuple(rows))


def _at_gate(c, school, who, *, spend):
    """Local evidence only. Never call the command which posts an assessment."""
    body = c.scenes.body()
    profile = c.institutions.get(school)
    if c.turns.travelling(body) or c.atlas.position(body) != profile.seat:
        return
    if sect_school._readable(c, school, who):
        yield "Reading licence", profile.teaching
    report = c.sects.review(school)
    if spend:
        yield "Local estimate", report.standing
    else:
        posted = [s for s in c.institutions.standings(school) if s.field == "Ward review"]
        if posted:
            yield "Last posted", posted[-1].standing
    yield "Roll", f"{report.members} members · {report.pupils} pupils · {report.watch} on watch"
    if report.territory:
        yield "Leases", ", ".join(report.territory)
    if report.facilities:
        yield "In use", ", ".join(report.facilities)
    if report.allies:
        yield "Lookouts", ", ".join(c.institutions.get(a).name for a in report.allies)
    if spend:
        yield "Available treasury", f"{report.treasury} copper"
        if due := sect_estate.arrears(c, school):
            yield "Unpaid rent", f"{due} copper"
        review = c.intervals.next_at(school + "/rent")
        if review is not None:
            remaining = review - c.reading(c.atlas.place(profile.seat).world)
            yield "Rent review", f"In {remaining} min" if remaining > 0 else "Due"


def sect(c):
    pins = _pins(c, "Sect", "Sect standing")
    sections = [Section("School record", pins)] if pins else []
    sections.extend(_posts(c, c.scenes.player(), schools=True))
    return tuple(sections)


def faction(c):
    pins = _pins(c, "Faction", "Affiliation")
    sections = [Section("Affiliations", pins)] if pins else []
    sections.extend(_posts(c, c.scenes.player(), schools=False))
    return tuple(sections)


def _clans(c, who):
    """The line of custody belongs to the family even after leadership changes."""
    for hub in c.sects.history():
        for school in c.sects.schools(hub):
            profile = c.institutions.get(school)
            if profile.form != "clan" or school not in c.people.person(who).households:
                continue
            # A founding member and their accepted successor have a shared receipt.
            names = {who: "You"}
            for tie in c.households.kin(school, who):
                if (tie.relation == "clan successor" and tie.evidence in c.social._proposals
                        and who in c.social.proposal(tie.evidence).participants
                        and c.social.agreed(tie.evidence)):
                    other = tie.relative if tie.person == who else tie.person
                    names[other] = c.people.person(other).name
            rows = []
            for title, right in (("Ancestral seal", "ancestral seal"),
                                 ("Archive custody", "legacy/" + school + "/manual")):
                holder = c.households.holder(school, right)
                if holder in names:
                    rows.append((title, names[holder]))
            if rows:
                yield Section(profile.name, tuple(rows))


def _neighbours(c, owner):
    """A speaker's observed name is sufficient. Never substitute a private identity."""
    for hub in c.neighbours.history():
        for other in c.neighbours.residents(hub).values():
            if (other, owner) not in c.scenes._past_words:
                continue
            topic = other + "/reply"
            positions = c.scenes._topics.get(owner, {}).get(topic, ())
            if positions:
                yield other, c._accounts[owner][positions[0]].source


def family(c):
    who = c.scenes.player()
    parts = []
    opening, current = [], []
    for line in c.lives.lines(who):
        label, _, detail = line.field.partition(" · ")
        if label in ("Family", "Home", "Called at home", "Household rights", "Home duties"):
            rows = opening if who in c.lives._openings and line.subject.startswith("opening/") else current
            rows.append((detail or label, line.reading))
    if opening:
        parts.append(Section("At the opening", tuple(opening)))
    if current:
        parts.append(Section("Household record", tuple(current)))
    if (who in c.lives._openings and "hearth" in c.people.person(who).households
            and "hearth" in c.households._history):
        rights = [("Right", right) for right, holder in c.households.divisions("hearth")[0].changes
                  if holder == who and c.households.can_act("hearth", right, who)]
        if rights:
            parts.append(Section("Current access", tuple(rights)))
    parts.extend(_clans(c, who))
    kin = [("Sworn sibling", name) for other, name in _neighbours(c, who)
           if c.social.standing(who, other).get("sworn kin") == "sibling"]
    if kin:
        parts.append(Section("Lantern oaths", tuple(kin)))
    estates = [("Courtyard title", c.people.community(t.prefix + "/estate").name)
               for t in c.urban.history() if urban_house._owner(c, t) == who]
    if estates:
        parts.append(Section("Property", tuple(estates)))
    return tuple(parts)


def relationships(c):
    who = c.scenes.player()
    parts = []
    pins = _pins(c, "Allies", "Rivals", "Reputation", "Relationship", "Relationships")
    if pins:
        parts.append(Section("Personal record", pins))
    for other, name in _neighbours(c, who):
        # Only the observer's own side of these public ties. There is no
        # inference about the other speaker's friendship or change of heart.
        views = c.social.standing(who, other)
        rows = []
        if views.get("rivalry") == "riddle rivals":
            rows.append(("Rivalry", "Lantern riddles"))
        if kin := views.get("sworn kin"):
            rows.append(("Sworn kin", kin))
        parts.append(Section(name, tuple(rows) or (("Contact", "Met on the lantern watch"),)))
    return tuple(parts)
