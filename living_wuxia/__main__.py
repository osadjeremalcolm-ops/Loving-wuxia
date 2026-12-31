"""An independent example. Running it without flags changes no files."""

import argparse
import os
from pathlib import Path

from .chronicle import Chronicle
from .routes import Passage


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


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--save", type=Path,
                        help="write a new private example journal, never overwrite one")
    args = parser.parse_args()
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
    if args.save:
        try:
            save_new(session, args.save)
        except OSError as exc:
            parser.error(str(exc))
        print("Verified private journal", args.save)


if __name__ == "__main__":
    main()
