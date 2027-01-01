"""One tablet, a keeper's fallible recollection and a second branch of the house."""

from dataclasses import replace
import json
import unittest

from living_wuxia import (Body, Chronicle, Community, Gift, Legacy, Person, Place, Practice,
                          Routine, Ware)
from living_wuxia.background import Ambition
from living_wuxia.background_heritage import GrantPart, LosePart, PreservePart, ReadCopy
from living_wuxia.background_inheritance import Interpret, Study
from living_wuxia.personality import Goal, Temperament


class HouseTeachings(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("gorge", rate=2)
        c.atlas.add_place("court", Place("gorge", "Marble courtyard"))
        c.atlas.add_place("ford", Place("gorge", "Black ford"))
        for house in ("lu", "east"):
            c.people.add_community(house, Community(house), reason="The brothers divide the estate.")
        self.form = Body("Human", senses=("sight",), traits=("steady arm",))
        for who in ("lin", "fen", "jun", "pc"):
            c.people.add_person(who, Person(who), self.form, place="court")
        self.scroll = Legacy("Rain script", "Old Lu", "Call rain", "Save the fields", "Seed keeper",
                             "Put a bowl on the ford", "Fades in frost", ("turn", "wind"))
        c.legacies.preserve("rain", self.scroll, place="court")
        c.households.divide("lu", {"legacy/rain": "lin", "seed": "fen"}, evidence="The seal")
        c.households.divide("east", {"legacy/jade": "jun", "bowl": "fen"}, evidence="A third seal")
        c.households.recognise("lu", "fen", "lin", "foster child", evidence="At the old ford")
        self.admit = GrantPart("lu", "rain", "turn", "fen", right="seed")
        self.study = Study("rain", "turn", "sight", "A stroke points east", 3)
        self.meaning = "Pour toward the sea"
        self.ponder = Interpret("rain", "turn", self.study.observation, self.meaning, 2)
        self.copy = PreservePart("lu", "rain", "turn", "jade", 4, branch="east")
        self.enter = GrantPart("east", "jade", "turn", "fen", right="bowl")
        self.loss = LosePart("lu", "rain", "turn", "The glaze peels.")

    def plan(self, key, at, action, who="lin", **kwargs):
        return self.c.background.plan(key, Ambition(who, "court", key, (action,)),
                                      first=at, reason="Follow the will.", **kwargs)

    def begin(self):
        self.c.intervals.begin("wait", "pc", 25, activity="Mend the gate.",
                               limits="Stay outside.", interrupt_for="A name is called.")

    def replay(self):
        raw = self.c.dumps()
        self.c = Chronicle.loads(raw)
        self.assertEqual(self.c.dumps(), raw)
        return self.c

    def remember(self, meaning=None):
        c = self.c
        c.legacies.access("rain", "lin", "turn", granted=True, reason="Last winter")
        c.legacies.study("rain", "lin", "turn", sense="sight",
                         observation=self.study.observation, meaning=meaning)

    def chain(self, action=None):
        self.plan("write", 4, action or self.copy)
        self.plan("permit", 5, self.enter, "jun")
        self.plan("read", 8, ReadCopy("jade", 3), "fen")
        self.begin()

    def test_grant_then_study_then_personal_reading_are_three_events(self):
        c = self.c
        self.plan("admit", 2, self.admit)
        self.plan("see", 5, self.study, "fen")
        self.plan("ponder", 7, self.ponder, "fen")
        self.begin()
        c.background.run(limit=1)
        self.assertTrue(c.legacies.admitted("rain", "fen", "turn"))
        self.assertFalse(c.legacies.admitted("rain", "fen", "wind"))
        self.assertFalse(c.known("fen"))
        c = self.replay()
        c.background.run(limit=1)
        self.assertEqual(c.known("fen")[0].statement, self.study.observation)
        self.assertFalse(c.legacies.understood("rain", "fen"))
        c.background.run()
        self.assertEqual(c.legacies.understood("rain", "fen"), {"turn"})
        self.assertFalse(self.replay().known("pc"))

    def test_credentials_are_cumulative_and_the_foster_roll_can_change(self):
        c = self.c
        choose = GrantPart("lu", "rain", "turn", "fen", relative="lin", relation="foster child",
                           right="seed", skill="survey", token="agate", expression="count clouds")
        self.plan("grant", 2, choose)
        open_now = lambda: c.background.preview("grant").action
        c.people.set_practice("fen", "survey", Practice(True, required_traits=("steady arm",)),
                              reason="Surveyor")
        c.markets.register("agate", Ware("Agate", "Dry", "court", "fen", "fen"), "The token")
        self.assertIsNone(open_now())
        gift = Gift("Sky eye", "Bloodline", "Mother", "Eye", "Read", "Measure", "Local", "Focus",
                    expressions=("count clouds",), dormant="Seal")
        c.gifts.grant("eye", "fen", gift, reason="A sealed inheritance")
        self.assertIsNone(open_now())
        c.gifts.change("eye", replace(gift, dormant=""), reason="Seal broken")
        self.assertEqual(open_now(), choose)
        c.people.change_form("fen", replace(self.form, traits=()), reason="After the fever")
        self.assertIsNone(open_now())
        c.people.change_form("fen", self.form, reason="Recovered")
        c.households.recognise("lu", "fen", "lin", "foster child", evidence="Clerk's objection",
                               accepted=False)
        self.assertIsNone(open_now())
        c.households.recognise("lu", "fen", "lin", "foster child", evidence="The older roll")
        self.begin()
        c.background.run()
        ruling, = self.replay().legacies.decisions("rain", "fen", "turn")
        self.assertEqual((ruling.by, ruling.token), ("lin", "agate"))

    def test_visitor_or_custodian_can_lose_their_right_before_the_hearing(self):
        self.plan("grant", 1, self.admit)
        c = self.c
        for grant in ({"seed": "jun"}, {"seed": "fen", "legacy/rain": None},
                      {"legacy/rain": "jun"}):
            c.households.divide("lu", grant, evidence="Appeal")
            self.assertIsNone(c.background.preview("grant").action)
        self.begin()
        c.background.run()
        self.assertFalse(self.replay().legacies.decisions("rain", "fen", "turn"))

    def test_revocation_preserves_memory_and_stops_a_later_sitting(self):
        c = self.c
        self.plan("grant", 2, self.admit)
        self.plan("first", 5, self.study, "fen")
        self.plan("withdraw", 6, GrantPart("lu", "rain", "turn", "fen", granted=False))
        self.plan("second", 9, replace(self.study, observation="A narrow end"), "fen")
        self.plan("ponder", 11, self.ponder, "fen")
        self.begin()
        c.background.run()
        self.assertEqual([r.granted for r in c.legacies.decisions("rain", "fen", "turn")],
                         [True, False])
        self.assertEqual(len(c.legacies.glimpses("rain", "fen")), 1)
        self.assertEqual(self.replay().legacies.understood("rain", "fen"), {"turn"})

    def test_original_lost_copy_transmits_only_the_copyists_reading(self):
        c = self.c
        self.remember(self.meaning)
        c.legacies.lose("rain", "turn", reason="Frost took the glaze.")
        self.chain()
        c.background.run(limit=1)
        c = self.replay()
        copy = c.legacies.excerpt("jade")
        self.assertEqual((copy.source, copy.glimpse, copy.text, copy.author, copy.house, copy.branch),
                         ("rain", 0, self.meaning, "lin", "lu", "east"))
        self.assertEqual(c.legacies.get("jade").legacy.parts, ("turn",))
        c.legacies.reflect("rain", "lin", 0, reason="Doubt", meaning=None)
        c.background.run()
        c = self.replay()
        self.assertEqual(c.legacies.remaining("jade"), 0)
        self.assertFalse(c.legacies.understood("jade", "fen"))
        self.assertFalse(c.legacies.understood("rain", "lin"))
        self.assertEqual([a.statement for a in c.known("fen")], [self.meaning])
        self.assertFalse(c.known("jun"))
        self.assertFalse(c.legacies.admitted("rain", "fen", "turn"))

    def test_a_second_generation_needs_its_own_interpretation_and_custody(self):
        self.remember(self.meaning)
        self.chain()
        self.c.background.run(limit=3)
        c = self.replay()
        c.households.divide("east", {"legacy/jade": "fen"}, evidence="The key passes.")
        self.plan("copy", 12, PreservePart("east", "jade", "turn", "paper", 3), "fen",
                  period=6, through=18)
        self.plan("read-again", 14, Interpret(
            "jade", "turn", self.meaning, "Call the tide", 2), "fen")
        c.background.run()
        self.assertEqual([r.successes for r in c.background.history("copy")], [0, 1])
        rows = self.replay().legacies.transmission("paper")
        self.assertEqual([e.author for e in rows], ["lin", "fen"])
        self.assertEqual([e.text for e in rows], [self.meaning, "Call the tide"])

    def test_a_glimpse_alone_cannot_fund_a_copy_and_later_promises_fail_cleanly(self):
        self.remember()
        self.chain()
        c = self.c
        self.assertEqual(c.background.run().reason, "endpoint")
        for plan in ("write", "permit", "read"):
            self.assertIsNone(c.background.history(plan)[0].choice.action)
        self.assertFalse(c.calendar.busy("lin", "gorge", 0, 4))
        with self.assertRaises(KeyError):
            self.replay().legacies.get("jade")

    def test_retracted_and_ambiguous_readings_do_not_leak_through_a_copy(self):
        self.remember(self.meaning)
        c = self.c
        c.legacies.study("rain", "lin", "turn", sense="sight",
                         observation="A short stroke", meaning="Pour west")
        c.legacies.reflect("rain", "lin", 1, reason="The glow fades", meaning=None)
        self.plan("latest", 4, self.copy)
        self.plan("specific", 5, replace(self.copy, glimpse=0))
        self.begin()
        c.background.run()
        self.assertTrue(c.background.history("latest")[0].stalled)
        self.assertEqual(self.replay().legacies.excerpt("jade").text, self.meaning)

    def test_time_since_transfer_and_the_whole_unoccupied_window_matter(self):
        self.remember(self.meaning)
        c = self.c
        c.households.divide("lu", {"legacy/rain": "jun"}, evidence="Guard duty")
        self.plan("write", 6, self.copy, period=3, through=12)
        c.calendar.add("market", Routine("gorge", "Market", 7, 1, place="court",
                                         participants=("lin",)))
        self.begin()
        c.intervals.step(until=4)
        c.households.divide("lu", {"legacy/rain": "lin"}, evidence="Lin returns.")
        c.background.run()
        self.assertEqual([r.successes for r in c.background.history("write")], [0, 0, 1])
        self.assertEqual(self.replay().legacies.remaining("jade"), 1)

    def test_destruction_and_unlimited_original_reading_require_priority(self):
        c = self.c
        c.legacies.access("rain", "fen", "turn", granted=True, by="lin", reason="Old access")
        self.plan("destroy", 3, self.loss)
        self.plan("read", 3, self.study, "fen")
        self.begin()
        self.assertEqual(c.background.run().disputed, ("legacy-part/4/rain/turn",))
        c.background.act("destroy", reason="The glaze went before the examination.")
        c.background.run()
        self.assertFalse(c.legacies.glimpses("rain", "fen"))
        self.assertEqual(self.replay().legacies.loss("rain", "turn")[1], self.loss.cause)
        self.assertIsNone(c.legacies.loss("rain", "wind"))

    def test_two_branches_cannot_spend_the_last_exposure_twice(self):
        self.remember(self.meaning)
        c = self.c
        self.plan("write", 4, self.copy)
        self.plan("a", 5, self.enter, "jun")
        c.households.divide("east", {"drum": "lin"}, evidence="Music keeper")
        self.plan("b", 6, replace(self.enter, right="drum", guest="lin"), "jun")
        for name in ("fen", "lin"):
            self.plan(name, 10, ReadCopy("jade", 4), name)
        self.begin()
        self.assertIn("legacy/jade", c.background.run().disputed)
        c.background.act("fen", reason="Fen arrived first.")
        c.background.run()
        self.assertEqual(len(c.legacies.glimpses("jade", "fen")), 1)
        self.assertEqual(self.replay().legacies.glimpses("jade", "lin"), ())

    def test_personal_priorities_and_no_automatic_protected_hearing(self):
        c = self.c
        c.personality.set("lin", Temperament(("care",)), reason="Leave the household a clue.")
        c.personality.pursue("gate", "lin", "court", (
            Goal("Find a pupil", "care", (replace(self.admit, guest="pc", right="key"),
                                          self.admit)),), first=4, reason="Gather the readers.")
        c.households.divide("lu", {"key": "pc"}, evidence="Leave a key.")
        self.begin()
        c.background.run()
        self.assertFalse(c.legacies.decisions("rain", "pc", "turn"))
        self.assertTrue(self.replay().legacies.admitted("rain", "fen", "turn"))

    def test_copy_is_entrusted_only_to_its_receiving_branch(self):
        self.remember(self.meaning)
        c = self.c
        self.plan("write", 4, self.copy)
        c.households.divide("lu", {"legacy/jade": "lin"}, evidence="Presume old authority.")
        self.plan("outsider", 5, replace(self.admit, legacy="jade"))
        self.plan("branch", 6, self.enter, "jun")
        self.begin()
        c.background.run()
        self.assertTrue(c.background.history("outsider")[0].stalled)
        self.assertEqual(self.replay().legacies.decisions("jade", "fen", "turn")[0].by, "jun")

    def test_neither_a_living_teacher_nor_a_borrowed_ware_is_lost_by_a_custodian(self):
        c = self.c
        c.legacies.preserve("teacher", self.scroll, place="court", instructor="lin")
        c.markets.register("jade", Ware("Token", "Dull", "court", "pc", "pc"), "The last jade")
        c.legacies.preserve("gift", self.scroll, place="court", ware="jade")
        c.households.divide("lu", {"legacy/teacher": "lin", "legacy/gift": "lin"},
                            evidence="A disputed claim.")
        self.plan("burn", 3, replace(self.loss, legacy="teacher"))
        self.plan("chip", 4, replace(self.loss, legacy="gift"))
        self.begin()
        c.background.run()
        for name in ("teacher", "gift"):
            self.assertIsNone(self.replay().legacies.loss(name, "turn"))

    def test_invalid_actions_are_side_effect_free(self):
        c = self.c
        raw = c.dumps()
        for operation in (
            lambda: replace(self.admit, granted=False), lambda: replace(self.admit, right=""),
            lambda: replace(self.admit, relative="lin"), lambda: replace(self.copy, uses=0),
            lambda: replace(self.copy, copy="rain"), lambda: replace(self.copy, glimpse=True),
            lambda: self.plan("wrong", 2, replace(self.admit, part="missing")),
            lambda: self.plan("wrong", 2, ReadCopy("unknown", 1)),
            lambda: self.plan("wrong", 2, ReadCopy("rain", 1)),
            lambda: self.plan("wrong", 2, replace(self.admit, guest="lin")),
            lambda: self.admit.apply(c, "lin", "ford", "none", "Missing"),
        ):
            with self.assertRaises((TypeError, ValueError, KeyError)):
                operation()
            self.assertEqual(c.dumps(), raw)

    def test_forged_transcription_fails_replay(self):
        self.remember(self.meaning)
        self.chain()
        self.c.background.run()
        data = json.loads(self.c.dumps())
        act = next(e for e in data["events"] if e[1:3] == ["act", "write"])
        stored = next(e for e in act[-1] if e[:2] == ["legacy", "preserve"])
        stored[3]["competence"] = "A different reading"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))

    def test_a_denied_reader_cannot_stall_the_final_reading(self):
        self.remember(self.meaning)
        self.chain()
        self.plan("uninvited", 8, ReadCopy("jade", 3), "lin")
        c = self.c
        self.assertEqual(c.background.run().reason, "endpoint")
        self.assertFalse(c.legacies.glimpses("jade", "lin"))
        self.assertEqual(len(self.replay().legacies.glimpses("jade", "fen")), 1)

    def test_direct_grant_for_a_newly_arrived_reader_in_a_younger_world(self):
        c = self.c
        self.remember(self.meaning)
        c.advance(5)
        c.add_world("cave")
        c.atlas.add_place("stone", Place("cave", "Jade tablet"))
        for who in ("lin", "fen"):
            c.atlas.locate(who, "stone", reason="Enter the cave")
        c.background.plan("write", Ambition("lin", "stone", "Write", (self.copy,)),
                          first=4, reason="The new branch")
        c.background.plan("read", Ambition("fen", "stone", "Read", (ReadCopy("jade", 2),)),
                          first=6, reason="Follow the invitation")
        self.begin()
        c.background.run(limit=1)
        c.legacies.access("jade", "fen", "turn", granted=True, reason="The clerk agrees.")
        c.background.run()
        self.assertEqual(self.replay().legacies.glimpses("jade", "fen")[0].place, "stone")
