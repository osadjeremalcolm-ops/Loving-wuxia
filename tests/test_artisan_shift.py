"""A daily appointment consumes real stems and pays a local worker."""
import unittest

from living_wuxia import Chronicle, start_world
from living_wuxia.artisan_shift import shift
from living_wuxia.estates import Installation
from living_wuxia.institutions import Institution


class ArtisanShiftTests(unittest.TestCase):
    def test_paid_work_rolls_over_and_can_be_sold(self):
        c = start_world(seed=42, blueprint={"people": "human", "rank": 3,
                                            "family": {"kind": "none"}})
        c.institutions.found("circle", Institution("Reed Circle", "sect", "market",
                             "Aid", "Fees", "Patients", "Night market"), founder="steward",
                             powers=("spend",), reason="Three healers pool resources.")
        c.estates.establish("shop", "circle", "market", kind="sect",
                            buildings=(Installation("furnace", 1, 3), Installation("garden", 1, 3)))
        c.husbandry.seed("shop", "steward", members=5, seed=1, kind="sect", vein=True)
        c.advance(7 * 1440)
        c.husbandry.work("shop", "steward")
        self.assertIn("wage", shift(c, "shop", "steward"))
        self.assertEqual(shift(c, "shop", "player"), "")
        wage = c.economy.wage("district", "smith", minutes=60)
        cash = c.markets.balance("steward")
        c.markets.fund("circle", wage, "Medicine fund")
        self.assertIn("reserved", shift(c, "shop", "steward"))
        self.assertEqual(shift(c, "shop", "steward"), "")
        self.assertEqual(c.markets.balance("circle"), 0)
        c.advance(1440)
        self.assertIn("quality", shift(c, "shop", "steward"))
        key = next(k for k in c.fabrication._jobs if k.startswith("dispensary/shop/"))
        c.economy.open("counter", "market", reason="Trading hour.")
        self.assertEqual(c.fabrication.sell(key, "carrier", "counter", price=8, reason="Relief"), 8)
        self.assertEqual(c.markets.balance("steward"), cash + wage)
        self.assertEqual(c.markets.balance("circle"), 8)
        copy = Chronicle.loads(c.dumps())
        self.assertEqual(copy.creation.get(key).holder, "carrier")
        self.assertEqual(copy.dumps(), c.dumps())
