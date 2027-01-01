"""A pause can change what the GM recalls without changing what anybody did."""

from contextlib import redirect_stderr, redirect_stdout
from fractions import Fraction
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from living_wuxia import Archive, Body, Chronicle, Clause, Person, Place, Step, new_campaign, open_book
from living_wuxia.__main__ import main
from living_wuxia.crooked_hinge import bargain, crooked_hinge
from living_wuxia.moth_rice import moth_rice
from living_wuxia.oven_snow import HAND, QUESTION, oven_snow
from living_wuxia.pine_pass import ASCENT, before_ascent, pine_pass
from living_wuxia.turns import Say


def cli(*args):
    buf = StringIO()
    with patch("sys.argv", ["living_wuxia", *map(str, args)]), redirect_stdout(buf), redirect_stderr(buf):
        main()
    return buf.getvalue()


def hall():
    c = Chronicle()
    c.add_world("valley", reading=500)
    c.add_world("cave", parent="valley", rate=4)
    for site, world in (("hall", "valley"), ("other", "valley"), ("inside", "cave")):
        c.atlas.add_place(site, Place(world, "The Hall"))
    for who in ("guest", "guide", "stranger"):
        c.people.add_person(who, Person(who), Body("Human", senses=("sight", "hearing")), place="hall")
    c.scenes.pause("guest", "The first gong.", location="Hall")
    return c


def hail(c, who="guide", subject="gate", text="Back before the lamps.", show=True):
    c.scenes.say(f"spoken/{len(c._journal)}", who, subject, text, source="Han", to=("guest",))
    c.scenes.pause("guest", "Beside the gate.", location="Hall", last=subject,
                   company=((who, "Han"),) if show else ())


class ContinuityTests(TestCase):
    def reload(self, c):
        raw = c.dumps()
        result = Chronicle.loads(raw)
        self.assertEqual(raw, result.dumps())
        self.assertEqual(c.continuity.player(), result.continuity.player())
        return result

    def test_private_brief_and_viewpoint_never_blend(self):
        c = oven_snow()
        raw = c.dumps()
        focus = ("sketch", "coat", "cake")
        packet = c.continuity.keeper(*focus)
        self.assertEqual(packet.player, c.continuity.player(*focus, limit=4))
        self.assertEqual([a.actor for a in packet.cast], ["nan"])
        private, public = packet.render(), packet.player.render()
        for text in (HAND, "red coat belongs to a delivery runner", "Bring Ah Yu", "missing visitor"):
            self.assertIn(text, private)
            self.assertNotIn(text, public)
        for text in (QUESTION, "A red coat going down", "hot cake by six"):
            self.assertIn(text, public)
        self.assertNotIn("sleeping whale", private)
        self.assertEqual(c.dumps(), raw)
        self.assertEqual(self.reload(c).continuity.keeper(*focus).render(), private)

    def test_counteroffer_never_satisfies_a_condition(self):
        c = crooked_hinge()
        bargain(c, agree=False)
        c.scenes.pause("worker", "Gou waits.", location="Gate", last="hinge")
        keeper = c.continuity.keeper("wages", "reason", cast=("owner",))
        self.assertIn("Terms declined", keeper.render())
        self.assertIn("birthday", keeper.render())
        self.assertNotIn("birthday", keeper.player.render())
        self.assertNotIn("roof tile", keeper.player.render())
        self.assertIn("Six till noon", keeper.player.render())
        self.assertIn("Five, and I make tea.", keeper.player.render())
        with self.assertRaises(ValueError):
            c.directions.ready("job")

    def test_authority_depends_on_the_exact_branch_and_even_same_minute_changes(self):
        c = pine_pass()
        first = c.continuity.keeper()
        branch = self.reload(c)
        with self.assertRaises(ValueError):
            branch.continuity.reply(first, "accept", "Not here.")
        c.continuity.remember("pattern")
        with self.assertRaises(ValueError):
            c.continuity.reply(first, "accept", "Old terms.")
        review = c.continuity.keeper()
        c.continuity.reply(review, "ask", "Whose wedding?")
        with self.assertRaises(ValueError):
            c.continuity.reply(review, "accept", "Duplicate.")
        self.assertEqual(c.continuity.player().work.request, "asked")
        c.requests.clarify("My sister's.")
        frame = c.continuity.keeper()
        with self.assertRaises(ValueError):
            c.continuity.continue_turn(frame)
        c.continuity.reply(frame, "decline", "I need the marks untouched.")
        self.assertEqual(c.now, 10)
        c.continuity.continue_turn(c.continuity.keeper())
        self.assertEqual(c.now, 23)
        self.assertFalse(c.training.get("prints").completed)
        self.reload(c)

    def test_submit_a_fresh_spoken_step_once(self):
        c = hall()
        start = c.continuity.keeper()
        words = "  Wait for the boy.  "
        action = dict(key="gate", words="A private worry", limits="Words only.",
                      steps=(Step(Clause("quote", words, listener="guide"), Say("child", "Guest")),))
        c.continuity.play(start, **action)
        with self.assertRaises(ValueError):
            c.continuity.play(start, **action)
        self.assertEqual([a.statement for a in c.known("guide")], [words])
        self.assertNotIn("private worry", c.continuity.player().render())
        self.assertFalse(c.known("stranger"))
        self.reload(c)

    def test_timer_crosses_guard_travel_arrival_and_final_endpoint(self):
        for delay in (Fraction(1, 2), 1, 2, 5, 12, 13):
            with self.subTest(delay=delay):
                c = pine_pass()
                c.continuity.remember("rubbing", after=delay)
                current = self.reload(c)
                stop = current.requests.turn("accept", "For the wedding only.", advance=True)
                self.assertIn("Reminder · rubbing", stop.render())
                self.assertEqual(current.now, 10 + delay)
                self.assertEqual(current.markets.balance("qiu"), 6)
                self.assertEqual(current.continuity.player().work.goods, (("Camellia pill", 3),))
                c = self.reload(current)
                if delay < 13:
                    self.assertTrue(c.turns.current())
                    self.assertNotIn("Reminder · rubbing", c.requests.play_on().render())
                self.assertFalse(c.turns.current())
                self.assertEqual((c.now, len(c.turns.history(ASCENT))), (23, 5))
                self.assertEqual(c.training.get("prints").completed, ("impression",))
                self.assertEqual(c.markets.balance("qiu"), 6)
                self.reload(c)

    def test_real_invitation_precedes_reminder_in_same_minute(self):
        c = before_ascent()
        c.scenes.pause("qiu", "At the counter.", location="Shop")
        c.continuity.remember("guard", after=10)
        stop = c.turns.play(ASCENT)
        self.assertNotIn("Reminder", stop.render())
        self.assertEqual(c.continuity.player().work.request, "reply")
        self.assertEqual(c.now, 10)
        stop = c.requests.turn("decline", "No.", advance=True)
        self.assertIn("Reminder · guard", stop.render())
        self.assertEqual(c.now, 10)
        c = self.reload(c)
        self.assertEqual(c.requests.play_on().clock, "06:23")

    def test_old_watch_and_multiple_alarms(self):
        c = moth_rice()
        for key in ("seed", "dusk", "retired"):
            c.continuity.remember(key, after=5)
        c.continuity.dismiss("retired")
        stop = c.requests.turn("decline", "The seed stays.", advance=True)
        self.assertEqual(stop.clock, "06:35")
        self.assertEqual(stop.render().count("Reminder ·"), 2)
        self.assertNotIn("retired", stop.render())
        c = self.reload(c)
        self.assertEqual(len(c.continuity.threads(include_closed=True)), 3)
        self.assertEqual(c.requests.play_on().clock, "07:00")

    def test_reminder_uses_the_original_world_even_when_its_rate_changes(self):
        c = hall()
        c.continuity.remember("return", after=5)
        c.advance(1)
        c.atlas.locate("guest", "inside", reason="Entered the fast cave.")
        c.change_rate("valley", 2, "The season quickens.")
        c.intervals.begin("listen", "guest", 36, activity="Listen.", limits="Be quiet.",
                          interrupt_for="The bell.")
        c.scenes.pause("guest", "Listening.", location="Inside")
        self.assertIn("Reminder · return", c.requests.play_on().render())
        self.assertEqual((c.now, c.reading("valley"), c.reading("cave")), (3, 505, 20))
        c = self.reload(c)
        c.requests.play_on()
        self.assertEqual(c.reading("cave"), 36)

    def test_old_receipt_conflicting_new_report_and_close_without_erasure(self):
        c = hall()
        c.tell("guest", "ford", "Runner", "The ford is dry.")
        c.tell("guest", "ford", "Witness", "The water reaches the bridge.")
        c.establish("ford", "The runner was paid to lie.")
        c.scenes.pause("guest", "You listen.", location="Gate")
        c.continuity.remember("crossing", subject="ford", index=0)
        c = self.reload(c)
        note = c.continuity.player("unrelated").render()
        self.assertIn("The ford is dry", note)
        self.assertIn("Later · Witness", note)
        self.assertNotIn("paid to lie", note)
        c.continuity.dismiss("crossing")
        self.assertFalse(c.continuity.threads())
        self.assertEqual(len(c.continuity.player("ford").memory.entries), 2)
        self.assertEqual(c.fact("ford"), "The runner was paid to lie.")

    def test_follow_up_requires_the_right_speaker_and_reuses_the_old_subject(self):
        c = hall()
        hail(c)
        c.continuity.remember("the lamps")
        hail(c, who="stranger", subject="road")
        raw = c.dumps()
        with self.assertRaises(ValueError):
            c.continuity.revisit("the lamps", "Tell me more.")
        self.assertEqual(c.dumps(), raw)
        hail(c, subject="road")
        words = "  About those lamps…  "
        c.continuity.revisit("the lamps", words)
        c = self.reload(c)
        self.assertEqual(c.known("guide", "gate")[-1].statement, words)
        self.assertFalse(c.known("stranger", "gate"))
        self.assertEqual(c.now, 0)

    def test_anonymous_voice_cannot_select_a_listener_or_leak_to_another_player(self):
        c = hall()
        hail(c, show=False)
        self.assertIsNone(c.continuity.remember("who", after=2).speaker)
        hail(c)
        with self.assertRaises(ValueError):
            c.continuity.revisit("who", "Which lamp?")
        c.scenes.pause("stranger", "Alone.", location="Hall")
        self.assertFalse(c.continuity.threads())
        self.assertIsNone(c.continuity._delay("stranger"))
        self.assertNotIn("lamps", c.continuity.player().render())
        with self.assertRaises(ValueError):
            c.continuity.dismiss("who")
        c.continuity.remember("who")
        self.reload(c)

    def test_a_place_name_does_not_establish_a_visit(self):
        c = hall()
        c.advance(1)
        c.atlas.locate("guest", "other", reason="Across the valley.")
        c.scenes.pause("guest", "Another gong.", location="Hall")
        self.assertIsNone(c.continuity.player().previous_visit)
        c.advance(1)
        c.atlas.locate("guest", "hall", reason="Return.")
        c.scenes.pause("guest", "Doors open.", location="Hall")
        self.assertEqual(self.reload(c).continuity.player().previous_visit.moment, "The first gong.")

    def test_invalid_or_forged_threads_are_rejected(self):
        c = pine_pass()
        c.continuity.remember("ash", after=2)
        raw = c.dumps()
        for key, args in (("ash", {}), ("zero", {"after": 0}), ("blind", {"subject": "secret"}),
                          ("double", {"index": True, "subject": "plum"}), ("bad", {"index": 2})):
            with self.assertRaises(ValueError):
                c.continuity.remember(key, **args)
            self.assertEqual(raw, c.dumps())
        with self.assertRaises(ValueError):
            c.continuity.revisit("ash", "Yes.")
        c.requests.turn("decline", "No.", advance=True)
        data = json.loads(c.dumps())
        self.assertEqual(data["format"], "lw-46")
        with self.assertRaises(ValueError):
            Chronicle.loads(c.dumps().replace("lw-46", "lw-45"))
        for event in data["events"]:
            if event[0] == "continuity":
                corrupt = json.loads(c.dumps())
                corrupt["events"][data["events"].index(event)][2] = "lin"
                with self.assertRaises(ValueError):
                    Chronicle.loads(json.dumps(corrupt))

    def test_cli_and_archive_resume_exactly_the_same_scene(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            old, new = root / "one.json", root / "two.json"
            old.write_text(oven_snow().dumps())
            view = cli("--remember", old, "--thread", "supper", "--subject", "cake",
                       "--after", 50, "--save", new)
            self.assertIn("hot cake", view)
            self.assertNotIn("missing visitor", view)
            raw = new.read_text()
            book = Archive(root / "snow.db", "Snow", rules="Scale IX")
            checkpoint = book.start(Chronicle.loads(raw), handover="The folded sketch.")
            rules = Path(__file__).resolve().parents[1] / "rules"
            book.transfer_book(checkpoint, root / "album", rules_dir=rules)
            public = cli("--resume", root / "album", "--context", "--subject", "sketch")
            self.assertIn("hot cake", public)
            self.assertEqual(public.count(QUESTION), 1)
            self.assertNotIn("missing visitor", public)
            self.assertIn("missing visitor", cli("--resume", new, "--keeper", "--actor", "nan"))
            self.assertEqual(open_book(root / "album", rules_dir=rules).session().dumps(), raw)
            with self.assertRaises(SystemExit):
                cli("--resume", new, "--context", "--actor", "nan")
            with self.assertRaises(SystemExit):
                cli("--remember", new, "--thread", "bake", "--save", old)
            self.assertEqual(old.read_text(), oven_snow().dumps())
            self.assertEqual(new.read_text(), raw)
