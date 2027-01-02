"""Past attainment, authored exceptions, and what a player can actually recognise."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from unittest import TestCase
from unittest.mock import patch

from living_wuxia import Chronicle, WorldDraft, start_world, verify_campaign
from living_wuxia.__main__ import main
from living_wuxia.dao_origins import draw
from living_wuxia.dao_scale import dao_scale
from living_wuxia.lifetime_scale import life_scale


def sword():
    return {"path": "gate", "families": ["martial", "conceptual"], "forms": ["personal"],
            "dao": dict(name="The Escort Blade", principle="Leave one road open.",
                        practice="Guard a stranger.", source="A private map.",
                        limit="The narrow gate fails with two lines of pursuit."),
            "stage": 6, "degree": 3, "intent": 5, "heart": 2,
            "conviction": "Protect everyone who keeps the covenant.",
            "evidence": "I held the lesser crossing.", "affinity": 3, "sensitivity": 2,
            "compatibility": 1, "unity": 2, "soul": 3, "authority": 4}


def strike():
    return dict(ability=dict(name="Separate the Gate", origin="A summer watch",
                            action="strike", subject="the pursuing spear", effect="Part the shaft",
                            burden="One breath", continuance="One cut", resistance="Step away",
                            growth="A second direction", path="gate"),
                energy={"tier": "signature"}, combat={"kind": "slash"},
                dao={"stage": 5, "intent": 4}, evidence="Trained at the west gate.")


class DaoOrigins(TestCase):
    def test_seeded_personal_history_all_thirty_realms(self):
        for rank in range(1, 31):
            with self.subTest(rank=rank):
                age = life_scale(rank).attainment.practitioner
                spec = {"age": age, "rank": rank, "people": "human", "profession": "healer"}
                if rank <= 3:
                    spec["daos"] = [{"generate": True}]
                c = start_world(seed=71, blueprint=spec)
                guide = dao_scale(rank)
                state, = c.dao.records("player")
                self.assertTrue(guide.stage[0] <= state.stage <= guide.stage[1])
                self.assertIn("life", c.dao.classification(state.path)[0])
                if state.stage < 3:
                    self.assertEqual(state.intent, 0)
                else:
                    self.assertTrue(guide.intent[0] <= state.intent <= guide.intent[1])
                if rank >= 11:
                    self.assertGreaterEqual(state.authority, 5)
                self.assertFalse(c.dao_world.deeds("player"))
                self.assertEqual(state.path, "origin/dao")
                self.assertEqual(c.paths.history("player", state.path), ())
                self.assertIn("Spring Beneath", c.panels.render("cultivation", width=62))
                journal = c.dumps(compact=True)
                self.assertEqual(Chronicle.loads(journal).dumps(compact=True), journal)

    def test_seed_respects_the_life_and_does_not_advance_an_existing_stream(self):
        row = draw(11, "player", 11, occupation="ferry pilot", evidence="I took a passenger.")
        self.assertIn(row["dao"]["name"], ("The Borrowed Tide", "Windward of the Rain"))
        base = {"age": 600, "rank": 11, "people": "human", "profession": "ferry pilot"}
        draft = WorldDraft(choices=base).fill(seed=11)
        a = WorldDraft.loads(draft.dumps()).start()
        self.assertEqual(a.dumps(), draft.start().dumps())
        b = start_world(blueprint={**base, "daos": []}, seed=11)
        self.assertEqual(b.dao.records("player"), ())
        self.assertEqual(a.dao.get("player", "origin/dao").degree, row["degree"])
        self.assertEqual(a.roots.potential("player", "dao"), b.roots.potential("player", "dao"))
        self.assertEqual(a.people.person("player"), b.people.person("player"))

    def test_a_shared_teaching_does_not_transfer_comprehension(self):
        branches = {"path": "gate", "stage": 3, "evidence": "Guarded a different road."}
        c = start_world(seed="wicket", blueprint={
            "age": 600, "rank": 11, "people": "human", "daos": [sword()], "arts": [strike()],
            "family": {"kind": "birth", "members": [{"role": "parent", "state": "home",
                                                        "daos": [branches]}]},
            "clan": {"kind": "cultivation", "rank": 11, "daos": [branches]},
            "sect": {"kind": "disciple", "rank": 20},
            "contacts": [{"name": "Yi", "role": "companion", "history": "I know his blade.",
                          "view": "Approves.", "age": 600, "rank": 11,
                          "daos": [branches], "arts": [strike()]}]})
        self.assertEqual(c.dao.stage("player", "gate"), 6)
        self.assertEqual(c.dao.classification("gate"), (("martial", "conceptual"), ("personal",)))
        for who in ("contact/0", "birth-clan/teacher", "parent"):
            self.assertEqual(c.dao.stage(who, "gate"), 3)
        self.assertEqual(len(c.dao.records("sect/teacher")), 1)
        self.assertTrue(c.arts.assess("origin/art/0", "player").possible)
        self.assertEqual(c.energy.price("player", "origin/art/0").total, 12_300_000_000)
        self.assertFalse(c.arts.assess("contact/0/art/0", "contact/0").possible)
        verify_campaign(c.dumps())

    def test_transmigration_and_inheritance_do_not_donate_understanding(self):
        child = start_world(seed=5, blueprint={"age": 10, "rank": 30})
        self.assertEqual(child.dao.records("player"), ())
        crossing = {"arrival": "transmigrated", "age": 600, "rank": 11, "prior_rank": 30}
        self.assertEqual(start_world(seed=6, blueprint=crossing).dao.records("player"), ())
        secret = start_world(seed=6, blueprint={**crossing, "daos": [sword()]})
        self.assertEqual(secret.dao.stage("player", "gate"), 6)
        self.assertNotIn("Escort Blade", secret.panels.folio())
        self.assertIn("Escort Blade", secret.continuity.keeper().render())
        secret.dao.disclose("player", "gate", evidence="The stroke returned unaided.")
        secret.scenes.pause("player", "The name comes back.", location="Old road")
        self.assertIn("Escort Blade", secret.panels.folio())
        mortal = start_world(seed=5, blueprint={"rank": 0, "age": 15, "daos": [sword()]})
        self.assertEqual(mortal.dao.stage("player", "gate"), 6)
        self.assertEqual(mortal.progression.get("player").rank, 0)

    def test_disclosures_are_snapshots_while_the_keeper_sees_the_subjects_of_interest(self):
        hidden = dict(sword(), path="rain", visible=False,
                      dao=dict(sword()["dao"], name="Rain of Hidden Swords"))
        opponent = dict(sword(), path="page", dao=dict(sword()["dao"], name="The Paper Sword"))
        c = start_world(seed=5, blueprint={"age": 33, "daos": [sword(), hidden],
            "contacts": [{"name": "Yi", "role": "companion", "history": "Met at the gate.",
                          "view": "Approves.", "daos": [opponent]}]})
        c.dao.revise("player", "gate", evidence="Private training.", intent=7,
                     pursuit="Find the gate.", demon="The voice at midnight.")
        c.scenes.pause("player", "Close the door.", location="Old road")
        before = c.dumps()
        player = c.panels.render("cultivation", width=72)
        self.assertIn("The Escort Blade", player)
        self.assertIn("Spiritual", player)
        for text in ("A private map", "Rain of Hidden Swords", "The Paper Sword", "Law-Bearing",
                     "Find the gate", "The voice at midnight", "two lines of pursuit"):
            self.assertNotIn(text, c.panels.folio() + c.continuity.player().render())
        keeper = c.continuity.keeper(cast=("contact/0",)).render()
        for text in ("Rain of Hidden Swords", "The Paper Sword", "Law-Bearing", "Find the gate",
                     "The voice at midnight", "two lines of pursuit"):
            self.assertIn(text, keeper)
        self.assertNotIn("The Paper Sword", c.continuity.keeper(cast=()).render())
        self.assertEqual(c.dumps(), before)
        c.dao.disclose("player", "gate", evidence="The keeper demonstrated the distinction.")
        c.scenes.pause("player", "The lesson is over.", location="Old road")
        self.assertIn("Law-Bearing", c.panels.render("cultivation", width=72))
        verify_campaign(c.dumps())

    def test_personal_property_checks_actual_art_and_body(self):
        edge = strike()
        edge["dao"]["minimums"] = [["Copper Eyes", 2]]
        eyes = dict(name="Copper Eyes", kind="embodiment", degree=2,
                    effect="Notice a knife within a sleeve.", evidence="The copper wash.",
                    sense="metal", strike=1, art="origin/art/0")
        c = start_world(blueprint={"age": 600, "rank": 11, "arts": [edge],
                                   "daos": [dict(sword(), properties=[eyes])]}, seed=22)
        self.assertTrue(c.arts.assess("origin/art/0", "player").possible)
        self.assertEqual(c.dao.profile("player").strike, 0)
        self.assertEqual(c.dao.profile("player", "origin/art/0").strike, 1)
        c = Chronicle.loads(c.dumps())
        c.dao.disable("player", "gate", "Copper Eyes", evidence="The blindfold.")
        self.assertFalse(c.arts.assess("origin/art/0", "player").possible)
        self.assertEqual(c.dao.profile("player", "origin/art/0").strike, 0)

    def test_combined_form_uses_a_scoped_relationship_on_entry(self):
        gate = sword()
        gate["relations"] = [{"other": "tide", "kind": "resonance", "context": "ferry",
                              "evidence": "The rising water carries the counterstroke."}]
        tide = dict(path="tide", stage=4, evidence="Return the borrowed current.",
                    dao=dict(name="Tide", principle="The flood lends weight.",
                             practice="Ride the flood.", source="Ferry school.",
                             limit="Only a rising tide can carry the blow."))
        cut = strike()
        cut["dao"].update(partner="tide", context="ferry")
        c = start_world(seed=4, blueprint={"age": 600, "rank": 11, "daos": [gate, tide],
                                           "arts": [cut]})
        self.assertTrue(c.arts.assess("origin/art/0", "player").possible)
        self.assertEqual(c.dao.profile("player", "origin/art/0").stage, 4)
        self.assertFalse(c.dao.resonance("player", "gate", "tide", context="drought"))
        self.assertEqual(c.dumps(), Chronicle.loads(c.dumps()).dumps())

    def test_invalid_histories_fail_before_campaign_entry(self):
        for row in (dict(generate=1), dict(generate=True, stage=8), dict(sword(), stage=13),
                    dict(sword(), heart=1, conviction=""), dict(sword(), families=["unknown"]),
                    dict(sword(), visible=1), dict(sword(), unsupported=True),
                    dict(path="missing", stage=3, evidence="Unknown lesson.")):
            with self.subTest(row=row):
                draft = WorldDraft(choices={"daos": [row]}).fill(seed=1)
                before = draft.dumps()
                with self.assertRaises(ValueError):
                    draft.start()
                self.assertEqual(before, draft.dumps())

    def test_rank_lookup_keeps_the_existing_scenes(self):
        for value, text in (("11", "Domain Formation"), ("30", "Origin Ancestor"),
                            ("0", "Mortal"), ("ladder", "Above the dye vats")):
            buf = StringIO()
            with patch("sys.argv", ["living_wuxia", "--dao", value]), redirect_stdout(buf):
                main()
            self.assertIn(text, buf.getvalue())
        argv = ["living_wuxia", "--dao", "29", "--save", "bad.json"]
        with patch("sys.argv", argv), redirect_stderr(StringIO()), self.assertRaises(SystemExit):
            main()
