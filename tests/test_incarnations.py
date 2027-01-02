"""A second pair of eyes needs a real body and a paid way to use it."""
from dataclasses import replace
from unittest import TestCase

from living_wuxia import Body, Chronicle, Crop, Installation, Person, Reserve
from living_wuxia.clay_voice import clay_voice
from living_wuxia.grades import grade
from living_wuxia.incarnations import Vessel
from tests.test_renewal_flow import bank


def make(rank=11):
    c = bank(rank, full=True)
    c.reserves.set("yu", "stamina", Reserve(120, 120, 12), reason="Rest")
    c.estates.establish("yard", "yu", "pier", buildings=[Installation("forge", 1, 5, grade=11)])
    c.harvest.reap("ore", Crop("Iron reed", "stems", "pier", "yu", 1, 200,
                               "Grower", "Maker", "yu", "No claim", "Family crop"))
    return c


CLAY = Vessel("puppet", Body("Clay", senses=("sight",)), 4, 3, "Watcher", "Copper",
              "String", "Tin folds", intelligence=4, duties=("watch", "labour", "deliver"))


def build(c, key="clay", design=CLAY):
    return c.incarnations.assemble(key, "yu", design, estate="yard", lot="ore", reason="Fire")


def launch(c, role=CLAY):
    i = c.incarnations
    build(c, design=role)
    i.fuel("clay", "yu", 40, reason="Transfer")
    i.deploy("yu", ("clay",), duration=60, reason="A watch")
    return i


class IncarnationTests(TestCase):
    def replay(self, c):
        new = Chronicle.loads(c.dumps(compact=True))
        self.assertEqual(new.dumps(), c.dumps())
        for k in c.incarnations._shells:
            self.assertEqual(new.incarnations.history(k), c.incarnations.history(k))
        return new

    def test_all_44_shells_and_thirty_rank_caps(self):
        for n in range(1, 45):
            with self.subTest(grade=n):
                c = make(30)
                rank = grade(n).realms[1]
                build(c, design=replace(CLAY, grade=n, rank=rank))
                self.assertEqual(c.energy.profile("clay").amount, 0)
                self.assertEqual(c.methods.profile("clay").rank, rank)
                self.replay(c)
        for r in range(1, 31):
            with self.subTest(rank=r):
                c = make(r)
                build(c, design=replace(CLAY, grade=44, rank=30))
                self.assertEqual(c.energy.profile("clay").rank, r)
                self.assertEqual(c.methods.profile("clay").rank, r)
                self.assertEqual(c.energy.profile("clay").amount, 0)

    def test_empty_core_group_refusal_and_direct_attention(self):
        c = make()
        i = c.incarnations
        build(c)
        build(c, "tin")
        c.people.attend("yu", ("clay",))
        with self.assertRaises(ValueError):
            c.methods.ready("clay", "strike")
        c.people.attend("yu", ("yu",))
        i.fuel("clay", "yu", 40, reason="Charge")
        before = c.dumps()
        with self.assertRaises(ValueError):
            i.deploy("yu", ("clay", "tin"), duration=10, reason="Move")
        self.assertEqual(before, c.dumps())
        i.fuel("tin", "yu", 40, reason="Charge")
        single = i.quote("yu", ("tin",), duration=10)
        group = i.deploy("yu", ("clay", "tin"), duration=10, reason="Move")
        self.assertGreater(group["yu"][1], single["yu"][1]*2)
        with self.assertRaises(ValueError):
            c.people.attend("yu", ("clay", "tin"))
        c.people.attend("yu", ("clay",))
        c.methods.ready("clay", "strike")
        c.advance(10)
        self.assertEqual(c.people.mind("yu").focus, ())
        self.assertEqual(i.get("clay").status, "idle")
        self.replay(c)

    def test_disconnected_watch_is_not_omniscience(self):
        c = make()
        i = launch(c)
        i.order("clay", "yu", "watch", "barge", duration=5, sense="sight", reason="Look")
        c.people.link("clay", False, reason="String snapped")
        c.advance(5)
        i.complete("clay", finding="Three new oars")
        self.assertFalse(c.known("yu"))
        with self.assertRaises(ValueError):
            i.recall("clay", reason="Try")
        c.people.link("clay", True, reason="Repaired")
        c.people.attend("yu", ("clay",))
        i.recall("clay", reason="Inspect the tin")
        self.assertEqual(c.known("yu")[-1].statement, "Three new oars")
        with self.assertRaises(ValueError):
            i.recall("clay", reason="Again")
        self.replay(c)

    def test_awakening_has_a_separate_life_and_no_free_core(self):
        c = make()
        c.tell("yu", "barge", "Hearsay", "A second crew")
        i = launch(c, replace(CLAY, intelligence=5))
        amount = c.energy.profile("clay").amount
        i.awaken("clay", Person("Li"), rank=2, share_memories=False, evidence="She chose a name")
        self.assertEqual(c.energy.profile("clay").amount, amount)
        self.assertEqual(c.progression.get("clay").rank, 2)
        self.assertEqual(c.people.owner("clay"), "clay")
        self.assertFalse(c.known("clay"))
        with self.assertRaises(ValueError):
            i.merge("clay", "yu", reason="This is another life")
        with self.assertRaises(ValueError):
            i.order("clay", "yu", "watch", "boat", duration=5, sense="sight", reason="Demand")
        c.souls.trace("person", "clay", basis="The new person")
        i.damage("clay", 100, part="core", reason="Stonefall")
        i.destroy("clay", reason="Life ended", remains="Fragments")
        self.assertEqual(c.souls.get("person").state, "gone")
        self.assertEqual(c.people.experience("yu").state, "active")
        self.replay(c)

    def test_materials_repair_and_return_only_remaining_energy(self):
        c = make()
        i = launch(c)
        before = c.methods.profile("clay")
        i.damage("clay", 40, part="limbs", reason="Fell from kiln")
        self.assertLess(c.methods.profile("clay").force, before.force)
        c.people.attend("yu", ("clay",))
        with self.assertRaises(ValueError):
            c.methods.ready("clay", "strike")
        c.people.attend("yu", ("yu",))
        i.refit("clay", "yu", lot="ore", estate="yard", reason="New hands", part="limbs")
        self.assertEqual(c.harvest.available("ore"), 198)
        self.assertEqual(c.methods.profile("clay").force, before.force)
        amount = c.energy.profile("yu").amount
        remaining = c.energy.profile("clay").amount
        gain = i.merge("clay", "yu", reason="Rejoin")
        self.assertEqual(gain["qi"], remaining)
        self.assertEqual(c.reserves.get("clay", "qi").amount, 0)
        self.assertEqual(c.energy.profile("yu").amount, amount+remaining)
        self.assertNotIn("clay", c.people._owners)
        self.replay(c)

    def test_wages_require_consent_and_lived_time(self):
        c = make()
        c.people.add_person("bo", Person("Bo"), Body("Human"), place="pier")
        c.markets.fund("bo", 10, "Wages")
        c.social.propose("hire", "bo", ("yu",), "Three shifts")
        c.social.answer("hire", "yu", "accept")
        i = launch(c)
        for _ in range(3):
            i.order("clay", "yu", "labour", "Sort reeds", duration=5,
                    agreement="hire", wage=3, reason="Mill shift")
            with self.assertRaises(ValueError):
                i.complete("clay", finding="No time")
            c.advance(5)
            self.assertEqual(i.complete("clay", finding="Sorted"), 15)
        self.assertEqual(c.markets.balance("bo"), 1)
        self.assertEqual(c.markets.balance("yu"), 9)
        i.refit("clay", "yu", estate="yard", lot="ore", evolve=True, reason="Learned")
        self.assertEqual(i.get("clay").design.intelligence, 5)
        self.replay(c)

    def test_legacy_clay_emissary_reuses_the_original_body(self):
        c = clay_voice()
        c.progression.establish("potter", 1, basis="Clay")
        d = replace(CLAY, body=c.people.body("clay"), rank=1)
        i = c.incarnations
        i.recognise("clay", d, evidence="Recorded after the crossing")
        self.assertEqual(c.forms.vessel("clay").creator, "potter")
        self.assertEqual(c.reserves.get("potter", "breath").amount, 2)
        self.assertNotIn(("clay", "qi"), c.reserves._history)
        self.replay(c)

    def test_delivery_survives_broken_channel_with_no_new_words(self):
        c = make()
        c.people.add_person("bo", Person("Bo"), Body("Human", senses=("hearing",)), place="pier")
        i = launch(c)
        i.order("clay", "yu", "deliver", "warning", duration=2, sense="hearing", recipient="bo",
                message="Do not cross", reason="Read the fired words")
        c.people.link("clay", False, reason="Snapped")
        c.advance(2)
        i.complete("clay", finding="The chime sounded once")
        self.assertEqual(c.known("bo")[-1].statement, "Do not cross")
        self.replay(c)

    def test_anchor_expiry_prevents_an_unpaid_withdrawal(self):
        c = make()
        c.progression.change("yu", "adaptation", basis="Tether", reason="Anchor",
                             functions=("reflection",))
        launch(c, replace(CLAY, anchor="yard"))
        c.last_resort.prepare("yu", "clay", function="reflection", evidence="Anchor")
        c.advance(60)
        with self.assertRaises(ValueError):
            c.last_resort._link("yu", "clay", "reflection")
        self.replay(c)
