"""A public stone auction and an unlicensed incense house with forged seals."""

from dataclasses import replace
from random import Random

from .harvest import Crop
from .institutions import Institution
from .justice import Suit
from .markets import Listing, SpiritStone, Ware
from .routines import Routine
from .services import Service
from .sovereign_lands import DAY
from .traces import SignOfPassage
from .turn_tasks import Buy
from .urban_streets import resident


ACTIONS = {
    "bid": (0, "Raise the standing bid on the stone."),
    "retract": (0, "Withdraw my bid and reclaim the deposit."),
    "hammer": (0, "Call for settlement at the highest standing bid."),
    "infuse": (0, "Spend one pulse at the auction house's recovery bench."),
    "shadow": (0, "Buy a packet from the night counter."),
    "witness": (30, "Compare the test seals on the alley shutters."),
    "report": (0, "Give the watch my evidence about the duplicated seals."),
}
_STONES = (("Orchid dew", "cool"), ("Kiln heart", "warm"), ("Silk rain", "gentle"),
           ("Late thunder", "sharp"))
_INCENSE = ("Cloud ladder", "Cedar breath", "Star garden", "Pale sparrow")


def setup(c, town):
    p = town.prefix
    rng = Random(town.seed + "/bidding")
    hall, lane, post = (town.site(name) for name in ("auction", "alley", "watch"))
    mine = resident(c, town, "miner", "auction", "Stone cutter", motives=("craft", "rent"))
    clerk = resident(c, town, "auctioneer", "auction", "Auctioneer")
    rival = resident(c, town, "rival", "auction", "Hall physician", motives=("patients", "economy"))
    dealer = resident(c, town, "fence", "alley", "Incense factor", motives=("profit", "secrecy"))
    guard = resident(c, town, "bailiff", "watch", "Weights inspector", motives=("proof", "order"))
    c.calendar.add(p + "/sale-hours", Routine(
        "sky", "The stone hall", 300, 1080, DAY, hall, (clerk,), True))
    c.calendar.add(p + "/night-hours", Routine(
        "sky", "The folded awning", 1080, 360, DAY, lane, (dealer,), True))
    name, aspect = rng.choice(_STONES)
    pulses, first = rng.randint(2, 4), rng.randint(5, 8)
    stone = SpiritStone(c.atlas.place(town.hub).name, aspect, "Bench grade", "Tested",
                        "recovery pulse", pulses, pulses)
    lot = p + "/stone"
    c.markets.register(lot, Ware(name + " stone", "Cut to fit the hall bench", hall,
                                 mine, mine, stone), "A single specimen from the cutter.")
    c.markets.consign(lot, Listing(clerk, first, 1, "First offer wins ties. One copper fee.", deposit=2))
    c.markets.fund(rival, first + 1, "Physician's purchasing allowance.")
    c.markets.bid(lot, rival, first, first, "Opening bid at the stone hall")

    c.institutions.found(p + "/ring", Institution(
        town.motif + " Moths", "underground guild", lane, "Sell incense under borrowed seals.",
        "Unlicensed packets", "Street hawkers", "An inside-out awning marks an open stall."),
        founder=dealer, powers=("supply",), reason="The factor controls this alley.")
    c.institutions.found(p + "/precinct", Institution(
        town.motif + " Watch", "market guard", post, "Hear false-mark complaints.",
        "Market dues", "Buyers and sellers", "Each test certificate has a unique seal."),
        founder=guard, powers=("judge", "execute"), reason="Delegated market jurisdiction.")
    herb = rng.choice(_INCENSE) + " incense"
    stock = p + "/incense"
    c.harvest.reap(stock, Crop(herb, "packet", lane, dealer, 1, rng.randint(2, 5),
                              dealer, dealer, dealer, "Unlicensed", "The alley factor", weight=1))
    c.services.set(p + "/night-sale", Service(
        lane, herb, 2, provider=dealer, hours=(p + "/night-hours",)),
        reason="One packet in exchange for two copper.")
    c.markets.bind_stock(p + "/night-sale", stock, "Only the packets under this awning.")
    number = rng.randint(100, 999)
    c.traces.leave(p + "/seal", lane, SignOfPassage(
        "The alley shutters",
        f"Two distinct test sheets for {herb} carry the same single-use seal {number}.",
        "sight", "The guild used a borrowed mark twice."), maker=dealer)


def _present(c, person, site):
    return (c.people.experience(person).state == "active"
            and c.atlas._positions.get(person) == site and c.people._owners.get(person) == person
            and c.people.mind(person).can_direct(person) and not c.turns.travelling(person)
            and person not in c.background.protected())


def _witnessed(c, p, who):
    return any(p + "/seal" in visit.found for visit in c.traces.visits(who, p + "/seals"))


def _filed(c, p):
    return p + "/case" in c.justice.related(p + "/seal")


def _night_buy(p):
    return Buy(p + "/night-sale", p + "/fence", p + "/incense", 1, 2)


def _highest(c, lot):
    return max(c.markets.bids(lot), key=lambda b: b.amount, default=None)


def _own(c, lot, who):
    # The bidder remains the depositor even after a change of body.
    return c.markets._bids.get(lot, {}).get(who)


def _bench(c, item, body):
    return (item.holder == body and item.owner == c.people.owner(body)
            and item.place == c.atlas.position(body) and item.stone and item.stone.charge)


def guide(c, town, body):
    p, site, who = town.prefix, c.atlas.position(body), c.people.owner(body)
    result = []
    if site == town.site("auction"):
        lot = p + "/stone"
        item, listing = c.markets.ware(lot), c.markets.listing(lot)
        result.append("Stone hall · 05:00–23:00 · purchased stones remain at the recovery bench.")
        if not c.calendar.active(p + "/sale-hours") or not _present(c, p + "/auctioneer", site):
            result.append("The hall is closed.")
        elif listing and listing.agent == p + "/auctioneer" and listing.deposit is not None:
            bid = _highest(c, lot)
            minimum = max(listing.minimum, bid.amount + 1 if bid else 0)
            result.append(f"{item.name} · {item.stone.charge} recovery pulses · "
                          f"bid --option {minimum} or more · {listing.deposit} copper deposit.")
            if _own(c, lot, who):
                result.append("retract · recover your deposit.")
            if bid:
                result.append(f"hammer · close the auction at {bid.amount} copper for the leading bidder.")
        elif _bench(c, item, body):
            result.append(f"infuse · spend one of {item.stone.charge} pulses for up to four stamina.")
        else:
            result.append("No further lot is on the block.")
    if site == town.site("alley"):
        if _filed(c, p):
            return ("The watch has sealed the night counter.",)
        result.append("The awning turns inside out each night from 18:00 to midnight.")
        stock = c.harvest.available(p + "/incense")
        quote = c.services.quote(p + "/night-sale")
        if stock and quote.possible and c.institutions.has(p + "/ring", p + "/fence", "supply"):
            result.append(f"shadow · {quote.service.what} · {stock} packets, {quote.total} copper each.")
        if _witnessed(c, p, who):
            result.append("The watch hears complaints about the marks you examined.")
        elif c.traces.intact(p + "/seal"):
            result.append("witness · compare the test sheets on the shutters for 30 min.")
    if site == town.site("watch"):
        result.append("One seal per test sheet. The watch hears first-hand evidence.")
        if _filed(c, p):
            result.append("The night counter has been ordered shut.")
        elif (_witnessed(c, p, who) and _present(c, p + "/bailiff", site)
              and all(c.institutions.has(p + "/precinct", p + "/bailiff", power)
                      for power in ("judge", "execute"))):
            result.append("report · give evidence about the duplicate seals and claim any receipts.")
    return tuple(result)


def _auction(c, town, body, action, option):
    p, site = town.prefix, town.site("auction")
    c.harvest._present(body, site)
    who, lot = c.people.owner(body), p + "/stone"
    item, listing = c.markets.ware(lot), c.markets.listing(lot)
    if not c.calendar.active(p + "/sale-hours") or not _present(c, p + "/auctioneer", site):
        raise ValueError("Attend the stone hall during opening hours.")
    if action == "infuse":
        if listing or not _bench(c, item, body) or c.keeping.current(lot):
            raise ValueError("A charged stone of your own is required at the bench.")
        pool = c.reserves.get(body, "stamina")
        if pool.amount >= pool.capacity:
            raise ValueError("There is no room for more stamina.")
        return
    if (not listing or listing.agent != p + "/auctioneer" or listing.deposit is None
            or item.place != site or item.holder != listing.agent or c.keeping.current(lot)):
        raise ValueError("The lot is unavailable.")
    own, high = _own(c, lot, who), _highest(c, lot)
    if action == "retract":
        if not own:
            raise ValueError("You have no bid to withdraw.")
    elif action == "bid":
        if not option.isascii() or not option.isdecimal():
            raise ValueError("Give a whole copper bid with --option.")
        amount = int(option)
        if (who in (item.owner, listing.agent) or amount < listing.minimum
                or high and amount <= high.amount
                or amount > c.districts._spendable(who, listing.deposit if own else 0)):
            raise ValueError("Raise the current bid within your available funds.")
    elif (not high or high.amount < listing.minimum
          or high.body not in (body, p + "/rival")
          or high.body != body and not _present(c, high.body, site)
          or _own(c, lot, c.people.owner(high.body)) != high
          or c.people.owner(high.body) in (listing.agent, item.owner)
          or c.districts._spendable(c.people.owner(high.body), listing.deposit) < high.amount):
        raise ValueError("The leading bidder must be present and able to pay.")


def check(c, town, body, action, option):
    if action not in ACTIONS or not isinstance(option, str) or (action != "bid" and option):
        raise ValueError("Only a bid takes a copper amount.")
    p, who = town.prefix, c.people.owner(body)
    if action in ("witness", "shadow"):
        c.harvest._present(body, town.site("alley"))
        if _filed(c, p):
            raise ValueError("This counter has been sealed.")
        if action == "witness":
            if (not c.traces.intact(p + "/seal") or "sight" not in c.people.body(body).senses
                    or not c.people.mind(who).can_sense(body) or _witnessed(c, p, who)):
                raise ValueError("You need an unexamined pair of visible test sheets.")
        else:
            c.institutions.require(p + "/ring", p + "/fence", "supply")
            purchase = _night_buy(p)
            purchase.check(c, body, purchase.bind(c, body))
    elif action == "report":
        post, guard = town.site("watch"), p + "/bailiff"
        c.harvest._present(body, post)
        if (_filed(c, p) or not _witnessed(c, p, who) or not _present(c, guard, post)
                or who in (guard, p + "/fence") or c.institutions.get(p + "/precinct").seat != post):
            raise ValueError("Take first-hand observations to an available inspector.")
        for power in ("judge", "execute"):
            c.institutions.require(p + "/precinct", guard, power)
    else:
        c.endurance.require(body, "trade")
        _auction(c, town, body, action, option)


def _report(c, town, who):
    p = town.prefix
    case, seal, guard, dealer = p + "/case", p + "/seal", p + "/bailiff", p + "/fence"
    service = c.services.quote(p + "/night-sale").service
    receipts = sum(sale.total for sale in c.commerce._outgoing.get(p + "/incense", ())
                   if sale.buyer == who and sale.seller == dealer and sale.quote == p + "/night-sale")
    c.justice.file(case, Suit(
        seal, town.site("alley"), p + "/precinct", who, dealer, "One test per seal.",
        "A direct comparison of numbered sheets.", "Stop sales and settle the buyer's claim.",
        "The factor says both packets came from one batch."))
    c.tell(guard, seal, c.people.person(who).name, c.traces.get(seal).sign.detail)
    c.justice.enter(case, "sheets", recipient=guard, subject=seal, index=len(c.known(guard, seal)) - 1,
                    question="Was the same test number used twice?", limits="No finding about purity.",
                    admitted=True)
    c.justice.decide(case, by=guard, finding="Duplicate certification.", award=receipts,
                     reason="Each packet needs a distinct test.", based_on=("sheets",),
                     order="Seal the night counter.")
    paid = max(0, min(c.markets.spendable(dealer), receipts))
    c.justice.execute(case, by=guard, performed=True, amount=paid, result="Seal the night counter.")
    c.services.set(p + "/night-sale", replace(service, capacity=0), reason="The watch suspended sales.")
    c.social.record(guard, who, "testimony", "Reliable about seals", reason="Compared both sheets.")
    return (f"The watch suspends sales. You receive {paid} copper against {receipts} documented. "
            "The ruling concerns the marks alone.")


def finish(c, town, body, action, option, event, *, start):
    check(c, town, body, action, option)
    if c.reading("sky") != start + ACTIONS[action][0]:
        raise ValueError("Finish the authorised activity first.")
    p, who, lot = town.prefix, c.people.owner(body), town.prefix + "/stone"
    if action == "report":
        return _report(c, town, who)
    if action == "witness":
        subject, seal = p + "/seals", p + "/seal"
        c.traces.search(body, subject, method="Compare the two certificates by daylight or lamp.",
                        senses=("sight",), examined=(seal,))
        return c.traces.get(seal).sign.detail + " You can report this at the watch."
    if action == "shadow":
        sale = _night_buy(p)
        return sale.finish(c, body, event, sale.bind(c, body), start=start)[0]
    if action == "infuse":
        from .exploration import stride
        old = c.atlas.budgets(body).get("walk")
        rate = stride(c, body) if old is not None else None
        left = c.markets.drain(lot, body, 1, "Run the recovery bench.")
        gain = c.reserves.recover(body, "stamina", 4, reason="Bench pulse from the purchased stone.")
        if rate is not None:
            allowance = min(gain.reserve.amount * rate, old + gain.delta * rate)
            if allowance > old:
                c.atlas.set_budget(body, "walk", allowance, reason="Restorative pulse at the hall.")
        return f"The pulse restores {gain.delta} stamina. {left} pulses remain."
    if action == "bid":
        amount = int(option)
        c.markets.bid(lot, body, amount, amount, "Bid at the hall.")
        return f"The auctioneer registers your bid of {amount} copper. Retract or call the hammer."
    if action == "retract":
        c.markets.retract(lot, who, "Withdraw at the hall.")
        return "The clerk returns your deposit."
    bid = _highest(c, lot)
    c.markets.sell(lot, p + "/auctioneer", bid.body, bid.amount, "The hammer falls.")
    if bid.body != body:
        return f"The hall physician takes the stone for {bid.amount} copper."
    return f"Your stone is fitted to the recovery bench for {bid.amount} copper."
