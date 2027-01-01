"""One creation path from a mixed keeper premise to consequential ordinary play."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from living_wuxia import (Archive, CharacterDraft, Chronicle, WorldDraft, new_campaign,
                          new_draft, start_world, verify_campaign)
from living_wuxia.__main__ import main
from living_wuxia.save_files import read_journal


class UniversalCreation(TestCase):
    def test_first_request_fixes_just_the_premise_and_can_be_reviewed(self):
        choices = dict(age=15, gender="Male", birth="cultivation-clan")
        draft = new_draft(origin="world", choices=choices, concept="Private planning note.")
        partial = CharacterDraft.loads(draft.dumps())
        self.assertEqual(partial.remaining(), ("world",))
        draft = partial.fill(seed=0)
        p = draft.facts()
        self.assertEqual((p["age"], p["gender"]), ("15", "Male"))
        self.assertIn(p["clan"], draft.preview())
        self.assertNotIn("Private planning note", draft.preview())
        self.assertFalse(any(k in draft.preview() for k in ("potential", "weapon", "quality")))
        saved = draft.dumps(compact=True)
        again = WorldDraft.loads(saved)
        self.assertEqual(again.facts(), p)
        c = again.start()
        self.assertIn("player", c.institutions.members("birth-clan"))
        self.assertEqual(c.longevity.exposure("player").age, 15)
        self.assertEqual(c.dumps(), draft.start().dumps())
        with self.assertRaises(ValueError):
            again.start()
        with self.assertRaises(ValueError):
            CharacterDraft.loads(c.dumps())
        with self.assertRaises(ValueError):
            CharacterDraft.loads(saved.replace("Private planning note.", ""))
        data = json.loads(saved)
        next(r for r in data["events"] if r[3:4] == ["resolved/location"])[4] = "{}"
        with self.assertRaises(ValueError):
            CharacterDraft.loads(json.dumps(data))

    def test_seeded_weighting_and_reviewed_reroll_do_not_rewrite_the_family(self):
        plan = {"weights": {"root": {"Void": 1, "Water": 4}, "people": {"crane": 1}},
                "training": "teacher", "location": {"habitat": "sky"}}
        d = WorldDraft(choices=plan)
        plan["weights"]["people"]["human"] = 100
        before = d.dumps()
        with self.assertRaises(ValueError):
            d.fill(seed=32, tickets={"root": 6})
        self.assertEqual(d.dumps(), before)
        d.fill(seed=32, tickets={"root": 1})
        p = d.facts()
        self.assertEqual(p["people"], "crane")
        self.assertGreaterEqual(int(p["age"]), 36)
        self.assertEqual(p["root"], "Water")
        d.reroll("root", ticket=5, reason="Player requested a fresh affinity draw.")
        self.assertEqual(d.facts(), dict(p, root="Void"))
        c = CharacterDraft.loads(d.dumps()).start()
        self.assertEqual(c.roots.root("player").affinities, ("Void",))
        self.assertNotIn("Void", c.lives.panel("player"))
        self.assertEqual(c.progression.get("player").rank, 2)

    def test_new_mind_empty_sect_and_only_selected_memories(self):
        c = start_world(seed="ink", blueprint={
            "people": "human", "age": 21, "gender": "Male", "arrival": "transmigrated",
            "prior_name": "Unspoken Name", "prior_rank": 11, "rank": 0,
            "memories": ["Clock hands on a dark wall.", "A thread of light."],
            "sect": {"kind": "founder", "members": 0, "grounds": "ruined",
                     "name": "Seven Ropes Sect", "previous": "Copper Wind"},
            "family": {"kind": "birth", "history": "The creditor is my uncle."},
            "keeper": "Watch for seal forgery."})
        self.assertEqual(c.atlas.position("player"), "beyond")
        self.assertEqual(c.organisations.report("founding").direct, 1)
        self.assertEqual(c.progression.get("before/player").rank, 11)
        self.assertEqual(c.progression.get("player").rank, 0)
        self.assertEqual(len(c.souls.recollections("player")), 2)
        view = c.continuity.player().render() + c.panels.folio()
        self.assertIn("A thread of light.", view)
        for secret in ("The creditor is my uncle.", "Unspoken Name", "seal forgery"):
            self.assertNotIn(secret, view)
        self.assertIn("seal forgery", c.continuity.keeper().render())
        self.assertIn("Copper Wind", view)
        c.exploration.go("market")
        c.exploration.go("grounds")
        self.assertEqual(c.atlas.position("player"), "beyond")
        self.assertGreater(verify_campaign(c.dumps()).panels, 1)

    def test_prior_life_is_history_not_an_active_rank_or_automatic_disclosure(self):
        c = start_world(seed="mountain", blueprint={
            "people": "human", "name": "Mu Xu", "age": 15, "rank": 0, "arrival": "reincarnated",
            "prior_name": "The Ash Emperor", "prior_rank": 20, "memories": ["A broken throne."],
            "family": {"kind": "birth", "status": "declining", "ordinal": "son", "order": 7,
                       "belief": "He will never open his meridians."},
            "talent": "Genius", "location": {"polity": "Pale Summit Empire", "biome": "heights"}})
        self.assertEqual(c.progression.get("player").highest, 0)
        self.assertEqual(c.roots.potential("player", "cultivation").aptitude, "Genius")
        self.assertIn("family opinion", c.social.standing("parent", "player"))
        self.assertIn("Ash Emperor", c.continuity.keeper().render())
        self.assertNotIn("Ash Emperor", c.continuity.player().render())
        self.assertEqual(len(c.known("player", "before")), 1)
        self.assertFalse(c.known("parent", "before"))
        self.assertNotIn("Genius", c.panels.folio())

    def test_advanced_life_has_actual_property_art_gift_and_debt(self):
        c = start_world(seed="threshold", blueprint={
            "rank": 20, "age": 7950, "history": "Held one border open through a full eclipse.",
            "functions": ["maintain a border"], "stamina": 24, "qi": 10, "qi_outlet": 2,
            "coins": 9, "family": {"kind": "none"}, "clan": {"kind": "none"},
            "sect": {"kind": "none"}, "body": {"form": "Moon hare", "pace": 5},
            "gifts": [{"name": "Silver eye", "kind": "bloodline", "origin": "Grey march",
                       "seat": "eye", "passive": "Sees a pale arc.", "trained": "Trace the arc.",
                       "limit": "Fails in rain.", "development": "Follow reflections.",
                       "expressions": ["silver sight"]}],
            "arts": [{"ability": {"name": "Test a gate", "origin": "Border post",
                      "action": "Trace the arch.", "subject": "a gate", "effect": "Find cracks.",
                      "burden": "Qi", "continuance": "Once", "resistance": "Mist",
                      "growth": "Read two at once.", "functions": ["maintain a border"]},
                      "evidence": "Passed the border examination.", "costs": {"qi": 2}}],
            "items": [{"name": "White stone", "stone": {"origin": "Pool", "purity": "Clouded",
                       "stability": "Sound", "unit": "drop", "capacity": 3, "charge": 2,
                       "character": "Cool"}},
                      {"name": "A rubbing", "legacy": {"name": "Tracks", "giver": "Hu",
                       "competence": "Guide", "motive": "Teach", "intended": "Guards",
                       "recognition": "Badge", "preservation": "Wax", "parts": ["path"]}}],
            "debt": {"principal": 3, "total": 4, "due": 60, "terms": "Repay at the stall."}})
        self.assertEqual(c.progression.get("player").rank, 20)
        self.assertEqual(c.people.body("player").form, "Moon hare")
        self.assertIn("silver sight", c.gifts.expressions("player"))
        self.assertEqual(c.markets.balance("player"), 9)
        c.markets.settle("origin/debt", 4, "Repay the note.")
        self.assertEqual(c.markets.balance("player"), 5)
        self.assertEqual(c.markets.outstanding("origin/debt"), 0)
        self.assertEqual(c.markets.drain("origin/item/0", "player", 1, "Inspect the charge."), 1)
        self.assertFalse(c.legacies.admitted("origin/item/1", "player", "path"))
        with self.assertRaisesRegex(ValueError, "outlet"):
            c.arts.invoke("overreach", "origin/art/0", "player", target="gate", result="Read.",
                          costs={"qi": 3})
        c.arts.invoke("read", "origin/art/0", "player", target="gate", result="One hairline crack.")
        self.assertEqual(c.reserves.get("player", "qi").amount, 8)
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_custom_speaker_and_gm_context_persist_across_an_archive_turn(self):
        c = new_campaign(origin="world", seed="mist", choices={
            "family": {"kind": "none"}, "site": "market",
            "contacts": [dict(name="Mao", role="Rival", history="We shared a master.",
                              view="Would trade places.", secret="The seal is a fake.")],
            "scene": dict(moment="The seal lies between two cups.", speaker="contact/0",
                          words="Which of us should take it?", company=["contact/0"])})
        self.assertEqual(c.scenes.resume().company, ("Mao",))
        self.assertNotIn("fake", c.continuity.player().render())
        self.assertIn("fake", c.continuity.keeper("confidence").render())
        with TemporaryDirectory() as directory:
            archive = Archive(Path(directory) / "start.db", "mist", rules="local")
            archive.start(c)
            saved = archive.load().session()
            saved.turns.respond("answer", "Where did you find it?")
            self.assertIn("Where did you find it?", saved.scenes.inspect())
            verify_campaign(saved.dumps())
        self.assertFalse(c.directions.scope("player").allows)

    def test_incompatible_presets_and_invalid_inputs_fail_before_entering(self):
        for plan in ({"age": True}, {"unknown": "1"}, {"rank": 31}, {"rank": -1},
                     {"birth": "cultivation-clan", "clan": {"kind": "none"}},
                     {"memories": ["A second life."]}, {"rank": 0, "qi": 5},
                     {"people": "fox", "weights": {"people": {"human": 1}}},
                     {"scene": {"speaker": "parent", "words": "Hello"}, "family": {"kind": "none"}},
                     {"founding": "ruined-sect", "site": "market"}, {"root": "Impossible"}):
            with self.subTest(plan=plan), self.assertRaises(ValueError):
                start_world(seed=1, blueprint=plan)

    def test_cli_draft_and_direct_entry_match(self):
        def cli(*args):
            with patch("sys.argv", ["living_wuxia", *map(str, args)]), redirect_stdout(StringIO()):
                main()

        with TemporaryDirectory() as folder:
            spec, plan, game = (Path(folder) / x for x in ("plan.json", "draft.gz", "start.json.gz"))
            spec.write_text('{"age":15,"clan":{"kind":"cultivation"}}')
            cli("--create", "--blueprint", spec, "--form", "human", "--choose",
                "family.order", "2", "--fill", "--seed", "8", "--save", plan)
            cli("--create", plan, "--enter", "--save", game)
            c = start_world(seed=8, blueprint={"age": 15, "clan": {"kind": "cultivation"},
                                              "family.order": "2", "people": "human"})
            self.assertEqual(read_journal(game), c.dumps(compact=True))
            spec.write_text('{"age":15,"age":17}')
            with redirect_stderr(StringIO()), self.assertRaises(SystemExit):
                cli("--new", "--blueprint", spec)

    def test_contacts_can_hold_a_note_and_a_former_creditor_needs_a_successor(self):
        loan = dict(principal=3, total=5, due=200, terms="After the ferry returns.")
        c = start_world(seed=1, blueprint={
            "age": 15, "rank": 2, "debt": dict(loan, creditor="contact/0"),
            "contacts": [dict(name="Ri", role="Ferryman", view="Pays late.",
                              history="He paid my fare last winter.")]})
        self.assertEqual(c.markets.creditor("origin/debt"), "contact/0")
        self.assertNotIn("taught", c.progression.get("player").basis)
        with self.assertRaisesRegex(ValueError, "creditor"):
            start_world(seed=1, blueprint={"family": {"kind": "orphan"},
                                          "debt": dict(loan, creditor="parent")})

    def test_early_childhood_and_limited_reserves(self):
        child = start_world(seed="nursery", blueprint={"age": 0})
        self.assertEqual(child.people.person("player").occupations, ("dependent child",))
        self.assertEqual(child.progression.get("player").rank, 0)
        c = start_world(seed=1, blueprint={"rank": 3, "qi_capacity": 1})
        self.assertEqual(c.reserves.get("player", "qi").amount, 1)
        for i in range(10):
            d = WorldDraft(choices={"age": 30, "training": "teacher"}).fill(seed=i)
            self.assertIn(d.facts()["people"], ("human", "eel"))
            plan = d.plan("location")
            plan["district"] = "Fake"
            self.assertNotEqual(d.facts()["district"], plan["district"])
