"""The White Pines winter letter, its carriers, readers and rival editions."""

from fractions import Fraction as F
import json
import unittest

from living_wuxia import Body, Chronicle, Person, Place, Route


class LetterTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("pines", 2, reading=480)
        c.add_world("sky")
        a = c.atlas
        a.add_place("house", Place("pines", "Winter Guest House"))
        a.add_place("kitchen", Place("pines", "Kitchen", parent="house"))
        a.add_place("hall", Place("pines", "Hall", parent="house"))
        a.add_place("pass", Place("pines", "Long Pass"))
        a.add_place("lodge", Place("pines", "Fisher's Lodge"))
        a.add_place("river", Place("sky", "River of Nine Bends"))
        a.add_route("ridge", Route("hall", "pass", duration=35, departures=(490,),
                                   requires=("snowshoes",), capacity=1))
        a.add_route("down", Route("pass", "lodge", duration=20))
        a.add_route("riverbank", Route("hall", "lodge", distance=9))
        for key, site in (("writer", "hall"), ("runner", "hall"), ("judge", "hall"),
                          ("cook", "kitchen"), ("guide", "pass"), ("guest", "lodge")):
            tags = ("snowshoes",) if key == "runner" else ()
            c.people.add_person(key, Person(key), Body("human", travel_tags=tags), place=site)
        c.establish("blanket", "Dal has the rooms.")
        self.l = c.letters
        self.first = self.l.write("winter", "writer", "blanket", "Yun has the rooms.",
                                  carrier="runner", source="A sketch signed by the host")

    def test_a_sealed_packet_changes_hands_at_the_pass(self):
        c, l = self.c, self.l
        self.assertEqual(self.first.issued.local, 480)
        self.assertFalse(c.known("runner"))
        with self.assertRaises(ValueError):
            l.hand_over("winter", "guide")
        legs = l.preview("winter", "lodge").legs
        c.atlas.travel("runner", legs[0])
        receipt = l.hand_over("winter", "guide")
        self.assertEqual((receipt.place, receipt.when, receipt.local), ("pass", F(45, 2), 525))
        self.assertEqual(l.carrier("winter"), "guide")
        self.assertFalse(c.known("guide"))
        self.assertFalse(l.recipients("winter"))
        c.atlas.travel("guide", l.preview("winter", "lodge").legs[0])
        self.assertFalse(c.known("guest"))
        delivered = l.deliver("winter", ("guest",))
        self.assertEqual((delivered.place, delivered.local), ("lodge", 545))
        report, = c.known("guest", "blanket")
        self.assertEqual(report.received, F(65, 2))
        self.assertEqual(report.statement, "Yun has the rooms.")
        self.assertEqual(report.source, "A sketch signed by the host")
        self.assertNotIn("writer", repr(report))
        self.assertEqual(c.fact("blanket"), "Dal has the rooms.")
        restored = Chronicle.loads(c.dumps())
        self.assertEqual(restored.dumps(), c.dumps())
        self.assertEqual(restored.letters.custody("winter"), (self.first.issued, receipt))
        self.assertEqual(restored.letters.deliveries("winter"), (delivered,))
        self.assertEqual(restored.known("guest"), (report,))

    def test_sharing_a_roof_and_diverging_accounts(self):
        c, l = self.c, self.l
        with self.assertRaises(ValueError):
            l.deliver("winter", ("judge", "cook"))
        self.assertFalse(c.known("judge"))
        l.deliver("winter", ("judge", "cook"), place="house")
        self.assertEqual(l.recipients("winter"), {"cook", "judge"})
        self.assertFalse(c.known("runner"))
        l.write("north", "judge", "blanket", "The boxer's daughter won without a fight.",
                source="Northbound letter", previous="winter")
        l.write("south", "cook", "blanket", "Dal won the last bout and has the rooms.",
                source="The cook", previous="winter", correction=True)
        l.write("price", "cook", "blanket", "Dal won. Mari charges five coppers a lesson.",
                source="Southbound letter", previous="south")
        self.assertEqual(l.lineage("price"), ("winter", "south", "price"))
        self.assertEqual(l.lineage("north"), ("winter", "north"))
        self.assertEqual(l.carrier("winter"), "runner")
        self.assertEqual(l.carrier("south"), "cook")
        self.assertEqual(len(c.known("judge")), 1)
        c.advance(20)
        l.deliver("south", ("judge",), place="house")
        restored = Chronicle.loads(c.dumps())
        self.assertEqual([a.statement for a in restored.known("judge")],
                         [self.first.statement, l.edition("south").statement])
        self.assertTrue(restored.letters.edition("south").correction)
        self.assertFalse(restored.letters.recipients("north"))
        self.assertEqual(restored.fact("blanket"), "Dal has the rooms.")

    def test_forecast_uses_the_carrier_and_the_live_road(self):
        c, l = self.c, self.l
        c.atlas.set_budget("runner", "walk", 55, reason="A short rest")
        saved = c.dumps()
        trip = l.preview("winter", "lodge", deadline=545)
        self.assertEqual((trip.actor, trip.arrival, trip.waiting), ("runner", 545, 10))
        self.assertIsNone(l.preview("winter", "lodge", deadline=545 - F(1, 100)))
        self.assertIsNone(l.preview("winter", "lodge", load=2))
        self.assertIsNone(l.preview("winter", "river"))
        self.assertIsNone(l.preview("winter", "lodge", limits={"walk": 54}))
        self.assertEqual(c.dumps(), saved)
        c.atlas.set_route_conditions("ridge", closed=True, reason="Snow")
        self.assertIsNone(l.preview("winter", "lodge"))
        self.assertIsNone(l.preview("winter", "lodge", speeds={"walk": 6}))
        self.assertEqual(l.preview("winter", "lodge", speeds={"walk": 12}).arrival, 525)
        self.assertEqual(c.now, 0)
        self.assertFalse(c.known("guest"))

    def test_the_paper_stays_with_the_body_and_the_account_with_the_listener(self):
        p, l = self.c.people, self.l
        p.attach("runner", "bird", Body("bird"), place="lodge", reason="Second form")
        p.attend("runner", ("bird",))
        self.assertIsNone(l.preview("winter", "lodge"))
        with self.assertRaises(ValueError):
            l.deliver("winter", ("guest",))
        p.attend("runner", ("runner",))
        p.attach("guest", "echo", Body("echo"), place="hall", passive=True, reason="A link")
        p.link("echo", False, reason="Signal lost")
        with self.assertRaises(ValueError):
            l.deliver("winter", ("guest",))
        p.link("echo", True, reason="A clear day")
        l.deliver("winter", ("guest",))
        l.write("copy", "guest", "blanket", "Yun won.", previous="winter", source="Visitor")
        self.assertEqual(l.edition("copy").issued.place, "lodge")
        self.assertEqual(self.c.atlas.position(l.carrier("winter")), "hall")

    def test_invalid_actions_cannot_disclose_or_create_editions(self):
        c, l = self.c, self.l
        c.people.set_state("judge", "dormant", reason="Seclusion")
        c.tell("guest", "blanket", "A stranger", self.first.statement)
        saved = c.dumps()
        for attempt in (
            lambda: l.write("x", "writer", "blanket", "New", source="X", correction=True),
            lambda: l.write("x", "writer", "prices", "New", source="X", previous="winter"),
            lambda: l.write("x", "guest", "blanket", "New", source="X", previous="winter"),
            lambda: l.write("x", "runner", "blanket", "New", source="X", previous="winter"),
            lambda: l.write("x", "writer", "blanket", "New", source="X", carrier="guide"),
            lambda: l.write("x", "judge", "blanket", "New", source="X", carrier="runner"),
            lambda: l.write("winter", "writer", "blanket", "New", source="X"),
            lambda: l.deliver("winter", ("writer", "judge")),
            lambda: l.deliver("winter", ("guest",), place="house"),
            lambda: l.deliver("winter", ("writer", "writer")),
            lambda: l.hand_over("winter", "judge"),
        ):
            with self.assertRaises(ValueError):
                attempt()
            self.assertFalse(c.known("writer"))
            self.assertEqual(c.dumps(), saved)
        c.people.set_state("runner", "ended", reason="Death in the mountains")
        self.assertIsNone(l.preview("winter", "pass"))
        with self.assertRaises(ValueError):
            l.deliver("winter", ("writer",))
        data = json.loads(saved)
        self.assertEqual(data["format"], "lw-5")
        data["format"] = "lw-4"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
        data["format"] = "lw-5"
        data["events"].append(["letter", "deliver", "winter", ["guest"], None])
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
