"""XIV.1–4, 15–16. What law says, who can act and what the village has heard."""

import json
import unittest

from living_wuxia.carved_fish import carved_fish, leave_shoal, second_reading
from living_wuxia.chronicle import Chronicle
from living_wuxia.last_house import arrive, last_house
from living_wuxia.thaw_minutes import read_aloud, thaw_minutes
from living_wuxia.upland_stakes import day_one, morning, noon, succeed, upland_stakes


class CourtsTest(unittest.TestCase):
    def replay(self, c):
        text = c.dumps()
        copy = Chronicle.loads(text)
        self.assertEqual(copy.dumps(), text)
        return copy

    def refused(self, c, fn, *args, **kwargs):
        old = c.dumps()
        with self.assertRaises((ValueError, TypeError, KeyError)):
            fn(*args, **kwargs)
        self.assertEqual(old, c.dumps())

    def test_paper_is_genuine_and_late(self):
        c = upland_stakes()
        self.assertEqual(c.courts.status("move"), "suspended")
        self.assertEqual(c.letters.edition("move").author, "king")
        self.assertEqual(c.known("carpenter", "work")[0].received, 4320)
        self.assertFalse(c.known("carpenter", "court"))
        self.refused(c, c.courts.rely, "move", "officer", "Break ground", begin=True)
        morning(c)
        self.assertEqual(c.markets.balance("granary"), 20)
        self.assertEqual(c.districts.bill("season").outstanding, 0)
        self.refused(c, c.districts.commit, "beams", "granary", "carpenter", "timber", 12,
                     authority="A royal seal.")
        self.assertEqual(c.markets.balance("seller"), 12)
        self.assertEqual(c.markets.outstanding("beams"), 18)
        self.assertEqual(c.courts.warrant("move").reliance[0].status, "suspended")
        c = self.replay(c)
        noon(c)
        self.assertEqual(c.known("carpenter", "court")[0].received, 6000)
        self.assertFalse(c.known("seller", "court"))
        self.assertEqual(self.replay(c).markets.outstanding("beams"), 18)

    def test_successor_confirms_after_a_vacancy(self):
        c = upland_stakes()
        self.refused(c, c.courts.review, "move", "confirm", by="keeper", reason="I have the seal.")
        succeed(c)
        self.assertEqual(c.courts.status("move"), "suspended")
        c.courts.review("move", "confirm", by="sister", reason="The new flood line is higher.")
        self.assertEqual(c.courts.status("move"), "current")
        self.assertFalse(c.known("officer", "court"))
        self.refused(c, c.courts.rely, "move", "seller", "Stack beams")
        self.refused(c, c.courts.rely, "move", "carpenter", "Raise a post", begin=True)
        self.refused(c, c.courts.rely, "move", "officer", "Break ground", begin=1)
        c.tell("officer", "court", "The queen in person", "I confirm the move.")
        c.courts.rely("move", "officer", "Begin the raised floor.", begin=True)
        self.refused(c, c.courts.rely, "move", "officer", "Start again", begin=True)
        self.assertEqual(self.replay(c).courts.status("move"), "begun")

    def test_private_debt_survives_cancellation(self):
        c = upland_stakes()
        morning(c)
        succeed(c)
        c.courts.review("move", "cancel", by="sister", reason="Flood barriers instead.")
        self.refused(c, c.courts.review, "move", "confirm", by="sister", reason="Change of heart.")
        self.assertEqual(c.courts.status("move"), "cancelled")
        self.assertEqual(self.replay(c).markets.outstanding("beams"), 18)

    def test_ongoing_work_survives_death_even_before_recognition(self):
        c = day_one()
        c.atlas.locate("rider", "high", reason="An immortal gives Hui a lift.")
        c.letters.deliver("move", ("officer",))
        c.courts.rely("move", "officer", "The first footings are poured.", begin=True)
        c.people.set_state("king", "ended", reason="The king dies.")
        succeed(c)
        self.assertEqual(self.replay(c).courts.status("move"), "begun")

    def test_inactive_holder_or_lapsed_office_cannot_issue(self):
        c = day_one()
        self.refused(c, c.courts.issue, "valleys", "move")
        c.letters.write("tribute", "king", "gold", "Send gold.", source="The court")
        c.advance(1)
        self.refused(c, c.courts.issue, "valleys", "tribute")
        c.letters.write("copy", "king", "gold", "Send gold.", previous="tribute", source="Copy")
        self.refused(c, c.courts.issue, "valleys", "copy")
        c.people.set_state("king", "dormant", reason="A healing sleep.")
        self.assertEqual(c.courts.status("move"), "current")
        c.people.set_state("king", "ended", reason="Died in sleep.")
        self.assertEqual(self.replay(c).courts.status("move"), "suspended")

    def test_reinstatement_after_vacancy_needs_fresh_confirmation(self):
        c = day_one()
        p = c.courts
        self.refused(c, p.recognise, "valleys", "king", by="keeper", reason="Still here.")
        p.recognise("valleys", None, by="keeper", reason="Abdication.")
        p.recognise("valleys", "king", by="keeper", reason="Restoration.")
        self.assertEqual(p.status("move"), "suspended")
        p.review("move", "confirm", by="king", reason="Still needed.")
        self.assertEqual(len(self.replay(c).courts.reigns("valleys")), 3)

    def test_an_activist_is_not_a_chamber(self):
        c = carved_fish()
        self.assertEqual(c.courts.motion("cap").needed, 1)
        self.refused(c, c.courts.vote, "cap", "depths", "yes", by="pilot", reason="Applause")
        self.refused(c, c.courts.close, "cap", by="farmer", reason="End debate.")
        self.refused(c, c.courts.vote, "cap", "appoint", "yes", by="clerk", reason="I say so.")
        leave_shoal(c)
        self.refused(c, leave_shoal, c)
        self.assertEqual(c.courts.movement("shoal").participants, {"dock"})
        self.assertEqual(c.courts.motion("cap").assents, {"surface", "land"})
        c.courts.participate("shoal", "diver", "oppose", interest="Nets", action="March.")
        self.assertEqual(len(self.replay(c).courts.movement("shoal").history), 4)

    def test_three_seals_then_one_changes_its_mind(self):
        c = carved_fish()
        p = c.courts
        result = p.vote("cap", "depths", "yes", by="diver", reason="A promise to repair.")
        self.assertEqual(result.needed, 0)
        self.assertFalse(result.passed)
        p.vote("cap", "land", "abstain", by="farmer", reason="No money for it.")
        self.assertEqual(result.needed, 0)
        self.assertEqual(p.motion("cap").needed, 1)
        self.assertFalse(p.close("cap", by="clerk", reason="No decision.").passed)
        self.refused(c, p.vote, "cap", "land", "yes", by="farmer", reason="Wait!")
        self.refused(c, p.close, "cap", by="clerk", reason="Again")
        self.assertEqual(len(self.replay(c).courts.motion("cap").votes), 4)

    def test_new_terms_need_new_assent(self):
        c = carved_fish()
        self.assertEqual(second_reading(c).needed, 3)
        for seal, by in (("land", "farmer"), ("surface", "boat"), ("depths", "diver")):
            c.courts.vote("nets", seal, "yes", by=by, reason="Accept the anchorage rule.")
        self.assertTrue(c.courts.close("nets", by="clerk", reason="Three seals returned.").passed)
        self.assertFalse(c.courts.motion("cap").passed)
        self.assertTrue(self.replay(c).courts.motion("nets").passed)

    def test_do_not_count_one_delegate_twice(self):
        c = carved_fish()
        c.institutions.grant("republic", "boat", "second proxy", by="clerk",
                             powers=("depths",), reason="A second credential.")
        self.refused(c, c.courts.vote, "cap", "depths", "yes", by="boat", reason="Two houses.")
        c.institutions.leave("republic", "diver", "speaker", by="diver", reason="Resigned")
        self.refused(c, c.courts.vote, "cap", "depths", "yes", by="diver", reason="I remember.")

    def test_other_constitutions_and_amendments(self):
        c = carved_fish()
        p = c.courts
        for threshold in (True, 0, 4):
            self.refused(c, p.procedure, "republic", "harbour", ("a", "b", "c"),
                         threshold=threshold, by="clerk", reason="Invalid.")
        self.refused(c, p.procedure, "republic", "harbour", ("land", "land"),
                     by="clerk", reason="One delegate comes twice.")
        p.procedure("republic", "harbour", ("land", "surface", "depths"), threshold=2,
                    by="clerk", reason="A later constitution permits a majority.")
        self.assertEqual(p.motion("cap").needed, 1)
        self.assertEqual(second_reading(c).needed, 2)
        self.assertEqual(len(self.replay(c).courts.procedures("republic", "harbour")), 2)

    def test_waking_window_is_local(self):
        c = thaw_minutes()
        c.change_rate("snow", 3, reason="The dream accelerates.")
        read_aloud(c, "water")
        self.refused(c, read_aloud, c, "lesson")
        self.refused(c, read_aloud, c, "water")
        read_aloud(c, "release")
        self.assertEqual(c.now, 3)
        self.assertFalse(c.institutions.has("sleep", "queen", "teach"))
        self.assertFalse(c.known("queen", "lesson"))
        self.assertEqual(len(self.replay(c).known("queen")), 2)

    def test_command_and_hospitality_end_separately(self):
        c = last_house()
        self.assertTrue(c.institutions.has("camp", "rider", "road"))
        self.refused(c, c.courts.vote, "cups", "north", "yes", by="rider", reason="Fame.")
        c.social.answer("tent", "envoy", "accept")
        self.assertEqual(arrive(c).until, 20)
        self.refused(c, arrive, c)
        self.assertTrue(c.social.agreed("tent"))
        self.assertFalse(self.replay(c).institutions.has("camp", "rider", "road"))

    def test_replay_rechecks_authority_and_version(self):
        raw = json.loads(carved_fish().dumps())
        self.assertEqual(raw["format"], "lw-14")
        raw["format"] = "lw-13"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(raw))
        raw["format"] = "lw-14"
        ballot = next(e for e in raw["events"] if e[:2] == ["court", "vote"])
        ballot[-2] = "pilot"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(raw))
