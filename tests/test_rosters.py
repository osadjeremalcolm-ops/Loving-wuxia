"""XI.4, XI.8 and XI.18. Test concrete promises before interpreting a standing."""

from dataclasses import replace
from fractions import Fraction
import json
import unittest

from living_wuxia.chronicle import Chronicle
from living_wuxia.geography import Place
from living_wuxia.identity import Body
from living_wuxia.quiet_chambers import DUSK, NIGHT, borrow_shop, quiet_chambers, requests
from living_wuxia.rosters import Allocation, Facility, Shift
from living_wuxia.routines import Routine
from living_wuxia.seasons import DAY
from living_wuxia.winter_roads import CIRCUIT, MOON, SKILL, bring_lan, crossings, winter_roads


class RosterTests(unittest.TestCase):
    def replay(self, c):
        data = c.dumps()
        other = Chronicle.loads(data)
        self.assertEqual(data, other.dumps())
        return other

    def reject(self, c, fn, *args, **kwargs):
        data = c.dumps()
        with self.assertRaises(ValueError):
            fn(*args, **kwargs)
        self.assertEqual(data, c.dumps())

    def agree(self, c, proposal):
        for person in c.social.proposal(proposal).participants:
            c.social.answer(proposal, person, "accept")


class WinterTest(RosterTests):
    def test_three_present_guides_cover_one_whole_party_and_no_change_of_standing(self):
        c = winter_roads()
        initial = c.dumps()
        requests = crossings(c)
        hands, units = c.rosters.options("court", requests[0])
        self.assertEqual((hands, units), (("bo", "ding", "ping"), ()))
        result = c.rosters.preview("court", requests)
        self.assertEqual(result.missing, ("west/1",))
        self.assertEqual(len(result.allocations[0].workers), 2)
        self.assertEqual(c.dumps(), initial)
        self.assertEqual(len(self.replay(c).institutions.standings("court")), 1)

    def test_walking_back_counts_even_for_an_adjacent_departure(self):
        c = winter_roads()
        early = crossings(c, stagger=CIRCUIT - Fraction(1, 2))
        self.assertEqual(len(c.rosters.preview("court", early).allocations), 1)
        late = c.rosters.preview("court", crossings(c, stagger=CIRCUIT))
        self.assertFalse(late.missing)
        for item in late.allocations:
            c.rosters.book("court", item, by="steward", reason="The west village can wait.")
        self.assertEqual(c.now, 0)
        self.assertEqual(self.replay(c).rosters.get("west/1").allocation.shift.end,
                         MOON + 2 * CIRCUIT)

    def test_an_invitation_needs_agreement_route_and_appointment(self):
        c = winter_roads()
        c.social.answer("relief", "steward", "accept")
        self.reject(c, bring_lan, c)
        c.social.answer("relief", "lan", "accept")
        self.assertEqual(len(c.rosters.preview("court", crossings(c)).allocations), 1)
        c.atlas.set_route_conditions("stairs", delay=19, reason="A procession fills the steps.")
        self.reject(c, bring_lan, c)
        c.atlas.set_route_conditions("stairs", reason="The bearers turn into the square.")
        bring_lan(c)
        self.assertEqual(c.now, 12)
        self.assertEqual(c.atlas.position("lan"), "gate")
        plan = c.rosters.preview("court", crossings(c))
        self.assertEqual(len(plan.allocations), 2)
        self.assertEqual(len({w for a in plan.allocations for w in a.workers}), 4)
        spare = next(a for a in plan.allocations if "lan" in a.workers)
        c.social.answer("relief", "lan", "withdraw")
        self.reject(c, c.rosters.book, "court", spare, by="steward", reason="An old offer.")
        self.assertTrue(self.replay(c).people.practice("lan", SKILL).qualified)

    def test_an_urgent_night_and_an_entire_winter_make_different_demands(self):
        c = winter_roads()
        self.agree(c, "relief")
        bring_lan(c)
        self.assertFalse(c.rosters.preview("court", crossings(c)).missing)
        forecast = c.rosters.preview("court", crossings(c, nights=90))
        self.assertEqual(len(forecast.allocations), 91)
        self.assertEqual(len(forecast.missing), 89)
        c.social.answer("relief", "lan", "withdraw")
        for guide in ("min", "he"):
            c.atlas.locate(guide, "gate", reason="The escort has come home.")
        c.people.set_practice("qin", SKILL, replace(c.people.practice("qin", SKILL),
                                                    available=True), reason="Well again.")
        self.assertFalse(c.rosters.preview("court", crossings(c, nights=90)).missing)
        self.replay(c)

    def test_preview_avoids_greedy_assignment_of_the_only_specialist(self):
        c = winter_roads()
        east, west = crossings(c)
        west = replace(west, hands=1, willing=("bo",))
        plan = c.rosters.preview("court", (east, west))
        self.assertEqual([a.workers for a in plan.allocations], [("ding", "ping"), ("bo",)])
        self.assertFalse(plan.missing)
        c.rosters.book("court", plan.allocations[0], by="steward", reason="Take the east party.")
        self.assertEqual(c.rosters.options("court", west)[0], ("bo",))

    def test_committed_cannot_mean_also_free(self):
        c = winter_roads()
        east, west = crossings(c)
        a = Allocation(east, ("bo", "ding"))
        self.reject(c, c.rosters.book, "court", a, by="bo", reason="Bo volunteers himself.")
        c.rosters.book("court", a, by="steward", reason="Two lanterns leave together.")
        self.assertEqual(c.rosters.options("court", west)[0], ("ping",))
        self.reject(c, c.rosters.book, "court", Allocation(west, ("bo", "ping")),
                    by="steward", reason="Try to use Bo twice.")
        c.rosters.release("east/1", by="steward", reason="The village shelters overnight.")
        self.reject(c, c.rosters.release, "east/1", by="steward", reason="Already released.")
        c = self.replay(c)
        self.assertEqual(c.rosters.get("east/1").released, 0)
        self.assertEqual(len(c.rosters.options("court", west)[0]), 3)

    def test_active_focused_suitable_and_still_qualified(self):
        c = winter_roads()
        east = crossings(c)[0]
        c.people.set_state("bo", "dormant", reason="A sleep seal.")
        c.people.change_form("ding", Body("Human"), reason="Night sight fades.")
        c.people.set_practice("ping", SKILL, replace(c.people.practice("ping", SKILL),
                                                     qualified=False), reason="Licence lapsed.")
        self.assertFalse(c.rosters.options("court", east)[0])
        c.people.attach("ding", "eye", Body("Fox", traits=("night sight",)),
                        place="gate", reason="The second body can guide.")
        self.assertFalse(c.rosters.options("court", east)[0])
        c.people.attend("ding", ("eye",))
        self.assertEqual(self.replay(c).rosters.options("court", east)[0], ("ding",))

    def test_booking_follows_the_person_even_across_local_clocks(self):
        c = winter_roads()
        c.add_world("fast", 2, parent="wood")
        c.atlas.add_place("isle", Place("fast", "An island of paired lights"))
        east, west = crossings(c)
        c.rosters.book("court", Allocation(east, ("bo", "ding")),
                       by="steward", reason="The gate needs two callers.")
        c.people.attach("bo", "second", Body("Fox", traits=("night sight",)),
                        place="isle", reason="One fox in each wood.")
        c.people.attend("bo", ("second",))
        other = replace(west, hands=1, willing=("bo",), place="isle", start=60)
        self.assertFalse(c.rosters.options("court", other)[0])
        later = replace(other, start=2 * (30 + CIRCUIT))
        self.assertEqual(c.rosters.options("court", later)[0], ("bo",))
        self.reject(c, c.rosters.preview, "court", (west, later))
        self.replay(c)

    def test_calendar_revisions_and_one_cancelled_rest(self):
        c = winter_roads()
        hours = c.calendar
        before = MOON + DAY
        self.assertFalse(hours.busy("bo", "wood", MOON, before))
        self.assertTrue(hours.busy("bo", "wood", before, before + 1))
        hours.cancel("rest/bo", before, reason="Bo exchanges a night.")
        self.assertFalse(hours.busy("bo", "wood", before, before + 1))
        hours.add("watch", Routine("wood", "Opening", MOON - 30, 90, participants=("ding",)))
        c.advance(1)
        hours.revise("watch", Routine("wood", "Late watch", MOON, 10, participants=("bo",)),
                     reason="Bo takes the next call.")
        self.assertTrue(hours.busy("ding", "wood", MOON, MOON + 1))
        self.assertTrue(hours.busy("bo", "wood", MOON, MOON + 1))
        self.reject(c, hours.busy, "bo", "wood", MOON, MOON)
        self.assertEqual(self.replay(c).rosters.options("court", crossings(c)[0])[0], ("ping",))

    def test_terms_and_replay_reject_invalid_allocations(self):
        c = winter_roads()
        east = crossings(c)[0]
        self.reject(c, replace, east, hands=True)
        self.reject(c, replace, east, willing=("bo", "bo"))
        self.reject(c, Allocation, east, ("bo",))
        self.reject(c, Allocation, east, ("bo", "bo"))
        self.reject(c, c.rosters.preview, "court", (east, east))
        c.rosters.book("court", Allocation(east, ("bo", "ding")),
                       by="steward", reason="They know the turns.")
        bad = json.loads(c.dumps())
        bad["events"][-1][4] = ["bo", "qin"]
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(bad))


class ChamberTests(RosterTests):
    def test_six_chambers_four_promises_three_requests(self):
        c = quiet_chambers()
        plan = c.rosters.preview("house", requests())
        self.assertEqual([a.facility for a in plan.allocations], ["well", "stove"])
        self.assertEqual(plan.missing, ("bolt",))
        self.assertEqual(c.rosters.get("visit").allocation.shift.recipient, "guest")
        self.assertNotIn("snow-moth", str(c.known("bursar")))
        self.reject(c, borrow_shop, c)
        self.agree(c, "loan")
        borrow_shop(c)
        c = self.replay(c)
        new = c.rosters.preview("house", requests())
        self.assertFalse(new.missing)
        self.assertEqual([a.facility for a in new.allocations], ["well", "stove", "shop"])
        for item in new.allocations:
            c.rosters.book("house", item, by="bursar", reason="Lock the doors until dawn.")
        self.assertEqual(self.replay(c).rosters.get("bolt").allocation.shift.recipient, "pei")

    def test_a_loan_lasts_only_for_the_interval_actually_offered(self):
        c = quiet_chambers()
        self.agree(c, "loan")
        borrow_shop(c)
        bolt = requests()[-1]
        self.assertIn("shop", c.rosters.options("house", bolt)[1])
        for changed in (replace(bolt, start=DUSK - 1), replace(bolt, duration=NIGHT + 1),
                        replace(bolt, start=DUSK + DAY)):
            self.assertNotIn("shop", c.rosters.options("house", changed)[1])
        c.calendar.cancel("empty", DUSK, reason="An emergency print run.")
        self.assertNotIn("shop", self.replay(c).rosters.options("house", bolt)[1])

    def test_interruptions_and_already_occupied_chambers(self):
        c = quiet_chambers()
        shade, _, bolt = requests()
        start = DUSK + 100
        slot = replace(bolt, start=start, duration=5)
        c.rosters.book("house", Allocation(slot, facility="well"), by="bursar",
                       reason="A private conversation.")
        self.assertFalse(c.rosters.options("house", shade)[1])
        self.reject(c, c.rosters.book, "house", Allocation(shade, facility="study"),
                    by="bursar", reason="Take the scholar's room.")
        self.assertEqual(c.rosters.options("house", replace(shade, duration=100))[1], ("well",))
        c.rosters.release("visit", by="bursar", reason="The scholar has cancelled the visit.")
        self.assertEqual(c.rosters.options("house", shade)[1], ("study",))
        c.advance(60 + 105)
        self.reject(c, c.rosters.release, "bolt", by="bursar", reason="Already over.")
        self.replay(c)

    def test_a_single_demand_can_require_both_a_team_and_equipment(self):
        c = winter_roads()
        c.institutions.grant("court", "bo", "lamp keeper", by="steward",
                             powers=("allocate", "assign"), reason="A joint delegation.")
        c.rosters.provide("wick", "court", Facility("gate", "The school chest", ("dry wick",)),
                          by="bo", reason="The last wick is dry.")
        self.agree(c, "relief")
        bring_lan(c)
        shifts = [replace(s, needs=("dry wick",)) for s in crossings(c)]
        plan = c.rosters.preview("court", shifts)
        self.assertEqual(len(plan.allocations), 1)
        item = plan.allocations[0]
        self.reject(c, c.rosters.book, "court", item, by="steward", reason="No store key.")
        c.rosters.book("court", item, by="bo", reason="Bo unlocks the school chest.")
        self.assertFalse(self.replay(c).rosters.options("court", shifts[1])[1])

    def test_appointment_and_departure_rechecked_before_moving_lan(self):
        c = winter_roads()
        self.agree(c, "relief")
        c.institutions.grant("court", "lan", "relief guide", by="steward",
                             reason="A disputed appointment without powers.")
        self.reject(c, bring_lan, c)
        self.assertEqual(c.now, 0)
        self.assertEqual(c.atlas.position("lan"), "market")
