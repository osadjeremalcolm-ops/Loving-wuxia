"""A free practitioner can say no, take another offer, or hold the seal by consent."""

import unittest

from living_wuxia import Chronicle, new_campaign


def visit(c, path):
    for step in path.split():
        way, _, option = step.partition(":")
        scene = c.exploration.go(way, option=option)
        if c.turns.current():
            raise AssertionError((step, scene.render()))
    return scene


class SectRosterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        c = new_campaign(origin="crown", choices=dict(people="eel", coins=100,
                         standing="merchant", training="adept"), seed=4)
        c.exploration.go("low", seed="kelp")
        visit(c, "city streets bazaar terrace compound rest convene")
        cls.start = c.dumps()

    def setUp(self):
        self.c = Chronicle.loads(self.start)
        self.t, = self.c.urban.history()
        self.banner = self.t.prefix + "/banner"

    def reject(self, path):
        raw = self.c.dumps()
        with self.assertRaises(ValueError):
            visit(self.c, path)
        self.assertEqual(raw, self.c.dumps())

    def replay(self):
        raw = self.c.dumps()
        self.c = Chronicle.loads(raw)
        self.assertEqual(self.c.dumps(), raw)
        return self.c

    def test_unaffiliated_teacher_keeps_independence(self):
        c, free = self.c, self.t.prefix + "/cloud"
        art = free + "/road"
        rank = c.progression.get("player").rank
        self.assertIn("exchange --option cloud", c.exploration.guide())
        visit(c, "exchange:cloud")
        self.assertIsNone(c.martial.mastery("player", art))
        c = self.replay()
        visit(c, "exchange:cloud")
        self.assertEqual(c.martial.mastery("player", art), "Novice")
        self.assertEqual(c.progression.get("player").rank, rank)
        self.reject("exchange:cloud")
        visit(c, "found:sect scout:cloud")
        line = visit(c, "recruit:cloud")
        self.assertIn("declines", line.moment)
        self.assertFalse(c.organisations.primary(free))
        self.assertEqual(c.admissions.vacancies(self.banner + "/intake"), 2)
        self.replay()

    def test_rivals_fill_real_vacancies_while_player_is_away(self):
        c, p = self.c, self.t.prefix
        visit(c, "terrace wait:1440 wait:1440")
        c = self.replay()
        for role, sign in (("swift", "jade"), ("reed", "ember"), ("kite", "ember")):
            school, who = p + "/" + sign, p + "/" + role
            self.assertEqual(c.organisations.primary(who), school)
            self.assertIn(who, c.institutions.members(school, "outer disciple"))
            self.assertTrue(c.admissions.qualified(school + "/road-test", who))
            self.assertEqual(c.personality.history(who + "/choice")[0].motive, sign)
        self.assertEqual(c.admissions.vacancies(p + "/ember/intake"), 0)
        self.assertIsNone(c.organisations.primary(p + "/cloud"))
        visit(c, "compound found:clan")
        self.reject("scout:swift")

    def test_qualified_handover_preserves_clan_property_and_witnessed_work(self):
        c, school, pupil = self.c, self.banner, self.t.prefix + "/swift"
        visit(c, "found:clan rest")
        self.reject("recruit:swift")
        visit(c, "scout:swift recruit:swift")
        self.assertEqual(c.admissions.vacancies(school + "/intake"), 1)
        self.reject("promote:swift")
        self.reject("handover:swift")
        self.reject("mentor:swift")
        visit(c, "rehearse rehearse mentor:swift")
        self.reject("mentor:swift")
        visit(c, "promote:swift mentor:swift mentor:swift")
        self.assertEqual(c.admissions.vacancies(school + "/intake"), 2)
        self.reject("promote:swift")
        visit(c, "raise:yard promote:swift rest mentor:swift mentor:swift mentor:swift promote:swift")
        self.assertIn(pupil, c.institutions.members(school, "elder"))
        self.assertEqual(c.training.get(school + "/watch/swift").spent, 180)
        visit(c, "scout:reed recruit:reed")
        reed = self.t.prefix + "/reed"
        role, = c.institutions.roles(school, reed)
        self.assertIn(pupil, c.social.proposal(role.agreement).participants)
        self.assertTrue(c.social.agreed(role.agreement))
        visit(c, "handover:swift")
        c = self.replay()
        self.assertEqual(c.institutions.members(school, "sect master"), {pupil})
        self.assertTrue(c.institutions.has(school, pupil, "appoint"))
        self.assertFalse(c.institutions.has(school, "player", "appoint"))
        self.assertEqual(c.households.holder(school, "ancestral seal"), "player")
        self.reject("recruit:cloud")

    def test_a_member_can_decline_leadership_without_losing_an_existing_post(self):
        c, school = self.c, self.banner
        visit(c, "found:sect rest scout:reed recruit:reed")
        self.assertFalse(c.organisations.primary(self.t.prefix + "/reed"))
        visit(c, "scout:kite recruit:kite rehearse rehearse raise:yard mentor:kite promote:kite "
                 "rest mentor:kite mentor:kite promote:kite mentor:kite mentor:kite mentor:kite "
                 "promote:kite")
        self.assertIn("declines", visit(c, "handover:kite").moment)
        c = self.replay()
        self.assertEqual(c.institutions.members(school, "sect master"), {"player"})
        self.assertIn(self.t.prefix + "/kite", c.institutions.members(school, "elder"))

    def test_absent_candidates_and_booked_places_prevent_enrolment(self):
        c, p, opening = self.c, self.t.prefix, self.banner + "/intake"
        visit(c, "found:sect scout:swift")
        c.organisations.support(opening, beds=0, meals=0, teaching=0, evidence="Repairs.")
        c.scenes.pause("player", "The court is noisy.", location="Compound")
        self.reject("recruit:swift")
        c.atlas.locate(p + "/swift", self.t.site("hall"), reason="Walking to the hall.")
        c.scenes.pause("player", "The court is quiet.", location="Compound")
        self.reject("scout:swift")
        visit(c, "wait:1440 wait:1440")
        self.assertIsNone(c.organisations.primary(p + "/swift"))
        self.assertTrue(c.admissions.qualified(self.banner + "/road-test", p + "/swift"))
        self.replay()

    def test_visitor_enrolment_uses_real_places_and_a_revocable_licence(self):
        from living_wuxia.sect_charters import PART
        c, school = self.c, self.t.prefix + "/jade"
        opening, manual = school + "/intake", school + "/manual"
        self.reject("enlist:jade")
        self.reject("resign:jade")
        visit(c, "exchange:cloud exchange:cloud")
        self.assertIn("No claim on the pupil's family", c.exploration.guide())
        self.reject("enlist:banner")
        visit(c, "enlist:jade")
        self.assertEqual(c.organisations.primary("player"), school)
        self.assertEqual(c.admissions.vacancies(opening), 1)
        self.assertTrue(c.institutions.has(school, "player", "attend"))
        self.assertTrue(c.legacies.admitted(manual, "player", PART))
        role, = c.institutions.roles(school, "player")
        self.assertTrue(c.social.agreed(role.agreement))
        self.reject("enlist:ember")
        self.reject("resign:ember")
        self.reject("found:sect")
        visit(c, "rehearse:jade")
        c = self.replay()
        visit(c, "resign:jade")
        self.assertIsNone(c.organisations.primary("player"))
        self.assertEqual(c.admissions.vacancies(opening), 2)
        self.assertFalse(c.legacies.admitted(manual, "player", PART))
        self.assertEqual(c.martial.mastery("player", school + "/form"), "Novice")
        self.reject("rehearse:jade")
        visit(c, "enlist:ember resign:ember found:sect")
        self.reject("enlist:jade")
        self.replay()

    def test_school_can_refuse_a_qualified_applicant_without_spending_a_seat(self):
        c, school = self.c, self.t.prefix + "/jade"
        visit(c, "exchange:cloud exchange:cloud")
        master, = c.institutions.members(school, "sect master")
        c.social.record(master, "player", "friendship", "grudge", reason="A broken blade.")
        c.scenes.pause("player", "The master returns.", location="Compound")
        self.assertIn("declines", visit(c, "enlist:jade").moment)
        self.assertTrue(c.admissions.qualified(school + "/road-test", "player"))
        self.assertEqual(c.admissions.vacancies(school + "/intake"), 2)
        self.assertFalse(c.institutions.roles(school, "player"))
        self.assertIsNone(c.organisations.primary("player"))
        self.replay()

    def test_a_personal_reading_survives_the_return_of_a_sash(self):
        from living_wuxia.sect_charters import PART
        c, school = self.c, self.t.prefix + "/ember"
        manual = school + "/manual"
        c.legacies.access(manual, "player", PART, granted=True, reason="Personal invitation.")
        c.scenes.pause("player", "A letter comes.", location="Compound")
        visit(c, "exchange:cloud exchange:cloud enlist:ember resign:ember")
        c = self.replay()
        self.assertTrue(c.legacies.admitted(manual, "player", PART))
        self.assertEqual(len(c.legacies.decisions(manual, "player", PART)), 1)

    def test_a_visitor_in_the_last_seat_changes_a_free_practitioners_destination(self):
        c, p = self.c, self.t.prefix
        visit(c, "exchange:cloud exchange:cloud enlist:ember terrace wait:1440 wait:1440")
        c = self.replay()
        self.assertEqual(c.institutions.members(p + "/ember", "outer disciple"),
                         {"player", p + "/reed"})
        self.assertEqual(c.institutions.members(p + "/jade", "outer disciple"),
                         {p + "/swift", p + "/kite"})
        choice, = c.personality.history(p + "/kite/choice")
        self.assertEqual(choice.motive, "jade")
        self.assertIn("Seek a place with ember", choice.setbacks)

    def test_an_earlier_primary_affiliation_survives_a_new_application(self):
        from living_wuxia.institutions import Institution
        c = self.c
        visit(c, "exchange:cloud exchange:cloud")
        profile = Institution("Ferry Union", "guild", self.t.site("quay"), "Pilot ferries.",
                              "Fares", "Passengers", "Tie the boats in pairs.")
        c.institutions.found("union", profile, founder="player", reason="Two boats arrived.")
        c.organisations.affiliate("player", "union", evidence="Ferry register.")
        c.scenes.pause("player", "You hold a membership slip.", location="Compound")
        self.reject("enlist:jade")
        self.assertEqual(self.replay().organisations.primary("player"), "union")
