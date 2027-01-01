"""A steward can exercise only a standing mandate, on the local clock."""

from dataclasses import dataclass

from .geography import label
from .harvest import _count


@dataclass(frozen=True)
class Stewardship:
    estate: str
    supplier: str
    refine: bool = False
    market: str = ""
    kitchen: int = 0

    def validate(self, c, body, place):
        site = c.estates.get(self.estate)
        if _count(self.kitchen, zero=True) and not self.market:
            raise ValueError("name a source of provisions")
        if self.market != "" and c.economy.get(self.market).place != place:
            raise ValueError("deliver goods to a counter at the holding")
        if (site.place != place or site.owner == label(self.supplier)
                or type(self.refine) != bool or c.people.owner(body) != site.custodian):
            raise ValueError("appoint a local custodian and a different maintenance supplier")

    def claims(self, c, body, place):
        owner = c.estates.get(self.estate).owner
        claims = ("estate/" + self.estate, "account/" + owner)
        if self.kitchen:
            claims += ("lot/" + self.market + "/rice",)
        return claims

    def blocked(self, c, body, place, protected):
        site = c.estates.get(self.estate)
        if site.owner in protected or not c.estates.can_spend(self.estate, c.people.owner(body)):
            return "The steward has no current mandate."
        return ""

    def _meal(self, c, body, event):
        """One named kitchen's relief service. No borrowing or private subsidy."""
        site = c.estates.get(self.estate)
        e, lot = c.economy, self.market + "/rice"
        slots = c.estates.capacity(self.estate, "kitchen")
        stock = e.stock(self.market, "grain").get(lot, 0)
        if not stock or not slots:
            return "No service today. Check the working kitchen and rice delivery."
        funds = c.markets.spendable(site.owner) - c.estates.report(self.estate).monthly
        ceiling = e.wage(self.market, minutes=240)
        n = min(self.kitchen, slots, stock, min(funds, ceiling) // e.cost(lot))
        if n < 1:
            return "Rice would exceed the kitchen allowance."
        share = event + "/relief"
        seller = c.harvest.lot(lot).holder
        if (share in c.harvest._history or c.people.owner(seller) in c.background.protected()
                or site.owner == e.recipient(lot, seller) or seller == body):
            return "Ask the supplier to confirm this order."
        sale = e.purchase(lot, share, body, n, limit=ceiling, estate=self.estate,
                          reason="Rice for the public kitchen")
        c.harvest.use(share, n, reason="Served at the public kitchen.")
        return f"Served {n} portions for {sale.total} copper."

    def apply(self, c, body, place, key, reason):
        from .artisan_shift import shift
        e = self.estate
        site = c.estates.get(e)
        notes = []
        if due := c.estates.due(e):
            if c.markets.spendable(site.owner) >= due:
                c.estates.upkeep(e, by=site.custodian, supplier=self.supplier)
                notes.append(f"Paid {due} copper for maintenance.")
            else:
                notes.append(f"Maintenance in arrears · {due} copper.")
        if self.kitchen:
            notes.append(self._meal(c, body, key))
        first = len(c.husbandry.yields(e))
        notes.append(c.husbandry.work(e, body))
        if self.refine:
            notes.append(shift(c, e, body))
        if self.market:
            for row in c.husbandry.yields(e)[first:]:
                goods = {"Spirit reed": "herb", "Mustard greens": "greens"}.get(row.name)
                if goods and row.lot and c.harvest.available(row.lot):
                    c.economy.offer(self.market, goods, row.lot, seller=body, reason=reason)
                    notes.append(f"Listed {row.name} at the estate gate.")
        return " ".join(x for x in notes if x)
