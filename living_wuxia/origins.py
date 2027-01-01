"""Create a resident of the wider Reed Sky, then materialise their starting district."""

from secrets import randbelow

from .campaign import CharacterDraft, PLAYER, _LABELS, _PERSONAL, _confirm
from .geography import label
from .harvest import _count
from .identity import Person
from .origin_houses import STANDINGS, family, home
from .origin_peoples import KIN, body, development, establish
from .origin_regions import REGIONS, district
from .origin_rolls import CONSTRAINTS, FIELDS, FREE, MORNINGS, ROLLS, distribution, possible, record
from .origin_rolls import DETAILS, PREMISES
from .reed_harbour import DATE


def catalogue():
    """Only public entry points. No private odds, hidden resources or events."""
    lines = ["Reed Sky  ◇  Starting districts",
             "world  ·  Generate a district, family and affiliations. Supply --blueprint FILE for a keeper's choices.",
             "tern  ·  Tern Harbour  ·  human  ·  ferry, kiln, clinic",
             "sky  ·  Draw from the following spring rolls"]
    for key, region in REGIONS.items():
        lines.append(f"{key}  ·  {region.name} ({region.land})  ·  {', '.join(ROLLS[key])}")
    lines.extend(("Regional standings  ·  " + ", ".join(STANDINGS),
                  "Regional training  ·  untrained, initiate, practitioner, teacher, adept",
                  "Optional beginnings  ·  " + " · ".join(
                      f"--choose {k} {v}" for k, v in PREMISES.items()),
                  "Use --new --origin sky or --create --origin DISTRICT to begin."))
    return "\n".join(lines)


def _ticket(ranges, ticket):
    """Sample whole ranges without expanding the large Scale V weights."""
    if ticket is not None:
        ticket = _count(ticket)
        if not any(lo <= ticket <= hi for _, lo, hi in ranges):
            raise ValueError("that ticket cannot keep the other choices")
        return ticket
    pick = randbelow(sum(hi - lo + 1 for _, lo, hi in ranges))
    for _, lo, hi in ranges:
        if pick <= hi - lo:
            return lo + pick
        pick -= hi - lo + 1


class OriginDraft(CharacterDraft):
    """No district exists until the player accepts their life."""

    population = ("Reed Sky, spring rolls of Bitter Quince, Seven Wells, Eel Crown, "
                  "Red Roof, High Nest and the Grove.")
    seed_scope = "sky"
    fields = FIELDS
    optional = (*CharacterDraft.optional, *PREMISES, *DETAILS)
    _distribution = staticmethod(distribution)

    _prepare = None  # The district can still change until entry.

    def __init__(self, *, concept="A resident of the Reed Sky.", choices=None):
        super().__init__(concept=concept, choices=choices)

    def remaining(self):
        facts = self.facts()
        generated = tuple(k for k, parent in DETAILS.items()
                          if k != "memory" and parent in facts and k not in facts)
        return super().remaining() + generated

    def choose(self, field, value):
        self._open()
        field = label(field)
        facts = self.facts()
        if field in ("age", "coins", "clan_size"):
            if isinstance(value, str) and value.isdecimal():
                value = int(value)
            value = str(_count(value, zero=field == "coins"))
        else:
            value = label(value)
        if field in PREMISES:
            if value != PREMISES[field]:
                raise ValueError(f"choose {PREMISES[field]} for {field}")
        elif field in DETAILS:
            if DETAILS[field] not in facts:
                raise ValueError(f"choose {DETAILS[field]} before setting {field}")
            if field == "clan_size" and int(value) < 2:
                raise ValueError("the family register must include parent and child")
        elif field in CONSTRAINTS:
            if not possible({**facts, field: value}):
                raise ValueError("no opening matches this district, people, standing, age and training")
        elif field == "morning":
            if value not in ("clear", "delayed"):
                raise ValueError("choose a clear or delayed morning")
        elif field not in FREE and field != "coins" and value not in dict(distribution(field, facts)[0]):
            raise ValueError(f"choose a supported value for {field}")
        return self._c.lives.choose(PLAYER, field, value, reason=_PERSONAL)

    def reroll_ranges(self, field):
        """Original one-based intervals narrowed by any later fixed choices."""
        field = label(field)
        facts = self.facts()
        if field not in facts or not self.options(field):
            raise ValueError("only an existing draw can be rerolled")
        live = {r.field: r.table for r in self.history() if r.field in facts}
        bins = live[field].weights
        widths = dict(bins)
        if field in CONSTRAINTS:
            # Ignore the results which Lives.draw would retire on a change.
            changed = {field}
            while True:
                more = {k for k, t in live.items() if t and changed.intersection(t.depends)}
                if more <= changed:
                    break
                changed.update(more)
            kept = {k: v for k, v in facts.items() if k not in changed}
            widths = dict(distribution(field, kept)[0])
        ranges, cursor = [], 0
        for value, count in bins:
            # Keep the old start of each bin. A late choice of fox, for example,
            # leaves exactly one ticket per fox resident in each district.
            if value in widths:
                ranges.append((value, cursor + 1, cursor + min(count, widths[value])))
            cursor += count
        return tuple(ranges)

    def reroll(self, field, *, reason, ticket=None):
        self._open()
        field, reason = label(field), label(reason)
        ticket = _ticket(self.reroll_ranges(field), ticket)
        return self._c.lives.draw(PLAYER, field, ticket=ticket, reroll=reason)

    def preview(self):
        p = self.facts()
        lines = ["Reed Sky  ◇  Before play"]
        if "origin" in p:
            region = REGIONS[p["origin"]]
            lines.append(f"Home  ·  {region.home}, {region.name} ({region.land})")
            lines.append(f"Language  ·  {region.language}")
            if "morning" in p:
                lines.append("Public way  ·  " + _morning(p)[0])
        if "people" in p:
            kin = KIN[p["people"]]
            lines.append(f"Form  ·  {kin.name}. {kin.movement}")
        for key, title in {**_LABELS, "standing": "Standing", "household": "Household",
                           "training": "Training", "coins": "Personal purse in copper"}.items():
            if key in p:
                lines.append(f"{title}  ·  {p[key]}")
        for key, title in (("birth", "Birth"), ("clan", "Clan"), ("clan_size", "Family roll"),
                           ("arrival", "Arrival"), ("memory", "Carried memory"),
                           ("founding", "Founding"), ("school", "New school")):
            if key in p:
                lines.append(f"{title}  ·  {p[key]}")
        return self._review(lines)

    @staticmethod
    def _enter(c, profile, brief):
        origin = profile["origin"]
        region = REGIONS[origin]
        p = dict(profile, language=region.language)
        district(c, origin)
        record(c, origin)
        family(c, p)
        kin = KIN[p["people"]]
        person = Person(
            p["name"], homes=("home",), households=("hearth",), communities=("locals", "hearth"),
            origin=p["birthplace"], languages=(p["language"],), ancestry=(kin.name,),
            upbringing=(p["education"], p["standing"]), familiar_skills=(p["work"],),
            development=development(p["people"], p["age"]),
            occupations=(p["work"], "Second Chime teacher") if p["training"] == "teacher"
                        else (p["work"],))
        site = "beyond" if "founding" in p else "home"
        c.lives.arrive(PLAYER, person, body(p), place=site, age=int(p["age"]),
                       reason="Spring household roll of " + region.name)
        extra = {}
        if "arrival" in p:
            from . import other_life
            extra.update(other_life.establish(c, p))
        else:
            c.souls.trace(PLAYER, PLAYER, basis="An independent life recorded by " + p["household"])
        c.background.protect(PLAYER)
        c.relationships.follow(PLAYER)
        c.directions.permit(PLAYER, limits="Only my explicit directions. Leave commitments to me.")
        arts = establish(c, PLAYER, p)
        hearth = home(c, PLAYER, p)
        if "birth" in p:
            from . import birth_clans
            extra.update(birth_clans.establish(c, p))
        if "founding" in p:
            from . import ruined_grounds
            extra.update(ruined_grounds.establish(c, p))
        _opening(c, p, region, kin, hearth, arts, brief, extra)


def _morning(p):
    clear, slow, extra = MORNINGS[p["origin"]]
    return (clear, 0) if p["morning"] == "clear" else (slow, extra)


# The same family right can provoke a different question in each district.
# Nobody has promised labour, accepted a seat or surrendered an item.
_QUESTIONS = {
    "quince": {
        "common": "how would you patch a hive roof without trapping the first queen inside?",
        "merchant": "mind if I open your glazed jar? I want to know if the frost got through.",
        "noble": "come hear this name. Does it sound like the old word for a hive keeper to you?",
        "sect": "the bees are louder than the practice bell. Can you still pick out the alarm?",
        "wild": "if the first swarm crosses the wall, where would you mark its path?",
    },
    "basin": {
        "common": "how many times can you stitch wet hide before the seam gives out?",
        "merchant": "would your blue flask fetch more here or at the next well?",
        "noble": "the last rider on this roll has two names. Which one would you call at the well?",
        "sect": "a mare hears the bell before the rider. Want to try the quiet stroke first?",
        "wild": "the foals have trampled every sign I left. What would you use this time?",
    },
    "crown": {
        "common": "could you mend a screen with that shuttle while the tide is running?",
        "merchant": "hear that rattle in your pearl flask? Shall we open it before you name a price?",
        "noble": "the old roll lists the brood under two rivers. Which family gets the first lamp?",
        "sect": "one bell above water and one below. Which alarm do you want to hear first?",
        "wild": "where would you tie a marker that a swimmer and a boat crew could both see?",
    },
    "roof": {
        "common": "are those hairline cracks on the gauge or is it my eyesight again?",
        "merchant": "a bowl that survives the kiln is easy to sell. Should we try yours in the cold?",
        "noble": "the seventh family left a colour instead of a name. How should I read it aloud?",
        "sect": "do you hear that high note from the shutters? How close is it to the alarm?",
        "wild": "what mark would you leave beside a vent that looks warm and blows cold?",
    },
    "tables": {
        "common": "could you put a new eye in a rope with that fid before the wind turns?",
        "merchant": "your reed chime has gone quiet. Do you think the buyer will notice?",
        "noble": "how do we read the names of a crew when their island is still missing?",
        "sect": "will you listen from the rim? I need to know where the echo overtakes the bell.",
        "wild": "the cradle swings wide in this wind. Where would you mark a safe landing?",
    },
    "grove": {
        "common": "would a root comb part those threads without breaking the live ones?",
        "merchant": "what date would you cut on a sale today, with the eastern relay down?",
        "noble": "the parent tree hasn’t answered yet. Shall we wait before reading the names?",
        "sect": "can a bell carry a message past a broken root? I’d like to try. Will you listen?",
        "wild": "how would you mark the hollow ground if the trees move again tonight?",
    },
}


def _opening(c, p, r, kin, hearth, arts, brief, extra):
    notice, delay = _morning(p)
    for route in ("home-market", "market-home"):
        if delay:
            c.atlas.set_route_conditions(route, delay=delay, reason=notice)
        if "arrival" not in p or "founding" not in p:
            c.atlas.report(PLAYER, route, notice)
    if "founding" in p:
        for route in ("beyond-market", "market-beyond"):
            c.atlas.report(PLAYER, route, "District map on the back of the grant.")
    if "arrival" in p:
        _awakening(c, p, r, kin, hearth, arts, extra, brief)
        return
    lines = {title: p[key] for key, title in _LABELS.items() if key in p}
    lines.update({
        "People": kin.name, "Stage of life": development(p["people"], p["age"]),
        "Movement": kin.movement, "Needs": ", ".join(kin.needs),
        "Language": r.language, "Standing": p["standing"], "Home": r.home + ", " + r.name,
        "Route": f"{r.home} to {r.market} in {r.walk + delay} minutes by the public way.",
        "Spirit Root": "Untested", **arts, **hearth.lines, **extra,
    })
    if kin.tag == r.tag:
        c.atlas.report(PLAYER, "shortcut", "A familiar way to the market.")
        lines["Shortcut"] = f"{r.shortcut} About {r.walk // 2} minutes with a light load."
    c.tell(PLAYER, "history", r.record, r.history)
    c.tell(PLAYER, "custom", r.festival, r.custom)
    c.tell(PLAYER, "clock", "Spring almanac", DATE)
    c.calendar.remember(PLAYER, "festival", c.calendar.routine("festival").start,
                        source="Spring almanac", welcome=True, note=r.festival)
    c.tell(PLAYER, "road", "Dawn report", notice)
    c.tell(PLAYER, "request", "Night watch", r.habitat.damage)
    _confirm(c, lines)
    if "founding" in p:
        _court(c, p, r, extra, brief)
        return
    if "birth" in p:
        from .birth_clans import lesson
        parent = c.people.person("clan-parent").name
        company = (*hearth.company, ("clan-parent", parent))
        description, question = lesson(p, parent)
        c.scenes.say("first-words", "clan-parent", "morning", question,
                     source=parent, to=(PLAYER,), witnesses=("elder", "housemate"))
        opening = [DATE]
        if not brief:
            opening.extend((f"You are {p['name']}, aged {p['age']}, born into the {p['clan']}. "
                            f"{hearth.lines['Family']}", r.custom))
        opening.append(description)
        c.scenes.pause(PLAYER, "\n\n".join(opening), location=r.home + " · " + r.name,
                       company=company, last="morning")
        return
    elder = dict(hearth.company)["elder"]
    question = _QUESTIONS[p["origin"]][p["standing"]]
    c.scenes.say("first-words", "elder", "morning", f"{p['address']}, {question}",
                 source=elder, to=(PLAYER,), witnesses=("housemate",))
    opening = [DATE]
    if not brief:
        form = kin.name if p["people"] == "crane" else kin.name.lower()
        opening.extend((r.history, r.custom,
                        f"You are {p['name']}, a {form} aged {p['age']}. "
                        f"{hearth.lines['Family']}",
                        hearth.lines["Household rights"]))
    opening.extend((notice, f"Word from {r.beyond} reaches the house. {r.habitat.damage}"))
    c.scenes.pause(PLAYER, "\n\n".join(opening), location=r.home + " · " + r.name,
                   company=hearth.company, last="morning")


def _awakening(c, p, r, kin, hearth, arts, extra, brief):
    """Only attribute the newcomer's memories, the available papers and bodily evidence."""
    lines = {"Name": p["name"], "Age": p["age"], "Gender": p["gender"],
             "Appearance": p["appearance"], "People": kin.name, "Language": r.language,
             "Needs": ", ".join(kin.needs), "Spirit Root": "Untested",
             "Important Items": hearth.lines["Important Items"],
             "Evidence": "A household slip identifies this body. The local script is legible.",
             **{k: v for k, v in arts.items() if k in ("Realm", "Stamina", "Qi")}, **extra}
    if "birth" in p:
        lines["Evidence"] += " A copy of the family entry lists the branch and its rules."
    # The carried impression already has a witness and a source from before
    # the crossing. Pin it directly, without creating a second testimony.
    del lines["Carried memory"]
    c.lives.pin(PLAYER, "Carried memory", "before", index=0, evidence="known")
    c.tell(PLAYER, "clock", "Date on the household slip", DATE)
    _confirm(c, lines)
    if "founding" in p:
        _court(c, p, r, extra, brief)
        return
    elder = dict(hearth.company)["elder"]
    c.scenes.say("first-words", "elder", "morning",
                 f"{p['address']}? You dropped the mirror. Can you hear me?",
                 source=elder, to=(PLAYER,), witnesses=("housemate",))
    opening = [DATE, extra["Carried memory"], f"The room is unfamiliar. A slip inside your "
               f"collar gives a name, {p['name']}, and an age, {p['age']}. "
               "Someone bends down to pick up a splinter of dark glass."]
    c.scenes.pause(PLAYER, "\n\n".join(opening), location=r.home + " · " + r.name,
                   company=hearth.company, last="morning")


def _court(c, p, r, extra, brief):
    opening = [DATE]
    if "arrival" in p:
        opening.extend((extra["Carried memory"],
                        f"You open your eyes in a body you don't recognise. A household slip "
                        f"names {p['name']}, aged {p['age']}. You can read every stroke. "
                        "A splinter of mirror goes dark in your palm."))
    elif not brief:
        opening.append(f"You are {p['name']}, aged {p['age']}. Yesterday you found a court "
                       "where you could put up a sign of your own.")
    opening.extend((extra["Grounds"], f"Under a loose tile lies a fresh register headed "
                    f"‘{p['school']}’. The only entry reads ‘{p['name']}, founding master’. "
                    "The district grant covers the outer court and repairs to the east bay.",
                    "The east roof has fallen. Water drips through the open rafters, "
                    "one drop at a time, towards the wet ink."))
    c.scenes.pause(PLAYER, "\n\n".join(opening), location=r.beyond + " · " + r.name,
                   awaiting="What do you do?")
