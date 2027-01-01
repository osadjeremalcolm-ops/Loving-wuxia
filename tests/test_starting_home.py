"""The first words belong to the aunt. The first decision belongs to the player."""

import unittest

from living_wuxia import Body, Chronicle, Clause, Person, Say, Step, Travel, TurnAttempt
from living_wuxia.reed_harbour import HOUSEHOLDS, PLACES, WALKS, district
from living_wuxia.starting_home import COINS, STATUS, WORK, family, home


def household(site="ferry", age=12, *, prepare_only=False):
    c = Chronicle()
    district(c)
    family(c, site)
    profile = dict(name="Lin Yu", address="Little Rain", household=site, age=str(age),
                   work=WORK[site][0][0], status=STATUS[site][0][0], coins=COINS[site][0][0])
    c.people.add_person("player", Person(profile["name"], homes=(site,),
                        households=("hearth",), communities=("tern", "hearth")),
                        Body("Human", senses=("hearing", "sight")), place=site)
    c.longevity.register("player", age, reason="A local resident.")
    if prepare_only:
        return c, profile
    return c, home(c, "player", profile)


class HomeTests(unittest.TestCase):
    def replay(self, c):
        state = c.dumps()
        other = Chronicle.loads(state)
        self.assertEqual(state, other.dumps())
        return other

    def test_trade_draws_and_age_edges_preserve_two_kin_and_a_distinct_opening(self):
        openings = set()
        for site, _ in HOUSEHOLDS:
            for draw in (WORK, STATUS, COINS):
                self.assertEqual(len(dict(draw[site])), len(draw[site]))
                self.assertTrue(all(weight > 0 and value for value, weight in draw[site]))
            for age in (12, 60):
                with self.subTest(site=site, age=age):
                    c, scene = household(site, age)
                    c = self.replay(c)
                    self.assertEqual(c.now, 0)
                    self.assertIsNone(c.intervals.current())
                    self.assertFalse(c.requests.pending())
                    self.assertFalse(c.scenes.history("player"))
                    self.assertIn("Reputation", scene.lines)
                    self.assertEqual(c.longevity.exposure("aunt").age, age + 18)
                    self.assertEqual(c.longevity.exposure("cousin").age, age + 3)
                    ties = c.households.kin("hearth", "player")
                    self.assertEqual({k.relation for k in ties}, {"aunt", "cousin"})
                    self.assertEqual(c.markets.balance("player"), int(COINS[site][0][0]))
                    self.assertEqual(c.scenes.speech("first-words").body, "aunt")
                    heard, = c.known("player", scene.subject)
                    self.assertIn("Little Rain", heard.statement)
                    self.assertNotIn(heard.statement, scene.moment)
                    self.assertEqual(c.known("cousin", scene.subject)[0], heard)
                    self.assertFalse(c.known("su", scene.subject))
                    openings.add(scene.moment)
        self.assertEqual(len(openings), 3)

    def test_personal_views_stay_private_and_the_family_does_not_decide_for_the_player(self):
        c, scene = household("clinic")
        pair = c.network.pair("player", "cousin", house="hearth")
        self.assertEqual(len(pair.kin), 1)
        self.assertIn("rivalry", pair.inward.standing)
        self.assertFalse(pair.outward.standing)
        self.assertFalse(c.social.history("player", "aunt"))
        self.assertNotIn(pair.inward.standing["rivalry"], str(scene))
        with self.assertRaises(KeyError):
            c.personality.profiles("player")
        self.assertEqual(c.people.specialists("dispensary bookkeeping", teaching=True),
                         frozenset({"aunt"}))

    def test_home_access_title_and_custody_can_change_independently(self):
        c, _ = household("kiln")
        self.assertTrue(c.households.can_act("hearth", "use bench", "player", place="kiln"))
        self.assertFalse(c.households.can_act("hearth", "lend heirloom", "player"))
        tool = c.markets.ware("heirloom")
        self.assertEqual((tool.owner, tool.holder), ("aunt", "cousin"))
        self.assertEqual(c.keeping.current("heirloom").before, 720)
        raw = c.dumps()
        with self.assertRaises(ValueError):
            c.keeping.restore("heirloom", "player", "aunt", evidence="I am family.")
        self.assertEqual(c.dumps(), raw)
        c.keeping.restore("heirloom", "cousin", "aunt", evidence="Still polished.")
        c = self.replay(c)
        self.assertEqual(c.markets.ware("heirloom").holder, "aunt")
        self.assertEqual(c.households.holder("hearth", "use bench"), "player")

    def test_consuming_a_share_leaves_household_stock_and_coin_independent(self):
        c, _ = household()
        self.assertFalse(c.markets.entries("player"))
        self.assertEqual(c.harvest.available("steamer"), 2)
        self.assertEqual(c.harvest.available("breakfast"), 1)
        c.harvest.use("breakfast", 1, reason="A quick breakfast.")
        c = self.replay(c)
        self.assertEqual(c.harvest.available("breakfast"), 0)
        self.assertEqual(c.harvest.available("steamer"), 2)
        self.assertEqual(c.markets.balance("player"), 0)

    def test_free_reply_and_declared_cargo_use_the_turn_runner(self):
        for site, _ in HOUSEHOLDS:
            c, h = household(site)
            c.scenes.pause("player", h.moment, location=PLACES[site], company=h.company,
                           last=h.subject, awaiting="What do you do?")
            c = self.replay(c)
            words = "Let me think about it."
            reply = Step(Clause("quote", words, "aunt"), Say("morning", "Lin Yu"))
            walk = Step(Clause("act", "Walk to market."), Travel(
                site + "-market", carry=(("kit", 2), ("breakfast", 1))), location="Bell Market")
            c.turns.plan("out", "player", "Answer, then walk.", (reply, walk),
                         limits="Bring the wrapped food and the kit.")
            self.assertEqual(c.turns.run("out").reason, "complete")
            c = self.replay(c)
            self.assertEqual(c.now, WALKS[site])
            self.assertEqual(c.known("aunt", "morning")[-1].statement, words)
            self.assertEqual(c.harvest.lot("turn/out/2/cargo/1").quantity, 2)
            self.assertEqual(c.harvest.lot("turn/out/2/cargo/2").place, "market")
            self.assertEqual(c.harvest.available("kit"), 0)
            self.assertFalse(c.households.can_act("hearth", "use bench", "player", place=site))
            self.assertEqual(c.markets.ware("heirloom").place, site)

    def test_cousin_can_finish_a_first_trial_while_player_waits(self):
        for site, _ in HOUSEHOLDS:
            c, _ = household(site)
            wait = Step(Clause("act", "Watch the rain."),
                        TurnAttempt("Wait", "The roof still drips.", basis="Under cover."),
                        duration=9)
            c.turns.plan("rain", "player", "Wait a while.", (wait,), limits="No reply.")
            self.assertEqual(c.turns.run("rain").reason, "complete")
            c = self.replay(c)
            self.assertEqual(c.training.get("home-craft").completed, ("first try",))
            self.assertEqual(c.training.get("home-craft").spent, 6)
            self.assertEqual(c.personality.history("first-light")[0].owner, "cousin")
            self.assertFalse(c.social.history("player", "cousin"))
            self.assertEqual(len(c.known("aunt", "morning")), 1)

    def test_wrong_home_age_or_purse_cannot_partially_create_relatives(self):
        c, profile = household("ferry", prepare_only=True)
        raw = c.dumps()
        for edits in (dict(household="clinic"), dict(coins="-1"), dict(age="60"),
                      dict(name="Someone else")):
            with self.assertRaises(ValueError):
                home(c, "player", {**profile, **edits})
            self.assertEqual(raw, c.dumps())
        home(c, "player", profile)
        self.replay(c)

    def test_existing_money_and_a_second_opening_cannot_duplicate_personal_possessions(self):
        c, profile = household("clinic", prepare_only=True)
        c.markets.fund("player", 10, "An earlier start.")
        raw = c.dumps()
        with self.assertRaises(ValueError):
            home(c, "player", profile)
        self.assertEqual(c.dumps(), raw)
        c, profile = household(prepare_only=True)
        home(c, "player", profile)
        raw = c.dumps()
        with self.assertRaises(ValueError):
            home(c, "player", profile)
        self.assertEqual(c.dumps(), raw)
