"""The guild can recommend people. Only Lin can spend the lesson fee."""

from dataclasses import replace
import unittest

from living_wuxia import Body, Census, Change, Chronicle, Count
from living_wuxia.intervals import Turning
from living_wuxia.wickfire import PRIVATE, SKILL, START, hire_guest, join_circle, teachers, wickfire


class WickfireTests(unittest.TestCase):
    def test_visiting_teacher_changes_the_home_roll_once(self):
        c = wickfire()
        keys = ("middle-reach", "long-loom", "reed-sky")
        prior = {key: c.practitioners.current(key) for key in keys}
        c.progression.change("jin", "regression", surviving=2, functions=(SKILL,),
                             basis="A damaged reserve", reason="Lost the crossing.")
        c = Chronicle.loads(c.dumps())
        self.assertEqual(c.practitioners.current("willowwake").at(3), Count(7))
        self.assertFalse(c.standards.distributions("quay"))
        for key, before in prior.items():
            after = c.practitioners.current(key)
            self.assertEqual(after.at(2), before.at(2) + Count(1))
            self.assertEqual(after.at(3), before.at(3) - Count(1))
            self.assertEqual(after.at_least(1), before.at_least(1))
        self.assertNotIn("jin", teachers(c).present)

    def test_one_teacher_away_one_visiting_one_not_taking_pupils(self):
        c = wickfire()
        before = c.dumps()
        offer = teachers(c)
        self.assertEqual(c.censuses.latest("willowwake").totals,
                         Census(4200, absent=1, day_visitors=1))
        self.assertEqual(c.censuses.latest("quay").totals,
                         Census(18000, absent=1, day_visitors=1))
        self.assertEqual((offer.at, offer.qualified_population), (Count(7), Count(8)))
        self.assertEqual(c.standards.current("willowwake").at(4), Count(1))
        self.assertEqual(offer.residents, {"yan", "rong"})
        self.assertEqual(offer.away, {"rong"})
        self.assertEqual(offer.present, {"yan", "jin"})
        self.assertEqual(offer.visitors, {"jin"})
        self.assertEqual(c.people.owner("moth"), "jin")
        self.assertEqual(c.progression.get("wei").rank, 4)
        self.assertIn("wei", c.people.specialists(SKILL, available=True))
        self.assertNotIn("Rong", c.scenes.inspect())
        self.assertNotIn("Foundation", c.scenes.inspect())
        self.assertFalse(c.known("lin", SKILL))
        self.assertEqual(c.dumps(), before)
        self.assertEqual(teachers(Chronicle.loads(before)), offer)

    def test_different_prices_time_and_witnesses_without_instant_learning(self):
        initial = wickfire().dumps()
        for choose, offer, spared, paid, clue, other in (
            (join_circle, "circle", 2, 0, "gust", "jin"),
            (hire_guest, "private", 14, 3, "reflection", "yan"),
        ):
            c = Chronicle.loads(initial)
            apprentice = c.progression.get("lin")
            self.assertFalse(c.social.agreed(offer))
            result = choose(c)
            self.assertTrue(c.social.agreed(offer))
            self.assertEqual(c.intervals.next_at("dusk") - result.local, spared)
            self.assertEqual(c.people.experience("lin").elapsed, 20 - spared)
            self.assertEqual(c.markets.balance("lin"), 5 - paid)
            self.assertEqual(c.markets.balance("jin"), paid)
            self.assertIn(clue, c.scenes.inspect(topic=SKILL))
            self.assertFalse(c.known(other, "wick"))
            self.assertEqual(c.progression.get("lin"), apprentice)
            self.assertNotIn(SKILL, c.progression.available("lin"))
            after = c.dumps()
            replay = Chronicle.loads(after)
            self.assertEqual(replay.scenes.resume(), result)
            for repeat in (join_circle, hire_guest):
                with self.assertRaises(ValueError):
                    repeat(replay)
            self.assertEqual(replay.dumps(), after)

    def test_eligibility_is_rechecked_before_payment_or_acceptance(self):
        for change in ("withdraw", "busy", "sealed", "away", "rank", "eyes", "price",
                       "poor", "interruption", "recount"):
            c = wickfire()
            if change == "withdraw":
                c.social.answer("private", "jin", "withdraw")
            elif change == "busy":
                c.people.set_practice("jin", SKILL, replace(c.people.practice("jin", SKILL),
                                      available=False), reason="The guild needs a repair.")
            elif change == "sealed":
                c.progression.influence("seal", "jin", "seal", (SKILL,), source="Rain seal")
                self.assertNotIn("jin", teachers(c).present)
            elif change == "away":
                c.atlas.locate("jin", "quay", reason="Only the paper moth remains.")
                self.assertIn("jin", c.people.present("willowwake"))
            elif change == "rank":
                c.progression.change("jin", "regression", surviving=2, functions=(SKILL,),
                                     basis="A damaged reserve", reason="Lost the crossing.")
                self.assertNotIn("jin", teachers(c).present)
            elif change == "eyes":
                c.people.change_form("lin", Body("Human", senses=("hearing",)), reason="Blindfold")
            elif change == "price":
                c.services.set("private", replace(PRIVATE, price=4), reason="New guild fee")
            elif change == "poor":
                c.markets.pay("lin", "wei", 4, "An old debt")
            elif change == "interruption":
                c.intervals.schedule("skiff", Turning("sky", START + 2, "A skiff", "Who arrived?"))
            else:
                c.censuses.project("willowwake", Change(births=1), source="Another resident")
            c.scenes.pause("lin", "A raindrop strikes the screen.", location="Lamp yard")
            before = c.dumps()
            with self.subTest(change=change), self.assertRaises(ValueError):
                hire_guest(c)
            self.assertEqual(c.dumps(), before)

    def test_only_the_shorter_lesson_fits_before_the_next_call(self):
        c = wickfire()
        c.change_rate("sky", 2, reason="Two local minutes")
        c.intervals.schedule("horn", Turning("sky", START + 8, "A horn", "A boat in trouble?"))
        c.scenes.pause("lin", "A skiff rounds the bend.", location="Lamp yard")
        before = c.dumps()
        with self.assertRaises(ValueError):
            join_circle(c)
        self.assertEqual(c.dumps(), before)
        start = c.now
        self.assertEqual(hire_guest(c).local, START + 6)
        self.assertEqual(c.now - start, 3)

    def test_the_local_teacher_loses_her_reserve_and_the_guest_can_still_teach(self):
        c = wickfire()
        c.progression.change("yan", "regression", surviving=2, functions=(SKILL,),
                             basis="The supply no longer holds", reason="Winter injury")
        c.scenes.pause("lin", "Yan folds her apron.", location="Lamp yard")
        c = Chronicle.loads(c.dumps())
        offer = teachers(c)
        self.assertEqual((offer.at, offer.qualified_population), (Count(6), Count(7)))
        self.assertEqual(offer.present, {"jin"})
        self.assertEqual(offer.residents, {"rong"})
        self.assertEqual(c.practitioners.current("middle-reach").at(3), Count(1079))
        before = c.dumps()
        with self.assertRaises(ValueError):
            join_circle(c)
        self.assertEqual(c.dumps(), before)
        self.assertEqual(hire_guest(c).local, START + 6)
