"""Authority, recognition, physical reach, disclosure and partial settlement."""

from dataclasses import replace
from fractions import Fraction
import json
import unittest

from living_wuxia import Chronicle
from living_wuxia.open_ferries import one_fare, open_ferries
from living_wuxia.ribbon_border import ribbon_border
from living_wuxia.serpent_dock import serpent_dock, three_seals
from living_wuxia.summit_fires import COPIES, bring_list, summit_fires
from living_wuxia.third_bowl import DAY, close_sluice, third_bowl


class Treaties(unittest.TestCase):
    def rejected(self, c, fn, *args, **kwargs):
        before = c.dumps()
        with self.assertRaises((TypeError, KeyError, ValueError)):
            fn(*args, **kwargs)
        self.assertEqual(c.dumps(), before)

    def restored(self, c):
        raw = c.dumps()
        copy = Chronicle.loads(raw)
        self.assertEqual(copy.dumps(), raw)
        return copy

    def test_safe_passage_still_needs_a_fare(self):
        c = open_ferries()
        covers = c.diplomacy.covers
        self.assertTrue(covers("pilgrims", "slip", "pilgrim", conditions=("safe",)))
        self.assertFalse(covers("pilgrims", "slip", "pilgrim"))
        self.assertFalse(covers("pilgrims", "slip", "pilgrim", conditions=("safe", "armed escort")))
        self.assertFalse(covers("pilgrims", "slip", "chest", conditions=("safe",)))
        self.assertFalse(covers("pilgrims", "steps", "pilgrim", conditions=("safe",)))
        self.assertEqual(c.markets.balance("pilot"), 0)
        one_fare(c)
        r = self.restored(c)
        self.assertEqual(r.now, 16)
        self.assertEqual(r.atlas.position("monk"), "steps")
        self.assertEqual(r.atlas.position("envoy"), "slip")
        self.assertEqual(r.markets.balance("pilot"), 4)
        self.assertEqual(r.diplomacy.record("pilgrims")[0].when, 16)

    def test_closed_ferry_or_absent_pilot_cannot_charge(self):
        c = open_ferries()
        c.atlas.set_route_conditions("rope", closed=True, reason="Loose mooring")
        self.rejected(c, one_fare, c)
        c = open_ferries()
        c.people.set_state("pilot", "dormant", reason="Sleep")
        self.rejected(c, one_fare, c)

    def test_amendment_revocation_and_multiple_relationships(self):
        c = open_ferries()
        d = c.diplomacy
        treaty = d.get("pilgrims")
        d.draft("cash", replace(treaty.text, wording="Common weighing of coppers."),
                treaty.seats, opens=Fraction(1, 3), closes=1)
        self.rejected(c, d.sign, "cash", "high", by="reader", basis="I can read")
        d.sign("cash", "high", by="envoy", basis="Agreed")
        self.rejected(c, d.sign, "cash", "high", by="envoy", basis="Repeated")
        d.sign("cash", "banks", by="pilot", basis="The boat assembly")
        self.assertEqual(d.state("cash"), "waiting")
        c.advance(Fraction(1, 3))
        self.assertEqual(d.between("high", "banks"), ("pilgrims", "cash"))
        d.end("pilgrims", "high", by="envoy", basis="Agreed exchange of the two rope ends")
        self.assertEqual(d.between("banks"), ("cash",))
        c.advance(Fraction(2, 3))
        r = self.restored(c)
        self.assertEqual(r.diplomacy.state("cash"), "expired")
        self.assertEqual(r.diplomacy.termination("pilgrims").when, Fraction(1, 3))
        self.assertFalse(r.diplomacy.between("banks", "high"))

    def test_a_recalled_envoy_cannot_ratify(self):
        c = third_bowl()
        c.institutions.leave("lower", "tile", "founder", by="tile", reason="The heir returns.")
        self.rejected(c, close_sluice, c)
        self.assertEqual(c.diplomacy.pending("pause"), ("lower",))

    def test_one_thumbprint_cannot_end_a_war(self):
        c = third_bowl()
        d = c.diplomacy
        self.rejected(c, d.withdraw, "lake", "lower", cause="Hope", agreement="pause")
        close_sluice(c)
        self.assertEqual(d.engaged("lake"), ("road",))
        self.rejected(c, d.withdraw, "lake", "road", cause="Peace", agreement="pause")
        self.assertEqual(c.forces.history("proof"), ())
        self.assertIn("common", c.forces.history("access")[0].answer)
        d.withdraw("lake", "road", cause="The mule train returns.")
        self.assertEqual(self.restored(c).diplomacy.history("lake", "road")[-1].settled,
                         "unilateral")

    def test_a_late_audit_does_not_reopen_the_truce(self):
        c = third_bowl()
        close_sluice(c)
        c.advance(7 * DAY)
        c.diplomacy.inspect("pause", "upper", witness="mule", evidence="A dated rubbing",
                            finding="One missing mark", response="Call the reader.")
        self.assertEqual(self.restored(c).diplomacy.state("pause"), "expired")
        self.assertEqual(c.diplomacy.engaged("lake"), ("road",))

    def test_a_new_undertaking_cannot_use_another_proposals_seals(self):
        c = serpent_dock()
        d = c.diplomacy
        self.rejected(c, d.sign, "song", "republic", by="clerk", basis="Two votes")
        first = d.get("song")
        self.rejected(c, d.draft, "second", replace(first.text, exceptions=()), first.seats)
        three_seals(c)
        self.rejected(c, d.draft, "second", replace(first.text, covers=("armed escort",)),
                      first.seats)
        self.assertEqual(self.restored(c).diplomacy.between("choir", "republic"), ("song",))
        self.assertFalse(c.courts.motion("cap").passed)

    def test_no_partial_votes_when_somebody_cannot_attend(self):
        for who in ("clerk", "diver"):
            c = serpent_dock()
            c.people.set_state(who, "dormant", reason="Deep tide")
            self.rejected(c, three_seals, c)

    def test_gate_capacity_does_not_grant_recognition(self):
        c = ribbon_border()
        d = c.diplomacy
        self.assertFalse(d.between("boats"))
        self.assertTrue(d.freight("bells", "mourning bell", 3))
        self.assertIsNone(d.freight("bells", "mourning bell", 4))
        self.assertIsNone(d.freight("bells", "seal", 1))
        self.assertFalse(c.gates.history("inland"))
        c.gates.transfer("inland", 3, cargo="Three bells", reason="The heir chooses.")
        self.assertIsNone(self.restored(c).diplomacy.freight("bells", "mourning bell", 1))
        self.assertEqual(d.state("bells"), "in force")
        self.assertFalse(c.social.agreed("pier"))

    def test_closure_changes_travel_without_ending_a_grant(self):
        c = ribbon_border()
        c.gates.close("inland", reason="The tortoise dives.")
        self.assertIsNone(c.diplomacy.freight("bells", "mourning bell", 1))
        self.assertTrue(c.diplomacy.covers("bells", "beach", "mourning bell"))

    def test_six_editions_share_one_alarm(self):
        c = summit_fires()
        first, = c.diplomacy.briefings("governor")
        self.assertEqual((first.when, first.origins, first.editions), (45, ("alarm",), COPIES))
        self.assertEqual(c.letters.preview("list", "hall").arrival, 105)
        self.rejected(c, c.diplomacy.brief, "governor", "summit", ("list",),
                      credibility="Reliable", action="Stand down")
        corrected = bring_list(c)
        self.assertEqual((corrected.when, corrected.origins), (105, ("alarm", "list")))
        r = self.restored(c)
        self.assertEqual(r.diplomacy.briefings("governor"), (first, corrected))
        self.assertEqual(len(r.known("governor", "summit")), 7)
        self.assertFalse(r.known("guest", "summit"))

    def test_forged_delivery_during_replay(self):
        c = summit_fires()
        data = json.loads(c.dumps())
        event = next(x for x in data["events"] if x[:2] == ["diplomacy", "brief"])
        event[2] = "guest"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
