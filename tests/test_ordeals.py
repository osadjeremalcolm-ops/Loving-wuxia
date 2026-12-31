"""The keeper rules on changes. Clocks, danger, attainment and evidence stay separate."""

from fractions import Fraction
import json
import unittest

from living_wuxia.chronicle import Chronicle
from living_wuxia.geography import Place
from living_wuxia.identity import Body, Person
from living_wuxia.kiln_heights import close_shutters, finish_firing, kiln_heights
from living_wuxia.ordeals import Hazard, Ordeal
from living_wuxia.reserves import Reserve
from living_wuxia.sleeping_drum import first_thunder, raise_canopy, sleeping_drum


class ReplayCase(unittest.TestCase):
    def replay(self, c):
        save = c.dumps()
        restored = Chronicle.loads(save)
        self.assertEqual(restored.dumps(), save)
        return restored

    def reject(self, c, fn, *args, **kwargs):
        save = c.dumps()
        with self.assertRaises((ValueError, TypeError, KeyError)):
            fn(*args, **kwargs)
        self.assertEqual(c.dumps(), save)


class OrdealTests(ReplayCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("plain")
        c.add_world("dream", 2, parent="plain", reading=10)
        c.atlas.add_place("well", Place("plain", "The dry well"))
        c.atlas.add_place("gate", Place("dream", "A door inside the dream"))
        c.people.add_person("child", Person("Shi"), Body("Human"), place="well")
        c.reserves.set("child", "root", Reserve(2, 2, 1, innate=True),
                       reason="The first two buds.")
        self.trial = Ordeal("well", "A ghost in the bucket", "The rope sings.",
                            "The singer and the well", "Singing in unison draws a second ghost.",
                            "Release the old song.", needs=("name", "melody"))

    def test_mobile_threat_and_stationary_harm_use_their_own_clocks(self):
        c = self.c
        exposed = ["the village"]
        dry = Hazard("thirst", "well", "The water sinks.", exposed, due=2)
        voice = Hazard("voice", "well", "A second voice speaks.", follows="child", due=3)
        c.ordeals.begin("song", self.trial, hazards=[dry, voice])
        exposed.append("the entire province")
        c.atlas.locate("child", "gate", reason="Shi falls through the door.")
        self.assertEqual(c.ordeals.location("song", "voice"), "gate")
        self.assertEqual(c.ordeals.location("song", "thirst"), "well")
        c.advance(2)
        self.assertEqual(c.ordeals.due("song"), (dry,))
        self.assertEqual(dry.exposed, ("the village",))
        redirected = Hazard("thirst", "gate", "The gate drinks the dream.",
                            ("the sleeper",), due=Fraction(31, 2))
        c.ordeals.turn("song", "divert", change="An old channel opens.", basis="The rope parts.",
                       clear=("thirst",), add=(redirected,))
        c.advance(Fraction(3, 4))
        c = self.replay(c)
        self.assertEqual(c.ordeals.due("song"), (redirected,))
        c.advance(Fraction(1, 4))
        self.assertEqual(c.ordeals.due("song"), (voice, redirected))
        self.assertEqual(c.ordeals.get("song").outcome, "open")
        self.assertEqual(c.ordeals.history("song")[0].hazards, (dry, voice))
        self.assertEqual(c.known("child"), ())
        self.assertEqual(c.people.experience("child").state, "active")

    def test_partial_progress_can_be_lost_and_danger_outlive_the_transformation(self):
        c = self.c
        harm = Hazard("voice", "well", "The ghost borrows a voice.")
        c.ordeals.begin("song", self.trial, hazards=(harm,))
        turn = c.ordeals.turn
        turn("song", "hear", change="A verse", basis="Grandmother's lesson",
             fulfil=("melody", "name"))
        self.reject(c, turn, "close", change="Done", basis="Both known", outcome="completed")
        turn("song", "forget", change="The name fades.", basis="The echo", lose=("name",),
             clear=("voice",))
        self.assertEqual(c.ordeals.get("song").missing, ("name",))
        self.reject(c, turn, "close", change="Done", basis="No harm", outcome="completed")
        turn("song", "witness", change="Auntie returns.", basis="She remembers the name.",
             fulfil=("name",), outcome="completed")
        self.reject(c, turn, "again", change="Sing", basis="Encore")
        self.assertEqual(self.replay(c).ordeals.history("song"), c.ordeals.history("song"))

    def test_innate_cost_is_checked_and_spent_once_after_all_other_validation(self):
        c = self.c
        c.ordeals.begin("song", self.trial)
        kwargs = dict(change="Keep the echo.", basis="One bud closes.",
                      body="child", costs={"root": 1})
        self.reject(c, c.ordeals.turn, "song", "hold", **kwargs)
        kwargs["consequence"] = "The bud will not open again."
        for invalid in (dict(clear=("absent",)), dict(fulfil=("name", "name")),
                        dict(lose=("melody",)), dict(outcome="completed"),
                        dict(add=(Hazard("other", "nowhere", "No site"),))):
            self.reject(c, c.ordeals.turn, "song", "hold", **kwargs, **invalid)
        c.ordeals.turn("song", "hold", **kwargs)
        self.reject(c, c.ordeals.turn, "song", "hold", **kwargs)
        c = self.replay(c)
        self.assertEqual(c.reserves.get("child", "root").amount, 1)
        self.assertEqual(c.ordeals.get("song").consequence, kwargs["consequence"])
        self.assertEqual(c.ordeals.get("song").costs, (("root", 1),))

    def test_no_duplicate_hazard_or_unknown_carrier_and_no_forged_completion(self):
        c = self.c
        h = Hazard("voice", "gate", "The ghost speaks.")
        for group in ((h, h), (Hazard("voice", "well", "A stranger", follows="other"),)):
            self.reject(c, c.ordeals.begin, "song", self.trial, hazards=group)
        c.ordeals.begin("song", self.trial, hazards=(h,))
        self.reject(c, c.ordeals.turn, "song", "more", change="Echo", basis="Ghost", add=(h,))
        c.ordeals.turn("song", "release", change="Silence", basis="Ghost released",
                       clear=("voice",), outcome="ended")
        data = json.loads(c.dumps())
        data["events"][-1][-1] = "completed"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))

    def test_heart_demon_has_no_required_answer_or_cost(self):
        c = self.c
        c.ordeals.begin("table", Ordeal(
            "well", "A memory of an absent teacher", "A sixth bowl appears by the water.",
            "One pupil", "The reflection speaks.", "A pause away from the water.",
        ))
        c.tell("child", "bowl", "From the well", "A sixth bowl waits beside the teacher.")
        c.ordeals.turn("table", "pause", change="The pupil goes to fetch a witness.",
                       basis="The reflection cannot follow.", outcome="ended")
        self.assertEqual(len(self.replay(c).known("child")), 1)
        self.assertEqual(c.reserves.get("child", "root").amount, 2)


class SleepingDrumTests(ReplayCase):
    def test_custom_canopy_cannot_spend_another_breath_or_end_the_wave(self):
        for changes in (dict(fulfil=("first sound",)), dict(outcome="ended"),
                        dict(add=(Hazard("silence", "school", "The pipe snapped."),)), {}):
            with self.subTest(changes=changes):
                c = sleeping_drum()
                if not changes:
                    c.ordeals.turn("bell", "wave", change="A gust", basis="A loose board")
                c.ordeals.turn("bell", "canopy", change="Try a different covering.",
                               basis="The elder intervened.", body="student", clear=("strike",),
                               costs={"breath": 1}, **changes)
                c.advance(10)
                self.reject(c, first_thunder, c, along_bronze=True)
                self.assertEqual(c.reserves.get("student", "breath").amount, 1)
                self.assertTrue(c.calendar.active("thunder"))

    def test_earthing_does_not_grant_the_sound_and_the_air_can_carry_it(self):
        c = sleeping_drum()
        self.assertIn("bronze pipe", repr(c.known("student")))
        self.assertNotIn("second gong", repr(c.known("student")))
        prepared = raise_canopy(c)
        self.assertEqual((prepared.hazards, prepared.missing), ((), ("first sound",)))
        self.reject(c, first_thunder, c)
        self.reject(c, raise_canopy, c)
        c.advance(8)
        self.assertEqual(first_thunder(c).outcome, "completed")
        self.assertFalse(c.calendar.active("thunder"))
        self.assertEqual(self.replay(c).reserves.get("student", "breath").amount, 1)
        self.reject(c, first_thunder, c)

    def test_same_seal_same_safety_different_sound(self):
        c = sleeping_drum()
        raise_canopy(c, seals_air=True)
        c.advance(8)
        self.assertEqual(c.ordeals.due("bell")[0].name, "silence")
        other = self.replay(c)
        missed = first_thunder(c)
        caught = first_thunder(other, along_bronze=True)
        self.assertEqual((missed.outcome, missed.missing), ("ended", ("first sound",)))
        self.assertEqual((caught.outcome, caught.missing), ("completed", ()))
        self.assertEqual(missed.effects[0], caught.effects[0])
        self.assertEqual(self.replay(other).reserves.get("student", "breath").amount, 0)
        self.assertEqual(self.replay(c).reserves.get("student", "breath").amount, 1)

    def test_no_late_canopy_or_unlearned_shortcut(self):
        c = sleeping_drum()
        c.advance(8)
        self.reject(c, raise_canopy, c)
        c.advance(2)
        self.reject(c, first_thunder, c)
        self.assertEqual(c.ordeals.due("bell")[0].name, "strike")
        c = sleeping_drum()
        raise_canopy(c, seals_air=True)
        c.arts.retire("student", "conduct", reason="An injury spoiled the exercise.")
        c.advance(8)
        self.reject(c, first_thunder, c, along_bronze=True)
        self.assertTrue(c.calendar.active("thunder"))
        c.advance(1)
        self.reject(c, first_thunder, c)


class KilnTests(ReplayCase):
    def test_custom_shutter_step_cannot_advance_time_or_grant_a_core(self):
        for changes in (dict(clear=()), dict(clear=("new",), fulfil=("coordinated returns",)),
                        dict(clear=("new", "old"), outcome="ended"), dict(clear=("new",))):
            with self.subTest(changes=changes):
                c = kiln_heights()
                if changes == dict(clear=("new",)):
                    c.ordeals.turn("flue", "settle", change="The ridge shifts.", basis="A tremor")
                c.ordeals.turn("flue", "shut", change="The rope broke.", basis="A fault",
                               body="foreman", **changes)
                for vent in (True, False):
                    self.reject(c, finish_firing, c, return_heat=vent)
                self.assertEqual(c.now, 0)
                self.assertEqual(c.progression.pending("potter"), ("core",))
                self.assertEqual(c.progression.get("potter").rank, 7)
                self.assertEqual(c.reserves.get("potter", "heat").amount, 12)

    def test_only_present_active_witnesses_can_receive_signals_and_reports(self):
        for reason in ("ended", "dormant", "away", "disconnected", "missing sense"):
            with self.subTest(reason=reason):
                def unavailable(who):
                    c = kiln_heights()
                    if reason in ("ended", "dormant"):
                        c.people.set_state(who, reason, reason="The fall")
                    elif reason == "away":
                        c.atlas.add_place("home", Place("district", "Across the river"))
                        c.atlas.locate(who, "home", reason="Leave the hill.")
                    elif reason == "disconnected":
                        c.people.link(who, False, reason="A spiritual veil.")
                    else:
                        c.people.change_form(who, Body("Human", senses=("touch",)),
                                             reason="A thick hood.")
                    return c

                c = unavailable("potter")
                initial = c.known("potter")
                close_shutters(c)
                self.assertEqual(c.known("potter"), initial)
                if reason == "missing sense":
                    finish_firing(c, return_heat=False)
                    self.assertEqual(c.known("potter"), initial)
                    self.assertTrue(c.known("foreman", "loads"))
                else:
                    self.reject(c, finish_firing, c, return_heat=False)
                c = unavailable("foreman")
                finish_firing(c, return_heat=True)
                self.assertFalse(c.known("foreman", "loads"))
                self.assertIn("association", self.replay(c).known("potter", "loads")[-1].statement)

    def test_foreman_reduces_cost_without_doing_the_crossing(self):
        c = kiln_heights()
        self.assertIn("twelve kilns", repr(c.known("potter")))
        self.assertNotIn("hairline crack", repr(c.known("potter")))
        close_shutters(c)
        self.assertEqual((c.now, c.atlas.position("foreman")), (4, "shutters"))
        self.assertEqual([h.name for h in c.ordeals.get("flue").hazards], ["old"])
        self.reject(c, close_shutters, c)
        c = self.replay(c)
        result = finish_firing(c, return_heat=True)
        self.assertIn("finish normally", result.effects[0])
        self.assertIn("leave for the clinics", result.effects[1])
        self.assertEqual(result.outcome, "ended")
        self.assertEqual(c.progression.result("core").outcome, "interrupted")
        self.assertEqual(c.progression.get("potter").rank, 7)
        self.assertEqual(c.reserves.get("potter", "heat").amount, 6)
        self.assertEqual(self.replay(c).interiors.get("chambers").local, 36)
        self.reject(c, finish_firing, c, return_heat=True)

    def test_saved_and_lost_commissions_do_not_set_the_rank(self):
        for shutters in (False, True):
            with self.subTest(shutters=shutters):
                c = kiln_heights()
                if shutters:
                    close_shutters(c)
                result = finish_firing(c, return_heat=False)
                self.assertEqual(result.outcome, "completed")
                self.assertIn("carts leave empty", result.effects[1])
                self.assertEqual("finish normally" in result.effects[0], shutters)
                self.assertEqual(c.reserves.get("potter", "heat").amount, 12)
                self.assertTrue(c.progression.result("core").evidence.lasting)
                self.assertEqual(self.replay(c).progression.get("potter").rank, 8)

    def test_clocks_and_loads_after_late_action(self):
        c = kiln_heights()
        c.change_rate("district", 2, "The hill enters a quick spring.")
        c.advance(1)
        self.reject(c, close_shutters, c)
        early = self.replay(c)
        self.assertIn("finish normally", finish_firing(early, return_heat=True).effects[0])
        self.assertEqual(early.reserves.get("potter", "heat").amount, 0)
        c.advance(2)
        self.assertEqual([h.name for h in c.ordeals.due("flue")], ["new"])
        self.assertEqual(c.progression.pending("potter"), ("core",))
        result = finish_firing(c, return_heat=True)
        self.assertIn("set cold", result.effects[0])
        self.assertIn("leave for the clinics", result.effects[1])
        self.assertEqual((result.when, result.local), (6, 1092))
        self.assertEqual(self.replay(c).reserves.get("potter", "heat").amount, 6)

    def test_cannot_promise_missing_heat_or_change_the_past(self):
        c = kiln_heights()
        c.reserves.spend("potter", {"heat": 1}, reason="Keep the runner warm.")
        self.reject(c, finish_firing, c, return_heat=True)
        c.advance(12)
        self.reject(c, finish_firing, c, return_heat=False)
        self.assertEqual(len(c.ordeals.due("flue")), 2)
        self.assertEqual(self.replay(c).progression.get("potter").rank, 7)
