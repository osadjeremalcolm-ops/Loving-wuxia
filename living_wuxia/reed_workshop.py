"""Run with python -m living_wuxia.reed_workshop. A disposable keeper rehearsal."""
from dataclasses import replace

from . import (Body, Blueprint, Chronicle, Crop, Design, Function, Institution,
               Material, Mechanism, Opening, Person, Place, Plan, Requirement, Reserve,
               Route, Service, Stage)


def abandoned_sect():
    c = Chronicle()
    c.add_world("reed")
    c.atlas.add_place("slope", Place("reed", "Rain on the West Stair"))
    c.atlas.add_place("market", Place("reed", "Heron market"))
    c.atlas.add_route("stairs", Route("slope", "market", duration=18))
    for who, name in (("yan", "Yan Zhi"), ("lan", "Lan the joiner")):
        c.people.add_person(who, Person(name), Body("human"), place="slope")
        c.progression.establish(who, 1, basis="Endurance training")
        c.reserves.set(who, "stamina", Reserve(20, 20, 10), reason="Rested")
    c.institutions.found("school", Institution("One Lantern", "sect", "slope", "teach",
                        "income", "pupils", "honour"), founder="yan",
                        powers=("appoint", "spend"), reason="The deed passed to Yan")
    c.organisations.census("school", (), source="The founder alone")
    c.admissions.open("spring", "school", Opening("disciple", 30, "Tuition", "Meals",
                                                 (), "class"), by="yan")
    c.estates.establish("hill", "school", "slope", kind="sect")
    a = c.architecture
    a.district("hill", area=900, load=300, terrain=("slope", "stone"),
               rights="Old school boundary", evidence="Deed and survey")
    for k, name, use, n, condition in (
            ("west", "West dormitory", "dormitory", 24, 50),
            ("pots", "Rain kitchen", "kitchen", 14, 100),
            ("court", "Pine court", "yard", 18, 100)):
        p = Plan(name, use, n, 2, 3, 5*n, (("beams", "Cedar", 4), ("pins", "Iron", 2)),
                 terrain=("stone",), defence=2)
        a.survey(k, "hill", p, condition=condition, evidence="Counted usable stations")
    c.estates.link("hill", "spring", teachers=15)
    c.services.set("joiner", Service("slope", "Fit cedar beams", 8, provider="lan"),
                   reason="Lan quoted for one stage")
    c.markets.fund("school", 40, "Founder's contribution")
    c.economy.open("village", "slope", reason="Carpenters trade here")
    for key, name in (("wood", "Cedar"), ("metal", "Iron")):
        c.harvest.reap(key, Crop(name, "bundles", "slope", "yan", 1, 12, "Yan", "Lan",
                                 "yan", "none", "Salvage rights"))
    return c


def build(c, key, plan):
    a = c.architecture
    needs = a.requirements(key, plan)
    stock = (("wood", needs["beams"][1]), ("metal", needs["pins"][1]))
    stage = Stage(plan.name, "joiner", "Peg the joints", 180, stock)
    a.begin(key, "hill", plan, stage, roles={"beams": "wood", "pins": "metal"},
            by="yan", evidence="Yan accepted the bid")
    c.advance(stage.duration)
    a.finish(key, by="yan", evidence="Lan and Yan tested each bay")


def chime(c):
    design = Design("Rain chime", "Night watch", ("early warning",),
                    "Reed tension carries the ring", "Two slats and a tongue")
    plan = Blueprint(2, 1, (Requirement("tongue", 1, ("resonant",), "Iron"),),
                     potential=5, labour=12, costs=(("stamina", 1),), endurance=3)
    c.studio.draft("chime", "yan", design, plan, evidence="Lan's idea")
    material = Material("flexes", "clear note", "fatigue", "tongue", "filings", ("resonant",))
    c.creation.apply("chime", "metal", 1, material)
    c.advance(12)
    c.studio.finish("chime", quality=3, result="Hung by the steps", evidence="Test ring")
    fn = Function("Lan's tongue", "Wind the spring", "Carry a warning", "Night watch",
                  "West stair", "One watch", "Unwind", "Replace pins", "False alarm")
    op = Mechanism(fn, 2, 1, 30, "metres", reserve="stamina", cost=2,
                   aids=("hear the west stair",), minutes=60)
    c.studio.bind("listen", op, ("chime",), place="slope", charges=3, evidence="Measured spring")
    c.creation.test("chime", "rain", met=("early warning",), evidence="Lan heard all six steps",
                    witnesses=("lan",))
    c.studio.disclose("invention", "chime", "lan", source="At the stair",
                      statement="Even in the rain the chime carried to the last landing.")


def rehearsal():
    c = abandoned_sect()
    a = c.architecture
    def count():
        return c.admissions.vacancies("spring")

    print("Places advertised", c.admissions.opening("spring").capacity)
    print("Can take today", count())
    west, pots = a.get("west").plan, replace(a.get("pots").plan, slots=18)
    print("After repairs and expansion", a.project("spring", {"west": west, "pots": pots}).supported)
    build(c, "west", west)
    print("With the dormitory repaired", count())
    build(c, "pots", pots)
    print("With the kitchen expanded", count(), "· limited by", *a.forecast("spring").limits)
    print("School copper left", c.markets.balance("school"))
    chime(c)
    c.studio.use("listen", "yan", target="stair", result="Spring wound")
    c = Chronicle.loads(c.dumps())
    print(c.studio.brief([("invention", "chime")], observer="lan")[0].statement)
    print("Chime uses left", c.creation.link("listen").charges)
    return c


if __name__ == "__main__":
    rehearsal()
