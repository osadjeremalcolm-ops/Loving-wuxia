"""Regional teaching charters, divided inheritances and in-person admissions.

The public counter relays existing standards. Only an examiner hearing actual
evidence can credit work. A place and its reading licence follow appointment.
"""

from dataclasses import dataclass
from random import Random

from .admissions import Opening, Standard
from .identity import Community, Person, Practice
from .institutions import Institution
from .legacies import Legacy
from .organisation_scale import sect_scale
from .organisations import MemberGroup
from .origin_peoples import KIN, body
from .personality import Temperament


@dataclass(frozen=True, slots=True)
class _Lineage:
    emblem: str
    art: str
    outer: tuple[str, str]
    relic: str
    archive: tuple[str, str]
    inner: tuple[str, str]
    custom: str
    primer: str
    folio: str
    commentary: str


_LINEAGES = (
    _Lineage("Rain Thread", "Needle Rain",
             ("thread the hanging rings", "leave the dew on each rim"),
             "a silk map of the first flood",
             ("trace the original shoreline", "mark the later repairs on a copy"),
             ("part a curtain of rain", "let both streams meet without a splash"),
             "When the rivers rise, the eldest carries the youngest pupil's map.",
             "A green thread runs below three hanging rings. The margin reads, "
             "‘Guide the shadow through each eye. The thread itself will drink the dew.’",
             "Two shores cross on a silk map. The scribe drew the old bank in indigo, then "
             "sewed the new one in gold. Both ferries bear the same name.",
             "Two brush strokes fall to a single dot. A pupil has written beside the shorter "
             "stroke, ‘I let the far stream go one breath early. The basin stayed quiet.’"),
    _Lineage("Cinnabar", "Ashen Wing",
             ("lift a paper bird on a draught", "land it with the wick still alight"),
             "a rubbing of the smoke vents",
             ("match the missing vent to its sill", "distinguish soot from original ink"),
             ("turn a hot current back on itself", "keep the flight feathers cool"),
             "Every kiln leaves its last hour of warmth for travellers.",
             "A paper bird is drawn three times. Each time the wing nearest the candle folds "
             "inward, and a dotted line from the sill climbs under its other wing.",
             "A black square on the rubbing has a pale crescent inside it. ‘Look for soot "
             "in the hinge. A blocked vent and a painted door cast the same shadow.’",
             "The red arrows turn before they reach the feather tips. A faded line reads, "
             "‘Give the heat a way back to the brazier before you ask the bird to rise.’"),
    _Lineage("Night Reed", "Hearing the Hollow",
             ("locate the cracked pipe by ear", "echo its two separate notes"),
             "a score cut into cedar shutters",
             ("distinguish a rest from a lost bar", "copy the hinge marks in order"),
             ("pass a tone through a sealed wall", "still the echo on the far side"),
             "A measure of silence keeps the place of each lost voice.",
             "The drawing of a split reed carries two notes. ‘Cover the crack to hear the "
             "old voice. Open it again and listen for the one that joined it.’",
             "Two cedar shutters bear the same score. A pair of hinge holes interrupts the "
             "left copy. On the right a small crescent marks an intentional silence.",
             "An ink line passes through a wall and returns in dots. ‘Begin the answering "
             "note when the last dot touches the floor. Press an ear to the stone.’"),
    _Lineage("Pale Antler", "Snow Bridge",
             ("cross loose salt", "keep a second trail legible"),
             "a set of ivory passes",
             ("match each tally to its counterseal", "flag the altered date"),
             ("raise a path of frost over water", "release it from the far bank"),
             "For each toll paid, one stranger may cross in winter.",
             "A salt field carries two trails. The wider trail bends round a single grain "
             "of red salt. Beside it the teacher asks, ‘Whose tracks did you spare?’",
             "The two halves of a winter pass fit at the antler tip. A scraped patch lies "
             "where the old year touched the seal. One notch survives beneath the new ink.",
             "A painted frost bridge thaws from the near bank outward. The last figure "
             "reaches dry ground before the first ripple catches its reflection."),
)


def _residents(c, realm, rng, surname, art, senior_rank):
    p, family, citizens = realm.prefix, realm.prefix + "/house", realm.prefix + "/citizens"
    teachers = rng.sample(("Yan", "Meng", "Han", "Nie", "Xue", "Jiang"), 2)
    names = rng.sample(("Ming", "Shuang", "Jin", "Qiu", "Lan", "Lei", "You", "Rong"), 4)
    kin = KIN[realm.form]
    for given, (key, clan, place, work, rank, motives) in zip(names, (
        ("/preceptor", teachers[0], realm.city, art, rng.randint(4, 6), ("pupils", "reputation")),
        ("/master", teachers[1], realm.metropolis or realm.seat, art, senior_rank,
         ("lineage", "independence")),
        ("/custodian", surname, realm.seat, "Conservation", rng.randint(1, 3), ("memory", "access")),
        ("/heir", surname, realm.seat, "Estate accounts", 0, ("solvency", "recognition")),
    )):
        who = p + key
        households = (family,) if clan == surname else ()
        resident = Person(clan + " " + given, homes=(place,), languages=(realm.language,),
                          citizenship=(realm.name,), communities=(citizens, *households),
                          households=households, occupations=(work,), familiar_skills=(work,))
        form = body({"people": realm.form, "appearance": rng.choice(kin.appearances)})
        c.people.add_person(who, resident, form, place=place, reason="Teaching and household rolls.")
        age = rng.randint(kin.teacher, kin.elder) if rank else rng.randint(kin.adult, kin.teacher)
        c.longevity.register(who, age, reason="Declared at the renewal of the charter.")
        c.souls.trace(who, who, basis="One resident on the roll.")
        c.personality.set(who, Temperament(motives), reason="Interests in the archive.")
        c.people.set_practice(who, work, Practice(True, teaching=bool(rank), available=True),
                              reason="Public work under the teaching charter.")
        c.progression.establish(who, rank, functions=(work,) if rank else (),
                                basis="Prior demonstrations." if rank else "Conventional training.")
    c.relationships.follow(p + "/preceptor", p + "/master", p + "/custodian", p + "/heir")


def _inheritance(c, realm, rng, surname, line, standing):
    name = "House " + surname
    p = realm.prefix
    house, keeper, heir = p + "/house", p + "/custodian", p + "/heir"
    c.people.add_community(house, Community(
        name, places=(realm.seat,), languages=(realm.language,), customs=(line.custom,),
        beginnings="The first two branches kept separate copies of the travel rolls.",
        households="Children by adoption and birth can inherit either trust separately.",
        sustenance="Estate rents fund the archive."), reason="The two surviving branch deeds.")
    c.establish(p + "/deed", f"The two branches of {name} first deposited {line.relic}.")
    c.history.record(p + "/deed", c.atlas.place(realm.seat).world, place=realm.seat,
                     ago=rng.randint(1200, 8400), source="Dated impressions on the branch deeds.")
    _residents(c, realm, rng, surname, line.art, rng.randint(*sect_scale(standing).experts))
    c.households.recognise(house, keeper, heir, "adoptive kin",
                           evidence="Both branches witnessed the adoption.")
    c.households.divide(house, {"archive key": keeper, "estate rents": heir},
                        evidence="The lease pays for the shelves. The two trusts have separate seals.")
    court, regent = p + "/court", p + "/regent"
    if regent in c.institutions.members(court) and c.institutions.has(court, regent, "appoint"):
        c.institutions.grant(court, keeper, "Keeper of the hearth seal",
                             by=regent, powers=("hearth seal",),
                             reason="The old branches hold a voice on succession.")


def _roll(c, school, standing, rng):
    # Unnamed residents exclude the named officers and visiting examiners.
    average = sect_scale(standing).mean_members
    size = rng.randint(average // 2, average * 2)
    station = c.institutions.get(school).seat
    c.organisations.census(school, (
        MemberGroup("yard staff", 0, size // 3, station),
        MemberGroup("resident pupils", 1, size // 2, station),
        MemberGroup("instructors", 3, size // 12, station),
    ), source="Teaching registers after the last renewal.")
    c.institutions.assess(school, standing, evaluator="Registrar of the provincial examinations",
                          field="Instruction", evidence=("Visiting examinations", "Teaching registers"))


def _chart(rng, title, exercise, length):
    # Keep the public slips on the published standard so a later game version
    # can mark an old exercise without regenerating that campaign's puzzle.
    marks = rng.sample(("mist", "ink", "bell", "reed", "bamboo", "lake", "ash",
                        "pearl", "bark", "jade", "quartz", "dew", "lamp", "star"), length + 1)
    slips = [a + " → " + b for a, b in zip(marks, marks[1:])]
    rng.shuffle(slips)
    return Standard(title, tuple(slips),
                    f"Rebuild the chart showing how to {exercise[0]} and {exercise[1]}.")


@dataclass(frozen=True, slots=True)
class _Desk:
    site: str
    school: str
    teacher: str | None
    source: str
    page: str

    @property
    def test(self):
        return self.school + "-trial"

    @property
    def opening(self):
        return self.school + "-seat"


def _desks(c, realm):
    p = realm.prefix
    keeper = c.households.holder(p + "/house", "archive key")
    return (
        _Desk(realm.city, p + "/academy", p + "/preceptor", p + "/primer", "yard primer"),
        _Desk(realm.seat, p + "/archive", keeper, p + "/legacy", "copyist's register"),
        _Desk(realm.metropolis or realm.seat, p + "/inner", p + "/master",
              p + "/commentary", "inner commentary"),
    )


def _open(c, desk, profile, standard, places, role, duty, lesson, extra=()):
    c.institutions.found(desk.school, profile, founder=desk.teacher, reason="Current teaching charter.",
                         powers=("appoint", "examine", "sign", "reform", "dismiss"))
    c.admissions.publish(desk.test, desk.school, standard, by=desk.teacher)
    c.admissions.open(desk.opening, desk.school, Opening(
        role, places, "Witnessed examination", "Lodging and a reading licence for the " + desk.page + ".",
        (duty,), "The present intake.", requires=(*extra, desk.test), powers=("read " + desk.page,)),
        by=desk.teacher)
    c.organisations.support(desk.opening, beds=places, meals=places, teaching=places,
                            evidence="Guest rooms, kitchen rations and teaching turns set aside.")
    c.legacies.preserve(desk.source, Legacy(
        profile.name + " register", profile.name, profile.teaching, profile.purpose,
        role, standard.title, "The reader uses the deposited copy under supervision.",
        (desk.page, "sealed corrections")), place=profile.seat)
    # Only the licensed leaf goes on the teacher's physical study copy.
    c.letters.write(desk.source + "/leaf", desk.teacher, desk.source, lesson, source=profile.name)


def houses(c, realm, local=None):
    """Install two distinct school rolls and a household with a public archive."""
    p, rng = realm.prefix, Random(realm.seed + "/houses")
    line = rng.choice(_LINEAGES)
    surname = rng.choice(("Qiao", "Pei", "Shao", "Du", "Cen", "Bai", "Wen", "Feng"))
    standing = {"kingdom": "Great Sect", "dynasty": "Peak Sect", "empire": "Ancient Sect"}[realm.kind]
    _inheritance(c, realm, rng, surname, line, standing)
    academy, archive, senior = _desks(c, realm)
    citizens = p + "/citizens"
    school = Institution(
        line.emblem + " Academy", "provincial academy", academy.site, "Train travelling pupils.",
        "Provincial stipends", "District schools", line.custom, teaching=line.art, community=citizens)
    _open(c, academy, school, _chart(rng, line.art, line.outer, 3), rng.randint(3, 9),
          "outer disciple", "Set up the practice yard for visitors.", line.primer)
    _roll(c, academy.school, "Major Sect", rng)
    if local is not None and c.institutions.has(local.prefix + "/sect", local.prefix + "/tutor", "examine"):
        c.institutions.grant(academy.school, local.prefix + "/tutor", "district examiner",
                             by=academy.teacher, powers=("examine",),
                             reason="Hear trials in the district school.")

    library = Institution(
        "House " + surname + " Archive", "ancient family archive", archive.site,
        "Conserve " + line.relic + ".", "The family's estate rents", "Both branches", line.custom,
        teaching="Restoration of " + line.relic, community=p + "/house")
    _open(c, archive, library, _chart(rng, "Restoring " + line.relic, line.archive, 4),
          1, "guest copyist", "Leave a second copy for the other branch.", line.folio)
    c.institutions.grant(archive.school, p + "/heir", "estate steward", by=archive.teacher,
                         powers=("audit",), reason="Inspect expenditure on the two copies.")

    sect = Institution(
        line.emblem + " " + rng.choice(("Summit", "Palace", "Sect")), "senior sect",
        senior.site, "Reconcile the received forms with surviving records.",
        "Teaching estates", "Visiting scholars", line.custom, teaching=line.art, community=citizens)
    _open(c, senior, sect, _chart(rng, "Inner " + line.art, line.inner, 5),
          1, "inner disciple", "Return to teach one public lesson at the academy.",
          line.commentary, (academy.test, archive.test))
    _roll(c, senior.school, standing, rng)
    for who, post in ((academy.teacher, "provincial examiner"), (archive.teacher, "archive examiner")):
        c.institutions.grant(senior.school, who, post, by=senior.teacher, powers=("examine",),
                             reason="Both traditions may witness the final demonstration.")


def _counters(c, realm, site):
    return tuple(desk for desk in _desks(c, realm) if desk.site == site)


def _supervised(c, desk):
    site = desk.site
    officer = desk.teacher
    return (c.institutions.get(desk.school).seat == site and officer is not None
            and c.institutions.has(desk.school, officer, "examine")
            and c.letters.carrier(desk.source + "/leaf") == officer
            and officer in c.people.mind(officer).focus
            and c.atlas.position(officer) == site and not c.turns.travelling(officer)
            and not c.legacies.loss(desk.source, desk.page))


def _open_here(c, desk):
    return (_supervised(c, desk) and c.institutions.has(desk.school, desk.teacher, "appoint")
            and c.admissions.vacancies(desk.opening) > 0)


def houses_view(c, realm, site):
    """Only published exercises, terms and current availability appear here."""
    lines = []
    formats = []
    desks = _counters(c, realm, site)
    for i, desk in enumerate(desks):
        profile = c.institutions.get(desk.school)
        prefix = "For guest copyists, " if i else ""
        if not _open_here(c, desk):
            lines.append(f"{profile.name} is closed to applicants.")
            continue
        post = c.admissions.opening(desk.opening)
        test = c.admissions.standard(desk.test)
        formats.append("N" * len(test.criteria))
        lines.append(f"{prefix}{profile.name} invites petitions for {post.role}. {post.terms}")
        if desk.school == realm.prefix + "/archive":
            lines.append("The archive key and estate rents pass separately.")
        if len(post.requires) > 1:
            lines.append("Appointment also requires both provincial and archive trials.")
        slips = " · ".join(f"{n} {text}" for n, text in enumerate(test.criteria, 1))
        lines.append(f"{test.evidence} {slips}.")
    if formats:
        lines.append("Petition first. Match each slip's end to the next start. "
                     f"Use --way trial --order {' or '.join(formats)} with every slip number once, "
                     "then accept or decline.")
    if any(_supervised(c, desk) for desk in desks):
        lines.append("Licensed readers may use --way read under supervision.")
    return " ".join(lines)


def _missing(c, desk, who):
    return tuple(c.admissions.standard(k).title for k in c.admissions.opening(desk.opening).requires
                 if c.admissions.missing(k, who))


def _application(c, realm, body, action, order):
    site, who = c.atlas.position(body), c.people.owner(body)
    c.harvest._present(body, site)
    desks = _counters(c, realm, site)
    if c.turns.travelling(body) or not desks:
        raise ValueError("Visit the admissions desk in person.")
    # In smaller realms both charters share the capital. A guest copyist
    # turns to the senior school when returning to the shared counter.
    desk = desks[0]
    if len(desks) > 1 and who in c.institutions.members(desk.school, "guest copyist"):
        desk = desks[1]
    if action not in ("petition", "trial", "accept", "decline"):
        raise ValueError("Choose an admissions action.")
    if action != "trial" and order != "":
        raise ValueError("Only a trial takes a slip order.")
    role = c.admissions.opening(desk.opening).role
    if action != "decline" and (not _open_here(c, desk) or who == desk.teacher
                                or who in c.institutions.members(desk.school, role)):
        raise ValueError("The desk has no place to offer you now.")
    key = desk.opening + "/offer/" + who
    try:
        offer = c.admissions.offer(key)
    except KeyError:
        if action != "petition":
            raise ValueError("Petition at this desk first.") from None
        return desk, who, key, None
    decisions = c.admissions.selections(key)
    answers = c.social.answers(offer.proposal)
    if (offer.candidate != who or offer.opening != desk.opening
            or c.social.proposal(offer.proposal).participants != (who,)):
        raise ValueError("Ask the officer about the terms of your separate invitation.")
    if action == "petition":
        raise ValueError("You have already petitioned at this intake.")
    if ((decisions and decisions[-1].outcome != "defer")
            or (answers and answers[-1].decision in ("decline", "withdraw"))):
        raise ValueError("Your invitation has already been resolved.")
    if action == "trial":
        digits = "12345"[:len(c.admissions.standard(desk.test).criteria)]
        if not isinstance(order, str) or sorted(order) != list(digits):
            raise ValueError("Give each slip number exactly once.")
        if c.admissions.qualified(desk.test, who):
            raise ValueError("This test has already been credited.")
    if action == "accept" and c.social.agreed(offer.proposal) and _missing(c, desk, who):
        raise ValueError("Your consent is on file. Complete the outstanding trials first.")
    return desk, who, key, offer.proposal


def _reading(c, realm, body):
    site, who = c.atlas.position(body), c.people.owner(body)
    c.harvest._present(body, site)
    if (c.turns.travelling(body) or "sight" not in c.people.body(body).senses
            or not c.people.mind(who).can_sense(body)):
        raise ValueError("Attend the reading in person with a body that can see the page.")
    choices = []
    for desk in _counters(c, realm, site):
        if (_supervised(c, desk) and c.institutions.has(desk.school, who, "read " + desk.page)
                and c.legacies.admitted(desk.source, who, desk.page)):
            choices.append(desk)
    if not choices:
        raise ValueError("A reading requires a current post, a licence and a supervised copy here.")
    # Two eligible pages can share a capital. Rotate by previous exposures.
    return min(choices, key=lambda d: sum(g.part == d.page for g in c.legacies.glimpses(d.source, who)))


def read(c, realm, body):
    """Study the visible leaf. Interpretation and practice remain separate decisions."""
    desk = _reading(c, realm, body)
    text = c.letters.edition(desk.source + "/leaf").statement
    sample = c.legacies.study(desk.source, body, desk.page, sense="sight", observation=text)
    return f"From the {desk.page} · {sample.observation}"


def check(c, realm, body, action, order=""):
    """Validate the proposed action before the caller commits a turn."""
    if action == "read":
        if order != "":
            raise ValueError("Only a trial takes a slip order.")
        _reading(c, realm, body)
    else:
        _application(c, realm, body, action, order)


def petition(c, realm, body):
    desk, who, key, _ = _application(c, realm, body, "petition", "")
    c.admissions.invite(key, desk.opening, who, by=desk.teacher)
    post = c.admissions.opening(desk.opening)
    trials = ", ".join(c.admissions.standard(k).title for k in post.requires)
    return (f"Conditional invitation from {c.institutions.get(desk.school).name} for {post.role}. "
            f"{post.terms} {post.duties[0]} The examination covers {trials}. "
            "No place is reserved. You may accept or decline.")


def trial(c, realm, body, order):
    """Mark a reconstruction after the caller completes the examination interval."""
    desk, who, _, _ = _application(c, realm, body, "trial", order)
    criteria = c.admissions.standard(desk.test).criteria
    slips = [criteria[int(n) - 1].split(" → ") for n in order]
    matched = all(a[1] == b[0] for a, b in zip(slips, slips[1:]))
    result = "Every join matches." if matched else "There is a break between the marks."
    c.admissions.assess(desk.test, who, by=desk.teacher, evidence="Submitted slip order " + order,
                        reason=result, credit=c.admissions.missing(desk.test, who) if matched else ())
    if not matched:
        return result + " The examiner returns the slips for another attempt."
    pending = _missing(c, desk, who)
    if pending:
        return result + " You still need credit for " + ", ".join(pending) + "."
    return result + " You may now accept to take a place."


def answer(c, realm, body, accept: bool):
    """Answer once. A deferred applicant may return with new findings for appointment."""
    if type(accept) is not bool:
        raise TypeError("Choose whether to accept.")
    action = "accept" if accept else "decline"
    desk, who, key, proposal = _application(c, realm, body, action, "")
    agreed = c.social.agreed(proposal)
    if not accept:
        c.social.answer(proposal, who, "withdraw" if agreed else "decline")
        return "You withdraw your application." if agreed else "You decline the invitation."
    if not agreed:
        c.social.answer(proposal, who, "accept")
    pending = _missing(c, desk, who)
    if pending:
        c.admissions.decide(key, "defer", by=desk.teacher, reason="Await outstanding examinations.")
        return ("Consent recorded. No place reserved. You still need credit for "
                + ", ".join(pending) + ".")
    c.admissions.decide(key, "appoint", by=desk.teacher, reason="All examinations and assent recorded.")
    c.legacies.access(desk.source, who, desk.page, by=desk.teacher, granted=True,
                      reason="Reading licence issued on appointment.")
    post = c.admissions.opening(desk.opening)
    return (f"You enter as {post.role}. {post.duties[0]} "
            f"Use --way read to study the {desk.page}.")
