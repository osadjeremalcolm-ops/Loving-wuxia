"""An independent example. Running it without flags changes no files."""

import argparse
import os
from pathlib import Path

from .chronicle import Chronicle
from .examples import reed_sky
from .geography import Claim, Environment
from .routes import Passage
from .veins import Vein


def example() -> Chronicle:
    c = Chronicle()
    c.add_world("Harbour")
    c.add_world("Basin", 3, parent="Harbour")
    c.add_world("Islet", 2, parent="Basin")
    c.link("outer gate", Passage("Harbour", "Basin", first_opening=20,
                                period=60, opening_duration=5, transit_duration=4))
    c.establish("signal", "The west bell has a cracked lip.")
    c.tell("courier", "signal", "pilot", "I heard a double note.")
    c.advance(25)
    return c


def save_new(session: Chronicle, path: Path) -> None:
    """Use an exclusive new file with owner-only permissions on POSIX."""
    with open(path, "x", encoding="utf-8",
              opener=lambda name, flags: os.open(name, flags, 0o600)) as f:
        f.write(session.dumps())
    if Chronicle.loads(path.read_text(encoding="utf-8")).dumps() != session.dumps():
        raise RuntimeError("save did not round-trip")


def clock_demo() -> Chronicle:
    session = example()
    print("Reference minutes elapsed", session.now)
    for name in ("Harbour", "Basin", "Islet"):
        print(name, session.reading(name))
    trip = session.preview("outer gate")
    if trip is not None:
        print("Next entry", trip.entry, "and arrival", trip.arrival)
    print("The courier knows")
    for account in session.known("courier"):
        print(account.source, "—", account.statement)
    return session


def geography_demo() -> Chronicle:
    session = reed_sky()
    a = session.atlas
    a.locate("Mei", "willowwake", reason="Staying at the ferry market")
    a.report("Mei", "south-road", "Yesterday's road sheet")
    a.set_claim("planks", Claim("white-ox", "Boat association", "Ownership"),
                reason="Causeway deed")
    a.set_claim("seam", Claim("white-ox", "Temple", "Stewardship", "below"),
                reason="Winter agreement")
    session.advance(9 * 60)
    a.set_environment("ford", Environment(
        "willowwake", "Flood", "Blue silt on the road", "Late rains upstream",
        ("south-road", "south-road-return"), closed=True,
    ), reason="The tributary overtopped its banks")
    print("Willowwake at 09:00 — arrivals at Shell Bell Quay")
    for description, options in (
        ("Mei's road sheet", dict(observer="Mei")),
        ("On foot via Teacup Hollow", {}),
        ("Midday boat", dict(modes=("boat",))),
        ("Flight at 40 km/h, ten minutes available",
         dict(modes=("flight",), speeds={"flight": 40}, limits={"flight": 10})),
        ("Flight at 40 km/h, thirty minutes available",
         dict(modes=("flight",), speeds={"flight": 40}, limits={"flight": 30})),
    ):
        trip = a.plan("willowwake", "quay", **options)
        if trip is None:
            print(description, "— out of reach")
        else:
            hour, minute = divmod(int(trip.arrival), 60)
            print(description, f"— {hour:02d}:{minute:02d}")
    courts = a.places_named("sky", "Bell Court")
    print("Bell Court can mean", ", ".join(a.place(k).name for k in courts))
    ledge = a.plan("east-rim", "apricot", modes=("walk", "lift"))
    print("East Cradle to Apricot Walk takes", ledge.arrival - ledge.start, "minutes")
    a.add_vein("mist", "hollow", Vein(reserve=30, capacity=60, renewal=2, outlet=4))
    a.set_draw("mist", {"drying floor": 2, "baths": 1}, reason="The baths open")
    print("Teacup Hollow will run short in", a.preview_flow("mist", 60).shortage_at,
          "minutes if both draws continue")
    return session


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--geography", action="store_true",
                        help="compare routes and preview a spirit vein in the Reed Sky")
    parser.add_argument("--save", type=Path,
                        help="write a new private example journal, never overwrite one")
    args = parser.parse_args()
    session = geography_demo() if args.geography else clock_demo()
    if args.save:
        try:
            save_new(session, args.save)
        except OSError as exc:
            parser.error(str(exc))
        print("Verified private journal", args.save)


if __name__ == "__main__":
    main()
