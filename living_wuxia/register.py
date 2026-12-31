"""Private, dated census series. A projection retains its source and changes."""

from __future__ import annotations

from dataclasses import asdict, dataclass, fields
from fractions import Fraction
from typing import TYPE_CHECKING

from .census import Census, Change, Count
from .geography import label

if TYPE_CHECKING:
    from .chronicle import Chronicle


@dataclass(frozen=True, slots=True)
class CensusRecord:
    series: str
    place: str
    when: Fraction
    local_time: Fraction
    totals: Census
    boundary: str
    meaning: str
    source: str
    change: Change | None = None


def _counts(kind, data: dict):
    """Require every stored interval, including explicitly recorded zeros."""
    if data.keys() != {field.name for field in fields(kind)}:
        raise ValueError("missing or unknown census fields")
    values = {}
    for name, bounds in data.items():
        if (not isinstance(bounds, dict) or bounds.keys() != {"low", "high"}
                or bounds["high"] is None):
            raise ValueError(f"invalid bounds for {name}")
        values[name] = Count(**bounds)
    return kind(**values)


class CensusBook:
    """Direct observations and projections in order of entry, even at one instant."""

    def __init__(self, session: Chronicle):
        self._session = session
        self._series: dict[str, list[CensusRecord]] = {}

    def history(self, series: str) -> tuple[CensusRecord, ...]:
        return tuple(self._series.get(label(series), ()))

    def latest(self, series: str) -> CensusRecord:
        return self._series[label(series)][-1]

    def _store(self, *entries: CensusRecord) -> None:
        """Apply a validated batch. Only the initiating event goes in the journal."""
        for entry in entries:
            self._series.setdefault(entry.series, []).append(entry)

    def record(self, series: str, place: str, totals: Census, *, boundary: str,
               meaning: str, source: str) -> CensusRecord:
        """Record a direct observation, establishing a new baseline for this series."""
        if not isinstance(totals, Census):
            raise TypeError("expected a Census")
        return self._append(label(series), label(place), totals, label(boundary),
                            label(meaning), label(source), None)

    def project(self, series: str, change: Change, *, source: str,
                boundary: str | None = None) -> CensusRecord:
        """Apply changes to the latest baseline or projection at the current time."""
        series = label(series)
        previous = self._series[series][-1]
        boundary = previous.boundary if boundary is None else label(boundary)
        return self._append(series, previous.place, previous.totals.project(change),
                            boundary, previous.meaning, label(source), change)

    def _append(self, series, place, totals, boundary, meaning, source, change):
        session = self._session
        local = session.reading(session.atlas.place(place).world)
        entry = CensusRecord(series, place, session.now, local, totals, boundary,
                             meaning, source, change)
        if change is None:
            event = ["record", series, place, asdict(totals), boundary, meaning, source]
        else:
            event = ["project", series, asdict(change), boundary, source]
        self._store(entry, *session.population._cascade(entry))
        session._journal.append(["census", *event])
        return entry

    def _replay(self, event):
        # The surrounding journal restores both clocks before each observation.
        match event:
            case ["record", series, place, dict() as data, boundary, meaning, source]:
                self.record(series, place, _counts(Census, data), boundary=boundary,
                            meaning=meaning, source=source)
            case ["project", series, dict() as data, str() as boundary, source]:
                self.project(series, _counts(Change, data), source=source, boundary=boundary)
            case _:
                raise ValueError("unknown census event")
