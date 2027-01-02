"""Personal paths and the parts of an art that actually survive a change of circumstances."""
import json
from unittest import TestCase

from living_wuxia import Ability, BloodTransmission, Body, Chronicle, Dao, Gift, dao_scale
from living_wuxia.dao_scale import FAMILIES, RELATIONS, SAVING
from tests.test_energy import ford


def loom():
    c = ford()
    for k in ("thread", "edge", "mend"):
        c.paths.define(k, Dao(k, "Follow a line of tension", "Tie two weights",
                              "An old loom", "There must be a taut thread",
                              parents=("thread", "edge") if k == "mend" else ()))
    return c


def art(c, key, path="thread", **kwargs):
    c.arts.define(key, Ability(key, "Loom", "strike", "Thread", "Separate",
                              "One breath", "One pull", "Leave slack", "Two threads",
                              path=path, **kwargs), costs={"qi": 1})
    for who in ("yu", "bo"):
        c.arts.learn(who, key, evidence="They watched their mother")


def insight(c, name="thread", finding="understood"):
    n = len(c.paths.history("yu", name))
    return c.paths.examine("yu", name, f"Weight {n}", interpretation="The line straightens",
                           conditions="Wet", finding=finding,
                           scope="A silk line" if finding in ("partial", "understood") else "",
                           transfer="A harp" if finding == "understood" else "")


class DaoTests(TestCase):
    def replay(self, c):
        new = Chronicle.loads(c.dumps(compact=True))
        self.assertEqual(c.dumps(), new.dumps())
        self.assertEqual(new.dao.records("yu"), c.dao.records("yu"))
        return new

    def test_all_degrees_with_real_findings(self):
        c = loom()
        art(c, "needle")
        for stage in range(1, 13):
            for degree in range(1, 5):
                insight(c)
                c.dao.advance("yu", "thread", stage, degree=degree, evidence="I heard it")
                self.assertEqual(c.dao.profile("yu", "needle").saving, SAVING[stage])
        self.assertEqual(len(self.replay(c).dao.history("yu", "thread")), 48)
        self.assertEqual(c.progression.get("yu").rank, 11)
        self.assertEqual(c.dao.stage("yu", "mend"), 0)

    def test_repeated_work_is_not_enlightenment(self):
        c = loom()
        for reason in ("mistaken", "clue", "partial"):
            insight(c, finding=reason)
            with self.assertRaises(ValueError):
                c.dao.advance("yu", "thread", 3, evidence="Guess")
        c.dao.advance("yu", "thread", 1, evidence="A first glimpse")
        insight(c)
        c.dao.advance("yu", "thread", 5, evidence="Realisation after fifty years")
        c = self.replay(c)
        with self.assertRaises(ValueError):
            c.dao.advance("yu", "thread", 6, evidence="The same proof")
        c.paths.examine("yu", "thread", "Weight 3", interpretation="The line straightens",
                        conditions="Wet", finding="understood", scope="A silk line",
                        transfer="A harp")
        with self.assertRaises(ValueError):
            c.dao.advance("yu", "thread", 6, evidence="Repeated the old demonstration")
        c.dao.forget("yu", "thread", 0, degree=0, evidence="A lost memory")
        self.assertEqual(self.replay(c).dao.stage("yu", "thread"), 0)

    def test_no_bypass_by_tampering_with_versions_or_evidence(self):
        c = loom()
        self.assertNotEqual(json.loads(c.dumps())["format"], "lw-56")
        insight(c)
        c.dao.advance("yu", "thread", 12, evidence="An ancient answer")
        data = json.loads(c.dumps())
        self.assertEqual(data["format"], "lw-56")
        for k, bad in (("degree", True), ("inquiry", -1), ("evidence", "")):
            altered = json.loads(c.dumps())
            altered["events"][-1][-1][k] = bad
            with self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(altered))
        data["format"] = "lw-55"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))

    def test_contradiction_and_resonance_are_local_to_the_question(self):
        c = loom()
        c.dao.classify("mend", FAMILIES, forms=("composite", "personal"), evidence="Both arts")
        for k in RELATIONS:
            c.dao.relate("thread", "mend", k, context=k, evidence="The loom")
        for k in ("thread", "mend"):
            c.dao.establish("yu", k, 7 if k == "thread" else 4, evidence="The weaver")
        art(c, "knit")
        c.dao.bind("knit", "thread", partner="mend", context="resonance",
                   evidence="A single line holds both ends")
        self.assertFalse(c.dao.resonance("yu", "thread", "mend", context="contradiction"))
        self.assertTrue(c.arts.assess("knit", "yu").possible)
        self.assertEqual(c.dao.profile("yu", "knit").saving, SAVING[4])
        c.dao.revise("yu", "mend", compatibility=-2, evidence="The strings snapped")
        self.assertFalse(self.replay(c).arts.assess("knit", "yu").possible)

    def test_opposition_is_not_inherited_from_a_name_or_class(self):
        c = loom()
        for k, who, n in (("thread", "yu", 9), ("edge", "bo", 5)):
            c.dao.establish(who, k, n, evidence="High training")
            art(c, k, k)
            c.dao.bind(k, k, context="a taut line", evidence="Same target")
        self.assertEqual(c.dao.edge("yu", "thread", "bo", "edge"), 0)
        c.dao.relate("edge", "thread", "restraint", context="a taut line", evidence="The cut")
        self.assertEqual(self.replay(c).dao.edge("yu", "thread", "bo", "edge"), 3)
        self.assertEqual(c.dao.edge("bo", "edge", "yu", "thread"), -3)

    def test_aptitude_heart_and_compatibility_change_the_actual_question(self):
        c = loom()
        c.dao.establish("yu", "thread", 0, heart=5, conviction="Shelter travellers",
                        sensitivity=2, affinity=1, compatibility=-3, evidence="My practice")
        def frame(focus, key):
            return c.dao.test(key, "yu", "thread", key, focus=focus, scale="Taut rope",
                              stake="The crossing", danger="Fall", partial="A slip",
                              difficulty=12, obstacle="Ice")
        for focus, threshold in (("interpret", 11), ("notice", 10), ("conviction", 9),
                                 ("express", 14)):
            self.assertEqual(frame(focus, focus).odds.threshold, threshold)
        c.dao.revise("yu", "thread", demon="The passengers I lost", evidence="The flood")
        self.assertEqual(frame("conviction", "later").odds.threshold, 12)
        self.assertEqual(self.replay(c).dao.get("yu", "thread").heart, 5)

    def test_acquired_characteristics_and_soul_have_different_vessels(self):
        c = loom()
        c.dao.establish("yu", "thread", 8, soul=4, evidence="My first loom")
        c.people.attach("yu", "other", Body("Vessel"), place="pier", reason="Another vessel")
        c.dao.develop("yu", "thread", "Ear", kind="embodiment", degree=4, sense="tension",
                      effect="Hear each string", evidence="A new ear")
        c.dao.develop("yu", "thread", "Thread soul", kind="soul", degree=4, trait="echo",
                      effect="Remember the echo", evidence="Long practice")
        self.assertIn("echo", c.dao.traits("other"))
        self.assertNotIn("tension", c.dao.senses("other"))
        art(c, "cut", senses=("tension",), traits=("echo",))
        self.assertTrue(c.arts.assess("cut", "yu").possible)
        c.dao.disable("yu", "thread", "Ear", evidence="Shattered")
        self.assertFalse(c.arts.assess("cut", "yu").possible)
        c.dao.disable("yu", "thread", "Ear", disabled=False, evidence="Healed")
        c.dao.revise("yu", "thread", soul=2, evidence="The echo faded")
        self.assertFalse(self.replay(c).arts.assess("cut", "yu").possible)

    def test_manifestation_tracks_actual_working_and_seal(self):
        c = loom()
        c.dao.establish("yu", "thread", 7, intent=6, evidence="A storm")
        art(c, "palace", establishes=("cover",))
        art(c, "cut")
        c.dao.bind("cut", "thread", minimums=(("Loom", 3),), evidence="Three shuttles")
        c.arts.invoke("hall", "palace", "yu", target="Pier", result="Threads", duration=5)
        for n in (2, 3):
            c.dao.develop("yu", "thread", "Loom", kind="manifestation", degree=n,
                          working="hall", effect="Return the shuttles", evidence="New chamber")
            self.assertEqual(c.arts.assess("cut", "yu").possible, n == 3)
        c.progression.influence("silence", "yu", "seal", ("thread",), source="Ice", duration=1)
        self.assertFalse(c.arts.assess("cut", "yu").possible)
        self.assertNotIn("cover", c.arts.laws("pier"))
        c.advance(1)
        self.assertTrue(c.arts.assess("cut", "yu").possible)
        c.advance(4)
        self.assertFalse(self.replay(c).arts.assess("cut", "yu").possible)

    def test_domination_dismisses_only_its_target(self):
        c = loom()
        art(c, "net")
        for who in ("yu", "bo"):
            c.dao.establish(who, "thread", 9, authority=7, evidence="A storm")
            c.arts.invoke(who, "net", who, target="Pier", result="Cover", duration=3)
        c.dao.suppress("bo", "yu", "thread", 4, evidence="A foreign knot")
        c.progression.influence("shut", "bo", "seal", ("thread",), source="Ice", duration=1)
        self.assertEqual(c.dao.pressure("yu", "thread"), 0)
        c.advance(1)
        self.assertEqual(c.dao.pressure("yu", "thread"), 4)
        with self.assertRaises(ValueError):
            c.dao.dismiss("bo", "yu", evidence="Take control")
        c.dao.suppress("bo", "yu", "thread", 5, evidence="Follow the thread")
        c.dao.dismiss("bo", "yu", evidence="Unwind the net")
        self.assertFalse(self.replay(c).arts.active("yu"))
        self.assertTrue(c.arts.active("bo"))

    def test_bloodline_transmits_an_observation_only_if_expressed(self):
        for dormant in ("", "Seal"):
            c = loom()
            c.dao.establish("yu", "thread", 6, evidence="Spin the thread")
            trait = Gift("Silk eye", "Bloodline", "Spider", "Eye", "See silk", "Follow it",
                         "Light", "Learn", dormant=dormant, expressions=("web",))
            c.gifts.grant("silk", "yu", trait, reason="Spun")
            child = BloodTransmission("second", "yu", "silk", trait)
            c.lineages.record("bo", ("yu",), reason="Roll", blood=(child,))
            if dormant:
                with self.assertRaises(ValueError):
                    c.dao.inherit("bo", "thread", gift="second", meaning="The weave")
            else:
                clue = c.dao.inherit("bo", "thread", gift="second", meaning="The weave")
                self.assertEqual(clue.finding, "clue")
            self.assertEqual(self.replay(c).dao.stage("bo", "thread"), 0)

    def test_rebirth_uses_only_a_retained_memory(self):
        from tests.test_other_life import cross, threshold
        c = threshold()
        c.paths.define("rain", Dao("Rain", "Fall", "Gather drops", "A storm", "Shelter"))
        c.dao.establish("prior", "rain", 7, evidence="Prior life")
        cross(c)
        with self.assertRaises(ValueError):
            c.dao.inherit("local", "rain", memory=1, meaning="Lost")
        clue = c.dao.inherit("local", "rain", memory=0, meaning="Look at each drop")
        self.assertIn("leaking", clue.observation)
        with self.assertRaises(ValueError):
            self.replay(c).dao.inherit("local", "rain", memory=0, meaning="Same")

    def test_bounds_do_not_leave_failed_events(self):
        c = loom()
        for params in (dict(stage=13), dict(stage=3, intent=10), dict(stage=5, heart=5),
                       dict(stage=-1), dict(stage=True), dict(stage=1, affinity=4)):
            before = c.dumps()
            with self.assertRaises(ValueError):
                c.dao.establish("yu", "thread", **params, evidence="A claim")
            self.assertEqual(c.dumps(), before)
        for invalid in (True, 31, -1):
            with self.assertRaises(ValueError):
                dao_scale(invalid)
