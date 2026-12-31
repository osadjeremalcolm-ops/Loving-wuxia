"""Production, imperfect delivery and actual payment stay separate."""

import json
import unittest
from dataclasses import replace
from fractions import Fraction

from living_wuxia.borrowed_note import borrowed_note, sing_at_dawn
from living_wuxia.chronicle import Chronicle
from living_wuxia.dawn_basket import DAY, NOTE, dawn_basket, first_load, last_six, second_load
from living_wuxia.gates import Gate
from living_wuxia.harvest import Crop
from living_wuxia.lamp_yard import WEEK, lamp_week, lamp_yard
from living_wuxia.routes import Passage


class WorkshopTests(unittest.TestCase):
    def replay(self, c):
        data = c.dumps()
        other = Chronicle.loads(data)
        self.assertEqual(data, other.dumps())
        return other

    def reject(self, c, fn, *args, **kwargs):
        before = c.dumps()
        with self.assertRaises(ValueError):
            fn(*args, **kwargs)
        self.assertEqual(c.dumps(), before)

    def test_investment_and_a_real_wage_not_an_automatic_sale(self):
        c = lamp_yard()
        w = c.workshops
        stake, = w.investments("lamps")
        self.assertEqual(c.markets.balance("partner"), 0)
        self.reject(c, w.invest, "lamps", stake)
        self.assertEqual(w.get("lamps").capacity, 6)
        self.assertEqual(lamp_week(c, second=True).paid, 400)
        self.assertEqual(w.get("lamps").capacity, 10)
        self.assertEqual(w.stock("lamps"), 2)
        self.assertEqual(w.blanks("lamps"), 2)
        self.assertEqual(c.markets.balance("yard"), 460)
        self.assertEqual(c.markets.balance("tuner"), 20)
        self.reject(c, w.send, "more", "clerks", "reed", 2, reason="Offer extras.")
        self.assertEqual(self.replay(c).workshops.stock("lamps"), 2)

    def test_waste_at_different_stages_consumes_different_work(self):
        c = lamp_yard()
        line = c.workshops.get("lamps")
        self.assertEqual(line.duration(10, losses=(("glaze", 5),)), WEEK)
        self.assertEqual(line.duration(10, losses=(("tune", 5),)), WEEK * Fraction(10, 6))
        for losses in ((("cast", 6), ("tune", 5)), (("polish", 2),), (("cast", True),),
                       (("cast", 1), ("cast", 1)), (("glaze", -1),)):
            self.reject(c, line.duration, 10, losses=losses)
        self.assertEqual(lamp_week(c, bad_firing=True).accepted, 5)
        self.assertEqual(self.replay(c).workshops.batch("reed").losses, (("glaze", 5),))

    def test_a_line_cannot_double_spend_blanks_or_its_time(self):
        c = lamp_yard()
        w = c.workshops
        self.reject(c, w.start, "trial", "lamps", 13, reason="Short one blank.")
        w.start("first", "lamps", 6, reason="A week's work.")
        self.reject(c, w.start, "next", "lamps", 1, reason="No time.")
        self.reject(c, w.retool, "lamps", (("tune", 12),), means="Ru", reason="Too late.")
        c.advance(WEEK - Fraction(1, 2))
        self.reject(c, w.finish, "first", finding="Still tuning.")
        c.advance(Fraction(1, 2))
        w.finish("first", finding="One note.")
        self.reject(c, w.finish, "first", finding="Double count.")
        self.assertEqual(self.replay(c).workshops.blanks("lamps"), 6)

    def test_storage_and_actual_use_limit_a_new_firing(self):
        c = dawn_basket()
        w = c.workshops
        w.start("full", "cups", 12, reason="Three days.")
        c.advance(DAY)
        w.finish("full", finding="Full shelf.")
        w.start("extra", "cups", 6, reason="Half a coastal day.")
        c.advance(DAY // 2)
        self.reject(c, w.finish, "extra", finding="Nowhere to put them.")
        self.reject(c, w.remove, "full", 13, reason="Too many.")
        w.remove("full", 6, reason="Six are given to the taster's guild.")
        w.finish("extra", finding="Enough room.")
        self.assertEqual(self.replay(c).workshops.stock("cups"), 12)

    def test_counted_local_input_cannot_also_be_sold(self):
        c = lamp_yard()
        h, w = c.harvest, c.workshops
        h.reap("cores", Crop("Reed cores", "blank", "floor", "partner", 2, 3,
                              "Mo", "The weavers", "Mo", "Two reeds", "Mo dries them."))
        w.supply("lamps", 5, source="Tie the bodies.", lot="cores")
        self.reject(c, w.supply, "lamps", 2, source="Overdraw.", lot="cores")
        self.assertEqual(h.available("cores"), 1)
        self.assertEqual(h.balance("cores").used, 5)
        restored = self.replay(c)
        self.assertEqual(restored.harvest.available("cores"), 1)
        self.assertEqual(restored.workshops.blanks("lamps"), 17)

    def test_eighteen_cups_in_two_baskets_with_existing_gate_users(self):
        c = dawn_basket()
        first_load(c)
        self.assertEqual(c.workshops.stock("cups"), 3)
        self.assertEqual(c.gates.preview("basket", "cargo", 1, unit="cup").entry, 2 * DAY)
        last_six(c)
        self.assertEqual((c.reading("kiln"), c.reading("coast")), (6480, 2160))
        self.reject(c, second_load, c)
        c.advance(720)
        second_load(c)
        w = c.workshops
        self.assertEqual(w.stock("cups"), 0)
        self.assertEqual(w.sale("tea").owed, 360)
        self.assertEqual([x.units for x in c.gates.history("basket")], [3, 9, 3, 3, 6])
        w.collect("tea", 250, reason="An endorsed draft")
        self.reject(c, w.collect, "tea", 111, reason="One too many.")
        w.collect("tea", 110, reason="Pay the balance.")
        self.assertEqual(self.replay(c).markets.balance("host"), 0)

    def test_a_closed_gate_strands_a_firing_not_the_previous_sale(self):
        c = dawn_basket()
        first_load(c)
        last_six(c)
        c.gates.close("basket", reason="The crane hinge breaks.")
        c.advance(720)
        self.assertFalse(c.workshops.overdue("tea"))
        self.reject(c, second_load, c)
        c.advance(1)
        self.assertTrue(c.workshops.overdue("tea"))
        self.assertEqual(c.workshops.stock("cups"), 9)
        self.assertEqual(self.replay(c).workshops.sale("tea").owed, 180)

    def test_a_rate_change_affects_only_the_remaining_work(self):
        c = dawn_basket()
        w = c.workshops
        w.start("slow", "cups", 4, reason="One kiln day.")
        c.advance(240)
        c.change_rate("kiln", 1, "The wheel stalls.")
        c.advance(719)
        self.reject(c, w.finish, "slow", finding="Still soft.")
        c.advance(1)
        w.finish("slow", finding="Firm.")
        self.assertEqual(self.replay(c).workshops.batch("slow").finished, DAY)
        self.assertEqual(c.now, 960)

    def test_a_song_can_fade_while_the_cup_remains_sound(self):
        c = borrowed_note()
        w = c.workshops
        self.assertEqual(w.property_of("first"), "")
        self.assertEqual(w.property_of("last"), NOTE)
        c.advance(DAY // 2)
        self.assertEqual(w.property_of("last"), "")
        self.reject(c, w.send, "old", "tea", "first", 3, reason="No song.", gate="basket")
        self.assertEqual(w.stock("cups"), 9)
        self.assertEqual(self.replay(c).workshops.sale("tea").accepted, 9)

    def test_a_willing_singer_must_be_present_and_paid(self):
        c = borrowed_note()
        w = c.workshops
        c.people.set_state("singer", "ended", reason="Su flies apart in a cloud of ash.")
        self.reject(c, w.treat, "first", "cold", effect=NOTE, life=DAY, reason="Nobody home.")
        c = borrowed_note()
        c.markets.pay("potter", "coal", 12, "The winter load")
        self.reject(c, c.workshops.treat, "first", "cold", effect=NOTE, life=DAY,
                    reason="No copper.")
        self.assertEqual(c.markets.balance("singer"), 0)
        c = borrowed_note()
        sing_at_dawn(c)
        self.assertEqual(c.markets.balance("singer"), 9)
        second_load(c)
        self.assertEqual(self.replay(c).workshops.sale("tea").accepted, 18)

    def test_reference_transit_and_local_receiving_shelf_age_the_note_once(self):
        c = dawn_basket(song=True)
        w = c.workshops
        c.link("slow", Passage("kiln", "coast", transit_duration=7))
        c.gates.open("slow", Gate("oven", "tea", ("cargo",), 4, "cup"), reason="A slow stair.")
        w.start("fragile", "cups", 4, reason="A brief song.")
        c.advance(480)
        w.finish("fragile", finding="One breath.", effect=NOTE, life=12)
        self.reject(c, w.send, "fast", "tea", "fragile", 4, reason="No road.")
        cargo = w.send("slow", "tea", "fragile", 4, reason="Down the stairs.", gate="slow",
                       loss=1)
        self.assertEqual(cargo.expires - c.reading("coast"), 5)
        self.assertEqual(w.sale("tea").pending, 3)
        self.reject(c, w.collect, "tea", 20, reason="Too early.")
        c.change_rate("coast", 2, "A second sun.")
        c.advance(Fraction(5, 2))
        self.reject(c, w.inspect, "slow", 3, judgement="Sound lost.")
        w.inspect("slow", 0, judgement="Keep the plain cups in the return box.")
        self.assertEqual(w.sale("tea").unshipped, 18)
        self.reject(c, w.inspect, "slow", 0, judgement="Already returned.")
        self.assertEqual(self.replay(c).workshops.stock("cups"), 0)

    def test_partial_refusal_and_loss_leave_only_the_right_demand(self):
        c = lamp_yard()
        w = c.workshops
        w.start("six", "lamps", 6, reason="First week.")
        c.advance(WEEK)
        w.finish("six", finding="Six built.")
        w.send("first", "clerks", "six", 6, loss=1, reason="One fell.")
        self.reject(c, w.inspect, "first", 6, judgement="One missing.")
        w.inspect("first", 4, judgement="The fifth visible lamp whistles. Keep it for scrap.")
        self.assertEqual(w.sale("clerks").unshipped, 4)
        c.markets.pay("buyer", "crew", 300, "Other costs.")
        self.reject(c, w.collect, "clerks", 200, reason="Short on funds.")
        self.assertEqual(self.replay(c).workshops.sale("clerks").owed, 200)

    def test_journal_rejects_counterfeit_costs_and_elapsed_time(self):
        c = lamp_yard()
        lamp_week(c)
        journal = json.loads(c.dumps())
        for event in journal["events"]:
            if event[:2] == ["workshop", "open"]:
                event[3]["interval"] = WEEK
        self.reject(c, Chronicle.loads, json.dumps(journal))
        journal = json.loads(c.dumps())
        journal["events"] = [e for e in journal["events"] if e[0] != "advance"]
        self.reject(c, Chronicle.loads, json.dumps(journal))
        line = c.workshops.get("lamps")
        self.reject(c, replace, line, stages=(("A", 1), (" A ", 1)))
        self.reject(c, replace, line, storage=False)
