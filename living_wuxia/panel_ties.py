"""XVI.12. A personal place in a house or school is not access to its private roll."""

from . import birth_clans, sect_estate, sect_school, urban_house
from .panel_layout import Section
from .panel_record import _pins


def _world_opening(c, who):
    from .universal import WorldDraft
    return who in c.lives._openings and c.lives.concept(who)[0] == WorldDraft.population


def _hearth_entry(c, who):
    return any(line.field == "Family" and line.subject == "opening/family"
               and line.evidence == "known" for line in c.lives.lines(who))


def _opening_post(c, who, key):
    """A personal copy of the original entry proves only the first appointment."""
    field = {birth_clans.CLAN: "Family · Birth clan", "sect": "Sect",
             "house-roll": "Family"}.get(key)
    if field is None:
        return None
    first = next((r for r in c.institutions.roll(key) if r.person == who), None)
    if key == "house-roll":
        if _hearth_entry(c, who):
            return first
    elif first and first.by == key + "/teacher":
        reading = c.institutions.history(key)[0].profile.name + " · " + first.role
        if any(line.field == field and line.evidence == "known" and
               line.subject.startswith("opening/") and line.statement == reading
               for line in c.lives.lines(who)):
            return first


def appointments(c, who):
    """Membership belongs to the player. Do not survey nearby or prospective groups."""
    if c.scenes.player() != who:
        raise ValueError("use the current observer for a panel")
    circles = set(c.groups.affiliations(who))
    job_sites = {t.prefix + "/bench" for t in c.urban.history()}
    world = _world_opening(c, who)
    if who in c.lives._openings and not world:
        job_sites.add("house-roll")
    for key in c.institutions._rolls:
        if not c.institutions.active(key):
            continue
        if key in c.groups._formed and key not in circles:
            continue
        # A stranger can privately put a person's name on an internal list.
        # Only witnessed enrolments, accepted posts and real player offices count.
        first = _opening_post(c, who, key) if world else None
        roles = tuple(r for r in c.institutions.roles(key, who)
                      if r.agreement or r.by == who or key in job_sites or key in circles
                      or r is first)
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
        elif key == "founding" and who in c.lives._openings and profile.form == "sect":
            rows.extend(_at_court(c, profile, rights))
        elif key == "sect" and _world_opening(c, who):
            rows.extend(_licences(c, who, key + "/manual"))
        if (key in c.estates.keys() and "spend" in rights
                and c.estates.can_spend(key, who) and c.atlas.position(c.scenes.body()) == profile.seat):
            report = c.estates.report(key)
            rows.append(("Upkeep", f"{report.monthly} copper/month · {report.arrears} due"))
            rows.extend((b.kind.title(), f"{b.available} places · quality {b.effective}/5")
                        for b in report.facilities)
            if report.works:
                rows.append(("Construction", ", ".join(report.works)))
        yield Section(profile.name, tuple(rows))


def _at_court(c, profile, rights):
    """Read the independent school's books only on site and with current authority."""
    body = c.scenes.body()
    if c.turns.travelling(body) or c.atlas.position(body) != profile.seat:
        return
    roof = "founding/roof" in c.districts._work
    if not roof and not (_world_opening(c, c.scenes.player()) and _pins(c, "Grounds")):
        return
    if "appoint" in rights:
        yield "Members", str(c.organisations.report("founding").direct)
        yield "Disciples", str(c.organisations.occupied("founding", "outer disciple"))
        yield "Supported places open", str(c.admissions.vacancies("founding/intake"))
    if "repair" in rights:
        grant = c.atlas.claims(profile.seat, "sect grounds").get("founding/ground")
        if grant and grant.holder == "founding":
            yield "Grounds", grant.interest
        if not roof:
            return
        stages = c.districts.history("founding/roof")
        if not stages:
            yield "East roof", "Fallen · work has yet to begin"
        elif stages[-1].finished is None:
            yield "Work under way", stages[-1].stage.task
        else:
            yield "Last inspection", stages[-1].finding
            if stages[-1].uses:
                yield "Usable for", ", ".join(stages[-1].uses)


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
    if clan := _pins(c, "Family · Birth clan", "Family · Parent"):
        sections.append(Section("Family register at entry", clan))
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


def _licences(c, who, manual):
    if (manual in c.legacies._sources and not c.turns.travelling(c.scenes.body())
            and c.legacies.place(manual) == c.atlas.position(c.scenes.body())):
        parts = (birth_clans.OUTER, birth_clans.INNER) if _world_opening(c, who) else (
            birth_clans.OUTER,)
        for part in parts:
            if c.legacies.admitted(manual, who, part) and not c.legacies.loss(manual, part):
                yield "Reading licence", c.legacies.get(manual).legacy.name + " · " + part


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
    world = _world_opening(c, who)
    rights = []
    hearth = (who in c.lives._openings and "hearth" in c.people.person(who).households
              and "hearth" in c.households._history)
    if hearth and (not world or _hearth_entry(c, who)):
        rights = [("Right", right) for right, holder in c.households.divisions("hearth")[0].changes
                  if holder == who and c.households.can_act("hearth", right, who)]
    if (world or hearth) and birth_clans.CLAN in c.people.person(who).households:
        known = (_opening_post(c, who, birth_clans.CLAN) if world
                 else _pins(c, "Family · Birth clan"))
        if known:
            allowed = c.institutions.has(birth_clans.CLAN, who, "consult the birth register")
            if allowed:
                rights.append(("Clan", "Consult the birth register"))
            if allowed or world:
                rights.extend(_licences(c, who, birth_clans.MANUAL))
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
