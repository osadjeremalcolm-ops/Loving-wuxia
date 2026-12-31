"""A portfolio keeps its failures. A witness speaks only for the work they saw."""

from dataclasses import replace
import json
import unittest

from living_wuxia import Body, Chronicle, Place
from living_wuxia.cast_antler import cast_antler, make_contact
from living_wuxia.creation import Design, Finish
from living_wuxia.missing_reef import compare_depths, missing_reef
from living_wuxia.professions import CraftLesson
from living_wuxia.winter_geese import BRIEF, offer_screen, winter_geese


class ProfessionsTest(unittest.TestCase):
    def again(self, c):
        loaded = Chronicle.loads(c.dumps())
        self.assertEqual(loaded.dumps(), c.dumps())
        return loaded

    def rejected(self, c, action, *args, **kwargs):
        before = c.dumps()
        with self.assertRaises((TypeError, ValueError)):
            action(*args, **kwargs)
        self.assertEqual(c.dumps(), before)

    def test_observation_alone_confers_no_mastery(self):
        c = cast_antler()
        p = c.professions
        fields = dict(evidence=("fork",), reliable="Locate a seam", limits="Wet antler")
        self.rejected(c, p.assess, "apprentice", "read cast antler", "observed",
                      mastery="Novice", **fields)
        self.rejected(c, p.assess, "apprentice", "read cast antler", "assisted", **fields)
        self.rejected(c, p.assess, "herder", "read cast antler", "observed", **fields)
        self.rejected(c, p.assess, "apprentice", "iron buckles", "observed", **fields)
        first = p.assess("apprentice", "read cast antler", "observed", **fields)
        second = make_contact(c)
        c = self.again(c)
        self.assertEqual(c.professions.history("apprentice", "read cast antler"), (first, second))
        self.assertEqual(second.mastery, "Novice")
        self.assertFalse(second.practice().qualified)
        self.assertEqual(c.people.specialists("read cast antler"), {"herder"})
        self.assertEqual(c.people.specialists("iron buckles"), {"apprentice"})
        self.rejected(c, make_contact, c)
        self.rejected(c, c.professions.assess, "apprentice", "read cast antler", "independent",
                      evidence=("fork", "contact"), reliable="Inspect a tine.", limits="No heat.")

    def test_a_single_interval_supports_multiple_observations_without_extra_hours(self):
        c = cast_antler()
        p = c.professions
        row = p.get("fork")
        p.record("return", "apprentice", replace(row.lesson, skill="listen for echo"),
                 mentor="herder", course="harness")
        self.assertEqual(row.entry, p.get("return").entry)
        self.assertEqual(c.training.get("harness").spent, 10)
        self.assertEqual(c.training.available("harness"), 0)
        self.rejected(c, p.record, "late", "smith", row.lesson, mentor="herder", course="harness")
        c.advance(3)
        self.rejected(c, p.record, "late", "apprentice", row.lesson, mentor="herder",
                      course="harness")
        c.training.record("harness", "No teacher", spent=0, conditions="Quiet", interruption="Rain")
        self.rejected(c, p.record, "late", "apprentice", row.lesson, mentor="herder",
                      course="harness")
        self.again(c)

    def test_passive_observation_is_possible_but_direct_work_needs_control(self):
        c = cast_antler()
        c.people.attach("smith", "eye", Body("Glass eye", senses=("sight",)),
                        place="smithy", passive=True, reason="An inherited instrument.")
        p = c.professions
        lesson = p.get("fork").lesson
        p.record("watched", "eye", lesson, mentor="herder")
        self.assertEqual(p.portfolio("smith"), ("watched",))
        self.rejected(c, p.record, "grip", "eye", replace(lesson, mode="independent"))
        self.rejected(c, p.record, "chosen", "eye", lesson, mentor="smith")
        c.people.link("eye", False, reason="Fog")
        self.rejected(c, p.record, "watched again", "eye", lesson, mentor="herder")
        self.rejected(c, p.record, "seen", "apprentice", lesson, mentor="herder",
                      witnesses=("eye",))
        self.again(c)

    def test_witnesses_and_teachers_have_to_be_there(self):
        c = cast_antler()
        p = c.professions
        lesson = p.get("fork").lesson
        self.rejected(c, p.record, "second", "apprentice", lesson)
        self.rejected(c, p.record, "second", "apprentice", replace(lesson, mode="independent"),
                      mentor="herder")
        c.atlas.add_place("fell", Place("moor", "Outside"))
        c.atlas.locate("herder", "fell", reason="Call in the herd.")
        self.rejected(c, p.record, "second", "apprentice", lesson, mentor="herder")
        self.rejected(c, make_contact, c)
        c.people.set_state("smith", "dormant", reason="Sleep")
        self.rejected(c, p.record, "second", "apprentice", replace(lesson, source="A scroll"),
                      witnesses=("smith",))

    def test_sources_in_a_field_assignment_leave_the_question_open(self):
        c = missing_reef()
        lesson = compare_depths(c).lesson
        c = self.again(c)
        self.assertEqual(len(c.known("pilot", "depth")), 2)
        self.assertEqual(c.commissions.get("channel").work[-1].event, lesson.result)
        self.assertFalse(c.commissions.get("channel").outcome)
        self.assertNotIn(c.fact("quake"), str(c.known("pilot")))
        self.rejected(c, c.professions.record, "other", "dyer", lesson, assignment="channel")
        self.rejected(c, compare_depths, c)

    def test_a_failed_brief_still_pays_for_materials_and_contributions(self):
        c = self.again(winter_geese())
        self.assertEqual(c.creation.get("sample").finish.quality, 4)
        self.assertFalse(c.creation.proven("sample"))
        self.assertEqual(c.harvest.lot("pith").quantity, 2)
        for who, amount in (("client", 60), ("paper", 12), ("scribe", 8), ("painter", 20)):
            self.assertEqual(c.markets.balance(who), amount)
        self.assertEqual(c.markets.outstanding("screen"), 60)
        self.assertEqual(c.professions.portfolio("paper"), ("grain",))
        self.assertEqual(c.professions.portfolio("scribe"), ("line",))
        self.rejected(c, c.professions.record, "fake", "teacher",
                      c.professions.get("flight").lesson, creation="sample")
        c.creation.test("sample", "A different day", met=BRIEF, evidence="Dry and hot.")
        self.assertTrue(c.creation.proven("sample"))
        self.rejected(c, offer_screen, c, "sample")

    def test_first_hand_references_do_not_transmit_private_limits(self):
        c = winter_geese()
        p = c.professions
        fields = dict(via="At the bath door", statement="The birds were clear.")
        self.rejected(c, p.refer, "flight", "paper", "actor", **fields)
        self.rejected(c, p.refer, "flight", "client", "client", **fields)
        ref = p.refer("flight", "client", "actor", **fields)
        c = self.again(c)
        self.assertEqual(c.professions.references("flight"), (ref,))
        self.assertEqual(c.known("actor", "flight")[0].statement, fields["statement"])
        self.assertNotIn(p.get("flight").lesson.unknown, str(c.known("actor")))
        self.assertFalse(c.known("scribe", "flight"))
        self.assertFalse(c.people.specialists("steam composition"))

    def test_scope_can_be_used_in_previous_specialist_queries(self):
        c = winter_geese()
        scope = c.professions.assess("painter", "steam composition", "independent",
                                     evidence=("flight",), reliable="Small birds.",
                                     limits="No folds.", mastery="Skilled")
        self.assertFalse(c.people.specialists(scope.skill, available=True))
        c.people.set_practice("painter", scope.skill, scope.practice(available=True),
                              reason="The teacher watched the trial.")
        c = self.again(c)
        self.assertEqual(c.people.specialists(scope.skill, available=True), {"painter"})
        self.assertFalse(c.people.specialists(scope.skill, teaching=True))
        self.assertFalse(c.people.specialists("dry stroke", available=True))

    def test_offer_requires_proof_and_never_answers_for_the_customer(self):
        c = winter_geese()
        goals = (*BRIEF, "full size")
        c.creation.plan("wings", "painter", Design("Silk flock", "client", goals,
                                                   "An open border wicks water.", "An old screen"))
        c.creation.finish("wings", Finish("A silk flock", "The folds hold.", 3, "Uncommon"))
        c.creation.test("wings", "Installed", met=BRIEF, evidence="The timing holds.")
        self.rejected(c, offer_screen, c, "wings")
        c.creation.test("wings", "Unfolded", met=("full size",), evidence="Covers the doorway.")
        offer_screen(c, "wings")
        c = self.again(c)
        self.assertFalse(c.social.agreed("delivery"))
        self.assertEqual(c.markets.outstanding("screen"), 60)
        self.assertEqual(c.creation.get("wings").holder, "painter")

    def test_invalid_saved_evidence_is_rejected(self):
        c = cast_antler()
        make_contact(c)
        data = json.loads(c.dumps())
        data["events"][-1][4] = "independent"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
        with self.assertRaises(ValueError):
            CraftLesson("carving", "expert", "make a frog", "stone", "crack", "why")
