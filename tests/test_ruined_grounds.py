"""A place to start a sect does not confer an old sect's assets or followers."""

from unittest import TestCase

from living_wuxia import (Body, Chronicle, Crop, Facility, Person, Service,
                          Stage, new_campaign, verify_campaign)
from living_wuxia.origin_regions import REGIONS
from living_wuxia.ruined_grounds import begin_repair


def opening(origin="roof", **options):
    return new_campaign(origin=origin, choices=dict(
        age=20, gender="Male", people="human", founding="ruined-sect", **options), seed=4)


class RuinedGroundsTests(TestCase):
    def test_the_roll_counts_the_founder_once_and_nobody_else(self):
        for origin in REGIONS:
            with self.subTest(origin=origin):
                c = opening(origin, school="Falling Rain Sect", coins=9)
                self.assertEqual(c.atlas.position("player"), "beyond")
                self.assertEqual(c.institutions.get("founding").name, "Falling Rain Sect")
                self.assertEqual(c.organisations.primary("player"), "founding")
                self.assertEqual(c.organisations.report("founding").direct, 1)
                self.assertEqual(c.institutions.members("founding"), {"player"})
                self.assertEqual(c.institutions.members("founding", "sect master"), {"player"})
                self.assertFalse(c.institutions.members("founding", "outer disciple"))
                self.assertEqual(c.admissions.vacancies("founding/intake"), 0)
                self.assertEqual(c.markets.balance("player"), 9)
                self.assertEqual(c.markets.entries("founding"), ())
                self.assertEqual(c.households.unpaid("founding"), ())
                self.assertFalse(c.districts.history("founding/roof"))
                self.assertFalse(c.atlas.claims("beyond", "sect lease"))
                self.assertNotIn("Falling Rain Sect", c.surveys.history("beyond")[0].state.purpose)
                with self.assertRaises(KeyError):
                    c.legacies.get("founding/manual")
                self.assertEqual(verify_campaign(c.dumps()).stop, "scene")

    def test_first_repair_requires_authority_materials_and_elapsed_time(self):
        c = opening(coins=8)
        c.people.add_person("roofer", Person("Wu", occupations=("Carpenter",)), Body("Human"),
                            place="beyond")
        c.services.set("rafters", Service("beyond", "Brace the bay", 3, provider="roofer"),
                       reason="Wu has agreed to a half-hour trial.")
        c.harvest.reap("cane", Crop("Cane", "pole", "beyond", "player", 1, 2, "Local grower",
                                    "Player", "player", "None", "Paid for on delivery."))
        stage = Stage("Brace the east bay", "rafters", "Test the pegs.", 30, (("cane", 2),))
        before = c.dumps()
        with self.assertRaisesRegex(ValueError, "authority"):
            begin_repair(c, stage, by="roofer")
        self.assertEqual(c.dumps(), before)
        lost = Chronicle.loads(before)
        lost.atlas.set_claim("founding/ground", None, reason="The grant was withdrawn.")
        with self.assertRaisesRegex(ValueError, "permission"):
            begin_repair(lost, stage, by="player")
        self.assertEqual(lost.harvest.available("cane"), 2)
        c.markets.pay("player", "roofer", 3, "Agreed trial.")
        begin_repair(c, stage, by="player")
        self.assertEqual(c.harvest.available("cane"), 0)
        self.assertEqual(c.markets.balance("player"), 5)
        with self.assertRaisesRegex(ValueError, "time"):
            c.districts.finish("founding/roof", "Too early.")
        c.scenes.pause("player", "Wu has set the props.", location="Outer court")
        c = Chronicle.loads(c.dumps())
        c.exploration.go("rest")
        work = c.districts.finish("founding/roof", "One bay stays dry.", uses=("shelter",))
        c.rosters.provide("east", "founding", Facility("beyond", work.finding, work.uses),
                          by="player", reason="The first inspection passed.")
        c = Chronicle.loads(c.dumps())
        self.assertEqual(c.rosters.facility("east").features, ("shelter",))
        self.assertEqual(c.admissions.vacancies("founding/intake"), 0)
        self.assertEqual(c.institutions.members("founding"), {"player"})

    def test_a_pupil_still_needs_support_and_agreement(self):
        c = opening()
        c.people.add_person("pupil", Person("Lin"), Body("Human"), place="beyond")
        offer = c.admissions.invite("first", "founding/intake", "pupil", by="player")

        def appoint():
            c.admissions.decide("first", "appoint", by="player", reason="First intake.")

        with self.assertRaisesRegex(ValueError, "place"):
            appoint()
        c.organisations.support("founding/intake", beds=0, commuters=1, meals=1, teaching=1,
                                evidence="A visiting teacher and lunch at the pupil's home.")
        with self.assertRaisesRegex(ValueError, "assent"):
            appoint()
        c = Chronicle.loads(c.dumps())
        c.social.answer(offer.proposal, "pupil", "accept")
        appoint()
        c = Chronicle.loads(c.dumps())
        self.assertEqual(c.institutions.members("founding", "outer disciple"), {"pupil"})
        self.assertEqual(c.organisations.report("founding").direct, 2)
        self.assertEqual(c.admissions.vacancies("founding/intake"), 0)
