"""A chalk ferry exercise and its judge, independent of any campaign setting."""

from dataclasses import FrozenInstanceError, replace
from fractions import Fraction
import json
import unittest

from living_wuxia import Body, Chronicle, Person, Place
from living_wuxia.bouts import Terms


FERRY = Terms(
    place="yard", purpose="Choose the escort for the tea boat",
    objective="Ke and Fen must both reach the far rail before the drum",
    permitted="Cloth poles may touch the tray", forbidden="No striking a person",
    risks="Bruises and a broken cup", stakes="The crossing fee", judge="Bo", limit=2,
)


class BoutTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("shore")
        c.atlas.add_place("yard", Place("shore", "Ferry yard"))
        c.atlas.add_place("rail", Place("shore", "Far rail", parent="yard"))
        c.atlas.add_place("loft", Place("shore", "Granary loft"))
        for person, place in (("Ke", "yard"), ("Lu", "rail"), ("Fen", "yard"),
                              ("Bo", "yard"), ("Su", "loft")):
            c.people.add_person(person, Person(person), Body("Human"), place=place)
        self.b = c.bouts

    def accepted(self, key="cross", terms=FERRY, *, meeting=None):
        offered = self.b.challenge(key, "Ke", "Lu", terms, companions=("Fen",), meeting=meeting)
        for who in offered.parties:
            self.b.answer(key, who, "accept")
        return offered

    def live(self, key="cross", terms=FERRY, *, meeting=None):
        self.accepted(key, terms, meeting=meeting)
        return self.b.start(key, position="Lu bars the centre")

    def draw_lots(self):
        m = self.c.meetings
        m.create("trial", "The crossing fee")
        for who in ("Lu", "Ke"):
            m.enter("trial", who)
        m.lock("trial")

    def rejects(self, *calls):
        """Every rejected attempt must leave the journal untouched."""
        saved = self.c.dumps()
        for call in calls:
            with self.assertRaises((KeyError, ValueError, TypeError)):
                call()
            self.assertEqual(self.c.dumps(), saved)

    def test_each_person_consents_to_exact_terms(self):
        b, c = self.b, self.c
        offered = b.challenge("cross", "Ke", "Lu", FERRY, companions=("Fen",))
        proposal = c.social.proposal(offered.proposal)
        self.assertEqual(proposal.terms, FERRY.wording())
        self.assertEqual(proposal.participants, ("Ke", "Lu", "Fen"))
        self.assertEqual(c.social.answers(offered.proposal), ())
        with self.assertRaises(FrozenInstanceError):
            offered.terms.stakes = "Two crossings"
        b.answer("cross", "Ke", "accept")
        b.answer("cross", "Lu", "accept")
        b.answer("cross", "Fen", "decline")
        self.rejects(lambda: b.start("cross", position="Ready"),
                     lambda: b.answer("cross", "Bo", "accept"),
                     lambda: b.challenge("cross", "Ke", "Lu", replace(FERRY, limit=1)))
        revised = self.accepted("basket", replace(FERRY, permitted="Cloth poles stay low"))
        self.assertTrue(c.social.agreed(revised.proposal))
        self.assertFalse(c.social.agreed(offered.proposal))
        b.start("basket", position="Ready")
        b.answer("basket", "Fen", "withdraw")
        self.rejects(lambda: b.exchange("basket", "move", "Pass to the left"),
                     lambda: b.exchange("basket", "win", "Far rail", actor="Ke"))
        stopped = b.exchange("basket", "stop", "Fen sets the tray down")
        self.assertEqual(stopped.status, "closed")
        self.assertIsNone(stopped.outcome)
        self.assertFalse(c.known("Su"))

    def test_bad_terms_and_parties_leave_no_orphan_proposals(self):
        b = self.b
        for invalid in (0, -1, True, 1.5, "2"):
            with self.assertRaises(ValueError):
                replace(FERRY, limit=invalid)
        self.rejects(
            lambda: replace(FERRY, forbidden=" "),
            lambda: b.challenge("cross", "Ke", "Ke", FERRY),
            lambda: b.challenge("cross", "Ke", "Lu", FERRY, companions=("Ke",)),
            lambda: b.challenge("cross", "Ke", "Lu", FERRY, companions=("Bo",)),
            lambda: b.challenge("cross", "Ke", "Lu", FERRY, companions=("Absent",)),
            lambda: b.challenge("cross", "Ke", "Lu", replace(FERRY, judge="Absent")),
            lambda: b.challenge("cross", "Ke", "Lu", replace(FERRY, place="Absent")),
        )
        self.assertEqual(self.accepted().status, "offered")

    def test_start_requires_focused_participants_and_active_judge(self):
        p, b = self.c.people, self.b
        self.accepted()
        p.attach("Fen", "paper", Body("Paper crane"), place="loft", reason="Safeguard the tea")
        p.attend("Fen", ("paper",))
        self.rejects(lambda: b.start("cross", position="Ready"))
        p.attend("Fen", ("Fen",))
        p.set_state("Bo", "dormant", reason="Asleep on a bench")
        self.rejects(lambda: b.start("cross", position="Ready"))
        p.set_state("Bo", "active", reason="The drum wakes him")
        self.assertEqual(b.start("cross", position="Ready").status, "live")

    def test_witness_needs_a_present_focused_body_and_receives_no_automatic_account(self):
        c, b = self.c, self.b
        self.live()
        c.people.attach("Su", "crow", Body("Wooden crow"), place="rail", reason="Sent to watch")
        self.rejects(lambda: b.exchange("cross", "move", "Poles bind", witnesses=("Bo", "Su")))
        c.people.attend("Su", ("crow",))
        c.advance(Fraction(1, 4))
        bind = b.exchange("cross", "move", "Poles bind", witnesses=("Su", "Bo", "Su"),
                          position="Ke's pole underneath")
        self.assertEqual(bind.exchanges[-1].witnesses, ("Su", "Bo"))
        self.assertEqual(bind.exchanges[-1].when, Fraction(1, 4))
        self.assertEqual(c.known("Su"), ())
        c.people.set_state("Su", "ended", reason="The crow's maker dies")
        self.rejects(lambda: b.exchange("cross", "move", "Tray tilts", witnesses=("Su",)))
        self.assertEqual(b.get("cross"), bind)
        self.assertEqual(Chronicle.loads(c.dumps()).bouts.get("cross"), bind)

    def test_injury_can_pause_until_return_without_resetting_position_or_time(self):
        c, b = self.c, self.b
        self.live()
        b.exchange("cross", "interval", "First drum")
        c.people.set_state("Lu", "dormant", reason="Fainted after a fall")
        paused = b.exchange("cross", "pause", "Bo calls for water")
        self.assertEqual(paused.status, "paused")
        self.rejects(lambda: b.exchange("cross", "move", "Pass"),
                     lambda: b.exchange("cross", "interval", "Drum"),
                     lambda: b.exchange("cross", "resume", "Restart"),
                     lambda: b.exchange("cross", "concede", "Lu yields", actor="Lu"))
        c.advance(15)
        saved = c.dumps()
        copy = Chronicle.loads(saved)
        self.assertEqual(copy.dumps(), saved)
        copy.people.set_state("Lu", "active", reason="Cleared to continue")
        resumed = copy.bouts.exchange("cross", "resume", "Lu returns")
        self.assertEqual((resumed.status, resumed.intervals, resumed.position),
                         ("live", 1, "Lu bars the centre"))
        reset = copy.bouts.exchange("cross", "reset", "Replace tray", position="At the rail")
        self.assertEqual(reset.position, "At the rail")
        self.assertEqual(copy.now, 15)
        self.assertEqual(b.get("cross"), paused)

    def test_judge_can_rule_after_injury_but_must_be_present(self):
        c, b = self.c, self.b
        self.live()
        c.people.set_state("Lu", "dormant", reason="Ke struck Lu")
        self.rejects(lambda: b.exchange("cross", "win", "Far rail", actor="Ke"))
        b.exchange("cross", "pause", "Call the judge")
        c.people.set_state("Bo", "dormant", reason="Heat")
        self.rejects(lambda: b.exchange("cross", "ruling", "Forbidden blow", actor="Lu"))
        c.people.set_state("Bo", "active", reason="Revived")
        ruling = b.exchange("cross", "ruling", "Forbidden blow", actor="Lu")
        self.assertEqual((ruling.status, ruling.outcome, ruling.winner), ("closed", "ruling", "Lu"))
        self.assertEqual(c.people.experience("Lu").state, "dormant")

    def test_reject_invalid_exchanges_and_preserve_final_decision(self):
        b = self.b
        self.accepted()
        self.rejects(lambda: b.exchange("cross", "move", "Before consent takes effect"))
        live = b.start("cross", position="Ready")
        self.rejects(
            lambda: b.start("cross", position="Again"),
            lambda: b.exchange("cross", "resume", "No pause"),
            lambda: b.exchange("cross", "win", "Unclear"),
            lambda: b.exchange("cross", "win", "Far rail", actor="Fen"),
            lambda: b.exchange("cross", "concede", "Yield", actor="Bo"),
            lambda: b.exchange("cross", "move", "Step", actor="Lu"),
            lambda: b.exchange("cross", "reset", "Missing position"),
            lambda: b.exchange("cross", "leap", "Unknown"),
            lambda: b.exchange("cross", "draw", "Too early"),
        )
        self.assertEqual(b.get("cross"), live)
        end = b.exchange("cross", "concede", "Lu lowers the pole", actor="Lu")
        self.assertEqual((end.outcome, end.winner), ("concession", "Ke"))
        self.rejects(lambda: b.answer("cross", "Lu", "withdraw"),
                     lambda: b.exchange("cross", "move", "Again"),
                     lambda: b.file("cross"))
        self.assertEqual(b.get("cross"), end)

    def test_untimed_exhibition_can_end_in_draw(self):
        b = self.b
        self.live(terms=replace(FERRY, limit=None))
        self.rejects(lambda: b.exchange("cross", "interval", "There is no drum"))
        end = b.exchange("cross", "draw", "Both parties agree to end even")
        self.assertEqual((end.status, end.outcome, end.winner), ("closed", "draw", None))

    def test_pool_draw_filed_once_and_cannot_be_refiled_as_decider(self):
        c, b = self.c, self.b
        self.draw_lots()
        self.live(meeting="trial")
        b.exchange("cross", "interval", "First drum")
        self.rejects(lambda: b.file("cross"), lambda: b.exchange("cross", "draw", "In dispute"))
        draw = b.exchange("cross", "interval", "Last drum")
        self.assertEqual((draw.outcome, draw.intervals, draw.round), ("draw", 2, 0))
        self.assertEqual(c.meetings.get("trial").results, ())
        filed = b.file("cross")
        self.assertEqual(filed.standings, {"Lu": 1, "Ke": 1})
        self.assertEqual(filed.results[0].reason, "Last drum")
        self.rejects(lambda: b.file("cross"))
        c.meetings.lots("trial", ("Ke", "Lu"))
        self.rejects(lambda: b.file("cross"), lambda: self.accepted("final", meeting="trial"))
        self.live("final", replace(FERRY, limit=None), meeting="trial")
        self.rejects(lambda: b.exchange("final", "draw", "Still even"),
                     lambda: b.exchange("final", "interval", "No time limit"))
        b.exchange("final", "win", "Both reached the rail", actor="Ke")
        copy = Chronicle.loads(c.dumps())
        prize = copy.bouts.file("final")
        self.assertEqual(prize.winners, ("Ke",))
        self.assertEqual(prize.standings, filed.standings)
        self.assertEqual([r.round for r in prize.results], [0, 1])
        resumed = Chronicle.loads(copy.dumps())
        with self.assertRaises(ValueError):
            resumed.bouts.file("final")
        self.assertEqual(resumed.meetings.get("trial"), prize)
        self.assertEqual(resumed.dumps(), copy.dumps())

    def test_only_an_outstanding_pair_can_begin_a_linked_bout(self):
        self.draw_lots()
        b, m = self.b, self.c.meetings
        self.rejects(lambda: b.challenge("wrong", "Ke", "Fen", FERRY, meeting="trial"))
        self.accepted(meeting="trial")
        m.withdraw("trial", "Ke", reason="Called home")
        self.rejects(lambda: b.start("cross", position="Ready"))
        self.assertEqual(m.get("trial").winners, ("Lu",))

    def test_replay_rejects_changed_stakes_or_unapproved_start(self):
        self.live()
        saved = self.c.dumps()
        data = json.loads(saved)
        offer = next(e for e in data["events"] if e[:2] == ["bout", "offer"])
        offer[4]["stakes"] = "The boat itself"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
        data = json.loads(saved)
        del data["events"][-2]
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
        self.assertEqual(self.c.dumps(), saved)

    def test_withdrawal_closes_live_appointment_on_both_sides_of_a_save(self):
        self.draw_lots()
        self.live(meeting="trial")
        m = self.c.meetings.withdraw("trial", "Ke", reason="Called home")
        self.assertEqual(m.winners, ("Lu",))
        self.assertEqual(m.results[0].outcome, "concession")
        for session in (self.c, Chronicle.loads(self.c.dumps())):
            b = session.bouts
            self.assertEqual(b.get("cross").status, "closed")
            self.assertIsNone(b.get("cross").outcome)
            with self.assertRaises(ValueError):
                b.exchange("cross", "win", "Too late", actor="Ke")
            self.assertEqual(session.dumps(), self.c.dumps())

    def test_one_verdict_per_appointment_even_after_a_pause_or_new_proposal(self):
        self.draw_lots()
        b, m = self.b, self.c.meetings
        self.live(meeting="trial")
        self.accepted("other", meeting="trial")
        b.exchange("cross", "pause", "Repair the drum")
        self.rejects(lambda: b.start("other", position="Again"),
                     lambda: m.record("trial", "Lu", "Ke", "draw", reason="No drum"))
        b.exchange("cross", "stop", "The judge cancels the start")
        b.start("other", position="A new drum")
        b.exchange("other", "win", "Both crossed", actor="Ke")
        self.accepted("third", meeting="trial")
        self.rejects(lambda: b.start("third", position="Again"),
                     lambda: m.record("trial", "Ke", "Lu", "win", winner="Lu", reason="Wrong"),
                     lambda: m.withdraw("trial", "Ke", reason="Called home"))
        self.assertEqual(b.file("other").winners, ("Ke",))
        self.assertEqual(b.get("third").status, "closed")
        self.assertEqual(Chronicle.loads(self.c.dumps()).dumps(), self.c.dumps())

    def test_a_line_cannot_change_sides_after_consent(self):
        left = replace(FERRY, permitted="Cloth poles\nElbows", forbidden="No strikes")
        right = replace(FERRY, permitted="Cloth poles", forbidden="Elbows\nNo strikes")
        self.assertNotEqual(left.wording(), right.wording())
        self.live(terms=left)
        data = json.loads(self.c.dumps())
        offer = next(e for e in data["events"] if e[:2] == ["bout", "offer"])
        offer[4].update(permitted=right.permitted, forbidden=right.forbidden)
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
