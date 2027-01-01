"""Personal, bounded searches. A clue does not tell its discoverer who left it."""

from dataclasses import replace
from fractions import Fraction
import json
import unittest

from living_wuxia import Body, Chronicle, Injury, Person, Place, Reserve, Routine, SignOfPassage
from living_wuxia.background import Ambition
from living_wuxia.background_exploration import Search, Survey
from living_wuxia.motives import Heard
from living_wuxia.personality import Goal, Temperament


class ExplorationTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("sky", 2)
        for place in ("mill", "inn"):
            c.atlas.add_place(place, Place("sky", place.title()))
        for who in ("mei", "lin", "pc"):
            c.people.add_person(who, Person(who.title()),
                                Body("Human", senses=("sight", "hearing")), place="mill")
        c.reserves.set("mei", "qi", Reserve(6, 6, 2), reason="Morning rest")
        self.sign = SignOfPassage("Millstone", "Blue dust on the axle", "sight",
                                  "Lin hid the keys here", requires=("lantern",))
        self.look = Search("paint", "Lift the shutter", 6, ("sight",), ("dust",),
                           context=("lantern",), pool="qi", cost=2)

    def plan(self, key, at, action, **kwargs):
        self.c.background.plan(key, Ambition("mei", "mill", key, (action,)), first=at,
                               reason="Find the old paint", **kwargs)

    def start(self):
        self.c.intervals.begin("day", "pc", 50, activity="Sew", limits="Stay here",
                               interrupt_for="A request")

    def replay(self):
        raw = self.c.dumps()
        self.c = Chronicle.loads(raw)
        self.assertEqual(self.c.dumps(), raw)
        return self.c

    def test_expiry_omissions_and_ground_covered_at_completion(self):
        c = self.c
        c.traces.leave("dust", "mill", self.sign, maker="lin", life=9)
        c.traces.leave("straw", "mill", replace(self.sign, detail="Bent straw"), life=8)
        c.traces.leave("boot", "mill", replace(self.sign, detail="Print under stone"))
        c.traces.leave("rag", "mill", replace(self.sign, hidden_by=("lantern",)))
        self.plan("look", 8, replace(self.look, examined=("dust", "straw", "rag", "lost")))
        self.start()
        c.background.run(limit=1)
        self.assertEqual(c.now, 4)
        self.assertTrue(c.calendar.busy("mei", "sky", 2, 8))
        self.assertFalse(c.calendar.busy("mei", "sky", 1, 2))
        self.assertFalse(c.calendar.busy("mei", "sky", 8, 9))
        self.assertEqual(c.reserves.get("mei", "qi").amount, 4)
        visit, = c.traces.visits("mei")
        self.assertEqual((visit.examined, visit.found), (("dust", "straw", "rag"), ("dust",)))
        report, = c.known("mei")
        self.assertEqual((report.statement, report.source), (self.sign.detail, self.sign.source))
        self.assertFalse(c.known("pc") or c.known("lin"))
        self.assertNotIn("Lin", c.background.history("look")[0].outcome)
        c.background.run()
        self.assertFalse(c.traces.intact("dust"))
        self.assertEqual(self.replay().known("mei"), (report,))

    def test_new_signs_never_summon_the_searcher_but_a_new_method_can_find_them(self):
        c = self.c
        self.plan("look", 6, self.look, period=8, through=14)
        self.plan("turn", 22, replace(self.look, method="Turn the axle"))
        self.start()
        c.background.run(limit=1)
        self.assertFalse(c.known("mei"))
        self.assertEqual(c.reserves.get("mei", "qi").amount, 4)
        c.traces.leave("dust", "mill", self.sign, maker="lin")
        c = self.replay()
        c.background.run()
        self.assertEqual([v.found for v in c.traces.visits("mei")], [(), ("dust",)])
        self.assertEqual(c.reserves.get("mei", "qi").amount, 2)
        self.assertIsNone(c.background.history("look")[-1].choice.action)
        self.assertEqual(len(self.replay().known("mei", "paint")), 1)

    def test_personal_revisit_after_a_new_report_and_follow_up_the_sign_itself(self):
        c = self.c
        c.personality.set("mei", Temperament(("test", "follow")), reason="Learn the trade")
        tipped = replace(self.look, after="blue", source="Lin", statement="Try again")
        listen = Search("water", "Listen for the wheel", 3, ("hearing",))
        c.personality.pursue("paint", "mei", "mill", (
            Goal("Check", "test", (tipped,)),
            Goal("Listen", "follow", (listen,), target=1,
                 requires=(Heard("paint", statement=self.sign.detail),)),
        ), first=6, period=6, through=30, reason="Learn what the mill produced")
        c.tell("mei", "blue", "Lin", "Try again")
        self.start()
        c.background.run(limit=1)
        c.traces.leave("dust", "mill", self.sign)
        c.background.run(limit=1)
        self.assertFalse(c.personality.history("paint")[-1].setbacks)
        self.assertEqual(len(c.traces.visits("mei")), 1)
        c.tell("mei", "blue", "Lin", "Try again")
        c.tell("mei", "blue", "Hu", "The stone has moved")
        c.background.run(limit=1)
        self.assertFalse(c.personality.history("paint")[-1].setbacks)
        c.tell("mei", "blue", "Lin", "Try again")
        c = self.replay()
        c.background.run()
        self.assertEqual(c.personality.progress("paint"), {"Check": 2, "Listen": 1})
        self.assertEqual([v.subject for v in c.traces.visits("mei")], ["paint", "paint", "water"])
        self.assertEqual(self.replay().reserves.get("mei", "qi").amount, 2)

    def survey(self, **kwargs):
        probe = Survey("wheel", "Check the rim", 4, ("sight",), ("dust",), kind="trace",
                       target="dust", extent="Upper rim", basis="Inspect every spoke", decisive=True)
        return replace(probe, **kwargs)

    def test_even_a_decisive_local_test_can_leave_a_hidden_sign_unresolved(self):
        c = self.c
        c.traces.leave("dust", "mill", self.sign)
        self.plan("first", 4, self.survey())
        self.plan("light", 9, self.survey(context=("lantern",)))
        self.start()
        c.background.run(limit=1)
        self.assertFalse(c.known("mei"))
        self.assertEqual(c.surveys.findings("mei")[0].result, "unresolved")
        c = self.replay()
        c.background.run()
        self.assertEqual([r.result for r in c.surveys.findings("mei")], ["unresolved", "present"])
        self.assertEqual(c.known("mei")[0].statement, self.sign.detail)
        self.replay()

    def test_negative_finding_has_a_date_and_extent_without_a_destination(self):
        c = self.c
        self.plan("count", 5, self.survey(kind="body", target="lin", extent="Mill floor",
                                         subject="Lin", method="Roll call"))
        c.atlas.locate("lin", "inn", reason="Seek shelter")
        self.start()
        c.background.run()
        entry, = c.surveys.findings("mei")
        self.assertEqual((entry.result, entry.search.local), ("absent", 5))
        report, = c.known("mei")
        self.assertEqual(report.statement, "Mill floor — Lin absent.")
        c.atlas.locate("lin", "mill", reason="Return")
        self.assertEqual(self.replay().known("mei"), (report,))
        self.assertFalse(c.known("lin"))

    def test_after_a_change_of_rate_no_backdating_before_arrival_form_or_tip(self):
        c = self.c
        c.atlas.locate("mei", "inn", reason="Tea")
        c.advance(5)
        c.atlas.locate("mei", "mill", reason="Return")
        c.advance(2)
        c.change_rate("sky", Fraction(1, 2), "Winter")
        c.advance(3)
        self.assertIn("time", self.look.blocked(c, "mei", "mill", frozenset()))
        c.advance(1)
        self.assertFalse(self.look.blocked(c, "mei", "mill", frozenset()))
        c.people.change_form("mei", Body("Crane", senses=("sight",)), reason="Wings")
        self.assertIn("time", self.look.blocked(c, "mei", "mill", frozenset()))
        c.advance(12)
        c.tell("mei", "blue", "Lin", "Look again.")
        fresh = replace(self.look, after="blue")
        self.assertIn("time", fresh.blocked(c, "mei", "mill", frozenset()))
        c.advance(12)
        self.assertFalse(fresh.blocked(c, "mei", "mill", frozenset()))
        self.replay()

    def test_search_cannot_include_dormancy_even_if_lifetime_activity_is_high(self):
        c = self.c
        c.advance(50)
        c.people.set_state("mei", "dormant", reason="Winter trance")
        c.advance(20)
        c.people.set_state("mei", "active", reason="Awoke")
        c = self.replay()
        self.assertIn("time", self.look.blocked(c, "mei", "mill", frozenset()))
        c.advance(3)
        self.assertFalse(self.look.blocked(c, "mei", "mill", frozenset()))

    def test_protection_injury_reserves_senses_and_paid_time_checked_before_work(self):
        c = self.c
        c.advance(4)
        self.assertTrue(self.look.blocked(c, "mei", "mill", {"mei"}))
        self.assertTrue(replace(self.look, cost=3).blocked(c, "mei", "mill", set()))
        self.assertTrue(replace(self.look, senses=("smell",)).blocked(c, "mei", "mill", set()))
        wound = Injury("eyes", "red", "smoke", "Cannot see", "scars", "wash", "read",
                        blocked=("sight",))
        c.endurance.injure("mei", "smoke", wound, evidence="Eyes streaming")
        self.assertIn("smoke", self.look.blocked(c, "mei", "mill", set()))
        c.endurance.reassess("mei", "smoke", None, evidence="Read the sign")
        c.calendar.add("fire", Routine("sky", "Fire watch", 3, 1, participants=("mei",)))
        before = c.dumps()
        with self.assertRaises(ValueError):
            self.look.apply(c, "mei", "mill", "look", "Paint")
        self.assertEqual(c.dumps(), before)

    def test_malformed_and_nonlocal_work_is_rejected(self):
        for changes in ({"minutes": True}, {"minutes": 0}, {"senses": ()}, {"examined": "dust"},
                        {"source": "Lin"}, {"cost": 0}, {"senses": ("sight", "sight")}):
            with self.subTest(changes=changes), self.assertRaises((ValueError, TypeError)):
                replace(self.look, **changes)
        c = self.c
        c.traces.leave("dust", "inn", self.sign)
        with self.assertRaises(ValueError):
            self.plan("far", 6, self.look)
        with self.assertRaises(TypeError):
            self.survey(decisive=1)
        with self.assertRaises(ValueError):
            self.plan("bad", 6, self.survey(kind="suspicion", examined=()))

    def test_an_altered_observation_cannot_replay(self):
        c = self.c
        c.traces.leave("dust", "mill", self.sign)
        self.plan("look", 6, self.look)
        self.start()
        c.background.run()
        data = json.loads(c.dumps())
        entry = next(e for e in data["events"] if e[1:3] == ["act", "look"])
        search = next(e for e in entry[-1] if e[0] == "trace")
        search[6] = []
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
