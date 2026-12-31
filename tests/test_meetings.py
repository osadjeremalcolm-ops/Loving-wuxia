"""The last blanket, including changes of field and deciding meetings."""

from dataclasses import FrozenInstanceError
from itertools import combinations, product
import json
import unittest

from living_wuxia.chronicle import Chronicle
from living_wuxia.geography import Place
from living_wuxia.identity import Body, Person


ROSTER = ("Dal", "Jisu", "Yun", "Wen", "Hui", "Bao", "An")
DAY = (("Dal", "Jisu"), ("Jisu", "Yun"), ("Yun", "Dal"))


def contest(n=3):
    c = Chronicle()
    c.add_world("sky")
    c.atlas.add_place("inn", Place("sky", "Last Blanket"))
    c.meetings.create("winter", "Winter rooms")
    for i, who in enumerate(ROSTER):
        c.people.add_person(who, Person(who), Body("Human"), place="inn")
        if i < n:
            c.meetings.enter("winter", who)
    return c


def all_tied(n):
    c = contest(n)
    for pair in c.meetings.lock("winter").pending:
        c.meetings.record("winter", *pair, "draw", reason="Third sandglass")
    return c


class MeetingTests(unittest.TestCase):
    def test_three_possible_afternoons_and_the_unspent_clock(self):
        for winner, expected in ((None, "Yun"), ("Yun", "Yun"), ("Dal", "Dal")):
            with self.subTest(winner=winner):
                c = contest()
                m = c.meetings
                draw = m.lock("winter", DAY)
                self.assertTrue(draw.locked)
                self.assertEqual(draw.next_pair, DAY[0])
                m.record("winter", "Jisu", "Dal", "draw", reason="Time")
                c.advance(120)
                lunch = m.record("winter", *DAY[1], "win", winner="Yun", reason="Clean pin")
                self.assertEqual(lunch.standings, {"Dal": 1, "Jisu": 1, "Yun": 2})
                self.assertEqual(lunch.next_pair, DAY[2])
                self.assertEqual(lunch.winners, ())
                c.advance(200)
                final = m.record("winter", *DAY[2], "draw" if winner is None else "win",
                                 winner=winner, reason="Afternoon verdict")
                self.assertEqual(final.winners, (expected,))
                self.assertIsNone(final.next_pair)
                self.assertEqual(final.prize, "Winter rooms")
                self.assertEqual([r.when for r in final.results], [0, 120, 320])
                self.assertEqual(c.now, 320)
                self.assertEqual(lunch.next_pair, DAY[2])
                final.standings["Dal"] = 200
                self.assertEqual(sum(m.get("winter").standings.values()), 6)
                with self.assertRaises(FrozenInstanceError):
                    final.winners = ("Wen",)

    def test_every_three_player_pool_scores_and_identifies_exact_leaders(self):
        for choices in product((None, 0, 1), repeat=3):
            c = contest()
            c.meetings.lock("winter", DAY)
            expected = dict.fromkeys(ROSTER[:3], 0)
            for pair, side in zip(DAY, choices):
                if side is None:
                    for p in pair:
                        expected[p] += 1
                    c.meetings.record("winter", *pair, "draw", reason="Time")
                else:
                    expected[pair[side]] += 2
                    c.meetings.record("winter", *pair, "win", winner=pair[side], reason="Pin")
            state = c.meetings.get("winter")
            top = tuple(p for p in expected if expected[p] == max(expected.values()))
            self.assertEqual(state.standings, expected)
            self.assertEqual(state.contenders, top)
            self.assertEqual(state.winners, top if len(top) == 1 else ())

    def test_field_changes_only_before_lock_and_pair_draw_must_be_complete(self):
        c = contest(1)
        m = c.meetings
        with self.assertRaises(ValueError):
            m.lock("winter")
        with self.assertRaises(KeyError):
            m.enter("winter", "Unknown")
        with self.assertRaises(ValueError):
            m.enter("winter", " Dal ")
        for name in ("Jisu", "Yun", "Wen"):
            m.enter("winter", name)
        unentered = m.withdraw("winter", "Wen", reason="Leaving before the draw")
        self.assertEqual(unentered.entrants, ROSTER[:3])
        self.assertEqual(unentered.results, ())
        before = c.dumps()
        for order in ((), DAY[:2], DAY + DAY[:1], DAY[:2] + (("Jisu", "Dal"),),
                      DAY[:2] + (("Yun", "An"),), DAY[:2] + (("Dal", "Yun", "Dal"),)):
            with self.assertRaises(ValueError):
                m.lock("winter", order)
        self.assertEqual(c.dumps(), before)
        self.assertEqual(m.lock("winter", DAY).pending, DAY)
        with self.assertRaises(ValueError):
            m.enter("winter", "Bao")
        with self.assertRaises(ValueError):
            m.lock("winter", DAY)

    def test_reject_invalid_verdicts_and_reverse_duplicate_without_logging(self):
        c = contest()
        m = c.meetings
        with self.assertRaises(ValueError):
            m.record("winter", "Dal", "Jisu", "draw", reason="Before draw")
        m.lock("winter", DAY)
        m.record("winter", *DAY[0], "ruling", winner="Dal", reason="Forbidden blow")
        before = c.dumps()
        for a, b, outcome, winner, reason in (
            ("Jisu", "Dal", "win", "Jisu", "Already decided"),
            ("Jisu", "Jisu", "draw", None, "Self"),
            ("Jisu", "Yun", "win", None, "No winner"),
            ("Jisu", "Yun", "ruling", "Dal", "Outsider"),
            ("Jisu", "Yun", "draw", "Yun", "Impossible"),
            ("Jisu", "Yun", "ghost", "Jisu", "Invalid"),
            ("Jisu", "Yun", "concession", "Jisu", " "),
        ):
            with self.assertRaises(ValueError):
                m.record("winter", a, b, outcome, winner=winner, reason=reason)
        self.assertEqual(c.dumps(), before)
        m.record("winter", *DAY[1], "concession", winner="Yun", reason="Jisu leaves early")
        final = m.record("winter", *DAY[2], "walkover", winner="Dal", reason="Yun absent")
        self.assertEqual([r.outcome for r in final.results], ["ruling", "concession", "walkover"])
        self.assertEqual(final.winners, ("Dal",))
        self.assertEqual(final.withdrawals, ())

    def test_withdrawal_only_concedes_remaining_appointments_and_keeps_marks(self):
        c = contest(4)
        m = c.meetings
        m.lock("winter")
        m.record("winter", "Dal", "Jisu", "win", winner="Jisu", reason="Pin")
        c.advance(10)
        c.people.set_state("Jisu", "dormant", reason="Taken into care")
        field = m.withdraw("winter", "Jisu", reason="Severe injury")
        self.assertEqual(field.standings, {"Dal": 0, "Jisu": 2, "Yun": 2, "Wen": 2})
        self.assertEqual(field.withdrawals[0].person, "Jisu")
        self.assertEqual(field.withdrawals[0].when, 10)
        self.assertEqual(field.pending, tuple(combinations(("Dal", "Yun", "Wen"), 2)))
        self.assertEqual([r.outcome for r in field.results], ["win", "concession", "concession"])
        self.assertTrue(all(r.reason == "Severe injury" for r in field.results[1:]))
        with self.assertRaises(ValueError):
            m.withdraw("winter", "Jisu", reason="Again")
        m.withdraw("winter", "Dal", reason="Going home")
        won = m.withdraw("winter", "Yun", reason="Retirement")
        self.assertEqual(won.winners, ("Wen",))
        self.assertEqual(len({frozenset((r.a, r.b)) for r in won.results}), 6)

    def test_two_leaders_can_share_only_with_full_agreement(self):
        m = contest().meetings
        m.lock("winter", DAY)
        m.record("winter", *DAY[0], "draw", reason="Time")
        m.record("winter", *DAY[1], "win", winner="Jisu", reason="Pin")
        m.record("winter", *DAY[2], "win", winner="Dal", reason="Pin")
        for group in (("Dal",), ("Dal", "Dal"), ("Dal", "Yun"), ROSTER[:3]):
            with self.assertRaises(ValueError):
                m.share("winter", group)
            with self.assertRaises(ValueError):
                m.lots("winter", group)
        self.assertEqual(m.share("winter", ("Jisu", "Dal")).winners, ("Dal", "Jisu"))
        with self.assertRaises(ValueError):
            m.withdraw("winter", "Dal", reason="Undo prize")
        with self.assertRaises(ValueError):
            m.lots("winter", ROSTER[:2])

    def test_three_way_decider_and_midday_meal(self):
        c = all_tied(3)
        c.advance(24 * 60)
        m = c.meetings
        draw = m.lots("winter", ("Yun", "Dal", "Jisu"))
        self.assertEqual(draw.bye, "Jisu")
        self.assertEqual(draw.next_pair, ("Yun", "Dal"))
        with self.assertRaises(ValueError):
            m.record("winter", *draw.next_pair, "draw", reason="No time limit")
        after = m.record("winter", *draw.next_pair, "win", winner="Dal", reason="Pin")
        self.assertEqual(after.contenders, ("Dal", "Jisu"))
        self.assertFalse(after.winners)
        c.advance(180)
        decider = m.lots("winter", ("Dal", "Jisu"))
        self.assertIsNone(decider.bye)
        final = m.record("winter", *decider.next_pair, "ruling", winner="Jisu", reason="Foul")
        self.assertEqual(final.winners, ("Jisu",))
        self.assertEqual(final.standings, draw.standings)
        self.assertEqual([r.round for r in final.results], [0, 0, 0, 1, 2])
        self.assertEqual(c.now, 1620)

    def test_large_tie_byes_and_withdrawals_survive_multiple_rounds_and_replay(self):
        c = all_tied(5)
        pool = c.meetings.get("winter")
        self.assertEqual(pool.standings, dict.fromkeys(ROSTER[:5], 4))
        draw = c.meetings.lots("winter", ROSTER[:5])
        self.assertEqual(draw.pending, (("Dal", "Jisu"), ("Yun", "Wen")))
        self.assertEqual(draw.bye, "Hui")
        c.meetings.withdraw("winter", "Dal", reason="Called home")
        saved = c.dumps()
        resumed = Chronicle.loads(saved)
        self.assertEqual(resumed.dumps(), saved)
        m = resumed.meetings
        self.assertEqual(m.get("winter").results[-1].outcome, "concession")
        self.assertEqual(m.get("winter").next_pair, ("Yun", "Wen"))
        with self.assertRaises(ValueError):
            m.lots("winter", ("Jisu", "Yun", "Wen", "Hui"))
        m.record("winter", "Yun", "Wen", "win", winner="Wen", reason="Pin")
        resumed.advance(1440)
        m.lots("winter", ("Jisu", "Wen", "Hui"))
        self.assertIsNone(m.withdraw("winter", "Hui", reason="Ill").bye)
        final = m.record("winter", "Wen", "Jisu", "win", winner="Wen", reason="Pin")
        self.assertEqual(final.standings, pool.standings)
        self.assertEqual(final.winners, ("Wen",))
        self.assertEqual(Chronicle.loads(resumed.dumps()).meetings.get("winter"), final)

    def test_agreement_between_survivors_after_an_even_round(self):
        m = all_tied(4).meetings
        m.lots("winter", ROSTER[:4])
        m.record("winter", "Dal", "Jisu", "win", winner="Dal", reason="Pin")
        m.record("winter", "Yun", "Wen", "win", winner="Wen", reason="Pin")
        with self.assertRaises(ValueError):
            m.share("winter", ("Jisu", "Dal", "Wen"))
        self.assertEqual(m.share("winter", ("Dal", "Wen")).winners, ("Dal", "Wen"))

    def test_inactive_entry_and_tampered_replay(self):
        c = contest(2)
        c.people.set_state("Yun", "ended", reason="Reported dead")
        with self.assertRaises(ValueError):
            c.meetings.enter("winter", "Yun")
        c.meetings.lock("winter")
        data = json.loads(c.dumps())
        self.assertEqual(data["format"], "lw-5")
        data["events"][-1][-1] = [["Dal", "Yun"]]
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
