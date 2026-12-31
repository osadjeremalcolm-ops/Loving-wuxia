"""Clues, exclusions, exceptional perception and what survives copying a map."""

from fractions import Fraction
import unittest

from living_wuxia import Body, Chronicle, Conditions, SignOfPassage
from living_wuxia.black_plums import black_plums, trace_copy, watch_brush
from living_wuxia.bronze_hooves import bronze_hooves, look, raise_slab
from living_wuxia.returning_steam import ask, bring_back, copper_echo, returning_steam, search_shelf
from living_wuxia.second_frost import at_shed


def echo(c, **overrides):
    params = dict(kind="ware", target="needle", area="house", reach="hum",
                  method="Strike the fork", basis="The same wrapping and distance.",
                  extent="All rooms", decisive=True, senses=("hearing",), spent=Fraction(3, 2))
    params.update(overrides)
    return c.surveys.examine("visitor", "Needle", **params)


class Surveys(unittest.TestCase):
    def assertReplay(self, c):
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_no_sign_is_not_an_exclusion(self):
        c = returning_steam()
        answer = search_shelf(c, thorough=False)
        self.assertEqual(answer.result, "unresolved")
        self.assertFalse(c.known("visitor", "Ivory seal"))
        self.assertEqual(c.now, 1)
        self.assertEqual(c.traces.visits("visitor"), (answer.search,))
        self.assertReplay(c)

    def test_prior_exclusion_stands_when_worker_returns(self):
        c = returning_steam()
        first = search_shelf(c, thorough=True)
        self.assertEqual((first.result, first.search.found), ("absent", ("linen",)))
        self.assertEqual(c.now, 8)
        self.assertNotIn("yard", str(c.known("visitor")))
        ask(c)
        self.assertIn("yard", c.known("visitor", "linen")[0].statement)
        bring_back(c)
        second = search_shelf(c, thorough=True)
        self.assertEqual(second.result, "present")
        self.assertEqual(second.search.local, 20)
        self.assertEqual(c.surveys.findings("visitor", "Ivory seal"), (first, second))
        self.assertEqual(c.markets.ware("ivory").place, "alcove")
        self.assertFalse(c.surveys.findings("clerk"))
        self.assertReplay(c)

    def test_the_right_question_can_skip_the_search(self):
        c = returning_steam()
        ask(c)
        self.assertFalse(c.traces.visits("visitor"))
        self.assertEqual(c.markets.ware("ivory").place, "yard")
        self.assertTrue(c.known("visitor", "linen"))

    def test_wider_question_requires_proof_and_recognises_only_its_target(self):
        c = returning_steam()
        with self.assertRaises(ValueError):
            echo(c, reach=None)
        copper_echo(c)
        before = c.dumps()
        for change in (dict(target="ivory"), dict(senses=("sight",)), dict(area="alcove"),
                       dict(kind="body", target="worker"), dict(decisive="no")):
            with self.assertRaises((TypeError, ValueError)):
                echo(c, **change)
            self.assertEqual(c.dumps(), before)
        response = echo(c)
        self.assertEqual(response.result, "present")
        self.assertEqual(response.search.local, Fraction(3, 2))
        self.assertNotIn("alcove", str(c.known("visitor", "Needle")))
        self.assertReplay(c)

    def test_the_listener_can_lose_hearing(self):
        c = returning_steam()
        old = c.people.body("visitor")
        c.people.change_form("visitor", Body("Clay", senses=("sight",)), reason="Closed ears")
        snapshot = c.dumps()
        with self.assertRaises(ValueError):
            copper_echo(c)
        self.assertEqual(snapshot, c.dumps())
        c.people.change_form("visitor", old, reason="Open ears")
        copper_echo(c)
        c.people.change_form("visitor", Body("Clay", senses=("sight",)), reason="Closed again")
        with self.assertRaises(ValueError):
            echo(c)
        self.assertEqual(c.now, 0)

    def test_change_of_ground_or_later_failed_trial_blocks_divination(self):
        c = returning_steam()
        copper_echo(c)
        c.atlas.locate("visitor", "yard", reason="The iron gate rings.")
        with self.assertRaises(ValueError):
            echo(c)
        c.atlas.locate("visitor", "alcove", reason="Try again.")
        c.discoveries.trial("hum", "alcove", body="visitor", success=False,
                            evidence="No reply", outcome="The fork has cracked.")
        with self.assertRaises(ValueError):
            echo(c)
        with self.assertRaises(ValueError):
            c.surveys.calibrate("hum", kind="ware", target="ivory", area="house",
                                sense="hearing", evidence="A guess")
        self.assertFalse(c.known("visitor", "Needle"))
        self.assertReplay(c)

    def test_cannot_extend_one_demonstration_to_every_item(self):
        c = returning_steam()
        copper_echo(c)
        with self.assertRaises(ValueError):
            c.surveys.calibrate("hum", kind="ware", target="ivory", area="house",
                                sense="hearing", evidence="Another guess")
        self.assertEqual(len(c.surveys.calibrations("hum")), 1)

    def test_roll_call_cannot_see_through_closed_paving(self):
        c = bronze_hooves()
        c.atlas.locate("clerk", "tank", reason="Entered from the side channel.")
        result = c.surveys.examine("guest", "Wei", kind="body", target="clerk", extent="Paving",
                                   method="Roll call", senses=("sight",), decisive=True,
                                   basis="Every face in the rain is visible.")
        self.assertEqual(result.result, "absent")
        self.assertNotIn("tank", str(c.known("guest")))
        self.assertReplay(c)

    def test_cannot_force_a_concealed_sign_into_view(self):
        c = bronze_hooves()
        for senses, examined, context, expected in (
            (("hearing",), ("ring",), ("bare slab",), "unresolved"),
            (("sight",), ("ring",), (), "unresolved"),
            (("sight",), (), ("bare slab",), "unresolved"),
            (("sight",), ("ring",), ("bare slab",), "present"),
        ):
            row = c.surveys.examine("guest", "Ring", kind="trace", target="ring",
                                    extent="Paving", method="Inspection", senses=senses,
                                    examined=examined, context=context, decisive=True,
                                    basis="A small area")
            self.assertEqual(row.result, expected)
        self.assertEqual(len(c.known("guest", "Ring")), 1)
        self.assertReplay(c)

    def test_time_and_cover_at_completion_matter(self):
        c = bronze_hooves()
        c.traces.leave("print", "gate", SignOfPassage(
            "Heel", "A small heel", "sight", "Nine ran away", hidden_by=("mud",)))
        c.advance(59)
        row = c.surveys.examine("guest", "Heel", kind="trace", target="print", extent="Gate",
                                method="Look down", senses=("sight",), examined=("print", "gulp"),
                                context=("mud",), spent=1, basis="Raining", decisive=True)
        self.assertEqual(row.result, "unresolved")
        self.assertFalse(row.search.found)
        self.assertEqual(c.leads.state("drinking"), "expired")
        self.assertFalse(c.traces.intact("gulp"))
        self.assertEqual(look(c, bare=True).found, ("ring",))
        self.assertReplay(c)

    def test_lifting_the_slab_removes_the_old_sign_even_without_the_rumour(self):
        c = bronze_hooves()
        self.assertIsNone(c.atlas.plan("gate", "tank"))
        raise_slab(c, "clerk", method="Use the stable jack")
        self.assertIsNotNone(c.atlas.plan("gate", "tank"))
        self.assertNotIn("ring", look(c, bare=True).found)
        self.assertEqual(len(c.surveys.history("gate")), 2)
        self.assertNotIn("cistern", str(c.known("guest")))
        with self.assertRaises(ValueError):
            raise_slab(c, "guest", method="Open again")
        self.assertReplay(c)

    def test_a_missing_mark_does_not_consume_time(self):
        c = bronze_hooves()
        c.traces.leave("wet", "tank", SignOfPassage("Arch", "A splash", "hearing", "Water"))
        for key in ("wet", "not recorded"):
            with self.assertRaises((KeyError, ValueError)):
                c.surveys.examine("guest", "Leak", kind="trace", target=key, extent="Gate",
                                  method="Listen", senses=("hearing",), examined=(key,),
                                  spent=40, basis="Echo")
        self.assertEqual(c.now, 0)
        self.assertFalse(c.traces.visits("guest"))

    def test_the_last_fruit_has_left_the_supply(self):
        c = at_shed()
        def check():
            return c.surveys.examine("walker", "Pears", kind="lot", target="bruised",
                                     extent="Open tray", method="Count", senses=("sight",),
                                     decisive=True, basis="The entire tray is visible.")
        self.assertEqual(check().result, "present")
        c.harvest.use("bruised", 6, reason="The first gathering")
        self.assertEqual(check().result, "absent")
        self.assertEqual(c.harvest.available("pale"), 28)
        self.assertReplay(c)


class Maps(unittest.TestCase):
    def test_same_sheet_different_conventions(self):
        c = black_plums()
        self.assertIsNone(c.atlas.plan("below", "above", observer="merchant"))
        self.assertIsNotNone(c.atlas.plan("below", "above"))
        watch_brush(c)
        self.assertIsNotNone(c.atlas.plan("below", "above", observer="merchant"))
        self.assertIsNone(c.atlas.plan("above", "below", observer="merchant"))
        self.assertEqual([r.report.conditions.closed for r in c.surveys.readings("merchant")],
                         [True, False])
        c.letters.deliver("back", ("merchant",))
        c.surveys.read("back", "merchant", "Look for the tile")
        self.assertIsNotNone(c.atlas.plan("above", "below", observer="merchant"))
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_even_a_fresh_tracing_can_be_out_of_date(self):
        c = black_plums()
        c.advance(1000)
        c.atlas.set_route_conditions("up", closed=True, reason="Landslide")
        result = trace_copy(c)
        self.assertEqual(c.surveys.chart("tracing").original, "out")
        self.assertEqual(result.report.survey, c.atlas.reports("novice", "up")[0].survey)
        self.assertFalse(result.report.conditions.closed)
        self.assertEqual(result.report.received, c.now)
        leg = c.atlas.plan("below", "above", observer="pupil").legs[0]
        with self.assertRaises(ValueError):
            c.atlas.travel("pupil", leg)
        self.assertFalse(c.atlas.reports("pupil", "down"))
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_cannot_read_or_trace_an_unseen_strip(self):
        c = black_plums()
        with self.assertRaises(ValueError):
            c.surveys.read("back", "merchant", "A guess")
        parent = c.letters.edition("back")
        c.tell("merchant", "plums", parent.source, parent.statement)
        c.letters.write("guess", "merchant", "plums", c.letters.edition("back").statement,
                        source="Tavern", previous="back")
        with self.assertRaises(ValueError):
            c.surveys.copy("guess")
        self.assertFalse(c.atlas.reports("merchant", "down"))

    def test_different_lines_are_a_new_survey(self):
        c = black_plums()
        c.letters.write("new", "merchant", "plums", "The second gap", source="Memory",
                        previous="out")
        with self.assertRaises(ValueError):
            c.surveys.copy("new")
        with self.assertRaises(TypeError):
            c.surveys.read("out", "merchant", "What if?", interpreted=1)
        self.assertEqual(len(c.surveys.readings("merchant")), 1)

    def test_returning_reader_can_still_get_a_copy(self):
        c = black_plums()
        c.atlas.locate("pupil", "above", reason="A spring at the top")
        before = c.dumps()
        with self.assertRaises(ValueError):
            trace_copy(c)
        self.assertEqual(before, c.dumps())
        c.atlas.locate("pupil", "below", reason="Back to the market")
        trace_copy(c)
        self.assertEqual(c.surveys.readings("pupil")[0].report.conditions, Conditions())
