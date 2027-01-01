"""A traveller is a continuation. The receiving body already has an age and a place."""

import json
from unittest import TestCase

from living_wuxia import (Body, Chronicle, Gate, Passage, Person, Place, Safeguard, Support,
                          new_campaign)


def threshold(*, chosen=True, origin="platform", accessible=True, transit=0):
    c = Chronicle()
    c.add_world("away")
    c.add_world("sky")
    c.atlas.add_place("platform", Place("away", "Railway station"))
    c.atlas.add_place("park", Place("away", "Park"))
    c.atlas.add_place("sill", Place("sky", "Doorstep"))
    c.people.add_person("prior", Person("Jun"), Body("Human"), place="platform")
    c.tell("prior", "office", "Before work", "The manager hides the key in the tea caddy.")
    c.tell("prior", "station", "Last train", "The platform roof was leaking.")
    c.souls.trace("traveller", "prior", basis="An impression in silver.")
    c.souls.provide("ring", Support("Ring", "One crossing.", place="sill", accessible=accessible))
    c.souls.prepare("door", "traveller", Safeguard("rebirth", "ring", "Dawn",
                                                   "A dream of a railway station.", memories=(1,)))
    c.souls.die("traveller", cause="A final breath.", remains="At the station.",
                continuation="The ring caught the traveller.", window=1)
    c.link("dream", Passage("away", "sky", transit_duration=transit))
    c.gates.open("dream", Gate(origin, "sill", ("dream",), capacity=1), reason="The ring warms.")
    c.lives.begin("local", "Sill ward", concept="Young founder")
    if chosen:
        c.lives.choose("local", "arrival", "transmigrated", reason="Chosen at entry.")
    c.lives.arrive("local", Person("Qiu"), Body("Human", traits=("A scar on the palm",)),
                   place="sill", age=20, reason="A name on the spring roll.")
    return c


def cross(c, *, trigger="Dawn", vacancy="The former occupant left freely."):
    return c.souls.arrive("door", "local", passage="dream", trigger=trigger, vacancy=vacancy,
                          result="The traveller wakes.")


class OtherLifeTests(TestCase):
    def test_only_the_selected_memory_crosses_and_the_body_stays_local(self):
        c = threshold()
        self.assertIn("subject out of reach", c.souls.obstacles("door", trigger="Dawn"))
        before = c.people.body("local")
        use = cross(c)
        self.assertEqual(c.gates.history("dream")[0].mode, "dream")
        self.assertIsNone(c.gates.preview("dream", "dream"))
        saved = c.dumps()
        c = Chronicle.loads(saved)
        self.assertEqual(c.dumps(), saved)
        self.assertEqual(c.souls.spent("ring"), use)
        self.assertEqual(c.souls.get("traveller").person, "local")
        self.assertEqual(c.people.experience("prior").state, "ended")
        self.assertEqual(c.atlas.position("prior"), "platform")
        self.assertEqual(c.people.body("local"), before)
        self.assertEqual(c.people.person("local").name, "Qiu")
        self.assertEqual(c.longevity.exposure("local").age, 20)
        self.assertFalse(c.known("local", "office"))
        row, = c.souls.recollections("local")
        self.assertEqual((row.origin, row.index, row.subject), ("prior", 1, "station"))
        self.assertEqual(c.known("local")[0].statement, row.statement)
        with self.assertRaises(ValueError):
            cross(c)
        self.assertEqual(c.dumps(), saved)

    def test_no_improvised_possession_or_unavailable_crossing(self):
        for setup, options in (({"chosen": False}, {}), ({"origin": "park"}, {}),
                               ({"accessible": False}, {}), ({"transit": 1}, {}),
                               ({}, {"trigger": "Night"}), ({}, {"vacancy": ""})):
            with self.subTest(setup=setup, options=options):
                c = threshold(**setup)
                before = c.dumps()
                with self.assertRaises(ValueError):
                    cross(c, **options)
                self.assertEqual(c.dumps(), before)
                self.assertIsNone(c.souls.spent("ring"))
                self.assertFalse(c.gates.history("dream"))
        for change in (lambda c: c.souls.trace("here", "local", basis="Already inhabited."),
                       lambda c: c.tell("local", "life", "Self", "I already have memories."),
                       lambda c: c.advance(1),
                       lambda c: c.gates.close("dream", reason="The ring went cold.")):
            c = threshold()
            change(c)
            before = c.dumps()
            with self.assertRaises(ValueError):
                cross(c)
            self.assertEqual(c.dumps(), before)

    def test_arrival_has_its_own_version_and_event_family(self):
        c = threshold()
        cross(c)
        data = json.loads(c.dumps())
        self.assertEqual(data["format"], "lw-48")
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(dict(data, format="lw-47")))
        data["events"][-1][0] = "soul"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))

    def test_new_founder_carries_one_memory_without_telling_their_household(self):
        words = "The first letter from my sister is folded into my coat."
        c = new_campaign(origin="roof", choices=dict(age=20, gender="Male", people="human",
                         arrival="transmigrated", founding="ruined-sect", memory=words), seed=4)
        self.assertEqual(c.longevity.exposure("player").age, 20)
        self.assertEqual(c.souls.get("player").place, c.atlas.position("player"))
        self.assertEqual(c.souls.trace_for("before/player"), c.souls.trace_for("player"))
        self.assertFalse(c.gates.changes("dream-crossing")[-1].opened)
        self.assertIsNone(c.gates.preview("dream-crossing", "dream"))
        self.assertEqual(c.souls.recollections("player")[0].statement, words)
        self.assertEqual(c.known("player", "before")[0].statement, words)
        for who in ("elder", "housemate"):
            self.assertFalse(any(a.statement == words for a in c.known(who)))
        self.assertNotIn("dream mirror", c.scenes.resume().render())
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())
