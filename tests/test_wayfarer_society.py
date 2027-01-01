"""Local civil life persists through travel, and visitors need actual consent."""

from types import SimpleNamespace
import unittest

from living_wuxia import Body, Chronicle, Person, Place
from living_wuxia.origin_peoples import KIN
from living_wuxia.wayfarer_society import settle, society_view


def region(c, key="a", biome="river", form="human", size="village", parent=None):
    p = "reach/" + key
    land = SimpleNamespace(
        prefix=p, territory=p + "/land", town=p + "/town", wild=p + "/wild",
        name="Country " + key, town_name="Crossing " + key, wild_name="Vale " + key,
        language="Local speech", size=size, population=200, seed=p, biome=biome, form=form)
    c.atlas.add_place(land.territory, Place("sky", land.name))
    c.atlas.add_place(land.town, Place("sky", land.town_name, parent=land.territory))
    c.atlas.add_place(land.wild, Place("sky", land.wild_name, parent=land.territory))
    settle(c, land, parent)
    return land


class WayfarerSocietyTests(unittest.TestCase):
    def setUp(self):
        self.c = Chronicle()
        self.c.add_world("sky", reading=380)

    def replay(self):
        raw = self.c.dumps()
        self.c = Chronicle.loads(raw)
        self.assertEqual(raw, self.c.dumps())
        return self.c

    def test_eight_local_traditions_hold_office_separately_from_kin(self):
        c = self.c
        cases = ("orchard", "steppe", "tidal", "kiln", "heights", "forest", "river", "karst")
        trials = set()
        for i, biome in enumerate(cases):
            with self.subTest(biome=biome):
                kind = tuple(KIN)[i % len(KIN)]
                land = region(c, str(i), biome, kind, ("hamlet", "village", "town")[i % 3])
                p = land.prefix
                for seat in ("steward", "tutor", "elder"):
                    self.assertEqual(c.atlas.position(p + "/" + seat), land.town)
                self.assertEqual(c.people.body(p + "/steward").form, KIN[kind].name)
                self.assertTrue(c.institutions.has(p + "/council", p + "/elder", "clan seal"))
                self.assertFalse(c.institutions.has(p + "/council", p + "/elder", "judge"))
                self.assertTrue(c.households.can_act(p + "/kindred", "practice yard", p + "/tutor"))
                self.assertFalse(c.households.can_act(p + "/kindred", "family archive", p + "/tutor"))
                self.assertIn(p + "/jurisdiction", c.atlas.claims(land.territory))
                self.assertEqual({x.holder for x in c.atlas.claims(land.wild).values()},
                                 {p + "/clan", p + "/sect"})
                self.assertEqual(c.admissions.vacancies(p + "/opening"), i % 3 + 1)
                self.assertEqual(c.organisations.report(p + "/sect").direct, i % 3 + 2)
                trials.add(c.admissions.standard(p + "/trial").criteria)
        self.assertEqual(len(trials), 8)
        self.assertEqual(self.replay().now, 0)

    def test_offers_need_qualification_assent_and_room(self):
        c = self.c
        land = region(c, size="hamlet")
        p = land.prefix
        test, teacher, opening = p + "/trial", p + "/tutor", p + "/opening"
        c.people.add_person("visitor", Person("Liu"), Body("Human"), place=land.town)
        offer = c.admissions.invite("call", opening, "visitor", by=teacher)
        self.assertFalse(c.institutions.roles(p + "/sect", "visitor"))
        with self.assertRaises(ValueError):
            c.admissions.decide("call", "appoint", by=teacher, reason="Only an offer.")
        first, second = c.admissions.standard(test).criteria
        c.admissions.assess(test, "visitor", by=teacher, evidence="Teacher's report.",
                            credit=(first,), reason="One technique attested.")
        self.assertEqual(c.admissions.missing(test, "visitor"), (second,))
        c.admissions.assess(test, "visitor", by=teacher, evidence="Witnessed demonstration.",
                            credit=(second,), reason="Second technique shown.")
        with self.assertRaises(ValueError):
            c.admissions.decide("call", "appoint", by=teacher, reason="No answer yet.")
        c.social.answer(offer.proposal, "visitor", "accept")
        c.admissions.decide("call", "appoint", by=teacher, reason="Admit the qualified pupil.")
        c = self.replay()
        self.assertEqual(c.admissions.vacancies(opening), 0)
        role, = c.institutions.roles(p + "/sect", "visitor")
        self.assertEqual(role.duties, c.admissions.opening(opening).duties)
        self.assertFalse(role.powers)

    def test_a_neighbour_can_accept_or_end_reciprocal_lodging_independently(self):
        c = self.c
        parent = region(c)
        child = region(c, "b", parent=parent)
        p, q = parent.prefix, child.prefix
        accord, party = q + "/accord", p + "/council"
        self.assertTrue(c.courts.motion(q + "/extension").passed)
        self.assertEqual(c.diplomacy.pending(accord), (party,))
        self.assertFalse(c.diplomacy.between(party, q + "/council"))
        with self.assertRaises(ValueError):
            c.diplomacy.sign(accord, party, by=q + "/steward", basis="Wrong seal.")
        c.diplomacy.sign(accord, party, by=p + "/steward", basis="Return the second seal.")
        c = self.replay()
        self.assertEqual(c.diplomacy.between(party, q + "/council"), (accord,))
        for place in (parent.town, child.town):
            self.assertFalse(c.diplomacy.covers(accord, place, "witness"))
            self.assertTrue(c.diplomacy.covers(accord, place, "witness", conditions=("summons",)))
        c.diplomacy.end(accord, party, by=p + "/steward", basis="No spare beds.")
        c = self.replay()
        self.assertEqual(c.diplomacy.state(accord), "ended")
        self.assertEqual(c.diplomacy.state(q + "/compact"), "in force")

    def test_fallen_government_cannot_seal_a_later_offer(self):
        c = self.c
        parent = region(c)
        party = parent.prefix + "/council"
        c.institutions.revise(party, c.institutions.get(party), by=parent.prefix + "/steward",
                              action="dissolve", reason="Council dispersed.", effects=("Vacancy",))
        child = region(c, "b", parent=parent)
        with self.assertRaises(ValueError):
            c.diplomacy.sign(child.prefix + "/accord", party, by=parent.prefix + "/steward",
                             basis="Old seal.")
        self.assertEqual(self.replay().diplomacy.state(child.prefix + "/accord"), "unsigned")

    def test_posted_notices_follow_changes_and_never_reveal_disputed_evidence(self):
        c = self.c
        land = region(c)
        p = land.prefix
        judge, school = p + "/steward", p + "/sect"
        c.atlas.locate(judge, land.wild, reason="Inspect the marker.")
        before = c.dumps()
        view = society_view(c, land)
        self.assertEqual(before, c.dumps())
        self.assertIn("lodging", view)
        self.assertIn(c.institutions.get(school).name, view)
        self.assertNotIn(c.people.person(judge).name, view)
        statements = c.known(judge, p + "/boundary")
        self.assertEqual(len(statements), 2)
        for i, note in enumerate(statements):
            self.assertNotIn(note.statement, view)
            c.justice.enter(p + "/case", str(i), recipient=judge, subject=p + "/boundary", index=i,
                            question="Where did the boat tie up?", limits="No direct attribution.",
                            admitted=True)
        c.justice.decide(p + "/case", by=judge, based_on=("0", "1"), finding="Access shared.",
                         reason="The boat helped hold the bank.", order="Mark the safe path.")
        c.admissions.close(p + "/opening", by=p + "/tutor", reason="The yard needs repairs.")
        c.diplomacy.end(p + "/compact", school, by=p + "/tutor", basis="Shelter under repair.")
        c = self.replay()
        self.assertEqual(c.justice.outstanding(p + "/case"), "Mark the safe path.")
        view = society_view(c, land)
        self.assertNotIn("lodging", view)
        self.assertNotIn(c.institutions.get(school).name, view)
