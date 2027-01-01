"""A short memory should still distinguish a quotation, a guess and a fact."""

import unittest

from living_wuxia import Body, Chronicle, Person
from living_wuxia.context_recall import recall
from living_wuxia.crooked_hinge import bargain, crooked_hinge
from living_wuxia.oven_snow import oven_snow
from living_wuxia.two_edges import two_edges


class ContextRecallTests(unittest.TestCase):
    def test_recall_both_prices_without_the_private_intentions(self):
        c = crooked_hinge()
        bargain(c, agree=False)
        raw = c.dumps()
        memory = recall(c, "worker", ("hinge", "wages"))
        self.assertEqual([item.outgoing for item in memory.entries], [True, False])
        self.assertEqual(memory.lines(), ("Own words — Six till noon, Auntie. Will that do?",
                                          "Auntie Gou — Five, and I make tea."))
        self.assertEqual(memory.omitted, 0)
        self.assertNotIn("roof tile", memory.render())
        self.assertNotIn("birthday", memory.render())
        self.assertEqual(raw, c.dumps())
        self.assertEqual(memory, recall(Chronicle.loads(raw), "worker", ("wages", "hinge")))

    def test_different_blades_and_different_accounts(self):
        c = two_edges()
        c.scenes.infer("guest", "reed", "The wheel explains everything.", evidence=(("reed", 0),))
        result = recall(c, "guest", ("reed", "fee"))
        self.assertEqual(tuple(e.account for e in result.entries), c.scenes.recall("guest", "reed"))
        self.assertEqual([e.account.source for e in result.entries], ["Old He", "Aunt Long", "Young He"])
        self.assertNotIn("point back", result.render())
        self.assertNotIn("repair plug", result.render())
        self.assertNotIn("explains everything", result.render())
        self.assertFalse(recall(c, "child", ("reed", "fee")).lines())

    def test_multiple_topics_do_not_bury_the_old_promise_or_double_count(self):
        c = two_edges()
        for i in range(40):
            c.tell("guest", "reed", "Hammer strokes", f"Strike {i}")
        result = recall(c, "guest", ("reed", "school", "promise", "edge"), limit=3)
        self.assertEqual([e.account.statement for e in result.entries],
                         ["I'll fetch Leaf at the third bell.", "Wait a moment, which He do you mean?",
                          "Strike 39"])
        self.assertEqual(result.omitted, len(c.scenes.recall(
            "guest", "reed", "school", "promise", "edge")) - 3)
        self.assertIn(str(result.omitted), result.lines()[-1])
        self.assertEqual(recall(c, "guest", ("promise", "reed"), limit=1).entries,
                         result.entries[-1:])

    def test_a_fragment_and_an_unrecognised_source_stay_that_way(self):
        c = oven_snow()
        self.assertEqual(recall(c, "porter").lines(), ("A muffled voice — Yao",))
        self.assertFalse(recall(c, "porter", ("sketch",)).entries)
        self.assertFalse(recall(c, "porter", partner="guest").entries)
        self.assertFalse(recall(c, "guest", partner="nan").entries)
        self.assertNotIn("brown", recall(c, "guest", ("coat",)).render())

    def test_same_words_same_minute_only_one_recognised_voice(self):
        c = two_edges()
        c.background.protect("guest")
        words = " Wait.  No, wait! "
        for key, who in (("one", "smith"), ("two", "son")):
            c.scenes.say(key, who, "price", words, source="A voice", to=("guest",),
                         about=("fee",), recognised_by=("guest",) if key == "one" else ())
        c.tell("guest", "price", "A voice", words)
        raw = c.dumps()
        for copy in (c, Chronicle.loads(raw)):
            recognised = recall(copy, "guest", ("fee", "price"), partner="smith")
            self.assertEqual(recognised.render(), "A voice — " + words)
            self.assertIs(recognised.entries[0].account, copy.known("guest", "price")[0])
            self.assertFalse(recall(copy, "guest", partner="son").entries)
            self.assertFalse(recall(copy, "guest", ("reed",), partner="smith").entries)
            self.assertEqual(len(recall(copy, "guest", ("price",)).entries), 3)
            self.assertEqual(copy.dumps(), raw)

    def test_recognition_follows_only_shared_memories(self):
        for share in (True, False):
            c = two_edges()
            c.people.attach("guest", "echo", Body("Echo", senses=("hearing",)), place="forge",
                            passive=True, reason="The sound of the hammer.")
            c.scenes.say("call", "son", "hour", "At noon.", source="The runner", to=("guest",),
                         witnesses=("echo",), recognised_by=("guest",))
            c.people.separate("echo", Person("Flint"), share_memories=share, reason="Awakening")
            c.scenes.say("later", "son", "hour", "After noon.", source="The runner",
                         to=("guest",), recognised_by=("guest",))
            c = Chronicle.loads(c.dumps())
            self.assertEqual(len(recall(c, "guest", partner="son").entries), 2)
            result = recall(c, "echo", partner="son")
            self.assertEqual(result.lines(), ("The runner — At noon.",) if share else ())

    def test_unrelated_chronicle_length_does_not_force_a_scan(self):
        class IndexedOnly(list):
            def __iter__(self):
                raise AssertionError("scanned the full witness history")

            def __getitem__(self, i):
                if isinstance(i, slice):
                    raise AssertionError("copied witness history")
                return super().__getitem__(i)

        c = two_edges()
        for i in range(10000):
            c.tell("guest", "noise", "Market", str(i))
        c._accounts["guest"] = IndexedOnly(c._accounts["guest"])
        self.assertEqual(len(recall(c, "guest", ("promise",)).entries), 1)
        self.assertEqual(recall(c, "guest", ("noise",), limit=2).omitted, 9998)
        self.assertEqual(recall(c, "guest", limit=1).entries[0].account.statement, "9999")

    def test_reject_ambiguous_options_without_mutation(self):
        c = two_edges()
        raw = c.dumps()
        for options in ({"subjects": "reed"}, {"subjects": ("reed", "reed")},
                        {"partner": " "}, {"limit": True}, {"limit": 0}, {"limit": -1}):
            with self.assertRaises((ValueError, TypeError)):
                recall(c, "guest", **options)
        self.assertEqual(raw, c.dumps())
