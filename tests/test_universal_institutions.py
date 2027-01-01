"""What a starting appointment actually permits before and after a save."""

from unittest import TestCase

from living_wuxia import Chronicle, Crop, Service, Stage
from living_wuxia.birth_clans import CLAN, INNER, MANUAL, OUTER
from living_wuxia.ruined_grounds import begin_repair
from living_wuxia.universal import start_world


def world(**choices):
    return start_world(seed="branch", blueprint=dict(age=20, people="human", **choices))


class OriginInstitutionTests(TestCase):
    def test_two_institutions_one_primary_no_gift_of_skill_or_money(self):
        c = world(clan=dict(kind="cultivation", name="Golden Finch Clan", members=3_000_000,
                            access="closed", treasury=84, teacher="Qi Shan", relatives=[]),
                  sect=dict(kind="disciple", members=2, role="library attendant", duty="Bind copies.",
                            access="full", treasury=7, powers=["copy"], rank=2, art=dict(
                                name="Third Sound", purpose="Find hidden cracks.", force="Tap.",
                                movement="Use a level stroke.", drill="Find the cracked bowl.",
                                strength="Identifies shallow faults.", limitation="Requires quiet.")))
        self.assertEqual(c.organisations.primary("player"), "sect")
        self.assertEqual(c.organisations.report(CLAN).direct, 3_000_000)
        self.assertEqual(c.organisations.report(CLAN).named, {"player", CLAN + "/teacher"})
        self.assertEqual(c.organisations.report("sect").direct, 2)
        self.assertEqual(c.markets.balance(CLAN), 84)
        self.assertEqual(c.markets.balance("sect"), 7)
        self.assertFalse(c.institutions.has(CLAN, "player", "spend"))
        self.assertTrue(c.institutions.has("sect", "player", "copy"))
        self.assertEqual(c.institutions.roles("sect", "player")[0].duties, ("Bind copies.",))
        self.assertEqual(c.people.person(CLAN + "/teacher").name, "Qi Shan")
        self.assertEqual(c.progression.get("sect/teacher").rank, 2)
        self.assertTrue(c.people.practice("sect/teacher", "Third Sound").teaching)
        self.assertEqual(c.martial.teaching("sect/form").art.limitation, "Requires quiet.")
        self.assertFalse(c.legacies.admitted(MANUAL, "player", OUTER))
        self.assertTrue(c.legacies.admitted("sect/manual", "player", INNER))
        self.assertIn("Bind copies.", c.panels.render("sect", width=96))
        self.assertIn("Reading licence", c.panels.render("sect", width=96))
        c.institutions.grant("sect", "player", "hidden auditor", by="sect/teacher",
                             reason="An internal proposal awaiting notification.")
        c.scenes.pause("player", "The instructor goes to fetch a bowl.", location="Home")
        self.assertNotIn("hidden auditor", c.panels.render("sect", width=96))
        c.legacies.study("sect/manual", "player", INNER, sense="sight",
                         observation="The striker is padded on just one side.")
        c.scenes.pause("player", "The instructor puts down a bowl.", location="Home")
        restored = Chronicle.loads(c.dumps())
        self.assertEqual(restored.dumps(), c.dumps())
        self.assertIsNone(restored.martial.mastery("player", "sect/form"))
        self.assertEqual(len(restored.legacies.glimpses("sect/manual", "player")), 1)

    def test_birth_register_recognises_parents_without_conferring_teacher_powers(self):
        c = world(family=dict(kind="birth", members=[dict(role="parent", rank=0)]),
                  clan=dict(kind="cultivation", members=3, treasury=0))
        self.assertEqual(c.markets.balance(CLAN), 0)
        self.assertEqual(c.organisations.report(CLAN).named, {"parent", "player", CLAN + "/teacher"})
        self.assertTrue(c.households.kin_history(CLAN, "parent", "player", "birth parent"))
        self.assertFalse(c.institutions.has(CLAN, "parent", "teach"))
        self.assertEqual(c.progression.get("parent").rank, 0)
        self.assertIn(CLAN, c.people.person("parent").households)
        self.assertEqual(Chronicle.loads(c.dumps()).organisations.report(CLAN).direct, 3)
        orphan = world(family=dict(kind="orphan"), clan=dict(kind="cultivation"))
        self.assertTrue(orphan.households.kin_history(CLAN, "parent", "player", "birth parent"))
        self.assertNotIn("parent", orphan.institutions.members(CLAN))
        with self.assertRaises(ValueError):
            world(family=dict(kind="orphan"), clan=dict(relatives=["parent"]))

    def test_free_ground_and_occupied_history_are_different(self):
        c = world(sect=dict(kind="founder", grounds="open"))
        self.assertEqual(c.institutions.members("founding"), {"player"})
        self.assertEqual(c.admissions.vacancies("founding/intake"), 0)
        self.assertIn("Supported places open", c.panels.render("sect", width=96))
        self.assertNotIn("East roof", c.panels.render("sect", width=96))
        self.assertEqual(c.surveys.history("beyond")[0].state.purpose, "Open practice court.")
        with self.assertRaises(KeyError):
            c.districts.site("founding/roof")

        c = world(clan=dict(kind="cultivation"), sect=dict(
            kind="founder", name="Second Cloud Sect", previous="First Cloud Sect",
            trace="A new broom stands beside the collapsed gate.", grounds="ruined", members=0))
        self.assertEqual(c.atlas.position("player"), "beyond")
        self.assertEqual(c.organisations.primary("player"), "founding")
        self.assertEqual(c.organisations.report("founding").direct, 1)
        self.assertEqual(c.legacies.place(MANUAL), "home")
        self.assertIn("First Cloud Sect", c.surveys.history("beyond")[0].state.purpose)
        self.assertIn("broom", c.surveys.history("beyond")[0].state.traces)
        self.assertIn("Second Cloud Sect", c.panels.render("sect", width=96))
        c.harvest.reap("oak", Crop("Oak", "beam", "beyond", "player", 1, 2, "Salvage",
                                   "Player", "player", "None", "The district released the timber."))
        c.services.set("rafters", Service("beyond", "Prop up the east bay."),
                       reason="A salvage crew has volunteered.")
        begin_repair(c, Stage("Brace the roof", "rafters", "Check the joints.", 30,
                              (("oak", 2),)), by="player")
        self.assertEqual(c.harvest.available("oak"), 0)
        self.assertEqual(len(c.districts.history("founding/roof")), 1)

    def test_no_private_office_or_clan_roll_follows_a_crossing_onto_panels(self):
        c = world(arrival="transmigrated", family=dict(name="Three Plum Household"),
                  clan=dict(name="Dark River Clan"), sect=dict(name="Bone Library Sect"))
        self.assertIn("player", c.institutions.members("sect"))
        for key in ("sect", "family", "faction"):
            panel = c.panels.render(key, width=96)
            for name in ("Dark River Clan", "Bone Library Sect", "Three Plum Household",
                         "consult roll", "Reading licence"):
                self.assertNotIn(name, panel)

    def test_incompatible_requests_are_rejected(self):
        for choices in (dict(clan=dict(kind="none", role="heir")),
                        dict(clan=dict(kind="cultivation", rank=0)),
                        dict(clan=dict(members=1)), dict(sect=dict(access="anything")),
                        dict(sect=dict(kind="founder", members=3)),
                        dict(sect=dict(kind="founder", grounds="open", previous="Lost Sect")),
                        dict(sect=dict(kind="disciple", art={"name": "No drill"})),
                        dict(sect=dict(kind="disciple", treasury=True))):
            with self.subTest(choices=choices), self.assertRaises(ValueError):
                world(**choices)
