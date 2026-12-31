"""Competing interventions, custody and the boundaries between lives."""

from fractions import Fraction
import json
import unittest

from living_wuxia import Body, Chronicle, Habitat, Person, Safeguard, Support
from living_wuxia.afterlives import examine_lamp, song_guest, tap, wrong_house
from living_wuxia.inner_scenes import funeral_embassy
from living_wuxia.seasons import YEAR
from living_wuxia.travelling_judge import catch, drown, germinate, take_cut, travelling_judge


def home(c):
    c.atlas.travel("servant", c.atlas.plan("ford", "home", actor="servant").legs[0])


def reed(c, key="reed_child"):
    return c.souls.intervene("reed", trigger="the reed opens", result="One reed stirs.",
                             successor=key, person=Person("Rush"), body=Body("Reed child"))


def wake(c):
    return c.souls.intervene("wake", trigger="the old pulse", result="Lan draws a breath.")


class Interventions(unittest.TestCase):
    def unchanged(self, c, operation, *args, **kwargs):
        old = c.dumps()
        with self.assertRaises(ValueError):
            operation(*args, **kwargs)
        self.assertEqual(c.dumps(), old)

    def replay(self, c):
        restored = Chronicle.loads(c.dumps())
        self.assertEqual(restored.dumps(), c.dumps())
        self.assertEqual(restored.souls.history("lan"), c.souls.history("lan"))
        return restored

    def test_fish_leaves_a_living_judge_and_an_empty_fan(self):
        c = travelling_judge()
        self.unchanged(c, c.souls.intervene, "fish", trigger="fever", result="Fish breaks.")
        self.assertEqual(take_cut(c), c.souls.spent("clay"))
        self.unchanged(c, catch, c)
        self.unchanged(c, take_cut, c)
        self.assertEqual(c.people.experience("judge").state, "active")
        self.assertIsNone(c.souls.spent("paper"))
        self.assertEqual(self.replay(c).souls.get("lan").state, "embodied")

    def test_drowning_may_bypass_the_fish_and_release_the_grip(self):
        c = travelling_judge()
        c.people.direct("judge", "appeals")
        drown(c)
        self.assertIsNone(c.souls.spent("clay"))
        self.assertIsNone(c.people.mind("judge").attachment("judge").hold)
        self.unchanged(c, take_cut, c)
        self.assertEqual(c.people.experience("judge").state, "ended")
        self.unchanged(c, c.people.set_state, "judge", "active", reason="Wish")
        self.unchanged(c, c.people.attach, "judge", "copy", Body("Paper"), place="ford",
                       reason="A copy")
        self.unchanged(c, c.souls.prepare, "late", "lan",
                       Safeguard("catch", "paper", "now", "Invent a fan after the event."))
        c.advance(Fraction(299, 100))
        catch(c)
        c.advance(1)
        self.assertEqual(self.replay(c).souls.get("lan").state, "held")

    def test_window_is_exclusive_and_release_is_final(self):
        c = travelling_judge()
        drown(c)
        c.advance(3)
        self.unchanged(c, catch, c)
        self.assertEqual(self.replay(c).souls.get("lan").state, "gone")
        c = travelling_judge()
        drown(c)
        catch(c)
        home(c)
        c.souls.release("lan", reason="The stroke dries into a farewell.")
        self.unchanged(c, reed, c)
        self.assertEqual(self.replay(c).souls.get("lan").state, "gone")

    def test_bring_the_fan_then_the_body(self):
        c = travelling_judge()
        drown(c)
        catch(c)
        self.assertIn("subject out of reach", c.souls.obstacles("wake", trigger="the old pulse"))
        self.unchanged(c, c.souls.hand_over, "paper", carrier="cousin", reason="Across the river")
        home(c)
        c = self.replay(c)
        self.assertEqual(c.souls.get("lan").place, "home")
        self.assertEqual(c.souls.history("lan")[-1].place, "ford")
        self.unchanged(c, wake, c)
        self.assertIsNone(c.souls.spent("pearl"))
        c.atlas.locate("judge", "home", reason="A second party brings the repaired body.")
        c.souls.hand_over("paper", place="home", accessible=False, reason="Sealed in a chest")
        self.unchanged(c, wake, c)
        c.souls.hand_over("paper", carrier="cousin", reason="Bei unlocks the chest.")
        wake(c)
        self.assertEqual(c.people.experience("judge").state, "active")
        self.assertTrue(c.known("judge", "appeal"))
        self.assertEqual(c.souls.spent("pearl").safeguard, "wake")
        self.unchanged(c, reed, c)
        self.assertEqual(self.replay(c).souls.get("lan").person, "judge")

    def test_restoration_resets_the_delay_for_the_next_death(self):
        c = travelling_judge()
        drown(c)
        catch(c)
        home(c)
        c.atlas.locate("judge", "home", reason="The repaired body arrives.")
        wake(c)
        c.advance(YEAR)
        self.unchanged(c, germinate, c)
        c.souls.die("lan", cause="The roof falls in.", remains="Beneath the tiles")
        self.unchanged(c, germinate, c)
        c.advance(YEAR)
        germinate(c)
        self.assertEqual(self.replay(c).souls.get("lan").state, "gone")

    def test_a_compatible_site_is_an_independent_requirement(self):
        c = travelling_judge()
        c.souls.prepare("mist", "lan", Safeguard("ghost", "pearl", "dawn",
                                                 "Give the breath a temporary form.",
                                                 needs=("river mist",)))
        drown(c)
        catch(c)
        home(c)
        self.assertEqual(c.souls.obstacles("mist", trigger="dawn"), ("unsuitable site",))
        c.interiors.habitat("home", Habitat(conditions=("river mist",)),
                            reason="A cold morning after the flood.")
        c.souls.intervene("mist", trigger="dawn", result="A voice sounds.",
                          successor="voice", person=Person("Morning"), body=Body("Mist"))
        self.unchanged(c, reed, c)
        self.assertEqual(self.replay(c).souls.get("lan").person, "voice")

    def test_seed_chooses_one_memory_and_has_its_own_life(self):
        c = travelling_judge()
        drown(c)
        catch(c)
        c.advance(YEAR - 1)
        self.unchanged(c, germinate, c)
        c.advance(1)
        germinate(c)
        c = self.replay(c)
        self.assertEqual(c.souls.get("lan").state, "held")
        self.assertFalse(c.souls.tracked("sapling"))
        self.assertEqual([a.subject for a in c.known("sapling")], ["Yu"])
        self.assertEqual(c.souls.recollections("sapling")[0].origin, "judge")
        self.assertFalse(c.known("sapling", "appeal"))
        self.unchanged(c, germinate, c)
        home(c)
        reed(c)
        self.assertEqual(c.souls.get("lan").person, "reed_child")
        self.assertEqual(c.people.experience("judge").state, "ended")
        self.assertFalse(c.known("reed_child"))
        self.assertFalse(c.souls.recollections("reed_child"))
        self.unchanged(c, wake, c)
        self.unchanged(c, c.souls.trace, "second", "reed_child", basis="Other name")
        self.replay(c)

    def test_no_occupied_vessel_or_preexisting_observer_as_a_successor(self):
        c = travelling_judge()
        drown(c)
        catch(c)
        home(c)
        c.tell("scribe", "private", "The escort", "Filed under another name.")
        c.atlas.report("mapper", "road", "Private route")
        c.atlas.locate("pilot", "ford", reason="Before the storm")
        c.atlas.set_budget("walker", "walk", 480, reason="Rested")
        for who in ("judge", "daughter", "scribe", "mapper", "pilot", "walker"):
            with self.subTest(who=who):
                self.unchanged(c, reed, c, who)
                self.assertIsNone(c.souls.spent("pearl"))
        reed(c)
        self.replay(c)

    def test_loss_of_control_or_a_new_operator_prevents_a_catch(self):
        c = travelling_judge()
        c.people.attach("servant", "slip", Body("Letter"), place="ford",
                        reason="The spirit folds another hand.")
        c.souls.prepare("hand", "lan", Safeguard("catch", "paper", "departure",
                                                 "Grip the fan.", operator="slip"))
        c.people.separate("slip", Person("Younger letter"), share_memories=False,
                          reason="A new recipient answers.")
        c.people.set_state("servant", "dormant", reason="Ink washed away")
        drown(c)
        self.unchanged(c, catch, c)
        self.assertIn("different operator", c.souls.obstacles("hand", trigger="departure"))
        self.replay(c)

    def test_multiple_vessels_must_be_resolved_before_death(self):
        c = travelling_judge()
        self.unchanged(c, c.people.set_state, "judge", "ended", reason="Skip the fish")
        c.people.attach("judge", "seal", Body("Seal"), place="ford", reason="Writing hand")
        self.unchanged(c, drown, c)
        c.people.separate("seal", Person("Red Hand"), share_memories=True, reason="Split stroke")
        drown(c)
        self.assertTrue(c.known("seal", "appeal"))
        self.assertEqual(c.people.experience("seal").state, "active")
        self.replay(c)

    def test_later_accounts_cannot_become_memories_of_an_earlier_life(self):
        c = travelling_judge()
        drown(c)
        n = len(c.known("judge"))
        c.tell("judge", "lament", "An altar", "Your daughter has arrived.")
        self.unchanged(c, c.souls.prepare, "overreach", "lan",
                       Safeguard("ghost", "paper", "call", "Call his name.", memories=(n,)))
        self.unchanged(c, c.souls.provide, "clay", Support("Copy", "Wish", place="home"))
        with self.assertRaises(ValueError):
            Support("Fan", "Paper", place="ford", carrier="judge")
        with self.assertRaises(ValueError):
            Safeguard("restore", "paper", "call", "Call his name.", memories=(0,))

    def test_held_or_departing_soul_must_be_resolved_before_world_loss(self):
        c = funeral_embassy()
        c.people.add_person("last", Person("An"), Body("Mortal"), place="pier")
        c.souls.trace("name", "last", basis="A name still ringing")
        c.souls.die("name", cause="Falling pier", remains="At the pier", continuation="A note")
        kwargs = dict(survivors=(), losses=("Pier",), effects=("The gate closes.",),
                      reason="The last bell cracks.")
        self.assertEqual(c.souls.in_world("sound"), {"name"})
        self.unchanged(c, c.interiors.destroy, "sound", **kwargs)
        c.souls.release("name", reason="The final echo fades.")
        c.interiors.destroy("sound", **kwargs)
        self.unchanged(c, c.karma.record, "toll", "heir", "Collect a toll", place="pier",
                       intention="Save money for a new harbour")
        self.assertFalse(Chronicle.loads(c.dumps()).interiors.active("sound"))

    def test_changed_time_or_duplicated_support_rejected_on_replay(self):
        c = travelling_judge()
        drown(c)
        c.advance(1)
        catch(c)
        data = json.loads(c.dumps())
        data["events"].append(data["events"][-1])
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
        data["events"].pop()
        data["events"][-2] = ["advance", "3"]
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))


    def test_guardian_can_leave_before_the_first_cut(self):
        c = travelling_judge()
        home(c)
        take_cut(c)
        self.assertFalse(c.known("servant", "fish"))
        drown(c)
        self.unchanged(c, catch, c)
        self.assertIsNone(self.replay(c).souls.spent("paper"))


class OtherLives(unittest.TestCase):
    def test_three_histories_open_on_the_same_lantern(self):
        seen = set()
        results = set()
        for cause in ("wood", "hearth", "rebirth"):
            c = wrong_house(cause=cause)
            seen.add(c.known("widow"))
            self.assertEqual(c.people.person("boy").households, ("The Tu family",))
            self.assertFalse(c.known("boy", "carving"))
            if cause == "rebirth":
                self.assertEqual(c.souls.get("ting").person, "boy")
                self.assertTrue(c.known("boy", "chestnuts"))
            else:
                self.assertEqual(c.souls.get("ting").state, "gone")
                self.assertFalse(c.souls.recollections("boy"))
            with self.assertRaises(ValueError):
                examine_lamp(c)
            c.social.answer("supper", "widow", "accept")
            examine_lamp(c)
            results.add(c.known("widow", "test")[0].statement)
            self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())
        self.assertEqual((len(seen), len(results)), (1, 3))

    def test_a_ghost_can_learn_something_new_and_choose_a_different_life(self):
        c = song_guest()
        self.assertEqual(c.souls.get("voice").person, "guest")
        self.assertEqual(c.people.experience("singer").state, "ended")
        self.assertFalse(c.known("guest", "kin"))
        with self.assertRaises(ValueError):
            c.people.perceive("guest", "sight", "bride", "Stern", "I see the bride.")
        tap(c, stern=True)
        self.assertFalse(c.known("guest", "tap"))
        tap(c)
        self.assertTrue(c.known("guest", "tap"))
        self.assertFalse(c.social.agreed("hire"))
        c.social.answer("hire", "host", "accept")
        self.assertTrue(c.social.agreed("hire"))
        c.souls.die("voice", cause="Low Note leaves with the tide.", remains="The board.")
        tap(c)
        self.assertEqual(len(c.known("guest", "tap")), 1)
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())
