"""Scale VIII. Count people once, keep their roles, and honour supported places."""

from dataclasses import replace
import json
import unittest

from living_wuxia import Body, Chronicle, Institution, Opening, Person, Place
from living_wuxia.organisations import MemberGroup


PUPIL = MemberGroup("pupil", 1, 1, "quay")


class OrganisationTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        self.o = c.organisations
        c.add_world("sky")
        for place in ("quay", "island"):
            c.atlas.add_place(place, Place("sky", place))
        for name, rank in (("lin", 2), ("wu", 0), ("mei", 1), ("jun", None)):
            c.people.add_person(name, Person(name), Body("Human"), place="quay")
            if rank is not None:
                c.progression.establish(name, rank, basis="First examination")
        for key, founder in (("reed", "lin"), ("stone", "wu")):
            hall = Institution(key, "School", "quay", "Ferry lessons", "Dues", "Crews", "Row")
            c.institutions.found(key, hall, founder=founder, reason="The ferry needs hands",
                                 powers=("appoint", "dismiss", "reform"))

    def opening(self, key="spring", school="reed", by="lin", capacity=3):
        self.c.admissions.open(key, school, Opening("pupil", capacity, "Trial",
                                                   "Board", ("Row",), key), by=by)

    def reject(self, action, *args, **kwargs):
        before = self.c.dumps()
        reports = [self.o.report(k) for k in ("reed", "stone")]
        with self.assertRaises((KeyError, TypeError, ValueError)):
            action(*args, **kwargs)
        self.assertEqual(self.c.dumps(), before)
        self.assertEqual([self.o.report(k) for k in ("reed", "stone")], reports)

    def replay(self):
        raw = self.c.dumps()
        restored = Chronicle.loads(raw)
        self.assertEqual(restored.dumps(), raw)
        for key in ("reed", "stone"):
            self.assertEqual(restored.organisations.report(key), self.o.report(key))
        return restored

    def test_roll_merges_only_matching_groups_and_counts_each_named_member_once(self):
        c, o = self.c, self.o
        c.institutions.grant("reed", "lin", "teacher", by="lin", reason="First lesson")
        c.institutions.grant("reed", "jun", "pupil", by="lin", reason="Enrolled")
        rows = [replace(PUPIL, people=40), replace(PUPIL, rank=0, people=7),
                replace(PUPIL, people=50), replace(PUPIL, station="island")]
        opening = o.census("reed", rows, source="Branch rolls")
        rows.clear()
        self.assertEqual(opening.groups, (replace(PUPIL, people=90),
                                          replace(PUPIL, rank=0, people=7),
                                          replace(PUPIL, station="island")))
        report = o.report("reed")
        self.assertEqual(report.named, {"lin", "jun"})
        self.assertEqual(report.unknown, {"jun"})
        self.assertEqual((report.direct, report.conventional, report.cultivators), (100, 7, 92))
        self.assertEqual(o.occupied("reed", "pupil"), 99)
        self.assertEqual(report.comparisons, ("Mortal Sect", "Minor Sect"))
        c.progression.establish("jun", 4, basis="The family opens the old record")
        self.assertEqual(o.report("reed").comparisons, ("Minor Sect",))
        self.assertEqual(o.report("reed").strongest, 4)
        self.assertEqual(c.institutions.standings("reed"), ())
        c.progression.change("jun", "regression", surviving=1, functions=(),
                             basis="Foundation lost", reason="Collapse")
        self.assertEqual(o.report("reed").ranks[:3], (7, 92, 1))
        self.assertEqual(o.report("reed").strongest, 2)
        self.assertEqual(o.history("reed"), (opening,))
        self.assertEqual(self.replay().organisations.report("reed").direct, 100)

    def test_invalid_or_duplicate_census_cannot_replace_the_roll(self):
        for changes in (dict(rank=True), dict(rank=21), dict(rank=-1), dict(people=0),
                        dict(people=1.5), dict(role="  "), dict(station="")):
            with self.subTest(changes=changes), self.assertRaises((TypeError, ValueError)):
                replace(PUPIL, **changes)
        for bad in ("branch", replace(PUPIL, station="unmapped")):
            self.reject(self.o.census, "reed", [PUPIL, bad], source="Unconfirmed")
        count = 10**12
        self.o.census("reed", [replace(PUPIL, people=count)], source="Whole lineage")
        self.reject(self.o.census, "reed", (), source="Fresh list")
        self.assertEqual(self.replay().organisations.report("reed").direct, count + 1)

    def test_changes_preserve_posts_and_history_and_check_net_role_growth(self):
        c, o = self.c, self.o
        first = o.census("reed", [PUPIL, PUPIL], source="Two pupils")
        self.opening()
        o.support("spring", beds=1, commuters=1, meals=2, teaching=3, evidence="Two lunches")
        self.assertEqual(c.admissions.vacancies("spring"), 0)
        self.reject(o.change, "reed", add=[PUPIL], evidence="No space")
        self.reject(o.change, "reed", remove=[PUPIL], add=[PUPIL], evidence="No change")
        promoted = replace(PUPIL, rank=2, station="island")
        c.advance(60)
        second = o.change("reed", remove=[PUPIL], add=[promoted], evidence="New posting")
        self.assertEqual(second.when, 60)
        self.assertEqual(o.occupied("reed", "pupil"), 2)
        self.reject(o.change, "reed", remove=[PUPIL, PUPIL], add=[promoted], evidence="Wrong rank")
        self.reject(o.change, "reed", remove=[promoted], add=[PUPIL, PUPIL], evidence="No space")
        self.assertEqual(o.history("reed"), (first, second))
        third = o.change("reed", remove=[promoted], add=[replace(promoted, role="tutor")],
                         evidence="First appointment")
        self.assertEqual(c.admissions.vacancies("spring"), 1)
        self.assertEqual(o.report("reed").direct, 3)
        self.assertEqual(self.replay().organisations.history("reed"), (first, second, third))

    def test_transfer_is_atomic_across_institutions_and_keeps_the_station(self):
        o = self.o
        branch = replace(PUPIL, station="island")
        reed = o.census("reed", [branch, branch], source="The old branch")
        stone = o.census("stone", [], source="The new school")
        self.opening(school="stone", by="wu", capacity=1)
        for school, members in (("stone", []), ("stone", [PUPIL]), ("reed", [branch]),
                                ("stone", [branch, branch])):
            self.reject(o.transfer, "reed", school, members, evidence="Bad division")
            self.assertEqual(o.history("reed"), (reed,))
            self.assertEqual(o.history("stone"), (stone,))
        o.transfer("reed", "stone", [branch], evidence="The crews divide the school")
        self.assertEqual(o.report("reed").groups, (branch,))
        self.assertEqual(o.report("stone").groups, (branch,))
        self.assertEqual(o.report("reed").direct + o.report("stone").direct, 4)
        self.assertEqual(self.replay().admissions.vacancies("spring"), 0)

    def test_identification_fills_no_new_seat_and_grants_no_extra_authority(self):
        c, o = self.c, self.o
        o.census("reed", [PUPIL, PUPIL], source="Sealed class list")
        self.opening(capacity=2)
        before = o.report("reed")
        for group, who, by in ((PUPIL, "wu", "lin"), (PUPIL, "mei", "wu"),
                               (PUPIL, "jun", "lin"), (replace(PUPIL, people=2), "mei", "lin"),
                               (replace(PUPIL, station="island"), "mei", "lin")):
            self.reject(o.identify, "reed", group, who, by=by, evidence="Mistaken identity")
        role = o.identify("reed", PUPIL, "mei", by="lin", evidence="A matching tally")
        self.assertEqual((role.person, role.role, role.powers), ("mei", "pupil", ()))
        self.assertEqual(o.report("reed").ranks, before.ranks)
        self.assertEqual(o.report("reed").groups, (PUPIL,))
        self.assertEqual(o.occupied("reed", "pupil"), 2)
        self.assertEqual(c.admissions.vacancies("spring"), 0)
        self.reject(o.identify, "reed", PUPIL, "mei", by="lin", evidence="Second entry")
        self.assertIsNone(self.replay().organisations.primary("mei"))

    def test_primary_is_one_current_tie_even_with_overlapping_posts_and_schools(self):
        c, o = self.c, self.o
        self.reject(o.affiliate, "mei", "reed", evidence="A visitor")
        for role in ("pupil", "pilot"):
            c.institutions.grant("reed", "mei", role, by="lin", reason="Signed")
        c.institutions.grant("stone", "mei", "guest", by="wu", reason="Exchange")
        o.affiliate("mei", "stone", evidence="First declaration")
        o.affiliate("mei", None, evidence="Considering a transfer")
        self.assertIsNone(o.primary("mei"))
        o.affiliate("mei", "reed", evidence="New primary")
        self.assertEqual(o.primary(" mei "), "reed")
        self.assertEqual((o.report("reed").direct, o.report("stone").direct), (2, 2))
        c.institutions.leave("reed", "mei", "pupil", by="mei", reason="Finished study")
        self.assertEqual(o.primary("mei"), "reed")
        c.institutions.leave("reed", "mei", "pilot", by="mei", reason="Retired")
        self.assertIsNone(o.primary("mei"))
        c.institutions.grant("reed", "mei", "guest", by="lin", reason="Home visit")
        self.assertIsNone(self.replay().organisations.primary("mei"))

    def test_dissolution_ends_active_membership_without_erasing_the_earlier_count(self):
        c, o = self.c, self.o
        old = o.census("reed", [PUPIL], source="First school")
        o.affiliate("lin", "reed", evidence="Founder")
        self.opening()
        c.institutions.revise("reed", c.institutions.get("reed"), by="lin", action="dissolve",
                              reason="The ferry moves", effects=("Close the school",))
        self.assertEqual(o.report("reed").direct, 0)
        self.assertEqual(o.occupied("reed", "pupil"), 0)
        self.assertEqual(c.admissions.vacancies("spring"), 0)
        self.assertIsNone(o.primary("lin"))
        self.reject(o.change, "reed", add=[PUPIL], evidence="Too late")
        self.reject(o.affiliate, "lin", "reed", evidence="Too late")
        self.assertEqual(self.replay().organisations.history("reed"), (old,))

    def test_death_reduces_membership_but_the_post_needs_release(self):
        c, o = self.c, self.o
        c.institutions.grant("reed", "mei", "pupil", by="lin", reason="Enrolled")
        o.affiliate("mei", "reed", evidence="School register")
        self.opening(capacity=1)
        c.people.set_state("mei", "ended", reason="Lost at sea")
        self.assertEqual(o.report("reed").named, {"lin"})
        self.assertIsNone(o.primary("mei"))
        self.assertEqual(c.admissions.vacancies("spring"), 0)
        c.institutions.leave("reed", "mei", "pupil", by="lin", reason="Office released")
        self.assertEqual(self.replay().admissions.vacancies("spring"), 1)

    def test_loss_of_support_and_closure_leave_current_members_in_place(self):
        c, o = self.c, self.o
        o.census("reed", [PUPIL, PUPIL], source="Current pupils")
        self.opening()
        old = o.support("spring", beds=2, meals=3, teaching=3, commuters=1, evidence="Opening")
        self.assertEqual(c.admissions.vacancies("spring"), 1)
        offer = c.admissions.invite("seat", "spring", "mei", by="lin")
        c.social.answer(offer.proposal, "mei", "accept")
        low = o.support("spring", beds=2, meals=1, teaching=1, evidence="Storm")
        report = o.intake("spring")
        self.assertEqual((report.supported, report.shortfall, report.vacancies), (1, 1, 0))
        self.assertEqual(set(report.limits), {"meals", "teaching"})
        self.reject(c.admissions.decide, "seat", "appoint", by="lin", reason="No room")
        c.admissions.close("spring", by="lin", reason="Wait for summer")
        self.reject(o.support, "spring", beds=5, meals=5, teaching=5, evidence="Too late")
        self.opening(key="summer", capacity=4)
        self.assertEqual(o.intake("spring").vacancies, 0)
        self.assertEqual(o.intake("summer").vacancies, 2)
        self.reject(c.admissions.decide, "seat", "appoint", by="lin", reason="Expired terms")
        self.assertEqual(o.report("reed").direct, 3)
        self.assertEqual(self.replay().organisations.provisions("spring"), (old, low))

    def test_replay_rejects_downgrades_bad_membership_and_impossible_transfers(self):
        o = self.o
        o.census("reed", [PUPIL], source="First list")
        o.census("stone", [], source="First list")
        self.opening(school="stone", by="wu", capacity=1)
        o.transfer("reed", "stone", [PUPIL], evidence="Transferred")
        raw = self.c.dumps()
        data = json.loads(raw)
        self.assertEqual(data["format"], "lw-25")
        data["format"] = "lw-24"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
        for alteration in ({"people": 2}, {"people": False}, {"rank": 21},
                           {"station": "unmapped"}, {"role": "teacher"}):
            data = json.loads(raw)
            data["events"][-1][4][0].update(alteration)
            with self.subTest(alteration=alteration), self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(data))
        self.assertEqual(self.c.dumps(), raw)
