"""A disclosed opening stays in history as the practitioner's circulation changes."""

from unittest import TestCase

from living_wuxia import Chapter, Chronicle, start_world


def school():
    return start_world(seed=814, blueprint={
        "name": "Jin", "age": 612, "people": "human", "rank": 11,
        "method": "White Crane Circulation",
        "contacts": [{"name": "Luo", "age": 637, "rank": 11, "role": "Friend",
                      "history": "Held the gate", "view": "Knows the healer"}]})


def pause(c, body="player"):
    c.scenes.pause(body, "The bell falls silent.", location="Infirmary")


def learn(c, key, name):
    p = c.pathcraft
    p.method(key, "player", name, chapters=(Chapter(11, "Breathe", "Return", "Stumble"),),
             grade=24, tags=("control",), evidence="Unpublished draft", route=key)
    p.trial("player", key, "functional", chapter=11, evidence="Private trial")
    p.practice("player", key, chapter=11, evidence="Steady circulation")


class MethodPanels(TestCase):
    def test_switch_refreshes_display_and_preserves_original_disclosure(self):
        c = school()
        original = c.lives.lines("player")
        self.assertIn("White Crane Circulation", c.panels.render("arts"))
        mark = c.panels.mark()
        learn(c, "loop", "Thread Circle")
        pause(c)
        self.assertIn("White Crane Circulation", c.panels.render("arts"))
        self.assertNotIn("Thread Circle", c.panels.render("arts"))
        c.pathcraft.switch("player", "loop", evidence="Closed return")
        pause(c)
        raw = c.dumps()
        for panel in ("overview", "arts", "cultivation", "character"):
            text = c.panels.render(panel, width=96)
            self.assertIn("Thread Circle (primary, chapter 11)", text)
            if panel != "character":
                self.assertNotIn("White Crane", text)
        self.assertIn("Initial practice  ·  White Crane", c.panels.render("character", width=96))
        self.assertIn("Thread Circle", c.lives.panel("player", classic=True))
        receipt = c.panels.changes(mark).render()
        self.assertIn("Thread Circle", receipt)
        self.assertNotIn("Reading withdrawn", receipt)
        self.assertEqual(c.lives.lines("player"), original)
        self.assertNotIn("Unpublished draft", c.panels.folio())
        self.assertNotIn("Private trial", c.panels.folio())
        self.assertEqual(Chronicle.loads(raw).panels.book(), c.panels.book())
        self.assertEqual(c.dumps(), raw)

    def test_secondary_seals_primary_suspension_recovery_and_release(self):
        c = school()
        learn(c, "loop", "Thread Circle")
        learn(c, "shell", "Iron Sleeve")
        c.pathcraft.switch("player", "loop", auxiliary=("shell",), evidence="Linked")
        pause(c)
        self.assertIn("Iron Sleeve (auxiliary, chapter 11)", c.panels.render("arts", width=96))
        c.progression.influence("mute", "player", "seal", ("shell",), source="Iron bell")
        pause(c)
        self.assertIn("Iron Sleeve (auxiliary, suspended", c.panels.render("arts", width=96))
        c.progression.end("mute", reason="Rang clear")
        c.progression.influence("halt", "player", "seal", ("loop",), source="Silent bell")
        pause(c)
        self.assertEqual(c.panels.render("arts", width=96).count("suspended"), 2)
        c.progression.end("halt", reason="Rang clear")
        pause(c)
        self.assertNotIn("suspended", c.panels.render("arts"))
        c.pathcraft.switch("player", bridge="Unwind", evidence="Quiet breath")
        pause(c)
        again = Chronicle.loads(c.dumps())
        self.assertIn("None active", again.panels.render("arts"))
        self.assertNotIn("White Crane", again.panels.render("arts"))

    def test_other_observers_and_inactive_branches(self):
        c = school()
        learn(c, "loop", "Thread Circle")
        learn(c, "shell", "Hidden Sleeve")
        c.pathcraft.switch("player", "loop", evidence="Closed return")
        c.tell("player", "staff", "Master", "Reed Staff")
        c.lives.pin("player", "Martial Arts", "staff", index=0, evidence="known")
        pause(c)
        self.assertIn("Reed Staff", c.panels.render("arts"))
        self.assertNotIn("Hidden Sleeve", c.panels.folio())
        c.people.attach("player", "double", c.people.body("player"), place=c.atlas.position("player"),
                        reason="A borrowed vessel")
        pause(c, "double")
        self.assertNotIn("Thread Circle", c.panels.render("arts"))
        pause(c, "contact/0")
        self.assertNotIn("Thread Circle", c.panels.folio())
        self.assertNotIn("Thread Circle", c.lives.panel("contact/0"))
