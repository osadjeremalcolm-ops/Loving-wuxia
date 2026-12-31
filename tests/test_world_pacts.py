"""Scale VIII.16. A charter is a limited use of a particular road."""

from dataclasses import replace
import json
import unittest

from living_wuxia import Chronicle, Gate, Institution, LOCAL_CLUSTER, Passage
from living_wuxia.six_harvests import garden, six_harvests


def meeting(c=None):
    if c is None:
        c = garden()
    c.institutions.found("hall", Institution(
        "Moonwort Hall", "Guild", "willowwake", "Care for travellers", "Fees", "Staff", "Tea"),
        founder="min", powers=("passage", "reform", "appoint"), reason="The first harvest")
    c.link("leaf", Passage("sky", "garden", period=60, opening_duration=10, transit_duration=5))
    c.gates.open("leaf", Gate("willowwake", "beds", ("body", "cargo", "voice"), 2, "basket"),
                 reason="An inspection route with two places")
    c.social.propose("terms", "min", ("min", "lan"), "Hall visits and two baskets by leaf")
    c.social.answer("terms", "min", "accept")
    c.social.answer("terms", "lan", "accept")
    return c


class WorldPactTests(unittest.TestCase):
    def setUp(self):
        self.c = meeting()

    def seal(self, key="visit", **changes):
        terms = dict(by="min", delegate="lan", modes=("body", "cargo"),
                     agreement="terms", basis="The growers elect Lan.")
        return self.c.pacts.ratify(key, "hall", "garden", "leaf", **{**terms, **changes})

    def travel(self, body="min", by="min"):
        return self.c.pacts.cross("visit", body, by=by, anchor="Silver willow",
                                  exit_plan="Wait for the ferry", reason="Inspection")

    def reject(self, action, *args, **kw):
        before = self.c.dumps()
        with self.assertRaises(ValueError):
            action(*args, **kw)
        self.assertEqual(before, self.c.dumps())

    def replay(self):
        raw = self.c.dumps()
        c = Chronicle.loads(raw)
        self.assertEqual(raw, c.dumps())
        return c

    def test_one_way_use_shares_capacity_and_does_not_confer_custody_or_membership(self):
        c = self.c
        roll = c.population.report("gardens")
        original = c.interiors.get("garden")
        pact = self.seal()
        before = c.dumps()
        self.assertIsNone(c.pacts.preview("visit", "voice"))
        self.assertIsNone(c.pacts.preview("visit", "cargo", 2, unit="box"))
        self.assertEqual(c.pacts.preview("visit", "cargo", 2, unit="basket").entry, c.now)
        self.assertEqual(c.dumps(), before)
        c.gates.transfer("leaf", 1, cargo="Tea", unit="basket", reason="Another user's freight")
        self.assertEqual(c.pacts.preview("visit", "cargo", 2, unit="basket").entry, 60)
        self.assertEqual(self.travel().arrival, 10)
        self.assertEqual(c.atlas.position("min"), "beds")
        self.assertEqual(len(c.gates.history("leaf")), 2)
        self.assertEqual(c.pacts.preview("visit", "body").entry, 60)
        c.advance(50)
        self.reject(self.travel)  # No reverse passage.
        d = self.replay()
        self.assertEqual(d.interiors.get("garden"), original)
        self.assertEqual(d.pacts.get("visit"), pact)
        self.assertEqual(d.population.report("gardens"), roll)
        self.assertEqual(d.institutions.members("hall"), {"min"})

    def test_authority_and_permitted_modes_are_rechecked_on_replay(self):
        self.seal()
        self.travel()
        data = json.loads(self.c.dumps())
        self.assertEqual(data["events"][-1][:2], ["pact", "cross"])
        data["events"][-1][4] = "lan"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
        data["events"][-1][4] = "min"
        next(e for e in data["events"] if e[:2] == ["pact", "ratify"])[9] = ["cargo"]
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))

    def test_confirmed_shipment_uses_actual_harvest_and_shared_gate_once(self):
        c = self.c = meeting(six_harvests())
        source = f"moonwort @ {c.reading('garden')}"
        c.social.propose("order", "lan", ("min", "lan"), "Send twelve fresh baskets by bough")
        for who in ("min", "lan"):
            c.social.answer("order", who, "accept")
        c.pacts.ratify("sale", "hall", "garden", "bough", by="min", delegate="lan",
                       agreement="order", modes=("cargo",), basis="The growers agree.")
        args = dict(by="min", recipient="min", reason="Lan releases the cuttings.")
        self.reject(c.pacts.ship, "sale", source, "order", 13, **args)
        self.reject(c.pacts.ship, "sale", source, "order", 12, **dict(args, by="lan"))
        self.assertEqual(c.harvest.available(source), 20)
        c.pacts.ship("sale", source, "delivery", 12, loss=1, **args)
        self.assertEqual(c.harvest.available(source), 8)
        self.assertEqual(c.harvest.receive("delivery").quantity, 11)
        self.assertEqual(len(self.replay().gates.history("bough")), 4)
        data = json.loads(c.dumps())
        next(e for e in data["events"] if e[:2] == ["pact", "ratify"])[9] = ["power"]
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))

    def test_rejected_signatories_gate_uses_and_revocation(self):
        c = self.c
        self.reject(self.seal, by="lan")
        self.reject(self.seal, delegate="min")
        self.reject(self.seal, delegate="xu")
        self.reject(self.seal, modes=("power",))
        self.reject(self.seal, modes=())
        self.reject(self.seal, modes=("cargo",), function="walk")
        c.social.answer("terms", "lan", "undecided")
        self.reject(self.seal)
        c.social.answer("terms", "lan", "accept")
        self.seal()
        self.reject(self.seal)
        self.reject(c.pacts.revoke, "visit", by="xu", reason="Owns the garden")
        self.reject(self.travel, "xu")
        self.reject(self.travel, by="lan")
        c.social.answer("terms", "lan", "withdraw")
        self.reject(self.travel)
        self.assertIsNone(c.pacts.preview("visit", "body"))
        self.assertIsNotNone(c.gates.preview("leaf", "body"))
        c.social.answer("terms", "lan", "accept")
        self.assertTrue(c.pacts.active("visit"))
        c.pacts.revoke("visit", by="lan", reason="The gate needs repairs.")
        self.reject(c.pacts.revoke, "visit", by="min", reason="Twice")
        self.assertFalse(self.replay().pacts.active("visit"))

    def test_access_and_temporary_function_are_checked_at_departure(self):
        c = self.c
        self.seal(function="calm step")
        self.reject(self.travel, "min")
        c.institutions.grant("hall", "xu", "visitor", by="min", reason="Study")
        self.reject(self.travel, "xu")
        c.progression.influence("gift", "xu", "aid", ("calm step",), duration=4, source="Lan")
        self.reject(self.travel, "xu")
        c.progression.influence("long", "xu", "aid", ("calm step",), duration=5, source="Ya")
        c.gates.close("leaf", reason="Repair")
        self.reject(self.travel, "xu")
        c.gates.reopen("leaf", reason="Ready")
        self.travel("xu")
        self.assertEqual(self.replay().now, 5)

    def test_a_local_agreement_may_survive_release_while_custodial_authority_lapses(self):
        c = self.c
        self.seal()
        c.social.propose("personal", "xu", ("min", "xu"), "Keeper's crossing")
        for name in ("min", "xu"):
            c.social.answer("personal", name, "accept")
        self.seal("keeper", delegate="xu", agreement="personal", basis="Personal key")
        c.interiors.release("garden", support="Local spring", reason="Independence")
        c.cosmos.revise("garden", replace(c.cosmos.get("garden").profile, support="Local spring"),
                        cluster=LOCAL_CLUSTER, reason="Self-sustaining")
        self.assertFalse(c.pacts.active("keeper"))
        self.assertTrue(c.pacts.active("visit"))
        self.travel()
        self.assertIn("garden", self.replay().cosmos.members(LOCAL_CLUSTER))

    def test_dissolved_institution_loses_access_and_bad_journals_fail(self):
        c = self.c
        self.seal()
        c.institutions.revise("hall", c.institutions.get("hall"), by="min", action="dissolve",
                              effects=("The school closes.",), reason="Retirement")
        self.reject(self.travel)
        self.assertIsNone(self.replay().pacts.preview("visit", "cargo", unit="basket"))
        data = json.loads(c.dumps())
        self.assertEqual(data["format"], "lw-25")
        data["format"] = "lw-24"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
        data["format"] = "lw-25"
        next(e for e in data["events"] if e[0] == "pact")[9] = ["power"]
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
