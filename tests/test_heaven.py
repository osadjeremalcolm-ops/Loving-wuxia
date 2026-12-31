"""X.1–2, X.13 and X.15. The reach of a seal and the reach of a story."""

import json
import unittest
from dataclasses import replace

from living_wuxia.chronicle import Chronicle
from living_wuxia.geography import Place
from living_wuxia.heaven import Office
from living_wuxia.salt_shrine import close_shrine, follow_root, release_dream, salt_shrine
from living_wuxia.western_terrace import retire, warning, western_terrace


class HeavenTests(unittest.TestCase):
    def replay(self, c):
        copy = Chronicle.loads(c.dumps())
        self.assertEqual(copy.dumps(), c.dumps())
        return copy

    def test_coinciding_causes_have_no_automatic_witness_or_officer(self):
        c = western_terrace()
        causes = ["Rain in the old drain.", "The gong of appointment rings."]
        c.heaven.sign("thunder", "east", "Thunder at the dance.",
                      causes=causes, effects=("The granary catches fire.",))
        causes.clear()
        c = self.replay(c)
        event = c.heaven.get("thunder")
        self.assertEqual((event.when, event.local, len(event.causes)), (0, 1080, 2))
        self.assertIsNone(event.holder)
        self.assertEqual(event.effects, ("The granary catches fire.",))
        self.assertFalse(c.known("cobbler", "thunder"))

    def test_sealed_ground_includes_its_parts_only(self):
        c = western_terrace()
        c.atlas.add_place("ledge", Place("hill", "Milk landing", parent="steps"))
        self.assertEqual(c.heaven.powers("cobbler", "ledge"), {"first warning"})
        self.assertFalse(c.heaven.powers("cobbler", "west"))
        self.assertFalse(c.heaven.powers("cobbler", "east"))
        self.assertFalse(c.heaven.powers("deputy", "steps"))
        before = c.dumps()
        for where, power in [("east", "first warning"), ("steps", "name a walker")]:
            with self.assertRaises(ValueError):
                c.heaven.sign("crack", where, "A sound.", causes=("The seal.",),
                              office="paths", power=power)
        with self.assertRaises(ValueError):
            c.heaven.transfer("paths", "deputy", reason="A rumour.", support="Family.")
        self.assertEqual(before, c.dumps())

    def test_interrupted_authority_does_not_cancel_the_appointment(self):
        c = western_terrace()
        seal = c.gifts.get("seal")
        for changed in [replace(seal, dormant="Clay dried out."), replace(seal, traits=("wings",))]:
            c.gifts.change("seal", changed, reason="A change to the compact.")
            self.assertFalse(c.heaven.powers("cobbler", "steps"))
            with self.assertRaises(ValueError):
                warning(c)
        c.gifts.change("seal", seal, reason="The old compact restored.")
        c.people.set_state("cobbler", "dormant", reason="Long sleep.")
        self.assertFalse(c.heaven.powers("cobbler", "steps"))
        self.assertEqual(c.heaven.holder("paths"), "cobbler")
        c.people.set_state("cobbler", "active", reason="Awake.")
        self.assertEqual(self.replay(c).heaven.powers("cobbler", "steps"), {"first warning"})

    def test_dawn_and_consent_both_matter(self):
        c = western_terrace()
        c.advance(720)
        with self.assertRaises(ValueError):
            retire(c)
        c = western_terrace()
        c.social.answer("watch", "cobbler", "accept")
        with self.assertRaises(ValueError):
            retire(c)
        warning(c)
        c.advance(720)
        retire(c)
        c = self.replay(c)
        self.assertEqual(c.heaven.get("fall").holder, "cobbler")
        self.assertFalse(c.known("deputy", "fall"))
        self.assertEqual(c.gifts.owner("seal"), "deputy")
        self.assertFalse(c.heaven.powers("cobbler", "steps"))
        self.assertEqual(c.heaven.powers("deputy", "steps"), {"first warning"})
        self.assertEqual(c.gifts.expressions("cobbler"), {"name a walker"})
        self.assertFalse(c.gifts.expressions("deputy"))
        self.assertEqual(c.people.person("cobbler").occupations, ("Cobbler",))
        self.assertIn("family", c.heaven.history("paths")[-1].support)

    def test_two_addresses_after_retirement(self):
        c = western_terrace()
        c.social.answer("watch", "cobbler", "accept")
        c.advance(720)
        retire(c)
        warning(c)
        self.assertTrue(c.known("deputy", "fall"))
        self.assertFalse(c.known("cobbler", "fall"))
        self.assertNotIn("blue heel", str(c.known("deputy")))
        for key, wrong in [("stones", "cobbler"), ("shoes", "deputy")]:
            with self.assertRaises(ValueError):
                c.heaven.receive(key, wrong, sense="hearing", via="At the door", heard="A knock.")
            self.assertIsNone(c.heaven.hearing(key))
        c.heaven.receive("stones", "deputy", sense="hearing", via="Watch box", heard="A cart.")
        c.heaven.receive("shoes", "cobbler", sense="scent", via="Orange peel", heard="A small pair.")
        c = self.replay(c)
        self.assertEqual(c.heaven.hearing("shoes").recipient, "cobbler")
        self.assertEqual(c.heaven.hearing("stones").when, 720)
        self.assertEqual([a.statement for a in c.known("deputy", "stones")], ["A cart."])
        with self.assertRaises(ValueError):
            c.heaven.receive("stones", "deputy", sense="hearing", via="Echo", heard="A cart.")

    def test_empty_office_collects_requests_without_hearing_them(self):
        c = western_terrace()
        c.heaven.install("dance", Office("Dance master", ("east",), ("call a dance",),
                                         "Keep time.", "The fiddlers.", "Only the first round."),
                         holder=None, reason="Winter vacancy.")
        offer = c.heaven.offer
        offer("wrong", "grandson", "A dance?", office="dance", offering="A sandal.")
        c.atlas.locate("grandson", "east", reason="Arrived for the dance.")
        offer("here", "grandson", "Another dance?", office="dance", offering="A ribbon.")
        args = dict(sense="hearing", via="The fiddler", heard="A dance.")
        with self.assertRaises(ValueError):
            c.heaven.receive("here", "deputy", **args)
        c.heaven.transfer("dance", "deputy", reason="New season.", support="Fiddlers return.")
        with self.assertRaises(ValueError):
            c.heaven.receive("wrong", "deputy", **args)
        c.heaven.receive("here", "deputy", **args)
        self.assertIsNone(self.replay(c).heaven.hearing("wrong"))

    def test_invalid_requests_and_missing_sense_preserve_state(self):
        c = western_terrace()
        before = c.dumps()
        with self.assertRaises(ValueError):
            c.heaven.receive("stones", "cobbler", sense="sight", via="Ink", heard="Milk.")
        for address in [{}, dict(person="cobbler", office="paths")]:
            with self.assertRaises(ValueError):
                c.heaven.offer("new", "grandson", "A hand?", offering="Fruit", **address)
        with self.assertRaises(ValueError):
            c.heaven.sign("haze", "steps", "Mist.", causes=())
        self.assertEqual(before, c.dumps())

    def test_market_fraud_has_a_trace_and_the_real_answer_has_a_cost(self):
        c = salt_shrine()
        _, painter, priest, petitioner = c.social.trace("ox")
        self.assertEqual((painter.observer, priest.previous, petitioner.previous), ("painter", 1, 2))
        self.assertEqual(c.heaven.get("voice").holder, "priest")
        self.assertIsNone(c.heaven.get("quiet").office)
        self.assertEqual(c.heaven.get("quiet").petition, "bark")
        self.assertEqual(c.heaven.hearing("bark").recipient, "tree")
        self.assertEqual(c.reserves.get("tree", "rest").amount, 1)
        self.assertIn("white ox", str(c.known("petitioner")))
        self.assertNotIn("blade of her brush", str(c.known("petitioner")))
        close_shrine(c)
        c = self.replay(c)
        self.assertIsNone(c.heaven.holder("shrine"))
        self.assertTrue(c.arts.active("night"))
        self.assertIn("speaking tube", str(c.known("petitioner")))
        self.assertFalse(c.known("petitioner", "quiet"))

    def test_an_absent_witness_does_not_see_the_partition(self):
        c = salt_shrine()
        c.people.set_state("petitioner", "dormant", reason="Still asleep.")
        before = c.known("petitioner")
        close_shrine(c)
        self.assertEqual(self.replay(c).known("petitioner"), before)

    def test_the_root_can_be_followed_and_released_while_the_shrine_stays_open(self):
        c = salt_shrine()
        before = c.known("petitioner")
        index = follow_root(c, "painter")
        self.assertIsNone(c.social.trace("ox")[index].previous)
        self.assertIn("ink-black finger", str(c.known("painter")))
        release_dream(c)
        c = self.replay(c)
        self.assertFalse(c.arts.active("night"))
        self.assertEqual(c.heaven.holder("shrine"), "priest")
        self.assertEqual(c.reserves.get("tree", "rest").amount, 1)
        self.assertEqual(c.known("petitioner"), before)
        with self.assertRaises(ValueError):
            follow_root(c, "painter")

    def test_replay_rejects_redirecting_a_prayer(self):
        data = json.loads(salt_shrine().dumps())
        event = next(e for e in data["events"] if e[:2] == ["heaven", "receive"])
        event[3] = "priest"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
