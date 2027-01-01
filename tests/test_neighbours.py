"""The round through the public campaign, street, conversation and save interfaces."""

from contextlib import redirect_stdout
from dataclasses import replace
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from living_wuxia import Archive, Chronicle, explore, new_campaign, open_book
from living_wuxia.endurance import Injury
from living_wuxia.urban_streets import route_id


def travel(c, path):
    for word in path.split():
        way, _, option = word.partition(":")
        scene = c.exploration.go(way, option=option)
        if c.turns.current():
            raise AssertionError((word, scene.render()))
    return scene


def pause(c):
    c.scenes.pause("player", "You fold your letter.", location="The landing")


class NeighbourTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        c = new_campaign(origin="crown", choices=dict(people="eel", coins=100,
                         standing="merchant", training="adept"), seed=4)
        c.exploration.go("low", seed="kelp")
        travel(c, "city streets")
        cls.quay = c.dumps()
        travel(c, "meet")
        cls.round = c.dumps()

    def setUp(self):
        self.c = Chronicle.loads(self.round)
        self.t, = self.c.urban.history()
        self.cast = self.c.neighbours.residents(self.t.hub)
        self.carrier = self.cast["courier"]

    def replay(self, c):
        raw = c.dumps()
        with patch("living_wuxia.neighbour_roster.create", side_effect=AssertionError("reroll")):
            copy = Chronicle.loads(raw)
        self.assertEqual(copy.dumps(), raw)
        return copy

    def reject(self, c, path):
        raw = c.dumps()
        with self.assertRaises(ValueError):
            travel(c, path)
        self.assertEqual(raw, c.dumps())

    def test_opt_in_does_not_edit_an_old_journal_or_count_anyone_twice(self):
        c = Chronicle.loads(self.quay)
        self.assertIn('"lw-43"', self.quay)
        self.assertIn("meet", c.exploration.guide())
        self.reject(c, "meet:courier")
        self.reject(c, "talk:courier")
        before = c.population.report(self.t.hub + "/residents").residents
        other = explore(c, "meet")
        self.assertEqual(self.quay, c.dumps())
        self.assertEqual(other.dumps(), self.round)
        self.assertEqual(other.population.report(self.t.hub + "/residents").residents, before)
        self.assertEqual(len(set(self.cast.values())), 6)
        self.assertEqual(len({other.people.person(k).name for k in self.cast.values()}), 6)
        self.assertIn("talk --option courier", other.exploration.guide())
        self.reject(other, "meet")
        self.reject(other, "talk:elder")
        self.reject(other, "talk:../courier")
        travel(other, "homes")
        self.reject(other, "meet")
        self.replay(other)

    def test_moves_after_four_runs_and_calls_out_once_on_return(self):
        c, t, who = self.c, self.t, self.carrier
        travel(c, "talk:courier homes " + "wait:1440 " * 4)
        self.assertEqual(c.atlas.budgets(who)["walk"], 6)
        self.assertEqual(c.atlas.position(who), t.site("bazaar"))
        self.assertEqual(c.people.person(who).homes, (t.site("bazaar"),))
        self.assertNotIn(who, c.people.residents(t.site("quay")))
        self.assertNotIn("Send my letters", c.scenes.inspect())
        c = self.replay(c)
        travel(c, "quay")
        self.reject(c, "talk:courier")
        line = travel(c, "bazaar")
        self.assertIn("room above the market", line.last.statement)
        self.assertEqual(c.scenes.addressed().body, who)
        c.turns.respond("address", "I'll send the first letter.")
        c = self.replay(c)
        self.assertIsNone(travel(c, "quay bazaar").last)
        self.assertIn("first letter", travel(c, "talk:courier").last.statement)
        self.replay(c)

    def test_a_friend_can_change_the_same_couriers_decision(self):
        c, t, who = self.c, self.t, self.carrier
        travel(c, "talk:courier lendhand:courier wait:1440 lendhand:courier homes "
               + "wait:1440 " * 3)
        decision, = c.personality.history(who + "/lodgings")
        self.assertEqual(decision.motive, "roots")
        self.assertIn("enterprise", decision.refused)
        self.assertEqual(c.atlas.budgets(who)["walk"], 0)
        self.assertEqual(c.people.person(who).homes, (t.site("quay"),))
        self.assertIn("old address", travel(c, "quay").last.statement)
        self.replay(c)

    def test_actual_trip_and_separate_home_when_a_route_closes(self):
        c, t, who = self.c, self.t, self.carrier
        travel(c, "wait:900")
        self.assertEqual(c.atlas.position(who), t.site("bazaar"))
        self.assertEqual(c.people.person(who).homes, (t.site("quay"),))
        self.assertEqual(c.atlas.budgets(who)["walk"], 42)
        self.reject(c, "talk:courier")
        travel(c, "bazaar talk:courier")
        back = route_id(t, "bazaar", "quay")
        c.atlas.set_route_conditions(back, closed=True, reason="Flooded steps.")
        pause(c)
        travel(c, "wait:1440 " * 4)
        self.assertEqual(c.atlas.position(who), t.site("bazaar"))
        self.assertEqual(c.atlas.budgets(who)["walk"], 42)
        self.assertEqual(c.people.person(who).homes, (t.site("quay"),))
        self.assertIn("courier", c.exploration.guide())
        self.assertFalse(c.personality.history(who + "/lodgings")[0].primary)
        self.replay(c)

    def test_speech_and_hearsay_do_not_bypass_contact_or_disability(self):
        c, who = self.c, self.carrier
        c.tell("player", who + "/reply", "Passer-by", "They know a fine riddle.")
        c.people.revise_person(who, replace(c.people.person(who), occupations=()),
                               reason="Left the post.")
        pause(c)
        self.assertIn("Resident", c.exploration.guide())
        self.reject(c, "rivalry:courier")
        self.assertIn("flood", travel(c, "talk:courier").moment)
        c.endurance.injure(who, "silent", Injury("throat", "quiet", "smoke", "No speech.",
                           "strain", "rest", "review tomorrow", ("speech",)), evidence="Examined.")
        pause(c)
        self.assertNotIn("--option courier", c.exploration.guide())
        self.reject(c, "talk:courier")
        self.reject(c, "swear:courier")
        self.replay(c)

    def test_protects_a_guest_and_a_traveller_against_overlapping_visits(self):
        c = self.c
        travel(c, "wait:779")
        self.assertEqual(c.reading("sky"), 1440 + 483)
        self.reject(c, "talk:courier")
        travel(c, "homes")
        travel(c, "wait:" + str(1440 + 17 * 60 + 11 - int(c.reading("sky"))))
        self.reject(c, "talk:heir")
        self.reject(c, "talk:partner")
        travel(c, "wait:3 talk:partner")
        self.replay(c)

    def test_language_loss_and_withdrawn_courtship_interrupt_the_chain(self):
        p = self.cast["partner"]
        house = self.t.prefix + "/family"
        for withdrawn in (False, True):
            c = Chronicle.loads(self.round)
            if withdrawn:
                travel(c, "wait:1440")
                c.social.answer(f"activity/{house}/ribbon/1", p, "withdraw")
            else:
                c.people.revise_person(p, replace(c.people.person(p), languages=("Signs",)),
                                       reason="A different means of communication.")
            pause(c)
            travel(c, "wait:1440 " * 5)
            self.assertFalse(c.simulation.history(house + "/lamps"))
            with self.assertRaises(KeyError):
                c.households.match(f"activity/{house}/proposal/1")
            self.replay(c)

    def test_format_requires_its_own_actions_and_one_exact_ward(self):
        self.assertIn('"lw-44"', self.round)
        for old, new in (('"lw-44"', '"lw-43"'), ('"neighbourwork"', '"streetwork"'),
                         ('"neighbour_goal"', '"personality"')):
            self.assertIn(old, self.round)
            with self.assertRaises(ValueError):
                Chronicle.loads(self.round.replace(old, new, 1))
        for defect in ("copy", "substitution", "missing"):
            data = json.loads(self.round)
            row = next(e for e in data["events"] if e[0] == "neighbours")
            if defect == "copy":
                data["events"].append(row)
            elif defect == "missing":
                del row[-1]["elder"]
            else:
                row[-1]["courier"] = row[-1]["partner"]
            with self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(data))

    def test_cli_free_speech_and_scale_ix_transfer(self):
        from living_wuxia.__main__ import main

        def cli(*args):
            out = StringIO()
            with patch("sys.argv", ["living_wuxia", *map(str, args)]), redirect_stdout(out):
                main()
            return out.getvalue()

        with TemporaryDirectory() as d:
            folder = Path(d)
            start, talk, reply = (folder / name for name in ("start", "talk", "reply"))
            start.write_text(self.round)
            preview = cli("--resume", start, "--paths")
            self.assertIn("talk --option courier", preview)
            cli("--journey", start, "--way", "talk", "--option", "courier", "--save", talk)
            cli("--speak", talk, "--say", "Are those water marks?", "--save", reply)
            c = Chronicle.loads(reply.read_text())
            book = Archive(folder / "river.db", "River", rules="Scale IX")
            visit = book.start(c, handover="On the letter round.")
            rules = Path(__file__).resolve().parents[1] / "rules"
            book.transfer_book(visit, folder / "album", rules_dir=rules)
            new = open_book(folder / "album", rules_dir=rules).session()
            self.assertEqual(c.dumps(), new.dumps())
            self.assertIn("water marks", travel(new, "talk:courier").last.statement)
