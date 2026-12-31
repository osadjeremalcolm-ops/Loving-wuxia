"""IV.8. Public game information, simultaneous play and caller succession."""

from dataclasses import FrozenInstanceError, asdict
from itertools import product
import json
import unittest

from living_wuxia.chronicle import Chronicle
from living_wuxia.geography import Place
from living_wuxia.identity import Body, Person


PLAYERS = ("Lan", "An", "Hui", "Yun", "Bo")


def courtyard():
    c = Chronicle()
    c.add_world("sky")
    c.atlas.add_place("yard", Place("sky", "Schoolyard"))
    for player in PLAYERS:
        c.people.add_person(player, Person(player), Body("Human"), place="yard")
    return c


class PastimeTests(unittest.TestCase):
    def setUp(self):
        self.c = courtyard()
        self.g = self.c.games

    def test_inactive_players_cannot_join_choose_or_call(self):
        for state in ("dormant", "ended"):
            with self.subTest(state=state):
                c = courtyard()
                g = c.games
                g.start_beans("cups", "Lan", "An")
                g.choose("cups", "An", "market", 2)
                g.start_eaves("race", PLAYERS, "Lan")
                g.call("race", "Lan", 4)
                c.people.set_state("Lan", state, reason="Left play")
                before = c.dumps()
                for action in (
                    lambda: g.start_beans("new", "An", "Lan"),
                    lambda: g.start_eaves("new", PLAYERS, "Bo"),
                    lambda: g.choose("cups", "Lan", "rain", 1),
                    lambda: g.call("race", "Lan", 5),
                ):
                    with self.assertRaisesRegex(ValueError, "not active"):
                        action()
                self.assertEqual(c.dumps(), before)
                self.assertEqual(g.eaves("race").roofs, (4,))
                if state == "dormant":
                    c.people.set_state("Lan", "active", reason="Awake again")
                    self.assertEqual(g.choose("cups", "Lan", "rain", 1).scores, (0, 3))
                    self.assertEqual(g.call("race", "Lan", 5).roofs, (4, 5))

    def test_earlier_commitments_and_results_survive_inactivity_and_replay(self):
        self.g.start_beans("cups", "Lan", "An")
        self.g.choose("cups", "Lan", "rain", 2)
        self.g.start_eaves("race", PLAYERS, "An")
        self.g.call("race", "An", 1)
        self.g.call("race", "An", 6)
        result = self.g.finish("race", last=("Lan",))
        self.c.people.set_state("Lan", "ended", reason="After the race")
        resumed = Chronicle.loads(self.c.dumps()).games
        self.assertEqual(resumed.eaves("race"), result)
        self.assertEqual(resumed.choose("cups", "An", "boat", 1).scores, (3, 0))
        with self.assertRaises(ValueError):
            resumed.call("race", "Lan", 2)
        with self.assertRaises(ValueError):
            resumed.choose("cups", "Lan", "boat", 2)

    def test_a_hidden_rival_move_is_locked_and_private_across_reload(self):
        original = self.g.start_beans("table", "Lan", "An")
        public = asdict(original)
        self.assertEqual(self.g.choose("table", "An", "boat", 1), original)
        self.assertEqual(asdict(self.g.beans("table")), public)
        saved = self.c.dumps()
        resumed = Chronicle.loads(saved)
        self.assertEqual(asdict(resumed.games.beans("table")), public)
        self.assertEqual(resumed.known("Lan"), ())
        with self.assertRaises(ValueError):
            resumed.games.choose("table", "An", "rain", 2)
        self.assertEqual(resumed.dumps(), saved)
        reveal = resumed.games.choose("table", "Lan", "rain", 2)
        self.assertEqual(reveal.scores, (3, 0))
        self.assertEqual(reveal.unused, (4, 5))
        self.assertEqual(reveal.reveals, ((("rain", 2), ("boat", 1)),))
        self.assertEqual(reveal.winners, ())
        self.assertEqual(asdict(original), public)
        self.assertEqual(self.g.beans("table"), original)
        with self.assertRaises(FrozenInstanceError):
            reveal.scores = (0, 0)

    def test_equal_signs_return_each_stake_as_points_and_unused_beans_score_once(self):
        self.g.start_beans("cups", "Lan", "An")
        for sign in ("market", "rain", "boat"):
            self.g.choose("cups", "Lan", sign, 2)
            state = self.g.choose("cups", "An", sign, 1)
            if state.rounds < 3:
                self.assertEqual(state.scores, (2 * state.rounds, state.rounds))
                self.assertEqual(state.winners, ())
        self.assertEqual(state.scores, (6, 6))
        self.assertEqual(state.unused, (0, 0))
        self.assertEqual(state.winners, ("Lan", "An"))
        before = self.c.dumps()
        with self.assertRaises(ValueError):
            self.g.choose("cups", "An", "boat", 1)
        self.assertEqual(before, self.c.dumps())

    def test_all_46656_three_round_games_conserve_the_twelve_beans(self):
        # Count the transferred beans independently of the game's scorecard.
        # A winning player gains the losing stake, ignoring their own stake.
        signs = ("boat", "market", "rain")
        paths = tuple(product(range(6), repeat=3))
        for left in paths:
            # A fresh yard bounds the size of the journal during enumeration.
            g = courtyard().games
            for i, right in enumerate(paths):
                key = str(i)
                g.start_beans(key, "Lan", "An")
                balance = 6
                for a, b in zip(left, right):
                    sign_a, stake_a = signs[a // 2], 1 + a % 2
                    sign_b, stake_b = signs[b // 2], 1 + b % 2
                    g.choose(key, "Lan", sign_a, stake_a)
                    view = g.choose(key, "An", sign_b, stake_b)
                    self.assertEqual(sum(view.scores) + sum(view.unused), 12)
                    margin = (b // 2 - a // 2) % 3
                    balance += (0, stake_b, -stake_a)[margin]
                self.assertEqual(view.scores, (balance, 12 - balance))
                if balance != 6:
                    self.assertEqual(view.winners, ("Lan",) if balance > 6 else ("An",))

    def test_seats_and_stakes_are_validated_before_commitment(self):
        before = self.c.dumps()
        with self.assertRaises(KeyError):
            self.g.start_beans("a", "An", "stranger")
        with self.assertRaises(ValueError):
            self.g.start_beans("a", "An", " An ")
        with self.assertRaises(ValueError):
            self.g.start_eaves("a", ("Lan", "An"), "An")
        with self.assertRaises(ValueError):
            self.g.start_eaves("a", PLAYERS, "stranger")
        with self.assertRaises(ValueError):
            self.g.start_eaves("a", PLAYERS + ("An",), "An")
        self.assertEqual(self.c.dumps(), before)
        start = self.g.start_beans("a", "Lan", "An")
        self.g.choose("a", "Lan", "rain", 1)
        before = self.c.dumps()
        with self.assertRaises(ValueError):
            self.g.start_eaves("a", PLAYERS, "Lan")
        for stake in (0, -1, True, 1.0, 3, "2"):
            with self.assertRaises(ValueError):
                self.g.choose("a", "An", "boat", stake)
        for player, sign in (("Hui", "market"), ("An", "sun"), ("Lan", "boat")):
            with self.assertRaises(ValueError):
                self.g.choose("a", player, sign, 1)
        self.assertEqual(self.c.dumps(), before)
        self.assertEqual(self.g.beans("a"), start)
        self.assertEqual(self.g.choose("a", "An", "boat", 1).scores, (2, 0))

    def test_interleaved_tables_preserve_distinct_sealed_moves(self):
        self.g.start_beans("left", "An", "Lan")
        self.g.start_beans("right", "Hui", "Yun")
        self.g.choose("left", "An", "market", 1)
        self.g.choose("right", "Hui", "rain", 2)
        resumed = Chronicle.loads(self.c.dumps())
        self.assertEqual(resumed.games.choose("right", "Yun", "boat", 2).scores, (4, 0))
        self.assertEqual(resumed.games.beans("left").rounds, 0)
        self.assertEqual(resumed.games.choose("left", "Lan", "boat", 1).scores, (0, 2))
        self.assertEqual(resumed.now, 0)

    def test_sharing_is_ordered_by_error_and_everyone_stays_in_the_game(self):
        self.g.start_eaves("roofs", PLAYERS, "Lan")
        self.g.call("roofs", "Lan", 1)
        self.g.call("roofs", "Lan", 6)
        next_race = self.g.finish("roofs", last=("An",), errors=("Bo", "Yun", "Hui"))
        self.assertEqual(next_race.callers, ("Bo", "Yun"))
        self.assertEqual(next_race.runners, ("Lan", "An", "Hui"))
        self.assertEqual(next_race.roofs, ())
        with self.assertRaises(ValueError):
            self.g.call("roofs", "Yun", 1)
        self.g.call("roofs", "Bo", 4)
        restored = Chronicle.loads(self.c.dumps())
        self.assertEqual(restored.games.eaves("roofs").roofs, (4,))
        with self.assertRaises(ValueError):
            restored.games.call("roofs", "Bo", 2)
        restored.games.call("roofs", "Yun", 2)
        next_race = restored.games.finish("roofs", last=("Lan",))
        self.assertEqual(next_race.callers, ("Lan",))
        self.assertEqual(next_race.rounds, 2)
        self.assertEqual(next_race.players, PLAYERS)

    def test_three_players_need_a_lot_for_a_tie_or_two_errors(self):
        self.g.start_eaves("circle", PLAYERS[:3], "Lan")
        for ruling in ({"last": ("An", "Hui")}, {"errors": ("An", "Hui")}):
            self.g.call("circle", "Lan", 2)
            self.g.call("circle", "Lan", 1)
            before = self.c.dumps()
            for invalid in (None, "Lan", "Bo"):
                with self.assertRaises(ValueError):
                    self.g.finish("circle", lot=invalid, **ruling)
            self.assertEqual(self.c.dumps(), before)
            outcome = self.g.finish("circle", lot="Hui", **ruling)
            self.assertEqual(outcome.callers, ("Hui",))
            self.g.call("circle", "Hui", 3)
            self.g.call("circle", "Hui", 5)
            result = self.g.finish("circle", last=("An",), errors=("Lan",))
            self.assertEqual(result.callers, ("Lan",))

    def test_invalid_call_or_finish_cannot_advance_a_race(self):
        self.g.start_eaves("race", PLAYERS, "Lan")
        self.g.call("race", "Lan", 6)
        before = self.c.dumps()
        with self.assertRaises(ValueError):
            self.g.finish("race", last=("Hui",))
        for roof in (6, 7, -1, 0, "1", True, 1.0):
            with self.assertRaises(ValueError):
                self.g.call("race", "Lan", roof)
        self.assertEqual(self.c.dumps(), before)
        self.g.call("race", "Lan", 2)
        before = self.c.dumps()
        with self.assertRaises(ValueError):
            self.g.call("race", "Lan", 3)
        for ruling in (
            {}, {"last": ("Lan",)}, {"last": ("Bo", "Bo")},
            {"last": ("Yun",), "lot": "Yun"}, {"errors": ("Yun", "Lan")},
            {"errors": ("Bo", "Hui"), "lot": "Bo"},
        ):
            with self.assertRaises(ValueError):
                self.g.finish("race", **ruling)
        self.assertEqual(self.c.dumps(), before)

    def test_replay_rejects_private_reselection_and_unknown_events(self):
        self.g.start_beans("cups", "Lan", "An")
        self.g.choose("cups", "An", "rain", 2)
        data = json.loads(self.c.dumps())
        self.assertEqual(data["format"], "lw-4")
        data["events"].append(["game", "choose", "cups", "An", "boat", 2])
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
        data["events"][-1] = ["game", "reset", "cups"]
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
