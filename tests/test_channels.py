"""The dyer's loom. Directed loads, finite supports, control and journal replay."""

from dataclasses import FrozenInstanceError, replace
from fractions import Fraction as F
import json
import unittest

from living_wuxia import Art, Body, Chronicle, Person, Place
from living_wuxia.channels import Channel, Current, Restriction
from living_wuxia.gifts import Gift
from living_wuxia.reserves import Reserve


PULSE = Channel("field", "finger", F(3, 2), "Test the weave", "independent",
                conflicts=(("sound", "beat"),))
ECHO = Channel("finger", "field", 1, "Return the note", "independent")
THREAD = Channel("finger", "spool", 1, "Wind off the surplus", "external", supply="silk")
LOOP = Current(("pulse", "echo"), F(2, 3), "sound")
RELEASE = Current(("pulse", "thread"), F(5, 6))
INJURY = Restriction("injury", F(1, 2), "Only thin thread", "Strong pulses",
                     "Rest the wrist", "Feeling returns to the fingertip")


class ChannelTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("coast", F(3, 2))
        for key in ("loft", "yard"):
            c.atlas.add_place(key, Place("coast", key))
        self.form = Body("Spirit spider", traits=("spinneret",), senses=("touch",))
        c.people.add_person("dye", Person("The dyer"), self.form, place="loft")
        c.people.add_person("aunt", Person("Aunt"), Body("Human"), place="yard")
        ch = self.ch = c.channels
        for key, road in (("pulse", PULSE), ("echo", ECHO), ("thread", THREAD)):
            ch.set("dye", key, road, reason="First warp")
        for key, pool in (("qi", Reserve(F(7, 2), 4, F(3, 2))),
                          ("silk", Reserve(2, 2, 1)), ("seed", Reserve(1, 1, 1, innate=True))):
            c.reserves.set("dye", key, pool, reason="Under the eaves")

    def state(self):
        return (self.c.dumps(), self.ch.uses("dye"),
                tuple(self.c.reserves.history("dye", k) for k in ("qi", "silk", "seed")))

    def rejects(self, fn, *args, **kw):
        before = self.state()
        with self.assertRaises((KeyError, TypeError, ValueError)):
            fn(*args, **kw)
        self.assertEqual(before, self.state())

    def blocked(self, currents, **kw):
        before = self.state()
        flow = self.ch.preview("dye", currents, **kw)
        self.assertFalse(flow.possible)
        self.assertTrue(flow.issues)
        self.assertFalse(flow.loops)
        self.assertEqual(self.state(), before)
        self.rejects(self.ch.use, "dye", currents, reason="Blocked", **kw)
        return flow.issues

    def replay(self):
        saved = self.c.dumps()
        copy = Chronicle.loads(saved)
        self.assertEqual(copy.dumps(), saved)
        self.assertEqual(copy.channels.uses("dye"), self.ch.uses("dye"))
        for key in ("qi", "silk", "seed"):
            self.assertEqual(copy.reserves.history("dye", key), self.c.reserves.history("dye", key))
        return copy

    def test_exact_shared_load_cost_and_replay_one_event(self):
        c, ch = self.c, self.ch
        c.advance(F(2, 7))
        costs = {"qi": F(4, 3)}
        currents = [LOOP, RELEASE]
        before = self.state()
        plan = ch.preview("dye", currents, costs=costs)
        self.assertTrue(plan.possible)
        self.assertEqual(plan.loops, (0,))
        self.assertEqual(dict(plan.loads), {"pulse": F(3, 2), "echo": F(2, 3), "thread": F(5, 6)})
        self.assertEqual(dict(plan.costs), {"qi": F(4, 3), "silk": 1})
        self.assertEqual(before, self.state())
        used = ch.use("dye", iter(currents), reason="Lay a new edge", costs=costs)
        costs.clear()
        currents.clear()
        self.assertEqual(used, plan)
        self.assertEqual(ch.uses("dye")[0].flow, used)
        with self.assertRaises(FrozenInstanceError):
            used.loops = ()
        events = json.loads(c.dumps())["events"][len(json.loads(before[0])["events"]):]
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0][:2], ["channel", "use"])
        copy = self.replay()
        self.assertEqual(copy.now, F(2, 7))
        self.assertEqual(copy.reserves.get("dye", "qi").amount, F(13, 6))
        self.assertEqual(copy.reserves.get("dye", "silk").amount, 1)

    def test_shared_consumable_charged_once_across_routes_and_currents(self):
        ch = self.ch
        ch.set("dye", "spare", replace(THREAD, end="bobbin"), reason="Two ends, one spool")
        batch = (Current(("pulse", "thread"), F(1, 3)),) * 2 + (Current(("spare",), 1),)
        self.rejects(ch.use, "dye", batch, costs={"silk": 1}, reason="Count twice")
        self.blocked(batch, costs={"qi": 2})
        self.assertEqual(ch.use("dye", batch, reason="First turn").costs, (("silk", 1),))
        self.assertEqual(self.c.reserves.get("dye", "silk").amount, 1)
        ch.use("dye", batch, reason="Second turn")
        self.blocked(batch, costs={"qi": 1})
        self.assertEqual(self.replay().reserves.get("dye", "qi").amount, F(7, 2))

    def test_modes_conflict_only_on_a_common_passage_and_every_traversal_counts(self):
        beat = Current(("pulse",), F(1, 3), "beat")
        for current in (LOOP, beat):
            self.assertTrue(self.ch.preview("dye", (current,)).possible)
        self.blocked((LOOP, beat), costs={"qi": 1})
        self.assertTrue(self.ch.preview("dye", (LOOP, replace(beat, path=("echo",)))).possible)
        twice = Current(("pulse", "echo", "pulse"), F(3, 4))
        self.assertEqual(dict(self.ch.preview("dye", (twice,)).loads)["pulse"], F(3, 2))
        self.blocked((replace(twice, load=F(4, 5)),))
        self.blocked((LOOP, replace(RELEASE, load=F(6, 7))))
        self.blocked((Current(("echo", "thread"), 1),))
        self.blocked((Current(("pulse", "pulse", "echo"), F(1, 4)),))

    def test_injury_changes_limit_without_erasing_learning(self):
        ch = self.ch
        old = ch.history("dye", "echo")
        ch.set("dye", "echo", replace(ECHO, restriction=INJURY), reason="Wrist caught")
        opened = ch.openings("dye")
        self.assertEqual((opened.independent, opened.total), (("pulse", "echo"), 2))
        self.assertEqual(ch.openings("dye", ("echo", "echo", "thread")).total, 1)
        self.blocked((LOOP,))
        ch.use("dye", (replace(LOOP, load=F(1, 2)),), reason="Small note")
        self.assertEqual(len(old), 1)
        self.assertIsNone(old[0].channel.restriction)
        ch.set("dye", "echo", replace(ECHO, opening="closed"), reason="Wrist immobilised")
        self.blocked((replace(LOOP, load=F(1, 4)),))
        self.assertEqual(ch.openings("dye").closed, ("echo",))
        self.assertTrue(ch.preview("dye", (RELEASE,)).possible)
        self.assertEqual(self.replay().channels.history("dye", "echo"), ch.history("dye", "echo"))

    def test_guide_and_actor_need_local_directed_bodies(self):
        c, ch = self.c, self.ch
        self.blocked((LOOP,), guide="dye")
        self.blocked((LOOP,), guide="aunt")
        ch.set("dye", "echo", replace(ECHO, opening="assisted"), reason="Lessons")
        self.assertEqual(ch.openings("dye").assisted, ("echo",))
        self.blocked((LOOP,))
        self.blocked((LOOP,), guide="dye")
        c.people.attach("aunt", "moth", Body("Moth"), place="loft", passive=True, reason="Visit")
        self.blocked((LOOP,), guide="aunt")
        c.people.attend("aunt", ("moth",))
        used = ch.use("dye", (LOOP,), guide="aunt", reason="Guided return")
        self.assertEqual((used.assisted, used.loops), (("echo",), (0,)))
        self.assertEqual(ch.uses("dye")[0].guide, "aunt")
        c.people.link("moth", False, reason="Roof intervenes")
        self.blocked((LOOP,), guide="aunt")
        c.people.attach("dye", "loom", Body("Loom"), place="loft", reason="Join the frame")
        c.people.attend("dye", ("loom",))
        self.rejects(ch.use, "dye", (RELEASE,), reason="Unfocused")
        c.people.set_state("dye", "dormant", reason="Winter")
        self.rejects(ch.preview, "dye", (RELEASE,))
        self.replay()

    def test_form_gift_art_and_environment_are_distinct(self):
        c, ch = self.c, self.ch
        gift = Gift("Silk ear", "inheritance", "Mother", "Leg", "Hears", "Compares",
                    "Contact", "Duets", expressions=("resonance",), traits=("spinneret",))
        c.gifts.grant("ear", "dye", gift, reason="Birth")
        c.martial.teach("feel", Art("Feel", "Test", "Weight", "Draw", "Listen", "Close",
                                    "Contact", senses=("touch",), supports=("wood", "bone")),
                        origin="Workshop")
        ch.set("dye", "pulse", replace(PULSE, traits=("spinneret",), gifts=("resonance",),
                                        requires=("taut",)), reason="Fine weave")
        trial = (replace(LOOP, art="feel"),)
        self.blocked(trial, conditions=("taut",))
        self.blocked(trial, conditions=("wood",))
        conditions = ("taut", "wood")
        self.assertTrue(ch.preview("dye", trial, conditions=conditions).possible)
        c.gifts.change("ear", replace(gift, dormant="Cold"), reason="Frost")
        self.blocked(trial, conditions=conditions + ("resonance",))
        c.gifts.change("ear", gift, reason="Sun")
        c.people.change_form("dye", Body("Human", senses=("touch",)), reason="Market")
        self.blocked(trial, conditions=conditions + ("spinneret", "resonance"))
        c.people.change_form("dye", self.form, reason="Back to work")
        ch.use("dye", trial, conditions=conditions, reason="Follow the note")
        self.assertFalse(self.replay().known("aunt"))

    def test_innate_consequence_and_atomic_failure(self):
        ch = self.ch
        costs = {"qi": F(1, 5), "seed": F(1, 7)}
        self.blocked((RELEASE,), costs=costs)
        self.rejects(ch.use, "dye", (RELEASE,), costs=costs, reason="Press", consequence=" ")
        self.rejects(ch.use, "dye", (LOOP,), reason="No cost", consequence="Spend a year")
        self.rejects(ch.use, "dye", (LOOP,), costs={"qi": 0}, reason="Zero", consequence="A year")
        price = "This shell will no longer renew."
        ch.use("dye", (RELEASE,), costs=costs, reason="Weave a new skin", consequence=price)
        entry = self.replay().reserves.history("dye", "seed")[-1]
        self.assertEqual((entry.consequence, entry.delta), (price, -F(1, 7)))

    def test_bad_inputs_preserve_history_and_balances(self):
        ch = self.ch
        for bad in (False, 0, -1, 1.5, "1/2"):
            self.rejects(Current, ("pulse",), bad)
        for bad in (False, -1, 1.5, "1/2"):
            self.rejects(replace, ECHO, capacity=bad)
            self.rejects(ch.use, "dye", (LOOP,), costs={"qi": bad}, reason="Bad charge")
        for changes in ({"opening": "maybe"}, {"start": " "}, {"traits": "leg"},
                        {"conflicts": {}}, {"conflicts": ""},
                        {"conflicts": [("soft", "soft")]}, {"conflicts": [("beat",)]},
                        {"restriction": replace(INJURY, limit=2)}, {"supply": ""}):
            self.rejects(replace, ECHO, **changes)
        self.rejects(replace, INJURY, kind="none")
        self.rejects(replace, LOOP, path=())
        self.rejects(ch.set, "gone", "echo", ECHO, reason="Unknown")
        self.rejects(ch.set, "dye", "echo", LOOP, reason="Wrong kind")
        self.rejects(ch.use, "dye", (LOOP,), reason=" ")
        self.rejects(ch.use, "dye", (LOOP,), reason="Twice", costs={"qi": 1, " qi": 1})
        for invalid in ((), (ECHO,), (Current(("missing",), 1),)):
            self.rejects(ch.use, "dye", invalid, reason="Invalid")

    def test_replay_rejects_malformed_or_impossible_commit(self):
        ch = self.ch
        ch.set("dye", "echo", replace(ECHO, restriction=INJURY), reason="Wrist")
        ch.use("dye", (replace(LOOP, load=F(1, 2)),), reason="At the limit", costs={"qi": 1})
        before = self.state()
        for path, value in (
            ((-1, 3, 0, "load"), "1"), ((-1, 3, 0, "load"), 1),
            ((-1, 3, 0, "path"), ["pulse", "pulse"]), ((-1, 3), [None]),
            ((-1, 7), {"qi": "2"}), ((-1, 7), {"qi": "1/0"}), ((-1, 7), {"qi": False}),
            ((-2, 4, "restriction", "limit"), "3"), ((-2, 4, "restriction"), "injury"),
            ((-2, 4, "opening"), "closed"), ((-2, 4, "capacity"), 1),
        ):
            with self.subTest(path=path, value=value):
                data = json.loads(before[0])
                target = data["events"]
                for key in path[:-1]:
                    target = target[key]
                target[path[-1]] = value
                with self.assertRaises(ValueError):
                    Chronicle.loads(json.dumps(data))
        self.assertEqual(before, self.state())
        self.replay()
