"""Private practitioner rolls, real changes of attainment, and dated draws."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from living_wuxia import (Body, Change, Chronicle, Count, Demonstration, MARTIAL_SPLIT,
                          Person, Reserve, WORLD_TOTAL)
from living_wuxia.__main__ import main
from living_wuxia.examples import reed_sky
from living_wuxia.wickfire import wickfire
from living_wuxia.willow_fair import willow_fair


PROOF = Demonstration("A current remains at dawn", "The winter vigil", "independent",
                      retained="It survives a long walk home")
ROLLS = ("willowwake", "middle-reach", "long-loom", "reed-sky")


def cli(*args):
    with patch("sys.argv", ["lw", *args]), redirect_stdout(StringIO()) as out:
        main()
        return out.getvalue()


class PractitionerTests(unittest.TestCase):
    def setUp(self):
        self.c = reed_sky(cosmology=True)
        self.p = self.c.practitioners

    def resident(self, who, rank, *, martial=False):
        c = self.c
        c.people.add_person(who, Person(who, homes=("willowwake",)), Body("Human"), place="willowwake")
        c.progression.establish(who, rank, basis="The register keeper's personal visit")
        self.p.track("willowwake", who, martial=martial, source="Garden families")

    def check_replay(self, c):
        saved = c.dumps()
        clone = Chronicle.loads(saved)
        self.assertEqual(clone.dumps(), saved)
        for key in ROLLS:
            self.assertEqual(clone.standards.distributions(key), c.standards.distributions(key))
        self.assertEqual(c.population.history("reed-sky", "practice"),
                         clone.population.history("reed-sky", "practice"))
        return clone

    def test_ascent_updates_every_measured_ancestor_exactly_once(self):
        c = wickfire()
        rolls = {key: c.practitioners.current(key) for key in ROLLS}
        c.progression.offer("wind", "lin", "Return through the thumb", kind="natural")
        c.progression.resolve("wind", "success", PROOF, changes="A reserve formed")
        clone = self.check_replay(c)
        for key, old in rolls.items():
            new = clone.practitioners.current(key)
            self.assertEqual(new.census, old.census)
            self.assertEqual(new.at(2), old.at(2) - Count(1))
            self.assertEqual(new.at(3), old.at(3) + Count(1))
            self.assertEqual(new.at_least(1), old.at_least(1))
            self.assertEqual(new.at_least(4), old.at_least(4))
        self.assertEqual(len(c.population.history("reed-sky", "practice")), 1)
        self.assertEqual(clone.practitioners.current("willowwake").at(3), Count(8))
        self.assertEqual(clone.standards.distributions("nine-bends"), ())

    def test_first_refinement_and_relinquishment_keep_the_martial_overlap(self):
        for martial in (True, False):
            who = "dao" if martial else "li"
            self.resident(who, 0, martial=martial)
            c = self.c
            c.progression.offer(who, who, "Balance at the ferry", kind="natural")
            c.progression.resolve(who, "success", PROOF, changes="Resilient ankles")
            old_group, new_group = (("martial only", "both") if martial
                                    else ("neither", "cultivation only"))
            expected = dict(MARTIAL_SPLIT)
            expected[old_group] -= 1
            expected[new_group] += 1
            self.assertEqual(dict(c.population.current("reed-sky", "practice").groups), expected)
            self.assertEqual(self.p.current("willowwake").at_least(1), Count(361))
            self.assertEqual(self.p.current("reed-sky").census.totals.residents, Count(WORLD_TOTAL))
            c.progression.change(who, "relinquishment", basis="Return to ordinary movement",
                                 surviving=0, functions=(), reason="A deliberate end")
            self.assertEqual(dict(c.population.current("reed-sky", "practice").groups), MARTIAL_SPLIT)
            self.assertEqual(self.p.current("willowwake").at_least(1), Count(360))
        self.check_replay(c)

    def test_no_false_promotion_and_no_partial_effects_if_a_cost_fails(self):
        self.resident("ren", 2)
        c = self.c
        c.reserves.set("ren", "qi", Reserve(1, 1, 1), reason="Dawn")
        c.progression.influence("festival", "ren", "seal", ("light",), source="Guest rites")
        c.progression.offer("mist", "ren", "A loan", kind="natural")
        c.progression.resolve("mist", "failure", Demonstration("Glowed", "Guest", "borrowed"),
                              changes="It faded")
        c.progression.offer("rain", "ren", "One last effort", kind="natural")
        before = c.dumps()
        with self.assertRaises(ValueError):
            c.progression.resolve("rain", "success", PROOF, changes="Lasts", costs={"qi": 2})
        self.assertEqual(c.dumps(), before)
        self.assertEqual(self.p.current("willowwake").at(3), Count(7))
        for key in ROLLS:
            self.assertEqual(len(c.standards.distributions(key)), 1)
        self.check_replay(c)

    def test_a_named_person_occupies_a_place_and_a_traveller_cannot_duplicate_it(self):
        self.resident("fan", 4)
        c = self.c
        c.people.attach("fan", "kite", Body("Paper"), place="quay", reason="The silk tether")
        c.people.add_person("yin", Person("Yin", homes=("willowwake",)), Body("Human"), place="quay")
        c.progression.establish("yin", 4, basis="Former abbot")
        before = c.dumps()
        for who in ("fan", "yin"):
            with self.assertRaises(ValueError):
                self.p.track("willowwake", who, martial=True, source="Two seals")
        with self.assertRaises(ValueError):
            self.p.classify("willowwake", (360,), source="No foundation")
        self.assertEqual(before, c.dumps())
        self.p.release("fan", source="A correction to the list of residents")
        self.p.track("willowwake", "yin", martial=True, source="The seal was Yin's")
        self.check_replay(c)

    def test_visitor_counts_can_be_carried_but_a_real_change_needs_a_new_survey(self):
        c = self.c
        self.resident("hui", 3)
        c.censuses.project("willowwake", Change(day_visitors=90), source="A regatta")
        with self.assertRaises(ValueError):
            self.p.current("willowwake")
        self.assertEqual(self.p.carry("willowwake", source="Same families").at(3), Count(7))
        c.censuses.project("willowwake", Change(returned=0), source="Boats depart")
        c.progression.change("hui", "regression", basis="Scar", reason="A fall",
                             functions=(), surviving=2)
        with self.assertRaises(ValueError):
            self.p.carry("willowwake", source="An overlooked injury")
        self.p.classify("willowwake", (300, 53, 6, 1), source="After the fall")
        c.population.move("willowwake", "quay", 1, source="Another family departed")
        with self.assertRaises(ValueError):
            self.p.carry("willowwake", source="New resident list")
        self.assertEqual(self.p.current("middle-reach").at(3), Count(1079))
        self.check_replay(c)

    def test_extremes_are_current_estimates_and_do_not_cap_advancement(self):
        c = self.c
        c.people.add_person("dawn", Person("Dawn", homes=("tables",)), Body("Light"), place="tables")
        c.progression.establish("dawn", 18, basis="The only resident Dao Sovereign")
        self.p.track("reed-sky", "dawn", martial=False, source="Sky rolls")
        c.progression.offer("return", "dawn", "Renewal", kind="natural")
        c.progression.resolve("return", "success", PROOF, changes="A self beyond age")
        row = self.check_replay(c).practitioners.current("reed-sky")
        self.assertEqual((row.at(18), row.at(19), row.at_least(17)), (Count(0), Count(1), Count(2)))

    def test_weigh_residents_or_cultivators_with_no_double_counting(self):
        c = self.c
        for key, limited, size in (("a", False, 4200), ("b", True, 360)):
            c.lives.begin(key, "Willowwake", concept="A local life")
            table = self.p.weigh(key, "willowwake", cultivators_only=limited)
            self.assertEqual(table.total, size)
            self.assertEqual(dict(table.weights)["Qi Gathering"], 7)
            self.assertEqual(c.lives.draw(key, "attainment", ticket=size).value, "Foundation Establishment")
            self.assertFalse(c.known(key))
        c.lives.begin("third", "Reed Sky", concept="An existing cultivator")
        world = self.p.weigh("third", "reed-sky", cultivators_only=True)
        self.assertEqual(dict(world.weights)["Dao Lord"], 1)
        self.assertNotIn("Immortal Realm", dict(world.weights))
        self.assertEqual(c.lives.draw("third", "attainment", ticket=world.total).value, "Dao Sovereign")
        self.check_replay(c)

    def test_refuse_malformed_counts_and_downgraded_saves(self):
        c = self.c
        before = c.dumps()
        for counts in ((), (False,), (-1,), (0,) * 31, (4100, 101), (0,)*6 + (1,)):
            with self.assertRaises((TypeError, ValueError)):
                self.p.classify("willowwake", counts, source="Draft")
        self.assertEqual(before, c.dumps())
        data = json.loads(before)
        self.assertEqual(data["format"], "lw-22")
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps({**data, "format": "lw-21"}))
        next(e for e in data["events"] if e[:2] == ["practitioners", "classify"])[3][0] = True
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))

    def test_correct_a_roll_and_its_overlap_together_and_carry_them_through_a_visit(self):
        c = self.c
        split = {"neither": 3500, "martial only": 340, "cultivation only": 200, "both": 160}
        self.p.classify("willowwake", (300, 52, 7, 1), source="School rolls", practice=split)
        before = c.dumps()
        with self.assertRaises(ValueError):
            self.p.classify("willowwake", (301, 52, 7, 1), source="One more", practice=split)
        self.assertEqual(before, c.dumps())
        split.update({"neither": 3499, "cultivation only": 201})
        self.p.classify("willowwake", (301, 52, 7, 1), source="One more", practice=split)
        c.censuses.project("willowwake", Change(day_visitors=60), source="Morning ferry")
        self.p.carry("willowwake", source="Same homes")
        clone = self.check_replay(c)
        self.assertEqual(dict(clone.population.current("willowwake", "practice").groups), split)
        self.assertEqual(clone.practitioners.current("willowwake").at_least(1), Count(361))

    def test_use_the_smallest_surveyed_roll_for_a_single_home(self):
        c = self.c
        c.people.add_person("yun", Person("Yun", homes=("willowwake",)), Body("Human"), place="quay")
        c.progression.establish("yun", 3, basis="Saved a charge")
        with self.assertRaises(ValueError):
            self.p.track("middle-reach", "yun", martial=False, source="Regional roll")
        self.p.track("willowwake", "yun", martial=False, source="Town roll")
        self.check_replay(c)

    def test_private_adoption_keeps_a_scale_four_pause_but_cannot_hide_an_action(self):
        old = json.loads(willow_fair().dumps())
        old["format"] = "lw-21"
        old["events"] = [e for e in old["events"] if e[0] != "practitioners"]
        c = Chronicle.loads(json.dumps(old))
        expected = c.scenes.resume("steward")
        self.assertEqual(json.loads(c.dumps()), old)
        c.practitioners.classify("willowwake", (300, 52, 7, 1), source="Verified")
        replay = Chronicle.loads(c.dumps())
        self.assertEqual(replay.scenes.resume("steward"), expected)
        self.assertEqual(len(replay.scenes.history("steward")), 1)
        replay.advance(1)
        replay.practitioners.classify("willowwake", (300, 52, 7, 1), source="Still the same")
        with self.assertRaises(ValueError):
            replay.scenes.resume("steward")

    def test_read_only_tables_and_saved_scene(self):
        with patch.object(Chronicle, "__init__", side_effect=AssertionError):
            for kind, fragment in (("scale", "120,000,000,000,000"), ("long-loom", "36,000,000,000"),
                                   ("middle-reach", "24,000"), ("willowwake", "360"), ("roots", "Primordial"),
                                   ("regions", "1,440"), ("talent", "Peerless"), ("bloodline", "Ancestry"),
                                   ("constitutions", "Immortal")):
                self.assertIn(fragment, cli("--cultivators", kind))
        with TemporaryDirectory() as folder:
            dest = str(Path(folder) / "example.json")
            with redirect_stderr(StringIO()), self.assertRaises(SystemExit):
                cli("--cultivators", "scale", "--save", dest)
            self.assertFalse(Path(dest).exists())
            opening = cli("--cultivators", "--save", dest)
            self.assertEqual(cli("--resume", dest), opening.split("Verified private journal ")[0])
            self.assertIn("seventh lamp", opening)
            self.assertNotIn("Dao Lord", opening)
