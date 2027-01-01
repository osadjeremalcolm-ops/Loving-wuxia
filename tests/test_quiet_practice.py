"""Meditation spends actual time, source material and disposable copper."""

from fractions import Fraction
from unittest import TestCase

from living_wuxia import Chronicle, new_campaign
from living_wuxia.quiet_practice import quiet_guide, quiet_quote, quiet_step
from living_wuxia.reserves import Reserve


def start(coins=8, training="adept"):
    c = new_campaign(origin="crown", choices=dict(people="eel", coins=coins, standing="merchant",
                                                 training=training), seed=4)
    c.exploration.go("low", seed="kelp")
    return c


def arrive(c, *ways):
    for way in ways:
        c.exploration.go(way)
    return c


def pause(c):
    c.scenes.pause("player", "The reeds stir.", location="By the screen")


class MeditationTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.surveyed = arrive(start(), "wild", "survey").dumps()
        cls.inn = arrive(start(), "city", "streets", "inn").dumps()

    def refuse(self, c, option=""):
        raw = c.dumps()
        with self.assertRaises(ValueError):
            c.exploration.go("meditate", option=option)
        self.assertEqual(c.dumps(), raw)

    def test_shared_spring_consumes_only_flow_delivered_during_this_watch(self):
        c = Chronicle.loads(self.surveyed)
        vein = c.exploration.history()[0].prefix + "/vein"
        prior, now = c.atlas.delivered(vein)["spring"], c.now
        old = c.reserves.get("player", "stamina").amount
        self.assertEqual(quiet_quote(c, "player").price, 0)
        self.assertIn("45 min", next(quiet_guide(c, "player")))
        self.assertEqual(self.surveyed, c.dumps())
        c.exploration.go("meditate")
        self.assertEqual(c.now - now, 45)
        self.assertEqual(c.reserves.get("player", "stamina").amount, old - 2)
        self.assertEqual(c.ecology._spent[vein, "spring"], ((prior, prior + 2),))
        row = c.reserves.history("player", "qi")[-1]
        self.assertEqual((row.delta, row.consumed, row.reserve.amount), (1, 2, 3))
        self.assertEqual(c.reserves.remaining("player", row.lot), 0)
        self.assertEqual(c.markets.balance("player"), 8)
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())
        self.refuse(c)

    def test_old_water_or_other_peoples_access_is_insufficient(self):
        c = arrive(start(), "wild")
        self.refuse(c)
        c.exploration.go("survey")
        self.refuse(c, "room")
        self.refuse(c, "shortcut")
        vein = c.exploration.history()[0].prefix + "/vein"
        self.assertGreater(c.atlas.delivered(vein)["spring"], 2)
        c.atlas.set_draw(vein, {}, reason="The sluice is closed.")
        pause(c)
        self.refuse(c)

    def test_aid_cannot_substitute_for_personal_attainment_or_unseal_it(self):
        c = arrive(start(training="teacher"), "wild", "survey")
        c.reserves.set("player", "qi", Reserve(0, 3, 1), reason="Loaned vessel.")
        c.progression.influence("loan", "player", "aid", ("gather and retain qi",), source="Rod.")
        pause(c)
        self.refuse(c)
        c = Chronicle.loads(self.surveyed)
        c.progression.influence("knot", "player", "seal", ("gather and retain qi",), source="Knot.")
        pause(c)
        self.refuse(c)

    def test_room_uses_one_real_cone_and_transfers_each_fee_once(self):
        c = Chronicle.loads(self.inn)
        q = quiet_quote(c, "player", "room")
        self.assertEqual((q.price, q.wage, q.shifts, q.cones), (2, 4, Fraction(1, 2), 4))
        self.assertTrue(q.affordable)
        self.assertEqual(self.inn, c.dumps())
        start_time = c.now
        old = c.reserves.get("player", "stamina").amount
        stock = c.atlas.position("player") + "/reed-dew"
        for n in range(1, 5):
            c.exploration.go("meditate", option="room")
            self.assertEqual(c.markets.balance("player"), 8 - 2 * n)
            self.assertEqual(c.markets.balance(q.provider), 2 * n)
            self.assertEqual(c.harvest.balance(stock).used, n)
            self.assertEqual(c.reserves.get("player", "stamina").amount, old - n)
            self.assertEqual(c.reserves.get("player", "qi").amount, 3)
            self.assertEqual(c.now, start_time + 15 * n)
            c.reserves.spend("player", {"qi": 1}, reason="Ring a bell.")
            pause(c)
            c = Chronicle.loads(c.dumps())
        c.markets.fund("player", 10, "New wages.")
        pause(c)
        self.refuse(c, "room")

    def test_insufficient_means_or_stamina_rejected_before_start(self):
        c = Chronicle.loads(self.inn)
        c.markets.pay("player", "other", 7, "Shipping fees.")
        pause(c)
        self.assertFalse(quiet_quote(c, "player", "room").affordable)
        self.refuse(c, "room")
        c = Chronicle.loads(self.surveyed)
        while c.reserves.get("player", "stamina").amount >= 2:
            c.reserves.spend("player", {"stamina": 2}, reason="Tread the wheel.")
        pause(c)
        self.refuse(c)

    def test_interrupt_restores_once_and_charges_only_completed_work(self):
        c = Chronicle.loads(self.inn)
        old = c.reserves.get("player", "stamina").amount
        c.continuity.remember("stove", after=5)
        c.exploration.go("meditate", option="room")
        self.assertTrue(c.turns.current())
        self.assertEqual(c.reserves.get("player", "stamina").amount, old - Fraction(1, 3))
        self.assertEqual(c.reserves.get("player", "qi").amount, 2)
        self.assertEqual(c.markets.balance("player"), 8)
        self.assertNotIn(c.atlas.position("player") + "/reed-dew", c.harvest._history)
        c = Chronicle.loads(c.dumps())
        c.requests.play_on()
        self.assertEqual(c.reserves.get("player", "qi").amount, 3)
        self.assertEqual(c.markets.balance("player"), 6)
        self.assertEqual(c.reserves.get("player", "stamina").amount, old - 1)
        self.assertEqual(c.dumps(), Chronicle.loads(c.dumps()).dumps())

    def test_full_price_of_last_fraction_and_no_second_return(self):
        c = Chronicle.loads(self.surveyed)
        c.reserves.recover("player", "qi", Fraction(2, 3), reason="Residual warmth.")
        pause(c)
        step = quiet_step(c, "player")
        self.assertEqual(type(step).read(step.record()), step)
        c.exploration.go("meditate")
        row = c.reserves.history("player", "qi")[-1]
        self.assertEqual((row.delta, row.consumed, row.reserve.amount), (Fraction(1, 3), 2, 3))
        self.refuse(c)

    def test_live_commitments_survive_the_quote_and_block_payment(self):
        from living_wuxia.districts import PublicFund

        c = Chronicle.loads(self.inn)
        c.districts.open("player", PublicFund(c.atlas.position("player"), "player"))
        c.districts.commit("dock", "player", "crew", "Repair the quay", 7, authority="Crew charter.")
        pause(c)
        offer = quiet_quote(c, "player", "room")
        self.assertEqual((c.markets.balance("player"), offer.spendable), (8, 1))
        self.assertFalse(offer.affordable)
        self.refuse(c, "room")

    def test_shuttered_inn_on_resume_never_charges_for_unfinished_meditation(self):
        from dataclasses import replace

        c = Chronicle.loads(self.inn)
        c.continuity.remember("kettle", after=5)
        c.exploration.go("meditate", option="room")
        c = Chronicle.loads(c.dumps())
        key = c.urban.history()[0].prefix + "/bed"
        service = c.services.quote(key).service
        c.services.set(key, replace(service, capacity=0), reason="A roof beam falls.")
        stop = c.now
        c.requests.play_on()
        self.assertEqual(c.now, stop)
        self.assertEqual(c.markets.balance("player"), 8)
        self.assertEqual(c.reserves.get("player", "qi").amount, 2)
        self.assertTrue(c.turns.current())
        self.assertNotIn(c.atlas.position("player") + "/reed-dew", c.harvest._history)

    def test_cannot_strip_the_pace_from_a_player_instruction(self):
        from dataclasses import replace

        c = Chronicle.loads(self.surveyed)
        step = quiet_step(c, "player")
        with self.assertRaises(ValueError):
            step = replace(step, paces=())
            c.turns.plan("evade", "player", "Use the spring.", (step,), limits="Only this step.")
        self.assertEqual(c.dumps(), self.surveyed)
