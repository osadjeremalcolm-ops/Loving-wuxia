"""Package XXXI. Crossings use actual places, clocks, bodies and paid reserves."""

from dataclasses import replace
from fractions import Fraction as F
import json
import unittest

from living_wuxia import Ability, Body, Chronicle, Person, Place, Reserve
from living_wuxia.cosmology import LOCAL_CLUSTER, WorldProfile
from living_wuxia.energy import Constitution
from living_wuxia.heavens import WORKINGS
from living_wuxia.interiors import Habitat


def skies(rank=30, *, tracked=False, full=True):
    c = Chronicle()
    for key, address in (
        ("home", LOCAL_CLUSTER), ("port", LOCAL_CLUSTER), ("isle", LOCAL_CLUSTER),
        ("reef", replace(LOCAL_CLUSTER, cluster="reef")),
        ("sun", replace(LOCAL_CLUSTER, star_sea="sun")),
        ("ash", replace(LOCAL_CLUSTER, universe="ash")),
        ("far", replace(LOCAL_CLUSTER, multiverse="far")),
    ):
        c.add_world(key, 2 if key == "port" else 1)
        c.atlas.add_place(key, Place(key, key))
        c.cosmos.chart(key, WorldProfile(key, "A new sky", "First breath", laws=("wind",)),
                       cluster=address, reason="Recorded by a returning envoy")
    for key in ("home", "isle"):
        c.interiors.habitat(key, Habitat(laws=("rain",)), reason="An unbroken monsoon")
    for who, place in (("lin", "home"), ("mei", "port"), ("yu", "reef"), ("xu", "sun")):
        c.people.add_person(who, Person(who), Body("Human"), place=place)
        c.progression.establish(who, rank if who == "lin" else 30, basis="An inherited world")
        if who == "lin" and tracked:
            c.energy.adopt(who, evidence="The ancestor measures the reservoir", full=full)
        else:
            c.reserves.set(who, "qi", Reserve(30 if who == "lin" else 2, 30, 5), reason="Dawn")
    return c


def send(c, op, destination, *, key=None, body="lin", law="rain", **options):
    args = dict(qi=1, duration=10, evidence="The two bells sounded together")
    return c.heavens.project(key or op, body, op, destination, law, **(args | options))


def missing(c, place, *laws):
    return c.interiors.assess(place, laws=laws).missing_laws


SEED = WorldProfile("Cinder", "One surviving coal", "Flame renews at dusk", laws=("fire",))


class HeavensTests(unittest.TestCase):
    def replay(self, c, version="lw-51"):
        text = c.dumps()
        self.assertEqual(json.loads(text)["format"], version)
        clone = Chronicle.loads(text)
        self.assertEqual(clone.dumps(), text)
        return clone

    def reject(self, c, fn, *args, **kwargs):
        before = c.dumps()
        reserve = c.reserves.history("lin", "qi")
        with self.assertRaises((ValueError, TypeError, KeyError)):
            fn(*args, **kwargs)
        self.assertEqual(c.dumps(), before)
        self.assertEqual(c.reserves.history("lin", "qi"), reserve)

    def test_assessed_thread_prepays_destination_seconds_and_replays_once(self):
        c = skies(21, tracked=True)
        before = c.dumps()
        price = c.heavens.price("lin", "thread", duration=10)
        self.assertEqual(price, 19 * 10**33)
        self.assertEqual(before, c.dumps())
        self.reject(c, send, c, "thread", "port", qi=price - 1)
        self.reject(c, send, c, "thread", "port", qi=None, duration=60)  # exceeds outlet
        self.reject(c, c.heavens.price, "lin", "weave", duration=10, anchors=("isle",))
        c.heavens.project("rain", "lin", "thread", "port", "rain", duration=10,
                          evidence="The ferry bell answered")
        c = self.replay(c, "lw-52")
        self.assertEqual(c.reserves.get("lin", "qi").amount, 10**36 - price)
        data = json.loads(c.dumps())
        data["events"][-1][7] = "1"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(data))
        self.assertTrue(c.heavens.active("rain"))
        c.advance(5)
        self.assertFalse(c.heavens.active("rain"))

    def test_assessed_weave_charges_its_vessel_and_keeps_original_owner(self):
        c = skies(22, tracked=True)
        c.people.attach("lin", "echo", Body("Human"), place="home", reason="A second body")
        c.people.attend("lin", ("echo",))
        c.energy.adopt("echo", evidence="Double control", constitution=Constitution(control=2))
        options = dict(anchors=("isle",), duration=10)
        price = c.heavens.price("echo", "weave", **options)
        self.assertEqual(price, 19 * 10**36 * F(5, 4) / 2)
        self.reject(c, send, c, "weave", "port", body="echo", qi=price * F(4, 5), **options)
        send(c, "weave", "port", body="echo", qi=price + 1, **options)
        self.assertTrue(c.heavens.active("weave"))
        c.people.separate("echo", Person("Dew"), share_memories=False, reason="Freedom")
        c.progression.establish("echo", 22, basis="A second anchor")
        c = self.replay(c, "lw-52")
        self.assertEqual(c.reserves.get("lin", "qi").amount, 10**39)
        self.assertEqual(c.reserves.get("echo", "qi").amount, 10**39 - price - 1)
        self.assertFalse(c.heavens.active("weave"))

    def test_assessed_creation_prices_the_working_and_preserves_raw_currents(self):
        c = skies(30, tracked=True)
        self.assertEqual(c.heavens.price("lin", "thread", duration=10), 19 * 10**33)
        seed, birth = (c.heavens.price("lin", op) for op in ("seed", "birth"))
        self.assertEqual((seed, birth), (5 * 10**58, 5 * 10**61))
        self.reject(c, c.heavens.create, "root", "lin", "child", SEED, cluster=LOCAL_CLUSTER,
                    qi=seed, evidence="An insufficient offering")
        c.heavens.create("egg", "lin", "ember", SEED, evidence="First spark")
        c.heavens.create("root", "lin", "child", SEED, cluster=LOCAL_CLUSTER,
                         evidence="Its own fire")
        c.heavens.current("gift", "lin", "yu", qi=F(2, 3), evidence="The last two drops")
        c = self.replay(c, "lw-52")
        self.assertEqual(c.cosmos.ancestors("ember"), ("home",))
        self.assertEqual(c.cosmos.ancestors("child"), ())
        self.assertEqual(c.reserves.get("lin", "qi").amount, 10**63 - seed - birth - F(2, 3))
        self.assertEqual(c.reserves.get("yu", "qi").amount, F(8, 3))

    def test_assessed_creation_requires_funds_and_legacy_offerings_remain_explicit(self):
        for c in (skies(30, tracked=True, full=False), skies()):
            self.reject(c, c.heavens.create, "root", "lin", "child", SEED,
                        cluster=LOCAL_CLUSTER, evidence="Ashes")
            with self.assertRaises(KeyError):
                c.reading("child")
            self.reject(c, send, c, "thread", "port", qi=None)

    def test_each_working_opens_at_its_own_crossing_and_replays_at_cost(self):
        cases = {
            "thread": ("port", {}),
            "weave": ("port", {"anchors": ("isle",)}),
            "axis": ("sun", {"anchors": ("isle",)}),
            "exception": ("sun", {"law": "wind"}),
            "translate": ("ash", {"result": "dew"}),
            "cycle": ("ash", {}),
            "relay": ("far", {}),
        }

        def operate(c, op):
            if op == "current":
                return c.heavens.current(op, "lin", "yu", qi=1, evidence="One crest")
            if op in ("seed", "birth"):
                address = LOCAL_CLUSTER if op == "birth" else None
                return c.heavens.create(op, "lin", "new", SEED, qi=1, evidence="First spark",
                                        cluster=address)
            destination, options = cases[op]
            return send(c, op, destination, **options)

        self.assertEqual([n for n, _ in WORKINGS.values()], list(range(21, 31)))
        for op, (rank, _) in WORKINGS.items():
            with self.subTest(op=op):
                low = skies(rank - 1)
                self.reject(low, operate, low, op)
                c = skies(rank)
                row = operate(c, op)
                self.reject(c, operate, c, op)
                c = self.replay(c)
                self.assertEqual(c.reserves.get("lin", "qi").amount, 29)
                if op in cases:
                    self.assertTrue(c.heavens.active(op))
                    self.assertEqual(c.heavens.get(op), row)
                    self.assertEqual(missing(c, row.destination, row.result),
                                     (row.result,) if op == "exception" else ())
                elif op == "current":
                    self.assertEqual(c.reserves.get("yu", "qi").amount, 3)
                else:
                    self.assertEqual(c.cosmos.get("new"), row)

    def test_scope_missing_law_source_and_rejected_charges_are_atomic(self):
        c = skies()
        for op, target, options in (
            ("thread", "reef", {}),
            ("weave", "reef", {"anchors": ("isle",)}),
            ("axis", "ash", {"anchors": ("isle",)}),
            ("exception", "ash", {"law": "wind"}),
            ("translate", "far", {"result": "dew"}),
            ("cycle", "far", {}),
            ("weave", "port", {}),
            ("axis", "port", {"anchors": ("home",)}),
            ("axis", "port", {"anchors": ("isle", "isle")}),
            ("axis", "port", {"anchors": "isle"}),
            ("axis", "port", {"anchors": ("reef",)}),
            ("thread", "port", {"anchors": ("isle",)}),
            ("thread", "home", {}),
            ("thread", "unknown", {}),
            ("thread", "port", {"duration": 0}),
            ("thread", "port", {"law": "snow"}),
            ("thread", "port", {"qi": 6}),
            ("thread", "port", {"qi": True}),
            ("thread", "port", {"qi": 0}),
            ("thread", "port", {"result": "snow"}),
            ("thread", "port", {"evidence": ""}),
            ("exception", "port", {}),
            ("translate", "ash", {}),
            ("translate", "ash", {"result": "rain"}),
            ("current", "port", {}),
            ("invent", "port", {}),
        ):
            with self.subTest(op=op, target=target, options=options):
                self.reject(c, send, c, op, target, **options)
        send(c, "thread", "port")
        self.assertEqual(c.reserves.get("lin", "qi").amount, 29)

    def test_destination_expiry_controls_an_actual_art_across_a_rate_change(self):
        c = skies()
        c.arts.define("rain-palm", Ability(
            "Rain Palm", "Storm school", "strike", "Raider", "Break a grip", "One qi",
            "Momentary", "Shelter", "Practice", laws=("rain",)), costs={"qi": 1})
        c.arts.learn("mei", "rain-palm", evidence="Spring lessons")
        self.reject(c, c.methods.ready, "mei", "strike", art="rain-palm")
        c.advance(3)
        bond = send(c, "thread", "port", duration=4)
        self.assertEqual(bond.until, 10)
        self.assertTrue(c.arts.assess("rain-palm", "mei").possible)
        self.assertEqual(c.methods.ready("mei", "strike", art="rain-palm").technique, 0)
        send(c, "axis", "port", anchors=("isle",), duration=4)
        self.assertEqual(c.methods.ready("mei", "strike", art="rain-palm").technique, 1)
        c.methods.commit("deflect", "mei", "strike", art="rain-palm", target="Raider",
                         result="The rope slips free")
        self.assertEqual(c.reserves.get("mei", "qi").amount, 1)
        c.advance(1)
        c.change_rate("port", F(1, 2), reason="The second bell slows")
        c.advance(3)
        self.assertTrue(c.heavens.active("axis"))
        c = self.replay(c)
        c.advance(1)
        self.assertEqual(c.reading("port"), 10)
        self.assertFalse(c.heavens.active("thread"))
        self.assertFalse(c.arts.assess("rain-palm", "mei").possible)
        self.reject(c, c.methods.ready, "mei", "strike", art="rain-palm")

    def test_weave_survives_one_failed_source_while_axis_requires_all(self):
        c = skies()
        send(c, "weave", "port", anchors=("isle",))
        send(c, "axis", "port", anchors=("isle",))
        c.interiors.habitat("home", Habitat(), reason="The rain stops")
        self.assertTrue(c.heavens.active("weave"))
        self.assertFalse(c.heavens.active("axis"))
        self.assertEqual(missing(c, "port", "rain"), ())
        profile = c.cosmos.get("isle").profile
        c.cosmos.revise("isle", profile, cluster=replace(LOCAL_CLUSTER, universe="away"),
                        reason="A drifting island")
        self.assertEqual(missing(self.replay(c), "port", "rain"), ("rain",))

    def test_exception_suppresses_a_source_and_cannot_bootstrap_another_grant(self):
        c = skies()
        send(c, "thread", "port")
        self.reject(c, send, c, "thread", "isle", body="mei", key="reflection")
        send(c, "exception", "home", body="mei")
        self.assertEqual(missing(c, "home", "rain"), ("rain",))
        self.assertEqual(missing(c, "port", "rain"), ("rain",))
        c.heavens.end("exception", reason="The injunction lifted")
        self.reject(c, c.heavens.end, "exception", reason="Twice")
        self.assertEqual(missing(self.replay(c), "port", "rain"), ())
        c.heavens.end("thread", reason="The rope was cut")
        self.assertFalse(c.heavens.active(" thread "))
        self.assertEqual(missing(c, "port", "rain"), ("rain",))

    def test_an_independent_cycle_survives_loss_of_control_seals_and_regression(self):
        c = skies()
        send(c, "cycle", "ash")
        send(c, "relay", "far")
        c.progression.influence("seal", "lin", "seal", ("anchor",), source="Exile")
        self.assertFalse(c.heavens.active("relay"))
        self.assertTrue(c.heavens.active("cycle"))
        self.reject(c, send, c, "thread", "port")
        c.progression.end("seal", reason="Pardon")
        self.assertTrue(c.heavens.active("relay"))
        c.people.set_state("lin", "dormant", reason="A year of sleep")
        self.assertFalse(c.heavens.active("relay"))
        self.assertTrue(c.heavens.active("cycle"))
        c.people.set_state("lin", "active", reason="Recalled")
        c.progression.change("lin", "regression", surviving=20, functions=(),
                             basis="The anchor broke", reason="The end of an age")
        c = self.replay(c)
        self.assertEqual(missing(c, "far", "rain"), ("rain",))
        self.assertEqual(missing(c, "ash", "rain"), ())
        c.advance(10)
        self.assertEqual(missing(c, "ash", "rain"), ("rain",))

    def test_trauma_to_an_anchor_disables_current_and_future_work(self):
        c = skies()
        send(c, "thread", "port")
        c.integrity.harm("lin", "break", losses={"anchor": 80}, site="anchor",
                         evidence="The original tether has torn")
        self.assertFalse(c.heavens.active("thread"))
        self.reject(c, send, c, "relay", "far")
        self.assertEqual(missing(self.replay(c), "port", "rain"), ("rain",))

    def test_stellar_current_preserves_total_qi_and_rejects_overflow(self):
        c = skies()
        for who, amount in (("lin", 1), ("xu", 1), ("yu", 6), ("yu", -1)):
            self.reject(c, c.heavens.current, "transfer", "lin", who, qi=amount,
                        evidence="A measured tide")
        c.reserves.set("yu", "qi", Reserve(2, 3, 1), reason="Smaller vessel")
        self.reject(c, c.heavens.current, "transfer", "lin", "yu", qi=2,
                    evidence="The surplus would spill")
        c.heavens.current("transfer", "lin", "yu", qi=F(2, 3), evidence="One measured wave")
        self.reject(c, send, c, "thread", "port", key="transfer")
        c = self.replay(c)
        amounts = [c.reserves.get(who, "qi").amount for who in ("lin", "yu")]
        self.assertEqual(amounts, [F(88, 3), F(8, 3)])
        self.assertEqual(sum(amounts), 32)

    def test_a_dependent_seed_and_an_independent_birth_have_distinct_clocks(self):
        c = skies()
        c.change_rate("home", 3, reason="Accelerated seasons")
        birth = c.heavens.create
        for options in ({"rate": 0}, {"cluster": "far"}, {"rate": True}, {"qi": 7},
                        {"profile": "sky"}, {"world": "port"}, {"evidence": ""}):
            args = dict(world="egg", profile=SEED, qi=2, evidence="Ember")
            self.reject(c, birth, "seed", "lin", **(args | options))
            with self.assertRaises(KeyError):
                c.reading("egg")
        birth("seed", "lin", "egg", SEED, qi=2, rate=2, evidence="A cup of embers")
        birth("first", "lin", "child", SEED, qi=3, rate=2, evidence="Its own fire",
              cluster=LOCAL_CLUSTER)
        c.advance(4)
        c = self.replay(c)
        self.assertEqual((c.reading("egg"), c.reading("child")), (24, 8))
        self.assertEqual(c.cosmos.ancestors("egg"), ("home",))
        self.assertEqual(c.cosmos.ancestors("child"), ())
        self.assertNotIn("egg", c.cosmos.members(LOCAL_CLUSTER))
        self.assertIn("child", c.cosmos.members(LOCAL_CLUSTER))
        self.assertEqual(c.cosmos.crossings("home", "child", mode="body"), ())
        self.assertEqual(c.reserves.get("lin", "qi").amount, 25)

    def test_replay_rejects_earlier_format_bad_quantities_and_changed_scope(self):
        c = skies(21)
        send(c, "thread", "port")
        original = c.dumps()
        with self.assertRaises(ValueError):
            Chronicle.loads(original.replace('"lw-51"', '"lw-50"'))
        for idx, value in ((4, "relay"), (5, "far"), (7, True), (7, "6"), (8, "-1"), (10, {})):
            data = json.loads(original)
            data["events"][-1][idx] = value
            with self.assertRaises(ValueError):
                Chronicle.loads(json.dumps(data))
        self.assertEqual(c.dumps(), original)
