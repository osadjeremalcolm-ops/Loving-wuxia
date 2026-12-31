"""Personal reports can prompt travel, questions and further disclosures."""

from dataclasses import asdict, replace
import unittest

from living_wuxia import Body, Chronicle, Opportunity, Person, Place
from living_wuxia.background import Ambition
from living_wuxia.background_news import Investigate, Relay


class BackgroundNewsTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("sky", 2)
        c.atlas.add_place("gate", Place("sky", "Dry Gate"))
        c.atlas.add_place("mill", Place("sky", "Mill"))
        for who in ("mao", "ying", "pan", "zhi", "lu"):
            form = Body("Carving") if who == "zhi" else Body("Human", senses=("hearing",))
            c.people.add_person(who, Person(who.title()), form,
                                place="mill" if who == "lu" else "gate")
        c.leads.offer("boat", Opportunity("gate", "Boatmen", "Missing pilots", "Find a guide",
                                        "Narrow passage", "signal"), closes=8, places=1)
        self.pass_on = Relay("ying", "signal", "Mao")
        self.inquire = Investigate("boat", "Questionable", "Ask the pilots.")
        self.rumour = "The ferry master seeks a pilot."

    def blocked(self, action, actor="mao", protected=()):
        before = self.c.dumps()
        self.assertTrue(action.blocked(self.c, actor, "gate", frozenset(protected)))
        self.assertEqual(self.c.dumps(), before)

    def take(self, action, actor="mao", key="news", protected=()):
        c = self.c
        before = c.dumps()
        action.validate(c, actor, "gate")
        self.assertEqual(action.blocked(c, actor, "gate", frozenset(protected)), "")
        self.assertEqual(c.dumps(), before)
        now = c.now
        self.assertTrue(action.apply(c, actor, "gate", key, "Storm forecast"))
        self.assertEqual(c.now, now)
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_hidden_information_and_someone_elses_report_do_not_travel(self):
        c = self.c
        c.establish("signal", "The captain has already chosen her nephew.")
        c.tell("ying", "signal", "Boatman", self.rumour)
        c.tell("mao", "cloud", "Healer", "Rain tonight.")
        c.scenes.infer("mao", "signal", "The boat is lost.", evidence=(("cloud", 0),))
        self.blocked(self.pass_on)
        self.blocked(self.inquire)
        # Independently knowing the news does not inform Mao of Ying's knowledge.
        c.tell("mao", "signal", "Dockhand", self.rumour)
        self.take(self.pass_on)
        self.assertEqual(len(c.known("ying", "signal")), 2)
        self.assertEqual(c.known("pan"), ())

    def test_exact_words_source_and_no_return_echo(self):
        c = self.c
        words = "  Three sails,  one boat.  "
        c.scenes.say("first", "pan", "signal", words, source="Pilot Pan", to=("mao",))
        exact = replace(self.pass_on, from_source="Pilot Pan", statement=words)
        self.blocked(replace(exact, statement=words.strip()))
        self.blocked(replace(exact, from_source="Ferryman"))
        self.assertEqual(exact.claims(c, "mao", "gate"), ("person/ying",))
        self.take(exact, protected=("ying",))
        line, = c.known("ying")
        self.assertEqual((line.source, line.statement), ("Mao, quoting Pilot Pan", words))
        self.assertEqual(c.scenes.speech("news").to, ("ying",))
        self.c = Chronicle.loads(c.dumps())
        self.blocked(self.pass_on)
        self.blocked(Relay("mao", "signal", "Ying"), actor="ying")
        c = self.c
        c.tell("mao", "signal", "Pilot Pan", "Only the little boat survived.")
        self.blocked(exact)
        self.take(self.pass_on, key="correct")
        self.assertEqual(c.known("ying")[-1].statement, "Only the little boat survived.")

    def test_a_speakers_own_words_do_not_refresh_evidence(self):
        c = self.c
        c.tell("mao", "signal", "Porter", self.rumour)
        self.take(self.inquire)
        first = replace(self.pass_on, from_source="Porter")
        c.advance(1)
        self.take(first)
        c.advance(1)
        self.c = Chronicle.loads(c.dumps())
        self.take(replace(first, guest="pan"), key="another")
        self.assertEqual(self.c.known("pan")[-1].source, "Mao, quoting Porter")
        self.blocked(self.inquire)
        self.take(self.inquire, actor="ying")
        self.assertEqual(self.c.leads.choices("boat", "ying")[0].source, "Mao, quoting Porter")

    def test_outgoing_words_and_inherited_receipts_are_not_external_news(self):
        c = self.c
        c.scenes.say("made-up", "mao", "signal", "Five ships!", source="Mao", to=("pan",))
        self.blocked(self.inquire)
        self.blocked(self.pass_on)
        c.tell("mao", "signal", "Lookout", self.rumour)
        c.tell("mao", "tides", "Pilot", "Slack.")
        c.scenes.say("own", "mao", "signal", "Perhaps six?", source="Mao", to=("pan",))
        c.people.attach("mao", "echo", Body("Spirit"), place="gate", reason="Second vessel")
        c.people.separate("echo", Person("Echo"), share_memories=True, reason="Free")
        self.c = c = Chronicle.loads(c.dumps())
        for observer in ("mao", "echo"):
            reports = c.known(observer, "signal")
            self.assertEqual(len(reports), 3)
            self.assertEqual(c.scenes.received(observer, "signal"), ((1, reports[1]),))
            self.assertEqual(c.scenes.received(observer, "signal", source="Mao"), ())
            self.assertEqual(c.scenes.received(observer, "signal", source="Lookout"),
                             ((1, reports[1]),))
        self.take(self.inquire, actor="echo")
        self.assertEqual(c.leads.choices("boat", "echo")[0].statement, self.rumour)
        self.take(self.pass_on)
        self.assertEqual(c.known("ying")[-1].statement, self.rumour)
        self.assertEqual(len(c.scenes.received("pan", "signal")), 2)

    def test_speaker_control_body_and_audibility(self):
        c = self.c
        c.tell("mao", "signal", "Dockhand", self.rumour)
        self.blocked(self.pass_on, protected=("mao",))
        self.blocked(self.inquire, protected=("mao",))
        for guest in ("lu", "zhi", "mao"):
            self.blocked(replace(self.pass_on, guest=guest))
        c.people.link("ying", False, reason="Faded link")
        self.blocked(self.pass_on)
        self.assertEqual(c.known("ying"), ())

    def test_latest_account_supersedes_cited_rumour_and_keeps_confidences_private(self):
        c = self.c
        c.tell("mao", "signal", "Dockhand", self.rumour)
        c.tell("mao", "signal", "Bailiff", "The boat has gone.")
        self.blocked(replace(self.pass_on, from_source="Dockhand"))
        self.blocked(replace(self.pass_on, statement=self.rumour))
        c.social.confide("signal", "pan", "mao", "Hide the boat.", source="Pilot Pan",
                         understood="Pan is afraid.")
        self.blocked(self.pass_on)
        with self.assertRaises(ValueError):
            self.pass_on.apply(c, "mao", "gate", "breach", "Attempted disclosure")
        self.assertIsNone(c.social.first_outside("signal"))
        self.assertEqual(c.known("ying"), ())

    def test_arrive_too_late_on_a_faster_clock_without_assuming_a_place(self):
        c = self.c
        c.tell("mao", "signal", "Boatman", self.rumour)
        c.advance(4)
        self.assertEqual(c.leads.state("boat"), "expired")
        self.take(self.inquire)
        interest, = c.leads.choices("boat", "mao")
        self.assertEqual((interest.source, interest.statement, interest.received),
                         ("Boatman", self.rumour, 0))
        meeting, = c.leads.meetings("boat")
        self.assertEqual((meeting.state, meeting.local, meeting.accepted), ("expired", 8, False))
        self.assertEqual(len(c.known("mao")), 1)
        self.assertEqual(c.known("ying"), ())
        self.c = Chronicle.loads(c.dumps())
        self.blocked(self.inquire)
        self.c.tell("mao", "signal", "Fisher", "Come before dawn next time.")
        self.take(self.inquire, key="again")
        self.assertEqual(len(self.c.leads.meetings("boat")), 2)

    def test_open_inquiry_does_not_accept_or_imply_consent(self):
        c = self.c
        c.tell("mao", "signal", "Fisher", self.rumour)
        self.assertEqual(self.inquire.claims(c, "mao", "gate"), ("lead/boat",))
        self.take(self.inquire)
        self.assertEqual(c.leads.state("boat"), "open")
        self.assertEqual(c.leads.accepted("boat"), frozenset())
        self.assertEqual(c.leads.meetings("boat")[0].state, "open")
        self.blocked(replace(self.inquire, belief="Certain"))
        with self.assertRaises(ValueError):
            self.inquire.apply(c, "mao", "gate", "repeat", "Already asked")
        self.assertEqual(len(c.leads.meetings("boat")), 1)
        c.tell("lu", "signal", "Fisher", self.rumour)
        before = c.dumps()
        with self.assertRaises(ValueError):
            self.inquire.apply(c, "lu", "mill", "wrong", "Mistaken location")
        self.assertEqual(c.dumps(), before)

    def test_relay_prompts_an_inquiry_then_stops_when_the_player_hears_it(self):
        c = self.c
        c.tell("mao", "signal", "Pilot", self.rumour)
        for key, actor, first, action in (
            ("pass", "mao", 2, self.pass_on),
            ("ask", "ying", 4, self.inquire),
            ("warn", "ying", 6, Relay("pan", "signal", "Ying")),
        ):
            c.background.plan(key, Ambition(actor, "gate", "Check the ferry", (action,)),
                              first=first, reason="The tide is turning.")
        c.intervals.begin("watch", "pan", 10, activity="Mind the boats.", limits="Stay here.",
                          interrupt_for="A call for pilots.")
        self.assertEqual(c.background.run(limit=2).reason, "limit")
        self.assertEqual(c.known("pan"), ())
        self.assertEqual(c.leads.choices("boat", "ying")[0].source, "Mao, quoting Pilot")
        c = Chronicle.loads(c.dumps())
        report = c.background.run()
        self.assertEqual((report.reason, report.when), ("question", 3))
        self.assertEqual(c.known("pan")[-1].source, "Ying, quoting Mao, quoting Pilot")
        self.assertEqual(c.leads.accepted("boat"), frozenset())
        self.assertEqual(c.leads.choices("boat", "pan"), ())
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_reject_malformed_actions_and_wrong_sites(self):
        for action in (self.inquire, self.pass_on):
            self.assertEqual(type(action)(**asdict(action)), action)
        for case in (dict(source=" "), dict(statement=3), dict(from_source=False)):
            with self.assertRaises(ValueError):
                replace(self.pass_on, **case)
        with self.assertRaises(ValueError):
            replace(self.pass_on, guest="mao").validate(self.c, "mao", "gate")
        with self.assertRaises(ValueError):
            replace(self.inquire, belief="")
        with self.assertRaises(ValueError):
            self.inquire.validate(self.c, "mao", "mill")
