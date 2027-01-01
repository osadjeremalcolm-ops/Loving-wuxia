"""Live personal evidence and the limits of what a scorecard can disclose."""

import unittest

from living_wuxia import Ability, Art, Body, Chronicle, Person, Place, Terms, new_campaign
from living_wuxia.gatherings import Cast
from living_wuxia.panel_practice import arts, competition, cultivation, professions
from living_wuxia.pine_pass import pine_pass
from living_wuxia.willow_courier import willow_courier


def yard():
    c = Chronicle()
    c.add_world("sky")
    c.atlas.add_place("square", Place("sky", "The yard"))
    for who in ("player", "rival", "judge", "visitor"):
        c.people.add_person(who, Person("Hidden " + who), Body("Human"), place="square")
    return c


def pause(c, who="player"):
    c.scenes.pause(who, "The bell rings.", location="The yard")


def district(path):
    c = new_campaign(origin="crown", choices=dict(people="eel", training="adept",
                     coins=100, standing="merchant"), seed=4)
    c.exploration.go("low", seed="kelp")
    travel(c, "city streets bazaar terrace " + path)
    return c


def travel(c, path):
    for step in path.split():
        way, _, option = step.partition(":")
        c.exploration.go(way, option=option)
        assert not c.turns.current(), c.scenes.inspect()


class PracticeViews(unittest.TestCase):
    def view(self, c, fn):
        raw = c.dumps()
        rows = fn(c)
        self.assertEqual(c.dumps(), raw)
        self.assertEqual(rows, fn(Chronicle.loads(raw)))
        text = " ".join(repr(section) for section in rows)
        self.assertNotIn("Hidden", text)
        self.assertNotIn("nation/", text)
        return text

    def test_disclosed_roots_and_the_limits_of_an_opening(self):
        c = willow_courier()
        c.scenes.pause("yan", "At the ferry.", location="Willowwake")
        text = self.view(c, cultivation)
        self.assertIn("Tested · Wen · Water", text)
        self.assertNotIn("second tide", text)
        self.assertIn("Swallow Step", self.view(c, arts))
        self.assertIn("Seal reading", self.view(c, professions))
        c = new_campaign(seed=4)
        self.assertIn("Untested", self.view(c, cultivation))
        c.advance(3)
        c.training.record("foundation", "Hidden test", spent=3,
                          conditions="Hidden correction", completed=("settle",))
        c.training.begin("another", "player", "Hidden ambition", steps=("Hidden prerequisite",))
        pause(c)
        text = self.view(c, cultivation)
        self.assertIn("▰▱▱ 1/3", text)
        self.assertIn("Shift", text)

    def test_moving_practice_needs_a_completed_step(self):
        c = pine_pass()
        text = self.view(c, cultivation)
        self.assertIn("opening stride", text)
        self.assertIn("4 min", text)
        self.assertNotIn("guard", text)
        c.requests.turn("decline", "Please leave it.", advance=True)
        self.assertIn("guard", self.view(c, cultivation))

    def test_registering_a_form_does_not_teach_it(self):
        c = yard()
        c.martial.teach("reed", Art("Reed", "Brace", "Turn", "Shift", "Follow the pull",
                                    "Close guard", "Needs a wall"), origin="Hidden lineage")
        c.martial.demonstrate("rival", "reed", "Hidden feat", level="Expert")
        c.arts.define("dew", Ability("Dew", "Hidden teacher", "Raise a mist", "Path", "Fog",
                                      "One breath", "Until sunrise", "Wind", "Keep moving"))
        pause(c)
        self.assertFalse(arts(c))
        c.martial.demonstrate("player", "reed", "Hidden flaw")
        pause(c)
        self.assertIn("Undemonstrated", self.view(c, arts))
        self.assertNotIn("Needs a wall", self.view(c, arts))
        c.martial.demonstrate("player", "reed", "Hidden witness", level="Novice")
        c.arts.learn("player", "dew", evidence="Hidden note")
        pause(c)
        text = self.view(c, arts)
        for s in ("Novice", "Follow the pull", "Needs a wall", "One breath"):
            self.assertIn(s, text)
        c.arts.retire("player", "dew", reason="Hidden reason")
        pause(c)
        self.assertNotIn("Dew", self.view(c, arts))

    def test_wandering_defender_and_clan_teaching_are_distinct(self):
        c = district("compound rest convene exchange:cloud")
        self.assertIn("Undemonstrated", self.view(c, arts))
        travel(c, "exchange:cloud found:clan rehearse rehearse")
        text = self.view(c, arts)
        for s in ("Passing Cloud", "Novice", "Threading the Mooring Ring", "Familiar"):
            self.assertIn(s, text)
        self.assertNotIn("Jade Lock", text)
        self.assertNotIn("Coal Beneath Snow", text)

    def test_a_failed_sample_is_not_a_qualification(self):
        c = district("guild apprentice")
        text = self.view(c, professions)
        self.assertIn("Watch the demonstration", text)
        self.assertNotIn("Wait until the shine", text)
        travel(c, "observe assist prove:ink")
        text = self.view(c, professions)
        self.assertIn("fails inspection", text)
        self.assertIn("90 min", text)
        self.assertNotIn("Reliable", text)
        travel(c, "prove:wait")
        text = self.view(c, professions)
        self.assertIn("120 min", text)
        self.assertIn("Qualified for paid orders", text)
        self.assertIn("Small sheets", text)

    def test_only_reveals_change_the_rival_score(self):
        c = yard()
        c.games.start_beans("deal", "rival", "player")
        pause(c)
        before = self.view(c, competition)
        c.games.choose("deal", "rival", "rain", 1)
        pause(c)
        self.assertEqual(before, self.view(c, competition))
        c.games.choose("deal", "player", "market", 2)
        pause(c)
        self.assertIn("('Your score', '3')", self.view(c, competition))
        c.games.choose("deal", "player", "boat", 1)
        pause(c)
        self.assertIn("choice is sealed", self.view(c, competition))
        pause(c, "visitor")
        self.assertFalse(competition(c))

    def test_sleeves_tie_and_eaves_turn_order(self):
        c = yard()
        c.gatherings.start("rings", "square", ("rival",), ("player",), qi=False)
        c.games.start_eaves("roofs", ("player", "judge", "visitor"), "player")
        pause(c)
        self.assertIn("Cast 1 of 3", self.view(c, competition))
        c.games.call("roofs", "player", 1)
        for _ in range(9):
            c.gatherings.beat("rings", Cast("rival", 1), Cast("player", 2))
        pause(c)
        text = self.view(c, competition)
        self.assertIn("Share honours", text)
        self.assertIn("Call a different roof", text)
        c.gatherings.tie("rings", decider=True, agreed=("rival", "player"))
        pause(c)
        self.assertIn("first button only", self.view(c, competition))

    def test_bout_participants_only_and_no_private_ruling(self):
        c = yard()
        c.bouts.challenge("duel", "rival", "player", Terms(
            "square", "Spring duel", "First touch", "Blunt spears", "Thrust to face",
            "Bruises", "Tea", "judge", limit=2))
        pause(c)
        self.assertFalse(competition(c))
        for who in ("rival", "player"):
            c.bouts.answer("duel", who, "accept")
        c.bouts.start("duel", position="Hidden footing")
        c.bouts.exchange("duel", "interval", "Hidden comparison")
        c.bouts.exchange("duel", "pause", "Hidden distress")
        pause(c)
        text = self.view(c, competition)
        for word in ("First touch", "Thrust to face", "1 of 2", "judge to resume"):
            self.assertIn(word, text)
        c.bouts.exchange("duel", "ruling", "Hidden reason", actor="player")
        pause(c)
        self.assertIn("Won", self.view(c, competition))
        c.scenes.pause("player", "The cloth falls.", location="Yard",
                       company=(("rival", "The red sash"),))
        self.assertIn("The red sash", self.view(c, competition))
        pause(c, "visitor")
        self.assertFalse(competition(c))
