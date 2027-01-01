"""Hospitality, a transferable courtyard, a game of Six Beans and a local festival."""

from random import Random

from .culture import Custom
from .geography import Claim
from .harvest import Crop
from .identity import Community
from .routines import Routine
from .services import Service
from .sovereign_lands import DAY
from .urban_streets import resident

ACTIONS = {
    "meal": (15, "Order the house bowl."),
    "lodge": (480, "Take a bed at the inn for eight hours."),
    "deed": (0, "Purchase the courtyard at the posted price."),
    "resell": (0, "Sell the courtyard back to its steward."),
    "sleep": (480, "Sleep in the private courtyard for eight hours."),
    "beans": (10, "Play one round of Six Beans."),
    "festival": (30, "Join the evening procession."),
}
_DISHES = ("Lotus root noodles with black vinegar", "Millet with sweet roast chestnuts",
           "Cloud ear broth with ginger", "Red bean dumplings in pear syrup")
_FEASTS = (
    ("Night of Returning Oars", "Light a path for the ferries lost in the fog.",
     "The children count the empty boats as each wick catches."),
    ("Feast of Unheard Names", "Keep a place for neighbours whose graves have lost their names.",
     "An old woman adds an empty seat at the very end of the procession."),
    ("Moon Under the Eaves", "Thank the roofers who stayed through the summer floods.",
     "The youngest roofer lifts a clay tile and the moon comes through."),
)
_SIGNS = ("boat", "market", "rain")
_BIDS = {s + n for s in _SIGNS for n in ("1", "2")}
_RIGHT = "courtyard title"


def _transfer(c, town, who, why):
    p = town.prefix
    c.households.divide(p + "/estate", {_RIGHT: who}, evidence=why)
    c.atlas.set_claim(p + "/title", Claim(town.site("homes"), who, _RIGHT), reason=why)


def setup(c, town):
    p, rng = town.prefix, Random(town.seed + "/hospitality")
    inn, homes, stage = map(town.site, ("inn", "homes", "stage"))
    cook = resident(c, town, "cook", "inn", "Noodle cook", motives=("hospitality", "family"))
    host = resident(c, town, "host", "inn", "Innkeeper")
    steward = resident(c, town, "landlord", "homes", "Courtyard steward")
    rival = resident(c, town, "player-of-beans", "stage", "Six Beans player")
    cantor = resident(c, town, "cantor", "stage", "Procession leader", motives=("tradition", "music"))

    c.calendar.add(p + "/kitchen", Routine("sky", "Kitchen fire", 360, 960, DAY, inn, (cook,), True))
    dish = rng.choice(_DISHES)
    c.harvest.reap(p + "/pantry", Crop(dish, "bowl", inn, cook, 4, 8, "Garden plots",
                                        "The inn kitchen", cook, "Tenancy paid",
                                        "Dry stores for the house bowl"))
    c.services.set(p + "/bowl", Service(inn, dish, 2, provider=cook, hours=(p + "/kitchen",)),
                   reason="One portion cooked to order.")
    c.markets.bind_stock(p + "/bowl", p + "/pantry", "Thirty-two portions in the pantry.")
    c.services.set(p + "/bed", Service(inn, "Eight hours in the guest loft", 5, provider=host),
                   reason="Night arrivals may ring the bell.")

    c.people.add_community(p + "/estate", Community(
        town.motif + " Courtyard", places=(homes,), households="A single townhouse off the lane."),
        reason="The steward holds one private courtyard on this lane.")
    _transfer(c, town, steward, "Original title on the register.")
    price = {"city": 48, "seat": 64, "metropolis": 80}[town.size]
    c.services.set(p + "/conveyance", Service(homes, "Courtyard deed", price, provider=steward,
                                              terms="Repurchase for three quarters if funds permit."),
                   reason="The owner offers vacant possession.")

    c.calendar.add(p + "/table", Routine("sky", "Six Beans", 480, 840, DAY, stage, (rival,), True))
    feast, intention, observed = rng.choice(_FEASTS)
    c.culture.record(p + "/custom", Custom(town.nation + "/citizens", feast, intention, holder=cantor),
                     source=observed)
    first = c.reading("sky") // DAY * DAY + 1020
    c.calendar.add(p + "/parade", Routine("sky", feast, first, 360, 5 * DAY, stage, (cantor,), True))


def _owner(c, town):
    """Require agreement between the civic claim and the private chain of title."""
    p = town.prefix
    claim = c.atlas.claims(town.site("homes")).get(p + "/title")
    holder = c.households.holder(p + "/estate", _RIGHT)
    if claim and claim.interest == _RIGHT and claim.holder == holder:
        return holder
    return None


def _match(c, town, who, start):
    key = f"{town.prefix}/beans/{start // DAY}/{who}"
    try:
        return key, c.games.beans(key)
    except KeyError:
        return key, None


def _here(c, person, site):
    return (c.people.experience(person).state == "active"
            and c.people._owners.get(person) == person and c.people.mind(person).can_direct(person)
            and c.atlas.position(person) == site and not c.turns.travelling(person))


def _attended(c, key, site, start, duration):
    window = c.calendar.next(key, start, place=site)
    if window and window.start <= start and start + duration <= window.end:
        if all(_here(c, person, site) for person in window.routine.participants):
            return window
    return None


def _rite_key(town, who, window):
    return f"{town.prefix}/procession/{window.start}/{who}"


def _joined(c, key):
    try:
        c.culture.rite(key)
        return True
    except KeyError:
        return False


def _quote(c, town, key, provider, site):
    quote = c.services.quote(town.prefix + key)
    host = town.prefix + provider
    if (quote.possible and quote.service.provider == host and quote.service.place == site
            and quote.service.unit == "copper" and quote.total.denominator == 1
            and quote.total > 0 and _here(c, host, site)):
        return quote
    return None


def _bowl(c, town, start):
    p, inn = town.prefix, town.site("inn")
    window = _attended(c, p + "/kitchen", inn, start, ACTIONS["meal"][0])
    quote = _quote(c, town, "/bowl", "/cook", inn)
    lot = c.harvest.lot(p + "/pantry")
    # The cook settles at the table before the kitchen shuts.
    if (quote and window and start + ACTIONS["meal"][0] < window.end
            and c.markets._stock.get(p + "/bowl") == p + "/pantry"
            and c.harvest.available(p + "/pantry")
            and lot.holder == p + "/cook" and lot.place == inn
            and quote.service.what == c.harvest.crop(lot.crop).name):
        return quote
    return None


def guide(c, town, body):
    p, here = town.prefix, c.atlas.position(body)
    who, now = c.people.owner(body), c.reading("sky")
    lines = []
    if here == town.site("inn"):
        if bowl := _bowl(c, town, now):
            portions = c.harvest.available(p + "/pantry")
            lines.append(f"meal  ·  {bowl.service.what}, {bowl.total} copper · 15 min · {portions} left")
        else:
            lines.append("No bowl available now. Kitchen hours 06:00–22:00. Finish before closing.")
        if bed := _quote(c, town, "/bed", "/host", here):
            lines.append(f"lodge  ·  Eight hours in the guest loft, {bed.total} copper")
    elif here == town.site("homes"):
        owner = _owner(c, town)
        title = _quote(c, town, "/conveyance", "/landlord", here)
        if owner == who:
            lines.append("sleep  ·  Eight hours in your courtyard, free")
            if title and who != title.service.provider:
                price = int(title.total) * 3 // 4
                if c.markets.spendable(title.service.provider) >= price:
                    lines.append(f"resell  ·  Sell the courtyard back for {price} copper")
        elif title and owner == title.service.provider:
            lines.append(f"deed  ·  Buy the private courtyard for {title.total} copper")
        else:
            lines.append("No vacant courtyard is offered here.")
    elif here == town.site("stage"):
        _, game = _match(c, town, who, now)
        if game:
            lines.append(f"Six Beans · {game.rounds} of 3 rounds · you {game.scores[0]}, "
                         f"opponent {game.scores[1]} · {game.unused[0]} beans left")
        if game and game.rounds == 3:
            lines.append("Your Six Beans match is over for today.")
        elif _attended(c, p + "/table", here, now, 10):
            lines.append("beans  ·  Three rounds, 10 min each. Choose --option boat1, market2 or rain1. "
                         "Boat beats market, market beats rain, rain beats boat. Stake one or two beans.")
        else:
            lines.append("Six Beans runs from 08:00 to 22:00.")
        window = c.calendar.next(p + "/parade", now, place=here)
        if window and now + ACTIONS["festival"][0] > window.end:
            window = c.calendar.next(p + "/parade", window.end, place=here)
        if window:
            title = window.routine.title
            if _joined(c, _rite_key(town, who, window)):
                lines.append(f"You joined this {title} procession.")
            elif _attended(c, p + "/parade", here, now, 30):
                lines.append(f"festival  ·  {title}, 30 min · choose --option drum or lantern")
            else:
                days = window.start // DAY - now // DAY
                when = "tomorrow" if days == 1 else f"in {days} days" if days else "today"
                lines.append(f"{title} · 17:00–23:00 {when}. Join by 22:30 if the leader is here.")
    return tuple(lines)


def _check(c, town, body, action, option, start):
    p, who = town.prefix, c.people.owner(body)
    if action not in ACTIONS or not isinstance(option, str) or (
            action not in ("beans", "festival") and option):
        raise ValueError("Choose a listed activity and its own options.")
    site = town.site("inn" if action in ("lodge", "meal") else
                     "stage" if action in ("beans", "festival") else "homes")
    c.harvest._present(body, site)
    if action in ("lodge", "meal", "sleep"):
        from .exploration import stride
        stride(c, body)
        c.reserves.get(body, "stamina")
    if action in ("meal", "lodge"):
        offer = _bowl(c, town, start) if action == "meal" else _quote(c, town, "/bed", "/host", site)
        if not offer:
            raise ValueError("The inn cannot supply that service now.")
        c.markets._check(who, offer.service.provider, int(offer.total))
    elif action in ("deed", "resell", "sleep"):
        steward = p + "/landlord"
        if _owner(c, town) != (steward if action == "deed" else who):
            raise ValueError("The private deed and street register must both confirm the owner's title.")
        if action == "sleep":
            return
        offer = _quote(c, town, "/conveyance", "/landlord", site)
        if not offer:
            raise ValueError("The steward cannot complete the sale.")
        if action == "deed":
            c.markets._check(who, steward, int(offer.total))
        else:
            c.markets._check(steward, who, int(offer.total) * 3 // 4)
    elif action == "beans":
        if option not in _BIDS:
            raise ValueError("Choose boat, market or rain followed by 1 or 2.")
        if (not _attended(c, p + "/table", site, start, 10)
                or not _here(c, p + "/player-of-beans", site) or who == p + "/player-of-beans"):
            raise ValueError("There must be time and two players for a round.")
        _, game = _match(c, town, who, start)
        if game and game.rounds == 3:
            raise ValueError("One three-round match per local day.")
    elif action == "festival":
        window = _attended(c, p + "/parade", site, start, 30)
        if option not in ("drum", "lantern"):
            raise ValueError("Choose drum or lantern.")
        if (not window or _joined(c, _rite_key(town, who, window))
                or not _here(c, p + "/cantor", site) or who == p + "/cantor"):
            raise ValueError("Join a current procession once with its leader present.")


def check(c, town, body, action, option):
    span = c.intervals.current()
    start = span.start if span and span.body == body else c.reading("sky")
    _check(c, town, body, action, option, start)


def _recover(c, body, action):
    from .exploration import stride
    pool = c.reserves.get(body, "stamina")
    amount = 4 if action == "meal" else pool.capacity
    reason = "A hot bowl." if action == "meal" else "Eight hours of uninterrupted sleep."
    if pool.amount < pool.capacity:
        c.reserves.recover(body, "stamina", amount, reason=reason)
    stamina = c.reserves.get(body, "stamina").amount
    old = c.atlas.budgets(body).get("walk", 0)
    allowance = min(stamina * stride(c, body), old + amount * stride(c, body))
    if allowance > old:
        c.atlas.set_budget(body, "walk", allowance, reason=reason)
    return f"Stamina · {stamina} of {pool.capacity}. Walking allowance · {max(old, allowance)} min."


def _beans(c, town, who, option, start):
    key, game = _match(c, town, who, start)
    rival = town.prefix + "/player-of-beans"
    if not game:
        game = c.games.start_beans(key, who, rival)
    rng = Random(town.seed + "/" + key + "/" + str(game.rounds))
    c.games.choose(key, rival, rng.choice(_SIGNS), rng.randint(1, 2))
    game = c.games.choose(key, who, option[:-1], int(option[-1]))
    player, other = game.reveals[-1]
    text = (f"Round {game.rounds} · Your {player.sign} ({player.stake}) meets "
            f"{other.sign} ({other.stake}). Score · {game.scores[0]} to {game.scores[1]}.")
    if game.winners:
        result = "A draw." if len(game.winners) == 2 else "You win." if who in game.winners else "You lose."
        c.social.record(rival, who, "Six Beans", result, reason=text)
        text += " " + result
    return text


def finish(c, town, body, action, option, event, *, start):
    if action not in ACTIONS or c.reading("sky") != start + ACTIONS[action][0]:
        raise ValueError("Complete the activity first.")
    _check(c, town, body, action, option, start)
    p, who = town.prefix, c.people.owner(body)
    if action in ("meal", "lodge"):
        if action == "meal":
            share = event + "/bowl"
            c.markets.buy(p + "/bowl", body, p + "/cook", share=share)
            c.harvest.use(share, 1, reason="Eaten at the inn.")
            text = c.services.quote(p + "/bowl").service.what + " · 15 minutes at the cook's table."
        else:
            c.markets.buy(p + "/bed", body, p + "/host")
            text = "The innkeeper takes down the key and shakes out the quilt."
        return text + " " + _recover(c, body, action)
    if action == "sleep":
        return "The courtyard is quiet behind its screen. " + _recover(c, body, action)
    if action in ("deed", "resell"):
        steward = p + "/landlord"
        if action == "deed":
            paid = c.markets.buy(p + "/conveyance", body, steward)
            _transfer(c, town, who, "The buyer pays in front of the street clerk.")
            return f"You pay {paid} copper and take title to the courtyard. Use sleep here."
        price = int(c.services.quote(p + "/conveyance").total) * 3 // 4
        c.markets.pay(steward, who, price, "Repurchase of the courtyard.")
        _transfer(c, town, steward, "The former owner surrenders the title.")
        return f"The steward returns {price} copper. You surrender the courtyard."
    if action == "beans":
        return _beans(c, town, who, option, start)
    cantor = p + "/cantor"
    window = c.calendar.next(p + "/parade", start)
    tradition = c.culture.tradition(p + "/custom")
    role = ("You keep a slow beat until the procession reaches the water." if option == "drum"
            else "You pass a lit lantern to the last child in the line.")
    c.culture.hold_rite(_rite_key(town, who, window), p + "/custom", town.site("stage"),
                        participants=(cantor, who), supplied=(option,), intention=tradition.custom.description,
                        observed=role)
    c.culture.learn(who, p + "/custom", c.people.person(cantor).name, tradition.custom.description)
    c.social.record(cantor, who, "procession", option, reason=role)
    return f"{tradition.custom.kind} · {role} {tradition.source}"
