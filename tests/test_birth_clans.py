"""A descent, a working household, a reading licence and a school seat are distinct."""

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from living_wuxia import Archive, Chronicle, new_campaign, new_draft, verify_campaign
from living_wuxia.birth_clans import CLAN, FORM, INNER, MANUAL, OUTER, PARENT
from living_wuxia.origin_peoples import KIN


def birth(**choices):
    return new_campaign(origin="sky", seed=4, choices={"birth": "cultivation-clan",
                                                        "gender": "Male", "age": 15, **choices})


class BirthClanTests(TestCase):
    def test_first_lesson_matches_each_districts_manual_and_teacher(self):
        names, questions, covers = set(), set(), set()
        for origin in ("quince", "basin", "crown", "roof", "tables", "grove"):
            with self.subTest(origin=origin):
                c = birth(origin=origin)
                art = c.martial.teaching(FORM).art
                text = c.legacies.get(MANUAL).legacy
                scene = c.scenes.resume()
                self.assertIn(art.name, scene.moment)
                self.assertEqual(text.name, art.name)
                self.assertEqual(c.institutions.get(CLAN).teaching, art.name)
                self.assertTrue(c.people.practice(PARENT, art.name).teaching)
                self.assertEqual(c.scenes.addressed().body, PARENT)
                self.assertTrue(scene.last.statement.endswith("?"))
                self.assertIsNone(c.martial.mastery("player", FORM))
                self.assertEqual(Chronicle.loads(c.dumps()).scenes.resume(), scene)
                names.add(art.name)
                covers.add(text.preservation)
                questions.add(scene.last.statement.split(", ", 1)[1])
        self.assertEqual((len(names), len(questions), len(covers)), (6, 6, 6))

    def test_three_constraints_leave_other_draws_and_hidden_talents_alone(self):
        control = new_campaign(origin="sky", choices={"age": 15, "gender": "Male"}, seed=4)
        c = birth()
        facts = c.lives.current("player")
        self.assertEqual({r.field for r in c.lives.history("player") if r.table is None},
                         {"age", "gender", "birth"})
        for key, value in control.lives.current("player").items():
            self.assertEqual(facts[key], value)
        self.assertEqual(c.now, 0)
        self.assertEqual(c.scenes.addressed().body, PARENT)
        self.assertEqual(c.lineages.ancestors("player"), {PARENT: 1})
        self.assertEqual(c.lineages.descendants(PARENT), {"player": 1})
        self.assertFalse(c.lineages.descent("player").born)
        self.assertEqual(c.households.kin(CLAN, "player")[0].relation, "birth parent")
        self.assertEqual(c.people.person("player").households, ("hearth", CLAN))
        self.assertEqual(c.people.body(PARENT).form, c.people.body("player").form)
        self.assertGreaterEqual(c.longevity.exposure(PARENT).age - 15, KIN[facts["people"]].adult)
        self.assertGreater(c.progression.get(PARENT).rank, 0)
        self.assertEqual(c.organisations.report(CLAN).direct, int(facts["clan_size"]))
        self.assertEqual(c.markets.balance("player"), int(facts["coins"]))
        self.assertTrue(c.institutions.has(CLAN, "player", "consult the birth register"))
        for power in ("appoint", "teach", "spend"):
            self.assertFalse(c.institutions.has(CLAN, "player", power))
        self.assertFalse(c.households.can_act(CLAN, "ancestral seal", "player"))
        self.assertIn(facts["clan"], c.panels.render("family", width=96))
        self.assertIn(facts["clan"], c.panels.render("sect", width=96))
        self.assertIn("Untested", c.panels.render("overview"))
        self.assertEqual(verify_campaign(c.dumps()).stop, "scene")

    def test_licence_survives_study_without_conferring_the_rest_or_mastery(self):
        c = birth(people="human", standing="merchant", clan="Grey Fox Clan", clan_size=291)
        self.assertEqual(c.martial.mastery(PARENT, FORM), "Skilled")
        self.assertFalse(c.legacies.glimpses(MANUAL, "player"))
        before = c.dumps()
        with self.assertRaisesRegex(ValueError, "access"):
            c.legacies.study(MANUAL, "player", INNER, sense="sight", observation="A second knot.")
        self.assertEqual(c.dumps(), before)
        c.legacies.study(MANUAL, "player", OUTER, sense="sight", observation="Two red cords.")
        c.legacies.access(MANUAL, "player", OUTER, granted=False, by=PARENT,
                          reason="The family has sent the leaf for rebinding.")
        c.scenes.pause("player", "The text has gone to the binder.", location="Home")
        copy = Chronicle.loads(c.dumps())
        self.assertEqual(copy.dumps(), c.dumps())
        self.assertIsNone(copy.martial.mastery("player", FORM))
        self.assertEqual(copy.legacies.glimpses(MANUAL, "player")[0].observation, "Two red cords.")
        self.assertNotIn("Reading licence", copy.panels.render("family"))
        self.assertEqual(copy.lineages.ancestors("player"), {PARENT: 1})

    def test_a_reply_reaches_the_parent_once_and_does_not_accept_a_lesson(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "kin.db"
            archive = Archive(path, "Weights", rules="IX")
            point = archive.start(birth())
            words = "Who made those cords?"
            result = archive.play(point, "ask", "speak", words=words)
            retry = Archive(path, "Weights", rules="IX").play(point, "ask", "speak", words=words)
            self.assertTrue(retry.repeated)
            self.assertEqual(result.point, retry.point)
            c = retry.point.session()
            self.assertEqual(sum(a.statement == words for a in c.known(PARENT)), 1)
            self.assertFalse(c.legacies.glimpses(MANUAL, "player"))
            self.assertEqual(c.training.get("foundation").spent, 0)

    def test_even_a_family_of_two_is_counted_once_and_a_large_clan_stays_sparse(self):
        for size in (2, 3, 7500):
            with self.subTest(size=size):
                c = birth(clan_size=size)
                report = c.organisations.report(CLAN)
                self.assertEqual(report.direct, size)
                self.assertEqual(len(report.named), min(3, size))
                self.assertTrue(all(g.station == "region" for g in report.groups))
                self.assertEqual(Chronicle.loads(c.dumps()).organisations.report(CLAN), report)
        with self.assertRaises(ValueError):
            new_draft(origin="sky", choices={"birth": "cultivation-clan", "clan_size": 1})

    def test_founding_on_distant_grounds_does_not_move_the_clan_there(self):
        c = birth(age=22, founding="ruined-sect", school="Cedar Gate")
        self.assertEqual(c.atlas.position(PARENT), "home")
        self.assertEqual(c.atlas.position("player"), "beyond")
        self.assertEqual(c.organisations.report("founding").named, {"player"})
        self.assertFalse(c.institutions.has(CLAN, "player", "appoint"))
        self.assertTrue(c.institutions.has("founding", "player", "appoint"))
        self.assertNotIn("Reading licence", c.panels.render("family"))
        school = c.panels.render("sect", width=96)
        self.assertIn("Cedar Gate", school)
        self.assertIn("Supported places open", school)
        self.assertIn("East roof", school)
        self.assertEqual(school, Chronicle.loads(c.dumps()).panels.render("sect", width=96))
