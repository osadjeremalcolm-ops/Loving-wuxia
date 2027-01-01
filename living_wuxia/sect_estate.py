"""Eight dawn contracts on the teaching terrace. An office holds leases, not its master."""

from dataclasses import dataclass

from .districts import Stage, Works
from .geography import Claim, label
from .martial import Art
from .services import Service
from .sovereign_lands import DAY

ACTIONS = {
    "endow": (0, "Put personal copper into a school treasury."),
    "annex": (15, "Lease a surveyed plot for the school."),
    "raise": (45, "Fit out and inspect a school facility."),
    "exercise": (30, "Practise a turn on the shifting beams."),
    "tend": (0, "Settle outstanding ground rent from the treasury."),
    "disband": (0, "Surrender the leases and dissolve the charter."),
}
_DAWN = {"jade": 375, "ember": 380, "banner": 385}
_PLOTS = ("court", "garden", "ridge")
# Parcel, installation cost, proven use. Each deed covers a distinct surveyed strip.
_FACILITIES = {
    "yard": ("court", 5, "Practise on a pivoting beam"),
    "vault": ("court", 6, "Keep stores dry, saving one copper each dawn"),
    "field": ("garden", 5, "Supply fresh spirit reeds to the paper makers"),
    "kiln": ("ridge", 7, "Fire medicine vessels on commission"),
}
_ORDERS = {"field": 4, "kiln": 5}
_TERMS = "Eight mornings of rent. A missed payment closes facilities until cleared."


def _site(c, school):
    return c.institutions.get(school).seat


def _deed(c, school, code, reason):
    site = _site(c, school)
    claim = Claim(site, school, code, "sect lease", c.institutions.get(school).name)
    c.atlas.set_claim(school + "/lease/" + code, claim, reason=reason)


def _held(c, school, codes):
    claims = c.atlas.claims(_site(c, school), "sect lease")
    return tuple(code for code in codes
                 if (deed := claims.get(school + "/lease/" + code))
                 and deed.holder == school and deed.interest == code)


def territory(c, school):
    """The plot names are local to this specific charter."""
    return _held(c, school, _PLOTS) if c.institutions.active(school) else ()


def _bills(c, school):
    return tuple(k for k in c.households.unpaid(school) if k.startswith(school + "/rent/"))


def arrears(c, school):
    return sum(c.households.claim(k).remaining for k in _bills(c, school))


def _standing(c, school):
    plots = territory(c, school)
    return tuple(k for k in _held(c, school, _FACILITIES)
                 if _FACILITIES[k][0] in plots and "court" in plots)


def facilities(c, school):
    """A shuttered installation remains on the deed but offers no usable service."""
    return () if arrears(c, school) else _standing(c, school)


def _release(c, school, codes, reason):
    for code in _held(c, school, codes):
        c.atlas.set_claim(school + "/lease/" + code, None, reason=reason)


def raze(c, school, plot, *, reason):
    """Lose just one outlying lease and its fixtures. A new lease comes back empty."""
    if plot not in ("garden", "ridge") or plot not in territory(c, school):
        raise ValueError("choose an outlying plot still under this charter")
    fixtures = tuple(k for k, row in _FACILITIES.items() if row[0] == plot)
    _release(c, school, (*fixtures, plot), label(reason))


def _close(c, school, who, reason):
    from .sect_politics import stand_down
    c.institutions.require(school, who, "reform")
    stand_down(c, school)
    _release(c, school, (*_FACILITIES, *_PLOTS), reason)
    cash = c.markets.spendable(school)
    if cash:
        c.markets.pay(school, school + "/relief", cash, "Relocation fund for displaced pupils.")
    c.institutions.revise(school, c.institutions.get(school), by=who, action="dissolve",
                          reason=reason, effects=("Return leases and close teaching posts.",
                                                  "Preserve outstanding obligations and evidence."))


def _stage(school, code):
    return Stage("Inspect " + code, school + "/crew", "Test completed fittings in place.", 0)


def _install(c, school, code):
    # The player has already spent 45 minutes on the work. The zero-time
    # inspection also lets an older school register pre-existing works.
    key = school + "/works/" + code
    c.districts.begin(key, _stage(school, code))
    use = _FACILITIES[code][2]
    c.districts.finish(key, "Fittings hold under load.", uses=(use,))
    _deed(c, school, code, use)


def _settle(c, school):
    for bill in _bills(c, school):
        due = c.households.claim(bill).remaining
        paid = min(c.markets.spendable(school), due)
        if paid:
            c.markets.pay_claim(bill, paid, "Ground rent paid to the courtyard steward.")


def _rate(c, school):
    return 1 + len(territory(c, school)) - int("vault" in _standing(c, school))


@dataclass(frozen=True, slots=True)
class EstateDay:
    """The bursar fulfils a finite, locally dated agreement with two workshops."""

    school: str
    inspection: bool = False

    def __post_init__(self):
        object.__setattr__(self, "school", label(self.school))
        if type(self.inspection) is not bool:
            raise ValueError("choose a rent round or the vault inspection")

    def validate(self, c, body, place):
        if (body != self.school + "/bursar" or place != _site(c, self.school)
                or self.school.rsplit("/", 1)[-1] not in _DAWN):
            raise ValueError("use this school's own bursar on its leased premises")

    def claims(self, c, body, place):
        return (f"fund/{self.school}", f"lease/{self.school}")

    def blocked(self, c, body, place, protected):
        if (body in protected or c.people.owner(body) != body
                or not c.institutions.has(self.school, body, "pay rent")
                or "court" not in territory(c, self.school)):
            return "The lease or the bursar's authority has ended."
        contract = c.intervals.get(self.school + "/rent")
        now = c.reading("sky")
        if self.inspection:
            work = c.districts.history(self.school + "/works/vault")
            if (now != contract.at + 5 * DAY + 45 or not work or work[-1].finished is not None
                    or work[-1].started + work[-1].stage.duration != now
                    or work[-1].stage.task != "Fit a dry vault"
                    or not c.institutions.has(self.school, body, "fit vault")):
                return "No funded vault is ready for inspection."
            return ""
        if now < contract.at or now > contract.through or (now - contract.at) % DAY:
            return "Outside the eight promised dawns."
        item = self.school + "/rent/" + str(now // DAY)
        if item in c.households._claims:
            return "Today's ground rent is already recorded."
        return ""

    def apply(self, c, body, place, key, reason):
        self.validate(c, body, place)
        if error := self.blocked(c, body, place, c.background.protected()):
            raise ValueError(error)
        school, day = self.school, c.reading("sky") // DAY
        if self.inspection:
            use = _FACILITIES["vault"][2]
            c.districts.finish(school + "/works/vault", "Storeroom passed the leak test.", uses=(use,))
            _deed(c, school, "vault", use)
            return "The vault is dry. The remaining assessments fall by one copper."
        buyer = school + "/orders"
        _settle(c, school)
        income = 0
        for code in facilities(c, school):
            price = _ORDERS.get(code)
            if price and c.markets.spendable(buyer) >= price:
                c.markets.pay(buyer, school, price, _FACILITIES[code][2])
                income += price
        rent = _rate(c, school)
        creditor = school.rsplit("/", 1)[0] + "/landlord"
        c.households.owe(school + "/rent/" + str(day), school, creditor, rent,
                         unit="copper", terms=_TERMS, evidence="Lease review by " + body)
        _settle(c, school)
        due = arrears(c, school)
        if (not school.endswith("/banner") and len(_bills(c, school)) >= 2
                and c.institutions.has(school, body, "reform")):
            _close(c, school, body, "Two outstanding assessments breached the lease.")
            return "The school surrendered its leases after two unpaid assessments."
        report = f"Workshop orders {income} copper. Rent {rent}. Still due {due}."
        # Only older schools delegate this investment. The sixth morning's
        # balance must cover a dry vault while keeping nineteen copper free.
        if (not due and not school.endswith("/banner") and c.institutions.has(school, body, "fit vault")
                and c.reading("sky") == c.intervals.get(school + "/rent").at + 5 * DAY
                and c.markets.spendable(school) >= 25 and "vault" not in _standing(c, school)):
            work = Stage("Fit a dry vault", school + "/crew", "Raise sealed cedar shelves.", 45)
            try:
                c.districts.begin(school + "/works/vault", work)
            except ValueError:
                return report + " The fitting crew could not start."
            c.markets.pay(school, work.crew, 6, work.task)
            report += " The bursar pays six copper for raised shelves."
        return report


BACKGROUND = (EstateDay,)


def setup(c, town, school):
    from .background import Ambition
    from .urban_streets import resident

    code = school.rsplit("/", 1)[-1]
    seat = town.site("compound")
    master, = c.institutions.members(school, "sect master")
    bursar = resident(c, town, code + "/bursar", "compound", "School bursar",
                      motives=("wages", "continuity"))
    powers = ("pay rent",) if code == "banner" else ("pay rent", "reform", "fit vault")
    c.institutions.grant(school, bursar, "bursar", by=master, powers=powers, duties=(_TERMS,),
                         reason="Review each invoice against the signed eight-day contract.")
    c.markets.fund(school + "/orders", 8 * sum(_ORDERS.values()),
                   "The paper makers and medicine hall reserve eight mornings of commissions.")
    c.services.set(school + "/crew", Service(seat, "Test the terrace fittings"),
                   reason="The local building crew accepts chartered work.")
    _deed(c, school, "court", "Teaching court held under the charter.")
    for name, (plot, _, _) in _FACILITIES.items():
        c.districts.propose(school + "/works/" + name, Works(
            seat, name, "Fixtures of the leased " + plot, "Local disciples", _TERMS))
    if code != "banner":
        fixture = "field" if code == "jade" else "kiln"
        _deed(c, school, _FACILITIES[fixture][0], "The older charter includes this strip.")
        _install(c, school, fixture)
    c.martial.teach(school + "/beams", Art(
        "Step between Eaves", "Recover balance when the ground tilts.",
        "Let the shoulder follow the fall.", "Turn across the rising beam.",
        "Cross two loose beams without disturbing the chimes.",
        "A second footing arrests the slide.", "No purchase on a sheer wall.",
        requires=("pivoting beams",)), origin="A training drill from the roof tilers.")
    now = c.reading("sky")
    first = now // DAY * DAY + _DAWN[code]
    if first <= now:
        first += DAY
    aim = Ambition(bursar, seat, "Settle workshop orders and ground rent.", (EstateDay(school),))
    c.background.plan(school + "/rent", aim, first=first, period=DAY, through=first + 7 * DAY,
                      reason=_TERMS)
    if code != "banner":
        inspection = Ambition(bursar, seat, "Inspect a funded vault.", (EstateDay(school, True),))
        c.background.plan(school + "/vault-check", inspection, first=first + 5 * DAY + 45,
                          reason="Check the new shelves after the sixth morning if funds allowed.")


def _donation(c, town, body, option):
    role, sep, value = option.partition("/")
    if not sep:
        role, value = "banner", role
    school = town.prefix + "/" + role
    if (role not in _DAWN or school not in c.institutions._history or not c.institutions.active(school)
            or not value.isascii() or not value.isdecimal() or len(value) > 6 or int(value) <= 0):
        raise ValueError("give positive copper to an active school, e.g. 12 or jade/12")
    if c.markets.spendable(body) < int(value):
        raise ValueError("insufficient personal copper for this gift")
    return school, int(value)


def check(c, town, body, action, option):
    if c.atlas.position(body) != town.site("compound"):
        raise ValueError("visit the school compound")
    if action == "endow":
        _donation(c, town, body, option)
        return
    school = town.prefix + "/banner"
    if school not in c.institutions._history or not c.institutions.active(school):
        raise ValueError("a living charter is required")
    who = c.people.owner(body)
    if action != "exercise":
        if who not in c.institutions.members(school, "sect master"):
            raise ValueError("only the current master can authorise this work")
        c.institutions.require(school, who, "reform" if action == "disband" else "spend")
    money = c.markets.spendable(school)
    owed = arrears(c, school)
    if action == "tend":
        if option or not owed or money < owed:
            raise ValueError("clear the full overdue rent from the treasury without an option")
        return
    if owed or "court" not in territory(c, school):
        raise ValueError("restore the court lease and settle the arrears first")
    if action == "disband":
        if option != c.institutions.get(school).name:
            raise ValueError("confirm dissolution by giving the complete school name")
        if c.households.unpaid(school) or money < c.markets.balance(school):
            raise ValueError("resolve claims and commitments before disbanding")
        return
    span = c.intervals.current()
    start = span.start if span and span.body == body else c.reading("sky")
    end = start + ACTIONS[action][0]
    if any(start <= a.at <= end for a in c.background.agenda(owner=school + "/bursar")):
        raise ValueError("finish the dawn review before starting work")
    if action == "annex":
        if option not in ("garden", "ridge") or option in territory(c, school) or money < 4:
            raise ValueError("choose an unleased garden or ridge and reserve four copper")
    elif action == "raise":
        if option not in _FACILITIES or option in facilities(c, school):
            raise ValueError("choose an unbuilt yard, vault, field or kiln")
        plot, cost, _ = _FACILITIES[option]
        if plot not in territory(c, school) or money < cost:
            raise ValueError(f"this project needs the {plot} and {cost} copper")
        c.districts._check_stage(school + "/works/" + option, _stage(school, option))
    elif action == "exercise":
        if option or "yard" not in facilities(c, school) or who not in c.institutions.members(school):
            raise ValueError("a member needs a working yard and no further option")
        art = school + "/beams"
        c.endurance.require(body, "practice", art)
        if not c.martial.assess(body, art, conditions=("pivoting beams",)).possible:
            raise ValueError("check the body's requirements for the beam drill")
        if c.martial.mastery(who, art) not in (None, "Novice"):
            raise ValueError("the teaching yard has no further test for this technique")
        history = c.martial.evidence(who, art)
        if history and c.history.reading_at("sky", history[-1].when) + DAY > start:
            raise ValueError("return after a full day for the transfer exercise")
    else:
        raise ValueError("unknown estate order")


def finish(c, town, body, action, option, event, *, start):
    school = town.prefix + "/banner"
    if action == "endow":
        target, copper = _donation(c, town, body, option)
        c.markets.pay(body, target, copper, "Unconditional gift to the charter.")
        return f"You give {copper} copper to {c.institutions.get(target).name}."
    if action == "tend":
        _settle(c, school)
        return "Receipts cover the overdue rent. The fittings can be used again."
    if action == "disband":
        _close(c, school, c.people.owner(body), "The master surrendered the charter.")
        return "The leases return to the city. Remaining funds go to pupil resettlement."
    if action == "annex":
        c.markets.pay(school, town.prefix + "/landlord", 4, "Register the " + option)
        _deed(c, school, option, "Four copper paid for the new lease.")
        return f"The {option} now bears the school mark. Ground rent rises by one copper."
    if action == "raise":
        _, cost, use = _FACILITIES[option]
        c.markets.pay(school, school + "/crew", cost, "Install the " + option)
        _install(c, school, option)
        return f"The {option} opens for {cost} copper. {use}."
    who, form = c.people.owner(body), school + "/beams"
    level = "Familiar" if c.martial.mastery(who, form) else "Novice"
    work = ("The chimes stay quiet with the beam pins reversed." if level == "Familiar"
            else "You recover your balance before the nearer beam strikes the stop.")
    c.martial.demonstrate(who, form, work, level=level)
    return f"Step between Eaves · {level}. {work}"


def guide(c, town, body):
    if c.atlas.position(body) != town.site("compound"):
        return
    yield "endow --option COPPER  ·  Donate to your school, or use jade/4 or ember/4 for a gift."
    school = town.prefix + "/banner"
    if school not in c.institutions._history or not c.institutions.active(school):
        return
    who = c.people.owner(body)
    if who not in c.institutions.members(school):
        return
    if "yard" in facilities(c, school):
        yield "exercise  ·  Step between Eaves, 30 min. Return after a full day for the second test."
    if who not in c.institutions.members(school, "sect master"):
        return
    pending = c.intervals.next_at(school + "/rent")
    if pending is None:
        yield "The eight dawn contracts have ended."
    else:
        yield f"Next review in {pending - c.reading('sky')} min · rent {_rate(c, school)} copper."
    if due := arrears(c, school):
        yield f"tend  ·  Pay overdue rent of {due} copper to reopen the facilities."
        return
    yield "annex --option garden or ridge  ·  4 copper, 15 min. Each adds 1 to the morning rent."
    yield "raise --option yard (5), vault (6), field (5, garden) or kiln (7, ridge)  ·  45 min."
    yield "The vault saves 1 on rent. Field and kiln orders bring 4 and 5 copper on review mornings."
    yield "disband --option NAME  ·  Irreversible. Leases end and the treasury goes to pupil relief."
