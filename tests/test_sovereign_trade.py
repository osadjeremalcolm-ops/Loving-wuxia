"""Finite workshop orders and licensed journeys between two national markets."""

from types import SimpleNamespace
import unittest

from living_wuxia import Body, Chronicle, Community, Person, Place, Route
from living_wuxia.sovereign_trade import commerce, offers, trade_view


def start():
    c = Chronicle()
    c.add_world("sky", reading=2000)
    c.atlas.add_place("inn", Place("sky", "Lamp Inn"))
    c.people.add_person("guest", Person("Guest"), Body("Human"), place="inn")
    return c


def country(c, key, parent=None, *, kind="kingdom"):
    p = "nation/" + key
    realm = SimpleNamespace(prefix=p, seed=key, name=key, kind=kind,
                            language="River speech", form="fox", freight_minutes=2880,
                            city=p + "/city", seat=p + "/seat",
                            metropolis=p + "/metropolis" if kind == "empire" else None)
    sites = tuple(site for site in (realm.city, realm.seat, realm.metropolis) if site)
    for site in sites:
        c.atlas.add_place(site, Place("sky", "Port of " + site))
    c.people.add_community(p + "/citizens", Community(key, places=sites), reason="City charter.")
    if parent:
        route = Route(parent.seat, realm.seat, duration=realm.freight_minutes, capacity=24,
                      requires=("freight-seal",))
        c.atlas.add_route(p + "/freight", route)
    commerce(c, realm, parent)
    return realm


class SovereignTradeTests(unittest.TestCase):
    def wait(self, c, minutes):
        c.intervals.begin(f"wait/{c.now}", "guest", c.reading("sky") + minutes,
                          activity="Read.", limits="Stay here.", interrupt_for="Visitors.")
        self.assertFalse(c.background.run().due)
        self.assertEqual(c.intervals.current().elapsed, minutes)
        c.intervals.end("Finish reading.")

    def reload(self, c):
        raw = c.dumps()
        restored = Chronicle.loads(raw)
        self.assertEqual(restored.dumps(), raw)
        return restored

    def test_urban_commissions_consume_real_stock_and_pay_only_on_delivery(self):
        c = start()
        realm = country(c, "White", kind="empire")
        sites = (realm.city, realm.seat, realm.metropolis)
        raw = c.dumps()
        other = start()
        country(other, "White", kind="empire")
        self.assertEqual(other.dumps(), raw)
        sales = [offers(c, realm, site)[0] for site in sites]
        self.assertEqual(len({sale.name for sale in sales}), len(sites))
        for site, sale in zip(sites, sales):
            view = trade_view(c, realm, site)
            self.assertIn(sale.name, view)
            self.assertIn(c.workshops.get(site + "/workshop").product, view)
            self.assertNotIn(realm.prefix, view)
        self.assertFalse(offers(c, realm, "inn"))
        self.assertFalse(trade_view(c, realm, "inn"))
        self.assertFalse(c.known("guest"))
        self.assertEqual(c.dumps(), raw)
        self.wait(c, 55)
        c = self.reload(c)
        for site, sale in zip(sites, sales):
            account = c.workshops.sale(site + "/commission")
            n = account.order.quantity
            self.assertEqual(account.paid, 0)
            self.assertEqual(c.markets.balance(sale.vendor), n * sale.price)
            self.assertEqual(c.harvest.available(sale.stock), sale.quantity - n)
            self.assertEqual(c.workshops.batch(f"activity/{site}/begin/1").blanks, n)
        self.wait(c, 350)
        c = self.reload(c)
        for site in sites:
            account = c.workshops.sale(site + "/commission")
            self.assertEqual(account.accepted, account.order.quantity)
            self.assertEqual(account.paid, account.accepted * account.order.price)
            self.assertEqual(c.markets.balance(account.order.buyer), 0)
            self.assertEqual(c.workshops.stock(account.shop), 0)
            self.assertEqual(c.markets.balance(site + "/maker"), account.paid + 1)

    def test_two_border_routes_compete_with_local_industry_for_one_batch(self):
        c = start()
        home = country(c, "Red")
        source, = offers(c, home, home.seat)
        east = country(c, "East", home, kind="dynasty")
        west = country(c, "West", home, kind="empire")
        starts = [offers(c, r, r.seat)[0] for r in (home, east, west)]
        self.assertEqual(len({offer.name for offer in starts}), 3)
        self.wait(c, east.freight_minutes + 90)
        c = self.reload(c)
        remaining = c.harvest.available(source.stock)
        made = c.workshops.sale(home.seat + "/commission").accepted
        exports = []
        for destination in (east, west):
            local, cargo = offers(c, destination, destination.seat)
            self.assertNotEqual(local.name, cargo.name)
            self.assertEqual(c.harvest.lot(cargo.stock).crop, source.stock)
            exports.append(cargo.quantity)
        self.assertGreater(made, 0)
        self.assertEqual(remaining + made + sum(exports), source.quantity)
        self.assertEqual(c.markets.balance(source.vendor), (made + sum(exports)) * source.price)

    def test_landed_imports_recover_duty_and_are_spendable_at_one_counter(self):
        c = start()
        home = country(c, "Red")
        realm = country(c, "Grey", home)
        source, = offers(c, home, home.seat)
        p = realm.prefix
        self.assertNotIn(source.name, trade_view(c, realm, realm.seat))
        self.wait(c, 12)
        c = self.reload(c)
        cargo = c.harvest.available(f"activity/{p}/load/1")
        self.assertGreater(cargo, 0)
        self.assertEqual(c.atlas.position(p + "/trader"), home.seat)
        self.assertEqual(c.markets.balance(source.vendor), source.price * cargo)
        self.assertEqual(c.markets.balance(p + "/court"), 0)
        self.wait(c, realm.freight_minutes - 12)
        self.assertEqual(len(offers(c, realm, realm.seat)), 1)
        self.wait(c, 16)
        c = self.reload(c)
        local, delivery = offers(c, realm, realm.seat)
        self.assertNotEqual(local.name, source.name)
        self.assertEqual(len(offers(c, realm, realm.city)), 1)
        self.assertFalse(offers(c, realm, home.seat))
        self.assertEqual((delivery.name, delivery.quantity), (source.name, cargo))
        self.assertEqual(c.markets.balance(p + "/court"), 3)
        self.assertEqual(c.atlas.position(delivery.vendor), realm.seat)
        self.assertEqual(c.harvest.lot(delivery.stock).crop, source.stock)
        self.assertEqual(c.commerce.account(delivery.stock).cost, source.price * cargo + 3)
        self.wait(c, 61)
        _, reviewed = offers(c, realm, realm.seat)
        self.assertEqual(reviewed.price, delivery.price - 1)
        c.atlas.locate("guest", realm.seat, reason="Visit the import scales.")
        c.markets.fund("guest", reviewed.price, "Savings.")
        c.markets.buy(reviewed.stall, "guest", reviewed.vendor, 1, stock=reviewed.stock, share="gift")
        c = self.reload(c)
        self.assertEqual(c.commerce.board(p + "/exchange").stock, cargo - 1)
        self.assertEqual(c.commerce.account(delivery.stock).receipts, reviewed.price)
        self.assertEqual(c.harvest.lot("gift").crop, source.stock)

    def test_check_before_trading_and_block_a_paid_load_on_a_changed_route(self):
        for before, closed in ((True, True), (True, False), (False, True), (False, False)):
            with self.subTest(before_purchase=before, closed=closed):
                c = start()
                home = country(c, "Red")
                realm = country(c, "Grey", home)
                p = realm.prefix
                if not before:
                    self.wait(c, 12)
                c.atlas.set_route_conditions(p + "/freight", closed=closed, delay=0 if closed else 60,
                                             reason="Flood.")
                self.wait(c, realm.freight_minutes + 50)
                c = self.reload(c)
                if before:
                    self.assertFalse(c.simulation.history(p + "/load"))
                else:
                    lot = c.harvest.lot(f"activity/{p}/load/1")
                    self.assertEqual((lot.place, lot.holder), (home.seat, p + "/trader"))
                    self.assertGreater(lot.quantity, 0)
                self.assertFalse(c.simulation.history(p + "/unpack"))
                self.assertEqual(c.atlas.position(p + "/trader"), home.seat)
                self.assertEqual(c.markets.balance(p + "/court"), 0)
                self.assertEqual(len(offers(c, realm, realm.seat)), 1)

    def test_player_cornering_supply_prevents_fabrication_and_exports(self):
        c = start()
        home = country(c, "Red")
        realm = country(c, "Grey", home)
        sale, = offers(c, home, home.seat)
        c.atlas.locate("guest", home.seat, reason="At the counter.")
        c.markets.fund("guest", sale.price * sale.quantity, "Savings.")
        c.markets.buy(sale.stall, "guest", sale.vendor, sale.quantity, stock=sale.stock, share="pack")
        self.wait(c, realm.freight_minutes + 60)
        c = self.reload(c)
        self.assertFalse(offers(c, home, home.seat))
        self.assertEqual(c.harvest.available("pack"), sale.quantity)
        self.assertTrue(c.workshops.overdue(home.seat + "/commission"))
        self.assertFalse(c.simulation.history(home.seat + "/begin"))
        self.assertEqual(c.workshops.sale(home.seat + "/commission").paid, 0)
        self.assertFalse(c.simulation.history(realm.prefix + "/haul"))
        self.assertEqual(len(offers(c, realm, realm.seat)), 1)
