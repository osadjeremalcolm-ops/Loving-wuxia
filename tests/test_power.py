"""Scale VI measurements stay attached to one body, method and attainment."""

from contextlib import redirect_stderr, redirect_stdout
from fractions import Fraction as F
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from living_wuxia import (Ability, Body, Chronicle, Person, REALMS, Reserve, STAGES, benchmark,
                          opposition, stage_band)
from living_wuxia.__main__ import main
from living_wuxia.examples import reed_sky
from living_wuxia.reed_race import read_the_heel, reed_race


def cli(*args):
    with patch("sys.argv", ["lw", *args]), redirect_stdout(StringIO()) as out:
        main()
        return out.getvalue()


class PowerTests(unittest.TestCase):
    def setUp(self):
        c = self.c = reed_sky(cosmology=True)
        c.people.add_person("mai", Person("Mai"), Body("Human"), place="willowwake")
        c.progression.establish("mai", 4, basis="Dawn vigil", functions=("brace", "cast"))
        c.reserves.set("mai", "qi", Reserve(8, 8, 4), reason="Morning")
        self.p = c.power

    def reject(self, action, *args, **kwargs):
        before = self.c.dumps()
        with self.assertRaises((ValueError, KeyError, TypeError)):
            action(*args, **kwargs)
        self.assertEqual(self.c.dumps(), before)

    def replay(self):
        raw = self.c.dumps()
        clone = Chronicle.loads(raw)
        self.assertEqual(clone.dumps(), raw)
        return clone

    def test_advisory_bands_give_neither_an_automatic_bonus_nor_a_ceiling(self):
        self.assertEqual(stage_band("peak", 300), (540, 900))
        self.assertEqual(len(STAGES), 5)
        self.assertEqual(benchmark("World Lord", "reaction"), (F(1, 50),) * 2)
        self.assertEqual(opposition(1, 2), opposition(2, 1))
        self.assertIn("bypassing", opposition(4, 20))
        self.assertEqual(opposition(3, 3, first_stage="early"),
                         opposition(3, 3, first_stage="newly advanced"))
        self.assertEqual(self.p.calibrate("hoist", "mai", "lift", stage="peak",
                                         basis="Quiet lift").value, 8000)
        self.p.calibrate("beam", "mai", "lift", value=21_000, basis="Spent a decade under the falls")
        self.reject(self.p.exert, "beam-up", "hoist", 20_500, result="Unproven load")
        self.p.exert("beam-up", "beam", 20_500, result="Cleared the flooded road")
        self.assertEqual(self.replay().power.exertion("beam-up").demand, 20_500)

    def test_paid_broad_release_uses_its_measured_footprint(self):
        self.assertEqual(benchmark(4, "impact"), (15, 50))
        self.reject(self.p.calibrate, "spread", "mai", "impact", basis="No function")
        self.p.calibrate("spread", "mai", "impact", basis="A measured ring",
                         function="cast", costs={"qi": 3})
        self.reject(self.p.exert, "edge", "spread", 16, result="Outside the test")
        self.reject(self.p.exert, "edge", "spread", 15, radius_m=1, result="No second radius")
        self.p.exert("edge", "spread", 15, result="Loose tiles at the far bank")
        self.assertEqual(self.replay().reserves.get("mai", "qi").amount, 5)

    def test_one_active_lift_checks_outlet_seals_and_revision_before_spending(self):
        args = dict(function="brace", basis="Joint release")
        self.reject(self.p.calibrate, "free", "mai", "reinforced", **args)
        self.p.calibrate("big", "mai", "reinforced", costs={"qi": 6}, **args)
        self.p.calibrate("small", "mai", "reinforced", costs={"qi": 3}, **args)
        self.reject(self.p.exert, "first", "big", 30_000, result="Too much output")
        self.reject(self.p.exert, "first", "small", 40_001, result="Too heavy")
        self.c.progression.influence("knot", "mai", "seal", ("brace",), source="Oath")
        self.reject(self.p.exert, "first", "small", 40_000, result="Sealed")
        self.c.progression.end("knot", reason="Oath complete")
        self.p.exert("first", "small", 40_000, result="A finger under the lintel")
        self.reject(self.p.exert, "first", "small", 40_000, result="Duplicate")
        self.assertEqual(self.replay().reserves.get("mai", "qi").amount, 5)
        self.c.progression.change("mai", "regression", basis="A broken foundation",
                                  surviving=3, functions=("brace",), reason="Loss")
        self.reject(self.p.exert, "second", "small", 30_000, result="Former strength")

    def test_disturbance_does_not_supply_detail_or_permission_to_strike(self):
        for k in ("attack", "detail", "detection"):
            self.p.calibrate(k, "mai", k, basis="Observed from the ferry")
        self.assertEqual(self.p.at_place("detection", "white-ox").at_low, "full")
        self.assertEqual(self.p.at_place("detail", "white-ox").at_high, "outside")
        self.assertEqual(self.p.at_place("detection", "quay").at_high, "outside")
        self.assertEqual(self.p.footprint("attack", 100, radius_m=2).at_low, "partial")
        self.reject(self.p.exert, "sweep", "attack", 100, radius_m=2, result="Entire deck")
        self.p.exert("echo", "detection", 600, result="Something moved across the water")
        self.assertFalse(self.replay().known("mai"))

    def test_learned_area_art_requires_a_shared_function_and_only_charges_once(self):
        c = self.c
        art = Ability("River veil", "Flood work", "Lift", "Waves", "Still the spray",
                      "Two qi", "Keep a hand open", "Wind", "Cool the steam",
                      functions=("cast",), area=True, requires=("rain",))
        c.arts.define("veil", art, costs={"qi": 2})
        for func in ("brace", "cast"):
            self.p.calibrate(func, "mai", "domain", basis="The water at the ferry",
                             function=func, costs={"qi": 2})
        args = dict(target="Deck", result="Water stills", radius_m=2, conditions=("rain",))
        self.reject(self.p.invoke, "fog", "cast", "veil", 3, **args)
        c.arts.learn("mai", "veil", evidence="Under the eye of the teacher")
        self.reject(self.p.invoke, "fog", "brace", "veil", 3, **args)
        self.reject(self.p.invoke, "fog", "cast", "veil", 4, **args)
        self.reject(self.p.invoke, "fog", "cast", "veil", 3, **{**args, "conditions": ()})
        result = self.p.invoke("fog", "cast", "veil", 3, duration=2, **args)
        clone = self.replay()
        self.assertEqual(clone.arts.get("fog"), result)
        self.assertEqual(clone.reserves.get("mai", "qi").amount, 6)
        clone.advance(2)
        self.assertFalse(clone.arts.active("fog"))

    def test_upper_authority_requires_individual_evidence(self):
        self.c.people.add_person("moon", Person("Moon"), Body("Image"), place="quay")
        self.c.progression.establish("moon", 20, basis="Beyond the first tide")
        self.reject(self.p.calibrate, "wave", "moon", "prepared", basis="A title")
        self.reject(self.p.calibrate, "wave", "moon", "prepared", basis="Bad radius", value=True)
        self.p.calibrate("wave", "moon", "prepared", basis="A thread between two shores", value=20_000)
        self.assertEqual(self.p.at_place("wave", "willowwake").at_high, "full")
        self.c.people.change_form("moon", Body("Stone"), reason="Winter")
        self.reject(self.p.check, "wave", 1)

    def test_origin_ancestor_uses_a_measured_reach_and_loses_it_after_regression(self):
        c = self.c
        c.people.add_person("sun", Person("Sun"), Body("Clay"), place="quay")
        c.progression.establish("sun", "Origin Ancestor", basis="Two self-sustaining skies",
                                functions=("shelter",))
        c.reserves.set("sun", "qi", Reserve(5, 5, 3), reason="A fading connection")
        distance = 10**18
        self.assertIsNone(benchmark(30, "prepared"))
        self.reject(self.p.calibrate, "veil", "sun", "prepared", basis="A title")
        self.p.calibrate("veil", "sun", "prepared", value=distance, function="shelter",
                         basis="Last surveyed limit of the canopy", costs={"qi": 2})
        self.reject(self.p.exert, "far", "veil", distance, radius_m=1, result="Overreach")
        self.p.exert("near", "veil", distance - 1, radius_m=1, result="Covered the threshold")
        c.progression.change("sun", "regression", surviving=29, functions=("shelter",),
                             basis="Only the seed survived", reason="Severed the second sky")
        self.reject(self.p.exert, "again", "veil", 1, result="Stale comparison")
        saved = self.replay()
        self.assertEqual(saved.reserves.get("sun", "qi").amount, 3)
        self.assertEqual(saved.progression.get("sun").highest, 30)
        self.assertEqual(saved.progression.get("sun").next_realm.name, "Origin Ancestor")
        self.assertEqual(saved.power.exertion("near").demand, distance - 1)

    def test_replay_recomputes_both_timing_and_format(self):
        c = reed_race()
        read_the_heel(c)
        data = json.loads(c.dumps())
        self.assertEqual(data["format"], "lw-23")
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps({**data, "format": "lw-22"}))
        event = next(e for e in data["events"] if e[:2] == ["power", "race"])
        event[-1] = "1"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))

    def test_reference_commands_and_private_save(self):
        with patch.object(Chronicle, "__init__", side_effect=AssertionError):
            for view in ("scale", "reach", "endurance", "authority"):
                result = cli("--power", view)
                for r in REALMS:
                    self.assertIn(f"{r.rank} · {r.name}", result)
            self.assertIn("25,000 µs", cli("--power", "3"))
            self.assertIn("Vital energy", cli("--power", "1"))
            xi = cli("--power", "11")
            for item in ("1,000,000,000,000", "5 µs", "600,000 km/h", "200,000–500,000 m"):
                self.assertIn(item, xi)
            self.assertIn("Local embodiment", cli("--power", "30"))
            self.assertIn("2,000–3,000 years", cli("--history", "11"))
            self.assertIn("Review continuing support", cli("--history", "30"))
            self.assertIn("Heaven Thread", cli("--realm", "20"))
            self.assertIn("Origin Ancestor", cli("--realm", "30"))
            self.assertIn("Samsara Weaver", cli("--rules", "R31.27"))
            self.assertIn("Unformed Expanse", cli("--worlds", "29"))
            self.assertIn("The thread", cli("--power", "21"))
        with TemporaryDirectory() as temp:
            path = str(Path(temp) / "race.json")
            with redirect_stderr(StringIO()), self.assertRaises(SystemExit):
                cli("--power", "17", "--save", path)
            self.assertFalse(Path(path).exists())
            scene = cli("--power", "--save", path).split("Verified private journal ")[0]
            self.assertEqual(cli("--resume", path), scene)
            self.assertNotIn("25,000", scene)
