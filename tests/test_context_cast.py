"""What belongs in a cast note and what the speaker can actually remember."""

from dataclasses import FrozenInstanceError
import unittest

from living_wuxia import Body, Chronicle, new_campaign
from living_wuxia.context_cast import portrayal
from living_wuxia.motives import Heard
from living_wuxia.oven_snow import HAND, QUESTION, oven_snow
from living_wuxia.personality import Reaction, Temperament
from living_wuxia.routines import Routine


def travel(c, route):
    for step in route.split():
        way, _, option = step.partition(":")
        c.exploration.go(way, option=option)
        if c.turns.current():
            raise AssertionError(step)


class CastTests(unittest.TestCase):
    def test_the_paper_stays_folded_and_the_door_stays_shut(self):
        c = oven_snow()
        raw = c.dumps()
        view = portrayal(c, "nan", ("sketch",), listener="guest")
        self.assertIn(HAND, view.render())
        self.assertIn(QUESTION, view.memory.said_to_listener)
        self.assertIn("GM only", view.lines()[0])
        self.assertNotIn("whale", view.render())
        self.assertNotIn("missing visitor", view.render())
        porter = portrayal(c, "porter", listener="guest")
        self.assertIn("none confirmed", porter.render())
        self.assertEqual([a.statement for a in porter.memory.accounts], ["Yao"])
        self.assertNotIn(QUESTION, porter.render())
        self.assertEqual(view, portrayal(Chronicle.loads(raw), "nan", ("sketch",), listener="guest"))
        self.assertEqual(c.dumps(), raw)
        with self.assertRaises(FrozenInstanceError):
            view.name = "Changed"

    def test_own_inference_and_directed_change_stay_separate(self):
        c = oven_snow()
        c.scenes.infer("guest", "visitor", "A runner may have borrowed a coat.",
                       evidence=(("visitor", 1),))
        c.social.record("guest", "nan", "trust", "worried", reason="The delay")
        c.social.record("guest", "nan", "trust", "grateful", reason="Kept the fold")
        c.social.record("nan", "guest", "trust", "mistrust", reason="Private doubt")
        v = portrayal(c, "guest", ("visitor",), listener="nan", limit=1)
        self.assertEqual(len(v.memory.accounts), 1)
        self.assertEqual(v.memory.toward, (("trust", "grateful"),))
        self.assertIn("worried → grateful", v.render())
        self.assertIn("Personal inference · A runner", v.render())
        self.assertNotIn("Private doubt", v.render())
        self.assertNotIn("brown", v.render())
        self.assertFalse(portrayal(c, "nan", ("visitor",)).memory.opinions)

    def test_priorities_react_only_to_the_latest_personal_report(self):
        c = oven_snow()
        c.personality.set("nan", Temperament(("work", "peace")), reason="Apprentice")
        watch = Reaction("Keep the store shut.", (Heard("snow", statement="Blizzard"),),
                         prefer=("peace",), avoid=("work",))
        c.personality.set("nan", Temperament(("peace", "work"), (watch,)), reason="Keeper")
        c.tell("guest", "snow", "Porter", "Blizzard")
        self.assertNotIn(watch.reason, portrayal(c, "nan").render())
        c.tell("nan", "snow", "Porter", "Blizzard")
        before = portrayal(c, "nan")
        self.assertIn("Original priorities · work", before.render())
        self.assertIn("Current priorities · peace", before.render())
        self.assertIn(watch.reason, before.render())
        c.tell("nan", "snow", "Porter", "Clear")
        self.assertNotIn(watch.reason, portrayal(c, "nan").render())
        self.assertIn(watch.reason, before.render())

    def test_calendar_limit_orders_by_elapsed_time_and_obeys_cancellations(self):
        c = oven_snow()
        c.add_world("fast", rate=5, reading=4000)
        c.calendar.add("task", Routine("fast", "Check the sill", 4100, 1, participants=("guest",)))
        now = portrayal(c, "guest", limit=1)
        self.assertIn("Check the sill", now.render())
        self.assertNotIn("Bring Ah Yu", now.render())
        c.calendar.cancel("task", 4100, reason="Someone else took the shift")
        self.assertIn("Bring Ah Yu", portrayal(c, "guest", limit=1).render())

    def test_divided_attention_and_dormancy(self):
        c = oven_snow()
        c.people.attach("nan", "echo", Body("Mirror"), place="store", passive=True,
                        reason="A second view")
        v = portrayal(c, "nan", listener="porter")
        self.assertIn("passive only", v.render())
        self.assertIn("Shared site with Yao · Store", v.render())
        c.people.link("echo", False, reason="Frost")
        self.assertIn("none confirmed", portrayal(c, "nan", listener="porter").render())
        c.people.set_state("nan", "dormant", reason="Winter sleep")
        asleep = portrayal(c, "nan", listener="guest")
        self.assertEqual(asleep.state, "dormant")
        self.assertIn("none confirmed", asleep.render())
        self.assertIn(HAND, asleep.render())

    def test_invalid_arguments_do_not_change_the_scene(self):
        c = oven_snow()
        raw = c.dumps()
        for kw in (dict(limit=0), dict(limit=True), dict(listener="nan"),
                   dict(subjects="cake"), dict(listener="unknown")):
            with self.assertRaises((KeyError, TypeError, ValueError)):
                portrayal(c, "nan", **kw)
        self.assertEqual(c.dumps(), raw)

    def test_decisions_replace_plans_and_authority_can_move(self):
        c = new_campaign(origin="crown", seed=4, choices=dict(people="eel", coins=100,
                         standing="merchant", training="adept"))
        c.exploration.go("low", seed="kelp")
        travel(c, "city streets meet talk:courier mock:courier")
        town, = c.urban.history()
        courier = c.neighbours.residents(town.hub)["courier"]
        first = portrayal(c, courier, listener="player")
        self.assertIn("acquaintance → grudge", first.render())
        self.assertIn("I want a different doorstep.", first.render())
        self.assertIn("Collect letters", first.render())
        travel(c, "rest bazaar terrace compound rest convene advocate:gate")
        master = town.prefix + "/jade-master"
        self.assertIn("Post · Jade Sluice Sect · sect master", portrayal(c, master).render())
        travel(c, "wait:1440 " * 4)
        raw = c.dumps()
        retired = portrayal(c, master, listener="player")
        self.assertIn("Post · Jade Sluice Sect · grand elder", retired.render())
        self.assertNotIn("Post · Jade Sluice Sect · sect master", retired.render())
        self.assertNotIn("appoint", retired.render())
        self.assertIn("Support a witnessed public lesson", retired.render())
        last = portrayal(c, courier, listener="player")
        self.assertIn("Past attempt · Take a room above the market", last.render())
        self.assertNotIn("Plan ·", last.render())
        self.assertEqual(c.dumps(), raw)
        self.assertEqual(retired, portrayal(Chronicle.loads(raw), master, listener="player"))
