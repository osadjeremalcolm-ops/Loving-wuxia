"""An independent sample has to earn its witness and model work needs a licence."""

import unittest
from itertools import permutations

from living_wuxia import Chronicle, Place, new_campaign
from living_wuxia.sovereign_houses import answer, petition, read, trial
from living_wuxia.urban_careers import ACTIONS, check, finish, guide, setup
from living_wuxia.urban_streets import Town


def start(seed="spring", *, capital=False):
    c = new_campaign(origin="crown", choices=dict(people="eel", training="adept"), seed=4)
    c.exploration.go("low", seed="kelp")
    c.exploration.go("city")
    if capital:
        c.exploration.go("capital")
    hub = c.atlas.position("player")
    nation = c.civilisations.at(hub)
    town = Town(hub, nation.prefix, seed, nation.form, nation.language, "Jade",
                "seat" if capital else "city")
    for name in ("guild", "compound", "hall"):
        c.atlas.add_place(town.site(name), Place("sky", name, parent=hub))
    setup(c, town)
    return c, town


def visit(c, town, place):
    c.atlas.locate("player", town.site(place), reason="Visit a teaching bench.")


def act(c, town, action, option=""):
    event = f"exercise/{len(c._journal)}"
    start = c.reading("sky")
    check(c, town, "player", action, option)
    minutes = ACTIONS[action][0]
    if minutes:
        c.intervals.begin(event, "player", start + minutes, activity=action, limits="One exercise.",
                          interrupt_for="A decision.")
        c.background.run()
        check(c, town, "player", action, option)
    result = finish(c, town, "player", action, option, event, start=start)
    if minutes:
        c.intervals.end("A completed session.")
    return result


def join(c, realm, school):
    slips = c.admissions.standard(realm.prefix + "/" + school + "-trial").criteria
    answer_key, = [p for p in permutations(range(len(slips))) if all(
        slips[a].split()[-1] == slips[b].split()[0] for a, b in zip(p, p[1:]))]
    petition(c, realm, "player")
    trial(c, realm, "player", "".join(str(i + 1) for i in answer_key))
    answer(c, realm, "player", True)


class UrbanCareersTests(unittest.TestCase):
    def reload(self, c):
        raw = c.dumps()
        loaded = Chronicle.loads(raw)
        self.assertEqual(loaded.dumps(), raw)
        return loaded

    def refuse(self, c, town, action, option=""):
        before = c.dumps()
        with self.assertRaises(ValueError):
            check(c, town, "player", action, option)
        self.assertEqual(before, c.dumps())

    def test_sample_is_evidence_and_pays_only_when_commissioned(self):
        c, town = start()
        visit(c, town, "guild")
        office = town.prefix + "/bench"
        skill = c.institutions.get(office).teaching
        self.refuse(c, town, "assist")
        self.assertIn("apprentice", act(c, town, "apprentice"))
        self.refuse(c, town, "apprentice")
        self.refuse(c, town, "commission")
        act(c, town, "observe")
        self.refuse(c, town, "observe")
        act(c, town, "assist")
        self.refuse(c, town, "prove", "anything")
        expected = {"Rain cape stitching": "upper", "Incense seal packing": "patch",
                    "Moon paper sizing": "wait", "Lyre bridge fitting": "shim"}[skill]
        options = guide(c, town, "player")[-1].split("--option ")[1].rstrip(".").split(" or ")
        wrong, = [o for o in options if o != expected]
        self.assertIn("fails inspection", act(c, town, "prove", wrong))
        self.assertEqual(c.professions.history("player", skill), ())
        self.assertFalse(c.institutions.has(office, "player", "take orders"))
        c = self.reload(c)
        self.assertIn("paid orders", act(c, town, "prove", expected))
        self.assertTrue(c.people.practice("player", skill).qualified)
        self.assertFalse(c.people.practice("player", skill).teaching)
        self.assertEqual(c.training.get(office + "/player").spent, 120)
        scope, = c.professions.history("player", skill)
        self.assertEqual(scope.mode, "independent")
        self.assertEqual(len(scope.evidence), 4)
        self.assertIn(town.prefix + "/foreman", c.professions.get(scope.evidence[-1]).witnesses)
        self.refuse(c, town, "prove", expected)
        before = c.markets.balance("player")
        # Return at the next morning's opening.
        c.advance(24 * 60 + 360 - c.reading("sky") % 1440)
        for _ in range(5):
            self.assertIn("eight copper", act(c, town, "commission"))
        self.assertEqual(c.markets.balance("player"), before + 40)
        self.assertEqual(c.markets.balance(office), 0)
        self.refuse(c, town, "commission")
        self.reload(c)

    def test_schedule_and_authority(self):
        c, town = start()
        self.refuse(c, town, "apprentice")
        visit(c, town, "guild")
        act(c, town, "apprentice")
        c.advance(22 * 60 - c.reading("sky") % 1440 - 30)
        act(c, town, "observe")
        self.refuse(c, town, "assist")
        c.advance(8 * 60)
        course = town.prefix + "/bench/player"
        c.training.block(course, "wrist", cause="A sprain")
        self.refuse(c, town, "assist")
        c.training.resolve(course, "wrist", reason="Cleared to return.")
        c.atlas.locate(town.prefix + "/foreman", town.hub, reason="At market")
        self.refuse(c, town, "assist")
        self.reload(c)

    def test_model_work_depends_on_local_reading_and_live_rights(self):
        c, town = start()
        realm = c.civilisations.at(town.hub)
        rank = c.progression.get("player").rank
        visit(c, town, "compound")
        self.refuse(c, town, "prepare")
        visit(c, town, "station")
        join(c, realm, "academy")
        visit(c, town, "compound")
        self.refuse(c, town, "prepare")
        visit(c, town, "station")
        read(c, realm, "player")
        visit(c, town, "compound")
        self.refuse(c, town, "prepare", "inner")
        act(c, town, "prepare", "academy")
        self.refuse(c, town, "prepare")
        self.refuse(c, town, "drill", "cover")
        visit(c, town, "hall")
        self.assertIn("contradicts", act(c, town, "drill", "open"))
        source = realm.prefix + "/primer"
        self.assertFalse(c.legacies.understood(source, "player"))
        c = self.reload(c)
        revoked = self.reload(c)
        revoked.legacies.access(source, "player", "yard primer", granted=False, reason="Licence ends.")
        self.refuse(revoked, town, "drill", "cover")
        self.assertIn("successful", act(c, town, "drill", "cover"))
        self.assertEqual(c.legacies.understood(source, "player"), {"yard primer"})
        self.assertEqual(c.progression.get("player").rank, rank)
        self.refuse(c, town, "drill", "cover")
        self.reload(c)

    def test_capital_exercise_follows_the_archive_leaf(self):
        c, town = start(capital=True)
        realm = c.civilisations.at(town.hub)
        join(c, realm, "archive")
        read(c, realm, "player")
        visit(c, town, "compound")
        self.assertIn("archive", guide(c, town, "player")[0])
        self.refuse(c, town, "prepare", "academy")
        act(c, town, "prepare")
        visit(c, town, "hall")
        act(c, town, "drill", "crescent")
        self.assertEqual(c.legacies.understood(realm.prefix + "/legacy", "player"), {"copyist's register"})
        self.reload(c)

    def test_trades_and_licences_have_separate_scopes(self):
        for seed, answer in (("0", "wait"), ("1", "shim"), ("3", "patch"), ("4", "upper")):
            with self.subTest(seed=seed):
                c, town = start(seed)
                visit(c, town, "guild")
                before = c.dumps()
                self.assertNotIn("--option", " ".join(guide(c, town, "player")))
                self.assertEqual(before, c.dumps())
                for action in ("apprentice", "observe", "assist"):
                    act(c, town, action)
                act(c, town, "prove", answer)
                self.refuse(c, town, "prove", answer)
                office = town.prefix + "/bench"
                c.institutions.leave(office, "player", "journeyman", by="player", reason="Resignation.")
                self.refuse(c, town, "commission")
                skill = c.institutions.get(office).teaching
                self.assertTrue(c.people.practice("player", skill).qualified)
                self.reload(c)
