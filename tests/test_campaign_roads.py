"""A courier's visit must fit around both people's prior commitments."""

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from living_wuxia import Archive, Chronicle, new_campaign
from living_wuxia.routines import Routine


class CampaignRoadTests(TestCase):
    @classmethod
    def setUpClass(cls):
        with TemporaryDirectory() as root:
            path = Path(root) / "delivery.db"
            book = Archive(path, "South quay", rules="Scale IX")
            life = new_campaign(origin="crown", choices={"people": "eel", "coins": 100,
                                "standing": "merchant", "training": "adept"}, seed=4)
            point = book.start(life)
            for way, options in (("low", {"seed": "kelp"}), ("buy", {}), ("city", {}),
                                 ("streets", {}), ("meet", {}), ("talk", {"option": "courier"})):
                point = book.play(point, way, "journey", way=way, **options).point
            cls.visited = Archive(path, "South quay", rules="Scale IX").load().journal

    def choices(self, c):
        raw = c.dumps()
        guide = c.exploration.guide()
        self.assertEqual(c.dumps(), raw)
        return [s for s in guide.splitlines() if "--option courier" in s]

    def test_courier_leaves_in_twelve_minutes_then_three(self):
        c = Chronicle.loads(self.visited)
        c.exploration.go("wait", option="765")
        self.assertEqual(c.reading("sky"), 1440 + 7 * 60 + 54)
        self.assertEqual(self.choices(c), ["talk, mock, rivalry --option courier"])
        for task in ("lendhand", "swear"):
            with self.assertRaisesRegex(ValueError, "engagement"):
                c.exploration.go(task, option="courier")
        c.exploration.go("wait", option="9")
        c = Chronicle.loads(c.dumps())
        self.assertEqual(self.choices(c), ["mock --option courier"])
        c.exploration.go("wait", option="4")
        self.assertEqual(self.choices(c), [])

    def test_player_commitment_allows_an_exact_fit_without_spending_the_time(self):
        c = Chronicle.loads(self.visited)
        start = c.reading("sky")
        c.calendar.add("boat", Routine("sky", "Private errand", start + 10, 60,
                                      participants=("player",)))
        c.scenes.pause("player", "Ten minutes until the boat.", location="Quay")
        self.assertEqual(self.choices(c), ["talk, mock, rivalry --option courier"])
        c.exploration.go("rivalry", option="courier")
        self.assertEqual(c.reading("sky"), start + 10)
        self.assertEqual(self.choices(c), [])
