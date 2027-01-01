"""Public authority, rival claims to the throne and bilateral rights on the road."""

from dataclasses import dataclass, replace
from random import Random

from .background_court import Ballot
from .courts import Polity
from .diplomacy import Compact, Mandate
from .geography import Claim
from .identity import Community, Person, Practice
from .institutions import Institution
from .motives import Heard
from .origin_peoples import KIN, body
from .personality import Goal, Temperament
from .routines import Routine
from .sovereign_lands import DAY


@dataclass(frozen=True, slots=True)
class _Constitution:
    form: str
    throne: str
    candidate: str
    recognition: str
    support: str
    custom: str
    weakness: str
    threshold: int
    burden: str
    warrant: str
    concession: str


_CHARTERS = {
    "kingdom": _Constitution(
        "hereditary kingdom", "River Crown", "Younger branch heir",
        "The ferry households witness each heir's oath at the landing.",
        "One crossing in twelve pays for the royal posts.",
        "A cracked oar above a door marks a household exempt from boat service.",
        "A ferry master can deny a clerk the only safe crossing.", 2,
        "The same boat is called up for service from both banks.",
        "Press a second watch of boats to carry the winter grain.",
        "Accept the far bank's tally in place of a second watch."),
    "dynasty": _Constitution(
        "imperial dynasty", "Vermilion Throne", "Adopted imperial heir",
        "The ancestral hall and the province of birth each keep a copy of the imperial line.",
        "Silk dues support the examination halls.",
        "A new household cuts its register slip in two and keeps one half.",
        "An examiner can bury a petition by challenging a single stroke.", 3,
        "Married weavers appear on both their old and new household rolls.",
        "Collect the overdue silk from every name on the old rolls.",
        "Strike the old assessment on proof of a new household."),
    "empire": _Constitution(
        "great empire", "Throne of Joined Standards", "Nominee of the outer capitals",
        "The provincial standards are knotted together for one reign at a time.",
        "Tribute convoys supply the garrisons and the imperial relay.",
        "Each guest province hangs its bell at the height of the imperial bell.",
        "A distant garrison can exhaust a province before a remission arrives.", 3,
        "Two garrisons demand the same allotment of remounts.",
        "Draw fresh remounts for each garrison from its nearest province.",
        "Credit a delivery to either garrison against both quotas."),
}
_CROWN = ("crown", "crown seal", "sign", "reform")
_SEALS = ("crown seal", "records seal", "road seal", "hearth seal")
_FILING_WINDOW = 2 * DAY
_RIGHTS = {
    "territory": ("/jurisdiction", "civil jurisdiction"),
    "seat": ("/customs", "international road tallies"),
    "city": ("/circuit", "hear levy appeals"),
    "metropolis": ("/tribute", "receive provincial tribute"),
}


def _officers(c, realm, law, rng):
    p = realm.prefix
    names = rng.sample(("Zhuo", "Wan", "Ming", "Qiu", "Shan", "Heng", "Tao", "Ya", "Lin"), 4)
    houses = rng.sample(("Xue", "Du", "An", "Lou", "Li", "Zou", "Wu", "Bai", "Tang"), 4)
    if realm.kind != "empire":
        houses[2] = houses[0]
    kin = KIN[realm.form]
    for i, (office, title, skill, motives) in enumerate((
        ("ruler", law.throne, "levy assessment", ("continuity", "supplies")),
        ("regent", "Keeper of the records", "seal comparison", ("equal dues", "continuity")),
        ("claimant", law.candidate, "pleading remissions", ("relief", "recognition")),
        ("warden", "Road warden", "reading caravan tallies", ("supplies", "safe passage")),
    )):
        who = p + "/" + office
        site = realm.city if office == "warden" else realm.seat
        officer = Person(houses[i] + " " + names[i], homes=(site,), communities=(p + "/citizens",),
                         citizenship=(realm.name,), occupations=(title,), languages=(realm.language,),
                         familiar_skills=(skill,))
        form = body({"people": realm.form, "appearance": rng.choice(kin.appearances)})
        c.people.add_person(who, officer, form, place=site, reason="The civil service roll.")
        age = kin.adult + rng.randint(3, 14) + (22 if office in ("ruler", "regent") else 0)
        c.longevity.register(who, age, reason="Declared at entry to office.")
        c.souls.trace(who, who, basis="A separate life on the civil roll.")
        c.personality.set(who, Temperament(motives), reason="Priorities in the levy dispute.")
        c.people.set_practice(who, skill, Practice(True, available=True), reason="Prior service.")
        rank = rng.choice((0, 0, 1, 2, 3))
        c.progression.establish(who, rank, basis="Earlier demonstrations at the capital." if rank
                                else "No established cultivation.", functions=(skill,) if rank else ())
    c.relationships.follow(p + "/ruler", p + "/regent", p + "/claimant", p + "/warden")


def _sitting(c, realm, law):
    p = realm.prefix
    court, regent, claimant = p + "/court", p + "/regent", p + "/claimant"
    c.courts.procedure(court, "succession", _SEALS, by=regent, threshold=law.threshold,
                       reason="Each voice must be exercised by a different delegate.")
    text = f"Seat {c.people.person(claimant).name} on the {law.throne}. {law.concession}"
    motion = p + "/succession"
    c.courts.move(motion, court, "succession", text, by=regent,
                  fallback="Leave the line of succession unchanged.")
    c.courts.organise(p + "/remission", court, law.burden)
    c.courts.participate(p + "/remission", claimant, "join", interest="End duplicate levies.",
                         action="Lodge two sets of assessments at the hall.")
    c.courts.participate(p + "/remission", p + "/ruler", "oppose", interest="Keep supplies moving.",
                         action="Send a personal warrant to the keeper.")
    warrant = p + "/warrant"
    c.letters.write(warrant, p + "/ruler", p + "/levy", law.warrant, source=law.throne)
    c.courts.issue(court, warrant)
    c.letters.deliver(warrant, (regent,), place=realm.seat)

    # A complaint alone is insufficient. A matching report from the road
    # warden can sway one vote. A correction before the sitting supersedes it.
    world = c.atlas.place(realm.seat).world
    c.calendar.add(p + "/petition", Routine(
        world, "Public hearing on duplicate levies", 540, 120, period=5 * DAY,
        place=realm.seat, welcome=True))
    source = c.people.person(p + "/warden").name
    c.letters.write(p + "/tallies", p + "/warden", p + "/audit", law.burden, source=source)
    report = Heard(p + "/audit", source=source, statement=law.burden)
    assent = Ballot(court, motion, "records seal", "yes", text)
    refusal = Ballot(court, motion, "records seal", "no", text)
    c.personality.pursue(p + "/deliberation", regent, realm.seat, (
        Goal("Back the remission after corroboration.", "equal dues", (assent,), (report,), target=1),
        Goal("Retain the current levy.", "continuity", (refusal,), target=1),
    ), first=c.reading(world) + _FILING_WINDOW, reason="Allow two days for the road register.")


def succeed(c, realm, *, reason):
    """Seat this claimant once, after the keeper closes a successful sitting."""
    p = realm.prefix
    court, regent, claimant = p + "/court", p + "/regent", p + "/claimant"
    law, offices = _CHARTERS[realm.kind], c.institutions
    line = c.courts.reigns(court)
    if (not c.courts.motion(p + "/succession").passed or line[0].holder != p + "/ruler"
            or any(r.holder is not None for r in line[1:])):
        raise ValueError("a passing vote for the original succession is required")
    for power in ("appoint", "dismiss", "recognise"):
        offices.require(court, regent, power)
    if claimant not in offices.members(court, law.candidate):
        raise ValueError("the claimant no longer holds the nomination")
    offices.require(court, claimant, "claim")
    if not {claimant, regent} <= c.people.present(offices.get(court).seat):
        raise ValueError("the keeper and the claimant must attend the investiture")
    offices.grant(court, claimant, law.throne, powers=_CROWN, by=regent, reason=reason)
    offices.leave(court, claimant, law.candidate, by=regent, reason=reason)
    if any(r.role == law.throne for r in offices.roles(court, p + "/ruler")):
        offices.leave(court, p + "/ruler", law.throne, by=regent, reason=reason)
    for who, old, new in ((claimant, law.candidate, (law.throne,)), (p + "/ruler", law.throne, ())):
        profile = c.people.person(who)
        jobs = tuple(job for job in profile.occupations if job != old)
        c.people.revise_person(who, replace(profile, occupations=jobs + new), reason=reason)
    return c.courts.recognise(court, claimant, by=regent, reason=reason)


def _holds(c, realm, attr):
    key, interest = _RIGHTS[attr]
    place = getattr(realm, attr)
    claim = c.atlas.claims(place).get(realm.prefix + key)
    return bool(claim and claim.holder == realm.prefix + "/court" and claim.interest == interest)


def _jurisdiction(c, realm):
    p = realm.prefix
    if not c.institutions.active(p + "/court") or c.institutions.get(p + "/court").seat != realm.seat:
        return False
    return _holds(c, realm, "territory") and _holds(c, realm, "seat")


def _border(c, realm, parent):
    treaty = realm.prefix + "/border"
    court, neighbour = realm.prefix + "/court", parent.prefix + "/court"
    terms = Compact(
        f"Honour a single road tally for travellers and goods between {parent.name} and {realm.name}.",
        (realm.seat, parent.seat), ("passenger", "freight"), "The tally of either customs office.",
        "Return the second duty at the office that collected it.", exceptions=("armed column",))
    c.diplomacy.draft(treaty, terms, (
        Mandate(neighbour, "sign", "Keep the relay open.", "Regular supplies", "Waive a second duty."),
        Mandate(court, "sign", "Accept joint tallies.", "Access to markets", "Admit foreign clerks.")))
    # These are institutional terms. A prior succession can change who signs,
    # and a vacant or defunct neighbour cannot lend the new court a signature.
    holder = c.courts.reigns(neighbour)[-1].holder
    if (holder and holder not in c.background.protected() and _jurisdiction(c, parent)
            and c.institutions.has(neighbour, holder, "sign")):
        c.diplomacy.sign(treaty, neighbour, by=holder, basis="The neighbouring court's sealed copy.")
    signer = realm.prefix + "/ruler"
    c.diplomacy.sign(treaty, court, by=signer, basis="Seal of the receiving court.")
    if not c.diplomacy.pending(treaty):
        c.tell(signer, "accord/" + treaty, "The countersigned tally book", terms.wording)


def border_open(c, realm, parent):
    """Legal passage on this particular frontier. The road may still be closed."""
    if parent is None or parent.prefix == realm.prefix:
        return False
    treaty = realm.prefix + "/border"
    if treaty not in c.diplomacy.between(realm.prefix + "/court", parent.prefix + "/court"):
        return False
    return all(_jurisdiction(c, state) for state in (realm, parent)) and all(
        c.diplomacy.covers(treaty, state.seat, category)
        for state in (realm, parent) for category in ("passenger", "freight"))


def govern(c, realm, parent=None):
    """Seat a new state on existing land without moving the party or the clock."""
    p = realm.prefix
    court, regent, law = p + "/court", p + "/regent", _CHARTERS[realm.kind]
    c.people.add_community(p + "/citizens", Community(
        "Households of " + realm.name, places=(realm.territory,), languages=(realm.language,),
        recognition=law.recognition, customs=(law.custom,), institutions=(court,)),
        reason="Current register of households.")
    _officers(c, realm, law, Random(realm.seed + "/court"))
    c.institutions.found(court, Institution(
        realm.name, law.form, realm.seat, "Hear petitions, collect dues and keep the roads.",
        law.support, "Households on the civil roll", law.custom, constraints=law.weakness,
        community=p + "/citizens"), founder=regent, reason="The keeper enters the current charter.",
        powers=("appoint", "dismiss", "recognise", "procedure", "table", "records seal", "begin",
                "judge", "execute", "reform"))
    for who, title, powers, duty in (
        ("ruler", law.throne, _CROWN, "Answer petitions at the seat."),
        ("claimant", law.candidate, ("claim",), "Submit disputed assessments."),
        ("warden", "Road warden", ("road seal", "inspect"), "Compare the two road registers."),
    ):
        c.institutions.grant(court, p + "/" + who, title, by=regent, powers=powers, duties=(duty,),
                             reason="The current register of office.")
    c.courts.charter(court, Polity(law.recognition, realm.name, law.weakness,
                                   f"{law.threshold} independent seals admit a successor. "
                                   "Unbegun personal warrants require confirmation."))
    c.courts.recognise(court, p + "/ruler", by=regent, reason=law.recognition)
    for attr, (key, right) in _RIGHTS.items():
        if place := getattr(realm, attr):
            c.atlas.set_claim(p + key, Claim(place, court, right), reason="The territorial charter.")
    _sitting(c, realm, law)
    if parent:
        _border(c, realm, parent)


def _desk(c, realm, action):
    """The originating office can entrust its single original only once."""
    p = realm.prefix
    if action == "audit":
        officer, power, site = p + "/warden", "inspect", realm.city
        if len(c.letters.custody(p + "/tallies")) != 1 or not _holds(c, realm, "city"):
            return None
    elif action == "deliver":
        officer, power, site = p + "/regent", "records seal", realm.seat
        if (officer in c.letters.recipients(p + "/tallies")
                or c.institutions.get(p + "/court").seat != site):
            return None
    else:
        raise ValueError("Choose audit or deliver.")
    if (c.institutions.has(p + "/court", officer, power)
            and c.atlas.position(officer) == site and c.people.mind(officer).can_direct(officer)):
        return officer
    return None


def check_errand(c, realm, body, action):
    """Check custody, both participants and the office before committing any time."""
    officer = _desk(c, realm, action)
    if not officer or officer == body or officer in c.background.protected():
        raise ValueError("The officer cannot handle that packet here.")
    if c.people.owner(body) != body:
        raise ValueError("A letter needs its carrier's own registered body.")
    paper = realm.prefix + "/tallies"
    old, new = (officer, body) if action == "audit" else (body, officer)
    if c.letters.carrier(paper) != old:
        raise ValueError("Bring this country's sealed tallies to the record hall.")
    readers = (officer,) if action == "deliver" else ()
    c.letters._meeting(old, None, successor=new, readers=readers)


def errand(c, realm, body, action):
    """Custody alone teaches nothing. Only the receiving officer opens the packet."""
    check_errand(c, realm, body, action)
    p = realm.prefix
    paper = p + "/tallies"
    if action == "audit":
        c.letters.hand_over(paper, body)
        return ("The warden presses two rolls into one sealed tube. Deliver it to the record hall "
                f"at {c.atlas.place(realm.seat).name} with --way deliver. " + _filing_notice(c, realm))
    c.letters.deliver(paper, (p + "/regent",))
    c.letters.hand_over(paper, p + "/regent")
    return "The keeper breaks the wax, reads both rolls and stamps your receipt."


def _filing_notice(c, realm):
    """The date printed on the packet says nothing about a delegate's actual vote."""
    issued = c.letters.edition(realm.prefix + "/tallies").issued.local
    left = issued + _FILING_WINDOW - c.reading(c.atlas.place(realm.city).world)
    if left > 0:
        return f"Time until the first reading · {left} min."
    return "The first filing deadline has passed. The hall still accepts late returns."


def court_view(c, realm, site):
    """Public notices at the arrival site. Deliberations and letters stay private."""
    p = realm.prefix
    if not c.institutions.active(p + "/court"):
        return ""
    if site == realm.seat and c.institutions.get(p + "/court").seat == site:
        bell = ("The petition bell is ringing for levy appeals." if c.calendar.active(p + "/petition")
                else "A petition bell hangs outside the record hall.")
        desk = " Deliver sealed road tallies here with --way deliver." if _desk(c, realm, "deliver") else ""
        return f"{c.institutions.get(p + '/court').custom} {bell}{desk}"
    if site == realm.city and _holds(c, realm, "city"):
        line = "The road office accepts paired tallies in appeals against a second levy."
        if _desk(c, realm, "audit"):
            line += (" The warden seeks a courier for a sealed audit bound for the capital. "
                     "Use --way audit to collect it (30 min). " + _filing_notice(c, realm))
        return line
    if site and site == realm.metropolis and _holds(c, realm, "metropolis"):
        return "Each province has a separate counter in the great tribute hall."
    return ""
