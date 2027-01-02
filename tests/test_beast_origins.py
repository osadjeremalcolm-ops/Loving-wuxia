"""A playable wild animal keeps the same identity through growth and replay."""

from unittest import TestCase

from living_wuxia import Chronicle, WorldDraft, start_world, verify_campaign
from living_wuxia.progression import Demonstration


class BeastOpenings(TestCase):
    def test_ordinary_carp_can_train_and_make_a_natural_crossing(self):
        d = WorldDraft(choices={"people": "carp", "age": 0, "name": "Little Reed"}).fill(seed=82)
        self.assertEqual(d.plan("location")["tier"], "inland")
        self.assertNotIn("purse", d.preview())
        c = WorldDraft.loads(d.dumps()).start()
        self.assertEqual(c.dumps(), d.start().dumps())
        b, person = c.beasts.get("player"), c.people.person("player")
        self.assertEqual(b.territory, (c.atlas.position("player"),))
        self.assertEqual((person.homes, person.development), (b.territory, b.maturity))
        self.assertFalse(person.households or person.communities or person.occupations or person.languages)
        self.assertEqual(c.markets.balance("player"), 0)
        self.assertFalse(c.scenes.resume().last)
        self.assertIn("water vibration", c.people.body("player").senses)
        self.assertEqual(c.instinct.profile("player").native.pool, "stamina")
        self.assertFalse(c.energy.profile("player").amount)
        self.assertFalse(c.progression.get("player").rank)
        initial = c.reserves.get("player", "stamina").amount
        c.advance(3)
        c.instinct.practise("first", "player", "movement", minutes=3, cost=1, quality=3,
                            faculty="swim", evidence="Held position in the eddy.")
        self.assertEqual(c.reserves.get("player", "stamina").amount, initial - 1)
        self.assertTrue(c.cultivation.contributions("player"))
        c.progression.offer("tail", "player", "Unaided stroke", kind="natural")
        c.progression.resolve("tail", "success", Demonstration(
            "The tail stays straight against the returning tide.", "Own stroke",
            "independent", "Holding against the current"), changes="Tail holds a heavier load.")
        self.assertEqual(c.instinct.profile("player").rank, 1)
        self.assertEqual(c.cultivation.get("player").stage, "newly advanced")
        self.assertEqual(c.beasts.get("player"), b)
        c.scenes.pause("player", "The willow shifts.", location="The shallows", awaiting="What next?")
        self.assertEqual(verify_campaign(c.dumps()).stop, "scene")

    def test_species_has_no_rank_ceiling_or_automatic_body_knowledge(self):
        for rank in range(31):
            with self.subTest(rank=rank):
                c = start_world(seed="ridge", blueprint={
                    "people": "wolf", "rank": rank, "age": 1, "spirit_beast.maturity": "Cub"})
                p = c.instinct.profile("player")
                self.assertEqual((p.species, p.rank, p.maturity), ("wolf", rank, "Cub"))
                self.assertEqual(p.age, 365 * 24 * 60)
                self.assertEqual(p.active, 0)
                self.assertIn("smell", c.people.body("player").senses)
                self.assertEqual(p.native.pool, "qi" if rank >= 2 else "stamina")
                self.assertEqual(c.cultivation.get("player").stage, "middle" if rank else "early")
                if rank in (2, 11, 30):
                    self.assertEqual(c.energy.profile("player").centre, "rib cage")
                    self.assertEqual(Chronicle.loads(c.dumps()).instinct.profile("player"), p)

    def test_custom_body_private_ancestry_and_place(self):
        b = {"people": "mist-deer", "age": 2380, "rank": 11, "name": "Fan",
             "spirit_beast": {
                 "species": "Mist deer", "bloodline": "Veiled ancestor", "core": "Frost knot",
                 "history": "Strayed beyond a bank of fog.", "intelligence": "Maps returns",
                 "aim": "Rejoin the summer herd", "centre": "antler", "point": "hoof",
                 "native": {"outlet": 11, "diet": ["Mist plum"]}},
             "body": {"senses": ["mist pressure"], "needs": ["night dew"]},
             "history": "Held the mist around the fawns.", "functions": ["shelter herd"],
             "location": {"beyond": "The moving grove"}, "scene": {"moment": "The dew rises."}}
        c = start_world(blueprint=b, seed=1)
        self.assertEqual(c.beasts.species("mist-deer").perception, "mist pressure")
        self.assertEqual(c.beasts.species("mist-deer").habitat, "The moving grove")
        self.assertEqual(c.beasts.get("player").core, "Frost knot")
        self.assertEqual(c.energy.profile("player").centre, "antler")
        self.assertEqual(c.instinct.profile("player").available, 11)
        self.assertEqual(c.people.body("player").needs, ("night dew",))
        self.assertIn("shelter herd", c.progression.get("player").functions)
        view = c.panels.folio() + c.continuity.player().render()
        self.assertNotIn("Veiled ancestor", view)
        self.assertIn("The dew rises.", view)
        self.assertEqual(verify_campaign(c.dumps()).stop, "scene")

    def test_animal_residents_can_opt_out_or_take_a_wild_start(self):
        for people in ("crane", "eel", "fox"):
            b = {"people": people, "age": 19}
            regular = start_world(blueprint=b, seed=9)
            self.assertEqual(regular.beasts.get("player").species, people)
            self.assertTrue(regular.people.person("player").languages)
            self.assertIsNone(regular.cultivation.get("player"))
            opt = start_world(blueprint=dict(b, spirit_beast={"mode": "none"}), seed=9)
            with self.assertRaises(KeyError):
                opt.beasts.get("player")
            self.assertEqual(opt.people.body("player"), regular.people.body("player"))
            wild = start_world(blueprint=dict(b, spirit_beast={"mode": "wild"}), seed=9)
            self.assertFalse(wild.people.person("player").languages)
            self.assertEqual(wild.instinct.profile("player").species, people)
            self.assertFalse(wild.scenes.resume().company)

    def test_chosen_path_uses_live_reserve_and_replays_for_either_opening(self):
        for kind in ("wolf", "human"):
            b = {"people": kind, "rank": 11, "age": 673, "cultivation": {
                "path": "Silent hunt", "stage": "late", "evidence": "Kept two voices apart.",
                "refinement": 29, "achievement": 24, "integration": 12, "aptitude": 125}}
            c = start_world(blueprint=b, seed="test")
            progress = c.cultivation.get("player")
            self.assertEqual((progress.stage, progress.progress, progress.aptitude), ("late", 65, 125))
            profile = c.energy.profile("player")
            self.assertEqual(profile.capacity, 1_400_000_000_000)
            self.assertEqual(profile.amount, 1_000_000_000_000)
            self.assertEqual(Chronicle.loads(c.dumps()).cultivation.get("player"), progress)
            self.assertEqual(verify_campaign(c.dumps()).stop, "scene")

    def test_inconsistent_or_unsupported_histories_are_rejected(self):
        for extra in ({"spirit_beast.mode": "unknown"}, {"birth": "cultivation-clan"},
                      {"family": {"kind": "birth"}}, {"site": "missing"},
                      {"rank": 0, "spirit_beast": {"native": {"pool": "qi"}}},
                      {"spirit_beast": {"territory": ["missing"]}},
                      {"cultivation": {"path": "Moon", "stage": "late"}},
                      {"scene": {"speaker": "vendor", "words": "Good day."}, "site": "market"}):
            with self.subTest(extra=extra), self.assertRaises((KeyError, ValueError)):
                start_world(blueprint=dict(people="wolf", **extra), seed=7)
