"""A created place can outlive a founder and keep a political history of its own."""

from dataclasses import replace
from fractions import Fraction
import json
import unittest

from living_wuxia import Body, Chronicle, Claim, Community, Passage, Person, Place
from living_wuxia.gates import Gate
from living_wuxia.harvest import Crop, Store
from living_wuxia.interiors import Habitat, Interior


class InteriorTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("coast")
        c.add_world("lake", 2, parent="coast", reading=40)
        c.add_world("well", 3, parent="lake")
        c.atlas.add_place("jetty", Place("coast", "The sea landing"))
        c.atlas.add_place("marsh", Place("lake", "Lotus marsh"))
        c.atlas.add_place("hut", Place("lake", "Reed hut", parent="marsh"))
        c.atlas.add_place("pool", Place("well", "Bottom of the well"))
        c.people.add_community("court", Community("Assembly of nine", places=("hut",)),
                               reason="Nine keepers share the flood keys.")
        c.atlas.set_claim("lotus", Claim("marsh", "court", "Harvest the roots"),
                          reason="Grant of the first assembly")
        for key in ("first", "heir"):
            c.people.add_person(key, Person(key), Body("Human"), place="jetty")
        c.people.add_person("reed", Person("Reed", homes=("hut",)), Body("Spirit"), place="hut")
        self.i = c.interiors
        self.start = self.i.found("lake", Interior(
            "marsh", "A ring of dry reed", "Pulse of the first keeper",
            will="Return all floodwater to the marsh", reach="Ripples in the roots",
            spirits=["reed"], governments=["court"], dependencies=["Winter rain"],
            contingency="Two local days on stored warmth",
        ), founder="first", reason="A lifetime cutting relief channels")

    def test_local_history_is_private_across_rates_and_absence(self):
        c = self.c
        c.tell("first", "marsh", "Last map", "The hut stands alone.")
        c.people.set_state("first", "dormant", reason="Retreat")
        self.assertEqual(c.people.bodies_in("coast"), {"first", "heir"})
        c.advance(Fraction(3, 2))
        effects = ["A second school needs chalk."]
        school = self.i.record("lake", "hut", "The assembly opens a school.",
                               cause="The children petitioned.", effects=effects)
        effects.clear()
        c.change_rate("lake", Fraction(1, 3), "Wheel slows")
        c.advance(3)
        repair = self.i.revise("lake", replace(school.profile, strain="Chalk in the reeds"),
                               reason="Roofed the new classroom")
        self.assertEqual((school.when, school.local), (Fraction(3, 2), 43))
        self.assertEqual((repair.when, repair.local), (Fraction(9, 2), 44))
        self.assertEqual(school.effects, ("A second school needs chalk.",))
        self.assertFalse(self.start.profile.strain)
        self.assertEqual(c.people.experience("reed").active, 4)
        self.assertEqual(c.known("first")[0].statement, "The hut stands alone.")
        self.assertFalse(c.known("reed"))
        restored = Chronicle.loads(c.dumps())
        self.assertEqual(restored.interiors.history("lake"), (self.start, school, repair))
        self.assertEqual(restored.dumps(), c.dumps())

    def test_host_death_release_and_succession_leave_local_authorities_in_place(self):
        c = self.c
        c.social.propose("reign", "heir", ("reed",), "Let me appoint the council.")
        c.social.answer("reign", "reed", "decline")
        c.people.set_state("first", "ended", reason="Old age")
        self.assertEqual(c.people.bodies_in("coast"), {"heir"})
        c.advance(30)
        self.assertEqual(self.i.get("lake"), self.start)
        free = self.i.release("lake", support="A furnace under the hut", reason="Loosened key")
        self.assertEqual((free.host, free.status, free.local), ("", "released", 100))
        self.assertEqual(free.profile.dependencies, ("Winter rain",))
        self.assertTrue(self.i.active("lake"))
        with self.assertRaises(ValueError):
            self.i.release("lake", support="Again", reason="Repeated release")
        c.advance(6)
        entry = self.i.entrust("lake", "heir", access="A key fits the furnace.",
                               claim="First keeper's will", consent="Reed refuses to swear.",
                               support="Tended furnace", dependencies=(),
                               reason="The heir can bear the heat.")
        self.assertEqual((entry.founder, entry.host, entry.status), ("first", "heir", "held"))
        self.assertEqual(entry.profile.governments, ("court",))
        self.assertEqual(entry.profile.spirits, ("reed",))
        self.assertFalse(entry.profile.dependencies)
        self.assertEqual(c.atlas.claims("marsh")["lotus"].holder, "court")
        self.assertFalse(c.social.agreed("reign"))
        self.assertFalse(c.known("heir"))
        before = c.dumps()
        with self.assertRaises(ValueError):
            self.i.entrust("lake", "first", access="Key", claim="Birth", consent="Unknown",
                          support="Pulse", reason="The founder has died")
        self.assertEqual(c.dumps(), before)
        self.assertEqual(Chronicle.loads(before).interiors.get("lake"), entry)

    def test_linked_changes_keep_separate_skies_and_never_copy_people(self):
        c = self.c
        self.i.found("well", Interior("pool", "A drop", "Stone"), founder="reed",
                     reason="Reed grew a separate world beneath the roots")
        c.advance(5)
        left, right = self.i.union("lake", "well", here="Admits spray", there="Sheds spray",
                                   reason="Two hollow roots meet")
        self.assertEqual((left.local, right.local, left.when, right.when), (50, 30, 5, 5))
        self.assertEqual((left.related, right.related), ("well", "lake"))
        self.assertEqual(right.host, "reed")
        self.assertEqual(c.atlas.position("reed"), "hut")
        self.assertFalse(c.people.present("pool"))
        before = c.dumps()
        with self.assertRaises(ValueError):
            self.i.union("well", "lake", here="Again", there="Again", reason="Duplicate")
        with self.assertRaises(ValueError):
            self.i.divide("lake", "lake", here="A", there="B", reason="Same world")
        self.assertEqual(c.dumps(), before)
        c.advance(2)
        dry, wet = self.i.divide("lake", "well", here="Can no longer admit spray",
                                 there="The well keeps the mist", reason="The root dries")
        self.assertEqual((dry.local, wet.local), (54, 42))
        self.assertEqual(left.profile.boundary, "Admits spray")
        self.assertEqual(wet.profile.boundary, "The well keeps the mist")
        local = self.i.record("lake", "marsh", "New dock", cause="Changed tide")
        self.assertFalse(local.related)
        copy = Chronicle.loads(c.dumps())
        self.assertEqual(copy.dumps(), c.dumps())
        self.assertEqual(copy.interiors.history("well"), self.i.history("well"))

    def test_a_lamp_can_give_light_without_heat_or_a_law_of_return(self):
        c = self.c
        pool = Habitat(conditions=["light", "pond"], laws=["return"], occupants=["eggs"],
                       cycle="The root spirit eats silt and stirs the water.")
        site = self.i.habitat("marsh", pool, reason="Winter lamp")
        self.i.habitat("jetty", Habitat(conditions=["light", "heat", "return"]),
                       reason="A hot lamp in a returning tide")
        needs = ("light", "heat")
        check = self.i.assess("marsh", needs=needs, laws=["return"])
        self.assertEqual(check.missing, ("heat",))
        self.assertEqual(check.occupants, ("eggs",))
        self.assertEqual(self.i.assess("hut", needs=needs).missing, needs)
        self.assertEqual(self.i.assess("jetty", needs=needs, laws=["return"]).missing_laws,
                         ("return",))
        self.assertTrue(self.i.active("coast"))
        c.advance(30)
        warm = self.i.habitat("marsh", replace(pool, conditions=needs), reason="Second lamp")
        self.assertFalse(self.i.assess("marsh", needs=needs, laws=["return"]).missing)
        self.assertEqual(warm.local, 100)
        self.assertEqual(Chronicle.loads(c.dumps()).interiors.habitat_history("marsh"),
                         (site, warm))

    def test_irreversible_loss_requires_resolving_bodies_first(self):
        c = self.c
        c.people.attach("first", "image", Body("Mouthpiece"), place="marsh", reason="A voice")
        c.people.link("image", False, reason="The answering thread has snapped.")
        self.assertEqual(c.people.bodies_in("lake"), {"reed", "image"})
        self.assertEqual(c.people.bodies_in("coast"), {"first", "heir"})
        c.link("last", Passage("lake", "coast"))
        c.gates.open("last", Gate("hut", "jetty", ("body", "cargo")), reason="Last boat")
        c.harvest.reap("roots", Crop("Lotus", "basket", "hut", "reed", 1, 3, "Reed",
                                     "Reed", "court", "Boat fare", "Last picker"))
        end = dict(survivors=["Reed"], losses=["Hut", "Furnace"],
                   effects=["Silt in the jetty"], reason="The hoop shatters")
        before = c.dumps()
        with self.assertRaises(ValueError):
            self.i.destroy("lake", **end)
        self.assertEqual(c.dumps(), before)
        c.gates.cross("last", "reed", anchor="A reed raft", exit_plan="Remain at sea",
                      reason="Evacuated on the last boat")
        self.assertEqual(c.people.bodies_in("lake"), {"image"})
        with self.assertRaises(ValueError):
            self.i.destroy("lake", **end)
        c.people.lose_body("image", reason="Lost in the flood")
        with self.assertRaises(ValueError):
            self.i.destroy("lake", **dict(end, losses=["Reed"]))
        closed = self.i.destroy("lake", **end)
        self.assertEqual((closed.status, closed.survivors), ("destroyed", ("Reed",)))
        self.assertFalse(self.i.active("lake"))
        self.assertIsNone(c.gates.preview("last", "cargo"))
        self.assertEqual(c.harvest.available("roots"), 0)
        self.assertEqual(c.harvest.lot("roots").quantity, 3)
        self.assertFalse(c.known("first"))
        self.i.found("well", Interior("pool", "A cork", "Stone"), founder="reed",
                     reason="Brought safely through")
        before = c.dumps()
        for operation in (
            lambda: self.i.found("lake", closed.profile, founder="first", reason="Reset"),
            lambda: self.i.record("lake", "hut", "Return", cause="Forgotten"),
            lambda: self.i.assess("marsh", needs=["heat"]),
            lambda: self.i.habitat("hut", Habitat(), reason="Rebuilt"),
            lambda: c.harvest.set_store("cellar", Store("hut", "Cool"), reason="Empty"),
            lambda: self.i.union("well", "lake", here="Mist", there="Water", reason="Lost"),
            lambda: self.i.destroy("lake", **end),
        ):
            with self.assertRaises(ValueError):
                operation()
            self.assertEqual(c.dumps(), before)
        self.assertEqual(Chronicle.loads(before).interiors.get("lake"), closed)

    def test_bad_sites_identities_and_forged_journals_are_rejected(self):
        c = self.c
        profile = self.start.profile
        raw = c.dumps()
        for changes, error in ((dict(arrival="jetty"), ValueError),
                               (dict(spirits=("court",)), KeyError),
                               (dict(governments=("reed",)), KeyError)):
            with self.assertRaises(error):
                self.i.revise("lake", replace(profile, **changes), reason="False")
        with self.assertRaises(ValueError):
            self.i.found("well", replace(profile, arrival="pool"), founder="first",
                         reason="A council with no local seat")
        with self.assertRaises(ValueError):
            self.i.record("lake", "jetty", "New school", cause="Wrong shore")
        with self.assertRaises(TypeError):
            self.i.record("lake", "hut", "New school", cause="Flood", effects="Typo")
        save = json.loads(raw)
        self.assertEqual(save["format"], "lw-8")
        for event in (["interior", "forget", "lake"],
                      ["interior", "record", "lake", "pool", "School", "Flood", []]):
            with self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(dict(save, events=save["events"] + [event])))
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(dict(save, format="lw-7")))
        self.assertEqual(c.dumps(), raw)
