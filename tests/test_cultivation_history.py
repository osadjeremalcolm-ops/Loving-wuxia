"""A keeper's premise can be far ahead of a population comparison."""

from unittest import TestCase

from living_wuxia import Chronicle, WorldDraft, start_world
from living_wuxia.cultivation_history import generate_history
from living_wuxia.era_scale import YEAR
from living_wuxia.lifetime_scale import LIFE_SCALES, example_rank
from living_wuxia.verification import verify_campaign


class CultivationHistoryTests(TestCase):
    def test_every_comparison_inverts_without_truncating_the_late_realms(self):
        for row in LIFE_SCALES[1:]:
            for pace, age in row.attainment._asdict().items():
                with self.subTest(rank=row.rank, pace=pace):
                    self.assertEqual(example_rank(age, pace), row.rank)
                    self.assertEqual(example_rank(age - 1, pace), row.rank - 1)
                    story = generate_history(age, row.rank, pace=pace)
                    self.assertEqual(story.route, "practice")
                    self.assertEqual(story.crossings, tuple(
                        getattr(s.attainment, pace) for s in LIFE_SCALES[1:row.rank + 1]))
                    self.assertTrue(story.function and story.proof and story.price)
            at_birth = generate_history(0, row.rank)
            self.assertEqual(at_birth.crossings, (0,) * row.rank)
            self.assertEqual(at_birth.route, "inheritance")

    def test_six_hundred_is_an_ordinary_success_at_domain_formation(self):
        d = WorldDraft(choices={"age": 600, "career.pace": "practitioner",
                                "talent": "Typical or below"}).fill(seed=23)
        story = d.career()
        self.assertEqual(story.rank, 11)
        self.assertEqual(story.crossings[-2:], (250, 600))
        c = WorldDraft.loads(d.dumps()).start()
        review = c.lifetime_balance.review("player")
        self.assertEqual(review.background, story)
        self.assertEqual(review.state.current.name, "Domain Formation")
        self.assertEqual(review.aptitude.aptitude, "Typical or below")
        self.assertEqual(review.life.age, 600)
        self.assertEqual(review.life.mind_years, 0)
        self.assertEqual(review.path[0].years, (400, 200, 80))
        self.assertEqual(c.progression.history("player"), (review.state,))
        self.assertIn("practitioner 600", review.render())
        c.advance(5 * YEAR)
        self.assertEqual(c.lifetime_balance.background("player"), story)
        self.assertEqual(c.progression.get("player").rank, 11)
        self.assertEqual(c.longevity.exposure("player").age, 605)

    def test_ten_year_old_can_begin_at_the_summit_with_a_private_cause(self):
        d = WorldDraft(choices={"age": 10, "people": "human", "rank": 30,
                                "talent": "Typical or below"}).fill(seed="rain")
        story = d.career()
        self.assertEqual(story.route, "inheritance")
        self.assertEqual(story.crossings, (10,) * 30)
        self.assertNotIn(story.cause, d.preview())
        c = d.start()
        review = c.lifetime_balance.review("player")
        self.assertEqual(review.life.age, 10)
        self.assertEqual(review.state.current.name, "Origin Ancestor")
        self.assertEqual(review.state.functions, (story.function,))
        self.assertEqual(review.state.basis, story.proof)
        self.assertEqual(review.path, ())
        self.assertIsNone(c.training.get("foundation").target)
        self.assertIn(story.price, review.render())
        self.assertNotIn(story.price, c.continuity.player().render())
        self.assertNotIn(story.cause, c.panels.folio())
        self.assertEqual(c.now, 0)
        self.assertEqual(c.reserves.get("player", "qi").amount, 10**63)
        loaded = Chronicle.loads(c.dumps())
        self.assertEqual(loaded.lifetime_balance.review("player"), review)
        verify_campaign(c.dumps())

    def test_seclusion_preserves_authored_evidence_and_independent_clocks(self):
        c = start_world(seed=3, blueprint={
            "age": 8, "rank": 20, "functions": ["maintain a border"],
            "history": "The third boundary held after the clock stopped.",
            "career": {"pace": "genius", "route": "seclusion", "attained": 6,
                       "years": 12_000, "cause": "A day inside lasted a century.",
                       "price": "The keeper of the clock is missing."}})
        review = c.lifetime_balance.review("player")
        story = review.background
        self.assertEqual((story.attained, story.crossings[-1]), (6, 12_000))
        self.assertEqual(review.state.functions, ("maintain a border",))
        self.assertEqual(review.state.basis, story.proof)
        self.assertEqual(review.target.rank, 21)
        self.assertEqual(c.training.get("foundation").target, "Heaven Thread")
        self.assertEqual(review.life.age, 8)
        self.assertEqual(review.life.mind_years, 0)
        self.assertEqual(c.training.get("foundation").spent, 0)
        self.assertIsNone(review.life.forecast.remaining)
        self.assertTrue(review.life.forecast.renewal.depends_on)

    def test_kin_instructors_and_contacts_use_the_same_authority(self):
        c = start_world(seed=3, blueprint={
            "age": 15, "rank": 1, "arrival": "transmigrated", "prior_rank": 30,
            "family": {"kind": "birth", "members": [
                {"role": "sibling-1", "age": 10, "rank": 30, "state": "home"}]},
            "clan": {"kind": "cultivation", "rank": 11},
            "sect": {"kind": "disciple", "rank": 30, "teacher_age": 10,
                     "career": {"price": "The register still bears the drowned master's seal."}},
            "contacts": [{"name": "Min", "history": "Met at the ferry.", "role": "rival",
                          "view": "Curious", "age": 600, "career": {"pace": "practitioner"}},
                         {"name": "Yi", "history": "Former neighbour.", "role": "friend",
                          "view": "Nostalgic", "rank": 11, "functions": ["raise a rain wall"]}]})
        self.assertEqual(c.progression.get("before/player").rank, 30)
        self.assertEqual(c.progression.get("player").rank, 1)
        for who, age, rank in (("sibling-1", 10, 30), ("sect/teacher", 10, 30),
                               ("birth-clan/teacher", 600, 11), ("contact/0", 600, 11),
                               ("contact/1", 600, 11)):
            with self.subTest(who=who):
                report = c.lifetime_balance.review(who)
                self.assertEqual((report.life.age, report.state.rank), (age, rank))
                self.assertIn(report.background.function, report.state.functions)
                self.assertEqual(c.reserves.get(who, "qi").amount, 10**12 if rank == 11 else 10**63)
                self.assertEqual(c.reserves.get(who, "stamina").outlet, 12 if rank == 11 else 36)
        self.assertEqual(c.progression.get("contact/1").functions, ("raise a rain wall",))
        self.assertNotIn("Former neighbour", c.progression.get("contact/1").basis)
        self.assertNotIn("drowned master", c.continuity.player().render())
        self.assertIn("drowned master", c.lifetime_balance.review("sect/teacher").render())
        verify_campaign(c.dumps())

    def test_ordinary_openings_and_full_existing_premises_keep_their_own_basis(self):
        for choices in ({"rank": 0, "age": 600}, {"rank": 3, "age": 15},
                        {"rank": 30, "age": 10, "history": "The seed took root.",
                         "functions": ["found a sky"]}):
            c = start_world(seed=4, blueprint=choices)
            self.assertIsNone(c.lifetime_balance.background("player"))
            self.assertEqual(c.progression.get("player").rank, choices["rank"])
        child = start_world(seed=1, blueprint={"age": 0, "training": "teacher"})
        self.assertEqual(child.progression.get("player").rank, 2)
        self.assertEqual(child.lifetime_balance.background("player").attained, 0)

    def test_only_structural_errors_block_a_career(self):
        for career in ({"attained": 11}, {"attained": False}, {"years": -1}, {"cause": ""},
                       {"route": "practice", "years": 1}, {"price": None, "influence": 7},
                       {"route": "typo"}, {"pace": "typo"}, {"route": "inheritance", "years": 2}):
            with self.subTest(career=career), self.assertRaises(ValueError):
                WorldDraft(choices={"age": 10, "rank": 30, "career": career}).fill(seed=3)
        with self.assertRaises(ValueError):
            generate_history(15, 0, attained=0)
