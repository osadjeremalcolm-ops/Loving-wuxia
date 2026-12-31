"""An independent example. Running it without flags changes no files."""

import argparse
import os
from pathlib import Path

from .census import Census, Change
from .chronicle import Chronicle
from .examples import reed_sky
from .geography import Claim, Environment
from .kiln import kiln_yard
from .routes import Passage
from .valleys import SKILL, next_feast, six_valleys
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


def kiln_demo() -> Chronicle:
    session = kiln_yard()
    p = session.people
    maker = p.mind("maker")
    print("The Swallows' Tile Yard at 09:00")
    print("Qiao Lan is speaking in the yard. Her second body is still",
          maker.attachment("hands").hold + ".")
    print("Can she change that grip without shifting attention?", maker.can_direct("hands"))
    print("Can Lu An act independently?", p.mind("apprentice").can_direct("apprentice"))
    print("People in the yard and its workshops", len(p.present("yard")))
    return session


def valleys_demo() -> Chronicle:
    session = six_valleys()
    p = session.people
    print("Six Valleys at 08:00")
    print("Qualified local guides", len(p.specialists(SKILL, residents="valleys")))
    print("At rehearsal", len(p.specialists(SKILL, present="rehearsal")), "guides and",
          len(p.specialists(SKILL, present="rehearsal", qualified=False)), "apprentices")
    print("Frost Gorge — the nearest guide is holding a calf's reflection in place.")
    for key, trip in sorted(p.responders(SKILL, "herd").items(), key=lambda x: x[1].arrival):
        hour, minute = divmod(int(trip.arrival), 60)
        print(key, f"could reach the herd at {hour:02d}:{minute:02d}")
    future = Chronicle.loads(session.dumps())
    next_feast(future)
    select = future.people.specialists
    print("One possible year later —", len(select(SKILL, residents="valleys")),
          "qualified locals,", len(select(SKILL, residents="valleys", travelling=True)),
          "still travelling and", len(select(SKILL, residents="plateau", present="rehearsal")),
          "visiting guides")
    return session


def census_demo() -> Chronicle:
    session = reed_sky()
    session.advance(12 * 60)
    record = session.censuses.record(
        "fair", "willowwake", Census(4200, absent=160, overnight_guests=900, day_visitors=1100),
        boundary="Market town and gardens", meaning="Usual residents and fair visitors",
        source="Ferry and lodging registers",
    )
    print("Willowwake fair —", record.totals.overnight.low, "overnight and",
          record.totals.midday.low, "at noon")
    projection = record.totals.project(Change(births=113, deaths=81, settled=96, left=142))
    print("With the example year's changes —", projection.residents.low, "usual residents")
    return session


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    examples = parser.add_mutually_exclusive_group()
    examples.add_argument("--geography", action="store_true",
                          help="compare routes and preview a spirit vein in the Reed Sky")
    demos = {"kiln": kiln_demo, "valleys": valleys_demo, "census": census_demo}
    examples.add_argument("--people", choices=demos, nargs="?", const="kiln",
                          help="inspect a Phase III example (defaults to the kiln yard)")
    parser.add_argument("--save", type=Path,
                        help="write a new private example journal, never overwrite one")
    args = parser.parse_args()
    demo = geography_demo if args.geography else demos.get(args.people, clock_demo)
    session = demo()
    if args.save:
        try:
            save_new(session, args.save)
        except OSError as exc:
            parser.error(str(exc))
        print("Verified private journal", args.save)


if __name__ == "__main__":
    main()
