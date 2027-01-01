"""Bounded excerpts must match full memory even with overlapping subjects."""

from itertools import combinations, product
from unittest import TestCase

from living_wuxia import Body, Chronicle, Person
from living_wuxia.context_cast import portrayal
from living_wuxia.context_recall import recall
from living_wuxia.scenes import SceneRecall
from living_wuxia.two_edges import two_edges


def exchanges(c, count):
    for i in range(count):
        subject = ("price", "lesson", "material")[i % 3]
        extras = ("blade", "edge") if i % 4 else ()
        c.scenes.say(str(i), "smith", subject, f"Line {i}", to=("guest",),
                     witnesses=("son",), about=extras, source="A voice",
                     recognised_by=("guest",) if i % 5 else ())
        c.social.record("smith", "guest", ("trust", "origin")[i % 2], str(i), reason="Note")
        c.scenes.infer("smith", subject, f"Unconfirmed {i}", evidence=((subject, 0),))
    c.scenes.pause("guest", "The forge", location="A shop", last="edge",
                   company=(("smith", "Aunt Long"),))


class BoundedRecallTests(TestCase):
    def test_all_overlapping_selections_match_full_delivery_order(self):
        c = two_edges()
        exchanges(c, 45)
        data = c.dumps()
        names = ("price", "material", "edge", "blade", "promise", "absent")
        topics = c.scenes._topics["guest"]
        for size in range(1, 5):
            for subjects, limit, partner in product(combinations(names, size), (1, 3, 9, 100),
                                                     (None, "smith", "son")):
                allowed = set(c.scenes._recognised.get(("guest", partner), ()))
                groups = [[p for p in topics.get(s, ()) if not partner or p in allowed]
                          for s in subjects]
                all_positions = sorted({p for group in groups for p in group})
                chosen = set(sorted({group[-1] for group in groups if group})[-limit:])
                for p in reversed(all_positions):
                    if len(chosen) == limit:
                        break
                    chosen.add(p)
                result = recall(c, "guest", subjects, limit=limit, partner=partner)
                self.assertEqual(result.omitted, len(all_positions) - len(chosen))
                self.assertEqual([e.account for e in result.entries],
                                 [c._accounts["guest"][p] for p in sorted(chosen)])
        self.assertNotIn("Unconfirmed", c.continuity.player("price", "edge").render())
        self.assertEqual(c.dumps(), data)

    def test_attitude_order_and_last_words_are_independent_of_speaker_recognition(self):
        c = two_edges()
        exchanges(c, 25)
        c.social.record("smith", "guest", "trust", "revised", reason="A correction")
        pair = "smith", "guest"
        for session in (c, Chronicle.loads(c.dumps())):
            one = portrayal(session, "smith", ("price", "blade"), listener="guest", limit=1)
            # Latest changed aspect differs from the last aspect first mentioned.
            self.assertIn("trust · 24 → revised", one.render())
            self.assertEqual(one.memory.toward, (("origin", "23"),))
            self.assertEqual(one.memory.said_to_listener, ("Line 24",))
            self.assertEqual(one.memory.opinions[0].conclusion, "Unconfirmed 24")
            self.assertEqual(one.memory.accounts[-1], session.known("smith", "price")[-1])
            self.assertFalse(session.scenes.ground("smith", "blade", listener="son").said_to_listener)
            self.assertFalse(recall(session, "son", ("price", "blade"), partner="smith").entries)
            session.social.standing(*pair).clear()
            self.assertEqual(session.social.standing(*pair), {"trust": "revised", "origin": "23"})

    def test_excerpts_match_each_tail_and_missing_topics(self):
        c = two_edges()
        exchanges(c, 39)
        for subjects in ((), ("price",), ("price", "blade", "edge"), ("absent",)):
            full = c.scenes.ground("smith", *subjects, listener="guest")
            for limit in (1, 4, 100):
                brief = c.scenes.ground("smith", *subjects, listener="guest", limit=limit)
                self.assertEqual(brief, SceneRecall(full.accounts[-limit:], full.opinions[-limit:],
                                                    full.toward[-limit:], full.said_to_listener[-limit:]))
        self.assertFalse(c.scenes.ground("child", "none", limit=1).accounts)

    def test_inheritance_preserves_primary_topics_and_separates_later_speech(self):
        c = two_edges()
        exchanges(c, 12)
        self.assertFalse(c.known("guest", "blade"))
        self.assertTrue(c.scenes.recall("guest", "blade"))
        c.people.attach("guest", "echo", Body("Echo", senses=("hearing",)), place="forge",
                        passive=True, reason="A second hearing")
        c.people.separate("echo", Person("Metal"), share_memories=True, reason="A clear voice")
        old = recall(c, "echo", ("blade", "edge"), partner="smith", limit=2)
        c.scenes.say("new", "smith", "price", "A later offer", source="Aunt Long",
                     to=("guest",), about=("blade", "edge"), recognised_by=("guest",))
        for session in (c, Chronicle.loads(c.dumps())):
            self.assertEqual(old, recall(session, "echo", ("edge", "blade"), partner="smith", limit=2))
            newer = recall(session, "guest", ("edge", "blade"), partner="smith", limit=2)
            self.assertEqual(newer.omitted, old.omitted + 1)
            self.assertEqual(newer.entries[-1].account.statement, "A later offer")
            self.assertEqual(len(session.known("guest", "price")), len(session.known("echo", "price")) + 1)
            self.assertFalse(session.known("echo", "edge"))

    def test_short_views_do_not_read_entire_postings_or_all_previous_speech(self):
        class RecentOnly(list):
            def __iter__(self):
                raise AssertionError("scanned entire history")

            def __getitem__(self, i):
                if isinstance(i, slice):
                    if len(range(*i.indices(len(self)))) > 8:
                        raise AssertionError("copied large slice")
                elif 0 <= i < len(self) - 16:
                    raise AssertionError("scanned early account")
                return super().__getitem__(i)

            def __reversed__(self):
                for i in range(len(self) - 1, -1, -1):
                    yield self[i]

        c = two_edges()
        exchanges(c, 300)
        topics = ("price", "blade", "edge")
        pair = "smith", "guest"
        observations = (c.continuity.keeper(*topics).render(),
                        c.continuity.player(*topics, partner="smith").render())
        for index in (c.scenes._topics["guest"], c.scenes._topics["smith"],
                      c.scenes._recognised_topics["guest", "smith"]):
            for key in topics:
                index[key] = RecentOnly(index[key])
        c.scenes._opinions["smith"] = RecentOnly(c.scenes._opinions["smith"])
        c.scenes._past_words[pair] = RecentOnly(c.scenes._past_words[pair])
        c.social._views[pair] = RecentOnly(c.social._views[pair])
        self.assertEqual(observations, (c.continuity.keeper(*topics).render(),
                                        c.continuity.player(*topics, partner="smith").render()))
        c.scenes.pause("guest", "Still here", location="Forge", last="edge")
        self.assertEqual(c.scenes.resume().last.statement, "Line 299")
