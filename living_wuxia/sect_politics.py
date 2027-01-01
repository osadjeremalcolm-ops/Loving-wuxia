"""Two water gates, rival watches and negotiated access to the hillside."""

from dataclasses import dataclass

from .diplomacy import Compact, Mandate, WarAim
from .forces import Command, Objective, Standing
from .geography import label
from .sovereign_lands import DAY

ACTIONS = {
    "pact": (20, "Offer an exclusive mutual warning pact for two copper."),
    "mediate": (30, "Offer five copper to fit a shared sluice for the rival schools."),
    "campaign": (30, "Contest the water gate. Hire a watch for three copper."),
    "sortie": (30, "Press the claim by force and risk the outer plots."),
    "parley": (20, "Offer three copper in repairs and settle the siege."),
    "withdrawal": (10, "Recall the watch and relinquish the claim."),
}
_RIVALS = ("jade", "ember")
_WARNING = "Mutual warning at the water gates"
_WATER = "Shared irrigation at the two gates"


def _river(school):
    return school.rsplit("/", 1)[0] + "/water-dispute"


def _border(school):
    return school + "/banner-dispute"


def _schools(town):
    return tuple(town.prefix + "/" + side for side in _RIVALS)


def allies(c, school):
    """Only current signatures on a live warning pact supply a lookout."""
    if not c.institutions.active(school):
        return ()
    return tuple(dict.fromkeys(
        seat.party for key in c.diplomacy.between(school)
        if c.diplomacy.covers(key, c.institutions.get(school).seat, _WARNING)
        for seat in c.diplomacy.get(key).seats
        if seat.party != school and c.institutions.active(seat.party)))


def _command(war, school):
    return war + "/watch/" + school.rsplit("/", 1)[1]


def watch(c, school):
    """Ready hired guards currently at the gate, outside the ordinary membership roll."""
    place = c.institutions.get(school).seat
    prefix = school.rsplit("/", 1)[0]
    wars = (_river(school), *(_border(prefix + "/" + side) for side in _RIVALS))
    return sum(len(c.forces.present(_command(war, school), place, ready=True))
               for war in wars if school in c.diplomacy.engaged(war))


def _seal(c, school, power):
    holders = c.institutions.members(school, "sect master")
    if len(holders) != 1:
        raise ValueError("resolve the contested seal before dealing with that school")
    who, = holders
    c.institutions.require(school, who, power)
    return who


def _muster(c, school, master, war, place):
    """Each command is an outside watch hired for a single gate dispute."""
    c.institutions.require(school, master, "command")
    c.institutions.require(school, master, "spend")
    key = _command(war, school)
    c.markets.pay(school, key, 3, "Three gate guards hired from the ferries.")
    c.diplomacy.commit(war, school, WarAim(
        "Protect our sluice.", "Priority on dry mornings.", "Alternate the keys.",
        "Ruined outer plots.", (master,), "Three paid guards.", "Withdraw after a settlement."),
        cause="The upper gate has been barred against the lower plots.")
    c.forces.commission(key, Command(
        master, "Hold the gate.", "Keep clear of the household wells.",
        "Stand down after the hearing.", "Three ferry hands.", "Three copper already paid."),
        promised=3)
    c.forces.muster(key, tuple(f"{key}/{i}" for i in range(3)), place,
                    reason="The watch answers its roll at the compound.")
    parties = c.diplomacy.engaged(war)
    if len(parties) == 2:
        c.forces.ask(war, Objective(
            place, "Who can hold the uphill sluice?", tuple(_command(war, s) for s in parties),
            "The watches need local guides. Only the outer plots are exposed."))


def _recall(c, war, reason, treaty=None):
    for school in c.diplomacy.engaged(war):
        key = _command(war, school)
        for mark, state in c.forces.roll(key).items():
            if state.state == "present":
                c.forces.account(key, (mark,), Standing("discharged", injury=state.injury),
                                 evidence=reason)
        c.diplomacy.withdraw(war, school, cause=reason, agreement=treaty)


def stand_down(c, school):
    """Call before dissolution so that the office can still release its seals."""
    for treaty in c.diplomacy.between(school):
        if set(c.diplomacy.get(treaty).text.covers).intersection((_WARNING, _WATER)):
            masters = c.institutions.members(school, "sect master")
            if len(masters) == 1 and c.institutions.has(school, next(iter(masters)), "treat"):
                c.diplomacy.end(treaty, school, by=_seal(c, school, "treat"),
                                basis="The charter has surrendered its watch.")
    prefix = school.rsplit("/", 1)[0]
    for war in (_river(school), *(_border(prefix + "/" + side) for side in _RIVALS)):
        if school in c.diplomacy.engaged(war):
            _recall(c, war, "One charter is closing. The claim has lapsed.")


def _strength(c, school, war, place):
    from .sect_estate import facilities
    guards = c.forces.present(_command(war, school), place, ready=True)
    if not guards:
        return 0
    # Local members give directions. They are never conscripted onto the field roll.
    guides = {m for m in c.institutions.members(school)
              if c.atlas._positions.get(m) == place and c.people.experience(m).state == "active"
              and not c.turns.travelling(m) and any(r.role not in ("founder", "bursar")
                                                   for r in c.institutions.roles(school, m))}
    # Older campaigns recorded the lease alone. A surveyed yard must also be
    # operational, including during repairs and after damage to the fittings.
    yard = ("yard" in facilities(c, school) if school not in c.estates.keys() else
            c.estates.capacity(school, "yard") > 0)
    return len(guards) + min(3, len(guides)) + int(yard) + int(bool(allies(c, school)))


def _clash(c, war, place):
    from .sect_estate import raze, territory
    a, b = c.diplomacy.engaged(war)
    x, y = (_strength(c, school, war, place) for school in (a, b))
    damage = "Both watches leave the channel intact."
    answer = "Neither watch holds the gate."
    if x != y:
        winner, loser = (a, b) if x > y else (b, a)
        answer = f"{c.institutions.get(winner).name} holds the gate."
        plot = next((p for p in ("ridge", "garden") if p in territory(c, loser)), None)
        if plot:
            damage = f"The flood strips the {plot} from {c.institutions.get(loser).name}."
            raze(c, loser, plot, reason=damage)
    c.forces.assess(war, answer, reason=f"Watch, guides, yard and lookouts gave {x} against {y}.",
                    consequence=damage)
    _recall(c, war, answer)
    return answer + " " + damage


@dataclass(frozen=True, slots=True)
class WaterWatch:
    """First muster a watch. On a later day resolve the claim or recall an isolated watch."""

    school: str
    rival: str

    def __post_init__(self):
        if label(self.school) == label(self.rival):
            raise ValueError("choose different water gates")

    def validate(self, c, body, place):
        town = c.urban.at(place)
        if (not town or place != town.site("compound")
                or {self.school, self.rival} != set(_schools(town))):
            raise ValueError("only local schools contest this sluice")

    def claims(self, c, body, place):
        return ("sluice/" + _river(self.school), "fund/" + self.school, "fund/" + self.rival)

    def blocked(self, c, body, place, protected):
        war = _river(self.school)
        try:
            if (_seal(c, self.school, "command") != c.people.owner(body)
                    or c.people.owner(body) in protected or not c.institutions.active(self.rival)):
                return "The original mandate has ended."
            if c.diplomacy.between(self.school, self.rival):
                return "The schools have already agreed to share."
            if self.school in c.diplomacy.engaged(war):
                return ""
            if c.diplomacy.history(war, self.school) or (c.diplomacy.history(war, self.rival)
                    and self.rival not in c.diplomacy.engaged(war)):
                return "The levy has already ended."
            c.institutions.require(self.school, c.people.owner(body), "spend")
            if c.markets.spendable(self.school) < 3:
                return "The watch lacks its wages."
        except (KeyError, ValueError):
            return "The water mandate has lapsed."
        return ""

    def apply(self, c, body, place, key, reason):
        war = _river(self.school)
        active = c.diplomacy.engaged(war)
        if self.school not in active:
            _muster(c, self.school, c.people.owner(body), war, place)
            return f"{c.institutions.get(self.school).name} sends a watch to the sluice."
        if len(active) == 2:
            return _clash(c, war, place)
        _recall(c, war, "The other gate remained open.")
        return "The lone watch returns home."


BACKGROUND = (WaterWatch,)


def setup(c, town):
    from .background import Ambition
    now = c.reading("sky")
    first = now // DAY * DAY + 13 * 60 + 11
    if first <= now:
        first += DAY
    a, b = _schools(town)
    for school, rival, at in ((a, b, first), (b, a, first + 12)):
        master = _seal(c, school, "command")
        task = Ambition(master, town.site("compound"), "Secure the water gate.",
                        (WaterWatch(school, rival),), target=2)
        c.background.plan(school + "/sluice", task, first=at, period=DAY, through=at + 2 * DAY,
                          reason="The upper gate keeps the lower beds dry.")


def _meet(c, town, school, body, action):
    from .sect_play import available
    master = _seal(c, school, "treat")
    available(c, town, body, master, ACTIONS[action][0])
    return master


def check(c, town, body, action, option):
    banner = town.prefix + "/banner"
    choices = ("",) if action == "mediate" else _RIVALS
    if (c.atlas.position(body) != town.site("compound") or banner not in c.sects.schools(town.hub)
            or option not in choices):
        raise ValueError("use your charter at the compound and name the other gate where needed")
    who = c.people.owner(body)
    power = "command" if action in ("campaign", "sortie", "withdrawal") else "treat"
    if _seal(c, banner, power) != who:
        raise ValueError("the current master holds this seal")
    cost = {"pact": 2, "mediate": 5, "campaign": 3, "parley": 3}.get(action, 0)
    if cost:
        c.institutions.require(banner, who, "spend")
        if c.markets.spendable(banner) < cost:
            raise ValueError("the school treasury cannot cover these terms")
    span = c.intervals.current()
    start = span.start if span and span.body == body else c.reading("sky")
    if cost:
        funds = (banner, town.prefix + "/" + option) if action == "campaign" else (banner,)
        for fund in funds:
            if any(start <= a.at <= start + ACTIONS[action][0]
                   for a in c.background.agenda(owner=fund + "/bursar")):
                raise ValueError("let the bursar finish the rent review first")
    if action == "mediate":
        a, b = _schools(town)
        if c.diplomacy.between(a, b) or any(c.diplomacy.engaged(_border(s)) for s in (a, b)):
            raise ValueError("only mediate an unsettled claim when your own watches stand down")
        for school in (a, b):
            _meet(c, town, school, body, action)
        return
    school = town.prefix + "/" + option
    war = _border(school)
    if action in ("parley", "sortie", "withdrawal"):
        if set(c.diplomacy.engaged(war)) != {banner, school}:
            raise ValueError("there is no joint siege to resolve here")
        if action == "parley":
            _meet(c, town, school, body, action)
        return
    if c.diplomacy.between(banner, school) or c.diplomacy.history(war, banner):
        raise ValueError("respect this gate's prior terms and completed levy")
    if any(c.diplomacy.engaged(_border(s)) for s in _schools(town)):
        raise ValueError("finish the current siege first")
    other = _meet(c, town, school, body, action)
    if action == "pact" and allies(c, banner):
        raise ValueError("the warning pact is exclusive")
    if action == "campaign":
        for power in ("spend", "command"):
            c.institutions.require(school, other, power)
        if c.markets.spendable(school) < 3:
            raise ValueError("the rival cannot field a second paid watch")


def _treaty(c, town, key, parties, subject, terms):
    text = Compact(terms, (town.site("compound"),), (subject,),
                   "Twin seals on the water clock.", "Hear a complaint with the gate keeper.")
    seats = tuple(Mandate(p, "treat", "Gate delegate", "Keep the channel open.",
                          "Share a watch or turn of the wheel.") for p in parties)
    c.diplomacy.draft(key, text, seats)
    for party in parties:
        c.diplomacy.sign(key, party, by=_seal(c, party, "treat"), basis=terms)


def finish(c, town, body, action, option, event, *, start):
    banner = town.prefix + "/banner"
    keeper = town.prefix + "/sluice-keeper"
    if action == "mediate":
        terms = "Both schools agree to alternate the sluice key at noon."
        _treaty(c, town, event, _schools(town), _WATER, terms)
        c.markets.pay(banner, keeper, 5, "Fit a water clock to the shared gate.")
        _recall(c, _river(banner), terms, event)
        return terms
    school = town.prefix + "/" + option
    name, war = c.institutions.get(school).name, _border(school)
    if action == "pact":
        if allies(c, school) or c.markets.spendable(school) < 3:
            return f"{name} declines. Its watch cannot spare another lookout. No copper changes hands."
        terms = "Each signatory posts a lookout at the other's water gate."
        _treaty(c, town, event, (banner, school), _WARNING, terms)
        c.markets.pay(banner, keeper, 2, "Fit warning bells to both gates.")
        return f"{name} accepts the warning pact. {terms}"
    if action == "campaign":
        for party in (banner, school):
            _muster(c, party, _seal(c, party, "command"), war, town.site("compound"))
        return (f"{name} answers the challenge. Both watches muster three guards. "
                "Choose sortie, parley or withdrawal with the same gate.")
    if action == "parley":
        terms = "Both watches stand down. The banner pays for repairs and shares the gate."
        _treaty(c, town, event, (banner, school), _WATER, terms)
        c.markets.pay(banner, school, 3, "Water gate repairs under the armistice.")
        _recall(c, war, terms, event)
        return terms
    if action == "withdrawal":
        _recall(c, war, "The challenger yields the gate.")
        return "You yield the gate. Both hired watches return to the ferries."
    return _clash(c, war, town.site("compound"))


def guide(c, town, body):
    if c.atlas.position(body) != town.site("compound"):
        return
    a, b = _schools(town)
    war = _river(a)
    rival = c.diplomacy.engaged(war)
    if rival:
        names = ", ".join(c.institutions.get(school).name for school in rival)
        yield f"Armed watches at the water gates · {names}."
    elif not all(c.institutions.active(s) for s in (a, b)):
        yield "The old water dispute lapsed with a charter."
    elif c.diplomacy.between(a, b):
        yield "The schools share the gate by treaty."
    elif war in c.forces._objectives and c.forces.history(war):
        turn = c.forces.history(war)[-1]
        yield turn.answer + " " + turn.consequence
    else:
        yield "Two rival schools claim first water at the sluice."
    banner = town.prefix + "/banner"
    if banner not in c.sects.schools(town.hub) or not c.institutions.has(
            banner, c.people.owner(body), "treat"):
        return
    for school in (a, b):
        if c.diplomacy.engaged(_border(school)):
            yield "sortie, parley (3 copper), withdrawal · --option " + school.rsplit("/", 1)[1]
            yield "A defeat can cost either side a garden or ridge."
            return
    if not c.diplomacy.between(a, b) and all(c.institutions.active(s) for s in (a, b)):
        yield "mediate · Pay 5 copper to share the rival sluice"
    for code, school in zip(_RIVALS, (a, b)):
        if (c.institutions.active(school) and not c.diplomacy.between(school, banner)
                and not c.diplomacy.history(_border(school), banner)):
            if not allies(c, banner):
                yield f"pact --option {code} · Offer a mutual lookout, 2 copper"
            yield f"campaign --option {code} · Contest this gate, 3 copper"
