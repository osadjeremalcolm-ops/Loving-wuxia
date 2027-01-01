"""All nine scales meet at the last lift of moonwort."""

from fractions import Fraction
import unittest

from living_wuxia import (Body, Chronicle, Institution, KINGDOM_AFFILIATIONS, Person,
                          Reserve, SECT_ROLLS, SECT_SCALES, Turning)
from living_wuxia.census import Count
from living_wuxia.era_scale import YEAR, golden_comparison
from living_wuxia.kinetics import kinetics, transit_minutes
from living_wuxia.lifetime_scale import life_scale
from living_wuxia.orchard_sail import orchard_sail
from living_wuxia.organisation_scale import KINGDOM_THRESHOLDS
from living_wuxia.returning_tide import returning_tide
from living_wuxia.six_harvests import six_harvests


def dispatch():
    """One possible choice for Lan. Only the receipt travels on to the quay."""
    c = six_harvests()
    c.history.reed_sky("sky")
    c.people.add_person("yu", Person("Yu", homes=("willowwake",)),
                        Body("Human", senses=("sight", "hearing")), place="willowwake")
    c.progression.establish("yu", 4, basis="A stable foundation", functions=("sword riding",))
    c.practitioners.track("willowwake", "yu", martial=True, source="The guild's home roll")
    c.reserves.set("yu", "qi", Reserve(5, 5, 4), reason="Morning")
    c.atlas.set_budget("yu", "flight", 16, reason="Endurance over water")
    c.power.calibrate("blade", "yu", "sustained", function="sword riding",
                      mode="flight", costs={"qi": 3}, basis="A measured practice flight")
    c.institutions.found("hall", Institution("Moonwort Hall", "Guild", "willowwake",
                         "Care for travellers", "Fees", "Staff", "Tea"), founder="min",
                         powers=("passage",), reason="The first harvest")
    source = f"moonwort @ {c.reading('garden')}"
    c.social.propose("order", "lan", ("min", "lan"), "Send twelve fresh baskets by bough")
    for person in ("min", "lan"):
        c.social.answer("order", person, "accept")
    c.pacts.ratify("sale", "hall", "garden", "bough", by="min", delegate="lan",
                   agreement="order", modes=("cargo",), basis="The growers agree.")
    c.pacts.ship("sale", source, "delivery", 12, by="min", recipient="min",
                 reason="Lan releases the cuttings.")
    c.pacts.revoke("sale", by="lan", reason="One agreed shipment")
    c.harvest.receive("delivery")
    c.scenes.say("receipt", "min", "consignment", "All twelve arrived. Tell the quay.",
                 source="Min", to=("yu",))
    c.intervals.schedule("bell", Turning("garden", c.reading("garden") + 90,
                                         "The bank crew rings the bell.", "Who goes to help?"))
    return c, source


class ScaleIntegrationTests(unittest.TestCase):
    def test_one_dispatch_two_possible_local_rates(self):
        c, source = dispatch()
        self.assertEqual(c.cosmos.ancestors("shoot"), ("garden", "sky"))
        self.assertEqual(c.regions.containing("quay"), c.regions.containing("willowwake"))
        self.assertEqual(c.surface.distance("willowwake", "quay"), 20)
        self.assertEqual(c.population.report("gardens").residents, Count(2400))
        self.assertEqual(c.population.path("willowwake")[-1], "reed-sky")
        self.assertEqual(c.practitioners.current("willowwake").at(4), Count(1))
        start, saved = c.now, c.dumps()
        trip = c.power.plan("blade", "flight")
        self.assertEqual(trip.arrival - trip.start, 15)
        c.power.travel("blade", trip.legs[0])
        self.assertEqual(c.intervals.due(), ("bell",))
        restored = Chronicle.loads(c.dumps())
        self.assertEqual(restored.dumps(), c.dumps())
        self.assertEqual(restored.intervals.due(), ("bell",))
        for world, local in (("sky", 15), ("garden", 90), ("shoot", 180)):
            self.assertEqual(restored.history.elapsed(world, start), Fraction(local, YEAR))
        self.assertEqual(restored.atlas.position("yu"), "quay")
        self.assertEqual(restored.reserves.get("yu", "qi").amount, 2)
        self.assertEqual(restored.atlas.budgets("yu")["flight"], 1)
        self.assertEqual(restored.practitioners.current("willowwake").at(4), Count(1))
        self.assertEqual(restored.harvest.available(source), 8)
        lot = restored.harvest.lot("delivery")
        self.assertEqual((lot.place, lot.holder, lot.quantity), ("willowwake", "min", 12))
        self.assertTrue(restored.scenes.recall("yu", "consignment"))
        self.assertFalse(restored.scenes.recall("ya", "consignment"))

        other = Chronicle.loads(saved)
        other.inner_worlds.retime("garden", 9, body="xu", function="turn the spring",
                                  costs={"qi": 1}, support="The crews raise three more vanes.")
        self.assertEqual(other.intervals.intersections(15), (10, ("bell",)))
        before = other.dumps()
        with self.assertRaisesRegex(ValueError, "intervening event"):
            other.power.travel("blade", trip.legs[0])
        self.assertEqual(other.dumps(), before)
        self.assertEqual(other.now, start)
        self.assertEqual(other.atlas.position("yu"), "willowwake")
        self.assertEqual(other.atlas.budgets("yu")["flight"], 16)
        self.assertEqual(other.reserves.get("yu", "qi").amount, 5)
        self.assertEqual(other.reserves.get("xu", "qi").amount, 4)
        self.assertEqual(Chronicle.loads(before).dumps(), before)

    def test_expert_scarcity_is_compatible_with_typical_lower_bounds(self):
        # A stress test, never a quota. Try one distinct resident expert per school.
        c = returning_tide()
        for region in ("reed-sky", "long-loom"):
            roll = SECT_ROLLS[region]
            residents = c.practitioners.current(region)
            for rank in range(1, 31):
                demand = sum(n for n, band in zip(roll.counts, SECT_SCALES, strict=True)
                             if band.experts[0] >= rank)
                self.assertLessEqual(demand, residents.at_least(rank).low, (region, rank))
        # The upper end is exceptional in both regions.
        for region, standing in (("reed-sky", "Immortal Sect"), ("long-loom", "Peak Sect")):
            index = next(i for i, band in enumerate(SECT_SCALES) if band.standing == standing)
            high = SECT_SCALES[index].experts[1]
            self.assertGreater(SECT_ROLLS[region].counts[index],
                               c.practitioners.current(region).at_least(high).high)
        local = KINGDOM_AFFILIATIONS["Cultivation and martial sects"]
        ranks = c.organisations.report("tide").ranks
        remaining = tuple(total - sum(ranks[rank:]) for rank, total in
                          zip(KINGDOM_THRESHOLDS, local, strict=True))
        self.assertEqual(remaining, (288000, 2625, 525, 65, 15, 3))

    def test_travel_pressure_and_lifetimes_across_all_thirty_realms(self):
        c = orchard_sail()
        distance = c.atlas.route("orchard-out").distance * 1000
        self.assertEqual(distance, 960_000)
        # Same distance, hypothetical uninterrupted movement. No grant of a sea route.
        times = []
        for rank in range(1, 31):
            stage = life_scale(rank)
            earlier = life_scale(rank - 1)
            if isinstance(earlier.lifespan, tuple):
                self.assertLess(max(stage.attainment), earlier.lifespan[0])
            if rank > 1:
                for younger, older in zip(earlier.attainment, stage.attainment, strict=True):
                    self.assertLess(younger, older)
            speed = kinetics(rank).sustained_kmh
            if rank <= 16:
                times.append(transit_minutes(distance, speed))
            else:
                self.assertIsNone(speed)
        self.assertEqual(times, sorted(set(times), reverse=True))
        self.assertEqual([times[i - 1] for i in (1, 4, 6, 8, 16)],
                         [4800, 720, 144, Fraction(144, 5), Fraction(36, 625)])
        self.assertEqual(life_scale(30).attainment.practitioner, 1_000_000_000_000)

    def test_golden_age_comparison_never_replaces_present_residents(self):
        c = returning_tide()
        before = c.dumps()
        roll = c.practitioners.current("reed-sky")
        rows = {row.rank: row for row in golden_comparison(roll)}
        for rank, factor in ((6, 30), (8, 50), (10, 100)):
            self.assertEqual(rows[rank].peak.low, rows[rank].present.low * factor)
        self.assertEqual(rows[19].present, Count(0))
        self.assertEqual(rows[19].peak, Count(1, 3))
        self.assertIsNone(rows[20].peak)
        self.assertEqual(c.dumps(), before)
