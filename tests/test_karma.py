import json
import unittest
from dataclasses import replace

from living_wuxia.chronicle import Chronicle
from living_wuxia.geography import Place
from living_wuxia.identity import Body
from living_wuxia.orchard_fire import first_rain, orchard_fire
from living_wuxia.red_ferry import red_ferry, swear


class KarmaTests(unittest.TestCase):
    def test_without_a_view_the_gutter_is_undisturbed(self):
        for issue in ("absent", "ended", "dormant", "disconnected", "blind", "unfocused"):
            with self.subTest(issue=issue):
                c = orchard_fire()
                if issue == "absent":
                    c.atlas.add_place("market", Place("valley", "The market"))
                    c.atlas.locate("sword", "market", reason="Buys rice")
                elif issue == "disconnected":
                    c.people.link("sword", False, reason="A severed link")
                elif issue == "unfocused":
                    c.people.attend("sword", ())
                elif issue == "blind":
                    c.people.change_form("sword", Body("Human", senses=("hearing",)),
                                         reason="A bandage over both eyes")
                else:
                    c.people.set_state("sword", issue, reason="Illness")
                before = c.dumps()
                with self.assertRaises(ValueError):
                    first_rain(c)
                self.assertEqual(c.dumps(), before)
                self.assertTrue(c.karma.active("cinders"))
                self.assertEqual(c.karma.binding("cinders").invocations, ())

    def test_intention_effect_and_later_choices(self):
        c = orchard_fire()
        k = c.karma
        self.assertIn("alive", k.deed("raid").intention)
        self.assertEqual(k.unresolved("sword"), ("roof", "lodging", "rescue"))
        self.assertEqual(k.unresolved("boy"), ("rescue", "surname"))
        self.assertGreater(k.deed("name").when, k.merit("grain").when)
        self.assertEqual(k.deed("name").actor, "boy")
        self.assertIn("disputed", k.relation("roof").responsibility)
        k.settle("lodging", reason="Su stayed through winter.")
        self.assertEqual(k.unresolved("sword"), ("roof", "rescue"))
        with self.assertRaises(ValueError):
            k.settle("lodging", reason="Count her stay twice.")
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_trace_reveals_evidence_to_one_observer_without_settling_loss(self):
        c = orchard_fire()
        before = c.known("gran")
        self.assertNotIn(c.fact("spark"), str(c.known("sword")))
        first_rain(c)
        self.assertEqual(c.known("sword", "roof")[-1].statement, c.fact("spark"))
        self.assertEqual(c.known("gran"), before)
        self.assertFalse(c.karma.active("cinders"))
        self.assertIn("roof", c.karma.unresolved("neighbour"))
        with self.assertRaises(ValueError):
            first_rain(c)
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_merit_moves_as_a_finite_remainder(self):
        c = orchard_fire()
        k = c.karma
        k.draw("grain", "sword", 1, reason="A meal for the workers")
        moved = k.transfer("grain", "sword", "neighbour", reason="Winter food")
        self.assertEqual((moved.remaining, moved.holder), (2, "neighbour"))
        before = c.dumps()
        for who, units in (("sword", 1), ("neighbour", 3), ("neighbour", True),
                           ("neighbour", -1)):
            with self.assertRaises(ValueError):
                k.draw("grain", who, units, reason="Another meal")
        self.assertEqual(c.dumps(), before)
        k.draw("grain", "neighbour", 2, reason="Feed the roofers")
        self.assertIn("roof", k.unresolved("sword"))
        with self.assertRaises(ValueError):
            k.transfer("grain", "neighbour", "boy", reason="Give away the empty token")
        restored = Chronicle.loads(c.dumps())
        self.assertEqual([x.remaining for x in restored.karma.merit_history("grain")],
                         [3, 2, 2, 0])
        raw = json.loads(c.dumps())
        raw["events"][-1][4] = 3
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(raw))

    def test_personal_grant_stays_with_recipient(self):
        k = orchard_fire().karma
        k.award("key", "raid", "sword", by="Ma", benefit="Open the orchard book")
        with self.assertRaises(ValueError):
            k.transfer("key", "sword", "boy", reason="He bears her name.")
        self.assertEqual(k.merit("key").holder, "sword")

    def test_blessing_and_curse_need_their_own_anchor_and_occasion(self):
        c = orchard_fire()
        k = c.karma
        rule = k.binding("lamp").rule
        k.bind("shadow", replace(rule, kind="curse", anchor="gate key", trigger="frost",
                                 effect="The lock freezes.", release="Melt the key."))
        with self.assertRaises(ValueError):
            k.bind("orphan", replace(rule, kind="thread"))
        for anchor, trigger in (("gate lamp", "frost"), ("gate key", "fog")):
            with self.assertRaises(ValueError):
                k.invoke("shadow", "boy", anchor=anchor, trigger=trigger, result="It freezes.")
        k.invoke("shadow", "boy", anchor="gate key", trigger="frost", result="The lock sticks.")
        k.release("shadow", reason="The smith melts the key.")
        k.invoke("lamp", "boy", anchor="gate lamp", trigger="fog", result="A clear path.")
        self.assertTrue(k.active("lamp"))
        self.assertEqual(len(k.binding("shadow").invocations), 1)
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_oath_preserves_conflicting_readings_and_requires_current_assent(self):
        c = red_ferry()
        positions = c.martial.positions("passage")
        self.assertEqual(len(positions), 2)
        c.social.answer("passage", "guide", "accept")
        with self.assertRaises(ValueError):
            swear(c)
        c.social.answer("passage", "parent", "accept")
        c.social.answer("passage", "guide", "withdraw")
        with self.assertRaises(ValueError):
            swear(c)
        c.social.answer("passage", "guide", "accept")
        self.assertEqual(swear(c).proposal, "passage")
        c.social.answer("passage", "parent", "withdraw")
        self.assertTrue(c.karma.active("protection"))
        self.assertEqual(c.martial.positions("passage"), positions)
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())
