"""Actual lives on separate clocks, private descent and distinct manifestations."""

from dataclasses import replace
from fractions import Fraction
import json
import unittest
from unittest.mock import patch

import living_wuxia as lw
from living_wuxia import (Birth, BloodTransmission, Body, Census, Chronicle, Community,
                          Count, Development, Gift, Passing, Person, Place, Reserve, Route)
from living_wuxia.background import Ambition, AwakenBlood, Traverse
from living_wuxia.paths import Transmission


class LineageTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("sky")
        c.add_world("pearl", 2)
        c.atlas.add_place("district", Place("sky", "Old County"))
        c.atlas.add_place("mill", Place("sky", "Mill", parent="district"))
        c.atlas.add_place("shore", Place("sky", "Shore", parent="district"))
        c.atlas.add_place("court", Place("pearl", "Glass court"))
        c.atlas.add_route("hill", Route("mill", "shore", duration=5))
        self.body = Body("Human", senses=("sight", "hearing"), traits=("reed",))
        for who in ("pc", "old", "a", "b", "x", "y"):
            c.people.add_person(who, Person(who, homes=("mill",)), self.body, place="mill")
        c.people.add_community("clan", Community("Tile makers"), reason="Family roll")
        self.gift = Gift("Reed Hands", "Bloodline", "River", "Palms", "Feel wind", "Steer",
                         "Needs air", "At the first gale", traits=("reed",), expressions=("feel",))
        c.gifts.grant("first", "old", self.gift, reason="A reed bends.")
        self.seed = BloodTransmission("new", "old", "first", replace(self.gift, dormant="Mist"))
        self.birth = Birth("child", Person("Lu", homes=("mill",), development="Young"),
                           self.body, ("old",), blood=(self.seed,), year_minutes=10)
        self.open = AwakenBlood("new", "Mist", "air", "East wind", 2, "The reeds obey.",
                                pool="qi", cost=2)

    def date(self, key, at, event, place="mill", **kwargs):
        self.c.lineages.schedule(key, event, place=place, first=at, reason="A family record.", **kwargs)

    def start(self, until=14, pc="pc"):
        self.c.intervals.begin("shift", pc, until, activity="Work the mill.", limits="Stay here.",
                               interrupt_for="A visitor")

    def plan(self, key, at, action, actor="a", **options):
        self.c.background.plan(key, Ambition(actor, "mill", key, (action,)), first=at,
                               reason="The wind rises.", **options)

    def replay(self):
        raw = self.c.dumps()
        self.c = Chronicle.loads(raw)
        self.assertEqual(self.c.dumps(), raw)
        return self.c

    def carrier(self):
        c = self.c
        c.lineages.record("a", ("old",), reason="A private record", blood=(self.seed,))
        c.reserves.set("a", "qi", Reserve(5, 5, 3), reason="Rested")
        c.tell("a", "air", "Weathervane", "East wind")

    def register(self):
        c = self.c
        for site, n, parent in (("district", 100, None), ("mill", 7, "district")):
            c.censuses.record(site, site, Census(n, 1, 2, 3), boundary=site, meaning="Residents",
                              source="Tax roll")
            c.population.link(site, parent, source="The mill belongs to the district.")

    def test_public_transmission_keeps_its_existing_meaning(self):
        self.assertIs(lw.Transmission, Transmission)
        self.assertEqual(len(lw.__all__), len(set(lw.__all__)))

    def test_birth_starts_exactly_at_the_local_date_and_never_inherits_accounts(self):
        c = self.c
        c.tell("old", "secret", "Letter", "The winter pass")
        self.date("arrival", 3, self.birth, "court", review=True)
        self.start()
        first, = c.background.agenda(place="court")
        self.assertEqual(first.projected, Fraction(3, 2))
        self.assertFalse(c.background.agenda(owner="old"))
        raw = c.dumps()
        self.assertTrue(c.background.preview("arrival").action)
        self.assertEqual(c.dumps(), raw)
        self.assertEqual(c.background.run().due, ("review/arrival/1",))
        self.assertEqual(c.lineages.descent("child").when, Fraction(3, 2))
        self.assertEqual(c.longevity.exposure("child").age, 0)
        self.assertFalse(c.known("child"))
        self.assertFalse(c.known("pc"))
        self.assertFalse(c.households.kin("clan", "child"))
        self.assertFalse(c.gifts.expressions("child"))
        c = self.replay()
        c.intervals.resolve("review/arrival/1", "The village has not heard.")
        c.change_rate("pearl", 4, "The pearl spins.")
        c.background.run()
        self.assertEqual(c.people.experience("child").elapsed, 50)
        self.assertEqual(c.longevity.exposure("child").age, 5)
        self.replay()

    def test_named_birth_and_passing_flow_once_to_enclosing_counts(self):
        c = self.c
        self.register()
        c.souls.trace("s", "old", basis="A sitting")
        self.date("arrival", 2, replace(self.birth, series="mill"))
        self.date("death", 6, Passing("old", "s", "An empty shell", series="mill",
                                      continuation="Held by the echo", window=4))
        self.start()
        c.background.run(limit=1)
        self.assertEqual(c.censuses.latest("mill").totals, Census(8, 1, 2, 3))
        self.assertEqual(c.censuses.latest("district").totals, Census(101, 1, 2, 3))
        c = self.replay()
        c.background.run(limit=1)
        self.assertEqual(c.souls.get("s").state, "departed")
        self.assertEqual(c.censuses.latest("mill").totals, Census(7, 1, 2, 3))
        self.assertEqual(c.censuses.latest("district").totals, Census(100, 1, 2, 3))
        c.background.run()
        self.assertEqual(c.souls.get("s").state, "gone")
        self.assertEqual(c.lineages.ancestors("child"), {"old": 1})
        self.replay()

    def test_failed_census_cannot_leave_a_phantom_birth_or_kill_a_resident(self):
        c = self.c
        c.censuses.record("empty", "mill", Census(0), boundary="Doors",
                          meaning="Residents", source="Empty")
        c.souls.trace("s", "a", basis="Presence")
        self.date("death", 2, Passing("a", "s", "Clothes", series="empty"))
        self.date("bad", 3, replace(self.birth, series="empty"), "court")
        self.start()
        c.background.run()
        self.assertEqual(c.people.experience("a").state, "active")
        self.assertEqual(c.souls.get("s").state, "embodied")
        self.assertEqual(c.censuses.latest("empty").totals.residents, Count(0))
        for lookup in (c.people.person, c.lives.concept, c.lineages.descent, c.atlas.position):
            with self.assertRaises(KeyError):
                lookup("child")
        self.assertFalse(c.lineages.descendants("old"))
        self.replay()

    def test_rejected_and_cancelled_birth_cannot_supply_a_different_childs_milestone(self):
        c = self.c
        self.date("first", 1, self.birth)
        self.date("adult", 12, Development("child", "Young", "Adult", 1))
        c.background.cancel("first", reason="Incorrect identity")
        self.date("replacement", 2, replace(self.birth, blood=(), parents=("a",)))
        self.start()
        c.background.run()
        self.assertEqual(c.people.person("child").development, "Young")
        self.assertEqual(c.background.history("adult")[0].stalled, 1)
        self.replay()

    def test_subsequent_generations_can_be_planned_before_the_first_is_born(self):
        c = self.c
        self.date("first", 1, self.birth)
        self.date("too-soon", 5, Development("child", "Young", "Adult", 2))
        self.date("grown", 21, Development("child", "Young", "Adult", 2))
        echo = BloodTransmission("third", "child", "new", self.gift)
        self.date("next", 24, Birth("bud", Person("Bud"), self.body, ("child", "y"), blood=(echo,)))
        self.start(30)
        c.background.run()
        self.assertEqual(c.background.history("too-soon")[0].stalled, 1)
        self.assertEqual(c.people.person("child").development, "Adult")
        self.assertEqual(c.lineages.descendants("old"), {"child": 1, "bud": 2})
        self.assertEqual([r.state for r in c.lineages.bloodline("first")],
                         ["expressed", "dormant", "expressed"])
        self.assertEqual(c.lineages.source("third").ancestor, "child")
        self.replay()

    def test_site_milestone_prevents_a_journey_that_would_start_before_it(self):
        c = self.c
        c.people.revise_person("a", Person("A", development="Young"), reason="Childhood")
        c.longevity.register("a", 18, reason="An earlier entry")
        c.atlas.set_budget("a", "walk", 5, reason="One walk")
        self.date("adult", 4, Development("a", "Young", "Adult", 18))
        self.plan("walk", 6, Traverse("hill", "shore", 5), period=4, through=10)
        self.start()
        c.background.run()
        self.assertEqual([d.successes for d in c.background.history("walk")], [0, 1])
        self.assertEqual(c.atlas.position("a"), "shore")
        self.replay()

    def test_bloodline_is_independent_of_adoption_and_counts_shared_ancestors_once(self):
        c = self.c
        c.lineages.record("a", ("old",), reason="First line")
        c.lineages.record("b", ("old",), reason="Second line")
        c.lineages.record("x", ("a", "b"), reason="A shared ancestor")
        c.households.recognise("clan", "y", "old", "adopted child", evidence="The elder's seal")
        self.assertEqual(c.lineages.ancestors("x"), {"a": 1, "b": 1, "old": 2})
        self.assertEqual(c.lineages.ancestors("y"), {})
        before = c.dumps()
        for who, parents in (("old", ("x",)), ("a", ("b",)), ("y", ("y",)), ("y", ("a", "a"))):
            with self.assertRaises(ValueError):
                c.lineages.record(who, parents, reason="Contradiction")
        with self.assertRaises(ValueError):
            c.lineages.record("y", ("pc",), reason="Adoptive claim", blood=(self.seed,))
        self.assertEqual(c.dumps(), before)
        self.replay()

    def test_a_missing_manifestation_reserves_the_finding_without_granting_a_gift(self):
        c = self.c
        self.date("dawn", 1, replace(self.birth, blood=(replace(self.seed, share=0),)))
        self.start()
        c.background.run()
        self.assertEqual(c.lives.current("child")["descent/new"], "absent")
        self.assertFalse(c.lineages.source("new").carried)
        self.assertEqual(c.lineages.bloodline("first")[1].state, "absent")
        self.assertFalse(c.gifts.held("child"))
        with self.assertRaises(ValueError):
            c.gifts.grant("new", "y", self.gift, reason="Different gift")
        self.replay()

    def test_a_weighted_draw_is_fixed_before_replay(self):
        with patch("living_wuxia.lineages.randbelow", return_value=1) as draw:
            rare = BloodTransmission("dew", "old", "first", self.gift, share=2, total=7)
            draw.assert_called_once_with(7)
        self.date("dawn", 1, replace(self.birth, blood=(rare,)))
        self.start()
        with patch("living_wuxia.lineages.randbelow", side_effect=AssertionError):
            c = self.replay()
            c.background.run()
            self.replay()
        self.assertEqual(c.lives.history("child")[-1].ticket, 2)
        self.assertEqual(c.gifts.expressions("child"), {"feel"})

    def test_two_births_cannot_spend_the_same_identity_or_existing_purse(self):
        c = self.c
        c.markets.fund("guild", 900, "Collective funds")
        self.date("one", 2, self.birth)
        self.date("two", 2, replace(self.birth, blood=()))
        self.date("collision", 4, replace(self.birth, person="guild", blood=()))
        self.start()
        self.assertIn("person/child", c.background.run().disputed)
        c.background.act("two", reason="The right entry.")
        c.background.run()
        self.assertEqual(c.background.history("one")[0].stalled, 1)
        self.assertFalse(c.gifts.held("child"))
        self.assertEqual(c.markets.balance("guild"), 900)
        with self.assertRaises(KeyError):
            c.people.person("guild")
        self.replay()

    def test_forecast_does_not_authorise_a_protected_passing_or_parentage(self):
        c = self.c
        c.souls.trace("s", "pc", basis="A sitting")
        self.date("birth", 1, replace(self.birth, parents=("pc",), blood=()))
        self.date("death", 2, Passing("pc", "s", "Ashes"))
        self.start()
        c.background.run()
        self.assertFalse(c.lineages.descendants("pc"))
        self.assertEqual(c.people.experience("pc").state, "active")
        self.assertEqual(c.souls.get("s").state, "embodied")
        self.replay()

    def test_failure_spends_once_and_another_experience_can_open_the_seal(self):
        self.carrier()
        c = self.c
        self.plan("attempt", 2, replace(self.open, opened=False, finding="Too cold"),
                  period=2, through=4)
        self.plan("other", 7, replace(self.open, subject="chime", cue="One tone"))
        self.start()
        c.background.run(limit=2)
        self.assertFalse(c.gifts.expressions("a"))
        self.assertEqual(c.reserves.get("a", "qi").amount, 3)
        self.assertEqual(c.background.history("attempt")[-1].successes, 0)
        c.tell("a", "chime", "Bell", "One tone")
        c = self.replay()
        c.background.run()
        self.assertEqual(c.gifts.expressions("a"), {"feel"})
        self.assertEqual(c.reserves.get("a", "qi").amount, 1)
        self.assertEqual(c.lineages.source("new").gift.dormant, "Mist")
        self.assertFalse(c.known("pc"))
        self.replay()

    def test_short_window_wrong_bearer_missing_trait_and_corrected_cue_cost_nothing(self):
        self.carrier()
        c = self.c
        c.tell("b", "air", "Weathervane", "East wind")
        self.plan("too-soon", 1, self.open)
        self.plan("other", 3, self.open, actor="b")
        self.plan("first", 4, self.open)
        self.plan("second", 7, self.open)
        self.start()
        c.background.run(limit=2)
        c.people.change_form("a", replace(self.body, traits=()), reason="The reed wilts.")
        c.background.run(limit=1)
        self.assertEqual(c.lineages.bloodline("first")[1].state, "dormant")
        c.people.change_form("a", self.body, reason="The reed returns.")
        c.tell("a", "air", "The sail", "West wind")
        c.background.run()
        self.assertFalse(c.gifts.expressions("a"))
        self.assertEqual(c.reserves.get("a", "qi").amount, 5)
        self.replay()

    def test_bad_dates_parents_and_weights_leave_the_books_unchanged(self):
        c = self.c
        raw = c.dumps()
        for call in (lambda: replace(self.seed, share=True), lambda: replace(self.seed, ticket=0),
                     lambda: replace(self.seed, total=2, ticket=3),
                     lambda: self.date("bad", 2, replace(self.birth, parents=("missing",))),
                     lambda: self.date("bad", -1, self.birth),
                     lambda: self.date("bad", 1, self.birth, review="no"),
                     lambda: self.date("bad", 2, replace(self.birth, blood=(self.seed, self.seed))),
                     lambda: Passing("a", "s", "Cloth", window=1)):
            with self.assertRaises((TypeError, ValueError)):
                call()
            self.assertEqual(c.dumps(), raw)

    def test_wrong_journal_version_and_altered_birth_record_are_rejected(self):
        self.date("event", 1, self.birth)
        self.start()
        self.c.background.run()
        data = json.loads(self.c.dumps())
        self.assertEqual(data["format"], "lw-36")
        data["format"] = "lw-35"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
        data["format"] = "lw-36"
        event = next(e for e in data["events"] if e[1:3] == ["act", "event"])
        event[4]["choice"]["action"]["blood"][0]["ticket"] = 3
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
