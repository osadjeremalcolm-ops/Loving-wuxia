"""Self-directed lives, choices, commitment to a particular lesson and one real body."""

from dataclasses import replace
import json
import unittest

from living_wuxia import (Beast, Behaviour, Body, ChangePath, Chronicle, Crop, Person, Place,
                          Reserve, Routine, Species)
from living_wuxia.background import Ambition
from living_wuxia.background_beasts import (AnswerCue, BeginChange, LearnCue, MatureBeast,
                                            ResolveChange, RingBell, SignalPartner)
from living_wuxia.personality import Goal, Temperament
from living_wuxia.reed_bell import reed_bell
from living_wuxia.summer_attendance import summer_attendance


def identify(c, owner):
    c.beasts.describe("river", Species("Water folk", "Reeds", "Echoes", "Swim", "Dusk",
                                     "Spring", "Play", "Cool current"))
    c.beasts.identify(owner, Beast("river", "young", "counts", "wary", "the gate",
                                  "find a dry bed", "smoke", bloodline="salt"))


class BeastLives(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("water", 2, reading=100)
        for place in ("bed", "gate"):
            c.atlas.add_place(place, Place("water", place))
        for who in ("pc", "yan"):
            c.people.add_person(who, Person(who), Body("Human", senses=("sight",)), place="bed")
        self.form = Body("Horn", senses=("hearing",), traits=("fin",), conditions=("scar",))
        c.people.add_person("lu", Person("Lu"), self.form, place="bed")
        identify(c, "lu")
        c.reserves.set("lu", "qi", Reserve(5, 5, 3), reason="Fed")
        c.harvest.reap("bud", Crop("Reed bud", "piece", "bed", "lu", 1, 4,
                                   "Lu", "Lu", "Lu", "Local", "A mouthful"))
        self.skill = Behaviour("guide", "Two knocks", "hearing", "Echo practice",
                               "Short distances", conditions=("clear",), traits=("fin",))
        self.learn = LearnCue("call", self.skill, 3, "Turned twice")
        self.answer = AnswerCue("call", "knocks", "Led them to land", context=("clear",),
                                pool="qi", cost=2)
        self.path = ChangePath("glide", "rapids", "wind", "bright fin", "cold", traits=("fin",))
        self.ask = BeginChange("shed", self.path, 4)
        self.resolve = ResolveChange("shed", "stable", "Longer fin", "Hunger", "Weak on land",
                                     "Old rhythm", pool="qi", amount=2, lot="bud", quantity=1,
                                     after=replace(self.form, traits=("fin", "glide")))

    def plan(self, key, at, action, **options):
        self.c.background.plan(key, Ambition("lu", "bed", key, (action,)), first=100 + at,
                               reason="Autumn water", **options)

    def begin(self):
        self.c.intervals.begin("work", "pc", 130, activity="Mend the weir",
                               limits="Stay here", interrupt_for="A visitor")

    def replay(self):
        raw = self.c.dumps()
        self.c = Chronicle.loads(raw)
        self.assertEqual(raw, self.c.dumps())
        return self.c

    def teach(self, reliable=True):
        self.c.beasts.learn("call", "lu", self.skill, evidence="A lesson", reliable=reliable)
        self.c.tell("lu", "knocks", "Sound", "Two knocks")

    def test_repeated_plan_learns_once_and_answers_each_actual_receipt_once(self):
        self.plan("learn", 3, self.learn, period=2, through=105)
        self.plan("answer", 6, self.answer, period=1, through=109)
        self.begin()
        c = self.c
        c.background.run(limit=2)
        self.assertTrue(c.calendar.busy("lu", "water", 100, 103))
        c.tell("lu", "knocks", "Echo", "Two knocks")
        c.background.run(limit=2)
        c = self.replay()
        self.assertEqual(len(c.beasts.responses("call")), 1)
        c.tell("lu", "knocks", "Echo", "Two knocks")
        c.background.run()
        self.assertEqual(c.reserves.get("lu", "qi").amount, 1)
        self.assertEqual(len(self.replay().beasts.responses("call")), 2)

    def test_current_conditions_and_reserve_limits_precede_the_response(self):
        self.teach()
        self.plan("blind", 1, replace(self.answer, context=()))
        self.plan("excess", 2, replace(self.answer, cost=4))
        self.plan("normal", 3, self.answer)
        self.begin()
        self.c.background.run(limit=2)
        self.assertEqual(self.c.reserves.get("lu", "qi").amount, 5)
        self.c.tell("lu", "knocks", "Sound", "One knock")
        self.c.background.run()
        self.assertFalse(self.replay().beasts.responses("call"))

    def test_simultaneous_receipts_keep_delivery_order_and_separate_topics(self):
        c = self.c
        c.tell("lu", "old", "Sound", "Two knocks")
        self.teach()
        c.tell("lu", "gate", "Sound", "Two knocks")
        for at, subject in enumerate(("old", "knocks", "gate"), 1):
            self.plan(subject, at, replace(self.answer, subject=subject))
        self.begin()
        self.replay().background.run()
        c = self.replay()
        self.assertIsNone(c.background.history("old")[0].choice.action)
        self.assertEqual(len(c.beasts.responses("call")), 2)
        self.assertEqual(c.reserves.get("lu", "qi").amount, 1)

    def test_unreliable_lesson_and_declining_a_cue_grant_no_performance_credit(self):
        self.teach(reliable=False)
        self.plan("try", 1, self.answer)
        self.plan("decline", 2, AnswerCue("call", "knocks", "Stays ashore", attempted=False))
        self.plan("change", 3, replace(self.ask, lessons=("call",)))
        self.begin()
        self.c.background.run()
        c = self.replay()
        response, = c.beasts.responses("call")
        self.assertFalse(response.attempted)
        self.assertEqual(c.reserves.get("lu", "qi").amount, 5)
        self.assertFalse(c.background.history("decline")[0].successes)
        self.assertFalse(c.beasts.changes("lu"))

    def test_a_meeting_requires_exact_shared_terms_and_a_full_free_window(self):
        c = self.c
        learn = replace(self.learn, tutor="yan", agreement="lesson")
        c.social.propose("lesson", "yan", ("yan", "lu"), learn.terms)
        c.social.answer("lesson", "yan", "accept")
        self.plan("teach", 3, learn, period=2, through=107)
        self.begin()
        c.background.run(limit=1)
        c.social.answer("lesson", "lu", "accept")
        c.background.run(limit=1)
        self.assertIsNone(c.background.history("teach")[-1].choice.action)
        c.background.run()
        self.assertTrue(c.calendar.busy("yan", "water", 104, 107))
        self.assertEqual(self.replay().beasts.lesson("call").teacher, "yan")

    def test_teacher_withdrawal_and_conflicting_duties_prevent_a_lesson(self):
        c = self.c
        learn = replace(self.learn, tutor="yan", agreement="lesson")
        c.social.propose("lesson", "yan", ("yan", "lu"), learn.terms)
        for name in ("lu", "yan"):
            c.social.answer("lesson", name, "accept")
        c.calendar.add("duty", Routine("water", "Care", 101, 1, participants=("yan",)))
        self.plan("teach", 3, learn, period=4, through=107)
        self.begin()
        c.background.run(limit=1)
        c.social.answer("lesson", "yan", "withdraw")
        c.background.run()
        self.assertTrue(all(d.choice.action is None for d in c.background.history("teach")))
        self.replay()

    def test_tutor_consent_does_not_extend_to_changed_conditions(self):
        c = self.c
        learn = replace(self.learn, tutor="yan", agreement="lesson")
        c.social.propose("lesson", "yan", ("yan", "lu"), learn.terms)
        for name in ("lu", "yan"):
            c.social.answer("lesson", name, "accept")
        self.plan("teach", 3, replace(learn, behaviour=replace(self.skill, conditions=("flood",))))
        self.begin()
        c.background.run()
        self.assertFalse(self.replay().calendar.busy("yan", "water", 100, 103))
        self.assertIsNone(self.c.background.history("teach")[0].choice.action)

    def test_no_retroactive_lessons_after_travel_or_undirected_time(self):
        self.plan("learn", 3, self.learn)
        self.plan("delayed", 5, self.learn)
        self.begin()
        c = self.c
        c.people.set_state("lu", "dormant", reason="Sleep")
        c.background.run(limit=1)
        c.people.set_state("lu", "active", reason="Wake")
        c.background.run()
        self.assertFalse(c.background.history("delayed")[0].choice.action)
        self.replay()

    def test_only_lived_stage_changes_despite_a_revised_aim(self):
        action = MatureBeast("young", "adult", 6, "Has shed the last white quill")
        self.plan("age", 3, action, period=3, through=109)
        self.begin()
        c = self.c
        c.background.run(limit=1)
        c.beasts.revise("lu", replace(c.beasts.get("lu"), aim="Swim inland"), reason="Flood")
        c.background.run()
        c = self.replay()
        self.assertEqual(len(c.beasts.history("lu")), 3)
        self.assertEqual(c.beasts.history("lu")[-1].lived, 6)
        self.assertEqual(c.beasts.get("lu").aim, "Swim inland")
        self.assertEqual(c.people.body("lu"), self.form)

    def test_stable_change_charges_the_same_body_once_and_keeps_old_identity(self):
        self.plan("learn", 3, self.learn)
        self.plan("open", 4, replace(self.ask, lessons=("call",)))
        self.plan("settle", 6, self.resolve, period=2, through=110)
        self.begin()
        c = self.c
        c.background.run(limit=3)
        self.assertIsNone(c.beasts.evolution("shed").resolved)
        self.replay().background.run()
        c = self.replay()
        self.assertEqual(c.beasts.evolution("shed").resolved, 4)
        self.assertEqual(c.reserves.get("lu", "qi").amount, 3)
        self.assertEqual(c.harvest.available("bud"), 3)
        self.assertEqual(c.people.body("lu"), self.resolve.after)
        self.assertEqual(c.beasts.get("lu").maturity, "young")
        self.assertEqual(c.beasts.get("lu").bloodline, "salt")

    def test_abandonment_can_precede_elapsed_threshold_and_cannot_be_reopened(self):
        self.plan("open", 1, self.ask, period=4, through=105)
        self.plan("stop", 2, ResolveChange("shed", "declined", "Stayed", "None", "Water", "Fin"))
        self.plan("settle", 8, self.resolve)
        self.begin()
        self.c.background.run()
        c = self.replay()
        self.assertEqual(c.beasts.evolution("shed").outcome, "declined")
        self.assertEqual(c.harvest.available("bud"), 4)
        self.assertEqual(c.reserves.get("lu", "qi").amount, 5)

    def test_unreachable_materials_excessive_cost_and_erased_injury_are_atomic(self):
        self.plan("open", 1, self.ask)
        self.plan("insufficient", 5, replace(self.resolve, amount=4))
        self.plan("scar", 6, replace(self.resolve, after=Body("New")))
        self.plan("wrong", 7, replace(self.resolve, lot="stolen"))
        self.plan("absent", 8, replace(self.resolve, lot="future"))
        self.begin()
        c = self.c
        c.harvest.allocate("bud", "stolen", 1, holder="yan", reason="Gift")
        c.background.run()
        c = self.replay()
        self.assertIsNone(c.beasts.evolution("shed").resolved)
        self.assertEqual(c.harvest.available("stolen"), 1)
        self.assertEqual(c.harvest.available("bud"), 3)
        self.assertEqual(c.reserves.get("lu", "qi").amount, 5)
        self.assertEqual(c.people.body("lu"), self.form)

    def test_failed_change_consumes_real_inputs_and_leaves_personal_memory_once(self):
        c = self.c
        self.plan("open", 1, self.ask)
        c.personality.set("lu", Temperament(("venture",)), reason="Glide upstream")
        action = replace(self.resolve, outcome="failed", after=None)
        c.personality.pursue("glide", "lu", "bed", (
            Goal("Glide", "venture", (action,)),), first=105, period=2, through=109,
            reason="Find the sky")
        self.begin()
        c.background.run()
        c = self.replay()
        self.assertEqual(c.harvest.available("bud"), 3)
        self.assertEqual(c.reserves.get("lu", "qi").amount, 3)
        self.assertEqual(c.people.body("lu"), self.form)
        self.assertEqual(c.personality.memory("lu", "Glide", "setback"), ("activity/glide/1",))

    def test_willingness_is_private_and_a_signal_is_neither_a_bond_nor_a_joint_act(self):
        signal = SignalPartner("yan", "carry", False, "Folds the fin", "An old scar", "Dive", "sight")
        self.plan("sign", 1, signal)
        self.plan("private", 2, replace(signal, guest="pc"))
        self.begin()
        self.c.background.run()
        c = self.replay()
        self.assertEqual(c.known("yan", "encounter")[0].statement, "Folds the fin")
        self.assertFalse(c.known("pc"))
        self.assertFalse(c.companions.response("activity/sign/1").result)
        self.assertFalse(c.companions.response("activity/sign/1").allows)

    def test_bell_obeys_interference_withdrawal_and_only_one_receipt(self):
        c = self.c = reed_bell()
        identify(c, "otter")
        c.people.add_person("pc", Person("Reader"), Body("Human"), place="west")
        c.tell("otter", "boat", "Sight", "Broken rudder")
        c.background.plan("note", Ambition("otter", "east", "Ring",
                          (RingBell("reed", "boat", "Broken rudder"),)), first=1,
                          period=1, through=4, reason="Emergency")
        c.companions.interfere("reed", True, reason="Rain")
        c.intervals.begin("work", "pc", 5, activity="Read", limits="Stay", interrupt_for="Visitor")
        c.background.run(limit=1)
        self.assertFalse(c.known("courier", "bell"))
        c.companions.interfere("reed", False, reason="Calm")
        self.replay().background.run(limit=2)
        c = self.c
        c.tell("otter", "boat", "Sight", "Broken rudder")
        c.social.answer("note", "otter", "withdraw")
        c.background.run()
        bells = self.replay().known("courier", "bell")
        self.assertEqual(len(bells), 1)
        self.assertNotIn("rudder", bells[0].statement)

    def test_guardian_must_wait_for_the_actual_roll_and_cannot_help_an_omitted_ward(self):
        c = self.c = summer_attendance()
        identify(c, "guardian")
        c.people.add_person("pc", Person("Reader"), Body("Human"), place="field")
        skill = Behaviour("shelter", "Smoke", "vibration", "Old vow", "Only the hall")
        c.beasts.learn("cover", "guardian", skill, evidence="Trial", reliable=True)
        c.tell("guardian", "fire", "Stone", "Smoke")
        for number, ward in enumerate(("aunt", "child", "aunt"), 2):
            c.background.plan(str(number), Ambition("guardian", "hall", "Shelter",
                              (AnswerCue("cover", "fire", "Raised the dome", bond="dome", ward=ward),)),
                              first=number, reason="Smoke")
        c.intervals.begin("work", "pc", 5, activity="Read", limits="Stay", interrupt_for="Visitor")
        c.background.run()
        self.assertEqual([r.when for r in self.replay().beasts.responses("cover")], [4])

    def test_conflicting_claims_and_invalid_terms_never_sneak_past_an_actor(self):
        c = self.c
        with self.assertRaises(ValueError):
            self.plan("pretend", 5, replace(self.learn, tutor="lu", agreement="self"))
        for base, fields in ((self.learn, dict(minutes=True)), (self.answer, dict(attempted=False)),
                             (self.ask, dict(interval=-1)), (self.resolve, dict(outcome="declined")),
                             (self.resolve, dict(amount=0))):
            with self.assertRaises((TypeError, ValueError)):
                replace(base, **fields)
        self.plan("open", 1, self.ask)
        self.plan("rival", 1, self.ask)
        self.begin()
        self.assertIn("evolution/shed", c.background.run().disputed)
        c.background.act("open", reason="First choice")
        c.background.run()
        self.assertEqual(len(self.replay().beasts.changes("lu")), 1)

    def test_receipts_reject_changed_lots_and_versions(self):
        self.plan("open", 1, self.ask)
        self.plan("settle", 5, self.resolve)
        self.begin()
        self.c.background.run()
        for change in ("version", "amount"):
            data = json.loads(self.c.dumps())
            if change == "version":
                data["format"] = "lw-34"
            else:
                event = next(e for e in data["events"] if e[1:3] == ["act", "settle"])
                event[-1][0][-2]["qi"] = "3"
            with self.subTest(change=change), self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(data))
