"""Separate a personal seat, an inherited seal and the right to spend."""

from unittest import TestCase

from living_wuxia import Body, Chronicle, Institution, Person, Place, new_campaign
from living_wuxia.background import Ambition, Gather, Join
from living_wuxia.panel_ties import faction, family, relationships, sect


def play(c, path):
    for part in path.split():
        way, _, option = part.partition(":")
        c.exploration.go(way, option=option)
        if c.turns.current():
            raise AssertionError(part)


def fields(c, panel):
    return "\n".join(s.title + "\n" + "\n".join(f"{k} · {v}" for k, v in s.rows)
                     for s in panel(c))


class TiePanels(TestCase):
    @classmethod
    def setUpClass(cls):
        c = new_campaign(origin="crown", choices=dict(people="eel", coins=100,
                         standing="merchant", training="adept"), seed=4)
        c.exploration.go("low", seed="kelp")
        play(c, "city streets")
        cls.quay = c.dumps()
        play(c, "bazaar terrace compound rest convene")
        cls.open = c.dumps()

    def replay(self, c):
        raw = c.dumps()
        restored = Chronicle.loads(raw)
        for panel in (family, relationships, sect, faction):
            self.assertEqual(panel(c), panel(restored))
            self.assertNotIn("nation/", fields(c, panel))
        self.assertEqual(c.dumps(), raw)
        self.assertEqual(restored.dumps(), raw)

    def test_home_roll_hides_an_unearned_place_and_other_peoples_plans(self):
        c = new_campaign(origin="crown", choices=dict(standing="sect"), seed=4)
        charter = fields(c, sect)
        self.assertIn("resident", charter)
        self.assertNotIn("disciple", charter)
        house = fields(c, family)
        self.assertIn("Madam Luo", house)
        self.assertIn("Slipfin", house)
        self.assertIn("practice bell", house)
        self.assertNotIn("treasury", house)
        self.assertNotIn("honest appraisal", fields(c, relationships))
        self.replay(c)

    def test_clan_custody_and_appointments_survive_independently(self):
        c = Chronicle.loads(self.open)
        self.assertNotIn("Jade Sluice", fields(c, sect))
        c.exploration.go("found", option="clan=Cloud Ladder")
        play(c, "scout:swift recruit:swift rehearse rehearse mentor:swift promote:swift "
                "transmit:swift transmit:swift rest raise:yard mentor:swift mentor:swift "
                "promote:swift mentor:swift mentor:swift mentor:swift promote:swift")
        t, = c.urban.history()
        pupil = c.people.person(t.prefix + "/swift").name
        before = c.dumps()
        self.assertIn("Ancestral seal · You", fields(c, family))
        self.assertIn("In use · yard", fields(c, sect))
        self.assertIn("Rent review", fields(c, sect))
        self.assertIn("Available treasury", fields(c, sect))
        self.assertEqual(before, c.dumps())
        play(c, "bequeath:swift")
        self.assertIn("Archive custody · " + pupil, fields(c, family))
        self.assertIn("sect master", fields(c, sect))
        play(c, "handover:swift")
        self.assertIn("Ancestral seal · " + pupil, fields(c, family))
        self.assertIn("founder", fields(c, sect))
        for secret in ("sect master", "treasury", "Rent review", "spend"):
            self.assertNotIn(secret, fields(c, sect))
        self.replay(c)

    def test_student_sees_local_facilities_without_gaining_budget_access(self):
        c = Chronicle.loads(self.open)
        play(c, "exchange:cloud exchange:cloud enlist:ember")
        before = c.dumps()
        values = fields(c, sect)
        for public in ("Ember Stair", "outer disciple", "kiln", "Coal Beneath Snow"):
            self.assertIn(public, values)
        self.assertNotIn("treasury", values)
        self.assertNotIn("Jade Sluice", values)
        self.assertEqual(before, c.dumps())
        play(c, "terrace")
        self.assertIn("Ember Stair", fields(c, sect))
        self.assertNotIn("kiln", fields(c, sect))
        play(c, "compound resign:ember")
        self.assertNotIn("Ember Stair", fields(c, sect))
        self.replay(c)

    def test_lantern_oaths_do_not_disclose_a_one_sided_opinion(self):
        c = Chronicle.loads(self.quay)
        play(c, "meet")
        t, = c.urban.history()
        name = c.people.person(t.prefix + "/courier").name
        self.assertNotIn(name, fields(c, relationships))
        play(c, "talk:courier rivalry:courier lendhand:courier wait:1440 lendhand:courier "
                "swear:courier")
        self.assertIn(name, fields(c, relationships))
        self.assertIn("Lantern riddles", fields(c, relationships))
        self.assertIn("Sworn sibling · " + name, fields(c, family))
        self.assertNotIn("friend", fields(c, relationships))
        play(c, "part:courier")
        self.assertNotIn(name, fields(c, family))
        self.assertIn("released", fields(c, relationships))
        self.replay(c)

    def test_holding_and_leaving_a_townhouse(self):
        c = Chronicle.loads(self.quay)
        self.assertNotIn("Courtyard title", fields(c, family))
        play(c, "homes deed quay")
        self.assertIn("Courtyard title", fields(c, family))
        self.replay(c)

    def test_group_formation_hides_other_charters_and_private_reasons(self):
        c = Chronicle()
        c.add_world("sky")
        c.atlas.add_place("yard", Place("sky", "Market"))
        for person in ("mei", "yu", "guest"):
            c.people.add_person(person, Person(person.title()), Body("Human", senses=("hearing",)),
                                place="yard")
        for name in ("Moon", "Secret"):
            c.groups.prepare(name, Institution(name, "Brotherhood", "yard", "Escort caravans",
                                               "Fares", "Porters", "Choose by open ballot"))
        for minute, who, action in (
                (1, "yu", Gather("mei", "Moon", "Join?", "Yu")),
                (2, "mei", Join("yu", "Moon", "accept", "Yes.", "Mei", terms="Join?"))):
            c.background.plan(who, Ambition(who, "yard", "Secret idea", (action,)),
                              first=minute, reason="Private")
        c.intervals.begin("rest", "guest", 3, activity="Rest", limits="Briefly",
                          interrupt_for="Rain")
        c.background.run()
        c.intervals.end("Done")
        c.scenes.pause("guest", "Resting.", location="Market")
        self.assertFalse(faction(c))
        c.scenes.pause("yu", "Done.", location="Market")
        view = fields(c, faction)
        self.assertIn("Moon", view)
        self.assertNotIn("Secret", view)
        self.assertNotIn("Private", view)
        self.replay(c)

    def test_keeper_lists_and_reported_ties_stay_distinct(self):
        c = new_campaign(origin="tern", seed=4)
        c.institutions.found("veil", Institution("Hidden Sect", "sect", c.atlas.position("player"),
                             "Track people", "Fees", "Watchers", "In secret"),
                             founder="aunt", reason="Private", powers=("appoint",))
        c.institutions.grant("veil", "player", "unwitting subject", by="aunt",
                             reason="Secret investigation.")
        c.tell("player", "surname", "Ferry keeper", "The northern branch may be kin.")
        c.lives.pin("player", "Family · Northern branch", "surname", index=0, evidence="rumour")
        c.lives.pin("player", "Sect · Old teacher", "surname", index=0, evidence="reported")
        c.scenes.pause("player", "Listening.", location="Home")
        self.assertNotIn("Hidden Sect", fields(c, sect))
        self.assertIn("Rumour · Ferry keeper", fields(c, family))
        self.assertIn("Old teacher · Reported", fields(c, sect))
        self.replay(c)
