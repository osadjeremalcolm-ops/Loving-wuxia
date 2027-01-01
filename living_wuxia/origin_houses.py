"""Recognised kin, divided household interests and personal property at birth of play."""

from dataclasses import dataclass

from .admissions import Opening, Standard
from .background import PayHouseDebt, Rehearse
from .geography import label
from .harvest import Crop
from .identity import Community, Person, Practice
from .institutions import Institution
from .markets import Ware
from .origin_peoples import KIN, body
from .personality import Goal, Temperament


STANDINGS = ("common", "merchant", "noble", "sect", "wild")

# Pocket money. The balance of a treasury or a shop till is never part of this draw.
COINS = {
    "common": (("0", 2), ("3", 6), ("6", 2)),
    "merchant": (("2", 2), ("6", 5), ("10", 3)),
    "noble": (("1", 3), ("5", 5), ("12", 2)),
    "sect": (("0", 3), ("3", 5), ("6", 2)),
    "wild": (("0", 4), ("2", 4), ("5", 2)),
}


@dataclass(frozen=True, slots=True)
class Hearth:
    lines: dict[str, str]
    company: tuple[tuple[str, str], ...]


@dataclass(frozen=True, slots=True)
class _Goods:
    elder: str
    sibling: str
    people: str
    kit: str
    tool: str
    sample: str
    meal: str


_GOODS = {
    "quince": _Goods("Old Chun", "Red Ear", "fox", "rolls of grafting tape",
                    "crooked pruning knife", "glazed quince jar", "millet with stewed quince"),
    "crown": _Goods("Madam Luo", "Slipfin", "eel", "strips of sailcloth",
                   "coral netting shuttle", "stoppered pearl flask", "rice steamed in kelp"),
    "roof": _Goods("Uncle Wen", "Quick Coal", "ember", "sticks of kiln chalk",
                  "brass glaze gauge", "fireproof tea bowl", "ash-baked sweet potato"),
    "tables": _Goods("Aunt Fan", "Cloud Step", "crane", "coils of reed twine",
                    "bone splicing fid", "wind chime of hollow reeds", "steamed reed hearts"),
    "basin": _Goods("Keeper Bao", "Salt Wing", "crane", "squares of saddle felt",
                   "horn-handled awl", "flask of blue hide", "salted curd bread"),
    "grove": _Goods("Elder Du", "Nine Buds", "sapling", "lengths of bark cloth",
                   "wooden root comb", "lacquered travelling cup", "rice with bamboo shoots"),
}

# A hearth feeds its members individually. Only perishable portions spoil.
_PROVISIONS = {
    "human": ("", "pressed millet", 240),
    "fox": ("shredded chicken", "smoked venison", 180),
    "crane": ("gudgeon and seed", "dried minnows", 120),
    "eel": ("freshwater shrimp", "saltless fish flakes", 90),
    "ember": ("dry pine charcoal", "resinous kindling", None),
    "sapling": ("rainwater with leaf mould", "moist peat", None),
}


@dataclass(frozen=True, slots=True)
class _House:
    form: str
    role: str
    trade: str
    support: str
    treasury: int
    custom: str
    right: str
    duty: str
    ambition: str
    exercise: str


_HOUSES = {
    "common": _House(
        "neighbours’ repair circle", "bench hand", "repair work", "shares of mending fees", 8,
        "An empty place at the bench is kept for a neighbour with an urgent repair.",
        "use the repair bench", "Put damaged tools on the red cloth before the next shift.",
        "Earn a maker’s mark for a repair that survives a winter.",
        "closing a split handle with two lengths of wire"),
    "merchant": _House(
        "merchant partnership", "sample bearer", "weighing goods", "caravan commissions", 32,
        "Customers open the weights box first and choose the weights themselves.",
        "use the shop scales", "Record breakages before the accounts close.",
        "Convince the partners to count cracked jars by weight.",
        "weighing the shards of a pot against a whole one"),
    "noble": _House(
        "cadet branch of a noble house", "branch kin", "keeping memorial rolls",
        "a stipend for tending the memorial hall", 48,
        "The names of the missing are read before the names of the dead.",
        "consult the family register", "Copy the names still missing from the memorial roll.",
        "Recover a boat crew’s names from a water-stained register.",
        "reading faded strokes in side light"),
    "sect": _House(
        "sect service lodge", "resident", "signal keeping", "lodging work for the outer court", 16,
        "A cracked bell hangs beside the sound one so learners can hear the difference.",
        "use the practice bell", "Lay out the spare clappers before the evening watch.",
        "Win a place at the bell tower for the first night of spring.",
        "distinguishing a double strike from an echo"),
    "wild": _House(
        "wilderness camp", "camp kin", "trail marking", "guiding work between border camps", 5,
        "Each departing party leaves a dry bundle on the return side of the trail.",
        "use the camp drying racks", "Replace the rain-soaked markers on the camp map.",
        "Make a trail sign that survives a downpour.",
        "testing knotted markers under a dripping jug"),
}


def family(c, profile):
    """Establish the household before the player is registered as a resident."""
    h = _HOUSES[profile["standing"]]
    c.people.add_community("hearth", Community(
        profile["household"], places=("home",), languages=(profile["language"],),
        sustenance=h.support, customs=(h.custom,), institutions=(h.form,),
        households="The hearth roll names residents and sworn kin across peoples."),
        reason="The current household roll.")


def _kin(c, who, p, h, goods):
    # Seniority belongs to the office. A long-lived player can predate the keeper.
    for key, name, kind, age, tie, work in (
        ("elder", goods.elder, "human", 54, "house elder", h.trade),
        ("housemate", goods.sibling, goods.people, 31, "sworn sibling", "household assistant"),
    ):
        form = body({"people": kind, "appearance": KIN[kind].appearances[0]})
        c.people.add_person(key, Person(
            name, homes=("home",), communities=("locals", "hearth"), households=("hearth",),
            languages=(p["language"],), occupations=(work,)), form, place="home")
        c.longevity.register(key, age, reason="Years entered on the hearth roll.")
        c.progression.establish(key, 0, basis="No established cultivation.")
        c.souls.trace(key, key, basis="One member of the household.")
        c.households.recognise("hearth", key, who, tie, evidence="Named together on the hearth roll.")
        c.tell(key, "household", p["household"], f"{p['name']} goes by {p['address']} at home.")

    c.people.set_practice("elder", h.trade, Practice(True, teaching=True, available=True),
                          reason="The elder trains new hands in the household's livelihood.")
    c.social.record("elder", who, "work", "Familiar with " + p["work"],
                    reason="Saw the work done at home.")
    c.social.record("housemate", who, "kinship", "Would like an honest appraisal",
                    reason=h.ambition)
    c.relationships.follow("elder", "housemate")
    c.personality.set("elder", Temperament(("family", "livelihood")), reason=h.custom)
    c.personality.set("housemate", Temperament(("recognition", "craft")), reason=h.ambition)
    c.training.begin("house-craft", "housemate", h.ambition, steps=("trial", "demonstration"))
    trial = Rehearse("house-craft", h.exercise, 6, "trial")
    c.personality.pursue("house-practice", "housemate", "home",
                         (Goal(h.ambition, "recognition", (trial,), target=1),),
                         first=c.reading("sky") + 9, reason="A few quiet minutes before work.")


def _roll(c, who, p, h):
    school = p["standing"] == "sect"
    c.institutions.found("house-roll", Institution(
        p["household"], h.form, "home", h.trade, h.support, "Members of the hearth roll",
        h.custom, teaching="Bell signals" if school else h.trade, community="hearth"),
        founder="elder", reason="The keeper constituted the present household council.",
        powers=("appoint", "examine") if school else ("appoint",))
    c.institutions.grant("house-roll", who, h.role, by="elder", duties=(h.duty,),
                         reason="Entered on the current roll at home.")
    c.households.divide("hearth", {h.right: who, "treasury": "elder"},
                        evidence="The household divided its interests at the last accounting.")
    c.markets.fund("hearth", h.treasury, f"Household reserve from {h.support}.")


def _memorial_debt(c, p, goods):
    c.markets.register("seal", Ware("Branch seal", "Chipped", "home", "elder", "elder"),
                       reason="The elder holds title to the private seal.")
    c.households.owe("lamp-oil", "hearth", "housemate", 2, unit="flask", crop="pressing",
                     terms="Replace the oil advanced for the memorial lamps.",
                     evidence="Two flasks entered against the branch in the hall ledger.")
    c.harvest.reap("pressing", Crop(
        "Camellia oil", "flask", "home", "elder", 1, 3, p["household"], goods.elder,
        "hearth", "Two flasks to the sworn sibling", "The elder keeps the stores.", weight=1))
    # The claim survives if the creditor goes away or the elder loses the office.
    payment = PayHouseDebt("lamp-oil", "housemate", 2, stock="pressing", keep=1)
    goal = Goal("Replace the borrowed oil and leave one flask for the lamps.",
                "family", (payment,), target=1)
    c.personality.pursue("settle-oil", "elder", "home", (goal,), first=c.reading("sky") + 18,
                         reason="The pressing has arrived ahead of the memorial service.")


def _property(c, who, p, goods, coins):
    site = c.atlas.position(who)
    if coins:
        c.markets.fund(who, coins, "Personal spending money.")
    meal, ration, lifetime = _PROVISIONS[p["people"]]
    meal = meal or goods.meal

    def give(key, name, unit, count, life=None):
        c.harvest.reap(key, Crop(
            name, unit, site, who, 1, count, p["household"], goods.elder, who,
            "No claim", "Given outright from household stores.", shelf_life=life, weight=1))

    give("kit", goods.kit, "piece", 2)
    give("breakfast", meal, "portion", 1, lifetime)
    personal = f"Two {goods.kit} and a portion of {meal} are yours."
    standing = p["standing"]
    if standing == "common":
        deadline = 12 * 60
        c.markets.register("house-tool", Ware(goods.tool, "Well used", "home", "elder", "elder"),
                           reason="The keeper's own tool.")
        if site == "home":
            c.keeping.entrust("house-tool", "elder", who, terms="Return before noon.", before=deadline)
            detail = f"{goods.elder} lent you a {goods.tool} until noon."
        else:
            detail = f"The {goods.tool} remains with {goods.elder} at home."
    elif standing == "merchant":
        c.markets.register("sample", Ware(goods.sample, "Unmarked", site, who, who),
                           reason="Given outright in lieu of last month's share.")
        detail = f"You own a {goods.sample} and may keep the proceeds of a sale."
    elif standing == "noble":
        _memorial_debt(c, p, goods)
        detail = (f"{goods.elder} owns the branch seal. The branch owes {goods.sibling} "
                  "two flasks of lamp oil for the memorial hall.")
    elif standing == "sect":
        c.admissions.publish("bell-test", "house-roll", Standard(
            "Night watch trial", ("recognise the alarm", "relay the all-clear"),
            "A public demonstration at the practice bell."), by="elder")
        c.admissions.open("outer-seat", "house-roll", Opening(
            "disciple", 1, "Bell trial", "One season of signal lessons and board.",
            ("Share the night watch.",), "Spring intake", requires=("bell-test",)), by="elder")
        detail = ("You live at the lodge as a resident. One disciple place is open. "
                  "The trial asks candidates to recognise the alarm and relay the all-clear.")
    else:
        give("trail-store", ration, "portion", 3)
        detail = f"You have three extra portions of {ration} packed for the trail."
    return personal, detail


def home(c, who, profile):
    """Finish a new home without speaking for anyone or advancing the clock."""
    h = _HOUSES[profile["standing"]]
    goods = _GOODS[profile["origin"]]
    label(profile["work"])
    label(profile["address"])
    coins = int(profile["coins"])
    if (coins < 0 or c.markets.entries(who) or profile["people"] not in _PROVISIONS
            or c.people.owner(who) != who or c.people.person(who).name != profile["name"]
            or c.longevity.exposure(who).age != int(profile["age"])
            or c.people.community("hearth").name != profile["household"]
            or "hearth" not in c.people.person(who).households):
        raise ValueError("use a newly entered member of this household and fresh pocket money")
    if profile["standing"] == "common" and c.reading("sky") >= 12 * 60:
        raise ValueError("the repair loan starts before noon")
    c.harvest._present(who, "beyond" if profile.get("founding") == "ruined-sect" else "home")
    _kin(c, who, profile, h, goods)
    _roll(c, who, profile, h)
    items, detail = _property(c, who, profile, goods, coins)
    lines = {
        "Family": (f"{profile['household']} is a {h.form}. {goods.elder} keeps the hearth roll. "
                   f"{goods.sibling} is your sworn sibling."),
        "Reputation": f"Known at home for {profile['work']}.",
        "Important Items": items,
        "Household rights": f"You may {h.right}. {detail}",
        "Home duties": h.duty,
    }
    return Hearth(lines, (("elder", goods.elder), ("housemate", goods.sibling)))
