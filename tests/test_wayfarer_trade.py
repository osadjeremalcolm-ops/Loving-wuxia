"""Finite sales, changing market information and a failed or completed import."""

from types import SimpleNamespace
import unittest

from living_wuxia import Body, Chronicle, Community, Person, Place, Route
from living_wuxia.wayfarer_trade import market, market_view, offers


def start():
    c = Chronicle()
    c.add_world("sky", reading=2135)
    c.atlas.add_place("inn", Place("sky", "The inn"))
    c.people.add_person("guest", Person("Guest"), Body("Human"), place="inn")
    return c


def add(c, key, parent=None, *, biome="forest", size="hamlet", minutes=12, seed=None):
    p = "reach/" + key
    land = SimpleNamespace(prefix=p, town=key, town_name="Ward " + key, language="Reed speech",
                           biome=biome, seed=seed or key, form="fox", size=size, minutes=minutes)
    c.atlas.add_place(key, Place("sky", land.town_name))
    c.people.add_community(p + "/locals", Community(land.town_name, places=(key,)), reason="Charter.")
    if parent:
        c.atlas.add_route(p + "/road", Route(parent.town, key, duration=minutes))
    market(c, land, parent)
    return land


class WayfarerTradeTests(unittest.TestCase):
    def reload(self, c):
        raw = c.dumps()
        copy = Chronicle.loads(raw)
        self.assertEqual(raw, copy.dumps())
        return copy

    def wait(self, c, minutes):
        c.intervals.begin(f"wait/{c.now}", "guest", c.reading("sky") + minutes,
                          activity="Read.", limits="Stay here.", interrupt_for="Visitors.")
        self.assertFalse(c.background.run().due)
        self.assertEqual(c.intervals.current().elapsed, minutes)
        c.intervals.end("Finish reading.")

    def test_repeatable_local_products_price_and_depth(self):
        names = set()
        for biome in ("orchard", "steppe", "tidal", "kiln", "heights", "forest", "river", "karst"):
            c = start()
            land = add(c, "near", biome=biome, seed="same")
            other = start()
            add(other, "near", biome=biome, seed="same")
            self.assertEqual(c.dumps(), other.dumps())
            far = add(c, "far", biome=biome, seed="same", minutes=30)
            big = add(c, "town", biome=biome, seed="same", size="town")
            local, = offers(c, land)
            distant, = offers(c, far)
            urban, = offers(c, big)
            self.assertEqual(local.name, distant.name)
            self.assertEqual(distant.price, local.price + 1)
            self.assertLess(urban.price, local.price)
            self.assertGreater(urban.quantity, local.quantity)
            self.assertEqual(c.now, 0)
            self.assertFalse(c.known("guest"))
            names.add(local.name)
        self.assertEqual(len(names), 8)

    def test_presence_and_scarcity_change_the_sale_and_the_local_workers_choice(self):
        c = start()
        place = add(c, "bank")
        lot, = offers(c, place)
        before = c.dumps()
        self.assertIn(lot.name, market_view(c, place))
        self.assertEqual(c.dumps(), before)
        c.atlas.locate(lot.vendor, "inn", reason="Fetching a new balance.")
        self.assertFalse(offers(c, place))
        c.atlas.locate(lot.vendor, place.town, reason="Back at the counter.")
        c.atlas.locate("guest", place.town, reason="Walk over.")
        c.markets.fund("guest", lot.price * lot.quantity, "Earnings.")
        c.markets.buy(lot.stall, "guest", lot.vendor, lot.quantity - 1, stock=lot.stock, share="pack")
        self.assertEqual(offers(c, place)[0].quantity, 1)
        self.wait(c, 80)
        c = self.reload(c)
        self.assertFalse(offers(c, place))
        self.assertNotIn(lot.name, market_view(c, place))
        self.assertEqual(c.markets.balance(lot.vendor), lot.price * lot.quantity)
        self.assertEqual(c.harvest.available("activity/reach/bank/local-order/1"), 1)
        self.assertEqual(c.markets.balance("guest"), lot.price)
        self.assertEqual(c.harvest.available("pack"), lot.quantity - 1)

    def test_delivery_carries_costs_and_units_and_review_tracks_remaining_inventory(self):
        c = start()
        parent = add(c, "port", biome="tidal", size="town")
        child = add(c, "step", parent, minutes=23)
        p = child.prefix
        exported, = offers(c, parent)
        self.assertNotIn(exported.name, market_view(c, child))
        self.wait(c, 10)
        c = self.reload(c)
        bought = c.harvest.available("activity/reach/step/load/1")
        self.assertGreater(bought, 0)
        self.assertEqual(c.markets.balance(exported.vendor), bought * exported.price)
        self.assertEqual(c.atlas.position(p + "/trader"), parent.town)
        self.assertEqual(c.markets.balance(p + "/council"), 0)
        self.assertEqual(len(offers(c, child)), 1)
        self.wait(c, 25)
        c = self.reload(c)
        local, imported = offers(c, child)
        self.assertNotEqual(local.name, exported.name)
        self.assertEqual((imported.name, imported.quantity), (exported.name, bought))
        self.assertEqual(c.atlas.position(imported.vendor), child.town)
        self.assertEqual(c.markets.balance(p + "/council"), 2)
        self.assertEqual(c.commerce.account(imported.stock).cost, bought * exported.price + 2)
        self.assertEqual(c.harvest.lot(imported.stock).crop, exported.stock)
        self.assertEqual(c.harvest.available("activity/reach/step/load/1"), 0)
        self.wait(c, 20)
        _, adjusted = offers(c, child)
        self.assertEqual(adjusted.price, imported.price - 1)
        c.atlas.locate("guest", child.town, reason="Enter the town.")
        c.markets.fund("guest", adjusted.price, "Trade purse.")
        c.markets.buy(adjusted.stall, "guest", adjusted.vendor, 1, stock=adjusted.stock, share="gift")
        c = self.reload(c)
        self.assertEqual(c.commerce.board(p + "/exchange").stock, bought - 1)
        self.assertEqual(c.commerce.account(adjusted.stock).receipts, adjusted.price)
        self.assertEqual(c.harvest.balance(exported.stock).fresh, exported.quantity)
        self.assertEqual(c.markets.balance(adjusted.vendor), 1 + adjusted.price)

    def test_blocked_road_strands_the_same_goods_without_a_fee_or_a_remote_sale(self):
        c = start()
        parent = add(c, "mill")
        town = add(c, "ford", parent)
        c.atlas.set_route_conditions(town.prefix + "/road", closed=True, reason="A broken wheel.")
        self.wait(c, 100)
        c = self.reload(c)
        parcel = c.harvest.lot("activity/reach/ford/load/1")
        self.assertEqual((parcel.place, parcel.holder), (parent.town, town.prefix + "/trader"))
        self.assertGreater(parcel.quantity, 0)
        self.assertEqual(c.markets.balance(town.prefix + "/council"), 0)
        self.assertFalse(c.simulation.history(town.prefix + "/unpack"))
        self.assertEqual(len(offers(c, town)), 1)

    def test_discovery_before_or_after_sellout_does_not_change_the_neighbouring_craft(self):
        scenes = set()
        for late in (True, False):
            c = start()
            origin = add(c, "mill")
            exported, = offers(c, origin)
            if not late:
                child = add(c, "hill", origin)
            c.atlas.locate("guest", origin.town, reason="At the counter.")
            c.markets.fund("guest", exported.price * exported.quantity, "Earnings.")
            c.markets.buy(exported.stall, "guest", exported.vendor, exported.quantity,
                          stock=exported.stock, share="last")
            if late:
                child = add(c, "hill", origin)
            self.wait(c, 80)
            c = self.reload(c)
            self.assertEqual(len(offers(c, child)), 1)
            self.assertEqual(c.harvest.available("last"), exported.quantity)
            self.assertEqual(c.markets.balance(child.prefix + "/council"), 0)
            scenes.add(market_view(c, child))
        self.assertEqual(len(scenes), 1)
