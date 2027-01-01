"""The opening district runs even when the player stays in bed."""

import unittest

from living_wuxia import Body, Buy, Chronicle, Clause, Person, Step, Travel, TurnAttempt
from living_wuxia.era_scale import ReedDate
from living_wuxia.reed_harbour import HOUSEHOLDS, PLACES, WALKS, district
from living_wuxia.surface import REED_GLOBE


def harbour(place):
    c = Chronicle()
    district(c)
    c.people.add_person("visitor", Person("Shi"), Body("Human"), place=place)
    c.atlas.set_budget("visitor", "walk", 30, reason="Time on foot each morning.")
    c.markets.fund("visitor", 16, "A string of coins.")
    return c


def wait(c, minutes, key="wait"):
    step = Step(Clause("act", "Listen to the rain."), TurnAttempt(
        key, "The last drops fall.", basis="Quiet morning."), duration=minutes)
    c.turns.plan(key, "visitor", "Wait.", (step,), limits="Stay here.")
    return c.turns.run(key)


class ReedHarbourTests(unittest.TestCase):
    def replay(self, c):
        raw = c.dumps()
        other = Chronicle.loads(raw)
        self.assertEqual(other.dumps(), raw)
        return other

    def test_opening_has_a_past_but_no_preselected_player_or_watch(self):
        c = Chronicle()
        district(c)
        c = self.replay(c)
        self.assertEqual(c.now, 0)
        self.assertEqual(c.history.date("sky"), ReedDate(51, 1, 1, 380))
        self.assertEqual(c.history.date("sky", subject="bank-breach"), ReedDate(50, None, 5, 1380))
        self.assertEqual(c.history.years_since("old-bend"), 417)
        self.assertEqual(c.surface.globe("sky"), REED_GLOBE)
        self.assertEqual(c.people.community("tern").languages, ("Harbour speech",))
        self.assertFalse(c.intervals.current())
        self.assertFalse(c.turns.current())
        with self.assertRaises(ValueError):
            c.scenes.player()

    def test_draw_uses_an_exact_resident_partition(self):
        c = Chronicle()
        district(c)
        c.lives.begin("new", "Residents on the spring roll", concept="Surprise me.")
        table = c.lives.weigh("new", "house", HOUSEHOLDS, census="hearths",
                              basis="Each spring tally bears one trade mark.")
        self.assertEqual((table.total, table.revision), (240, 1))
        for ticket, expected in ((1, "ferry"), (144, "ferry"), (145, "kiln"), (216, "kiln"),
                                 (217, "clinic"), (240, "clinic")):
            draw = self.replay(c).lives.draw("new", "house", ticket=ticket)
            self.assertEqual(draw.value, expected)

    def test_every_house_has_a_round_trip_for_a_real_purchase(self):
        for home, duration in WALKS.items():
            with self.subTest(home=home):
                c = harbour(home)
                steps = (
                    Step(Clause("act", "Walk to market"), Travel(f"{home}-market"),
                         location=PLACES["market"]),
                    Step(Clause("act", "Buy breakfast"), Buy("bun-stall", "su", "buns", 1, 2)),
                    Step(Clause("act", "Bring it home"),
                         Travel(f"market-{home}", carry=(("turn/shop/2", 1),)),
                         location=PLACES[home]),
                )
                c.turns.plan("shop", "visitor", "Fetch one bun.", steps, limits="Two copper.")
                self.assertEqual(c.turns.run("shop").reason, "complete")
                c = self.replay(c)
                self.assertEqual(c.now, 2 * duration)
                self.assertEqual(c.markets.balance("visitor"), 14)
                self.assertEqual(c.atlas.position("visitor"), home)
                self.assertEqual(c.harvest.lot("turn/shop/3/cargo/1").place, home)
                self.assertTrue(c.atlas.contains("harbour", home))

    def test_waiting_does_not_stop_another_person_buying_and_carrying_goods(self):
        c = harbour("ferry")
        self.assertEqual(wait(c, 12).reason, "complete")
        self.assertEqual(c.harvest.available("buns"), 6)
        self.assertEqual((c.markets.balance("wei"), c.markets.balance("su")), (0, 4))
        self.assertEqual(c.atlas.position("wei"), "market")
        c = self.replay(c)
        self.assertEqual(wait(c, 18, "sleep").reason, "complete")
        c = self.replay(c)
        self.assertEqual(c.atlas.position("wei"), "weir")
        parcel = c.harvest.lot("activity/bank-delivery/1")
        self.assertEqual((parcel.holder, parcel.place, parcel.quantity), ("wei", "weir", 2))
        self.assertEqual(c.harvest.available("activity/bank-breakfast/1"), 0)
        self.assertFalse(c.known("visitor", "bank-breach"))
        self.assertTrue(c.known("wei", "bank-breach"))

    def test_sold_out_stall_cannot_fulfil_an_offscreen_order(self):
        c = harbour("market")
        buy = Step(Clause("act", "Buy all eight buns."), Buy("bun-stall", "su", "buns", 8, 16))
        c.turns.plan("breakfast", "visitor", "Buy all eight.", (buy,), limits="Sixteen copper.")
        self.assertEqual(c.turns.run("breakfast").reason, "complete")
        self.assertEqual(wait(c, 30).reason, "complete")
        c = self.replay(c)
        self.assertEqual(c.markets.balance("wei"), 4)
        self.assertEqual(c.markets.balance("su"), 16)
        self.assertEqual(c.atlas.position("wei"), "market")
        self.assertEqual(c.background.history("bank-breakfast")[0].successes, 0)
        self.assertFalse(c.simulation.trace("bank-delivery"))

    def test_updated_news_from_the_watch_changes_the_buyers_plan(self):
        c = harbour("clinic")
        c.tell("wei", "bank-breach", "The night watch", "The relief crew sent them home.")
        c = self.replay(c)
        self.assertEqual(wait(c, 30).reason, "complete")
        self.assertEqual(c.harvest.available("buns"), 8)
        self.assertEqual(c.markets.balance("wei"), 4)
        self.assertFalse(c.simulation.trace("bank-delivery"))

    def test_closed_path_holds_the_parcel_at_the_original_stall(self):
        c = harbour("clinic")
        wait(c, 12)
        c.atlas.set_route_conditions("market-weir", closed=True, reason="High water.")
        self.assertEqual(wait(c, 18, "sleep").reason, "complete")
        c = self.replay(c)
        self.assertEqual(c.atlas.position("wei"), "market")
        self.assertEqual(c.harvest.available("activity/bank-breakfast/1"), 2)
        self.assertEqual(c.background.history("bank-delivery")[0].successes, 0)
