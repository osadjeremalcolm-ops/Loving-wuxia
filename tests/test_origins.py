"""Package XVI. Draw, review, enter and change the outcome of an ordinary morning."""

from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from living_wuxia import (Buy, CharacterDraft, Chronicle, Clause, OriginDraft, Step, Travel,
                          TurnAttempt, new_campaign, new_draft)
from living_wuxia.origin_houses import STANDINGS
from living_wuxia.origin_peoples import KIN
from living_wuxia.origin_regions import REGIONS
from living_wuxia.origin_rolls import MORNINGS, ROLLS
from living_wuxia.starting_arts import TABLES


class OriginDrawTests(unittest.TestCase):
    def test_default_keeps_the_old_start_and_the_new_draw_has_a_named_frame(self):
        self.assertIs(type(new_draft()), CharacterDraft)
        self.assertEqual(new_campaign(seed=8).dumps(), new_campaign(origin="tern", seed=8).dumps())
        self.assertIsInstance(new_draft(choices={"standing": "sect"}), OriginDraft)
        d = new_draft(origin="sky")
        bins = (("quince", 1100), ("basin", 720), ("crown", 1400),
                ("roof", 1200), ("tables", 960), ("grove", 760))
        self.assertEqual(d.options("origin"), bins)
        self.assertEqual(d.draw("origin", ticket=1821).value, "crown")
        self.assertEqual(d.options("people"), (("human", 600), ("eel", 800)))
        d.draw("people", ticket=601)
        self.assertEqual(dict(d.options("standing"))["noble"], 23)
        c = d.fill(seed=11).start()
        self.assertEqual(dict(c.population.current("spring-roll", "people").groups),
                         {"human": 600, "eel": 800})
        self.assertEqual(dict(c.population.current("spring-roll", "standing").groups)["noble"], 38)
        self.assertEqual(dict(c.population.current("spring-roll", "households").groups)["eel/noble"], 23)

    def test_condition_on_the_whole_concept_before_drawing_anything_else(self):
        d = OriginDraft(choices=dict(people="eel", standing="noble", training="teacher"))
        self.assertEqual(d.options("origin"), (("crown", 23), ("grove", 1)))
        self.assertEqual(d.options("age")[0][0], "30")
        self.assertEqual(d.draw("origin", ticket=24).value, "grove")
        self.assertEqual(d.fill(seed=1).facts()["people"], "eel")
        rare = OriginDraft(choices=dict(age=260))
        self.assertEqual(rare.options("origin"), (("roof", 80), ("grove", 440)))
        self.assertEqual(rare.fill(seed=2).facts()["people"], "sapling")
        for choices in (dict(people="ember", origin="quince"), dict(age=13, training="adept"),
                        dict(people="sapling", age=39, training="teacher"), dict(age=-1),
                        dict(coins=True), dict(morning="storm"), dict(origin="lost"),
                        dict(standing="ruler"), dict(age=261), dict(quality="unknown")):
            with self.subTest(choices=choices), self.assertRaises(ValueError):
                OriginDraft(choices=choices)

    def test_late_fixed_fox_narrows_original_tickets_and_children_reopen(self):
        d = OriginDraft()
        d.draw("origin", ticket=1)
        d.choose("people", "fox")
        d.fill(seed=7)
        before = d.dumps()
        self.assertEqual(d.reroll_ranges("origin"), (("quince", 1, 400), ("basin", 1101, 1220)))
        for ticket in (0, 401, 1100, 1221, 1821, True):
            with self.assertRaises(ValueError):
                d.reroll("origin", reason="Try the wells.", ticket=ticket)
            self.assertEqual(d.dumps(), before)
        with patch("living_wuxia.origins.randbelow", return_value=519) as random:
            row = d.reroll("origin", reason="Another district, same fox.")
            random.assert_called_once_with(520)
        self.assertEqual((row.value, row.ticket), ("basin", 1220))
        self.assertIn("household", row.invalidated)
        self.assertIn("address", row.invalidated)
        self.assertIn("morning", row.invalidated)
        self.assertTrue({"people", "appearance", "age", "training", *TABLES} <= d.facts().keys())
        saved = CharacterDraft.loads(d.dumps())
        self.assertIsInstance(saved, OriginDraft)
        self.assertEqual(saved.dumps(), d.dumps())
        self.assertEqual(saved.fill(seed=7).start().atlas.place("district").name, "Seven Wells")

    def test_late_teacher_and_fixed_age_constrain_rerolls(self):
        d = OriginDraft(choices=dict(origin="tables"))
        d.draw("people", ticket=1)
        d.choose("age", 30)
        d.choose("training", "teacher")
        self.assertEqual(d.reroll_ranges("people"), (("human", 1, 180),))
        d = OriginDraft(choices=dict(people="crane"))
        d.draw("age", ticket=sum(n for _, n in d.options("age")))
        d.choose("training", "teacher")
        with self.assertRaises(ValueError):
            d.reroll("age", ticket=1, reason="Younger.")
        self.assertEqual(d.reroll_ranges("age")[0][0], "36")

    def test_invalid_draws_and_changed_journals_leave_the_draft_unentered(self):
        d = OriginDraft()
        before = d.dumps()
        for field in ("people", "work", "age", "coins", "standing", "training"):
            with self.assertRaises(ValueError):
                d.draw(field)
        with self.assertRaises(ValueError):
            d.fill(seed=7, tickets={"morning": 5})
        self.assertEqual(d.dumps(), before)
        d.fill(seed=7)
        data = json.loads(d.dumps())
        next(e for e in data["events"] if e[:2] == ["life", "weigh"])[4][0][1] += 1
        with self.assertRaises(ValueError):
            CharacterDraft.loads(json.dumps(data))
        c = d.start()
        with self.assertRaises(ValueError):
            d.start()
        with self.assertRaises(ValueError):
            CharacterDraft.loads(c.dumps())

    def test_personal_instructions_and_private_draws_do_not_leak(self):
        p = dict(name="Pale Reed", age=18, people="eel", household="House of Mirrors",
                 appearance="A crescent behind one gill.", work="copying old maps",
                 quality="Primordial", ambition="Find the missing stones.")
        d = OriginDraft(choices=p, concept="Secret heir")
        d.draw("root", weights={"Chaos": 1}, basis="Only this heir")
        d.fill(seed="peer")
        other = OriginDraft(choices={"origin": "basin"}).fill(seed="peer")
        for k in set(TABLES) - {"root", "quality"}:
            self.assertEqual(d.facts()[k], other.facts()[k])
        view = d.preview()
        c = CharacterDraft.loads(d.dumps()).start()
        view += c.scenes.inspect() + c.lives.panel("player") + c.lives.panel("player", classic=True)
        for secret in ("Secret heir", "Only this heir", "Chaos", "Primordial"):
            self.assertNotIn(secret, view)
        self.assertIn("Untested", view)
        self.assertIn("House of Mirrors", view)
        self.assertEqual(c.roots.root("player").grade, "Primordial")
        self.assertEqual(c.roots.root("player").affinities, ("Chaos",))
        self.assertEqual(c.people.body("player").traits[0], p["appearance"])


class RegionalPlayTests(unittest.TestCase):
    def test_every_supported_origin_form_and_standing_opens_for_a_real_reply(self):
        count = 0
        questions = set()
        stages = ("untrained", "initiate", "practitioner", "teacher", "adept")
        for origin, kinds in ROLLS.items():
            region = REGIONS[origin]
            for kind in kinds:
                for i, role in enumerate(STANDINGS):
                    with self.subTest(origin=origin, kind=kind, role=role):
                        p = dict(standing=role, people=kind, training=stages[i], age=45)
                        c = new_campaign(origin=origin, choices=p, seed=count)
                        self.assertEqual(c.people.person("player").languages, (region.language,))
                        self.assertEqual(c.atlas.position("player"), "home")
                        self.assertEqual(c.people.body("player").form, KIN[kind].name)
                        self.assertEqual(c.progression.get("player").rank, max(0, i - 1))
                        self.assertEqual(c.now, 0)
                        self.assertIn(region.name, c.scenes.inspect())
                        self.assertIn(region.habitat.damage, c.scenes.inspect())
                        questions.add(c.known("player", "morning")[-1].statement.split(", ", 1)[1])
                        self.assertFalse(c.requests.pending())
                        role_record, = c.institutions.roles("house-roll", "player")
                        self.assertFalse(role_record.powers)
                        self.assertEqual(bool(c.atlas.reports("player", "shortcut")),
                                         KIN[kind].tag == region.tag)
                        c.turns.respond("reply", "What did the watch see?")
                        raw = c.dumps()
                        restored = Chronicle.loads(raw)
                        self.assertEqual(restored.dumps(), raw)
                        self.assertEqual(restored.known("elder", "morning")[-1].statement,
                                         "What did the watch see?")
                        count += 1
        self.assertEqual(count, 85)
        self.assertEqual(len(questions), 30)

    def test_choice_of_route_changes_the_market_and_the_habitat(self):
        # The same late morning, same eel, same purchase. A flooded arch
        # allows a light traveller to reach the stall before the lock keeper.
        for route in ("shortcut", "home-market"):
            with self.subTest(route=route):
                c = new_campaign(origin="crown", seed=73,
                                 choices=dict(standing="merchant", people="eel",
                                              coins=8, morning="delayed"))
                extra = MORNINGS["crown"][2]
                self.assertEqual(c.atlas.conditions("market-home").delay, extra)
                self.assertEqual(c.atlas.reports("player", "home-market")[-1].conditions.delay, extra)
                c.turns.plan("shopping", "player", "Go and buy four screens.", (
                    Step(Clause("act", "Go to market."), Travel(route), location="Floating Steps"),
                    Step(Clause("act", "Buy four."), Buy("stall", "vendor", "stock", 4, 8)),
                ), limits="Eight copper at most.")
                c.turns.play("shopping")
                self.assertEqual(c.atlas.position("player"), "market")
                self.assertEqual(c.now, 4 if route == "shortcut" else 15)
                self.assertEqual(c.markets.balance("player"), 0 if route == "shortcut" else 8)
                c = Chronicle.loads(c.dumps())
                if route == "home-market":
                    self.assertEqual(c.turns.current(), "shopping")
                    c.turns.cancel("shopping", reason="Decline the smaller quantity.")
                c.turns.plan("rest", "player", "Stay here for an hour.", (
                    Step(Clause("act", "Wait."), TurnAttempt("Watch", "The bell rings.",
                         basis="A quiet seat."), duration=60),), limits="Wait on the steps.")
                c.turns.play("rest")
                c = Chronicle.loads(c.dumps())
                self.assertEqual(bool(c.wilds.active("habitat")), route == "shortcut")
                self.assertEqual(c.atlas.position("carrier"),
                                 "market" if route == "shortcut" else "beyond")

    def test_qi_panel_refresh_and_qualitative_older_observation(self):
        c = new_campaign(origin="tables", choices={"training": "adept"}, seed=18)
        self.assertIn("2/3", c.lives.panel("player", fields=("Qi",)))
        for _ in range(2):
            c.reserves.spend("player", {"qi": 1}, reason="One pulse.")
        c = Chronicle.loads(c.dumps())
        self.assertIn("0/3", c.lives.panel("player", fields=("Qi",)))
        old = new_campaign(seed=4)
        old.tell("player", "opening/qi", "Teacher", "No retained current.")
        old.lives.pin("player", "Qi", "opening/qi", index=0, evidence="known")
        self.assertIn("No retained current.", Chronicle.loads(old.dumps()).lives.panel("player"))


class RegionalCommandTests(unittest.TestCase):
    def cli(self, *args, reject=False):
        from living_wuxia.__main__ import main
        out = StringIO()
        with patch("sys.argv", ["living_wuxia", *map(str, args)]), redirect_stdout(out), \
                redirect_stderr(StringIO()):
            if reject:
                with self.assertRaises(SystemExit) as error:
                    main()
                self.assertEqual(error.exception.code, 2)
            else:
                main()
        return out.getvalue()

    def test_catalogue_partial_draft_and_saved_first_reply(self):
        names = self.cli("--origins")
        for region in REGIONS.values():
            self.assertIn(region.name, names)
        with TemporaryDirectory() as folder:
            a, b, c = (Path(folder) / key for key in "abc")
            self.cli("--create", "--origin", "sky", "--form", "ember", "--save", a)
            view = self.cli("--create", a, "--origin", "roof", "--standing", "sect",
                            "--choose", "training", "adept", "--seed", "red", "--enter",
                            "--brief", "--save", b)
            self.assertIn("Shutter Row", view)
            self.assertNotIn(REGIONS["roof"].history, view)
            self.assertIn(REGIONS["roof"].history, self.cli("--resume", b, "--recall", "history"))
            self.assertIn("2/3", self.cli("--resume", b, "--record", "narrow"))
            self.cli("--speak", b, "--say", "Show me the bell.", "--save", c)
            self.assertIn("Show me the bell.", self.cli("--resume", c, "--recall", "morning"))

    def test_invalid_cli_does_not_write(self):
        with TemporaryDirectory() as folder:
            target = Path(folder) / "start"
            for args in (("--origins",), ("--new", "--origin", "tern", "--form", "fox"),
                         ("--new", "--form", "eel", "--origin", "roof"),
                         ("--create", "--standing", "sect", "--choose", "standing", "noble"),
                         ("--new", "--origin", "basin", "--choose", "origin", "quince"),
                         ("--new", "--form", "human", "--form", "fox"),
                         ("--create", "--origin", "quince", "--origin", "roof"),
                         ("--origin", "sky")):
                self.cli(*args, "--save", target, reject=True)
                self.assertFalse(target.exists())
