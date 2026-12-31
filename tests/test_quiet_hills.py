"""Two houses can play a tune. The guests still choose where to go."""

from dataclasses import replace
import unittest

from living_wuxia import Chronicle
from living_wuxia.quiet_hills import cut_wax, quiet_hills


def accept(c, proposal):
    for person in c.social.proposal(proposal).participants:
        c.social.answer(proposal, person, "accept")


def give_pearl(c, *, agreement="inheritance"):
    return c.gifts.move(
        "pearl", "granddaughter", agreement=agreement, permission="At both women's request",
        cost="Lin Xi loses her means of counting the approaching guests.",
        reason="Lin Xi puts the pearl into Lin Yan's hand.",
    )


class QuietHillsTests(unittest.TestCase):
    def test_unanswered_offers_and_family_accounts_are_not_a_ruling(self):
        c = quiet_hills()
        self.assertEqual(c.gifts.held("grandmother"), ("pearl",))
        self.assertEqual(c.gifts.expressions("grandmother"), {"snowfall", "winter-spirits"})
        self.assertFalse(c.gifts.held("granddaughter"))
        self.assertTrue(c.people.practice("granddaughter", "listening").qualified)
        self.assertTrue(c.known("grandmother", "invitation"))
        self.assertFalse(c.known("artisan", "invitation"))
        with self.assertRaises(KeyError):
            c.fact("invitation")
        for key in ("inheritance", "wax"):
            self.assertEqual(c.social.answers(key), ())
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_the_artisan_and_both_relatives_choose_independently(self):
        c = quiet_hills()
        c.social.answer("wax", "artisan", "accept")
        c.social.answer("wax", "granddaughter", "accept")
        c.social.answer("wax", "grandmother", "decline")
        before = c.dumps()
        with self.assertRaises(ValueError):
            cut_wax(c)
        self.assertEqual(c.dumps(), before)
        c.social.answer("wax", "grandmother", "accept")
        c.social.answer("wax", "artisan", "withdraw")
        with self.assertRaises(ValueError):
            cut_wax(c)
        c.social.answer("wax", "artisan", "accept")
        c.people.set_state("artisan", "dormant", reason="Fell asleep")
        with self.assertRaises(ValueError):
            cut_wax(c)
        c.people.set_state("artisan", "active", reason="Woke up")
        trip = c.atlas.plan("old-house", "new-house")
        c.atlas.travel("granddaughter", trip.legs[0])
        with self.assertRaises(ValueError):
            cut_wax(c)
        self.assertFalse(c.gifts.held("granddaughter"))

    def test_copy_leaves_the_pearl_and_an_open_question(self):
        c = quiet_hills()
        accept(c, "wax")
        c.advance(40)
        hearing = c.people.practice("granddaughter", "listening")
        impression = cut_wax(c)
        self.assertEqual(impression.when, 40)
        self.assertEqual(impression.agreement, "wax")
        self.assertEqual(impression.source, "pearl")
        self.assertEqual(c.gifts.held("grandmother"), ("pearl",))
        self.assertEqual(c.gifts.held("granddaughter"), ("wax",))
        self.assertEqual(c.gifts.expressions("granddaughter"), {"snowfall"})
        self.assertEqual(c.gifts.expressions("grandmother"), {"snowfall", "winter-spirits"})
        self.assertEqual(c.people.practice("granddaughter", "listening"), hearing)
        self.assertEqual(c.culture.circle("snow-table", "cook"), {"grandmother"})
        self.assertFalse(c.social.agreed("inheritance"))
        with self.assertRaises(KeyError):
            c.fact("invitation")
        save = c.dumps()
        with self.assertRaises(ValueError):
            cut_wax(c)
        self.assertEqual(c.dumps(), save)
        copy = Chronicle.loads(save)
        self.assertEqual(copy.gifts.history("wax"), (impression,))
        self.assertEqual(copy.dumps(), save)
        copy.tell("granddaughter", "invitation", "Two guests at the upper hearth",
                  "Why did nobody tell us there would be two suppers?")
        self.assertEqual(len(copy.known("granddaughter", "invitation")), 2)
        self.assertEqual(len(copy.known("grandmother", "invitation")), 1)
        self.assertEqual(copy.gifts.holder("pearl"), "grandmother")

    def test_handing_over_the_pearl_moves_no_attunement_or_office(self):
        c = quiet_hills()
        accept(c, "inheritance")
        self.assertEqual(c.gifts.holder("pearl"), "grandmother")
        moved = give_pearl(c)
        self.assertEqual((moved.donor, moved.owner), ("grandmother", "granddaughter"))
        self.assertEqual(c.gifts.held("granddaughter"), ("pearl",))
        self.assertFalse(c.gifts.expressions("grandmother"))
        self.assertFalse(c.gifts.expressions("granddaughter"))
        self.assertEqual(c.culture.circle("snow-table", "cook"), {"grandmother"})
        accept(c, "wax")
        with self.assertRaises(ValueError):
            cut_wax(c)
        elder_body = c.people.body("grandmother")
        new_body = c.people.body("granddaughter")
        c.people.change_form("granddaughter", replace(new_body, traits=elder_body.traits),
                             reason="After a winter of listening with Lin Xi")
        self.assertIn("winter-spirits", c.gifts.expressions("granddaughter"))
        self.assertFalse(c.gifts.expressions("grandmother"))
        with self.assertRaises(KeyError):
            c.fact("invitation")
        restored = Chronicle.loads(c.dumps())
        self.assertEqual(restored.gifts.history("pearl"), c.gifts.history("pearl"))
        self.assertEqual(restored.gifts.held("granddaughter"), ("pearl",))

    def test_approval_requires_both_owners_and_can_be_withdrawn(self):
        c = quiet_hills()
        c.social.propose("unrelated", "artisan", ("granddaughter",), "Buy more wax")
        with self.assertRaises(ValueError):
            c.gifts.bind("unrelated", "pearl", "granddaughter")
        accept(c, "unrelated")
        with self.assertRaises(ValueError):
            give_pearl(c, agreement="unrelated")
        accept(c, "wax")
        with self.assertRaises(ValueError):
            give_pearl(c, agreement="wax")
        accept(c, "inheritance")
        c.social.answer("inheritance", "granddaughter", "withdraw")
        saved = c.dumps()
        with self.assertRaises(ValueError):
            give_pearl(c)
        self.assertEqual(c.dumps(), saved)
        self.assertEqual(c.gifts.owner("pearl"), "grandmother")

    def test_agreement_cannot_be_reused_or_redirected_after_reload(self):
        c = quiet_hills()
        accept(c, "wax")
        cut_wax(c)
        c = Chronicle.loads(c.dumps())
        saved = c.dumps()
        with self.assertRaises(ValueError):
            c.gifts.copy("pearl", "second", "granddaughter", c.gifts.get("wax"),
                         permission="Same promise", agreement="wax", cost="More wax",
                         reason="Make a spare")
        with self.assertRaises(ValueError):
            c.gifts.bind("wax", "pearl", "granddaughter")
        self.assertEqual(c.dumps(), saved)
        accept(c, "inheritance")
        c.gifts.change("pearl", replace(c.gifts.get("pearl"), dormant="A crack appeared"),
                       reason="The pearl fell")
        with self.assertRaises(ValueError):
            give_pearl(c)
