"""Measured travel, timed access and the actual bodies at the starting line."""

from fractions import Fraction as F
import unittest

from living_wuxia import Body, Chronicle, Injury, Person, Place, Reserve, Terms, Turning
from living_wuxia.examples import reed_sky


def pilot(*, borrowed=None):
    c = reed_sky(cosmology=True)
    c.change_rate("sky", 2, reason="Two local minutes for each reference minute")
    c.people.add_person("yu", Person("Yu"), Body("Human"), place="willowwake")
    c.progression.establish("yu", 4, basis="A stable foundation",
                            functions=("sword riding",) if borrowed is None else ())
    if borrowed is not None:
        c.progression.influence("loan", "yu", "aid", ("sword riding",),
                                duration=borrowed, source="A lender's art")
    c.reserves.set("yu", "qi", Reserve(5, 5, 4), reason="Morning")
    c.atlas.set_budget("yu", "flight", 16, reason="Endurance over water")
    c.power.calibrate("blade", "yu", "sustained", function="sword riding",
                      mode="flight", costs={"qi": 3}, basis="Crossed on the practice blade")
    return c


class PowerTravelTests(unittest.TestCase):
    def rejected(self, c, operation, *args, **kwargs):
        before = c.dumps()
        with self.assertRaises(ValueError):
            operation(*args, **kwargs)
        self.assertEqual(c.dumps(), before)

    def test_forecast_and_commit_use_the_measured_leg_and_two_clocks(self):
        c = pilot()
        before = c.dumps()
        leg = c.power.plan("blade", "flight").legs[0]
        self.assertEqual(c.dumps(), before)
        self.assertEqual(leg.arrival, 15)
        c.atlas.set_route_conditions("flight", delay=F(1, 2), reason="A gust near the pier")
        self.rejected(c, c.power.travel, "blade", leg)
        later = c.power.plan("blade", "flight").legs[0]
        self.assertEqual(later.arrival, F(31, 2))
        c.power.travel("blade", later)
        self.rejected(c, c.power.travel, "blade", later)
        saved = c.dumps()
        clone = Chronicle.loads(saved)
        self.assertEqual(clone.dumps(), saved)
        self.assertEqual(clone.power.get("blade"), c.power.get("blade"))
        self.assertEqual(clone.atlas.position("yu"), "quay")
        self.assertEqual(clone.atlas.previous_position("yu"), "willowwake")
        self.assertEqual((clone.now, clone.reading("sky")), (F(31, 4), F(31, 2)))
        self.assertEqual(clone.atlas.budgets("yu")["flight"], F(1, 2))
        self.assertEqual(clone.reserves.get("yu", "qi").amount, 2)

    def test_short_budget_and_short_burst_cannot_supply_the_route(self):
        c = pilot()
        leg = c.power.plan("blade", "flight").legs[0]
        c.power.calibrate("dash", "yu", "burst", burst_m=30, basis="From mast to landing")
        self.rejected(c, c.power.plan, "dash", "flight")
        self.rejected(c, c.power.travel, "dash", leg)
        c.atlas.set_budget("yu", "flight", 14, reason="Fatigue")
        self.assertIsNone(c.power.plan("blade", "flight"))
        self.rejected(c, c.power.travel, "blade", leg)

    def test_recheck_each_source_of_access_at_departure(self):
        for cause in ("flight", "sword riding", "seal", "empty", "bell"):
            with self.subTest(cause=cause):
                c = pilot()
                leg = c.power.plan("blade", "flight").legs[0]
                if cause in ("flight", "sword riding"):
                    injury = Injury("Knee", "Swollen", "Fall", "Cannot balance", "Worse in a gust",
                                    "Rest", "Review tomorrow", blocked=(cause,))
                    c.endurance.injure("yu", "knee", injury, evidence="At the pier")
                elif cause == "seal":
                    c.progression.influence("ward", "yu", "seal", ("sword riding",), source="Harbour ban")
                elif cause == "empty":
                    c.reserves.spend("yu", {"qi": 3}, reason="Signal at the pier")
                else:
                    c.intervals.schedule("ring", Turning("sky", 14, "A warning", "Turn back?"))
                self.rejected(c, c.power.plan, "blade", "flight")
                self.rejected(c, c.power.travel, "blade", leg)
                self.assertEqual(c.atlas.position("yu"), "willowwake")
                self.assertEqual(c.now, 0)

    def test_borrowed_support_must_last_the_entire_flight_in_reference_time(self):
        c = pilot(borrowed=7)
        self.rejected(c, c.power.plan, "blade", "flight")
        c = pilot(borrowed=F(15, 2))
        c.intervals.schedule("call", Turning("sky", 15, "Landfall", "Which berth?"))
        leg = c.power.plan("blade", "flight").legs[0]
        c.power.travel("blade", leg)
        self.assertEqual(c.now, F(15, 2))
        self.assertNotIn("sword riding", c.progression.available("yu"))
        self.assertEqual(c.intervals.intersections(0), (0, ("call",)))

    def test_a_surface_pin_does_not_give_contact_with_an_underground_site(self):
        c = pilot()
        c.atlas.add_place("below", Place("sky", "Well floor"))
        c.surface.pin("below", c.surface.point("willowwake").position, layer="underground",
                      reason="Directly below the yard")
        c.power.calibrate("touch", "yu", "attack", value=0, basis="Direct contact")
        self.assertEqual(c.surface.distance("willowwake", "below"), 0)
        self.assertEqual(c.power.at_place("touch", "willowwake").at_low, "full")
        self.assertEqual(c.power.at_place("touch", "quay").nearest_m, 20_000)
        self.rejected(c, c.power.at_place, "touch", "below")

    def test_two_other_focused_bodies_cannot_stand_in_for_absent_runners(self):
        c = reed_sky()
        c.people.add_person("judge", Person("Judge"), Body("Human"), place="willowwake")
        for who in ("lin", "bei"):
            runner = who + "-runner"
            c.people.add_person(who, Person(who), Body("Human"), place="willowwake", capacity=2)
            c.people.attach(who, runner, Body("Paper"), place="quay", reason="Second body")
            c.people.attend(who, (who, runner))
            c.progression.establish(who, 3, basis="Independent supply")
            c.power.calibrate(who, runner, "burst", burst_m=3, basis="Short run")
        c.power.calibrate("cue", "bei-runner", "reaction", basis="Turn at the signal")
        terms = Terms("willowwake", "Trial", "Reach the line", "Sprint", "Contact", "Fall",
                      "First pick of boats", "judge")
        c.bouts.challenge("race", "lin", "bei", terms)
        for who in ("lin", "bei"):
            c.bouts.answer("race", who, "accept")
        c.bouts.start("race", position="By the flag")
        options = dict(first_m=1, response_m=1, evidence="At the flag", bout="race")
        self.rejected(c, c.power.race, "mark", "lin", "bei", "cue", **options)
        self.assertFalse(c.bouts.get("race").exchanges)
        for who in ("lin", "bei"):
            c.atlas.locate(who + "-runner", "willowwake", reason="Returned with the boats")
        c.power.race("mark", "lin", "bei", "cue", **options)
        self.assertEqual(len(Chronicle.loads(c.dumps()).bouts.get("race").exchanges), 1)
