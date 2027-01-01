"""Package XIV. A player can notice a sign without reading the keeper's comparison."""

from dataclasses import replace
import json
import unittest
from unittest.mock import patch

from living_wuxia import Body, Chronicle, Person, Place
from living_wuxia.endurance import Injury
from living_wuxia.rulings import Factor
from living_wuxia.turn_checks import Attempt, Exposure


def yard():
    c = Chronicle()
    c.add_world("vale")
    for site in ("yard", "house"):
        c.atlas.add_place(site, Place("vale", site))
    for who in ("visitor", "tax clerk", "host"):
        c.people.add_person(who, Person(who), Body("Human", senses=("sight", "hearing")),
                            place="yard")
    c.establish("coins", "The clerk has a packet of false coins.")
    return c


PROBE = Attempt(
    "Check the stranger's cuff", "A square hole breaks the disc's reflection.",
    scale="one breath", stake="the clerk suspects a raid", danger="the clerk notices",
    partial="A glint, then the sleeve falls.", failure="The lantern gutters.",
    terms=(Factor("skill", 2, "trained eye"),), opponent="tax clerk",
    defence=(Factor("technique", 2, "silk concealment"),),
    sense="sight", subject="cuff", source="lantern light",
    exposure=Exposure("visitor", "reflection in the bowl", "Someone tilts the lamp."),
)


class AttemptTests(unittest.TestCase):
    def unchanged(self, c, action, *args, **kwargs):
        before = c.dumps()
        with self.assertRaises((ValueError, KeyError)):
            action(*args, **kwargs)
        self.assertEqual(before, c.dumps())

    def test_only_the_selected_perception_reaches_the_witness(self):
        for face, result, words in ((1, "failure", PROBE.failure), (7, "failure", PROBE.failure),
                                    (8, "partial", PROBE.partial), (10, "partial", PROBE.partial),
                                    (11, "success", PROBE.outcome), (16, "success", PROBE.outcome),
                                    (20, "success", PROBE.outcome)):
            with self.subTest(face=face):
                c = yard()
                binding = PROBE.bind(c, "visitor")
                self.assertEqual(PROBE.finish(c, "visitor", "glance", binding, face=face),
                                 (words, result, face))
                self.assertEqual(c.rulings.consequence("glance"), words)
                self.assertEqual(c.rulings.attempt("glance").threshold, 11)
                if result == "failure":
                    self.assertFalse(c.known("visitor"))
                    cue, = c.scenes.recall("tax clerk", "visitor")
                    self.assertEqual(cue.statement, PROBE.exposure.words)
                else:
                    seen, = c.known("visitor")
                    self.assertEqual((seen.subject, seen.source, seen.statement),
                                     ("cuff", "lantern light", words))
                    self.assertFalse(c.known("tax clerk"))
                self.assertFalse(c.known("host"))
                self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_fixed_difficulty_and_automatic_die_replay_without_another_draw(self):
        action = replace(PROBE, difficulty=12, obstacle="rain on the glass", opponent=None,
                         defence=(), exposure=None)
        c, other = yard(), yard()
        copy = Attempt.read(json.loads(json.dumps(action.record())))
        self.assertEqual(action, copy)
        self.assertEqual(PROBE, Attempt.read(json.loads(json.dumps(PROBE.record()))))
        with patch("living_wuxia.turn_checks.randbelow", return_value=9) as draw:
            live = action.finish(c, "visitor", "look", action.bind(c, "visitor"))
            self.assertEqual(live, (action.outcome, "success", 10))
            replay = copy.finish(other, "visitor", "look", copy.bind(other, "visitor"),
                                 face=live[2])
            self.assertEqual(live, replay)
            draw.assert_called_once_with(20)
        self.assertEqual(c.dumps(), other.dumps())
        self.assertIsNone(c.rulings.attempt("look").opponent)

    def test_impossible_and_certain_take_no_die_and_retries_require_a_change(self):
        c = yard()
        blocked = Attempt("Read the seal", "The wax is covered.", basis="a leather wrap",
                          possible=False, sense="sight", subject="seal", source="packet")
        binding = blocked.bind(c, "visitor")
        with patch("living_wuxia.turn_checks.randbelow") as draw:
            self.unchanged(c, blocked.finish, c, "visitor", "first", binding, face=20)
            self.assertEqual(blocked.finish(c, "visitor", "first", binding),
                             (blocked.outcome, "blocked", None))
            self.assertFalse(c.known("visitor"))
            self.unchanged(c, blocked.check, c, "visitor", binding, event="again")
            second = replace(blocked, basis="clear wax impression", possible=True,
                             outcome="Two crossed reeds.", follows="first", changed="unwrapped")
            self.assertEqual(second.finish(c, "visitor", "again", binding),
                             (second.outcome, "success", None))
            draw.assert_not_called()
        self.assertEqual(c.rulings.retry_basis("again"), ("first", "unwrapped"))
        self.assertEqual(c.known("visitor")[0].statement, second.outcome)
        self.unchanged(c, second.finish, c, "visitor", "again", binding)

    def test_recheck_location_life_and_both_senses_before_committing(self):
        c = yard()
        binding = PROBE.bind(c, "visitor")
        PROBE.check(c, "visitor", binding, event="look")
        for who in ("visitor", "tax clerk"):
            c.atlas.locate(who, "house", reason="collect the coats")
            self.unchanged(c, PROBE.finish, c, "visitor", "look", binding)
            c.atlas.locate(who, "yard", reason="return")
            c.people.set_state(who, "dormant", reason="sleep")
            self.unchanged(c, PROBE.finish, c, "visitor", "look", binding)
            c.people.set_state(who, "active", reason="wake")
            c.people.change_form(who, Body("Moth", senses=("smell",)), reason="shift")
            self.unchanged(c, PROBE.finish, c, "visitor", "look", binding)
            c.people.change_form(who, Body("Human", senses=("sight",)), reason="return")
        c.endurance.injure("visitor", "flash", Injury(
            "eyes", "tearing", "flare", "cannot see", "fall", "rest", "dawn", ("sight",)),
            evidence="cannot count fingers")
        self.unchanged(c, PROBE.finish, c, "visitor", "look", binding)

    def test_the_opposing_body_must_be_controlled_by_the_same_person(self):
        c = yard()
        c.people.attach("tax clerk", "kite", Body("Bird", senses=("sight",)), place="yard",
                        reason="bird puppet")
        action = replace(PROBE, opponent="kite", target="kite")
        binding = action.bind(c, "visitor")
        self.unchanged(c, action.finish, c, "visitor", "look", binding)
        c.people.attend("tax clerk", ("kite",))
        action.check(c, "visitor", binding)
        c.people.separate("kite", Person("Wind"), share_memories=False, reason="cut the string")
        self.unchanged(c, action.finish, c, "visitor", "look", binding)

    def test_place_bound_evidence_waits_for_arrival_and_cannot_follow_the_pair(self):
        c = yard()
        action = replace(PROBE, site="house")
        binding = json.loads(json.dumps(action.bind(c, "visitor")))
        self.unchanged(c, action.check, c, "visitor", binding)
        for who in ("visitor", "tax clerk"):
            c.atlas.locate(who, "house", reason="supper")
        action.check(c, "visitor", binding)
        for who in ("visitor", "tax clerk"):
            c.atlas.locate(who, "yard", reason="fresh air")
        self.unchanged(c, action.finish, c, "visitor", "look", binding)

    def test_a_seal_on_either_method_requires_reassessment(self):
        for who, power in (("visitor", "far sight"), ("tax clerk", "screen")):
            c = yard()
            c.progression.establish("visitor", 2, basis="training", functions=("far sight",))
            c.progression.establish("tax clerk", 3, basis="training", functions=("screen",))
            action = replace(PROBE, requires=("far sight",), screen="screen")
            binding = action.bind(c, "visitor")
            action.check(c, "visitor", binding)
            c.progression.influence("knot", who, "seal", (power,), source="binding cord")
            self.unchanged(c, action.finish, c, "visitor", "look", binding, face=20)

    def test_reject_invalid_comparisons_and_faces_before_any_ruling(self):
        for options in (dict(basis="already decided"), dict(source=None), dict(failure=None),
                        dict(stake=" "), dict(target="host"), dict(difficulty=12),
                        dict(terms=PROBE.terms * 2), dict(possible=False),
                        dict(opponent=None, defence=(), exposure=None, obstacle="stone",
                             difficulty=50)):
            with self.subTest(options=options), self.assertRaises(ValueError):
                replace(PROBE, **options)
        c = yard()
        for face in (0, 21, True, 4.0):
            self.unchanged(c, PROBE.finish, c, "visitor", "look", PROBE.bind(c, "visitor"),
                           face=face)
