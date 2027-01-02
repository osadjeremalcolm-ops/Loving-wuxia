"""Within-realm changes must survive replay and reach the actual action owners."""
import json
from fractions import Fraction as F
from unittest import TestCase

from living_wuxia import Ability, Body, Chronicle, Demonstration, Person, Reserve, energy_scale, realm_examples
from living_wuxia.path_guide import TRADITIONS, milestones
from tests.test_renewal_flow import bank
from tests.test_spiritual_resources import port
from tests.test_development import finish, prepare
from tests.test_method_support import page, register, equip


def attain(c, stage="early", **opts):
    return c.cultivation.begin("yu", path="Body cultivation", evidence="Trained along the span",
                               stage=stage, **opts)


class PathTests(TestCase):
    def replay(self, c):
        raw = c.dumps()
        copy = Chronicle.loads(c.dumps(compact=True))
        self.assertEqual(copy.dumps(), raw)
        self.assertEqual(copy.cultivation.get("yu"), c.cultivation.get("yu"))
        self.assertEqual(copy.energy.profile("yu"), c.energy.profile("yu"))
        return copy

    def reject(self, c, fn, *args, **kw):
        raw = c.dumps()
        with self.assertRaises((KeyError, TypeError, ValueError)):
            fn(*args, **kw)
        self.assertEqual(raw, c.dumps())

    def test_stages_across_all_realms_remain_minor(self):
        self.assertEqual(len(TRADITIONS), 48)
        for rank in range(1,31):
            c = bank(rank, full=True)
            a, s = c.cultivation, energy_scale(rank)
            attain(c, "newly advanced")
            self.assertEqual(a.get("yu").question, milestones(rank).early)
            a.demonstrate("yu", "winter", evidence="Long personal practice and a new result",
                          refinement=40, achievement=40, integration=20)
            for i, (mark, cap, flow, density, bonus) in enumerate((
                ("newly advanced",55,80,90,0), ("early",75,90,95,0), ("middle",100,100,100,1),
                ("late",140,115,110,1), ("peak",200,130,125,2))):
                if i:
                    self.assertEqual(a.review("yu", evidence=a.get("yu").question).after, mark)
                self.assertEqual(c.progression.get("yu").rank, rank)
                e, p = c.energy.profile("yu"), c.methods.profile("yu")
                self.assertEqual(e.capacity, F(s.capacity * cap,100))
                self.assertEqual(e.amount, F(s.capacity * 55,100))
                self.assertEqual(e.outlet, F(s.outlet * flow,100))
                self.assertEqual(e.circulation, e.outlet)
                if rank > 1:
                    self.assertEqual(e.density, F(density,100))
                self.assertEqual(p.force, 3*rank+bonus)
                self.assertLessEqual(p.speed, F(10**9*5,18))
            self.assertEqual(a.get("yu").ready, rank != 30)
            self.reject(c, a.review, "yu", evidence="More")
            self.replay(c)

    def test_bottleneck_changes_nothing_until_the_proof(self):
        c = bank(full=True)
        a = c.cultivation
        attain(c, "middle", refinement=40, achievement=15, integration=5)
        self.assertEqual(a.get("yu").progress,60)
        a.obstruction("yu", cause="integration", remedy="Oppose the tide", evidence="Wall buckled")
        self.reject(c, a.review, "yu", evidence="Still alone")
        a.obstruction("yu", cause="cleared", remedy="Try under pressure", evidence="Found a rival")
        self.assertEqual(a.review("yu", evidence="A pier gave way", uncertain=True, face=11).outcome, "partial")
        self.reject(c, a.review, "yu", evidence="Try the same pier")
        self.assertEqual(a.review("yu", evidence="Survived the next flood", changed="Braced a second pier",
                                  uncertain=True, face=18).after, "late")
        self.assertEqual(a.get("yu").progress, 60)
        self.reject(c, c.progression.offer, "sky", "yu", "New world")
        a.exception("yu", feat="The inner bridge touched both banks", reason="Direct manifestation")
        c.progression.offer("sky", "yu", "New world")
        c.progression.answer("sky","yu","accept")
        self.reject(c,c.progression.resolve,"sky","success",
                    Demonstration("Bridge","An elder","borrowed"),changes="A loan")
        c.progression.resolve("sky","success",Demonstration(
            "Crossed","My own arch","independent","Inner pier in the river"),changes="Connected")
        self.assertEqual((a.get("yu").rank,a.get("yu").stage,a.get("yu").progress),(12,"newly advanced",0))
        self.assertFalse(a.get("yu").ready)
        self.assertEqual(c.energy.profile("yu").capacity,55*10**12)
        self.assertEqual(self.replay(c).cultivation.reviews("yu"),a.reviews("yu"))

    def test_active_method_and_density_and_attunement_are_never_doubled(self):
        c = bank(full=True)
        attain(c, "peak")
        register(c,"tide",(page(11),),modifiers={"dantian":100,"output":-20})
        equip(c,"tide",11)
        p = c.energy.profile("yu")
        self.assertEqual((p.capacity,p.outlet),(4*10**12,52*10**9))
        c.expressions.attune("yu",stage="peak",evidence="Seen twice")
        self.assertEqual(c.methods.profile("yu").guard,35)
        c.cultivation.refinement("yu","spirit","early",evidence="Neglected")
        self.assertEqual(c.methods.profile("yu").spirit,33)
        c.methods.calibrate("yu",guard=36,reason="Direct test")
        self.assertEqual(c.methods.profile("yu").guard,36)
        c.cultivation.foundation("yu","Split channels",gain="control",loss="output",evidence="New return")
        p = c.energy.profile("yu")
        self.assertEqual(p.control,F(11,10))
        self.assertEqual(p.outlet,468*10**8)
        self.assertEqual(c.cultivation.depth("yu"),"exceptional")
        self.replay(c)

    def test_paid_training_and_living_arts(self):
        c = bank(full=True)
        a = c.cultivation
        attain(c)
        a.design("Twelve Strings", exercise="Keep a note", development="Silence between notes",
                 vulnerability="A rival rhythm")
        a.discipline("yu","Twelve Strings",role="parallel",rank=6,stage="late",evidence="Court musician")
        c.training.begin("harp","yu","Listen")
        c.arts.define("listen",Ability("Listen","Lute","sense","Song","Hear","Focus",
                                       "Breath","Silence","Choirs", functions=("echo",)))
        c.arts.learn("yu","listen",evidence="Old song")
        self.assertIn("echo", c.arts.assess("listen","yu").missing)
        price = a.minimum("yu", 60, pool="qi", path="Twelve Strings")
        self.assertEqual(price, c.energy.cost("yu", "ordinary", rank=6))
        terms = dict(course="harp",minutes=60,amount=price,pool="qi",path="Twelve Strings",
                     faculty="echo", evidence="Harmonics under the water")
        self.reject(c, a.train, "yu","one",**terms)
        c.advance(60)
        self.reject(c, a.train, "yu","too cheap", **{**terms, "amount": price / 2})
        result = a.train("yu","one",**terms)
        self.assertGreater(result.refinement,0)
        self.assertIsInstance(a.get("yu").progress,F)
        self.assertEqual(a.get("yu").path,"Body cultivation")
        self.assertNotIn("echo",c.arts.assess("listen","yu").missing)
        self.reject(c,a.train,"yu","two",**terms)
        c.advance(60)
        self.reject(c,a.train,"yu","one",**terms)
        c.progression.influence("lock","yu","seal",("Twelve Strings",),source="Dungeon")
        self.assertIn("echo",c.arts.assess("listen","yu").missing)
        self.assertEqual(self.replay(c).cultivation.contributions("yu"),a.contributions("yu"))

    def test_finite_individual_work_and_revocable_paired_art(self):
        c=port()
        a=c.cultivation
        for b in ("yu","mei"):
            c.reserves.set(b,"stamina",Reserve(7,7,5),reason="Rested")
            c.training.begin(b,b,"Call")
            a.begin(b,path="Mutual beast cultivation",evidence="They called across the beach")
        req=a.invite("flight","yu","mei",faculty="Twin cry")
        opts=dict(courses=("yu","mei"),pools=("stamina","stamina"),amount=(2,1),minutes=6,
                  faculty="Twin cry",evidence="Guided each other through fog")
        c.social.answer(req,"yu","accept")
        c.advance(6)
        self.reject(c,a.pair,"flight","yu","mei",**opts)
        c.social.answer(req,"mei","accept")
        self.reject(c,a.pair,"flight","yu","mei",**opts)
        c.advance(6)
        a.pair("flight","yu","mei",**opts)
        for b in ("yu","mei"):
            self.assertIn("Twin cry",a.functions(b))
            self.assertEqual(c.reserves.get(b,"stamina").amount, 5 if b == "yu" else 6)
            self.assertGreater(a.get(b).refinement,0)
        c.social.answer(req,"mei","withdraw")
        self.assertNotIn("Twin cry",a.functions("yu"))
        self.assertEqual(self.replay(c).cultivation.functions("mei"),frozenset())

    def test_foundation_credits_paid_time_once(self):
        c=prepare(complete=False)
        a=c.cultivation
        attain(c,"middle")
        finish(c,3)
        self.assertEqual(len(a.contributions("yu")),3)
        self.assertGreater(a.get("yu").refinement,10)
        self.assertEqual(self.replay(c).cultivation.contributions("yu"),a.contributions("yu"))

    def test_replay_and_fake_work(self):
        c=bank()
        a=c.cultivation
        attain(c)
        for source in ("job/tide","beast/tide","pretend"):
            self.reject(c,a.work,"yu",source,evidence="No actual interval",minutes=100)
        self.reject(c,a.demonstrate,"yu","x",integration=12,evidence="A loan",independent=False)
        a.demonstrate("yu","x",integration=12,evidence="A lasting relationship",
                      independent=False,dependency="The other pilot must be here")
        self.reject(c,a.demonstrate,"yu","x",integration=5,evidence="Repeat")
        raw=json.loads(c.dumps())
        self.assertEqual(raw["format"],"lw-60")
        raw["format"]="lw-59"
        with self.assertRaises(ValueError):
            Chronicle.loads(json.dumps(raw))

    def test_an_independent_vessel_gets_a_new_start(self):
        c = bank()
        a = c.cultivation
        attain(c, "peak", refinement=40, achievement=40, integration=20)
        c.people.attach("yu", "shell", Body("Echo"), place="pier", reason="Mirror")
        a.begin("shell", path="Willow", evidence="Listens to the wind", stage="middle")
        a.discipline("shell", "Breath", role="parallel", rank=3, stage="early", evidence="Stillness")
        a.refinement("shell", "guard", "peak", evidence="Hard bark")
        a.demonstrate("shell", "wind", achievement=30, integration=15, evidence="Stood through a storm")
        c.people.attend("yu", ("shell",))
        a.review("shell", evidence="Rooted itself on the other shore")
        c.people.attend("yu", ("yu",))
        c.progression.offer("cross", "yu", "Across the tide")
        c.people.separate("shell", Person("Dew"), share_memories=False, reason="A separate will")
        c.progression.establish("shell", 2, basis="A faint current")
        self.assertIsNone(a.get("shell"))
        a.begin("shell", path="Willow", evidence="Grew its own root")
        self.assertEqual(a.studies("shell"), ())
        self.assertEqual(a.reviews("shell"), ())
        self.assertEqual(a.contributions("shell"), ())
        self.assertEqual(len(a.contributions("yu")), 1)
        self.assertEqual(a.get("shell").rank, 2)
        self.assertEqual(c.methods.profile("shell").guard, 6)
        self.assertEqual(self.replay(c).cultivation.get("shell"), a.get("shell"))

    def test_ten_paths_through_all_thirty_crossings(self):
        for rank in range(1, 31):
            rows = realm_examples(rank)
            self.assertEqual(len(rows), 10)
            self.assertEqual(sum(e.wild for e in rows), 5)
            for i, example in enumerate(rows):
                with self.subTest(rank=rank, path=example.path):
                    c = bank(rank - 1, full=True)
                    a = c.cultivation
                    a.begin("yu", path=example.path, evidence="Prior work of " + example.practitioner,
                            **(dict(stage="peak", refinement=40, achievement=40, integration=20)
                               if rank > 1 else {}))
                    if i < 6:
                        self.assertEqual(a.example("yu"), example)
                    c.progression.offer("next", "yu", example.path, kind="natural")
                    c.progression.resolve("next", "success", Demonstration(
                        example.feat, example.practitioner, "independent", example.feat),
                        changes="Confirmed the lasting faculty")
                    self.assertEqual((a.get("yu").rank, a.get("yu").stage), (rank, "newly advanced"))
                    if rank == 30:
                        self.assertIsNone(a.example("yu"))
                        self.reject(c, c.progression.offer, "beyond", "yu", example.path)
                    self.replay(c)

    def test_tutorials_replay_without_duplicate_time_or_rewards(self):
        from living_wuxia.path_examples import eddy, amber
        c = eddy()
        self.assertIn("Copper Jaw", c.cultivation.example("player").practitioner)
        self.assertNotIn("grip", dict(c.cultivation.panel("player"))["Next test"])
        self.assertEqual(Chronicle.loads(c.dumps()).instinct.record("first").paid, 1)
        c = amber()
        self.reject(c, c.cultivation.train, "xia", "again", course="watch",
                    minutes=6, pool="qi", amount=5_000_000, evidence="During the firing")
        self.assertEqual(c.flames.firing("batch").cost, 5_000_000)
        copy = Chronicle.loads(c.dumps(compact=True))
        self.assertEqual(len(copy.cultivation.contributions("xia")), 1)
        self.assertEqual(copy.creation.batch("batch").remaining, 2)
        self.assertEqual(copy.harvest.available("reed"), 28)
        self.assertIn("Dual heat", copy.cultivation.functions("xia"))
