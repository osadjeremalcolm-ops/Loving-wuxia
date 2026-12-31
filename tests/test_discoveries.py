"""VIII.15. A name, a material, a trained hand and a local law travel differently."""

from dataclasses import replace
import json
import unittest

from living_wuxia import Chronicle
from living_wuxia.discoveries import Discovery
from living_wuxia.geography import Place
from living_wuxia.identity import Body, Person, Practice
from living_wuxia.interiors import Habitat


class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("river")
        c.add_world("caverns", 4, parent="river")
        c.atlas.add_place("cave", Place("caverns", "Listening steps"))
        c.atlas.add_place("bank", Place("river", "Boat slip"))
        c.people.add_person("su", Person("Su"), Body("Human"), place="cave")
        c.people.add_person("bo", Person("Bo"), Body("Human"), place="bank")
        c.interiors.habitat("cave", Habitat(conditions=("mist",), laws=("echo",)),
                            reason="The water here gives back any sound twice.")
        c.interiors.habitat("bank", Habitat(conditions=("mist",)),
                            reason="The river is cooling.")
        self.d = c.discoveries
        self.bell = Discovery("Double chime", "cave", "su", "One blow, two replies.",
                              "Strike the bronze under a veil of mist.", materials=("bronze",),
                              conditions=("mist",), laws=("echo",))
        c.advance(7)
        self.d.record("chime", self.bell)

    def test_origin_history_survives_distant_failure_and_local_change(self):
        c, d = self.c, self.d
        raw = c.dumps()
        self.assertEqual((d.get("chime").when, d.get("chime").local), (7, 28))
        self.assertTrue(d.assess("chime", "cave", materials=["bronze"]).possible)
        check = d.assess("chime", "bank", materials=["bronze", "echo"])
        self.assertEqual(check.missing, ("echo",))
        self.assertFalse(check.missing_conditions)
        with self.assertRaises(ValueError):
            d.trial("chime", "bank", success=True, outcome="Two chimes", evidence="Listening")
        self.assertEqual(c.dumps(), raw)
        failed = d.trial("chime", "bank", body="bo", materials=iter(["bronze"]), success=False,
                         outcome="Single chime", evidence="Bo's wax impression")
        c.advance(5)
        c.interiors.habitat("bank", Habitat(conditions=("mist",), laws=("echo",)),
                            reason="A shard of cavern has manifested on the boat slip.")
        broken = d.trial("chime", "bank", body="bo", materials=["bronze"], success=False,
                         outcome="No chime", evidence="A cracked bell")
        self.assertTrue(broken.requirements.possible)
        self.assertFalse(broken.success)
        self.assertEqual(failed.requirements, check)
        self.assertEqual((failed.local, broken.local), (7, 12))
        self.assertFalse(c.known("bo"))
        restored = Chronicle.loads(c.dumps())
        self.assertEqual(restored.dumps(), c.dumps())
        self.assertEqual(restored.discoveries.trials("chime"), (failed, broken))

    def test_skill_follows_person_but_needs_an_appropriate_directed_form(self):
        d, p = self.d, self.c.people
        d.record("knock", replace(self.bell, skill="knocking", laws=()), parent="chime")
        self.assertEqual(d.lineage("knock"), ("chime", "knock"))
        self.c.tell("bo", "knock", "Copied sheet", self.bell.method)
        self.assertEqual(d.assess("knock", "bank", body="bo").missing, ("bronze", "knocking"))
        p.set_practice("bo", "knocking", Practice(True, required_traits=("horn",)),
                       reason="Apprenticeship beneath the stairs")
        self.assertEqual(d.assess("knock", "bank", body="bo").missing_traits, ("horn",))
        p.attach("bo", "ram", Body("Ram", traits=("horn",)), place="bank", reason="New vessel")
        with self.assertRaises(ValueError):
            d.assess("knock", "bank", body="ram")
        p.attend("bo", ("ram",))
        self.assertTrue(d.assess("knock", "bank", body="ram", materials=["bronze"]).possible)
        with self.assertRaises(ValueError):
            d.assess("knock", "cave", body="ram")
        p.set_state("bo", "dormant", reason="Dreaming")
        with self.assertRaises(ValueError):
            d.assess("knock", "bank", body="ram")

    def test_specific_partners_must_agree_be_present_and_remain_willing(self):
        c, d = self.c, self.d
        c.people.add_person("reed", Person("Bending Reed"), Body("Spirit"), place="bank")
        c.social.propose("duet", "bo", ("bo", "reed"), "Repeat the chime together.")
        d.record("answer", Discovery("Answering reed", "bank", "bo", "Two whistles",
                                     "Wait through a breath for Reed.", compact="duet"))
        c.social.answer("duet", "bo", "accept")
        self.assertFalse(d.assess("answer", "bank", body="bo").possible)
        c.social.answer("duet", "reed", "accept")
        self.assertFalse(d.assess("answer", "cave", body="su").possible)
        self.assertTrue(d.assess("answer", "bank", body="bo").possible)
        c.people.attend("reed", ())
        self.assertFalse(d.assess("answer", "bank", body="bo").possible)
        c.people.attend("reed", ("reed",))
        c.social.answer("duet", "reed", "withdraw")
        self.assertEqual(d.assess("answer", "bank", body="bo").missing_compact, ("duet",))

    def test_malformed_or_forged_history_is_rejected(self):
        c, d = self.c, self.d
        raw = c.dumps()
        with self.assertRaises(ValueError):
            d.record("chime", self.bell)
        with self.assertRaises(KeyError):
            d.record("new", self.bell, parent="new")
        with self.assertRaises(KeyError):
            d.record("new", replace(self.bell, originator="nobody"))
        with self.assertRaises(TypeError):
            d.trial("chime", "bank", success=1, outcome="Two", evidence="Listening")
        with self.assertRaises(TypeError):
            d.assess("chime", "bank", materials="bronze")
        self.assertEqual(c.dumps(), raw)
        d.trial("chime", "bank", success=False, outcome="One", evidence="Listening")
        forged = json.loads(c.dumps())
        forged["events"][-1][-3] = True
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(forged))
