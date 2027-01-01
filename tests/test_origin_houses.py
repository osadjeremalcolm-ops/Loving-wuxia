"""Starting interests remain ordinary, changeable parts of a running Chronicle."""

import unittest

from living_wuxia import Chronicle, Community, Person, Place
from living_wuxia.origin_houses import COINS, STANDINGS, family, home
from living_wuxia.origin_peoples import KIN, body


def household(standing="common", origin="quince", people="human", *, ready=True):
    p = dict(name="Lan Ye", address="Lan", household="White Thread", origin=origin,
             language="Local speech", standing=standing, age=KIN[people].ages[-1][0],
             work="sorting tiles", coins=COINS[standing][0][0], people=people,
             appearance=KIN[people].appearances[-1])
    c = Chronicle()
    c.add_world("sky", reading=380)
    c.atlas.add_place("home", Place("sky", "Lantern Court"))
    c.people.add_community("locals", Community("Residents", places=("home",)),
                           reason="The local register.")
    family(c, p)
    c.people.add_person("player", Person(
        p["name"], homes=("home",), communities=("locals", "hearth"), households=("hearth",),
        languages=(p["language"],)), body(p), place="home")
    c.longevity.register("player", int(p["age"]), reason="Registered resident.")
    return c, home(c, "player", p) if ready else p


class OriginHouseTests(unittest.TestCase):
    def replay(self, c):
        state = c.dumps()
        other = Chronicle.loads(state)
        self.assertEqual(other.dumps(), state)
        return other

    def test_all_regions_and_standings_keep_kin_duties_and_authority_distinct(self):
        regions = {"quince": "fox", "crown": "eel", "roof": "ember", "tables": "crane",
                   "basin": "human", "grove": "sapling"}
        self.assertEqual(tuple(COINS), STANDINGS)
        roles, practices, kits = set(), set(), set()
        for standing in STANDINGS:
            choices = COINS[standing]
            self.assertEqual(len(dict(choices)), len(choices))
            self.assertTrue(all(v.isdecimal() and w > 0 for v, w in choices))
            for origin, people in regions.items():
                with self.subTest(origin=origin, standing=standing):
                    c, hearth = household(standing, origin, people)
                    c = self.replay(c)
                    self.assertEqual(c.now, 0)
                    self.assertIsNone(c.intervals.current())
                    self.assertFalse(c.scenes.history("player"))
                    self.assertFalse(c.requests.pending())
                    self.assertEqual({k.person for k in c.households.kin("hearth", "player")},
                                     {"elder", "housemate"})
                    self.assertEqual(c.network.contacts("player", incoming=True),
                                     ("elder", "housemate"))
                    for key, name in hearth.company:
                        self.assertEqual(c.atlas.position(key), "home")
                        self.assertEqual(c.people.person(key).name, name)
                        pair = c.network.pair("player", key, house="hearth")
                        self.assertEqual(len(pair.kin), 1)
                        self.assertFalse(pair.outward.standing)
                        self.assertIn(name, hearth.lines["Family"])
                    role, = c.institutions.roles("house-roll", "player")
                    self.assertFalse(role.powers)
                    self.assertEqual(role.duties, (hearth.lines["Home duties"],))
                    roles.add(role.role)
                    goal, = c.personality.goals("house-practice")
                    self.assertNotIn(goal.aim, str(hearth))
                    practices.add(goal.aim)
                    self.assertFalse(c.households.can_act("hearth", "treasury", "player"))
                    self.assertTrue(c.households.can_act("hearth", "treasury", "elder"))
                    self.assertGreater(c.markets.balance("hearth"), 0)
                    self.assertEqual(c.markets.balance("player"), int(choices[0][0]))
                    self.assertEqual(c.harvest.available("kit"), 2)
                    self.assertEqual(c.harvest.available("breakfast"), 1)
                    kits.add(c.harvest.crop("kit").name)
        self.assertEqual(len(kits), len(regions))
        self.assertEqual(len(roles), len(STANDINGS))
        self.assertEqual(len(practices), len(STANDINGS))

    def test_borrowing_a_tool_grants_no_sale_and_return_preserves_bench_access(self):
        c, _ = household()
        self.assertFalse(c.markets.entries("player"))
        self.assertTrue(c.households.can_act("hearth", "use the repair bench", "player",
                                            place="home"))
        self.assertEqual(c.keeping.current("house-tool").before, 720)
        c.markets.fund("housemate", 2, "Spare money.")
        before = c.dumps()
        with self.assertRaises(ValueError):
            c.markets.sell("house-tool", "player", "housemate", 2, "Attempted sale.")
        self.assertEqual(before, c.dumps())
        c.keeping.restore("house-tool", "player", "elder", evidence="Returned in good order.")
        c = self.replay(c)
        self.assertEqual(c.markets.ware("house-tool").holder, "elder")
        self.assertTrue(c.households.can_act("hearth", "use the repair bench", "player"))

    def test_sample_can_be_sold_and_owner_keeps_the_price(self):
        c, _ = household("merchant", "roof", "ember")
        coins = c.markets.balance("player")
        c.markets.fund("housemate", 4, "Own earnings.")
        c.markets.sell("sample", "player", "housemate", 3, "Agreed price.")
        c = self.replay(c)
        self.assertEqual(c.markets.balance("player"), coins + 3)
        self.assertEqual(c.markets.ware("sample").owner, "housemate")
        self.assertIsNone(c.harvest.crop("breakfast").shelf_life)
        self.assertIn("charcoal", c.harvest.crop("breakfast").name)

    def test_branch_debt_is_owed_by_the_house_and_survives_redistribution(self):
        c, _ = household("noble")
        self.assertEqual(c.markets.ware("seal").owner, "elder")
        self.assertEqual(c.households.unpaid("hearth"), ("lamp-oil",))
        c.households.divide("hearth", {"treasury": None}, evidence="A disputed appointment.")
        c.intervals.begin("wait", "player", 399, activity="Stay by the lamps.",
                          limits="Nineteen minutes.", interrupt_for="Immediate danger.")
        c.background.run()
        c = self.replay(c)
        self.assertEqual(c.households.claim("lamp-oil").remaining, 2)
        self.assertEqual(c.harvest.available("pressing"), 3)
        self.assertEqual(c.households.claim("lamp-oil").creditor, "housemate")
        self.assertEqual(c.markets.balance("player"), int(COINS["noble"][0][0]))

    def test_elder_can_pay_the_branch_debt_with_the_promised_oil(self):
        c, _ = household("noble")
        c.intervals.begin("wait", "player", 399, activity="Stay by the lamps.",
                          limits="Nineteen minutes.", interrupt_for="Immediate danger.")
        c.background.run()
        c = self.replay(c)
        self.assertFalse(c.households.unpaid("hearth"))
        payment, = c.households.claim("lamp-oil").payments
        self.assertEqual(c.harvest.lot(payment.receipt).holder, "housemate")
        self.assertEqual(c.harvest.available(payment.receipt), 2)
        self.assertEqual(c.harvest.available("pressing"), 1)

    def test_sect_residence_leaves_a_real_trial_and_a_voluntary_offer(self):
        c, _ = household("sect")
        self.assertFalse(c.institutions.members("house-roll", "disciple"))
        self.assertEqual(c.admissions.vacancies("outer-seat"), 1)
        with self.assertRaises(ValueError):
            c.institutions.grant("house-roll", "player", "disciple", by="elder", reason="Kin.")
        offer = c.admissions.invite("trial", "outer-seat", "player", by="elder")
        with self.assertRaises(ValueError):
            c.admissions.decide("trial", "appoint", by="elder", reason="Before trial.")
        c.admissions.assess("bell-test", "player", by="elder", evidence="Public showing.",
                            credit=c.admissions.missing("bell-test", "player"),
                            reason="Both signals correct.")
        with self.assertRaises(ValueError):
            c.admissions.decide("trial", "appoint", by="elder", reason="Before consent.")
        c.social.answer(offer.proposal, "player", "accept")
        c.admissions.decide("trial", "appoint", by="elder", reason="Passed and accepted.")
        c = self.replay(c)
        self.assertEqual(c.admissions.vacancies("outer-seat"), 0)
        self.assertEqual(c.institutions.members("house-roll", "disciple"), {"player"})

    def test_extra_travel_rations_keep_while_an_eel_breakfast_spoils(self):
        c, _ = household("wild", "crown", "eel")
        c.harvest.use("trail-store", 1, reason="A share for the road.")
        c.advance(91)
        c = self.replay(c)
        self.assertEqual(c.harvest.available("breakfast"), 0)
        self.assertEqual(c.harvest.available("trail-store"), 2)

    def test_sibling_pursues_own_work_in_authorised_time(self):
        c, _ = household("wild", "grove", "sapling")
        self.assertFalse(c.training.history("house-craft"))
        c.intervals.begin("watch", "player", 390, activity="Rest at home.",
                          limits="Ten minutes.", interrupt_for="Immediate danger.")
        c.background.run()
        c = self.replay(c)
        self.assertEqual(len(c.training.history("house-craft")), 1)
        self.assertEqual(c.training.get("house-craft").person, "housemate")
        self.assertFalse(c.social.history("player", "elder"))

    def test_bad_starting_money_does_not_create_relatives_or_items(self):
        c, p = household(ready=False)
        before = c.dumps()
        with self.assertRaises(ValueError):
            home(c, "player", dict(p, coins="-1"))
        self.assertEqual(c.dumps(), before)
