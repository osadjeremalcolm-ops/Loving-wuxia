"""Teaching rights, the household seal and an exercise a successor can actually repeat."""

from . import sect_council, sect_estate
from .institutions import STANDINGS
from .legacies import Legacy
from .martial import Art, MASTERY
from .organisations import MemberGroup
from .routines import Routine
from .sect_charters import PART

ACTIONS = {
    "roll": (0, "Read a posted ward assessment and the roll of officers."),
    "retain": (30, "Take on four watch hands and four yard novices for eight copper in supplies."),
    "rehearse": (15, "Work through the exercise on the first rubbing."),
    "transmit": (30, "Open the rubbing to a senior pupil and witness their exercise."),
    "bequeath": (15, "Offer the ancestral seal and custody of the archive to a trained elder."),
    "variation": (30, "Test the new commentary alone or with a named senior pupil."),
    "research": (60, "Adapt a road defence to the school exercise and preserve a new commentary."),
}
_PUPILS = ("swift", "reed", "kite")
_SENIOR = ("inner disciple", "core disciple", "elder", "sect master")
_VARIANT = Art("Cloud Through the Eye", "Escape the line of a taut rope.",
               "Turn its tension into a lateral step.", "Cross behind the pulling line.",
               "Pass a mooring ring behind an upright while stepping out of reach.",
               "The loop slips free even when the pull reverses.",
               "A slack line cannot supply the turn.")


def _school(c, town, option):
    key = town.prefix + "/" + (option or "banner")
    if key not in c.sects.schools(town.hub):
        raise ValueError("choose jade, ember or an established banner")
    return key


def _readable(c, s, who):
    if not c.institutions.active(s):
        return False
    if s.endswith("/jade") and sect_council.opened(c, s):
        return True
    return (who in c.institutions.members(s) and
            c.legacies.admitted(s + "/manual", who, PART))


def _ready(c, s):
    source = s + "/manual"
    if (not c.institutions.active(s) or sect_estate.arrears(c, s)
            or "court" not in sect_estate.territory(c, s)
            or c.legacies.loss(source, PART) or c.legacies.remaining(source) == 0
            or c.legacies.place(source) != c.institutions.get(s).seat):
        raise ValueError("the school needs a working court and a surviving manual")


def _exercise(c, body, art):
    owner = c.scenes._listener(body, "sight")
    c.endurance.require(body, "practice", "sight", art)
    if (not c.martial.assess(body, art).possible
            or c.martial.mastery(owner, art) not in (None, "Novice")):
        raise ValueError("the introductory exercise is unavailable or already familiar")


def _can_teach(c, s, owner):
    level = c.martial.mastery(owner, s + "/form")
    return (level is not None and MASTERY.index(level) >= 1
            and c.institutions.has(s, owner, "teach") and _readable(c, s, owner))


def _heir(c, s, owner):
    return (c.institutions.get(s).form == "clan"
            and c.households.holder(s, "ancestral seal") == owner)


def _student(c, town, option, s):
    pupil = town.prefix + "/" + option
    if option not in _PUPILS:
        raise ValueError("choose swift, reed or kite")
    for post in c.institutions.roles(s, pupil):
        if post.role in _SENIOR and (not post.agreement or c.social.agreed(post.agreement)):
            return pupil, post.role
    raise ValueError("name a consenting inner pupil, core pupil, elder or successor")


def _can_research(c, town, s, owner):
    return ("vault" in sect_estate.facilities(c, s)
            and _can_teach(c, s, owner)
            and c.martial.mastery(owner, town.prefix + "/cloud/road")
            and s + "/commentary" not in c.legacies._sources)


def check(c, town, body, action, option):
    from .sect_play import available
    s = _school(c, town, option if action in ("rehearse", "roll") else "banner")
    if action == "roll":
        return
    _ready(c, s)
    span = c.intervals.current()
    start = span.start if span and span.body == body else c.reading("sky")
    if any(start <= a.at <= start + ACTIONS[action][0]
           for a in c.background.agenda(owner=s + "/bursar")):
        raise ValueError("let the bursar finish the review before beginning")
    owner = c.people.owner(body)
    art = s + "/form"
    if action == "rehearse":
        if not _readable(c, s, owner):
            raise ValueError("the first rubbing is reserved for licensed members")
        _exercise(c, body, art)
        return
    if action == "variation":
        if (not _can_teach(c, s, owner) or "vault" not in sect_estate.facilities(c, s)
                or s + "/commentary" not in c.legacies._sources
                or not c.legacies.admitted(s + "/commentary", owner, PART)
                or c.legacies.loss(s + "/commentary", PART)
                or c.legacies.remaining(s + "/commentary") == 0
                or c.legacies.place(s + "/commentary") != town.site("compound")):
            raise ValueError("deposit and study a surviving commentary at a working vault")
        if option:
            pupil, _ = _student(c, town, option, s)
            available(c, town, body, pupil, ACTIONS[action][0])
            if (c.martial.mastery(owner, s + "/branch") != "Familiar"
                    or c.martial.mastery(pupil, art) != "Familiar"):
                raise ValueError("first master the two introductory exercises and teach the base form")
            c.endurance.require(body, "practice", s + "/branch")
            _exercise(c, pupil, s + "/branch")
        else:
            _exercise(c, body, s + "/branch")
        return
    if action in ("research", "retain"):
        if option:
            raise ValueError("no further option is needed")
        c.institutions.require(s, owner, "spend")
        if action == "research":
            if (not _can_research(c, town, s, owner) or s + "/branch" in c.martial._arts
                    or c.markets.spendable(s) < 3):
                raise ValueError("need a dry vault, a familiar school form, Passing Cloud and three copper")
            c.endurance.require(body, "practice", art, town.prefix + "/cloud/road")
            return
        if (c.markets.spendable(s) < 8 or "yard" not in sect_estate.facilities(c, s)
                or not c.sects.review(s).pupils or c.organisations.history(s)[-1].groups):
            raise ValueError("retain the first cohort once, with a pupil, a yard and eight copper")
        return
    pupil, post = _student(c, town, option, s)
    available(c, town, body, pupil, ACTIONS[action][0])
    if action == "transmit":
        if not _can_teach(c, s, owner):
            raise ValueError("the teaching seal and a familiar form are required")
        c.endurance.require(body, "practice", art)
        _exercise(c, pupil, art)
    elif (not _heir(c, s, owner) or post not in ("elder", "sect master")
          or not _can_teach(c, s, pupil) or c.households.unpaid(s)):
        raise ValueError("a clan needs a trained elder, the current seal holder and clear accounts")


def _lesson(c, school, reader, by, witnesses=(), *, branch=False):
    source = school + ("/commentary" if branch else "/manual")
    key = school + ("/branch" if branch else "/form")
    art = c.martial.teaching(key).art
    owner = c.people.owner(reader)
    if not c.legacies.admitted(source, owner, PART):
        c.legacies.access(source, owner, PART, granted=True, by=by, reason="Open court licence.")
    stage = "Familiar" if c.martial.mastery(owner, key) else "Novice"
    lesson = art.drill if stage == "Novice" else art.strength
    c.legacies.study(source, reader, PART, sense="sight", observation=art.movement, meaning=lesson)
    c.martial.demonstrate(owner, key, lesson, level=stage, witnesses=witnesses)
    return f"{art.name} · {stage}. {lesson}"


def _post(c, s, owner):
    r = c.sects.review(s)
    lines = [f"{r.name} · {r.standing}"]
    if not c.institutions.active(s):
        return "\n".join(lines)
    if r.standing in STANDINGS:
        history = c.institutions.standings(s)
        if not history or (history[-1].field, history[-1].standing, history[-1].evidence) != (
                "Ward review", r.standing, r.evidence()):
            c.institutions.assess(s, r.standing, evaluator="Registrar of the teaching gate",
                                  field="Ward review", evidence=r.evidence())
    lines.append(f"{r.members} members · {r.pupils} pupils · {r.watch} on the watch")
    for role in ("sect master", "grand elder", "elder", "core disciple", "inner disciple",
                 "outer disciple"):
        names = [c.people.person(p).name for p in sorted(c.institutions.members(s, role))]
        if names:
            lines.append(role.title() + " · " + ", ".join(names))
    lines.append("Leases · " + (", ".join(r.territory) or "none"))
    lines.append("Working facilities · " + (", ".join(r.facilities) or "none"))
    if r.allies:
        lines.append("Lookouts · " + ", ".join(c.institutions.get(k).name for k in r.allies))
    if c.institutions.has(s, owner, "spend"):
        lines.append(f"Available treasury · {r.treasury} copper · rent due {sect_estate.arrears(c, s)}")
    if c.institutions.get(s).form == "clan":
        holder = c.households.holder(s, "ancestral seal")
        lines.append("Ancestral seal · " + (c.people.person(holder).name if holder else "vacant"))
    return "\n".join(lines)


def finish(c, town, body, action, option, event, *, start):
    s = _school(c, town, option if action in ("rehearse", "roll") else "banner")
    owner = c.people.owner(body)
    if action == "roll":
        return _post(c, s, owner)
    if action == "rehearse":
        return _lesson(c, s, body, None)
    if action == "variation" and not option:
        return _lesson(c, s, body, owner, branch=True)
    if action == "retain":
        c.markets.pay(s, s + "/outfitters", 8, "Shoes, meals and watch coats for the first cohort.")
        groups = tuple(MemberGroup(job, 0, 4, town.site("compound")) for job in ("watch", "novices"))
        c.organisations.change(s, add=groups, evidence="Eight local volunteers signed the yard roll.")
        return "Four novices and four watch hands sign the yard roll. The teaching places stay separate."
    if action == "research":
        c.markets.pay(s, s + "/stationers", 3, "Paper, lamp oil and cord for a new commentary.")
        c.martial.teach(s + "/branch", _VARIANT, origin="Passing Cloud applied to a mooring line.",
                        parent=s + "/form")
        c.legacies.preserve(s + "/commentary", Legacy(
            _VARIANT.name, c.people.person(owner).name, _VARIANT.purpose, "Preserve a field experiment.",
            "Readers of the mooring form", "Vault register", "Dry cedar case.", (PART,)),
            place=town.site("compound"))
        c.legacies.access(s + "/commentary", owner, PART, granted=True, by=owner,
                          reason="The author deposited this exercise.")
        return f"You record {_VARIANT.name} as a variation. {_VARIANT.drill} {_VARIANT.limitation}"
    pupil, post = _student(c, town, option, s)
    duration, task = ACTIONS[action]
    c.calendar.add(event + "/reader", Routine("sky", task, start, duration,
                                             place=town.site("compound"), participants=(pupil,)))
    terms = ("Read and practise the school form together." if action != "bequeath"
             else "Accept the ancestral seal and archive. The teaching office stays separate.")
    c.social.propose(event, owner, (owner, pupil), terms)
    c.social.answer(event, owner, "accept")
    priorities = c.personality.profiles(pupil)[-1].temperament.priorities
    refuse = (priorities[0] == "freedom" or action == "bequeath" and priorities[0] == "practice"
              or c.social.standing(pupil, owner).get("friendship") == "grudge")
    c.social.answer(event, pupil, "decline" if refuse else "accept")
    name = c.people.person(pupil).name
    if not c.social.agreed(event):
        return f"{name} declines the offer. The register stays as it was."
    if action in ("transmit", "variation"):
        return name + " · " + _lesson(c, s, pupil, owner, (owner,), branch=action == "variation")
    c.households.recognise(s, pupil, owner, "clan successor", evidence=event)
    c.households.divide(s, {"ancestral seal": pupil, "legacy/" + s + "/manual": pupil},
                        evidence=event)
    return f"{name} takes custody of the archive. The master’s seat is unchanged."


def guide(c, town, body):
    owner = c.people.owner(body)
    for s in c.sects.schools(town.hub):
        sign = s.rsplit("/", 1)[-1]
        yield f"roll --option {sign}  ·  {c.institutions.get(s).name}"
        if not c.institutions.active(s):
            continue
        if _readable(c, s, owner) and c.martial.mastery(owner, s + "/form") in (None, "Novice"):
            option = "" if sign == "banner" else " --option " + sign
            yield f"rehearse{option}  ·  Study {c.institutions.get(s).teaching}, 15 min"
        if sign != "banner":
            continue
        if c.institutions.has(s, owner, "spend"):
            if not c.organisations.history(s)[-1].groups:
                yield "retain  ·  Eight local volunteers need a pupil, a yard and 8 copper"
            if _can_research(c, town, s, owner):
                yield "research  ·  Preserve a variation for 3 copper, 60 min"
        branch = s + "/branch"
        if branch in c.martial._arts and _can_teach(c, s, owner):
            if c.martial.mastery(owner, branch) in (None, "Novice"):
                yield "variation  ·  Try Cloud Through the Eye, 30 min"
        for role in _PUPILS:
            pupil = town.prefix + "/" + role
            if not any(r.role in _SENIOR for r in c.institutions.roles(s, pupil)):
                continue
            if _can_teach(c, s, owner) and c.martial.mastery(pupil, s + "/form") in (None, "Novice"):
                yield f"transmit --option {role}  ·  Share one supervised reading, 30 min"
            if (branch in c.martial._arts and _can_teach(c, s, owner)
                    and c.martial.mastery(owner, branch) == "Familiar"
                    and c.martial.mastery(pupil, s + "/form") == "Familiar"
                    and c.martial.mastery(pupil, branch) in (None, "Novice")):
                yield f"variation --option {role}  ·  Teach Cloud Through the Eye, 30 min"
            if _heir(c, s, owner) and _can_teach(c, s, pupil):
                yield f"bequeath --option {role}  ·  Offer the ancestral seal and the archive"
