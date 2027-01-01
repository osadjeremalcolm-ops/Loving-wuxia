"""Optional timing exercise. Use the same Python build and machine for both versions."""

from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter

from living_wuxia import Archive, Chronicle, new_campaign
from living_wuxia.__main__ import save_new


def run(folder):
    def rest(session):
        session.exploration.go("rest")

    def clock(key, action):
        start = perf_counter()
        result = action()
        timings.setdefault(key, []).append(1000 * (perf_counter() - start))
        return result

    timings = {}
    original = new_campaign(seed=4)
    for _ in range(150):
        rest(original)
    plain = original.dumps()
    path = folder / "rests.json"
    save_new(original, path)
    print(f"150 rests · {len(plain.encode())} journal bytes")
    if hasattr(Archive, "play"):
        compressed = folder / "rests.json.gz"
        save_new(original, compressed)
        print(f"Compressed · {compressed.stat().st_size} bytes")

    for _ in range(5):
        replayed = clock("Full replay", lambda: Chronicle.loads(plain))
        assert replayed.dumps() == plain
        clock("Next rest", lambda: rest(replayed))

    # Each route starts at the same save. Prime both paths with one additional rest.
    last = None
    for active in (False, True):
        if active and not hasattr(Archive, "play"):
            continue
        keeper = Archive(folder / f"{active}.db", "Harbour", rules="IX")
        point = keeper.start(original)

        def commit():
            request = f"rest/{point.revision}"
            if active:
                return keeper.play(point, request, "journey", way="rest").point
            return keeper.apply(point, request, "Rest here.", rest)

        point = commit()
        for _ in range(5):
            point = clock("Archive.play" if active else "Archive.apply", commit)
        assert Archive(keeper.path, "Harbour", rules="IX").load() == point
        assert point.session().dumps() == point.journal
        if last is not None:
            assert point.journal == last
        last = point.journal

    for key, values in timings.items():
        print(f"{key} · median {median(values):.2f} ms")
    return last


if __name__ == "__main__":
    with TemporaryDirectory() as work:
        run(Path(work))
