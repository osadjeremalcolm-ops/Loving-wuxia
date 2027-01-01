"""Optional paired playtest. Run from the repository root with python3 -m tests.practice_comparison."""

from random import Random
from statistics import median
from unittest.mock import patch

from living_wuxia import Chronicle, new_campaign
from living_wuxia.wayfarer_lands import HOME


def complete(start, mode, seed):
    """Repeat one method and rest only when unable to cover the next session."""
    c = Chronicle.loads(start)
    who = c.scenes.player()
    rank = c.progression.get(who).rank
    initial = c.now
    trials = rests = 0
    dice = Random(seed)
    stamina = 3 if mode == "brisk" else 2
    while c.training.get("foundation").remaining:
        if trials >= 100:
            raise RuntimeError("No completion in 100 exercises. Review this starting life.")
        if c.reserves.get(who, "stamina").amount < stamina:
            c.exploration.go("rest")
            rests += 1
        with patch("living_wuxia.turn_checks.randbelow", return_value=dice.randrange(20)):
            c.exploration.go("practice", option=mode)
        trials += 1
        assert not c.turns.current()
    assert c.progression.get(who).rank == rank
    assert c.dumps() == Chronicle.loads(c.dumps()).dumps()
    return c.now - initial, trials, rests


def compare():
    results = {"brisk": [], "measured": []}
    for origin in HOME:
        for stage in ("untrained", "initiate", "practitioner", "teacher", "adept"):
            if origin == "tern" and stage == "adept":
                continue
            for seed in (4, 14, 24):
                life = new_campaign(origin=origin, choices=dict(age=45, training=stage), seed=seed)
                start = life.dumps()
                tape = 1127 + len(results["brisk"])
                for mode, runs in results.items():
                    runs.append(complete(start, mode, tape))
    for mode, runs in results.items():
        times, exercises, rests = zip(*runs)
        print(f"{mode} · {len(runs)} lives · median {median(times)} minutes and "
              f"{median(exercises)} exercises · {sum(r > 0 for r in rests)} needed rest "
              f"· {sum(exercises)} total exercises · {sum(rests)} total rests")


if __name__ == "__main__":
    compare()
