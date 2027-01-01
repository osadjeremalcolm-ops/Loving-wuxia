"""One range, one hunting release and one proof for each real encounter."""

from dataclasses import replace
import json
import unittest

from living_wuxia import Bounty, Chronicle, Ecology, Institution, Route, TreasureSource
from living_wuxia.background import Ambition, Traverse
from living_wuxia.background_wildlife import (Migrate, PayBounty, Pounce, RecoverProof,
                                               SetRange, SightBeast)
from living_wuxia.bright_parasols import PARASOLS, bright_parasols, jaw, roughen
from living_wuxia.personality import Goal, Temperament


class WildlifeTests(unittest.TestCase):
    def setUp(self):
        c = self.c = bright_parasols()
        place = c.atlas.place("ford")
        c.atlas.add_place("shoal", replace(place, name="High Shoal"))
        c.atlas.add_route("flow", Route("ford", "shoal", duration=6, capacity=2))
        c.atlas.set_budget("hook", "walk", 6, reason="One swim")
        c.wilds.add("pool", Ecology("ford", "Nesting ground", "Teem", "Moths"))
        c.wilds.register("shoals", TreasureSource(
            "pool", "husk", "Summer swarms", "Moonset", "Shimmer", "Cool", "Fishers"))
        self.move = Migrate("flow", "shoal", 6, member="pool", habits=("moths",))
        self.see = SightBeast("hook", "sight", "wake", "Reflected light", "One crooked ripple")
        self.strike = Pounce("draw", PARASOLS, ("The red turns", "The gold falls"))

    def plan(self, key, at, action, actor="hook", place="ford", **options):
        self.c.background.plan(key, Ambition(actor, place, key, (action,)), first=at,
                               reason="The waterline shifts", **options)

    def begin(self, pc="pilot", until=25):
        self.c.intervals.begin("noon", pc, until, activity="Watch the water", limits="Stay",
                               interrupt_for="A danger or an offer")

    def replay(self):
        raw = self.c.dumps()
        self.c = Chronicle.loads(raw)
        self.assertEqual(self.c.dumps(), raw)
        return self.c

    def test_active_local_pressure_moves_one_individual_and_changes_haunt(self):
        c = self.c
        c.change_rate("dark", 2, "Swifter current")
        c.wilds.disturb("flood", "pool", "Drenching rain", "Broken reeds", delay=3)
        self.plan("first", 8, self.move)
        self.plan("next", 9, self.move)
        self.plan("wrong", 10, self.see, "bride")
        c.atlas.locate("weaver", "shoal", reason="Wait upstream")
        self.plan("see", 11, self.see, "weaver", "shoal")
        self.plan("settle", 13, SetRange("resident", habits=("boats",), seeking=True),
                  place="shoal", period=1, through=14)
        self.begin()
        c.background.run(limit=2)
        self.assertFalse(c.background.history("first")[-1].choice.action)
        self.assertEqual(c.now, 4.5)
        self.assertEqual(c.hunts.living("shoal", tenure="visitor", present=True), {"hook"})
        self.assertFalse(c.hunts.living("reach"))
        self.assertEqual(c.atlas.budgets("hook")["walk"], 0)
        self.assertTrue(c.calendar.busy("hook", "dark", 3, 9))
        c = self.replay()
        c.background.run()
        self.assertEqual(c.hunts.living("shoal", habit="boats", tenure="resident"), {"hook"})
        self.assertEqual(len(c.hunts.history("hook")), 3)
        self.assertFalse(c.known("bride", "wake"))
        self.assertEqual(c.known("weaver", "wake")[0].statement, self.see.sign)
        self.assertFalse(c.known("pilot", "wake"))
        self.assertEqual(len(self.replay().hunts.sightings("hook")), 2)

    def test_territory_is_distinct_from_one_visiting_haunt(self):
        c = self.c
        self.plan("move", 6, replace(self.move, member=""))
        gain = SetRange("resident", territory=True)
        self.plan("settle", 7, gain, place="shoal", period=1, through=8)
        self.plan("leave", 9, replace(gain, territory=False), place="shoal")
        self.begin()
        c.background.run(limit=1)
        self.assertEqual(c.beasts.get("hook").territory, ("reach",))
        c = self.replay()
        c.background.run(limit=2)
        self.assertEqual(c.beasts.get("hook").territory, ("reach", "shoal"))
        self.assertIsNone(c.background.history("settle")[-1].choice.action)
        c.background.run()
        self.assertEqual(self.replay().beasts.get("hook").territory, ("reach",))
        self.assertEqual(len(c.beasts.history("hook")), 3)
        self.assertEqual(c.atlas.position("hook"), "shoal")

    def test_delayed_or_unrelated_pressures_do_not_trigger_a_journey(self):
        c = self.c
        c.wilds.disturb("dry", "pool", "Dry season", "Mud", delay=2)
        self.plan("other", 8, replace(self.move, pressure="flood"))
        self.plan("late", 9, replace(self.move, pressure="dry"))
        self.begin()
        c.background.run(limit=1)
        c.wilds.resolve("dry", "Spring opened")
        c.background.run()
        self.assertIsNone(c.background.history("other")[0].choice.action)
        # The second journey began at minute three, before the pressure ended.
        self.assertEqual(self.replay().atlas.position("hook"), "shoal")

    def test_pressure_resolved_before_departure_gives_no_personal_setback(self):
        c = self.c
        c.wilds.disturb("dry", "pool", "Hot sun", "Mud")
        c.wilds.resolve("dry", "Spring opened")
        c.personality.set("hook", Temperament(("food",)), reason="Hunger")
        c.personality.pursue("seek", "hook", "ford", (
            Goal("Try the shoal", "food", (self.move,)),), first=10, reason="Forage")
        self.begin()
        c.background.run()
        self.assertEqual(self.replay().atlas.position("hook"), "ford")
        self.assertFalse(c.personality.memory("hook", "Try the shoal", "setback"))

    def test_depletion_requires_measured_grade_and_time_before_moving(self):
        move = replace(self.move, member="", shortage="shoals", grade="Moth", minimum=2)
        c = self.c
        self.plan("unknown", 6, move)
        self.plan("enough", 12, move)
        self.plan("wrong", 13, replace(move, grade="Seed"))
        self.plan("late", 17, move)
        self.plan("move", 18, move)
        self.begin()
        c.background.run(limit=1)
        c.wilds.season("shoals", "Moth", 3, evidence="One clutch")
        c.background.run(limit=1)
        c.wilds.change("shoals", "Moth", 2, reason="Cold rain")
        c = self.replay()
        c.background.run()
        for key in ("unknown", "enough", "wrong", "late"):
            self.assertFalse(c.background.history(key)[0].choice.action)
        self.assertEqual(self.replay().atlas.position("hook"), "shoal")

    def test_closed_road_and_too_large_animal_keep_original_range(self):
        c = self.c
        self.plan("load", 6, replace(self.move, member="", load=3))
        self.plan("closed", 15, replace(self.move, member=""))
        self.begin()
        c.background.run(limit=1)
        c.atlas.set_route_conditions("flow", closed=True, reason="Fallen rock")
        c.background.run()
        self.assertEqual(c.atlas.budgets("hook")["walk"], 6)
        self.assertEqual(len(self.replay().hunts.history("hook")), 1)

    def test_two_independent_swimmers_can_use_the_same_open_route(self):
        c = self.c
        jaw(c, "line", "Long Line", "Prefers the upper water")
        c.atlas.set_budget("line", "walk", 6, reason="One swim")
        c.wilds.disturb("dry", "pool", "Heat", "Receding water")
        for animal in ("hook", "line"):
            self.plan(animal, 6, self.move, animal)
        self.begin()
        c.background.run()
        self.assertEqual(self.replay().hunts.living("shoal", present=True), {"hook", "line"})

    def test_a_recent_sighting_does_not_allow_a_backdated_departure(self):
        c = self.c
        self.plan("see", 4, self.see, "bride")
        self.plan("leave", 9, Traverse("flow", "shoal", 6))
        self.begin()
        c.background.run()
        self.assertEqual(c.atlas.position("hook"), "ford")
        self.assertEqual(c.known("bride", "wake")[0].statement, self.see.sign)
        self.assertFalse(c.known("bride", "hook"))

    def test_same_minute_migration_and_observation_require_priority(self):
        c = self.c
        self.plan("see", 6, self.see, "bride")
        self.plan("leave", 6, replace(self.move, member=""))
        self.begin()
        self.assertIn("person/hook", c.background.run().disputed)
        c.background.act("leave", reason="The fish left before the boat arrived")
        c.background.run()
        self.assertFalse(self.replay().known("bride", "wake"))

    def test_a_failed_release_costs_once_even_without_a_catch(self):
        c = self.c
        self.plan("draw", 1, self.strike, period=3, through=7)
        self.begin()
        c.background.run()
        self.assertEqual(len(c.hunts.strikes("hook")), 1)
        self.assertEqual(c.reserves.get("hook", "pull").amount, 0)
        self.assertEqual(c.background.history("draw")[0].successes, 0)
        self.assertEqual(c.background.history("draw")[0].stalled, 1)
        self.assertEqual(self.replay().people.experience("bride").state, "active")
        self.assertFalse(c.known("bride", "strike"))

    def test_a_protected_subject_pauses_before_outcome_or_cost(self):
        c = self.c
        self.plan("try", 1, self.strike)
        self.plan("ask", 2, replace(self.strike, success=True, review=True))
        self.begin(pc="bride")
        self.assertEqual(c.background.run().due, ("review/ask/1",))
        c = self.replay()
        self.assertEqual(c.reserves.get("hook", "pull").amount, 3)
        self.assertFalse(c.hunts.strikes("hook"))
        self.assertEqual(c.background.history("ask")[0].successes, 0)
        self.assertFalse(c.known("bride"))
        self.assertEqual(c.background.run().reason, "question")

    def test_ability_environment_lures_and_motivation_rechecked(self):
        for condition in ("leave", "weather", "ended", "rest", "missing", "cue"):
            self.setUp()
            c = self.c
            strike = self.strike
            if condition == "leave":
                c.atlas.locate("bride", "shoal", reason="Already gone")
            elif condition == "weather":
                roughen(c)
            elif condition == "ended":
                c.people.set_state("bride", "ended", reason="Prior event")
            elif condition == "rest":
                self.plan("rest", 1, SetRange("resident", seeking=False))
            elif condition == "missing":
                strike = replace(strike, method="other")
            else:
                strike = replace(strike, lures=(
                    replace(PARASOLS[0], cues=("still",)), PARASOLS[1]))
            self.plan("draw", 2, strike)
            self.begin()
            c.background.run()
            self.assertFalse(c.hunts.strikes("hook"), condition)
            self.assertEqual(self.replay().reserves.get("hook", "pull").amount, 3)

    def test_success_awaits_review_and_an_altered_lure_breaks_replay(self):
        c = self.c
        self.plan("draw", 2, replace(self.strike, success=True, review=True))
        self.begin()
        self.assertEqual(c.background.run().due, ("review/draw/1",))
        self.assertEqual(c.background.history("draw")[0].successes, 1)
        self.assertEqual(self.replay().hunts.strikes("hook")[0].lures, PARASOLS)
        data = json.loads(c.dumps())
        row = next(e for e in data["events"] if e[1:3] == ["act", "draw"])
        row[4]["choice"]["action"]["outcomes"][0] = "Different"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))

    def notice(self, *, life=10, sponsor="weaver"):
        c = self.c
        c.hunts.post("jaw", Bounty(sponsor, "reach", "jaw", 5, "Intact plate", tenure="resident"))
        c.markets.fund(sponsor, 8, "Collection")
        c.people.set_state("hook", "ended", reason="Already resolved")
        c.hunts.leave("hook", condition="Whole", claims="Ward", life=life)
        self.take = RecoverProof("hook", "Plate still joined")
        self.pay = PayBounty("jaw", "hook", "bride", "Inspected", keep=3)

    def test_competing_trophies_and_settlement_respect_a_single_real_proof(self):
        self.notice()
        c = self.c
        self.plan("take", 1, self.take, "bride")
        self.plan("other", 1, self.take, "weaver")
        self.plan("pay", 2, self.pay, "weaver", period=3, through=5)
        self.begin()
        self.assertIn("trophy/hook", c.background.run().disputed)
        c.background.act("take", reason="First to the bank")
        c.background.run()
        self.assertEqual(c.markets.balance("bride"), 5)
        self.assertEqual(c.markets.balance("weaver"), 3)
        self.assertEqual(self.replay().hunts.trophy("hook").bounty, "jaw")

    def test_expired_or_absent_remains_cannot_create_proof(self):
        self.notice(life=2)
        self.plan("take", 2, self.take, "bride")
        self.plan("pay", 4, self.pay, "weaver")
        self.begin()
        self.c.background.run()
        self.assertFalse(self.replay().markets.balance("bride"))
        with self.assertRaises(KeyError):
            self.c.hunts.trophy("hook")

    def test_notice_needs_eligible_hunter_and_sufficient_uncommitted_funds(self):
        self.notice()
        c = self.c
        self.plan("take", 1, self.take, "bride")
        self.plan("poor", 2, replace(self.pay, keep=4), "weaver")
        self.plan("absent", 3, self.pay, "weaver")
        self.begin()
        c.background.run(limit=2)
        c.atlas.locate("bride", "shoal", reason="Gone")
        c.background.run()
        self.assertIsNone(self.replay().hunts.trophy("hook").bounty)
        self.assertEqual(c.markets.balance("weaver"), 8)

    def test_institutional_sponsor_requires_a_current_officer(self):
        self.notice(sponsor="guild")
        c = self.c
        c.institutions.found("guild", Institution("Guild", "Local", "ford", "Ferries", "Dues",
                             "Boatmen", "Seasonal"), founder="weaver", reason="Election",
                             powers=("appoint",))
        self.plan("take", 1, self.take, "bride")
        self.plan("pay", 2, self.pay, "weaver", period=2, through=4)
        self.begin()
        c.background.run(limit=2)
        self.assertEqual(c.markets.balance("guild"), 8)
        c.institutions.grant("guild", "weaver", "reader", by="weaver", reason="Vote",
                             powers=("bounty/jaw",))
        self.replay().background.run()
        self.assertEqual(self.replay().markets.balance("guild"), 3)

    def test_invalid_records_never_reserve_or_spend(self):
        before = self.c.dumps()
        for fn in (lambda: replace(self.move, member="", pressure="dry"),
                   lambda: replace(self.move, grade="seed"),
                   lambda: replace(self.move, seeking="yes"),
                   lambda: SetRange("resident", territory="yes"),
                   lambda: replace(self.strike, outcomes=("One",)),
                   lambda: self.plan("wrong", 2, self.move, "bride"),
                   lambda: self.plan("self", 3, self.see)):
            with self.assertRaises((ValueError, TypeError, KeyError)):
                fn()
        self.assertEqual(self.c.dumps(), before)
