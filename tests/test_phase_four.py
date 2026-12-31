"""The example scene and journal boundary, including earlier editions."""

from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from living_wuxia import Body, Chronicle, Person
from living_wuxia.__main__ import beans_demo, example, oar_demo, painting_demo, save_new, summer_demo
from living_wuxia.examples import reed_sky
from living_wuxia.kiln import kiln_yard
from living_wuxia.summer import little_summer


class PhaseFourTests(unittest.TestCase):
    def run_scene(self, scene):
        text = StringIO()
        with TemporaryDirectory() as folder:
            path = Path(folder) / "journal.json"
            with redirect_stdout(text):
                c = scene()
                save_new(c, path)
            with self.assertRaises(FileExistsError):
                save_new(c, path)
            saved = path.read_text(encoding="utf-8")
        self.assertEqual(json.loads(saved)["format"], "lw-4")
        self.assertEqual(saved, c.dumps())
        return text.getvalue(), Chronicle.loads(saved)

    def test_earlier_formats_preserved_until_the_first_new_event(self):
        for version, session in enumerate((example(), reed_sky(), kiln_yard()), start=1):
            raw = session.dumps()
            self.assertEqual(json.loads(raw)["format"], f"lw-{version}")
            old = Chronicle.loads(raw)
            self.assertEqual(old.dumps(), raw)
        old.social.record("maker", "apprentice", "teaching", "Ask for a demonstration",
                          reason="A new kiln")
        self.assertEqual(json.loads(old.dumps())["format"], "lw-4")
        self.assertEqual(Chronicle.loads(old.dumps()).dumps(), old.dumps())

    def test_empty_chair_after_quick_cleaning_and_again_before_the_jeweller_arrives(self):
        text, c = self.run_scene(summer_demo)
        self.assertIn("24 hours", text)
        self.assertNotIn("sketch", text)
        self.assertFalse(c.known("guest", "sketch"))
        self.assertFalse(c.calendar.known("guest", "anniversary"))
        self.assertEqual(c.calendar.known("guest", "clasps")[0].source, "Nan")
        self.assertEqual(c.atlas.plan("summer", "shop", observer="guest").arrival, 8290)
        c.advance(5)
        c.calendar.finish("cleaning", reason="Wind cleared the flue")
        self.assertEqual(c.services.quote("floor").blocked_by, ("cold",))
        self.assertFalse(c.services.quote("display").possible)
        self.assertTrue(c.services.quote("inkstone").possible)
        c.advance(1435)
        quote = c.services.quote("display")
        self.assertTrue(quote.scheduled)
        self.assertFalse(quote.attending)
        c.atlas.travel("diao", c.atlas.plan("shop", "summer").legs[0])
        self.assertTrue(c.services.quote("display").possible)
        self.assertEqual(c.dumps(), Chronicle.loads(c.dumps()).dumps())

    def test_only_line_ends_are_visible_before_turn_four(self):
        text, c = self.run_scene(painting_demo)
        self.assertIn("black hook", text)
        self.assertNotIn("auction bell", text)
        self.assertEqual(c.folds.view("paper").next_painter, "guest")
        c.folds.draw("paper", "guest", "A reindeer", ("a curl", "a fork"))
        c.folds.draw("paper", "reader", "An open book", ("a slash", "a dot"))
        self.assertFalse(c.folds.view("paper").drawings)
        c.folds.draw("paper", "nan", "A snowstorm")
        self.assertIn("auction bell", c.folds.view("paper").drawings[0][1])

    def test_saving_a_sealed_choice_does_not_resolve_the_guest_move(self):
        text, c = self.run_scene(beans_demo)
        self.assertNotIn("stake", text)
        self.assertFalse(c.games.beans("cups").reveals)
        self.assertEqual(c.games.choose("cups", "guest", "boat", 1).scores, (3, 0))

    def test_unlit_lamp_does_not_reveal_reason_or_choose_a_volunteer(self):
        text, c = self.run_scene(oar_demo)
        self.assertNotIn("rescuers", text)
        self.assertNotIn("rescuers", repr(c.known("guest")))
        self.assertIn("rescuers", c.fact("jar"))
        self.assertEqual(c.culture.rite("dawn").missing, ("oil",))
        self.assertFalse(c.social.agreed("watch"))
        self.assertFalse(c.social.answers("watch"))
        self.assertEqual(c.services.quote("noodles", 4).total, 12)
        self.assertEqual(c.culture.circle("oar", "rope duty"), {"lu"})

    def test_all_fourth_phase_families_require_a_current_journal(self):
        c = little_summer()
        c.games.start_beans("test", "guest", "father")
        c.folds.start("story", "summer", "The market", ["nan", "guest"])
        data = json.loads(c.dumps())
        families = {"fold", "game", "social", "service", "culture", "routine"}
        original = [e for e in data["events"] if e[0] not in families]
        for family in families:
            event = next(e for e in data["events"] if e[0] == family)
            with self.subTest(family=family), self.assertRaises(ValueError) as caught:
                Chronicle.loads(json.dumps({"format": "lw-3", "events": original + [event]}))
            self.assertIn("later journal version", str(caught.exception.__cause__))

    def test_an_ended_witness_cannot_receive_or_spread_new_accounts(self):
        c = little_summer()
        first = c.social.observe("sketch", "guest", "Shutter", "A drawing.")
        c.people.set_state("guest", "ended", reason="No surviving mind")
        saved = c.dumps()
        for attempt in (
            lambda: c.social.observe("sketch", "guest", "Window", "I saw another."),
            lambda: c.social.relay("sketch", "guest", "master", "Hello", source="Visitor",
                                   previous=first),
            lambda: c.social.relay("sketch", "nan", "guest", "Hello", source="Nan", previous=0),
            lambda: c.social.confide("another", "nan", "guest", "Keep it", source="Nan",
                                     understood="Keep it close"),
            lambda: c.culture.learn("guest", "brush", "Nan", "Do ask first."),
            lambda: c.culture.introduce("guest", "nan", "home", "Hua", source="Nan"),
            lambda: c.calendar.remember("guest", "anniversary", 120, source="Nan"),
        ):
            with self.assertRaises(ValueError):
                attempt()
            self.assertEqual(c.dumps(), saved)
        self.assertEqual(len(c.known("guest", "sketch")), 1)
        c.culture.assign("regulars", "memorial", "guest", active=True, reason="A friend's wish")
        self.assertIn("guest", c.culture.circle("regulars", "memorial"))

    def test_copied_memory_is_traceable_and_does_not_pass_personal_permission(self):
        for share in (False, True):
            c = little_summer()
            c.culture.introduce("diao", "nan", "home", "Little Brush", source="Nan",
                                permitted=True)
            c.people.attach("diao", "clay", Body("Clay"), place="shop", reason="A new helper")
            c.advance(20)
            c.people.separate("clay", Person("Lin"), share_memories=share,
                              reason="An independent voice")
            copy = Chronicle.loads(c.dumps())
            self.assertEqual(copy.dumps(), c.dumps())
            k, s = copy.culture, copy.social
            self.assertEqual(len(copy.known("clay", "sketch")), int(share))
            if not share:
                self.assertFalse(k.addresses("clay", "nan", "home"))
                self.assertIsNone(s.first_outside("sketch"))
                continue
            self.assertIsNone(k.addresses("clay", "nan", "home")[0].permitted)
            self.assertTrue(k.addresses("diao", "nan", "home")[0].permitted)
            first = s.first_outside("sketch")
            self.assertEqual((first.observer, first.previous, first.when), ("clay", 0, 20))
            s.relay("sketch", "clay", "master", "A question about a clasp",
                    previous=1, source="Lin")
            self.assertEqual(copy.known("master", "sketch")[0].source, "Lin")
            self.assertEqual(Chronicle.loads(copy.dumps()).dumps(), copy.dumps())
