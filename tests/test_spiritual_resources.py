"""Finite spiritual goods across custody, circulation, production and estate clocks."""

from dataclasses import replace
from fractions import Fraction as F
import json
import unittest

from living_wuxia import (Body, Chronicle, Crop, Installation, Listing, Person, Place,
                          SpiritStone, Ware)
from living_wuxia.cosmology import LOCAL_CLUSTER, WorldProfile
from living_wuxia.spiritual_resources import standard


def port(rank=11, customer=11):
    c = Chronicle()
    c.add_world("sky")
    c.cosmos.chart("sky", WorldProfile("Sky", "Mist", "Rain"),
                   cluster=LOCAL_CLUSTER, reason="Survey")
    c.atlas.add_place("pier", Place("sky", "Salt Ferry"))
    for b, level in (("yu", rank), ("mei", customer)):
        c.people.add_person(b, Person(b.title()), Body("Human"), place="pier")
        c.progression.establish(b, level, basis="Travel record")
        c.energy.adopt(b, evidence="Measured on arrival", full=b == "yu")
    c.economy.open("quay", "pier", reason="Trade reference")
    return c


def stone(c, key="pearl", unit="drop", charge=0):
    s = SpiritStone("Quarry", "Water", "White", "Sound", unit, 10, charge)
    c.markets.register(key, Ware(key, "Intact", "pier", "yu", "yu", s), "Opened case")


def school(c, rank=11, grade=4, quality=5):
    c.estates.establish("hall", "yu", "pier", buildings=tuple(
        Installation(kind, 1, quality, grade=grade) for kind in ("workshop", "chamber", "furnace")))
    return c.spiritual_resources.survey("hall", rank, evidence="Measured spring", affinity="water")


class ResourceTests(unittest.TestCase):
    def replay(self, c):
        self.assertEqual(json.loads(c.dumps())["format"], "lw-52")
        r = Chronicle.loads(c.dumps(compact=True))
        self.assertEqual(c.dumps(), r.dumps())
        return r

    def reject(self, c, method, *args, **kwargs):
        before = c.dumps()
        with self.assertRaises((KeyError, ValueError, TypeError)):
            method(*args, **kwargs)
        self.assertEqual(c.dumps(), before)

    def test_all_thirty_comparisons_include_observable_empty_to_full_stones(self):
        self.assertEqual(standard(1).grade, 1)
        self.assertEqual(standard(30).grade, 11)
        self.assertEqual(standard(11).unit, 10_000_000_000)
        for rank in range(1, 31):
            with self.subTest(rank=rank):
                c = port(max(2, rank))
                stone(c)
                s = c.spiritual_resources
                row = s.assay("pearl", rank, evidence="Tested", purity=80)
                before = c.energy.profile("yu").amount
                spent = s.charge("pearl", "yu", 1, evidence="A single drop")
                self.assertEqual(spent, row.standard.unit)
                self.assertEqual(c.energy.profile("yu").amount, before - spent)
                self.assertEqual(s.remaining("pearl"), F(spent * 4, 5))
                self.assertEqual(self.replay(c).spiritual_resources.remaining("pearl"),
                                 F(spent * 4, 5))

    def test_historical_stones_cannot_be_relabelled_for_free_qi(self):
        c = port()
        s = c.spiritual_resources
        stone(c, unit="base qi", charge=7)
        self.reject(c, s.assay, "pearl", 30, evidence="No")
        s.assay("pearl", 2, evidence="Existing 1 to 1 measure")
        self.assertEqual(s.remaining("pearl"), 7)
        self.reject(c, s.assay, "pearl", 3, evidence="Second opinion")
        c.markets.drain("pearl", "yu", 5, "Lamp")
        self.assertEqual(self.replay(c).spiritual_resources.remaining("pearl"), 2)
        stone(c, "old", unit="nights", charge=4)
        self.reject(c, s.assay, "old", 1, evidence="Not an energy unit")
        self.reject(c, s.charge, "pearl", "yu", 9, evidence="Overflow")

    def test_real_sale_and_refinement_follow_the_original_ware(self):
        c = port()
        s = c.spiritual_resources
        stone(c)
        s.assay("pearl", 3, evidence="Tested", purity=90)
        s.charge("pearl", "yu", 10, evidence="Ten drops")
        self.assertEqual(s.quote("quay", "pearl", character="Fire"), 0)
        self.assertEqual(s.quote("quay", "pearl", character="Water", sound=False), 0)
        price = s.quote("quay", "pearl", character="Water")
        self.assertEqual(price, 273)
        c.markets.fund("mei", 1000, "Travel allowance")
        self.reject(c, s.buy, "quay", "pearl", "mei", character="Water", limit=200,
                    evidence="Over budget")
        self.assertEqual(s.buy("quay", "pearl", "mei", character="Water", limit=300,
                               evidence="Agreed price"), price)
        self.assertEqual(c.markets.balance("mei"), 727)
        self.assertEqual(c.markets.balance("yu"), 273)
        self.assertEqual(c.economy.history("quay", "stone")[-1].total, 273)
        self.reject(c, s.intake, "pearl", "yu", 1, "other", evidence="No longer mine")
        lot = s.intake("pearl", "mei", 6, "six", evidence="Meditate")
        self.assertEqual(lot.remaining, 54)
        self.assertEqual(c.energy.profile("mei").amount, 0)
        self.reject(c, s.intake, "pearl", "mei", 1, "six", evidence="Duplicate lot")
        self.reject(c, s.intake, "pearl", "mei", 5, "excess", evidence="Not enough")
        c.renewal_flow.connect("mei", lot="six", evidence="Absorb after arrival")
        c.advance(1)
        self.assertEqual(c.reserves.remaining("mei", "six"), 0)
        self.assertEqual(c.energy.profile("mei").amount, 54)
        self.assertEqual(self.replay(c).spiritual_resources.remaining("pearl"), 36)

    def test_refuse_unauthorised_broker_and_inadequate_personal_release(self):
        c = port()
        s = c.spiritual_resources
        stone(c)
        s.assay("pearl", 11, evidence="Deep")
        self.reject(c, s.charge, "pearl", "yu", 6, evidence="Too fast")
        s.charge("pearl", "yu", 1, evidence="Measured")
        c.markets.consign("pearl", Listing("mei", 1000, 5, "Auction"))
        self.reject(c, s.intake, "pearl", "mei", 1, "six", evidence="Escrow")
        self.reject(c, s.charge, "pearl", "mei", 1, evidence="Escrow")
        self.assertEqual(self.replay(c).spiritual_resources.remaining("pearl"), 10 ** 10)

    def test_real_vein_delivery_competition_and_workshop_quality(self):
        c = port()
        spring = school(c, quality=4)
        s = c.spiritual_resources
        stone(c)
        s.assay("pearl", 11, evidence="Deep")
        kw = dict(evidence="One stone", estate="hall")
        self.reject(c, s.charge, "pearl", "yu", 1, **kw)
        c.husbandry.allocate("hall", {"workshop": 200_000_000}, reason="Lapidary")
        c.advance(100)
        branch = c.husbandry.branch("hall", "workshop")
        self.assertEqual(c.husbandry.available("hall", "workshop"), 20_000_000_000)
        self.assertEqual(s.provision("hall", "workshop", 11, kind="signature"), 1)
        self.assertEqual(s.provision("hall", "workshop", 11, kind="intense", seconds=100), 100)
        self.assertEqual(s.charge("pearl", "yu", 1, **kw), 12_500_000_000)
        self.reject(c, c.reserves.from_vein, "mei", "another", spring.vein, branch, 8_000_000_000)
        self.reject(c, s.charge, "pearl", "yu", 1, **kw)
        c.reserves.from_vein("mei", "another", spring.vein, branch, 7_500_000_000)
        self.assertEqual(self.replay(c).husbandry.available("hall", "workshop"), 0)

    def test_chamber_throughput_needs_real_occupancy_and_cannot_double_absorb(self):
        c = port()
        school(c)
        c.husbandry.allocate("hall", {"chamber": 240_000_000}, reason="Practice")
        c.renewal_flow.connect("mei", evidence="Natural cycle")
        c.advance(45)
        self.reject(c, c.husbandry.chamber, "hall", "mei", reason="Already circulating")
        c.renewal_flow.disconnect("mei", reason="Change method")
        self.reject(c, c.husbandry.chamber, "hall", "mei", reason="Prior interval busy")
        c.advance(45)
        self.assertEqual(c.husbandry.chamber("hall", "mei", reason="One seat"), 10_800_000_000)
        self.reject(c, c.husbandry.chamber, "hall", "mei", reason="Same seat and time")
        self.assertEqual(self.replay(c).husbandry.available("hall", "chamber"), 10_800_000_000)

    def test_infused_firing_reserves_actual_input_energy_and_cannot_bypass_grade(self):
        c = port(customer=3)
        school(c)
        s = c.spiritual_resources
        c.harvest.reap("reed", Crop("Iron reed", "stems", "pier", "yu", 1, 5,
                                    "grower", "worker", "yu", "No claim", "Own crop"))
        recipe = s.pill(11, "Pearl", "Return qi", minutes=600)
        self.reject(c, replace, recipe, fuel=1)
        self.reject(c, replace, recipe, grade=1)
        c.husbandry.allocate("hall", {"furnace": 200_000_000}, reason="Manufacture")
        job = c.fabrication.begin("brew", "hall", "yu", recipe, inputs={"reed": 3},
                                  skill=5, evidence="Three portions", material=5)
        c.advance(job.duration)
        available = c.husbandry.available("hall", "furnace")
        if available < 60_000_000_000:
            self.reject(c, c.fabrication.finish, "brew")
            c.advance(300)
            available = c.husbandry.available("hall", "furnace")
        result = c.fabrication.finish("brew")
        self.assertEqual(available - c.husbandry.available("hall", "furnace"), 60_000_000_000)
        self.assertLess(result.potency * result.yield_count, 60_000_000_000)
        c.reserves.spend("yu", {"qi": 20_000_000_000}, reason="Technique")
        before = c.energy.profile("yu").amount
        c.fabrication.dose("brew", "yu")
        self.assertEqual(c.energy.profile("yu").amount - before, result.potency)
        c.markets.fund("mei", 10**15, "Commission")
        paid = c.fabrication.sell("brew", "mei", "quay", reason="Clinic")
        self.assertGreater(paid, 10**10)
        self.reject(c, c.fabrication.dose, "brew", "mei")
        self.assertEqual(self.replay(c).creation.batch("brew").remaining, 2)
        data = json.loads(c.dumps())
        next(e for e in data["events"] if e[:2] == ["spiritual_resource", "brew"])[:2] = [
            "fabrication", "begin"]
        self.assertRaises(ValueError, Chronicle.loads, json.dumps(data))

    def test_artefact_refill_restores_finite_charges_without_repair_or_free_activation(self):
        from living_wuxia import Function, Recipe
        c = port()
        s = c.spiritual_resources
        stone(c)
        s.assay("pearl", 11, evidence="Deep")
        s.charge("pearl", "yu", 3, evidence="Portable supply")
        c.estates.establish("works", "yu", "pier", buildings=(Installation("forge", 1, 5, 4),))
        c.harvest.reap("iron", Crop("Meteoric iron", "lump", "pier", "yu", 1, 1,
                                   "miner", "smith", "yu", "No claim", "Own crop"))
        recipe = Recipe("weapon", "Sky mast", "Strike", grade=4, rank=11, release=50)
        firing = c.fabrication.begin("mast", "works", "yu", recipe, inputs={"iron": 1},
                                     skill=5, evidence="Temple", material=5)
        c.advance(firing.duration)
        c.fabrication.finish("mast")
        c.armaments.commit("yu", "strike", weapon="mast", target="Ropes", contact=True,
                           result="The spar gives")
        old = c.armaments.profile("mast").condition
        self.assertLess(old, 100)
        self.reject(c, s.tune, "mast", 3, evidence="Too low")
        load = s.tune("mast", 11, kind="signature", evidence="Thunder at contact")
        self.reject(c, s.tune, "mast", 11, evidence="Cheaper terms")
        self.assertEqual(c.armaments.charges("mast"), load.capacity - 1)
        self.reject(c, s.refill, "pearl", "yu", "mast", 2, evidence="Excess")
        plan = s.refill_cost("pearl", "mast", 1)
        self.assertEqual((plan.units, plan.committed, plan.lost), (2, 15 * 10**9, 5 * 10**9))
        self.assertEqual(plan, s.refill("pearl", "yu", "mast", 1, evidence="Temple step"))
        self.assertEqual(c.armaments.charges("mast"), load.capacity)
        self.assertEqual(c.armaments.profile("mast").condition, old)
        self.assertEqual(s.remaining("pearl"), 10**10)
        # The same mast can carry another established, finite function.
        power = Function("Mast", "Turn", "Lift", "Ship", "One route", "Ten minutes",
                         "Furl", "Wind", "Ditch")
        c.creation.bind("lift", power, ("mast",), place="pier", charges=1)
        s.tune("lift", 11, kind="movement", seconds=600, evidence="Direct flight")
        c.creation.activate("lift", "yu", ("mast",), target="Ferry", result="A peaceful crossing")
        self.assertEqual(c.creation.link("lift").charges, 0)
        s.refill("pearl", "yu", "lift", 1, evidence="Landing")
        self.assertEqual(s.remaining("pearl"), 0)
        self.assertEqual(self.replay(c).creation.link("lift").charges, 1)
        c.creation.activate("lift", "yu", ("mast",), target="Ferry", result="Home again")
        self.reject(c, s.refill, "pearl", "yu", "lift", 1, evidence="Empty stone")
        self.assertEqual(c.creation.link("lift").charges, 0)

    def test_existing_vein_retains_its_stock_and_a_low_grade_chamber_remains_a_limit(self):
        from living_wuxia import Vein
        c = port()
        c.estates.establish("hall", "yu", "pier", buildings=(Installation("chamber", 1, 5),))
        c.atlas.add_vein("old", "pier", Vein(7, 500_000_000, 240_000_000, 480_000_000))
        c.husbandry.link("hall", grade=5, vein="old", reason="Earlier survey")
        c.husbandry.allocate("hall", {"chamber": 200_000_000}, reason="School")
        c.advance(5)
        before = c.husbandry.available("hall", "chamber"), c.atlas.vein("old")
        s = c.spiritual_resources
        self.reject(c, s.certify, "hall", 12, evidence="Insufficient")
        s.certify("hall", 11, evidence="Tested")
        self.assertEqual((c.husbandry.available("hall", "chamber"), c.atlas.vein("old")), before)
        self.reject(c, s.certify, "hall", 11, evidence="Second test")
        c.advance(45)
        gained = c.husbandry.chamber("hall", "mei", reason="One seat")
        self.assertEqual(gained, standard(3).renewal_per_minute * 45)
        self.assertEqual(self.replay(c).energy.profile("mei").amount, gained)
