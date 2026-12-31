"""Ambitions, questions, local rates, priority decisions and private receipts."""

from dataclasses import replace
from fractions import Fraction
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from living_wuxia import (Archive, Body, Chronicle, Command, Crop, Demonstration, Institution,
                          Person, Place, Polity, Practice, PublicFund, Reserve, Service, Turning,
                          YEAR, assess_lifetime, open_book)
from living_wuxia.background import (Ambition, Contribute, Disburse, Invite, Petition, Provision,
                                     Purchase, Rehearse, SeekBreakthrough, TakeWatch)
from living_wuxia.moth_rice import moth_rice


def kingdom():
    c = Chronicle()
    c.add_world("land")
    c.add_world("mirror", 2, parent="land")
    for key, world in (("ford", "land"), ("palace", "land"), ("peak", "mirror")):
        c.atlas.add_place(key, Place(world, key.title()))
    for key, place in (("pc", "ford"), ("bao", "ford"), ("sen", "ford"), ("mo", "ford"),
                       ("yu", "peak"), ("xiao", "peak"), ("regent", "palace"),
                       ("clerk", "palace")):
        c.people.add_person(key, Person(key), Body("Human", senses=("hearing",)), place=place)
    return c


def begin(c, until=50):
    c.intervals.begin("rain", "pc", until, activity="Wait for the river to fall.",
                      limits="Stay on the bank.", interrupt_for="A call from the ferry.")


def market(c):
    c.harvest.reap("bowl", Crop("Dates", "cup", "ford", "mo", 1, 1, "Mo", "Mo", "Mo",
                                "Debt paid", "The last cup"))
    c.services.set("dates", Service("ford", "Dates", 2, provider="mo"), reason="Fair")
    for key in ("bao", "sen"):
        c.markets.fund(key, 3, "Travel purse")
    return Purchase("dates", "mo", "bowl", 1, ceiling=2, keep=1)


def palace(c):
    c.institutions.found("crown", Institution(
        "House of Kites", "Kingdom", "palace", "Keep the peace", "Salt dues",
        "Floodplain", "Feed the ferrymen first"), founder="regent",
        powers=("table", "procedure", "seal", "guard"), reason="Coronation")
    c.courts.charter("crown", Polity("Kite seal", "Floodplain", "Empty granaries", "Vote"))
    c.courts.procedure("crown", "levy", ("boatmen", "farmers"), by="regent", reason="Compact")


class BackgroundTests(unittest.TestCase):
    def replay(self, c):
        raw = c.dumps()
        clone = Chronicle.loads(raw)
        self.assertEqual(clone.dumps(), raw)
        return clone

    def test_last_cup_needs_a_ruling_then_live_fallback(self):
        c = kingdom()
        buy = market(c)
        for who in ("sen", "bao"):
            c.background.plan(who, Ambition(who, "ford", "Supper", (
                buy, Invite("pc", "supper", "Share a bowl?", who))),
                first=7, reason="Before the ferry sails")
        begin(c)
        result = c.background.run()
        self.assertEqual((result.when, result.reason, result.decisions), (7, "conflict", ()))
        self.assertIn("lot/bowl", result.disputed)
        self.assertEqual(c.harvest.available("bowl"), 1)
        c = self.replay(c)
        self.assertEqual(c.background.run(), result)
        first = c.background.act("sen", reason="Sen had a tally for this batch.")
        self.assertEqual(first.choice.index, 0)
        self.assertEqual(c.harvest.lot(first.event).holder, "sen")
        result = c.background.run()
        self.assertEqual((result.when, result.reason), (7, "question"))
        self.assertEqual(result.due, ("review/bao/1",))
        self.assertEqual(result.decisions[0].choice.index, 1)
        self.assertEqual(c.markets.balance("bao"), 3)
        self.assertEqual(c.markets.balance("sen"), 1)
        self.assertEqual(c.markets.balance("mo"), 2)
        self.assertFalse(c.social.agreed("activity/bao/1"))
        self.assertEqual(self.replay(c).background.history("sen"), (first,))

    def test_rate_change_budget_endpoint_and_split_invariance(self):
        c = kingdom()
        c.training.begin("path", "yu", "Walk an unbroken circle")
        c.background.plan("walk", Ambition("yu", "peak", "Track", (
            Rehearse("path", "circle", 3),), target=4), first=6, period=6, reason="Master's order")
        c.intervals.schedule("wind", Turning("land", 3, "Storm", "How fast is the mirror?"))
        begin(c, 15)
        stop = c.background.run()
        self.assertEqual((stop.reason, stop.when, stop.decisions), ("question", 3, ()))
        c.change_rate("mirror", Fraction(3, 2), "Storm")
        c.intervals.resolve("wind", "The mirror slowed.")
        other = self.replay(c)
        outcome = c.background.run()
        self.assertEqual((outcome.reason, outcome.when), ("endpoint", 15))
        self.assertEqual([r.when for r in outcome.decisions], [3, 7, 11, 15])
        self.assertEqual(other.background.run(limit=2).reason, "limit")
        self.assertEqual(other.now, 7)
        other = self.replay(other)
        self.assertEqual(other.background.run(limit=2).reason, "endpoint")
        self.assertEqual(c.dumps(), other.dumps())
        self.assertEqual(c.training.get("path").spent, 12)
        self.assertIsNone(c.intervals.next_at("walk"))
        self.assertEqual(c.background.run().decisions, ())
        self.assertEqual(c.intervals.end("The day is over.").elapsed, 15)

    def test_revision_after_two_stalls_and_withdrawal(self):
        c = kingdom()
        buy = market(c)
        first = Ambition("sen", "ford", "Walk away if too dear", (replace(buy, ceiling=1),),
                         review_after=2)
        c.background.plan("dates", first, first=0, period=2, reason="Saving for rent")
        c.background.plan("later", replace(first, body="bao"), first=19, reason="Evening")
        c.background.cancel("later", reason="Already ate")
        begin(c)
        before = c.dumps()
        self.assertTrue(c.background.preview("dates").obstacles)
        self.assertEqual(c.dumps(), before)
        result = c.background.run()
        self.assertEqual((result.when, result.due), (2, ("review/dates/2",)))
        self.assertEqual(result.decisions[-1].stalled, 2)
        c.background.revise("dates", replace(first, options=(buy,), target=1),
                            reason="The landlord waived a copper.")
        c.intervals.resolve(result.due[0], "Try once more at the new limit.")
        result = c.background.run()
        last, = result.decisions
        self.assertEqual((last.event, last.revision, last.stalled, last.successes),
                         ("activity/dates/3", 2, 0, 1))
        self.assertEqual(len(self.replay(c).background.revisions("dates")), 2)
        self.assertEqual(len(c.background.history("dates")), 3)
        self.assertFalse(c.intervals.due())

    def test_own_work_then_proposal_waits_for_real_evidence(self):
        c = kingdom()
        c.progression.establish("yu", 1, basis="First foothold")
        c.training.begin("foot", "yu", "Thread a rope", target=2, steps=("cross",))
        c.people.set_practice("xiao", "balance", Practice(True, teaching=True, available=True),
                              reason="Public lesson")
        c.reserves.set("yu", "qi", Reserve(4, 4, 2), reason="Rested")
        c.background.plan("rope", Ambition("yu", "peak", "Return to the sect", (
            SeekBreakthrough("foot", "Silent passage", "A torn ankle"),
            Rehearse("foot", "rope", 10, "cross", "xiao", "balance", "qi", 2))),
            first=10, period=10, reason="A promised crossing")
        begin(c)
        result = c.background.run()
        self.assertEqual((result.reason, result.when), ("question", 10))
        self.assertEqual([r.choice.index for r in result.decisions], [1, 0])
        self.assertEqual(c.reserves.get("yu", "qi").amount, 2)
        self.assertEqual(c.progression.get("yu").rank, 1)
        c = self.replay(c)
        key, = c.progression.pending("yu")
        self.assertEqual(key, "activity/rope/2")
        self.assertEqual(c.known("pc"), ())
        c.progression.resolve(key, "success", Demonstration(
            "Kept the cord dry", "A second passage", "independent", "Open channel"),
            changes="A steadier pulse")
        c.intervals.resolve(result.due[0], "The master verified the passage.")
        self.assertEqual(c.background.run().reason, "endpoint")
        self.assertEqual(self.replay(c).progression.get("yu").rank, 2)
        self.assertIsNone(c.intervals.next_at("rope"))

    def test_interrupted_instant_allows_explicit_resolution_only(self):
        c = kingdom()
        buy = market(c)
        c.background.plan("dates", Ambition("sen", "ford", "Eat", (buy,)),
                          first=3, reason="Before sunset")
        c.intervals.schedule("call", Turning("land", 3, "Horn", "Board the boat?"))
        begin(c)
        self.assertEqual(c.background.run().reason, "question")
        c.intervals.resolve("call", "Gate opened", interrupt="Leave?")
        self.assertEqual(c.background.run().reason, "paused")
        self.assertEqual(c.harvest.available("bowl"), 1)
        c.background.act("dates", reason="The gate is beyond the stall.")
        self.assertEqual(c.background.run().reason, "paused")
        self.assertEqual(c.now, 3)
        c = self.replay(c)
        c.intervals.resume("Stay at the ford.")
        self.assertEqual(c.background.run().reason, "endpoint")
        self.assertEqual(c.markets.balance("sen"), 1)

    def test_watch_ends_after_recovery_and_real_authority_can_lapse(self):
        c = kingdom()
        palace(c)
        watch = TakeWatch("crown", "guard", "Light a beacon", 4, recovery=2)
        c.background.plan("walls", Ambition("regent", "palace", "Hold the gates", (watch,)),
                          first=0, period=5, through=20, reason="A relief guard is late.")
        c.intervals.schedule("abdicate", Turning("land", 12, "Succession", "Who now rules?"))
        begin(c)
        result = c.background.run()
        self.assertEqual([d.choice.index for d in result.decisions], [0, None, 0])
        self.assertEqual(result.when, 12)
        c.institutions.leave("crown", "regent", "founder", by="regent", reason="Abdication")
        c.intervals.resolve("abdicate", "The seat falls vacant.")
        recovery, retired = c.background.run().decisions
        self.assertIn("recovery", recovery.choice.obstacles[0])
        self.assertIn("appointment", retired.choice.obstacles[0])
        self.assertEqual(len(self.replay(c).forces.duties("regent")), 2)

    def test_shortage_and_army_demand_reach_the_court_without_any_votes(self):
        c = kingdom()
        palace(c)
        c.forces.commission("guard", Command(
            "Clerk", "Guard the court", "For board", "Thaw", "Cold", "Cooks"), promised=200)
        c.forces.muster("guard", ("one", "two", "three"), "palace", reason="Roll call")
        c.harvest.reap("millet", Crop("Millet", "daily portion", "palace", "regent", 1, 5,
                                      "Kite", "Regent", "Cooks", "Gates", "Kite"))
        c.background.plan("food", Ambition("regent", "palace", "Keep the levy fed", (
            Provision("guard", "millet", reserve=1),
            Petition("crown", "levy", "Release the autumn tithe", "Dismiss one watch"))),
            first=0, period=1440, reason="One portion per head")
        begin(c, 5000)
        result = c.background.run()
        self.assertEqual((result.reason, result.when, result.due), ("question", 1440, ("review/food/2",)))
        self.assertEqual(c.harvest.available("millet"), 2)
        motion = self.replay(c).courts.motion("activity/food/2")
        self.assertEqual((motion.needed, motion.votes, motion.closed), (2, (), None))
        self.assertIsNone(c.intervals.next_at("food"))
        self.assertEqual(c.known("pc"), ())

    def test_revenue_and_arrears_compete_for_the_same_purse(self):
        c = kingdom()
        palace(c)
        c.districts.open("bridge", PublicFund("palace", "crown", "Planks"))
        c.markets.fund("clerk", 16, "Wages")
        c.districts.collect("bridge", "clerk", 8, basis="Winter subscription")
        c.districts.commit("bill", "bridge", "mo", "Planks", 8, authority="Regent")
        c.districts.defer("bill", 10, agreement="Mo will wait")
        c.districts.commit("wage", "bridge", "bao", "Planks", 8, authority="Regent")
        c.districts.pay("wage", 8, receipt="Paid")
        c.background.plan("levy", Ambition("clerk", "palace", "Rescue the bridge", (
            Contribute("bridge", 8),)), first=10, reason="Spring subscription")
        c.background.plan("bill", Ambition("regent", "palace", "Clear debts", (
            Disburse("bill", "seal"),)), first=10, reason="Mo demands payment")
        begin(c)
        self.assertEqual(c.background.run().disputed, ("account/bridge",))
        self.assertEqual(c.markets.balance("bridge"), 0)
        c.background.act("levy", reason="Tax tables open before the treasury.")
        self.assertEqual(c.background.run().reason, "endpoint")
        self.assertEqual(self.replay(c).districts.owing("bridge"), ())
        self.assertEqual(c.markets.balance("mo"), 8)
        self.assertEqual(c.markets.balance("clerk"), 0)

    def test_control_is_per_person_across_bodies_and_new_owners(self):
        c = kingdom()
        buy = market(c)
        c.people.attach("bao", "double", Body("Spirit"), place="ford", reason="A mirror")
        c.background.plan("old", Ambition("double", "ford", "Eat", (buy,)),
                          first=3, reason="Late lunch")
        c.background.protect("bao")
        with self.assertRaises(ValueError):
            c.background.plan("new", Ambition("bao", "ford", "Eat", (buy,)),
                              first=1, reason="Earlier lunch")
        self.assertIn("retains", c.background.preview("old").obstacles[0])
        c.people.separate("double", Person("Dan"), share_memories=False, reason="Independent")
        c.background.plan("sell", Ambition("sen", "ford", "Eat", (buy,)),
                          first=7, reason="Hungry")
        c.background.protect("mo")
        begin(c)
        with self.assertRaises(ValueError):
            c.background.plan("fake", Ambition("pc", "ford", "Eat", (buy,)),
                              first=2, reason="Attempt to direct the player")
        self.assertEqual([d.choice.index for d in c.background.run().decisions], [None, None])
        self.assertEqual(self.replay(c).harvest.available("bowl"), 1)

    def test_a_new_person_in_the_same_body_does_not_inherit_an_invitation(self):
        c = kingdom()
        c.people.attach("bao", "echo", Body("Spirit", senses=("hearing",)),
                        place="ford", reason="Reflected voice")
        c.background.plan("secret", Ambition("sen", "ford", "Confide", (
            Invite("echo", "chart", "Will you hide the chart?", "Sen"),)),
            first=4, reason="Only Bao can know.")
        c.people.separate("echo", Person("Wei"), share_memories=False, reason="Independent")
        begin(c)
        result = c.background.run()
        self.assertIsNone(result.decisions[0].choice.index)
        self.assertIn("intended participant", result.decisions[0].choice.obstacles[0])
        self.assertEqual(self.replay(c).known("echo"), ())

    def test_many_independent_pupils_can_stop_and_reload_during_the_same_bell(self):
        c = kingdom()
        for n in range(24):
            name = f"pupil-{n:02d}"
            c.people.add_person(name, Person(name), Body("Human"), place="peak")
            c.training.begin(name, name, "Collect falling leaves")
            c.background.plan(name, Ambition(name, "peak", "Speed", (
                Rehearse(name, "catch", 2),)), first=2, reason="One class")
        begin(c, 2)
        batch = c.background.run(limit=10)
        self.assertEqual((batch.reason, batch.when, len(batch.due)), ("limit", 1, 14))
        c = self.replay(c)
        c.background.protect("pupil-15")
        rest = c.background.run()
        self.assertEqual((rest.reason, rest.when, len(rest.decisions)), ("endpoint", 2, 14))
        self.assertEqual(c.training.get("pupil-15").spent, 0)
        self.assertEqual(sum(c.training.get(f"pupil-{n:02d}").spent for n in range(24)), 46)
        self.assertEqual(self.replay(c).background.agenda(), ())

    def test_life_forecast_takes_precedence_and_never_kills_or_spends(self):
        c = kingdom()
        buy = market(c)
        c.longevity.register("sen", 40, reason="Register")
        assess_lifetime(c, "sen", 80, reason="Before a long retreat")
        c.background.plan("visit", Ambition("sen", "ford", "Collect", (buy,)),
                          first=40 * YEAR, reason="End of retreat")
        begin(c, 50 * YEAR)
        batch = c.background.run(watch=("sen",))
        self.assertEqual((batch.reason, batch.when, batch.reassess), ("lifespan", 40 * YEAR, ("sen",)))
        self.assertEqual(batch.due, ("visit",))
        self.assertEqual(c.people.experience("sen").state, "active")
        self.assertEqual(c.background.run(watch=("sen",)), batch)
        c.people.set_state("sen", "ended", reason="Died of illness")
        self.assertIsNone(c.background.run().decisions[0].choice.action)
        self.assertEqual(self.replay(c).harvest.available("bowl"), 1)

    def test_private_plans_preserve_still_and_replay_in_an_archive(self):
        c = moth_rice()
        stop = c.scenes.resume()
        c.background.protect("dou")
        job = Ambition("lan", "ridge", "Try harder", (Rehearse("flight", "vault", 1),))
        c.background.plan("trial", job, first=90, reason="A second route")
        c.background.revise("trial", replace(job, aim="Try the ridge"), reason="Snow")
        self.assertEqual([a.key for a in c.background.agenda(owner="lan")], ["bridge", "trial"])
        self.assertEqual(c.background.agenda(place="quay")[0].review, "review/ferry/3")
        c.background.cancel("trial", reason="The pass closed.")
        self.assertEqual([a.key for a in c.background.agenda()], ["ferry", "bridge"])
        self.assertEqual(c.scenes.resume(), stop)
        self.assertEqual(json.loads(c.dumps())["format"], "lw-27")
        with TemporaryDirectory() as tmp:
            archive = Archive(Path(tmp) / "game.db", "North Ferry", rules="Scale IX")
            point = archive.start(c, handover="Wait for the miller.")
            rules = Path(__file__).resolve().parents[1] / "rules"
            book = Path(tmp) / "book"
            archive.transfer_book(point, book, rules_dir=rules)
            restored = open_book(book, rules_dir=rules)
            self.assertEqual(restored.session().scenes.resume(), stop)
            self.assertEqual(restored, point)

    def test_missing_permission_overdue_and_key_collisions_have_no_side_effects(self):
        c = kingdom()
        buy = market(c)
        goal = Ambition("sen", "ford", "Eat", (buy,))
        c.background.plan("buy", goal, first=1, period=2, reason="Lunch")
        with self.assertRaises(ValueError):
            c.background.run()
        c.advance(2)
        begin(c, 3)
        before = c.dumps()
        self.assertEqual(c.background.run().reason, "overdue")
        with self.assertRaises(ValueError):
            c.background.act("buy", reason="Too late")
        self.assertEqual(before, c.dumps())
        c.intervals.resolve("buy", "Missed the first bell.")
        c.harvest.reap("activity/buy/2", Crop("Bean", "pod", "ford", "mo", 1, 1, "Mo", "Mo",
                                              "Mo", "Rent", "First pick"))
        c.intervals.step()
        before = c.dumps()
        with self.assertRaises(ValueError):
            c.background.run()
        self.assertEqual(c.dumps(), before)
        self.assertEqual(c.harvest.available("bowl"), 1)
        for count in (True, 0, 1.5):
            with self.assertRaises(ValueError):
                c.background.run(limit=count)
        with self.assertRaises(ValueError):
            replace(goal, options=(object(),))
        with self.assertRaises(ValueError):
            replace(goal, target=False)

    def test_replay_rechecks_selected_action_and_every_receipt(self):
        original = moth_rice().dumps()
        for edit in ("outcome", "option", "nested", "unknown", "version"):
            data = json.loads(original)
            plan = next(e for e in data["events"] if e[:3] == ["background", "plan", "ferry"])
            act = next(e for e in data["events"] if e[:3] == ["background", "act", "ferry"])
            if edit == "outcome":
                act[4]["outcome"] = "Gift"
            elif edit == "option":
                act[4]["choice"]["index"] = False
            elif edit == "nested":
                act[-1].pop(0)
            elif edit == "unknown":
                plan[3]["options"][0][0] = "Untrusted"
            else:
                data["format"] = "lw-26"
            with self.subTest(edit=edit), self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(data))
