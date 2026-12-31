"""Scale IV at the world, regional, municipal and individual levels."""

from contextlib import redirect_stderr, redirect_stdout
from fractions import Fraction as F
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from living_wuxia import (Census, Change, Chronicle, Count, HABITATS, PEOPLES, Place,
                          WORLD_TOTAL)
from living_wuxia.__main__ import main
from living_wuxia.examples import reed_sky
from living_wuxia.willow_fair import willow_fair


def cli(*args):
    with patch("sys.argv", ["lw", *args]), redirect_stdout(StringIO()) as out:
        main()
        return out.getvalue()


class PopulationTests(unittest.TestCase):
    def setUp(self):
        self.c = reed_sky(cosmology=True)
        self.p = self.c.population
        self.book = self.c.censuses

    def check_replay(self, c):
        saved = c.dumps()
        clone = Chronicle.loads(saved)
        self.assertEqual(clone.dumps(), saved)
        for series in ("willowwake", "quay", "reach-towns", "middle-reach", "long-loom",
                       "rain-mirror", "major", "lesser", "continental", "reed-sky"):
            self.assertEqual(clone.censuses.history(series), c.censuses.history(series))
            self.assertEqual(clone.population.report(series), c.population.report(series))
        return clone

    def test_each_layer_and_continent_counts_once(self):
        p = self.p
        self.assertEqual(p.root("sky"), "reed-sky")
        world = p.report("reed-sky")
        self.assertEqual(world.residents, Count(WORLD_TOTAL))
        self.assertEqual(world.unassigned, Count(0))
        self.assertEqual({s: p.report(s).residents.low for s in world.children}, HABITATS)
        self.assertEqual(p.report("continental").unassigned, Count(0))
        self.assertEqual(p.report("major").unassigned, Count(216_000_000_000_000 - 360_000_000_000))
        for key, expected, branch in (("rain-mirror", 90_000_000_000, "lesser"),
                                      ("rain-mirror-below", 18_000_000_000, "underground"),
                                      ("ember-stair", 95_000_000, "island"),
                                      ("orchard-sea", 36_000_000, "aquatic"), ("tables", 240_000, "sky")):
            self.assertEqual(p.report(key).residents, Count(expected))
            self.assertEqual(p.membership(key).parent, branch)
        area = self.c.terrain.get("rain-mirror", "habitable below")
        self.assertEqual(p.report("rain-mirror-below").density(area.low, area.high), (F(9, 2), 9))
        self.assertEqual(p.report("long-loom").density(self.c.regions.get("long-loom").area_km2),
                         (F(100, 17), F(100, 17)))
        politics = p.current("long-loom", "polities")
        self.assertEqual(sum(dict(politics.groups).values()), 360_000_000_000)
        self.assertEqual(dict(politics.units)["independent kingdoms"], 2400)
        self.assertEqual(p.report("nine-bends").residents, Count(20_000_000_000, 40_000_000_000))
        self.assertFalse(self.c.known("pilot"))

    def test_a_town_already_consumes_one_site_and_its_residents(self):
        reach = self.p.report("middle-reach")
        self.assertEqual((reach.settlements, reach.unnamed_settlements, reach.unassigned),
                         (100, 0, Count(0)))
        towns = self.p.report("reach-towns")
        self.assertEqual((towns.settlements, towns.unnamed_settlements), (18, 17))
        self.assertEqual(towns.remaining_average, (F(67800, 17), F(67800, 17)))
        self.assertEqual(self.p.report("willowwake").settlement_sizes, ("Large village", "Small town"))
        self.book.record("other", "hollow", Census(760), boundary="Drying floors",
                         meaning="Usual residents", source="Household tallies")
        before = self.c.dumps()
        for parent, n in (("middle-reach", 1), ("reach-villages", 81), ("reach-villages", None)):
            with self.assertRaises(ValueError):
                self.p.link("other", parent, settlements=n, source="Draft")
            self.assertEqual(self.c.dumps(), before)
        self.p.link("other", "reach-villages", settlements=1, source="Reconciled rolls")
        self.assertEqual(self.p.report("reach-villages").unassigned, Count(59_240))
        self.assertEqual(self.p.report("middle-reach").residents, Count(240_000))

    def test_register_changes_follow_the_path_only_once(self):
        c = self.c
        initial = self.p.report("long-loom")
        c.change_rate("sky", 2, "Two local minutes")
        c.advance(365 * 720)
        self.book.project("willowwake", Change(births=113, deaths=81, settled=96, left=142),
                          source="Annual return including arrivals and departures beyond the rolls")
        self.assertEqual(self.p.report("willowwake").residents, Count(4186))
        self.assertEqual(self.p.report("middle-reach").residents, Count(239986))
        self.assertEqual(self.p.report("long-loom").unassigned, initial.unassigned)
        for key in self.p.path("willowwake"):
            first, last = self.book.history(key)
            self.assertEqual(last.totals.residents, first.totals.residents - Count(14))
            self.assertEqual((last.when, last.local_time), (365 * 720, 365 * 1440))
        self.book.project("willowwake", Change(awakenings=2), source="Separate minds confirmed")
        self.assertEqual(self.p.report("reed-sky").residents, Count(WORLD_TOTAL - 12))
        self.assertEqual(len(self.book.history("quay")), 1)
        with self.assertRaises(ValueError):
            self.p.current("reed-sky", "peoples")
        self.assertEqual(dict(self.p.history("reed-sky", "peoples")[0].groups), PEOPLES)
        self.check_replay(c)

    def test_visits_and_count_corrections_do_not_manufacture_inhabitants(self):
        c = willow_fair()
        self.assertEqual(c.population.report("middle-reach").record.totals, Census(240_000))
        c.censuses.project("willowwake", Change(administrative_added=25, returned=160),
                          source="Boat sheds omitted in the first survey")
        self.assertEqual(c.population.report("reach-towns").unassigned, Count(67_775))
        self.assertEqual(c.population.report("reed-sky").residents, Count(WORLD_TOTAL))
        self.check_replay(c)

    def test_absent_crew_takes_up_residence_at_the_quay(self):
        p = self.p
        self.book.project("willowwake", Change(newly_absent=8), source="Eight away")
        self.book.project("quay", Change(overnight_guests=10), source="Berths")
        records = p.move("willowwake", "quay", 8, already_away=8, from_guests=8, source="New homes")
        self.assertEqual({r.series for r in records}, {"willowwake", "reach-towns", "quay"})
        self.assertEqual(self.book.latest("willowwake").totals, Census(4192))
        self.assertEqual(self.book.latest("quay").totals, Census(18008, overnight_guests=2))
        self.assertEqual(self.book.latest("quay").totals.overnight, Count(18010))
        self.assertEqual(self.book.latest("reach-towns").totals.residents, Count(71_992))
        self.assertEqual(len(self.book.history("middle-reach")), 1)
        self.assertEqual(p.report("reed-sky").residents, Count(WORLD_TOTAL))
        self.check_replay(self.c)

    def test_move_between_layers_changes_only_their_shares(self):
        self.p.move("willowwake", "rain-mirror-below", 20, source="Families settled below")
        self.assertEqual(self.p.report("continental").residents, Count(HABITATS["continental"] - 20))
        self.assertEqual(self.p.report("underground").residents, Count(HABITATS["underground"] + 20))
        self.assertEqual(self.p.report("rain-mirror").residents, Count(90_000_000_000))
        self.assertEqual(self.p.report("reed-sky").unassigned, Count(0))
        self.assertEqual(self.c.now, 0)
        self.check_replay(self.c)

    def test_invalid_transfers_and_recounts_are_atomic(self):
        for origin, dest, n, options in (("willowwake", "quay", 4201, {}),
                ("willowwake", "quay", 1, {"from_guests": 1}),
                ("willowwake", "quay", 1, {"already_away": 1}),
                ("willowwake", "middle-reach", 1, {}), ("quay", "quay", 1, {}),
                ("middle-reach", "orchard-sea", 1, {})):
            before = self.c.dumps()
            with self.assertRaises(ValueError):
                self.p.move(origin, dest, n, source="Draft", **options)
            self.assertEqual(self.c.dumps(), before)
        for change in (Change(deaths=1), Change(administrative_added=1)):
            with self.assertRaises(ValueError):
                self.book.project("middle-reach", change, source="Impossible")
        before = self.c.dumps()
        with self.assertRaises(ValueError):
            self.book.project("willowwake", Change(), source="New ward", boundary="Both banks")
        self.assertEqual(self.c.dumps(), before)

    def test_reclassification_carries_the_same_residents_and_their_next_birth(self):
        self.c.regions.revise("long-loom", "lesser", 20_000_000_000, reason="New measurement")
        self.assertEqual(self.p.membership("long-loom").parent, "lesser")
        self.book.project("willowwake", Change(births=1), source="A child")
        self.assertEqual(self.p.report("major").residents, Count(216_000_000_000_000 - 360_000_000_000))
        self.assertEqual(self.p.report("lesser").residents, Count(144_000_000_000_000 + 360_000_000_001))
        self.assertEqual(self.p.report("reed-sky").residents, Count(WORLD_TOTAL + 1))
        self.check_replay(self.c)

    def test_census_identity_cannot_be_reused_across_branches_or_worlds(self):
        row = self.book.latest("willowwake")
        self.book.record("alias", row.place, row.totals, boundary=row.boundary,
                         meaning=row.meaning, source="Second copy")
        self.c.add_world("drum", parent="sky")
        self.c.atlas.add_place("leaf", Place("drum", "Leaf"))
        self.book.record("leaf", "leaf", Census(60), boundary="Leaf", meaning="People", source="Roll")
        before = self.c.dumps()
        for series in ("alias", "leaf"):
            with self.assertRaises(ValueError):
                self.p.link(series, "reach-villages", settlements=1, source="New roll")
            self.assertEqual(self.c.dumps(), before)
        self.p.link("leaf", source="Independent count")
        with self.assertRaises(ValueError):
            self.p.move("leaf", "willowwake", 10, source="A different world")
        self.assertEqual(self.p.report("reed-sky").residents, Count(WORLD_TOTAL))

    def test_uncertain_attendance_preserves_both_possible_outcomes(self):
        self.book.project("willowwake", Change(day_visitors=Count(750, 1000)), source="Ferry watch")
        before = self.c.dumps()
        d = self.p.demand("willowwake", basis="midday", capacity=5000)
        self.assertEqual((d.people, d.shortfall, d.spare), (Count(4950, 5200), Count(0, 200), Count(0, 50)))
        self.assertEqual(self.p.demand("willowwake", basis="overnight", capacity=4200).shortfall,
                         Count(0))
        self.assertEqual(self.c.dumps(), before)

    def test_current_realm_distribution_uses_cumulative_counts(self):
        counts = self.c.standards.current("willowwake")
        self.assertEqual([counts.at(k).low for k in range(1, 6)], [300, 52, 7, 1, 0])
        self.assertEqual(counts.others, Count(3840))
        self.assertEqual(self.book.latest("willow-martial").totals.residents, Count(300, 450))
        self.book.project("willowwake", Change(awakenings=1), source="Independent spirit")
        with self.assertRaises(ValueError):
            self.c.standards.current("willowwake")

    def test_character_creation_uses_only_the_chosen_partition(self):
        c = self.c
        c.lives.begin("yu", "Reed Sky", concept="Any usual resident")
        table = self.p.weigh("yu", "reed-sky", "peoples", field="Origin")
        self.assertEqual(table.total, WORLD_TOTAL)
        self.assertEqual(c.lives.draw("yu", "Origin", ticket=360_000_000_000_001).value, "beast")
        c.lives.begin("jun", "Local sample", concept="With the dancers")
        self.p.partition("willowwake", "sample", {"dancers": 4200, "empty": 0}, source="Test")
        self.assertEqual(self.p.weigh("jun", "willowwake", "sample", field="Company").total, 4200)
        before = c.dumps()
        with self.assertRaises(ValueError):
            self.p.partition("willowwake", "bad", {"a": 4200, "b": 1}, source="Overlap")
        self.assertEqual(c.dumps(), before)
        self.check_replay(c)

    def test_no_automatic_adoption_and_reject_downlevel_journals(self):
        c = reed_sky()
        saved = c.dumps()
        self.assertEqual(json.loads(saved)["format"], "lw-2")
        self.assertEqual(Chronicle.loads(saved).dumps(), saved)
        data = json.loads(self.c.dumps())
        self.assertEqual(data["format"], "lw-22")
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps({**data, "format": "lw-20"}))
        link = next(e for e in data["events"] if e[:2] == ["population", "link"])
        link[4] = False
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))

    def test_population_command_preserves_private_and_public_views(self):
        with patch.object(Chronicle, "__init__", side_effect=AssertionError):
            scale = cli("--population", "scale")
            self.assertIn("1,200,000,000,000,000", scale)
            self.assertIn("4.71", scale)
            self.assertIn("50,000,000,000+", cli("--population", "settlements"))
            self.assertIn("City-state", cli("--population", "polities"))
        with TemporaryDirectory() as folder:
            dest = str(Path(folder) / "fair.json")
            with self.assertRaises(SystemExit), redirect_stderr(StringIO()):
                cli("--population", "scale", "--save", dest)
            self.assertFalse(Path(dest).exists())
            opening = cli("--population", "--save", dest)
            self.assertIn("6,040", opening)
            self.assertNotIn("daughter", opening)
            self.assertNotIn("quadrillion", opening)
            self.assertEqual(opening.split("Verified private journal")[0], cli("--resume", dest))
            self.assertIn("4,940", cli("--resume", dest, "--recall", "roll"))
