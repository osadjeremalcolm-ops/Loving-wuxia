"""XV.6–8 and 11. Preserve failed, incomplete and disputed transmissions."""

from dataclasses import replace
import json
import unittest

from living_wuxia.borrowed_elbow import borrowed_elbow, receive
from living_wuxia.chronicle import Chronicle
from living_wuxia.empty_scabbard import empty_scabbard, try_cord
from living_wuxia.identity import Body
from living_wuxia.last_print import last_print, sell
from living_wuxia.reed_palace import enter, reed_palace, sound
from living_wuxia.walking_forge import lesson, walking_forge


class LegaciesTests(unittest.TestCase):
    def rejected(self, c, call, *args, **kw):
        before = c.dumps()
        with self.assertRaises((ValueError, KeyError, TypeError)):
            call(*args, **kw)
        self.assertEqual(before, c.dumps())

    def restored(self, c):
        raw = c.dumps()
        other = Chronicle.loads(raw)
        self.assertEqual(other.dumps(), raw)
        return other

    def test_registration_and_unique_original(self):
        c = last_print()
        original = c.legacies.get("ink").legacy
        for name, source, options in (
            ("ink", original, {}),
            ("other", original, {"ware": "leaf"}),
            ("count", original, {"uses": False}),
            ("empty", replace(original, parts=()), {}),
            ("binder", original, {"instructor": "buyer", "ware": "leaf"}),
        ):
            self.rejected(c, c.legacies.preserve, name, source, place="shop", **options)
        self.assertEqual(self.restored(c).legacies.get("ink").legacy, original)

    def test_actual_senses_and_observer_boundaries(self):
        c = last_print()
        for part, sense in (("margin", "pressure"), ("method", "sight"), ("ten", "touch")):
            self.rejected(c, c.legacies.study, "ink", "buyer", part, sense=sense,
                          observation="Ink")
        c.legacies.study("ink", "buyer", "margin", sense="sight", observation="Three dots",
                         meaning="A private reading")
        notes = c.known("buyer", "ink")
        self.assertEqual([n.statement for n in notes], ["Three dots"])
        self.assertEqual(c.known("lin", "ink"), ())
        self.assertNotIn("private", str(notes))
        self.assertEqual(self.restored(c).legacies.understood("ink", "buyer"), {"margin"})

    def test_retraction_keeps_the_old_reading(self):
        c = last_print()
        c.legacies.study("ink", "buyer", "margin", sense="sight", observation="Wet ink")
        c.legacies.lose("ink", "margin", reason="A spill")
        self.rejected(c, c.legacies.lose, "ink", "margin", reason="Again")
        self.assertFalse(c.legacies.understood("ink", "buyer"))
        for i in (-1, True, 1):
            self.rejected(c, c.legacies.reflect, "ink", "buyer", i, reason="Test", meaning="P")
        self.rejected(c, c.legacies.reflect, "ink", "finder", 0, reason="Test", meaning="A")
        c.advance(600)
        c.legacies.reflect("ink", "buyer", 0, reason="New copy", meaning="Printer's mark")
        self.assertEqual(c.legacies.understood("ink", "buyer"), {"margin"})
        c.legacies.reflect("ink", "buyer", 0, reason="A misreading", meaning=None)
        r = self.restored(c)
        self.assertFalse(r.legacies.understood("ink", "buyer"))
        self.assertEqual(r.legacies.glosses("ink", "buyer")[0].meaning, "Printer's mark")
        self.assertEqual(len(r.known("buyer", "ink")), 1)
        self.rejected(c, c.legacies.study, "ink", "buyer", "margin", sense="sight",
                      observation="No page")

    def test_sale_changes_custody_without_teaching_or_settling(self):
        c = last_print()
        self.assertEqual(sell(c), 30)
        self.assertEqual(c.markets.ware("leaf").holder, "buyer")
        self.assertEqual(c.households.claim("share").remaining, 15)
        self.assertEqual(c.legacies.understood("ink", "buyer"), set())
        self.assertFalse(c.legacies.admitted("ink", "buyer", "method"))
        c.markets.pay_claim("share", 15, "Paid from takings")
        self.assertEqual(self.restored(c).markets.balance("finder"), 15)

    def test_follow_ware_through_actual_journey(self):
        c = last_print()
        sell(c)
        c.atlas.travel("buyer", c.atlas.plan("shop", "quay", actor="buyer").legs[0])
        self.rejected(c, c.legacies.study, "ink", "buyer", "margin",
                      sense="sight", observation="Far away")
        c.markets.carry("leaf", "buyer", "Packed with the buyer")
        c.legacies.study("ink", "buyer", "margin", sense="sight", observation="Salt stain")
        c = self.restored(c)
        self.assertEqual(c.legacies.place("ink"), "quay")
        self.assertEqual(c.legacies.get("ink").place, "shop")

    def test_consent_capacity_and_body(self):
        c = borrowed_elbow()
        self.rejected(c, receive, c)
        c.social.answer("gift", "guest", "accept")
        c.social.answer("gift", "dancer", "withdraw")
        self.rejected(c, receive, c)
        c.social.answer("gift", "dancer", "accept")
        self.assertEqual(c.legacies.remaining("rain"), 1)
        receive(c)
        self.rejected(c, receive, c)
        c = self.restored(c)
        self.assertEqual(c.legacies.remaining("rain"), 0)
        self.assertEqual(c.legacies.understood("rain", "guest"), {"lift"})
        self.assertIsNone(c.martial.mastery("guest", "wing"))
        self.assertEqual(c.martial.assess("guest", "wing").missing_traits, ("seven hinges",))
        c.people.change_form("guest", Body("Wing", senses=("touch",), traits=("seven hinges",)),
                             reason="A separate transformation.")
        self.assertTrue(c.martial.assess("guest", "wing").possible)
        self.assertIsNone(c.martial.mastery("guest", "wing"))

    def test_access_can_be_withdrawn_before_study(self):
        c = borrowed_elbow()
        c.social.answer("gift", "guest", "accept")
        c.legacies.access("rain", "guest", "lift", by="dancer", granted=False,
                          reason="Lan asks for more time.")
        self.rejected(c, receive, c)
        self.assertTrue(c.legacies.decisions("rain", "guest", "lift")[0].granted)
        self.assertFalse(self.restored(c).legacies.admitted("rain", "guest", "lift"))

    def test_trial_token_does_not_elect_a_teacher(self):
        c = reed_palace()
        self.rejected(c, enter, c)
        self.rejected(c, c.legacies.access, "lock", "steward", "catch",
                      token="tooth", granted=True, reason="Wanted")
        sound(c)
        self.rejected(c, enter, c)
        c.markets.sell("tooth", "heir", "steward", 1, "Redemption")
        enter(c)
        self.assertEqual(c.atlas.position("heir"), "choir")
        self.assertEqual(c.markets.ware("tooth").place, "porch")
        self.assertEqual(c.gates.preview("out", "body").entry, 20)
        self.assertNotIn("heir", c.martial.recognised("wards", "public tutor"))
        self.rejected(c, c.gates.cross, "out", "heir", reason="Return", anchor="P", exit_plan="B")
        c.advance(18)
        c.gates.cross("out", "heir", reason="Return", anchor="The reed", exit_plan="Walk")
        c = self.restored(c)
        self.assertEqual((c.now, c.reading("reed")), (22, 66))
        self.assertEqual(c.atlas.position("heir"), "porch")

    def test_a_sealed_city_still_lives(self):
        c = reed_palace()
        c.gates.close("in", reason="Broken note")
        c.advance(181)
        self.assertIsNone(c.gates.preview("in", "body"))
        self.assertEqual(c.people.experience("child").active, 543)
        self.assertEqual(c.gates.preview("out", "body").entry, 200)
        self.assertFalse(c.legacies.admitted("harmony", "heir", "entry"))

    def test_alternative_is_independent_of_damaged_original(self):
        c = empty_scabbard()
        self.rejected(c, try_cord, c)
        for key, part, person in (("curve", "lip", "net"), ("close", "turn", "guard")):
            c.legacies.access(key, "pupil", part, by=person, granted=True, reason="Granted")
            c.legacies.study(key, "pupil", part, sense="touch", observation="Signal", meaning="Tap")
        c.legacies.lose("curve", "lip", reason="Worn away")
        attempt = try_cord(c)
        self.assertEqual(attempt.sources, (("curve", "lip"), ("close", "turn")))
        self.rejected(c, try_cord, c)
        self.rejected(c, c.discoveries.trial, "cord", "yard", body="pupil", success=True,
                      outcome="Working", evidence="A twitch")
        for success, result in ((False, "Double tap"), (True, "One tap")):
            c.discoveries.trial("cord", "yard", body="pupil", success=success,
                                materials=("float", "cord"), outcome=result, evidence="A witness")
        r = self.restored(c)
        self.assertEqual([t.success for t in r.legacies.tests("cord")], [False, True])
        self.assertEqual(r.legacies.version("cord"), attempt)
        self.assertFalse(r.martial.recognised("guild", "teach"))

    def test_stale_contact_and_ambitions(self):
        c = walking_forge()
        self.assertEqual(c.households.holder("shop", "sign"), "cousin")
        self.assertFalse(c.companions.response("ride").allows)
        self.rejected(c, lesson, c)
        c.companions.contact("tap", "teacher", "cousin", "show one rim", allows=True,
                             sense="touch", signal="Warm palm", motive="Help", way_out="Track")
        c.advance(1)
        self.rejected(c, lesson, c)
        c.atlas.travel("teacher", c.atlas.plan("green", "mud", actor="teacher").legs[0])
        c.legacies.access("heat", "cousin", "rim", granted=True, reason="Invite")
        self.rejected(c, c.legacies.study, "heat", "cousin", "rim", sense="touch",
                      observation="Cannot reach")
        self.assertEqual(self.restored(c).legacies.place("heat"), "mud")

    def test_one_lesson_leaves_the_job_open(self):
        c = walking_forge()
        c.companions.contact("tap", "teacher", "cousin", "show one rim", allows=True,
                             sense="touch", signal="Warm palm", motive="Help", way_out="Track")
        self.assertEqual(lesson(c).lesson.mode, "observed")
        self.assertEqual(self.restored(c).households.claim("rims").remaining, 3)
        self.rejected(c, lesson, c)
        self.assertFalse(c.legacies.admitted("heat", "cousin", "rim"))
        self.assertEqual(c.legacies.understood("heat", "cousin"), {"rim"})

    def test_forged_journal(self):
        c = borrowed_elbow()
        c.social.answer("gift", "guest", "accept")
        receive(c)
        data = json.loads(c.dumps())
        data["events"].append(data["events"][-1])
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
