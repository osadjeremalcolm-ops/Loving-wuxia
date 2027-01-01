"""Package XV. Follow one life from a private concept into a portable first turn."""

from contextlib import redirect_stdout, redirect_stderr
from dataclasses import replace
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from living_wuxia import (Archive, Buy, CharacterDraft, Chronicle, Clause, Pace, Step,
                          Travel, TurnAttempt, TurnPractice, new_campaign, open_book)
from living_wuxia.era_scale import YEAR
from living_wuxia.history import LivedSpan
from living_wuxia.reed_harbour import HOUSEHOLDS, WALKS
from living_wuxia.starting_arts import TABLES, TRAINING


FISHER = dict(name="Huo Yun", gender="Female", age=15, household="ferry",
              training="untrained", address="Little Cloud", voice="Speaks quickly.")
KEEPER = "Secret GM brief about the river."


class DraftTests(unittest.TestCase):
    def test_random_or_seeded_draw_has_a_named_population_and_fixed_tickets(self):
        with patch("living_wuxia.lives.randbelow", return_value=0) as rng:
            d = CharacterDraft().fill()
            self.assertEqual(rng.call_count, len(d.history()))
            self.assertTrue(all(row.ticket == 1 for row in d.history()))
            self.assertEqual(d.facts()["age"], "12")
            self.assertEqual(d.facts()["training"], "untrained")
            self.assertEqual(d.facts()["coins"], "0")
            restored = CharacterDraft.loads(d.dumps())
            self.assertEqual(restored.history(), d.history())
            c = restored.start()
            self.assertEqual(rng.call_count, len(d.history()))
        weights = c.lives.table("player", "household")
        self.assertEqual((weights.census, weights.revision, weights.weights, weights.total),
                         ("hearths", 1, HOUSEHOLDS, 240))
        self.assertIn("240", c.lives.concept("player")[0])
        self.assertEqual(c.markets.balance("player"), 0)
        self.assertEqual(c.loads(c.dumps()).dumps(), c.dumps())

    def test_household_thresholds(self):
        for ticket, site in ((1, "ferry"), (144, "ferry"), (145, "kiln"), (216, "kiln"),
                             (217, "clinic"), (240, "clinic")):
            d = CharacterDraft()
            self.assertEqual(d.draw("household", ticket=ticket).value, site)

    def test_one_fixed_field_does_not_perturb_unrelated_seeded_facts(self):
        first = CharacterDraft().fill(seed=44)
        second = CharacterDraft(choices={"gender": "Other", "name": "Lan"}).fill(seed=44)
        for field, value in first.facts().items():
            if field not in ("gender", "name", "address"):
                self.assertEqual(second.facts()[field], value)
        c = new_campaign(seed=44)
        self.assertEqual(first.start().dumps(), c.dumps())
        self.assertEqual(new_campaign(seed="44").dumps(), c.dumps())

    def test_supplied_concept_is_binding_and_raw_brief_stays_private(self):
        d = CharacterDraft(concept=KEEPER, choices=FISHER).fill(seed=24)
        self.assertNotIn(KEEPER, d.preview())
        self.assertFalse(d.options("age"))
        with self.assertRaises(ValueError):
            d.reroll("age", reason="A ticket cannot overwrite my choice.")
        c = d.start()
        self.assertEqual(c.lives.concept("player")[1], KEEPER)
        self.assertNotIn(KEEPER, c.scenes.inspect())
        self.assertIn("Little Cloud", c.scenes.resume().last.statement)
        self.assertEqual(c.people.person("player").name, FISHER["name"])
        self.assertEqual(c.people.person("player").homes, ("ferry",))
        self.assertEqual(c.progression.get("player").rank, 0)
        self.assertEqual(c.longevity.exposure("player").age, 15)
        self.assertFalse(c.directions.outstanding("player"))
        self.assertFalse(c.directions.scope("player").allows)
        self.assertIn("player", c.background.protected())
        self.assertFalse(c.known("su", "morning"))
        self.assertIsNone(c.intervals.current())
        self.assertFalse(c.turns.current())
        self.assertEqual(c.now, 0)

    def test_private_weighting_is_local_replayable_and_never_an_appraisal(self):
        d = CharacterDraft(choices={**FISHER, "root": "Void", "weapon": "Rope dart"})
        odds = {"Good": 3, "Primordial": 2}
        roll = d.draw("quality", weights=odds, ticket=5, basis="Only the player.")
        self.assertEqual(roll.table.weights, tuple(odds.items()))
        d = CharacterDraft.loads(d.fill(seed="quiet").dumps())
        self.assertEqual(d.facts()["quality"], "Primordial")
        self.assertEqual(d.options("talent"), TABLES["talent"])
        preview = d.preview()
        c = d.start()
        self.assertEqual(c.roots.root("player").affinities, ("Void",))
        self.assertEqual(c.roots.root("player").grade, "Primordial")
        self.assertEqual(c.progression.get("player").rank, 0)
        self.assertFalse(c.roots.history("cousin"))
        texts = (preview, c.lives.panel("player"), c.lives.panel("player", classic=True),
                 c.scenes.inspect(), str(c.known("player")), str(c.known("aunt")))
        for text in texts:
            for secret in ("Void", "Primordial", "Rope dart", "Only the player."):
                self.assertNotIn(secret, text)
        self.assertIn("Untested", c.lives.panel("player"))

    def test_bad_tickets_or_choices_leave_no_partial_draw(self):
        d = CharacterDraft()
        raw = d.dumps()
        for operation in (lambda: d.draw("work"), lambda: d.draw("training"),
                          lambda: d.draw("household", ticket=241),
                          lambda: d.draw("quality", weights={"Phantom": 1}, basis="Bad"),
                          lambda: d.choose("unlisted", "x"), lambda: d.choose("age", True),
                          lambda: d.choose("coins", -1), lambda: d.fill(tickets={"age": 999}),
                          lambda: d.fill(tickets={"talent": False}), lambda: d.start()):
            with self.assertRaises((TypeError, ValueError)):
                operation()
            self.assertEqual(raw, d.dumps())
        for choices in ({"age": 11}, {"age": 61}, {"age": 24, "training": "teacher"},
                        {"household": "palace"}, {"training": "saint"}, {"name": ""}):
            with self.assertRaises(ValueError):
                CharacterDraft(choices=choices)

    def test_teacher_start_conditions_the_age_without_determining_the_root(self):
        d = CharacterDraft(choices={"training": "teacher"})
        self.assertTrue(all(int(age) >= 30 for age, _ in d.options("age")))
        self.assertEqual(d.draw("age", ticket=1).value, "30")
        self.assertEqual(d.options("quality"), TABLES["quality"])
        c = d.fill(seed=88).start()
        self.assertEqual(c.progression.get("player").rank, 2)
        self.assertEqual(c.atlas.position("former-pupil"), "market")
        self.assertIn("Fan Zhi", c.lives.panel("player"))

    def test_age_change_cannot_erase_late_teacher_choice(self):
        d = CharacterDraft()
        d.draw("age", ticket=sum(n for _, n in d.options("age")))
        d.choose("training", "teacher")
        raw = d.dumps()
        with self.assertRaises(ValueError):
            d.reroll("age", ticket=1, reason="Too young")
        self.assertEqual(raw, d.dumps())
        d.reroll("age", reason="Another eligible birthday.")
        self.assertGreaterEqual(int(CharacterDraft.loads(d.dumps()).facts()["age"]), 30)

    def test_reroll_reopens_only_derived_home_details(self):
        d = CharacterDraft(choices={"name": "An"}).fill(seed=4, tickets={"household": 1})
        original = d.facts()
        same = d.reroll("household", ticket=144, reason="Keep that result.")
        self.assertFalse(same.invalidated)
        row = d.reroll("household", ticket=240, reason="Try a new household.")
        self.assertEqual(set(row.invalidated), {"work", "status", "coins"})
        d = CharacterDraft.loads(d.dumps())
        self.assertEqual(set(d.remaining()), set(row.invalidated))
        for key, value in d.facts().items():
            if key != "household":
                self.assertEqual(original[key], value)
        c = d.fill(seed=50).start()
        self.assertEqual(c.atlas.position("player"), "clinic")
        self.assertEqual(len([r for r in c.lives.history("player") if r.field == "household"]), 3)

    def test_new_address_after_name_reroll_becomes_fixed(self):
        d = CharacterDraft()
        d.draw("name", ticket=1)
        d.draw("address", ticket=1)
        d.reroll("name", ticket=10, reason="Try a different given name.")
        d.choose("address", "Fifth")
        self.assertEqual(d.options("address"), ())
        with self.assertRaises(ValueError):
            d.reroll("address", reason="Changed my mind.")
        d.reroll("name", ticket=1, reason="The old name, same nickname.")
        self.assertEqual(CharacterDraft.loads(d.dumps()).facts()["address"], "Fifth")

    def test_no_post_entry_reroll_or_conversion_back_to_draft(self):
        d = CharacterDraft().fill(seed=7)
        c = d.start()
        for operation in (d.start, d.dumps, d.fill, lambda: d.reroll("age", reason="Again."),
                          lambda: CharacterDraft.loads(c.dumps()),
                          lambda: c.lives.draw("player", "name", reroll="Again."),
                          lambda: c.lives.confirm("player")):
            with self.assertRaises(ValueError):
                operation()
        self.assertEqual(c.scenes.player(), "player")

    def test_draft_loader_rejects_spliced_weights_and_changed_world(self):
        raw = CharacterDraft().fill(seed=83).dumps()
        for key in ("weight", "time", "missing"):
            data = json.loads(raw)
            if key == "weight":
                entry = next(e for e in data["events"] if e[:2] == ["life", "weigh"])
                entry[4][0][1] += 1
            if key == "time":
                data["events"].append(["advance", "1"])
            if key == "missing":
                data["events"].pop()
            with self.assertRaises(ValueError):
                CharacterDraft.loads(json.dumps(data))


class CampaignTests(unittest.TestCase):
    def test_all_homes_and_histories_can_take_a_real_first_turn(self):
        for site, _ in HOUSEHOLDS:
            for stage in TRAINING:
                with self.subTest(site=site, stage=stage):
                    c = new_campaign(choices=dict(household=site, training=stage, age=35, coins=5),
                                     seed=32)
                    c = Chronicle.loads(c.dumps())
                    words = "  Wait for me here.  "
                    c.turns.respond("reply", words)
                    self.assertEqual(c.known("aunt", "morning")[-1].statement, words)
                    self.assertEqual(c.now, 0)
                    c = Chronicle.loads(c.dumps())
                    before = c.reserves.get("player", "stamina").amount
                    drill = TurnPractice("foundation", "even steps", 3, "Level wet stones.",
                                         completed=("settle",))
                    route = Travel(site + "-market", practice=drill,
                                   basis="Even footwork on a clear stretch.",
                                   carry=(("kit", 2), ("breakfast", 1)))
                    c.turns.plan("bread", "player", "Practise on the way and buy a bun.", (
                        Step(Clause("act", "Walk to market."), route, location="Bell Market",
                             paces=(Pace("player", "stamina", 5, draw=1),)),
                        Step(Clause("act", "Buy one."), Buy("bun-stall", "su", "buns", 1, 2)),
                        Step(Clause("act", "Watch the river."),
                             TurnAttempt("Wait by the bell", "The tide turns.",
                                         basis="Space on a dry step."), duration=30),
                    ), limits="Two copper.")
                    still = c.turns.play("bread")
                    self.assertEqual(still.location, "Bell Market")
                    self.assertEqual(c.now, WALKS[site] + 30)
                    c = Chronicle.loads(c.dumps())
                    self.assertEqual(c.markets.balance("player"), 3)
                    self.assertEqual(c.harvest.available("turn/bread/1/cargo/1"), 2)
                    self.assertEqual(c.harvest.available("turn/bread/2"), 1)
                    self.assertEqual(c.atlas.position("wei"), "weir")
                    self.assertTrue(c.training.history("home-craft"))
                    self.assertEqual(c.training.get("foundation").spent, 3)
                    pool = c.reserves.get("player", "stamina")
                    self.assertEqual((before - pool.amount) * 5, WALKS[site])
                    panel = c.lives.panel("player")
                    self.assertIn(f"{pool.amount}/{pool.capacity}", panel)
                    self.assertIn("1 of 3", panel)
                    self.assertEqual(c.scenes.resume(), still)

    def test_time_before_play_is_real_history_and_can_have_evidence(self):
        c = new_campaign(choices=FISHER, seed=10)
        c.establish("flood", "The lane was knee deep.")
        c.history.record("flood", "sky", ago=4, source="A tally above the door.")
        seen = c.history.witness("flood", "player", "I stood on the table.",
                                 spans=(LivedSpan(4, 4, "Here every year."),),
                                 evidence="Remembered marks on the table.")
        self.assertEqual(seen.age, 11)
        c.advance(YEAR)
        self.assertIn("16", c.lives.panel("player", fields=("Age",)))
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_spoofed_line_or_absent_speaker_cannot_take_a_direct_response(self):
        for move in (False, True):
            c = new_campaign(choices=FISHER, seed=10)
            line = c.scenes.resume().last
            if move:
                c.atlas.locate("aunt", "market", reason="On an errand.")
            else:
                c.tell("player", "morning", line.source, line.statement)
            c.scenes.pause("player", "A sudden quiet.", location="Net Loft", last="morning")
            raw = c.dumps()
            with self.assertRaises(ValueError):
                c.turns.respond("answer", "Wait.")
            self.assertEqual(c.dumps(), raw)

    def test_earlier_scene_can_be_brief_without_removing_the_history(self):
        c = new_campaign(choices=FISHER, seed=2, brief=True)
        self.assertNotIn("Before the river", c.scenes.inspect())
        self.assertIn("Before the river", c.scenes.inspect(topic="history"))
        self.assertEqual(c.scenes.resume().clock, "06:20")

    def test_opening_replay_rejects_changes_to_earlier_records_but_permits_later_growth(self):
        c = new_campaign(choices={**FISHER, "quality": "Good"}, seed=8)
        for key in ("root", "resident", "version", "family"):
            data = json.loads(c.dumps())
            if key == "root":
                row = next(e for e in data["events"] if e[:2] == ["root", "set"])
                row[3]["grade"] = "Primordial"
            if key == "resident":
                row = next(e for e in data["events"] if e[:2] == ["resident", "arrive"])
                row[-1]["household"] = "kiln"
            if key == "version":
                data["format"] = "lw-39"
            if key == "family":
                row = next(e for e in data["events"] if e[:2] == ["resident", "confirm"])
                row[0] = "life"
            with self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(data))
        changed = replace(c.roots.root("player"), grade="Excellent")
        c.roots.set_root("player", changed, cause="A later refinement.", signs="A second tone.")
        other = Chronicle.loads(c.dumps())
        self.assertEqual(other.roots.root("player").grade, "Excellent")
        self.assertEqual(other.lives.current("player")["quality"], "Good")

    def test_opening_and_first_reply_can_travel_with_complete_rules(self):
        c = new_campaign(seed=2)
        with TemporaryDirectory() as d:
            folder = Path(d)
            book = Archive(folder / "campaign.db", "First morning", rules="Scale IX")
            old = book.start(c)
            after = book.apply(old, "answer", "One moment.", lambda x:
                               x.turns.respond("answer", "One moment."), handover="Waiting at home.")
            rules = Path(__file__).resolve().parents[1] / "rules"
            book.transfer_book(after, folder / "export", rules_dir=rules)
            restored = open_book(folder / "export", rules_dir=rules).session()
            self.assertEqual(restored.dumps(), after.session().dumps())
            self.assertEqual(restored.turns.history("answer")[0].text, "One moment.")
            self.assertEqual(old.session().scenes.resume(), c.scenes.resume())


class CreationCLITests(unittest.TestCase):
    def cli(self, *args, reject=False):
        from living_wuxia.__main__ import main
        out = StringIO()
        with patch("sys.argv", ["living_wuxia", *map(str, args)]), redirect_stdout(out), \
                redirect_stderr(StringIO()):
            if reject:
                with self.assertRaises(SystemExit) as error:
                    main()
                self.assertEqual(error.exception.code, 2)
            else:
                main()
        return out.getvalue()

    def test_start_immediately_then_speak_and_load_either_save(self):
        with TemporaryDirectory() as directory:
            a, b = (Path(directory) / key for key in ("a", "b"))
            view = self.cli("--new", "--choose", "name", "Xia", "--choose", "household", "clinic",
                            "--choose", "age", 13, "--choose", "quality", "Divine",
                            "--seed", "reed", "--save", a)
            self.assertIn("Auntie Tao", view)
            self.assertIn("Xia", view)
            self.assertNotIn("Divine", view)
            self.assertNotIn("Divine", self.cli("--resume", a, "--record", "classic"))
            self.assertIn("Untested", self.cli("--resume", a, "--record", "narrow"))
            copy = a.read_bytes()
            self.cli("--speak", a, "--say", "What did it say?", "--save", b)
            self.assertIn("What did it say?", self.cli("--resume", b, "--recall", "morning"))
            self.assertEqual(self.cli("--resume", a), view)
            self.cli("--new", "--save", a, reject=True)
            self.assertEqual(a.read_bytes(), copy)

    def test_stepwise_creation_across_multiple_invocations(self):
        with TemporaryDirectory() as directory:
            a, b, d, end = (Path(directory) / key for key in ("a", "b", "d", "end"))
            preview = self.cli("--create", "--concept", KEEPER, "--choose", "name", "Lin",
                               "--draw", "household", "--seed", 1, "--save", a)
            self.assertNotIn(KEEPER, preview)
            self.assertIn("Open", preview)
            self.assertIn("Lin", self.cli("--create", a))
            ready = self.cli("--create", a, "--choose", "age", 34, "--choose", "training",
                             "teacher", "--fill", "--seed", "night", "--save", b)
            self.assertIn("Ready to enter", ready)
            self.cli("--create", b, "--reroll", "household", "--reason", "A new trade.",
                     "--fill", "--seed", "day", "--save", d)
            before = CharacterDraft.loads(d.read_text())
            view = self.cli("--create", d, "--enter", "--save", end)
            self.assertEqual(view, self.cli("--resume", end))
            c = Chronicle.loads(end.read_text())
            self.assertEqual(before.facts(), c.lives.current("player"))
            self.assertEqual(c.lives.concept("player")[1], KEEPER)
            self.assertEqual(before.history(), c.lives.history("player"))
            self.assertEqual(c.scenes.resume().clock, "06:20")
            self.cli("--create", end, "--enter", reject=True)

    def test_contradictory_starts_never_write_output(self):
        with TemporaryDirectory() as directory:
            dest = Path(directory) / "new"
            for args in (("--new", "--choose", "name", "He", "--choose", "name", "Su"),
                         ("--create", "--reroll", "age"), ("--new", "--choose", "age", 100),
                         ("--new", "--choose", "training", "teacher", "--choose", "age", 12),
                         ("--create", "--brief"), ("--new", "--choose", "traits", "Missing"),
                         ("--pine-pass", "--choose", "name", "Ling")):
                self.cli(*args, "--save", dest, reject=True)
                self.assertFalse(dest.exists())
