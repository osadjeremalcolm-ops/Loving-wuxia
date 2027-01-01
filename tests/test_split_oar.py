"""Two rivals can enter together while the player is miles downstream."""

import unittest

from living_wuxia.chronicle import Chronicle
from living_wuxia.split_oar import before_race, split_oar


class SplitOarTests(unittest.TestCase):
    def test_actual_aid_changes_one_aspect_after_the_second_gift(self):
        c = split_oar()
        self.assertEqual([(f.when, f.payer, f.amount) for f in c.markets.entries("tan")],
                         [(5, "xiu", 2), (10, "xiu", 2)])
        self.assertEqual((c.markets.balance("xiu"), c.markets.balance("tan")), (3, 4))
        history = c.social.history("tan", "xiu")
        self.assertEqual([change.when for change in history if change.aspect == "neighbours"],
                         [10])
        self.assertEqual(c.social.standing("tan", "xiu")["racing"], "rival")
        self.assertEqual(c.social.standing("tan", "xiu")["steering"], "sure hands")
        self.assertEqual(c.social.standing("tan", "xiu")["neighbours"], "stands by the family")
        self.assertEqual(c.social.standing("xiu", "tan")["crew"], "partner")
        self.assertNotIn("neighbours", c.social.standing("xiu", "tan"))
        self.assertEqual(c.network.contacts("xiu", aspect="crew", view="partner", mutual=True),
                         ("tan",))
        aids = [r for r in c.relationships.history("tan", "xiu") if r.event == "aid"]
        self.assertEqual(aids[0].shifts, ())
        self.assertEqual(aids[1].shifts[0].causes, tuple(r.origin for r in aids))

    def test_one_less_copper_can_change_the_reply_and_the_application(self):
        rich, short = split_oar(), split_oar(helped=False)
        pair = "activity/pair/1"
        self.assertEqual(rich.social.proposal(pair), short.social.proposal(pair))
        self.assertEqual(rich.personality.profiles("tan"), short.personality.profiles("tan"))
        self.assertEqual(rich.personality.goals("reply"), short.personality.goals("reply"))
        self.assertEqual(rich.personality.goals("tag"), short.personality.goals("tag"))
        self.assertEqual((short.markets.balance("xiu"), short.markets.balance("tan")), (4, 2))
        self.assertIsNone(short.background.history("cloth")[0].choice.action)
        self.assertNotIn("neighbours", short.social.standing("tan", "xiu"))
        self.assertEqual(short.social.standing("xiu", "tan")["crew"], "racing separately")
        self.assertEqual(short.network.contacts("xiu", aspect="crew", mutual=True), ())
        for c, reply, goal, line in ((rich, "accept", "partnership", "enter us together"),
                                     (short, "decline", "independence", "Just me")):
            self.assertEqual([(a.when, a.person, a.decision) for a in c.social.answers(pair)],
                             [(13, "xiu", "accept"), (16, "tan", reply)])
            self.assertEqual(c.social.agreed(pair), reply == "accept")
            self.assertEqual(c.personality.history("reply")[0].motive, goal)
            self.assertIn(line, c.scenes.resume().last.statement)

    def test_both_gifts_still_cannot_buy_tans_assent(self):
        c = before_race()
        stop = c.background.run(limit=3)
        self.assertEqual((stop.reason, c.now), ("limit", 13))
        self.assertEqual([a.person for a in c.social.answers("activity/pair/1")], ["xiu"])
        self.assertEqual(c.markets.balance("tan"), 4)
        c.social.record("tan", "xiu", "steering", "unsafe",
                        reason="Tan sees Xiu's hand tremble on the tiller.")
        c = Chronicle.loads(c.dumps())
        self.assertEqual(c.background.run().due, ("review/tag/1",))
        self.assertEqual(c.social.standing("tan", "xiu")["neighbours"], "stands by the family")
        self.assertEqual(c.social.answers("activity/pair/1")[-1].decision, "decline")
        self.assertIn("Just me", c.known("clerk", "tag")[0].statement)

    def test_losing_the_second_body_does_not_broadcast_or_undo_the_agreement(self):
        c = before_race()
        self.assertEqual(c.background.run(limit=4).when, 16)
        c.people.lose_body("fisher", reason="A hawk breaks the cedar neck.")
        self.assertEqual(c.background.run().reason, "endpoint")
        self.assertTrue(c.social.agreed("activity/pair/1"))
        self.assertEqual(c.known("clerk"), ())
        self.assertFalse(c.background.history("tag")[0].choice.action)
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_offscreen_meeting_stays_private_even_when_the_bird_speaks(self):
        for helped in (False, True):
            c = split_oar(helped=helped)
            self.assertEqual(c.atlas.position("clerk"), "lock")
            self.assertEqual(c.atlas.position("xiu"), "shed")
            self.assertEqual(c.atlas.position("tan"), "shed")
            self.assertEqual(c.atlas.position("fisher"), "lock")
            self.assertEqual(c.people.owner("fisher"), "xiu")
            self.assertEqual(c.scenes.speech("activity/tag/1").body, "fisher")
            self.assertEqual(c.scenes.speech("activity/tag/1").to, ("clerk",))
            self.assertEqual(c.known("clerk"), (c.scenes.resume().last,))
            self.assertEqual(c.known("clerk", "pair"), ())
            self.assertEqual(c.known("tan", "tag"), ())
            self.assertNotIn("Mother", c.scenes.inspect())
            self.assertNotIn("splints", c.scenes.inspect())

    def test_household_can_shape_the_choice_without_receiving_the_news(self):
        c = split_oar()
        self.assertEqual(c.network.route("xiu", "mother", max_hops=2).people,
                         ("xiu", "tan", "mother"))
        self.assertIsNone(c.network.route("mother", "xiu", max_hops=2))
        pair = c.network.pair("tan", "mother", house="willow")
        self.assertEqual([k.relation for k in pair.kin], ["daughter"])
        self.assertEqual(pair.outward.standing["rivercraft"], "trusts her eye")
        self.assertEqual(c.atlas.position("mother"), "stall")
        self.assertTrue(c.known("tan", "winter-advice"))
        self.assertFalse(c.known("xiu", "winter-advice"))
        self.assertFalse(c.known("mother"))
        self.assertEqual(c.markets.balance("mother"), 0)

    def test_resume_leaves_tag_unclaimed_and_never_answers_for_the_clerk(self):
        for helped in (False, True):
            raw = split_oar(helped=helped).dumps()
            c = Chronicle.loads(raw)
            self.assertEqual(c.scenes.resume().clock, "05:20")
            self.assertEqual(c.background.run().reason, "question")
            self.assertEqual(c.intervals.due(), ("review/tag/1",))
            self.assertEqual([a.person for a in c.social.answers("activity/tag/1")], ["xiu"])
            self.assertFalse(c.social.agreed("activity/tag/1"))
            self.assertEqual(c.dumps(), raw)

    def test_clerk_can_refuse_without_dissolving_the_crews_agreement(self):
        c = split_oar()
        c.social.answer("activity/tag/1", "clerk", "decline")
        c.intervals.resolve("review/tag/1", "Keep the last tag on its hook.")
        c.intervals.end("Close the desk.")
        c = Chronicle.loads(c.dumps())
        self.assertTrue(c.social.agreed("activity/pair/1"))
        self.assertFalse(c.social.agreed("activity/tag/1"))
        self.assertEqual(c.social.standing("xiu", "tan")["crew"], "partner")
        self.assertEqual(c.now, 20)
