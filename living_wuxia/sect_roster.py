"""A contest for wandering practitioners and a small school's succession.

An existing fighter shows their own technique. Their later work here qualifies
them for one office at a time, independently of their cultivation realm.
"""

from dataclasses import dataclass

from .admissions import Opening, Standard
from .background_careers import _occupied
from .martial import Art, MASTERY
from .routines import Routine
from .sovereign_lands import DAY

ACTIONS = {
    "enlist": (20, "Apply for a supported outer place on the published terms."),
    "resign": (5, "Return your outer sash and surrender its reading licence."),
    "exchange": (30, "Trade a practice bout with a wandering defender."),
    "scout": (10, "Witness a free practitioner's demonstration."),
    "recruit": (10, "Offer an outer place under the published terms."),
    "mentor": (30, "Coach one exercise for the next office."),
    "promote": (10, "Offer a qualified disciple the next office."),
    "handover": (15, "Resign as sect master if the nominated elder accepts the seal."),
}

# Prior service supplies a real martial qualification. No candidate acquires a
# new realm, mastery of a school inheritance or membership merely by arriving.
_ROAD = {
    "swift": ("Ferry escort", ("service", "jade", "ember"),
              "I kept the night ferry running. Give me a watch that others can rely on.",
              "Swift Returns", "Check a falling passenger.", "Catch the second sway."),
    "reed": ("Archive guard", ("lineage", "ember", "jade"),
             "I want a living elder as my sponsor before I'll trust a new school.",
             "Hollow Reed", "Turn an incoming staff aside.", "Let it follow the curve."),
    "kite": ("Rooftop runner", ("practice", "ember", "jade"),
             "I'll teach my route. Ask someone else to rule a house.",
             "Torn Kite", "Recover on a tilting tile.", "Drop below the next gust."),
    "cloud": ("Wandering defender", ("freedom", "practice"),
              "I trade forms with travellers, but my name stays off every roll.",
              "Passing Cloud", "Leave a threatened space.", "Cross the blind angle."),
}
_RANKS = ("outer disciple", "inner disciple", "core disciple", "elder")
_WORK = (
    "Stop the school form cleanly at a partner's signal.",
    "Repeat the stop on uneven boards.",
    "Find a safe retreat when the practice lane closes.",
    "Demonstrate the correction from a pupil's side.",
    "Diagnose a missed signal and repeat the exercise safely.",
    "Conduct the whole watch and account for every pupil.",
)
_LIMITS = (1, 3, 6)
_DUTIES = ("Attend the next supervised exercise.", "Keep the training court safe.",
           "Assist pupils on the watch.", "Sponsor pupils and witness examinations.")


def open_places(c, town, school, master):
    """Publish conditions once, at foundation. Keep later support revisable."""
    test = school + "/road-test"
    c.admissions.publish(test, school, Standard(
        "A road art under restraint", ("Show an established defence",),
        "The examiner must see the practitioner demonstrate their own form."), by=master)
    key = school + "/intake"
    c.admissions.open(key, school, Opening(
        _RANKS[0], 2, "A witnessed demonstration", "No claim on the pupil's family or art.",
        (_DUTIES[0],), "The open court", requires=(test,), powers=("attend",)), by=master)
    c.organisations.support(key, beds=0, commuters=2, meals=2, teaching=2,
                            evidence="Two local places at the common table.")


def _affiliation(c, town, who):
    for sign in ("jade", "ember", "banner"):
        school = town.prefix + "/" + sign
        if (school in c.institutions._history and c.institutions.active(school)
                and who in c.institutions.members(school)):
            return school
    return c.organisations.primary(who)


def _present(c, town, who, start):
    if not town:
        raise ValueError("choose a surveyed court")
    site = town.site("compound")
    c.harvest._present(who, site)
    c.scenes._listener(who, "hearing")
    if c.people.owner(who) != who or town.language not in c.people.person(who).languages:
        raise ValueError("the person must be here and understand the exchange")
    since = max(c.atlas.arrived(who), c.endurance.usable_since(who, "speech", "hearing"))
    if c.history.reading_at("sky", since) > start:
        raise ValueError("the whole meeting needs both participants")


def _court(c, school):
    from .sect_estate import arrears, territory
    if "court" not in territory(c, school) or arrears(c, school):
        raise ValueError("restore the court and settle arrears before appointing pupils")


def _eligible(c, town, school, who, master, *, art=None, body=None):
    _court(c, school)
    for power in ("examine", "appoint"):
        c.institutions.require(school, master, power)
    if _affiliation(c, town, who):
        raise ValueError("this practitioner already serves another school")
    if not c.admissions.vacancies(school + "/intake"):
        raise ValueError("no supported outer place remains")
    art = art or who + "/road"
    body = body or who
    c.endurance.require(body, "practice", art)
    if not c.martial.assess(body, art).possible or not c.martial.mastery(who, art):
        raise ValueError("the candidate cannot show this art")


def _assess(c, school, master, who, *, art=None):
    test, art = school + "/road-test", art or who + "/road"
    exercise = c.martial.teaching(art).art
    evidence = exercise.name + " · " + exercise.strength
    c.martial.demonstrate(who, art, evidence, witnesses=(master,))
    c.admissions.assess(test, who, by=master, credit=c.admissions.missing(test, who),
                        evidence=evidence, witnesses=(master,), reason=exercise.limitation)
    return evidence


def _offer(c, school, master, who, event, *, sponsor=None):
    invitation = c.admissions.invite(event, school + "/intake", who, by=master,
                                     sponsors=(sponsor,) if sponsor else ())
    motives = c.personality.profiles(who)[-1].temperament.priorities
    refusal = ""
    if motives[0] == "freedom":
        refusal = "I'll stay on the road."
    elif motives[0] == "lineage" and sponsor is None:
        refusal = "I need a living elder to stand beside me."
    elif c.social.standing(who, master).get("friendship") == "grudge":
        refusal = "I cannot follow someone I distrust."
    if sponsor:
        c.social.answer(invitation.proposal, sponsor, "accept")
    c.social.answer(invitation.proposal, who, "decline" if refusal else "accept")
    c.admissions.decide(event, "refuse" if refusal else "appoint", by=master,
                        reason=refusal or "Both the demonstration and the terms were accepted.")
    if not refusal:
        c.organisations.affiliate(who, school, evidence="Accepted the sash in the open court.")
    return refusal


def _sponsor(c, school, master, who):
    if c.personality.profiles(who)[-1].temperament.priorities[0] != "lineage":
        return None
    for elder in sorted(c.institutions.members(school, "elder")):
        if (elder in c.background.protected() or elder == master
                or c.people._owners.get(elder) != elder
                or c.people.experience(elder).state != "active"
                or c.atlas.position(elder) != c.atlas.position(who)
                or _occupied(c, elder, c.atlas.position(who), 0)):
            continue
        town = c.urban.at(c.atlas.position(who))
        try:
            _present(c, town, elder, c.reading("sky"))
            motives = c.personality.profiles(elder)[-1].temperament.priorities
        except (KeyError, ValueError):
            continue
        if (c.social.standing(elder, who).get("friendship") != "grudge"
                and "privacy" not in motives and "freedom" not in motives):
            return elder
    return None


@dataclass(frozen=True, slots=True)
class TakeSash:
    """Competing published terms, chosen by the candidate at a dated intake."""

    school: str
    guest: str

    def validate(self, c, body, place):
        town = c.urban.at(place)
        if (not town or place != town.site("compound")
                or body not in {town.prefix + "/" + k for k in _ROAD}
                or self.school not in (town.prefix + "/jade", town.prefix + "/ember")
                or self.guest != self.school + "-master"):
            raise ValueError("use the rival's local examiner and a named practitioner")
        c.admissions.opening(self.school + "/intake")

    def reserved(self, c, protected):
        return self.guest in protected

    def claims(self, c, body, place):
        yield "person/" + self.guest
        yield "intake/" + self.school
        if elder := _sponsor(c, self.school, self.guest, body):
            yield "person/" + elder

    def blocked(self, c, body, place, protected):
        town = c.urban.at(place)
        if body in protected or self.reserved(c, protected):
            return "Only the participants may accept this place."
        try:
            self.validate(c, body, place)
            for who in (body, self.guest):
                _present(c, town, who, c.reading("sky"))
                if _occupied(c, who, place, 0):
                    return "An appointment takes precedence."
            _eligible(c, town, self.school, body, self.guest)
            first = c.personality.profiles(body)[-1].temperament.priorities[0]
            if (first == "freedom" or first == "lineage" and not _sponsor(
                    c, self.school, self.guest, body)):
                return "The applicant is unwilling to accept these terms."
            if c.social.standing(body, self.guest).get("friendship") == "grudge":
                return "The applicant distrusts the examiner."
        except (KeyError, ValueError):
            return "No suitable place or examiner."
        return ""

    def apply(self, c, body, place, key, reason):
        if issue := self.blocked(c, body, place, c.background.protected()):
            raise ValueError(issue)
        elder = _sponsor(c, self.school, self.guest, body)
        _assess(c, self.school, self.guest, body)
        _offer(c, self.school, self.guest, body, key, sponsor=elder)
        return f"{c.people.person(body).name} joined {c.institutions.get(self.school).name}."


BACKGROUND = (TakeSash,)


def setup(c, town):
    from .personality import Goal
    from .urban_streets import resident
    at = c.reading("sky") // DAY * DAY + 11 * 60 + 7
    if at <= c.reading("sky"):
        at += DAY
    series = town.hub + "/residents"
    for index, (role, row) in enumerate(_ROAD.items()):
        job, motives, _, name, purpose, movement = row
        who = resident(c, town, role, "compound", job, skill=name, teaching=True, motives=motives)
        if c.practitioners._current(series):
            c.practitioners.track(series, who, martial=True, source="Named road practitioner.")
        art = Art(name, purpose, "Yield under pressure.", movement, "Change on the second beat.",
                  movement, "A crowded lane can cut off the retreat.")
        c.martial.teach(who + "/road", art, origin="Practised for years on the river road.")
        c.martial.demonstrate(who, who + "/road", purpose, level="Skilled")
        if "freedom" in motives:
            continue
        goals = tuple(Goal("Seek a place with " + sign, sign, (
            TakeSash(town.prefix + "/" + sign, town.prefix + "/" + sign + "-master"),))
                      for sign in ("jade", "ember"))
        c.personality.pursue(who + "/choice", who, town.site("compound"), goals,
                             first=at + DAY + 11 * index, reason="Consider the two public openings.")


def _rank(c, school, who):
    roles = {r.role for r in c.institutions.roles(school, who)}
    return next((i for i, rank in enumerate(_RANKS) if rank in roles), None)


def _tutor(c, school, owner):
    level = c.martial.mastery(owner, school + "/form")
    return level is not None and MASTERY.index(level) >= MASTERY.index("Familiar")


def _course(school, who):
    return school + "/watch/" + who.rsplit("/", 1)[-1]


def guide(c, town, body):
    school, owner = town.prefix + "/banner", c.people.owner(body)
    cloud = town.prefix + "/cloud"
    for side in ("jade", "ember"):
        rival = town.prefix + "/" + side
        if owner in c.institutions.members(rival, _RANKS[0]):
            yield f"resign --option {side}  ·  Return your sash and its reading licence, 5 min"
        elif (school not in c.sects.schools(town.hub) and c.institutions.active(rival)
              and not _affiliation(c, town, owner)):
            post = c.admissions.opening(rival + "/intake")
            places = c.admissions.vacancies(rival + "/intake")
            yield (f"enlist --option {side}  ·  {c.institutions.get(rival).name}, {places} open "
                   f"outer places. Show Passing Cloud. {post.terms} {post.duties[0]} "
                   "Reading rights for the term of service, 20 min.")
    if (c.atlas._positions.get(cloud) == town.site("compound")
            and c.people._owners.get(cloud) == cloud and c.people.experience(cloud).state == "active"
            and not _affiliation(c, town, cloud)
            and not c.martial.mastery(owner, cloud + "/road")):
        yield f"exchange --option cloud  ·  Learn Passing Cloud with {c.people.person(cloud).name}, 30 min"
    if (school not in c.institutions._history
            or not c.institutions.has(school, owner, "appoint")
            or owner not in c.institutions.members(school, "sect master")):
        return
    site = town.site("compound")
    for role in _ROAD:
        who = town.prefix + "/" + role
        if (c.atlas._positions.get(who) != site or c.people._owners.get(who) != who
                or c.people.experience(who).state != "active"):
            continue
        name = c.people.person(who).name
        school_of = _affiliation(c, town, who)
        if school_of is None:
            tried = c.admissions.qualified(school + "/road-test", who)
            verb = "recruit" if tried else "scout"
            jobs = c.people.person(who).occupations
            yield f"{verb} --option {role}  ·  {name}, {jobs[0] if jobs else 'traveller'}"
        elif school_of == school and (rank := _rank(c, school, who)) is not None:
            if rank == 3:
                yield f"handover --option {role}  ·  Offer your seat to elder {name} and resign if accepted"
                continue
            key = _course(school, who)
            if key not in c.training.courses(who):
                continue
            done = len(c.training.get(key).completed)
            verb = "mentor" if done < _LIMITS[rank] else "promote"
            yield f"{verb} --option {role}  ·  {name}, {_RANKS[rank]} · {done}/{_LIMITS[rank]} exercises"
            if not _tutor(c, school, owner):
                yield "Use rehearse until your school form is Familiar before mentoring."
            if rank and verb == "promote":
                yield "Senior examinations require an operating practice yard."


def check(c, town, body, action, option):
    from .sect_play import available
    from .sect_estate import facilities
    if action in ("enlist", "resign"):
        _application(c, town, body, action, option)
        return
    if option not in _ROAD:
        raise ValueError("choose swift, reed, kite or cloud with --option")
    owner, school = c.people.owner(body), town.prefix + "/banner"
    who, site = town.prefix + "/" + option, town.site("compound")
    if c.atlas._positions.get(who) != site:
        raise ValueError("meet a practitioner here in the open court")
    span = c.intervals.current()
    start = span.start if span and span.body == body else c.reading("sky")
    end = start + ACTIONS[action][0]
    available(c, town, body, who, ACTIONS[action][0])
    if action == "exchange":
        if option != "cloud" or _affiliation(c, town, who):
            raise ValueError("choose the free defender with --option cloud")
        key = who + "/road"
        art = c.martial.teaching(key).art
        if (who not in c.people.specialists(art.name, among=(who,), teaching=True, available=True)
                or "practice" not in c.personality.profiles(who)[-1].temperament.priorities
                or c.social.standing(who, owner).get("friendship") == "grudge"):
            raise ValueError("the defender is unwilling or unavailable")
        if c.martial.mastery(owner, key):
            raise ValueError("the introductory exchange is complete")
        for partner in (who, body):
            c.endurance.require(partner, "practice", key)
            if not c.martial.assess(partner, key).possible:
                raise ValueError("both partners must be able to perform the movement")
        return
    if (school not in c.institutions._history or not c.institutions.active(school)
            or c.institutions.members(school, "sect master") != {owner}):
        raise ValueError("the current master of your own house must be here")
    _court(c, school)
    if any(start <= a.at <= end for a in c.background.agenda(owner=school + "/bursar")):
        raise ValueError("let the bursar finish the dawn review before opening the court")
    c.institutions.require(school, owner, "appoint")
    if action in ("scout", "recruit"):
        _eligible(c, town, school, who, owner)
        if action == "recruit":
            if not c.admissions.qualified(school + "/road-test", who):
                raise ValueError("scout this practitioner before offering a place")
            if _course(school, who) in c.training.courses(who):
                raise ValueError("resolve the earlier apprenticeship first")
        return
    rank = _rank(c, school, who)
    if rank is None:
        raise ValueError("choose one of this house's pupils or elders")
    previous = next(r for r in c.institutions.roles(school, who) if r.role == _RANKS[rank])
    if previous.agreement and not c.social.agreed(previous.agreement):
        raise ValueError("the practitioner has withdrawn from the earlier arrangement")
    key = _course(school, who)
    if key not in c.training.courses(who):
        raise ValueError("no training record under this charter")
    course = c.training.get(key)
    if course.person != who or course.blockers:
        raise ValueError("resolve the pupil's obstacles before continuing")
    if action == "handover":
        if rank != 3 or not set(_WORK) <= set(course.completed):
            raise ValueError("offer the seal to a qualified elder")
        target = "sect master"
    else:
        if rank >= 3:
            raise ValueError("an elder has completed the exercises")
        if action == "mentor":
            c.institutions.require(school, owner, "teach")
            if not _tutor(c, school, owner):
                raise ValueError("rehearse the school form to Familiar before mentoring")
            if len(course.completed) >= _LIMITS[rank] or not course.remaining:
                raise ValueError("consider promotion before the next exercise")
            for person in (who, body):
                c.endurance.require(person, "practice", school + "/form")
            if c.reading("sky") == end and c.training.available(key) < end - start:
                raise ValueError("the pupil needs the whole exercise")
            return
        if not set(_WORK[:_LIMITS[rank]]) <= set(course.completed):
            raise ValueError("mentor the pupil through the required exercises first")
        if rank and "yard" not in facilities(c, school):
            raise ValueError("raise a practice yard for senior examinations")
        target = _RANKS[rank + 1]
    if (c.admissions.managed(school, target)
            or target == "inner disciple" and c.organisations.occupied(school, target) >= 2
            or target in {r.role for r in c.institutions.roles(school, who)}
            or target == "core disciple" and c.organisations.occupied(school, target)):
        raise ValueError("no open seat for this appointment")


def _advance(c, school, master, who, event, handover):
    rank = _rank(c, school, who)
    old = _RANKS[rank]
    name = c.people.person(who).name
    if handover:
        office, = (r for r in c.institutions.roles(school, master) if r.role == "sect master")
        title, powers, duties = office.role, office.powers, office.duties
        terms = "Take the master's seal and release the current holder. Family property stays separate."
    else:
        title = _RANKS[rank + 1]
        duties = (_DUTIES[rank + 1],)
        powers = ("teach", "examine") if title == "elder" else ()
        terms = f"Leave the post of {old} for {title}."
    c.social.propose(event, master, (master, who), "\n".join((terms, *duties, *powers)))
    c.social.answer(event, master, "accept")
    motive = c.personality.profiles(who)[-1].temperament.priorities[0]
    unwilling = (motive == "freedom" or handover and motive != "service"
                 or c.social.standing(who, master).get("friendship") == "grudge")
    c.social.answer(event, who, "decline" if unwilling else "accept")
    if not c.social.agreed(event):
        return f"{name} declines. “Leave me at my present post.”"
    c.institutions.grant(school, who, title, by=master, reason=terms, powers=powers,
                         duties=duties, agreement=event)
    c.institutions.leave(school, who, old, by=who, reason=terms)
    if handover:
        c.institutions.leave(school, master, "sect master", by=master, reason=terms)
        return f"You pass the seal to {name} and give up the master's powers."
    return f"{name} accepts the post of {title}. {duties[0]}"


def finish(c, town, body, action, option, event, *, start):
    check(c, town, body, action, option)
    if action in ("enlist", "resign"):
        return _apply(c, town, body, action, option, event, start)
    owner, school = c.people.owner(body), town.prefix + "/banner"
    who, site = town.prefix + "/" + option, town.site("compound")
    name, course = c.people.person(who).name, _course(school, who)
    duration, task = ACTIONS[action]
    if c.reading("sky") != start + duration:
        raise ValueError("complete the meeting first")
    c.calendar.add(event + "/candidate", Routine("sky", task, start, duration,
                                                place=site, participants=(who,)))
    if action == "exchange":
        key = who + "/road"
        art = c.martial.teaching(key).art
        first = not any(who in item.witnesses for item in c.martial.evidence(owner, key))
        line = ("The first change leaves you inside the defender's reach. Try the exchange again."
                if first else "You slip clear at the second beat. Passing Cloud · Novice.")
        c.martial.demonstrate(owner, key, line, level=None if first else "Novice", witnesses=(who,))
        return f"{name} shows {art.name}. {line} {art.limitation}"
    if action == "scout":
        evidence = _assess(c, school, owner, who)
        return f"{name} shows {evidence} “{_ROAD[option][2]}”"
    if action == "recruit":
        elder = _sponsor(c, school, owner, who)
        refusal = _offer(c, school, owner, who, event, sponsor=elder)
        if refusal:
            return f"{name} declines. “{refusal}”"
        c.training.begin(course, who, "Supervise the watch", steps=_WORK)
        return f"{name} takes the outer sash. Mentor the first exercise before promotion."
    if action == "mentor":
        step = c.training.get(course).remaining[0]
        c.training.record(course, step, spent=duration, conditions="A supervised turn on watch.",
                          guidance=c.people.person(owner).name, retained=(step,), completed=(step,))
        return f"{name} completes a supervised exercise. {step}"
    return _advance(c, school, owner, who, event, action == "handover")


def _application(c, town, body, action, option):
    """An applicant shows the travelling art to the current keeper of the seal."""
    from .sect_play import available
    from .sect_charters import PART
    if option not in ("jade", "ember"):
        raise ValueError("choose jade or ember with --option")
    school, owner = town.prefix + "/" + option, c.people.owner(body)
    if action == "resign":
        # Returning a sash is unilateral, including after dissolution.
        if owner not in c.institutions.members(school, _RANKS[0]):
            raise ValueError("you hold no such outer place")
        return
    if town.prefix + "/banner" in c.sects.schools(town.hub):
        raise ValueError("apply as a traveller before founding a charter here")
    masters = c.institutions.members(school, "sect master")
    if not c.institutions.active(school) or len(masters) != 1:
        raise ValueError("this school has no active examining master")
    master, = masters
    art = town.prefix + "/cloud/road"
    if not c.martial.mastery(owner, art):
        raise ValueError("exchange with cloud to learn the travelling defence first")
    available(c, town, body, master, ACTIONS[action][0])
    _eligible(c, town, school, owner, master, art=art, body=body)
    span = c.intervals.current()
    start = span.start if span and span.body == body else c.reading("sky")
    if any(start <= a.at <= start + ACTIONS[action][0]
           for a in c.background.agenda(owner=school + "/bursar")):
        raise ValueError("let the bursar finish the dawn review")
    if (c.legacies.loss(school + "/manual", PART)
            or c.legacies.remaining(school + "/manual") == 0
            or c.legacies.place(school + "/manual") != town.site("compound")):
        raise ValueError("the promised reading is missing")
    return master


def _apply(c, town, body, action, option, event, start):
    from .sect_charters import PART
    school, owner = town.prefix + "/" + option, c.people.owner(body)
    manual = school + "/manual"
    duration, task = ACTIONS[action]
    if c.reading("sky") != start + duration:
        raise ValueError("finish the meeting first")
    if action == "resign":
        role, = (r for r in c.institutions.roles(school, owner) if r.role == _RANKS[0])
        c.institutions.leave(school, owner, role.role, by=owner, reason=task)
        access = c.legacies.decisions(manual, owner, PART)
        if role.agreement and access and access[-1].reason == role.agreement:
            c.legacies.access(manual, owner, PART, granted=False, reason=task, by=owner)
        return "You return the outer sash. What you learned stays with you."
    master = _application(c, town, body, action, option)
    c.calendar.add(event + "/examiner", Routine("sky", task, start, duration,
                                               place=town.site("compound"), participants=(master,)))
    _assess(c, school, master, owner, art=town.prefix + "/cloud/road")
    invitation = c.admissions.invite(event, school + "/intake", owner, by=master)
    c.social.answer(invitation.proposal, owner, "accept")
    if c.social.standing(master, owner).get("friendship") == "grudge":
        c.admissions.decide(event, "refuse", by=master, reason="I will not sponsor this pupil.")
        return "The master credits your demonstration but declines to seat you."
    c.admissions.decide(event, "appoint", by=master, reason="A witnessed defence and a free seat.")
    c.organisations.affiliate(owner, school, evidence="Took the outer sash at the common gate.")
    if not c.legacies.admitted(manual, owner, PART):
        c.legacies.access(manual, owner, PART, granted=True, reason=invitation.proposal, by=master)
    return (f"You take the outer sash at {c.institutions.get(school).name}. "
            f"Use rehearse --option {option} for the school exercise.")
