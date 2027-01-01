"""Displayed observations must not turn the audience into omniscient witnesses."""

import unittest

from living_wuxia import Body, Chronicle, Person, Place, Route, new_campaign
from living_wuxia.companions import CarePlan
from living_wuxia.panel_domains import beasts, inner, world
from living_wuxia.pine_pass import pine_pass
from living_wuxia.reed_bell import reed_bell
from living_wuxia.shell_kite import find_family, shell_kite, two_summers
from living_wuxia.six_harvests import garden
from living_wuxia.summer_attendance import read_again, summer_attendance


def stop(c, body, place="Courtyard"):
    c.scenes.pause(body, "Private conversation for the prose view.", location=place)


class DomainPanels(unittest.TestCase):
    def read(self, c, view):
        raw = c.dumps()
        sections = view(c)
        self.assertEqual(c.dumps(), raw)
        self.assertEqual(sections, view(Chronicle.loads(raw)))
        self.assertNotIn("Private conversation", str(sections))
        return tuple(pair for s in sections for pair in s.rows)

    def test_clock_and_handover_do_not_disclose_the_nested_world(self):
        c = garden()
        c.interiors.record("garden", "beds", "Unseen flooding", cause="A broken sluice")
        c.change_rate("garden", 4, "Spring")
        c.advance(3)
        stop(c, "xu")
        panel = self.read(c, inner)
        self.assertIn(("Interior time", "00:12"), panel)
        self.assertIn(("Time in your care", "12 local min"), panel)
        self.assertIn(("Inner minutes per outer minute", "4"), panel)
        for private in ("flooding", "Ya", "Root Island", "spring dries", "2400", "broken sluice"):
            self.assertNotIn(private, str(panel))
        stop(c, "lan")
        self.assertFalse(self.read(c, inner))
        c.interiors.entrust("garden", "lan", support="Turning wheel", access="Kept key",
                            claim="A contested will", consent="Present", reason="New custodian")
        c.advance(2)
        stop(c, "lan")
        transferred = self.read(c, inner)
        self.assertIn(("Custody", "Entrusted keeper"), transferred)
        self.assertIn(("Time in your care", "8 local min"), transferred)
        self.assertNotIn("contested", str(transferred))
        stop(c, "xu")
        self.assertFalse(self.read(c, inner))

    def test_two_nested_clocks_and_a_disclosed_boundary(self):
        c = garden()
        c.atlas.locate("ya", "willowwake", reason="The crew returns to the bank.")
        c.tell("ya", "rim", "The crew", "Green at dusk")
        c.lives.pin("ya", "Inner World · Boundary", "rim", index=0, evidence="reported")
        stop(c, "ya")
        panel = self.read(c, inner)
        self.assertIn(("Inner minutes per outer minute", "2"), panel)
        self.assertIn(("Inner minutes per minute here", "12"), panel)
        self.assertIn(("Boundary", "Reported · The crew · Green at dusk"), panel)
        c.lives.unpin("ya", "Inner World · Boundary")
        stop(c, "ya")
        self.assertNotIn("Green at dusk", str(self.read(c, inner)))

    def test_observed_signals_have_no_access_to_the_kites_ambition(self):
        c = shell_kite()
        stop(c, "flute")
        first = self.read(c, beasts)
        self.assertEqual(first, (("Sight", "1"),))
        find_family(c)
        c.social.answer("nest", "flute", "accept")
        two_summers(c)
        c.tell("flute", "tail", "Teacher", "High chorus")
        c.lives.pin("flute", "Spirit Beast · Ability", "tail", index=0, evidence="rumour")
        stop(c, "flute")
        now = self.read(c, beasts)
        self.assertIn(("Hearing", "1"), now)
        self.assertIn(("play a tune", "× 1"), now)
        self.assertIn(("Ability", "Rumour · Teacher · High chorus"), now)
        for secret in ("Independent flyer", "Lead tonight", "The chorus cannot", "leave tonight",
                       "Pip", "Loop", "Take the high part", "Seed on the evening wind"):
            self.assertNotIn(secret, str(now))

    def test_a_missed_signal_is_absent_and_care_stays_with_its_parties(self):
        c = shell_kite()
        c.companions.contact("missed", "kite", "flute", "sing", allows=True,
                             signal="A hidden sign", motive="private cause", way_out="roof")
        c.social.propose("care", "flute", ("flute", "kite"), "One night only")
        for who in ("flute", "kite"):
            c.social.answer("care", who, "accept")
        c.companions.arrange("stay", "kite", ("flute",), CarePlan(
            "Unknown age", "Seed", "Warm room", "Walk", "Others", "Dawn"), agreement="care")
        stop(c, "flute")
        panel = self.read(c, beasts)
        self.assertIn(("Food", "Seed"), panel)
        self.assertIn(("Stay", "Arranged"), panel)
        self.assertNotIn("Unknown age", str(panel))
        c.companions.conclude("stay", outcome="Private conclusion")
        stop(c, "flute")
        self.assertIn(("Stay", "Concluded"), self.read(c, beasts))
        stop(c, "dam")
        self.assertFalse(self.read(c, beasts))

    def test_silence_of_the_bell_has_no_explanation(self):
        c = reed_bell()
        stop(c, "courier")
        before = self.read(c, beasts)
        c.companions.interfere("reed", True, reason="The other partner is wounded")
        self.assertFalse(c.companions.ring("reed", "otter"))
        stop(c, "courier")
        self.assertEqual(before, self.read(c, beasts))
        c.companions.interfere("reed", False, reason="Contact returns")
        self.assertTrue(c.companions.ring("reed", "otter"))
        stop(c, "courier")
        now = self.read(c, beasts)
        self.assertIn(("Notes recalled", "1"), now)
        self.assertNotIn("Shell", str(now))

    def test_a_guardian_remembers_the_reading_and_not_the_hidden_motive(self):
        c = summer_attendance()
        stop(c, "guardian")
        self.assertIn(("Names read", "2"), self.read(c, beasts))
        read_again(c)
        stop(c, "guardian")
        panel = self.read(c, beasts)
        self.assertIn(("Names read", "3"), panel)
        self.assertNotIn("donkey", str(panel))
        stop(c, "child")
        self.assertFalse(self.read(c, beasts))

    def test_reports_change_when_delivered_and_keep_the_last_seen_destination(self):
        c = Chronicle()
        c.add_world("river", reading=25)
        for site in ("hall", "inn", "hidden"):
            c.atlas.add_place(site, Place("river", "Private name of " + site))
        c.people.add_person("player", Person("Wu"), Body("Human"), place="inn")
        stop(c, "player", "Elm Inn")
        c.atlas.locate("player", "hall", reason="Returning to the hall.")
        c.atlas.add_route("key", Route("hall", "inn", duration=12, departures=(30,)))
        c.atlas.add_route("unknown", Route("hall", "hidden", duration=900))
        c.atlas.report("player", "key", "A sign")
        c.atlas.report("other", "unknown", "Unseen map")
        stop(c, "player", "Hall")
        original = self.read(c, world)
        self.assertIn(("Elm Inn", "Wait 5 min · 12 min"), original)
        c.atlas.revise_place("inn", Place("river", "Unseen new name"), reason="A new sign")
        c.atlas.set_route_conditions("key", closed=True, reason="An unseen hazard")
        stop(c, "player", "Hall")
        self.assertEqual(original, self.read(c, world))
        c.atlas.report("player", "key", "New sign")
        c.tell("player", "market", "Vendor", "Spring fair")
        c.lives.pin("player", "World Event · Market", "market", index=0, evidence="reported")
        stop(c, "player", "Hall")
        panel = self.read(c, world)
        self.assertIn(("Elm Inn", "Closed"), panel)
        self.assertIn(("Market", "Reported · Vendor · Spring fair"), panel)
        for text in ("Unseen", "Private name", "900"):
            self.assertNotIn(text, str(panel))

    def test_quay_return_and_no_departure_board_on_the_road(self):
        c = new_campaign(origin="crown", seed=4)
        c.exploration.go("low", seed="kelp")
        for way in ("city", "streets", "bazaar", "quay"):
            c.exploration.go(way)
        panel = self.read(c, world)
        self.assertIn("Last visit", dict(panel))
        self.assertNotIn("nation/", str(panel))
        c = pine_pass()
        c.atlas.report("qiu", "ridge", "Sign at the station")
        c.scenes.pause("qiu", "A request.", location="Station", last="plum")
        self.assertIn(("Route 1", "10 min"), self.read(c, world))
        c.continuity.remember("turn", after=5)
        c.requests.turn("decline", "No.", advance=True)
        self.assertTrue(c.turns.travelling("qiu"))
        transit = self.read(c, world)
        self.assertIn(("On the road", "3 min"), transit)
        self.assertNotIn("Route 1", str(transit))
