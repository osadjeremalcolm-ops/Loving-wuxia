"""The witness, the applicant and the keeper have different powers."""

from itertools import permutations
from types import SimpleNamespace
import unittest

from living_wuxia import Body, Chronicle, Person, Place
from living_wuxia.sovereign_courts import govern
from living_wuxia.sovereign_houses import answer, check, houses, houses_view, petition, read, trial
from living_wuxia.wayfarer_society import settle


def region(c, kind="kingdom", *, local=None):
    p = "nation/" + kind
    realm = SimpleNamespace(prefix=p, seed=kind, kind=kind, name="Western " + kind, form="fox",
                            language="River speech", territory=p + "/land", city=p + "/city",
                            seat=p + "/seat", metropolis=p + "/metropolis" if kind == "empire" else None)
    c.atlas.add_place(realm.territory, Place("sky", realm.name))
    for site in (realm.city, realm.seat, realm.metropolis):
        if site:
            c.atlas.add_place(site, Place("sky", site, parent=realm.territory))
    govern(c, realm)
    houses(c, realm, local)
    return realm


def solution(c, test):
    slips = c.admissions.standard(test).criteria
    choices = range(len(slips))
    matches = ["".join(str(i + 1) for i in order) for order in permutations(choices)
               if all(slips[a].split()[-1] == slips[b].split()[0] for a, b in zip(order, order[1:]))]
    order, = matches
    return order


class SovereignHousesTests(unittest.TestCase):
    def setUp(self):
        self.c = Chronicle()
        self.c.add_world("sky", reading=380)
        self.c.atlas.add_place("ford", Place("sky", "Upper ford"))
        for key in ("visitor", "rival"):
            self.c.people.add_person(key, Person(key), Body("Human", senses=("sight",)), place="ford")

    def replay(self):
        raw = self.c.dumps()
        self.c = Chronicle.loads(raw)
        self.assertEqual(raw, self.c.dumps())
        return self.c

    def test_separate_rolls_and_delegation_to_a_district_examiner(self):
        c = self.c
        land = SimpleNamespace(prefix="reach/a", seed="a", name="Reach", town_name="Cove", population=80,
                               language="River speech", form="fox", biome="river", size="village",
                               territory="valley", wild="grove", town="crossing")
        for place in (land.territory, land.town, land.wild):
            c.atlas.add_place(place, Place("sky", place))
        settle(c, land)
        tutor = land.prefix + "/tutor"
        for kind, rank in (("kingdom", "Great Sect"), ("dynasty", "Peak Sect"), ("empire", "Ancient Sect")):
            r = region(c, kind, local=land)
            p = r.prefix
            for code, standing in (("/academy", "Major Sect"), ("/inner", rank)):
                school = p + code
                self.assertIn(standing, c.organisations.report(school).comparisons)
                self.assertEqual(c.institutions.standings(school)[0].standing, standing)
            self.assertEqual(c.institutions.has(p + "/academy", tutor, "examine"), kind == "kingdom")
            self.assertFalse(c.institutions.has(p + "/academy", tutor, "appoint"))
            self.assertTrue(c.institutions.has(p + "/court", p + "/custodian", "hearth seal"))
            self.assertEqual(c.households.holder(p + "/house", "estate rents"), p + "/heir")
            self.assertGreaterEqual(c.history.years_since(p + "/deed"), 1200)
            if kind == "kingdom":
                c.institutions.leave(land.prefix + "/sect", tutor, "founder", by=tutor, reason="Retired.")
        self.assertEqual(self.replay().now, 0)

    def test_failed_charts_consent_and_appointment_can_cross_saves(self):
        c = self.c
        r = region(c)
        p = r.prefix
        c.atlas.locate("visitor", r.city, reason="Arrive.")
        test, opening = p + "/academy-trial", p + "/academy-seat"
        key = opening + "/offer/visitor"
        capacity = c.admissions.vacancies(opening)
        board = houses_view(c, r, r.city)
        for i, text in enumerate(c.admissions.standard(test).criteria, 1):
            self.assertIn(f"{i} {text}", board)
        petition(c, r, "visitor")
        proposal = c.admissions.offer(key).proposal
        self.assertFalse(c.social.answers(proposal))
        self.assertFalse(c.admissions.qualified(test, "visitor"))
        self.assertIn("Consent recorded", answer(c, r, "visitor", True))
        order = solution(c, test)
        self.assertIn("break", trial(c, r, "visitor", order[::-1]))
        self.assertFalse(c.admissions.findings(test, "visitor")[-1].credited)
        self.assertEqual(c.admissions.vacancies(opening), capacity)
        self.assertFalse(c.institutions.roles(p + "/academy", "visitor"))
        c = self.replay()
        trial(c, r, "visitor", order)
        self.assertFalse(c.legacies.admitted(p + "/primer", "visitor", "yard primer"))
        answer(c, r, "visitor", True)
        c = self.replay()
        self.assertEqual([s.outcome for s in c.admissions.selections(key)], ["defer", "appoint"])
        self.assertEqual(len(c.social.answers(proposal)), 1)
        self.assertEqual(c.admissions.vacancies(opening), capacity - 1)
        self.assertTrue(c.institutions.has(p + "/academy", "visitor", "read yard primer"))
        self.assertIsNone(c.organisations.primary("visitor"))
        self.assertFalse(c.legacies.glimpses(p + "/primer", "visitor"))
        c.legacies.study(p + "/primer", "visitor", "yard primer", sense="sight", observation="Three arcs.")
        with self.assertRaises(ValueError):
            c.legacies.study(p + "/primer", "visitor", "sealed corrections", sense="sight",
                             observation="A correction.")
        self.assertEqual(len(self.replay().legacies.glimpses(p + "/primer", "visitor")), 1)

    def test_both_capital_arrangements_require_the_earlier_examinations(self):
        c = self.c
        for kind in ("kingdom", "empire"):
            r = region(c, kind)
            p = r.prefix
            order = (("/archive", r.seat), ("/inner", r.metropolis or r.seat), ("/academy", r.city))
            for code, site in order:
                c.atlas.locate("visitor", site, reason="Attend the next counter.")
                petition(c, r, "visitor")
                trial(c, r, "visitor", solution(c, p + code + "-trial"))
                answer(c, r, "visitor", True)
                if code == "/inner":
                    self.assertFalse(c.institutions.roles(p + code, "visitor"))
            c.atlas.locate("visitor", r.metropolis or r.seat, reason="Return with provincial marks.")
            self.assertIn("inner disciple", answer(c, r, "visitor", True))
            self.assertTrue(c.legacies.admitted(p + "/commentary", "visitor", "inner commentary"))
            self.assertTrue(c.legacies.admitted(p + "/legacy", "visitor", "copyist's register"))
            if kind == "kingdom":
                self.assertIn("copyist's register", read(c, r, "visitor"))
            self.assertIn("inner commentary", read(c, r, "visitor"))
            self.assertFalse(c.households.kin(p + "/house", "visitor"))
            self.assertFalse(c.institutions.has(p + "/court", "visitor", "hearth seal"))
        self.replay()

    def test_archive_needs_a_present_authorised_key_holder_and_a_free_place(self):
        c = self.c
        r = region(c, "empire")
        p = r.prefix
        for who in ("visitor", "rival"):
            c.atlas.locate(who, r.seat, reason="Visit the archive.")
            petition(c, r, who)
            trial(c, r, who, solution(c, p + "/archive-trial"))
        c.households.divide(p + "/house", {"archive key": p + "/heir"}, evidence="New deed.")
        self.assertNotIn("--way trial", houses_view(c, r, r.seat))
        with self.assertRaises(ValueError):
            answer(c, r, "visitor", True)
        c.households.divide(p + "/house", {"archive key": p + "/custodian"}, evidence="Old deed.")
        c.atlas.locate(p + "/custodian", r.city, reason="Away.")
        with self.assertRaises(ValueError):
            answer(c, r, "visitor", True)
        c.atlas.locate(p + "/custodian", r.seat, reason="Back.")
        answer(c, r, "rival", True)
        with self.assertRaises(ValueError):
            answer(c, r, "visitor", True)
        self.assertIn("decline", answer(c, r, "visitor", False))
        self.assertFalse(self.replay().legacies.admitted(p + "/legacy", "visitor", "copyist's register"))

    def test_a_licensed_leaf_stays_under_supervision_after_recruitment_closes(self):
        c = self.c
        r = region(c, "empire")
        p = r.prefix
        keeper, heir = p + "/custodian", p + "/heir"
        source, page = p + "/legacy", "copyist's register"
        leaf = source + "/leaf"
        words = c.letters.edition(leaf).statement
        c.atlas.locate("visitor", r.seat, reason="Visit the archive.")
        self.assertNotIn(words, houses_view(c, r, r.seat))
        with self.assertRaises(ValueError):
            check(c, r, "visitor", "read")
        petition(c, r, "visitor")
        trial(c, r, "visitor", solution(c, p + "/archive-trial"))
        answer(c, r, "visitor", True)
        self.assertFalse(c.admissions.vacancies(p + "/archive-seat"))
        self.assertFalse(c.known("visitor", source))
        self.assertIn(words, read(c, r, "visitor"))
        self.assertFalse(c.legacies.understood(source, "visitor"))
        c.letters.hand_over(leaf, heir)
        with self.assertRaises(ValueError):
            read(c, r, "visitor")
        c.institutions.grant(p + "/archive", heir, "assistant examiner", by=keeper,
                             powers=("examine",), reason="Trained in restoration.")
        c.households.divide(p + "/house", {"archive key": heir}, evidence="Transfer of custody.")
        self.assertIn(words, read(c, r, "visitor"))
        c.legacies.access(source, "visitor", page, granted=False, reason="Reshelving.", by=heir)
        with self.assertRaises(ValueError):
            read(c, r, "visitor")
        c = self.replay()
        self.assertEqual([sample.observation for sample in c.legacies.glimpses(source, "visitor")],
                         [words, words])
        self.assertFalse(c.legacies.admitted(source, "visitor", "sealed corrections"))

    def test_invalid_actions_are_read_only_and_withdrawal_keeps_confidences(self):
        c = self.c
        r = region(c)
        p = r.prefix
        with self.assertRaises(ValueError):
            petition(c, r, "visitor")
        c.atlas.locate("visitor", r.city, reason="Arrive.")
        with self.assertRaises(ValueError):
            answer(c, r, "visitor", True)
        petition(c, r, "visitor")
        answer(c, r, "visitor", True)
        c.admissions.assess(p + "/academy-trial", "visitor", by=p + "/preceptor", evidence="Old note.",
                            reason="Ask again.", private="Confidential finding.")
        raw = c.dumps()
        self.assertNotIn("Confidential", houses_view(c, r, r.city))
        for action, order in (("trial", ""), ("trial", "113"), ("trial", "124"), ("trial", "１２３"),
                              ("petition", ""), ("accept", ""), ("decline", "123")):
            with self.assertRaises(ValueError):
                check(c, r, "visitor", action, order)
        self.assertEqual(c.dumps(), raw)
        self.assertIn("withdraw", answer(c, r, "visitor", False))
        with self.assertRaises(ValueError):
            answer(c, r, "visitor", True)
        self.replay()
