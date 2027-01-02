"""Run two short examples or ask for a realm's possible demonstrations."""
from argparse import ArgumentParser

from .alchemy import Formula, Ingredient, Portion
from .chronicle import Chronicle
from .grades import grade
from .harvest import Crop
from .identity import Body, Person
from .path_guide import milestones
from .realm_examples import examples
from .realms import realm
from .universal import start_world


def eddy():
    """One choice by a newborn carp, followed by a fresh decision."""
    c = start_world(seed=82, blueprint={"people": "carp", "age": 0, "name": "Little Reed"})
    c.advance(3)
    c.instinct.practise("first", "player", "movement", minutes=3, cost=1, quality=3,
                       faculty="swim", evidence="Held position in the eddy.")
    c.scenes.pause("player", "A shadow passes. The current tugs, but your tail holds you beside "
                   "the willow root. Something small is beating against the far side.",
                   location="The willow shallows", awaiting="What do you do?")
    return c


def amber():
    """A self-funded two-portion job at Salt Ferry. The maker keeps the return."""
    from .geography import Place
    from .cosmology import LOCAL_CLUSTER, WorldProfile
    from .estates import Installation

    c = Chronicle()
    c.add_world("sky")
    c.cosmos.chart("sky", WorldProfile("Sky", "Mist", "Rain"), cluster=LOCAL_CLUSTER,
                   reason="Survey of the landing")
    c.atlas.add_place("pier", Place("sky", "Salt Ferry"))
    c.people.add_person("xia", Person("Rong Xia"), Body("Human"), place="pier")
    c.progression.establish("xia", 11, basis="Maintained the winter domain over a moving stove")
    c.energy.adopt("xia", evidence="Examined on arrival")
    c.cultivation.begin("xia", path="Soul-fire alchemy", stage="middle",
                        evidence="Separated heat and frost in the Returning Ember Scripture")
    c.economy.open("quay", "pier", reason="Trade at the ferry")
    c.estates.establish("hall", "xia", "pier", buildings=tuple(
        Installation(kind, 1, 5, grade=grade(13).major) for kind in ("workshop", "chamber", "furnace")))
    c.spiritual_resources.survey("hall", 11, evidence="Measured spring", affinity="water")
    c.harvest.reap("reed", Crop("Reed", "stems", "pier", "xia", 1, 30, "grower", "worker",
                                "xia", "No claim", "Own crop"))
    c.alchemy.appraise("reed", Ingredient(13, ("dew",)), evidence="Frost before dawn")
    recipe = Formula("Two Seasons", "pill", 13, 11, (Portion("heart", "dew"),),
                     "aid", "listen", amount=1, minutes=10, flame="blue")
    c.alchemy.define("seasons", recipe, evidence="Apothecary's first book")
    c.flames.kindle("coal", "xia", name="Winter flame", origin="Southern kiln", grade=13,
                    traits=("blue",), heat=2, control=2, evidence="Outlived the kiln")
    c.training.begin("watch", "xia", "Listen to the flame")
    job = c.alchemy.brew("batch", "seasons", "hall", "xia", lots={"heart": "reed"},
                         portions=2, skill=3, evidence="A split temperature",
                         soul_fire="coal", cultivate=True)
    c.advance(job.duration)
    c.fabrication.finish("batch", faculty="Dual heat", evidence="Frost survives the rising steam")
    return c


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("rank", type=int, nargs="?", choices=range(1, 31))
    rank = parser.parse_args().rank
    if rank:
        print(f"{rank} · {realm(rank).name}")
        tests = milestones(rank)
        for label in ("early", "middle", "late", "peak", "crossing", "danger"):
            print(f"{label.capitalize()} · {getattr(tests, label)}")
        print("\nWays to demonstrate this realm")
        for e in examples(rank):
            print(f"\n{e.path} · {e.practitioner}\n{e.feat}")
        return
    carp = eddy()
    print(carp.scenes.resume().render())
    print("\nLittle Reed · keeper's record")
    trial = carp.instinct.record("first")
    print(f"{trial.evidence} · {trial.minutes} minutes · {trial.paid} stamina")
    c = amber()
    job = c.fabrication.inspect("batch")
    bill = c.flames.firing("batch")
    work, = c.cultivation.contributions("xia")
    print("\nRong Xia · keeper's record")
    print(f"{job.yield_count} pills · quality {job.quality}/5 · {job.duration} minutes · "
          f"{int(bill.cost):,} qi · {c.harvest.available('reed')} stems left")
    print(f"{work.retained} · {work.evidence} · {len(c.cultivation.contributions('xia'))} practice entry")
    for run in (carp, c):
        if Chronicle.loads(run.dumps(compact=True)).dumps() != run.dumps():
            raise RuntimeError("the campaign failed to replay")


if __name__ == "__main__":
    main()
