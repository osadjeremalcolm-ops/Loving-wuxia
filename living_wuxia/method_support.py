"""Private study guidance drawn from the practitioner's active chapter and known pages."""

from dataclasses import dataclass
from fractions import Fraction as F

from .geography import label
from .grades import grade
from .martial import MASTERY


@dataclass(frozen=True, slots=True)
class MethodSupport:
    key: str
    chapter: int
    name: str
    grade: int
    quality: int
    mastery: str
    fit: F
    accuracy: int
    guided: bool
    lag: int
    efficiency: F
    next_chapter: bool
    next_accuracy: int
    next_ready: bool
    borrowed: tuple[str, ...]
    notes: tuple[str, ...]


def _efficiency(power, rank, lag, quality, mastery, fit, accuracy, guided):
    """One additive allowance for learning. A permanent energy modifier never enters here."""
    low, high = power.realms
    # A difficult inheritance has diminishing returns before the practitioner can handle it.
    mismatch = min(70, 6 * max(0, low - rank) + 4 * max(0, rank - high))
    points = (100 + power.index - 1 - mismatch - min(40, 4 * lag)
              + 9 * (quality - 3) + 6 * (MASTERY.index(mastery) - 2)
              + 50 * (fit - 1) - 8 * (5 - accuracy) + 6 * guided)
    return min(F(5, 2), max(F(1, 2), points / 100))


def assess_method(c, body) -> MethodSupport | None:
    """The primary route alone guides study. Manuscript claims confer no chapter access."""
    p, body = c.pathcraft, label(body)
    if not p.active(body):
        return None
    who, slots = p._running[body]
    key, _, chapter, attuned = slots[0]
    d = p.get(key)
    state = c.progression.get(who)
    rank = c.energy._rank(body)
    if chapter > rank:
        return None
    power = grade(d.grade)
    lag = rank - chapter
    mastery = p._practice[who, key, chapter]
    fit = min(attuned, p.fit(body, key).factor)
    lesson = p._source(who, d, chapter)
    accuracy = lesson.accuracy if lesson else 5
    guided = (who, key, chapter) in p._taught
    efficiency = _efficiency(power, rank, lag, d.quality, mastery, fit, accuracy, guided)
    low, high = power.realms
    source = "Direct instruction" if guided else "Manuscript" if lesson else "Original work"
    notes = [f"{power.name} · usual realms {low}–{high} · chapter {chapter} · {mastery}",
             f"{source} · accuracy {accuracy}/5 · quality {d.quality}/5 · fit {100 * fit}%"]
    if rank < low:
        notes.append("The method stretches the practitioner's present control.")
    elif rank > high:
        notes.append("The practitioner has outgrown the method's usual range.")
    if lag:
        notes.append(f"The active chapter trails current attainment by {lag}.")
    if lesson and lesson.omission:
        notes.append(f"Missing instruction · {lesson.omission}")
    target = state.next_realm
    pages = [d.chapter(chapter)]
    readable = ready = False
    next_accuracy = 0
    if target is None:
        notes.append("There is no further crossing on the established scale.")
    else:
        page = next((row for row in d.chapters if row.rank == target.rank), None)
        next_lesson = p._lessons.get((who, key, target.rank))
        readable = page is not None and (d.creator == who or next_lesson is not None)
        if not readable:
            notes.append(f"No accessible chapter {target.rank}.")
        else:
            pages.append(page)
            next_accuracy = next_lesson.accuracy if next_lesson else 5
            notes.append(f"Chapter {target.rank} · accuracy {next_accuracy}/5")
            try:
                p._crossing(body, key)
            except ValueError as exc:
                notes.append(str(exc))
            else:
                ready = c.incarnations.rank(body, target.rank) == target.rank
                if not ready:
                    notes.append("The current vessel cannot sustain this crossing.")
    # A loan can support rehearsal. An independent test must still work without it.
    available = c.progression.available(who)
    required = dict.fromkeys(k for row in pages for k in row.requires)
    arts = set(c.arts.repertoire(who))
    for k in dict.fromkeys(k for row in pages for k in row.techniques):
        art = c.arts.ability(k)
        required.update(dict.fromkeys(art.functions))
        if (k not in arts or c.progression.sealed(who, k, art.action)
                or set(art.functions) - available or c.dao.missing(body, k) or p._missing(body, k)):
            notes.append(f"Restore the supporting technique · {art.name}")
            ready = False
    borrowed = tuple(k for k in required if k in available and k not in state.functions)
    if borrowed:
        notes.append("Temporary support · " + ", ".join(borrowed))
        ready = False
    return MethodSupport(key, chapter, d.name, d.grade, d.quality, mastery, fit, accuracy,
                         guided, lag, efficiency, readable, next_accuracy, ready, borrowed, tuple(notes))
