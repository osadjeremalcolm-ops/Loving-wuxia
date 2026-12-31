"""Scale IX. Local clocks, elapsed lives, evidence and interruptions."""

from fractions import Fraction as F
import json
import unittest

from living_wuxia import (AGES, Body, Chronicle, ERAS, GenerationWindow, LivedSpan,
                          Person, Place, ReedDate, Turning, YEAR, assess_lifetime)
from living_wuxia.examples import reed_sky
from living_wuxia.returning_tide import returning_tide
from living_wuxia.six_harvests import garden


def landing():
    c = Chronicle()
    c.add_world("sky")
    c.cosmos.reed_sky("sky")
    c.atlas.add_place("slip", Place("sky", "The slip"))
    c.atlas.add_place("inn", Place("sky", "The inn"))
    for key, place in (("ma", "slip"), ("su", "inn")):
        c.people.add_person(key, Person(key), Body("Human", senses=("sight",)), place=place)
    c.history.reed_sky("sky")
    return c


def retreat(c, who):
    return c.history.begin_years("read", who, 100, activity="Decipher the lost text",
                                 limits="Read only", interrupt_for="Any visitor")


class HistoryTests(unittest.TestCase):
    def reject(self, c, action, *args, **kwargs):
        saved = c.dumps()
        with self.assertRaises((TypeError, ValueError, KeyError)):
            action(*args, **kwargs)
        self.assertEqual(c.dumps(), saved)

    def replay(self, c):
        saved = c.dumps()
        restored = Chronicle.loads(saved)
        self.assertEqual(restored.dumps(), saved)
        return restored

    def test_nested_clock_history_survives_changes_to_parents_and_paid_retiming(self):
        c = garden()
        c.advance(YEAR)
        c.inner_worlds.retime("garden", 3, body="xu", function="turn the spring",
                              costs={"qi": 1}, support="Half the mill is dry")
        c.advance(YEAR)
        c.change_rate("sky", 5, reason="Acceleration")
        c.change_rate("sky", 2, reason="Renewal")
        c.advance(YEAR)
        self.assertEqual(c.history.reading_at("shoot", YEAR // 2), 6 * YEAR)
        self.assertEqual(c.history.reading_at("shoot", YEAR * 2), 18 * YEAR)
        self.assertEqual(c.history.reading_at("shoot", c.now), 30 * YEAR)
        self.assertEqual(self.replay(c).history.elapsed("shoot", YEAR), 18)
        self.assertEqual(c.history.elapsed("sky", YEAR), 3)
        self.assertEqual(c.history.elapsed("garden", 0), 15)
        self.assertEqual(json.loads(c.dumps())["format"], "lw-24")

    def test_clock_cannot_be_extrapolated_before_registration_or_after_now(self):
        c = Chronicle()
        c.add_world("a", 3)
        c.advance(7)
        c.add_world("b", F(1, 6), parent="a", reading=100)
        c.advance(1)
        self.assertEqual(c.history.reading_at("b", F(15, 2)), F(401, 4))
        for stamp in (0, 6, 9, True, 7.0):
            self.reject(c, c.history.reading_at, "b", stamp)
        self.assertEqual(self.replay(c).history.reading_at("b", 8), F(201, 2))
        self.assertEqual(json.loads(c.dumps())["format"], "lw-1")

    def test_dates_anchor_to_opening_and_the_present_moves(self):
        c = landing()
        h = c.history
        for subject in ("ash", "treaty", "today", "last", "first"):
            c.establish(subject, f"Keeper's ruling about {subject}")
        c.advance(3 * YEAR)
        h.record("today", "sky", source="Postmaster")
        h.record("last", "sky", source="Brick", ago=1)
        h.record("ash", "sky", anchor="Ash Rains", source="Dated tile")
        h.record("treaty", "sky", date=ReedDate(1, 1, 1), source="The seal")
        h.record("first", "sky", ago=AGES["Reed Sky"] + 3, source="Sediments")
        self.assertEqual(h.world_age("sky"), AGES["Reed Sky"] + 3)
        self.assertEqual(h.date("sky"), ReedDate(54, 1, 1))
        self.assertEqual(h.date("sky", subject="ash"), ReedDate(-11, 1, 1))
        self.assertEqual(h.years_since("ash"), 64)
        self.assertEqual(h.years_since("treaty"), 53)
        self.assertEqual(h.eras("treaty"), ERAS[-2:])
        self.assertEqual(h.eras("first"), (ERAS[0],))
        self.assertEqual([r.subject for r in h.timeline("sky")],
                         ["first", "ash", "treaty", "last", "today"])
        self.assertEqual(c.known("su"), ())
        self.assertEqual(self.replay(c).history.timeline("sky"), h.timeline("sky"))

    def test_reject_false_dates_and_rewriting_a_record(self):
        c = landing()
        h = c.history
        c.add_world("west")
        c.atlas.add_place("hall", Place("west", "The other shore"))
        self.reject(c, h.reed_sky, "sky")
        self.reject(c, h.reed_sky, "west")
        self.reject(c, h.record, "rumour", "sky", source="No established answer")
        c.establish("fire", "A fire struck the east bank.")
        for fields in (dict(place="hall"), dict(ago=True), dict(anchor="Ash Rains", ago=2),
                       dict(date=ReedDate(52, 1, 1)), dict(ago=AGES["Reed Sky"] + 1)):
            self.reject(c, h.record, "fire", "sky", source="The inn", **fields)
        self.assertEqual(h.timeline("sky"), ())
        h.record("fire", "sky", source="Witness")
        self.reject(c, h.record, "fire", "sky", source="Another witness", ago=80)
        self.reject(c, h.date, "west", subject="fire")

    def test_direct_witness_requires_body_presence_attention_and_sense(self):
        c = landing()
        for key in ("ma", "su"):
            c.longevity.register(key, 20, reason="Birth record")
        c.establish("box", "The box holds forged seals.")
        c.history.record("box", "sky", source="Keeper", place="slip")
        self.reject(c, c.history.witness, "box", "su", "A box", evidence="At the inn")
        self.reject(c, c.history.witness, "box", "ma", "Click", sense="hearing", evidence="Nearby")
        row = c.history.witness("box", "ma", "A blue box.", evidence="At the slip")
        self.assertEqual(row.age, 20)
        self.assertEqual(c.known("ma", "box")[0].statement, "A blue box.")
        self.assertEqual(c.known("su"), ())
        c.advance(3)
        c.atlas.locate("su", "slip", reason="Too late")
        self.reject(c, c.history.witness, "box", "su", "I saw it.", evidence="Now at the slip")
        self.assertEqual(self.replay(c).history.memories("box", "ma"), (row,))

    def test_separation_cannot_turn_inherited_memories_into_direct_observations(self):
        for share in (False, True):
            c = landing()
            c.people.attach("ma", "jade", Body("Jade"), place="slip", reason="Second vessel")
            c.longevity.register("jade", 100, reason="Carved at the old quay")
            c.establish("bell", "The bell fell into the river.")
            c.history.record("bell", "sky", ago=3, source="Witness")
            c.tell("ma", "bell", "Boatman", "I was there.")
            c.people.separate("jade", Person("Jade"), share_memories=share, reason="Awakening")
            self.assertEqual(bool(c.known("jade", "bell")), share)
            self.reject(c, c.history.witness, "bell", "jade", "I was there.", evidence="Old vessel",
                        spans=(LivedSpan(3, 3, "The carving has stood at the dock"),))
            self.assertEqual(self.replay(c).history.memories("bell", "jade"), ())

    def test_backstory_segments_end_at_registration_and_do_not_use_todays_rate(self):
        c = landing()
        c.longevity.register("su", 102, year_minutes=YEAR // 2, reason="Two feasts a year")
        c.establish("road", "The service counter closed.")
        c.history.record("road", "sky", anchor="Last public Court connection", source="Tollbook")
        c.change_rate("sky", 9, reason="Faster tides")
        c.advance(2 * YEAR)
        spans = (LivedSpan(730, 10, "A sheltered decade"), LivedSpan(1460, 20, "The return"))
        h = c.history
        self.assertEqual(h.years_since("road"), 2208)
        self.assertEqual(h.witness_age("road", "su", spans=spans), 21)
        self.assertEqual(c.longevity.exposure("su").age, 138)
        self.reject(c, h.witness, "road", "su", "Seal", evidence="Clerk", spans=spans[:1])
        local = (LivedSpan(2190, 2190, "Ordinary time"),)
        self.assertIsNone(h.witness_age("road", "su", spans=local))
        self.reject(c, h.witness, "road", "su", "Seal", evidence="Clerk", spans=local)
        memory = h.witness("road", "su", "A bell rang.", evidence="Su was on duty",
                           spans=spans, sense="hearing")
        self.assertEqual(self.replay(c).history.memories("road", "su"), (memory,))
        data = json.loads(c.dumps())
        data["events"][-1][-1][0][0] = "729"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))

    def test_anniversary_remains_local_crossing_the_calendar_boundary(self):
        c = landing()
        c.establish("seal", "The old seal was retired.")
        c.history.record("seal", "sky", date=ReedDate(-1, None, 5), source="Ledger")
        turn = c.history.anniversary("feast", "seal", years=1, repeat=True, question="Who comes?")
        self.assertEqual(turn.at, YEAR - 1440)
        c.change_rate("sky", 2, reason="The deep pulse")
        retreat(c, "ma")
        stop = c.history.review(proceed=True)
        self.assertEqual(stop.boundary.due, ("feast",))
        self.assertEqual(c.now, (YEAR - 1440) // 2)
        self.assertEqual(c.history.date("sky"), ReedDate(51, None, 5))
        c.intervals.resolve("feast", "The ferryman comes alone.")
        self.assertEqual(self.replay(c).intervals.next_at("feast"), 2 * YEAR - 1440)

    def test_life_forecast_and_question_tie_then_only_authorised_time_can_pass(self):
        c = landing()
        for key, age in (("ma", 200), ("su", 50)):
            c.longevity.register(key, age, reason="Examined")
            assess_lifetime(c, key, age + 10, reason="Physician's judgement")
        c.intervals.schedule("flood", Turning("sky", 10 * YEAR, "High water", "Is anyone hurt?"))
        retreat(c, "ma")
        saved = c.dumps()
        plan = c.history.review(watch=("su", "ma"))
        self.assertEqual(saved, c.dumps())
        self.assertEqual(plan.reassess, ("su", "ma"))
        self.assertEqual(plan.boundary.due, ("flood",))
        self.assertEqual(c.history.review(watch=("su", "ma"), proceed=True), plan)
        self.assertEqual(c.now, 10 * YEAR)
        self.assertEqual(c.people.experience("su").state, "active")
        c.intervals.resolve("flood", "Su needs help.", interrupt="Help Su?")
        self.assertEqual(c.history.review(proceed=True).boundary.duration, 0)
        c.intervals.resume("Stay with the records.")
        assess_lifetime(c, "ma", 245, reason="The fever lifted")
        next_stop = c.history.review(watch=("ma",), proceed=True)
        self.assertEqual((c.now, next_stop.reassess), (45 * YEAR, ("ma",)))
        self.assertEqual(c.history.review(watch=("ma",), proceed=True).boundary.duration, 0)
        self.assertTrue(c.history.review(proceed=True).boundary.endpoint)
        self.assertEqual(self.replay(c).now, 100 * YEAR)

    def test_life_forecast_respects_another_world_and_a_change_of_speed(self):
        c = garden()
        assess_lifetime(c, "lan", 83, reason="Good health")
        retreat(c, "xu")
        self.assertEqual(c.history.review(watch=("lan",)).boundary.duration, 10 * YEAR)
        c.change_rate("garden", 3, reason="Winter")
        self.assertEqual(c.history.review(watch=("lan",), proceed=True).boundary.duration, 20 * YEAR)
        self.assertEqual(c.longevity.exposure("lan").age, 83)
        self.assertEqual(self.replay(c).intervals.current().elapsed, 20 * YEAR)

    def test_generations_overlap_without_stacking_or_changing_existing_people(self):
        c = reed_sky(cosmology=True)
        h = c.history
        for key, place in (("shore", "middle-reach"), ("yard", "willowwake")):
            w = GenerationWindow(place, 0, 50 * YEAR, "The well returns", "golden", "Genius", 5)
            h.document(key, w)
        self.reject(c, h.document, "yard", w)
        self.assertEqual(h.generations("willowwake"), ("shore", "yard"))
        self.assertEqual(h.generations("white-ox"), ("shore",))
        self.assertEqual(h.generations("sunmarket"), ())
        self.assertEqual(h.generation("yard").project(c, 10_000)["Genius"], 5)
        c.advance(50 * YEAR)
        self.assertEqual(h.generations("willowwake"), ())
        self.assertEqual(self.replay(c).history.generations("willowwake", at=0), ("shore", "yard"))
        self.reject(c, h.generations, "willowwake", at=c.now + 1)

    def test_earlier_pause_survives_private_calendar_alignment_and_generations(self):
        c = returning_tide()
        self.assertEqual(json.loads(c.dumps())["format"], "lw-25")
        scene = c.scenes.inspect()
        c.history.reed_sky("sky")
        c.history.document("tide", GenerationWindow("jetty", 0, YEAR, "Well", "golden", "Genius", 4))
        self.assertEqual(self.replay(c).scenes.inspect(), scene)
        data = json.loads(c.dumps())
        self.assertEqual(data["format"], "lw-26")
        data["format"] = "lw-25"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
