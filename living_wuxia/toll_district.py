"""XIV.6. An arch, a shelter and the wages that the masons can wait for."""

from .chronicle import Chronicle
from .districts import PublicFund, Stage, Works
from .geography import Place
from .services import Service


def toll_district() -> Chronicle:
    c = Chronicle()
    c.add_world("fen")
    c.atlas.add_place("arch", Place("fen", "Inkstone Arch"))
    d = c.districts
    for key, amount, purpose in (("tolls", 8000, None), ("gift", 4000, "bridge")):
        d.open(key, PublicFund("arch", "Receiver Fan", purpose))
        c.markets.fund(key, amount, "Opening count witnessed by two boat owners")
    for purse, amount in (("market dues", 6000), ("rents", 5000)):
        c.markets.fund(purse, amount, "Receipts awaiting remittance")
        d.collect("tolls", purse, amount, basis=purse)
    for key, payee, amount in (("staff", "public offices", 7000),
                               ("watch", "watch paymaster", 4000),
                               ("tribute", "provincial court", 3000)):
        d.commit(key, "tolls", payee, key, amount, authority="The monthly roll")
    d.propose("bridge", Works("arch", "Restore the broken arch", "The river charter",
                             "Salt carts and the boat owners", "Clear reeds before the floods"))
    c.services.set("dressers", Service("arch", "Cut the new voussoirs"),
                   reason="Two crews offer a joint price.")
    c.tell("scribe", "bridge", "The dressers", "Seven thousand five hundred for the arch.")
    c.tell("scribe", "shelter", "A ferryman",
           "Two thousand for a dry bed for every last one of them. What can you spare?")
    c.establish("wagons", "The fifth cart carries dry straw that has yet to be offered.")
    return c


def restore(c: Chronicle, *, defer=False):
    d = c.districts
    for key, purse, amount in (("giftwork", "gift", 4000), ("stone", "tolls", 3500)):
        d.commit(key, purse, "masons", "bridge", amount, authority="The two river seals")
    d.begin("bridge", Stage("Reset the arch", "dressers", "Two banks working inward",
                            3 * 1440, bills=("giftwork", "stone")))
    d.pay("giftwork", 4000, receipt="Stone and timber bought from the quarry yard.")
    c.advance(3 * 1440)
    d.finish("bridge", "The quarry oxen cross abreast.", uses=("heavy carts",))
    d.pay("stone", 3000 if defer else 3500, receipt="Receipt signed on the keystone.")
    if defer:
        d.defer("stone", c.reading("fen") + 7 * 1440,
                agreement="The dressers let Fan use their last 500 until the next market.")


def shelter(c: Chronicle):
    c.districts.commit("beds", "tolls", "inns", "shelter", 2000,
                       authority="The watch counts every sleeping place.")
    c.districts.pay("beds", 2000, receipt="Four inns provide beds and hot meals.")
