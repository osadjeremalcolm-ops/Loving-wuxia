"""Phase XIV. Tests use rolls, duties and physical stores rather than combat scores."""

from dataclasses import replace
from fractions import Fraction
import json
import unittest

from living_wuxia.chronicle import Chronicle
from living_wuxia.empty_shelf import empty_shelf, open_sleeve
from living_wuxia.folded_pavilion import cross, folded_pavilion, western_cover
from living_wuxia.forces import Standing
from living_wuxia.hanging_lake import DAY, extra_draw, hanging_lake, take_terrace
from living_wuxia.harvest import Store
from living_wuxia.night_wagons import night_wagons, share_supper
from living_wuxia.routines import Routine
from living_wuxia.willow_roll import bring_news, stragglers, willow_roll
from living_wuxia.winter_roads import crossings, winter_roads


class ForcesTests(unittest.TestCase):
    def resume(self, c):
        text = c.dumps()
        other = Chronicle.loads(text)
        self.assertEqual(other.dumps(), text)
        return other

    def test_muster_and_supper(self):
        c = night_wagons()
        f = c.forces
        t = f.tally("pines")
        self.assertEqual((t.promised, t.joined, t.present, t.ready), (100, 80, 80, 62))
        self.assertEqual(len(f.present("pines", "steps", ready=True)), 62)
        self.assertEqual(f.portions("pines", "cakes"), (80, 9))
        self.assertEqual(f.portions("pines", "cakes", others=10), (90, 8))
        share_supper(c)
        c = self.resume(c)
        self.assertEqual(c.harvest.balance("cakes").used, 90)
        self.assertEqual(c.forces.portions("pines", "cakes", others=10), (90, 7))
        with self.assertRaises(ValueError):
            share_supper(c)

    def test_cannot_spend_unavailable_or_imaginary_stock(self):
        c = night_wagons()
        before = c.dumps()
        for days in (0, True, 10, 1.5):
            with self.assertRaises(ValueError):
                c.forces.issue("pines", "cakes", days, reason="A full issue.")
        self.assertEqual(before, c.dumps())
        c.harvest.set_store("chest", Store("steps", "Dry"), reason="Found the key.")
        c.harvest.stow("cakes", "chest", reason="Into the chest.")
        c.harvest.set_store("chest", Store("steps", "Dry", locked=True), reason="The key snaps.")
        self.assertEqual(c.forces.portions("pines", "cakes"), (80, 0))
        with self.assertRaises(ValueError):
            share_supper(c)
        self.assertEqual(c.harvest.balance("cakes").used, 0)

    def test_no_duplicate_arrivals_or_partial_batch_mutation(self):
        c = willow_roll()
        f = c.forces
        f.commission("relief", f.command("escort"), promised=4)
        before = c.dumps()
        for group in ((), ("a", "a"), ("other", "willow3"), ("willow65",)):
            with self.assertRaises(ValueError):
                f.muster("relief", group, "ford", reason="A relief party")
        with self.assertRaises(ValueError):
            f.account("escort", ("willow12", "willow65"), Standing("missing"), evidence="Rumour")
        self.assertEqual(before, c.dumps())
        self.assertEqual(f.roll("escort")["willow12"].state, "present")
        f.account("escort", ["willow12"], Standing("discharged"), evidence="Family leave")
        f.muster("relief", ["willow12"], "ford", reason="A new contract")
        with self.assertRaises(ValueError):
            f.account("escort", ["willow12"], Standing("present", "ford"), evidence="Old roster")
        self.assertEqual(self.resume(c).forces.tally("escort").discharged, 1)

    def test_injury_and_captivity_overlap(self):
        c = willow_roll()
        t = c.forces.tally("escort")
        self.assertEqual((t.present, t.hurt_here, t.ready, t.captive, t.hurt_captive,
                          t.dead, t.missing), (50, 8, 42, 12, 3, 6, 12))
        stragglers(c)
        c = self.resume(c)
        t = c.forces.tally("escort")
        self.assertEqual((t.present, t.hurt_here, t.missing), (55, 9, 7))
        trail = c.forces.trail("escort", "willow73")
        self.assertEqual([r.standing.state for r in trail], ["present", "missing", "present"])
        self.assertEqual(trail[-1].when, c.now)
        self.assertIn("linen", trail[-1].evidence)
        self.assertEqual(len(c.forces.trail("escort", "willow74")), 2)
        self.assertEqual(t.present + t.captive + t.dead + t.missing, 80)
        self.assertEqual(len(c.known("baker", "brother")), 1)
        bring_news(c)
        self.assertEqual(len(c.known("baker", "brother")), 2)
        self.assertEqual(self.resume(c).forces.tally("escort"), t)

    def test_suitable_duty_for_a_returning_prisoner(self):
        c = willow_roll()
        row = c.forces.roll("escort")["willow53"]
        c.forces.account("escort", ["willow53"], replace(row, state="present", place="ford"),
                         evidence="Released to tend the ovens.")
        t = c.forces.tally("escort")
        self.assertEqual((t.captive, t.hurt_captive, t.hurt_here, t.ready), (11, 2, 9, 43))
        for args in (("missing", "ford"), ("present",), ("wounded",)):
            with self.assertRaises(ValueError):
                Standing(*args)

    def test_opening_schedule_and_reported_help(self):
        c = folded_pavilion()
        before = c.dumps()
        self.assertEqual(western_cover(c, shoes=True).gap, 60)
        plan = western_cover(c)
        self.assertEqual((plan.packed, plan.departure, plan.arrival, plan.ready, plan.gap),
                         (210, 240, 300, 330, 90))
        self.assertEqual(western_cover(c, request=211).departure, 300)
        self.assertEqual(c.dumps(), before)
        with self.assertRaises(ValueError):
            cross(c, willing=False)
        self.assertEqual(c.dumps(), before)
        reports = c.known("porter")
        shift = cross(c, willing=True)
        self.assertEqual((c.now, shift.since, c.atlas.position("keeper")), (330, 330, "west"))
        self.assertEqual(self.resume(c).known("porter"), reports)
        with self.assertRaises(ValueError):
            western_cover(c)

    def test_authority_recovery_and_exact_clock(self):
        c = folded_pavilion()
        c.advance(120)
        with self.assertRaises(ValueError):
            c.forces.release("keeper", by="West watch", reason="A new offer")
        c.forces.release("keeper", by="East watch", reason="The other roof arrives.")
        self.assertEqual(western_cover(c).gap, 30)
        cross(c, willing=True)
        c.advance(420 - c.now)
        args = dict(authority="West watch", until=500, willing=True)
        with self.assertRaises(ValueError):
            c.forces.engage("keeper", "Spread it again.", **args)
        c.advance(60)
        c.forces.engage("keeper", "Spread it again.", **args)
        self.assertEqual(len(self.resume(c).forces.duties("keeper")), 3)

    def test_live_limits_and_clock_change(self):
        c = folded_pavilion()
        c.change_rate("mountain", 2, "The peak comes adrift.")
        self.assertEqual(western_cover(c).ready, 270)
        c.atlas.set_route_conditions("lift", delay=3, reason="Lunch")
        self.assertEqual(western_cover(c).ready, 270 + Fraction(3, 2))
        c.atlas.set_budget("keeper", "basket", 60, reason="Vertigo")
        self.assertIsNone(western_cover(c))
        c.atlas.set_route_conditions("lift", closed=True, reason="Wind")
        self.assertIsNone(western_cover(c))
        self.assertIsNone(c.forces.forecast("keeper", "ridge", request=0, needed=1, pack=0,
                                             deploy=0))
        c.people.set_state("keeper", "dormant", reason="Cold")
        with self.assertRaises(ValueError):
            western_cover(c, shoes=True)

    def test_roster_and_service_conflict_both_ways(self):
        c = winter_roads()
        shift = crossings(c)[0]
        team = c.rosters.preview("court", [shift]).allocations[0]
        c.rosters.book("court", team, by="steward", reason="Tonight")
        who = team.workers[0]
        args = dict(until=120, willing=True, authority="Steward")
        with self.assertRaises(ValueError):
            c.forces.engage(who, "Hold the gate.", **args)
        c.rosters.release(shift.name, by="steward", reason="East gate falls.")
        c.forces.engage(who, "Hold the gate.", **args)
        self.assertNotIn(who, c.rosters.options("court", replace(shift, name="next"))[0])
        self.resume(c)

    def test_calendar_blocks_transit_and_service(self):
        c = folded_pavilion()
        c.calendar.add("promise", Routine("mountain", "Carry the sick", 280, 60,
                                          participants=("keeper",)))
        self.assertIsNone(western_cover(c))
        c.advance(180)
        with self.assertRaises(ValueError):
            c.forces.engage("keeper", "Stay here.", until=300, willing=True, authority="Watch")

    def test_late_booking_checked_before_leaving_east(self):
        c = folded_pavilion()
        c.calendar.add("promise", Routine("mountain", "Cold bath", 460, 15,
                                          participants=("keeper",)))
        self.assertEqual(western_cover(c).ready, 330)
        before = c.dumps()
        with self.assertRaises(ValueError):
            cross(c, willing=True)
        self.assertEqual(c.dumps(), before)

    def test_duty_on_a_second_clock_and_immediate_release(self):
        c = folded_pavilion()
        c.add_world("court", rate=3, reading=40)
        self.assertTrue(c.forces.busy("keeper", "court", 579, 581))
        self.assertFalse(c.forces.busy("keeper", "court", 580, 900))
        c.forces.release("keeper", by="East watch", reason="The ash veers.")
        self.assertFalse(self.resume(c).forces.busy("keeper", "court", 30, 100))

    def test_private_objectives_and_changed_draw(self):
        c = hanging_lake()
        reports = c.known("carrier")
        self.assertIsNone(c.atlas.preview_flow("chain", 90 * DAY).shortage_at)
        take_terrace(c)
        self.assertEqual(len(c.forces.present("lower", "stair")), 12)
        self.assertFalse(c.forces.present("lower", "terrace"))
        self.assertEqual(c.forces.history("draw"), ())
        self.assertEqual(c.forces.history("proof")[0].answer, "Disputed.")
        self.assertIn("keys", c.atlas.claims("chamber", "entry"))
        self.assertEqual(extra_draw(c).shortage_at, 60 * DAY)
        self.assertEqual(self.resume(c).known("carrier"), reports)

    def test_peace_preserves_claims(self):
        c = empty_shelf()
        open_sleeve(c)
        self.assertEqual(self.resume(c).markets.ware("parcel").condition, "Sleeve open")
        self.assertEqual(set(c.atlas.claims("tower")), {"door", "court"})
        self.assertEqual(c.forces.tally("watch").joined, 0)
        with self.assertRaises(ValueError):
            open_sleeve(c)

    def test_bad_replay(self):
        data = json.loads(folded_pavilion().dumps())
        duty = next(e for e in data["events"] if e[:2] == ["force", "engage"])
        duty[-2] = 1
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
        data = json.loads(night_wagons().dumps())
        data["format"] = "lw-13"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
