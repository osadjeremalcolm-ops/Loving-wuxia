"""XII.16. A traveller has to leave by dusk. The blade can stay behind."""

from .chronicle import Chronicle
from .geography import Place
from .identity import Body, Person
from .markets import Listing, Ware
from .services import Service


def swollen_sheath() -> Chronicle:
    c = Chronicle()
    c.add_world("reach")
    c.atlas.add_place("forge", Place("reach", "Willowwake, Second Gate Forge"))
    for who, name in (("traveller", "Xu"), ("smith", "Iron Shen"), ("guard", "Little Yan")):
        c.people.add_person(who, Person(name), Body("Human"), place="forge")
    m = c.markets
    m.register("reed", Ware("Reed in the Rain", "Sound blade, swollen sheath",
                            "forge", "traveller", "traveller"), "Xu unwraps a family sword.")
    m.fund("smith", 520, "What Shen can spare today after setting aside wages")
    m.fund("guard", 700, "The escort company's equipment allowance")
    c.services.set("new", Service("forge", "New steel sword", 900, provider="smith",
                                  terms="Includes a plain sheath"), reason="Current shop price")
    c.establish("cash", "Shen can spare 520. A fresh sheath and finishing cost 80 more.")
    c.tell("traveller", "price", "Shen",
           "480 cash if you want it now. A new one goes for nine hundred with the sheath.")
    c.tell("traveller", "wall", "Shen",
           "Or leave it on my wall. Minimum 680. I recover eighty and take sixty on a sale.")
    c.tell("traveller", "loss", "Shen",
           "If nobody comes I keep the loss. Fetch the sword or your money at this bench.")
    return c


def display(c: Chronicle) -> None:
    c.markets.consign("reed", Listing("smith", 680, 60,
                       "Owner alone may lower the floor. Shen bears unsold costs.",
                       expenses=80, supplier="finisher"))
    c.markets.mend("reed", "smith", "Fresh sheath and a clean edge",
                   "Fifty for a fitted sheath, thirty for finishing.")
