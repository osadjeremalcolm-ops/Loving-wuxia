"""Changing a sovereign, changing the law and changing access are separate acts."""

from types import SimpleNamespace
import unittest

from living_wuxia import Body, Chronicle, Person, Place
from living_wuxia.background_diplomacy import knows_accord
from living_wuxia.geography import Claim
from living_wuxia.origin_peoples import KIN
from living_wuxia.sovereign_courts import (
    border_open, check_errand, court_view, errand, govern, succeed,
)


def nation(c, number=1, kind="kingdom", *, form="human", parent=None):
    p = f"nation/{number}"
    r = SimpleNamespace(prefix=p, seed=p, kind=kind, name="Country " + str(number), form=form,
                        territory=p + "/land", seat=p + "/seat", city=p + "/city",
                        metropolis=p + "/metropolis" if kind == "empire" else None,
                        language="River speech")
    c.atlas.add_place(r.territory, Place("sky", r.name))
    for key in (r.seat, r.city, r.metropolis):
        if key:
            c.atlas.add_place(key, Place("sky", key, parent=r.territory))
    govern(c, r, parent)
    return r


def assent(c, r):
    p = r.prefix
    for who, seal in (("/ruler", "crown seal"), ("/regent", "records seal"), ("/warden", "road seal")):
        c.courts.vote(p + "/succession", seal, "yes", by=p + who, reason="The two rolls agree.")
    c.courts.close(p + "/succession", by=p + "/regent", reason="The petitions have been heard.")


class SovereignCourtTests(unittest.TestCase):
    def setUp(self):
        self.c = Chronicle()
        self.c.add_world("sky", reading=540)

    def replay(self):
        original = self.c.dumps()
        self.c = Chronicle.loads(original)
        self.assertEqual(original, self.c.dumps())
        return self.c

    def test_three_governments_have_local_rolls_and_public_boards(self):
        c = self.c
        forms = set()
        for i, form in enumerate(KIN):
            kind = ("kingdom", "dynasty", "empire")[i % 3]
            r = nation(c, i, kind, form=form)
            p = r.prefix
            forms.add(c.institutions.get(p + "/court").form)
            self.assertEqual(c.people.body(p + "/ruler").form, KIN[form].name)
            self.assertEqual(c.people.residents(r.territory), c.institutions.members(p + "/court"))
            self.assertEqual(c.atlas.position(p + "/warden"), r.city)
            self.assertIn("levy appeals", court_view(c, r, r.seat))
            self.assertIn("tallies", court_view(c, r, r.city))
            if r.metropolis:
                self.assertIn("tribute", court_view(c, r, r.metropolis))
            self.assertEqual(court_view(c, r, r.territory), "")
            self.assertNotIn(c.letters.edition(p + "/warrant").statement, court_view(c, r, r.seat))
            motion = c.courts.motion(p + "/succession")
            self.assertEqual(motion.needed, 2 if kind == "kingdom" else 3)
            self.assertNotIn(motion.text, court_view(c, r, r.seat))
        self.assertEqual(forms, {"hereditary kingdom", "imperial dynasty", "great empire"})
        self.assertEqual(c.now, 0)
        self.replay()

    def test_corroboration_and_correction_affect_only_the_regents_ballot(self):
        c = self.c
        r = nation(c)
        p = r.prefix
        c.people.add_person("guest", Person("Guest"), Body("Human"), place=r.city)
        key = p + "/deliberation"
        report = c.courts.movement(p + "/remission").burden
        source = c.people.person(p + "/warden").name
        c.tell(p + "/regent", p + "/audit", "An anonymous petitioner", report)
        self.assertEqual(c.background.preview(key).action.choice, "no")
        c.tell(p + "/regent", p + "/audit", source, report)
        self.assertEqual(c.background.preview(key).action.choice, "yes")
        c.tell(p + "/regent", p + "/audit", source, "A copyist duplicated the roll in error.")
        self.assertEqual(c.background.preview(key).action.choice, "no")
        paper = p + "/tallies"
        self.assertIn("sealed audit", court_view(c, r, r.city))
        self.assertIn("Deliver", court_view(c, r, r.seat))
        raw = c.dumps()
        check_errand(c, r, "guest", "audit")
        self.assertEqual(c.dumps(), raw)
        self.assertIn("sealed tube", errand(c, r, "guest", "audit"))
        self.assertEqual(c.letters.carrier(paper), "guest")
        self.assertNotIn("sealed audit", court_view(c, r, r.city))
        with self.assertRaises(ValueError):
            errand(c, r, "guest", "audit")
        with self.assertRaises(ValueError):
            errand(c, r, "guest", "deliver")
        self.assertEqual(c.background.preview(key).action.choice, "no")
        c = self.replay()
        c.atlas.locate("guest", r.seat, reason="Arrival of the capital barge.")
        self.assertIn("receipt", errand(c, r, "guest", "deliver"))
        self.assertEqual(c.letters.carrier(paper), p + "/regent")
        self.assertEqual(c.letters.recipients(paper), {p + "/regent"})
        self.assertNotIn("Deliver", court_view(c, r, r.seat))
        with self.assertRaises(ValueError):
            errand(c, r, "guest", "deliver")
        self.assertEqual(c.background.preview(key).action.choice, "yes")
        c = self.replay()
        c.intervals.begin("wait", "guest", c.reading("sky") + 2881,
                          activity="Read.", limits="Stay here.", interrupt_for="Visitors.")
        self.assertFalse(c.background.run().due)
        c.intervals.end("Finish reading.")
        vote = c.courts.motion(p + "/succession")
        self.assertEqual(vote.assents, {"records seal"})
        self.assertEqual(vote.votes[0].when, 2880)
        self.assertIsNone(vote.closed)
        self.assertFalse(c.known("guest", p + "/audit"))
        self.replay()

    def test_a_packet_cannot_cross_between_states_or_bypass_a_revoked_office(self):
        c = self.c
        r = nation(c)
        other = nation(c, 2, "dynasty", parent=r)
        p = r.prefix
        c.people.add_person("guest", Person("Guest"), Body("Human"), place=r.city)
        errand(c, r, "guest", "audit")
        c.atlas.locate("guest", other.seat, reason="Visit the wrong court.")
        with self.assertRaises(ValueError):
            errand(c, other, "guest", "deliver")
        c.atlas.locate("guest", r.seat, reason="Return home.")
        c.institutions.leave(p + "/court", p + "/regent", "founder", by=p + "/regent",
                             reason="Leave office before the traveller arrives.")
        before = c.dumps()
        with self.assertRaises(ValueError):
            errand(c, r, "guest", "deliver")
        self.assertEqual(c.dumps(), before)
        self.assertEqual(c.letters.carrier(p + "/tallies"), "guest")
        self.assertFalse(c.known(p + "/regent", p + "/audit"))

    def test_late_evidence_stays_on_file_without_rewriting_a_lost_vote(self):
        c = self.c
        r = nation(c)
        p = r.prefix
        c.people.add_person("guest", Person("Guest"), Body("Human"), place=r.city)
        c.intervals.begin("wait", "guest", c.reading("sky") + 2880,
                          activity="Study.", limits="Remain in the city.", interrupt_for="Calls.")
        self.assertFalse(c.background.run().due)
        c.intervals.end("Stop reading.")
        self.assertIn("late returns", court_view(c, r, r.city))
        motion = c.courts.motion(p + "/succession")
        self.assertEqual(motion.votes[0].choice, "no")
        errand(c, r, "guest", "audit")
        c.atlas.locate("guest", r.seat, reason="Reach the seat.")
        errand(c, r, "guest", "deliver")
        self.assertTrue(c.known(p + "/regent", p + "/audit"))
        self.assertEqual(c.courts.motion(p + "/succession"), motion)
        c.courts.close(p + "/succession", by=p + "/regent", reason="No other seals arrived.")
        with self.assertRaises(ValueError):
            succeed(c, r, reason="An unsuccessful petition.")
        self.assertEqual(self.replay().courts.status(p + "/warrant"), "current")

    def test_assent_requires_investiture_and_a_new_reign_suspends_the_warrant(self):
        c = self.c
        r = nation(c, kind="dynasty")
        other = nation(c, 2, parent=r)
        p = r.prefix
        old = c.dumps()
        with self.assertRaises(ValueError):
            succeed(c, r, reason="An uncounted motion.")
        self.assertEqual(c.dumps(), old)
        assent(c, r)
        c.atlas.locate(p + "/claimant", r.city, reason="Attend an appeal.")
        old = c.dumps()
        with self.assertRaises(ValueError):
            succeed(c, r, reason="The heir is away.")
        self.assertEqual(c.dumps(), old)
        c.atlas.locate(p + "/claimant", r.seat, reason="The investiture.")
        self.assertEqual(c.courts.status(p + "/warrant"), "current")
        reign = succeed(c, r, reason="The keeper hands over the seals.")
        self.assertEqual(reign.holder, p + "/claimant")
        self.assertFalse(c.institutions.has(p + "/court", p + "/ruler", "sign"))
        self.assertTrue(c.institutions.has(p + "/court", reign.holder, "crown"))
        self.assertEqual(c.courts.status(p + "/warrant"), "suspended")
        self.assertTrue(border_open(c, other, r))
        c.courts.review(p + "/warrant", "cancel", by=reign.holder, reason="Honour the remission.")
        third = nation(c, 3, parent=r)
        self.assertEqual(c.diplomacy.signatures(third.prefix + "/border")[0].by, reign.holder)
        with self.assertRaises(ValueError):
            succeed(c, r, reason="A second attempt.")
        c = self.replay()
        self.assertEqual(c.courts.status(p + "/warrant"), "cancelled")

    def test_started_work_survives_a_vacancy_which_cannot_sign_for_its_neighbour(self):
        c = self.c
        r = nation(c)
        p = r.prefix
        c.courts.rely(p + "/warrant", p + "/regent", "Assign the boats.", begin=True)
        assent(c, r)
        c.souls.die(p + "/ruler", cause="Fever", remains="A sealed coffin")
        c.courts.recognise(p + "/court", None, by=p + "/regent", reason="The crown is vacant.")
        second = nation(c, 2, parent=r)
        self.assertFalse(border_open(c, second, r))
        self.assertEqual(c.diplomacy.pending(second.prefix + "/border"), (p + "/court",))
        heir = succeed(c, r, reason="The bells sound for the heir.")
        self.assertEqual(c.courts.status(p + "/warrant"), "begun")
        self.assertFalse(border_open(c, second, r))
        c.diplomacy.sign(second.prefix + "/border", p + "/court", by=heir.holder, basis="New seal.")
        self.assertTrue(border_open(self.replay(), second, r))

    def test_only_this_passage_closes_on_lost_customs_or_treaty_exit(self):
        c = self.c
        a = nation(c)
        b = nation(c, 2, "dynasty", parent=a)
        d = nation(c, 3, "empire", parent=b)
        treaty = b.prefix + "/border"
        self.assertTrue(border_open(c, b, a))
        self.assertFalse(border_open(c, d, a))
        self.assertFalse(c.diplomacy.covers(treaty, a.seat, "passenger", conditions=("armed column",)))
        self.assertTrue(knows_accord(c, b.prefix + "/ruler", treaty))
        self.assertFalse(knows_accord(c, a.prefix + "/ruler", treaty))
        key = a.prefix + "/customs"
        original = c.atlas.claims(a.seat)[key]
        c.atlas.set_claim(key, Claim(a.seat, a.prefix + "/court", "boat repairs"), reason="New charter.")
        self.assertFalse(border_open(c, b, a))
        self.assertTrue(border_open(c, d, b))
        c.atlas.set_claim(key, original, reason="Customs restored.")
        self.assertTrue(border_open(c, b, a))
        c.diplomacy.end(treaty, a.prefix + "/court", by=a.prefix + "/ruler", basis="Disputed duty.")
        self.assertFalse(border_open(c, b, a))
        self.assertTrue(border_open(c, d, b))
        c = self.replay()
        self.assertFalse(border_open(c, b, a))

    def test_dissolution_prevents_new_signatures_and_stops_existing_passage(self):
        c = self.c
        a = nation(c)
        b = nation(c, 2, parent=a)
        key = a.prefix + "/court"
        c.institutions.revise(key, c.institutions.get(key), by=a.prefix + "/regent",
                              action="dissolve", reason="A palace fire.", effects=("Court dispersed.",))
        self.assertFalse(court_view(c, a, a.seat))
        self.assertFalse(border_open(c, b, a))
        self.assertEqual(c.diplomacy.state(b.prefix + "/border"), "in force")
        d = nation(c, 3, parent=a)
        self.assertFalse(border_open(c, d, a))
        self.assertEqual(c.diplomacy.pending(d.prefix + "/border"), (key,))
        self.replay()
