"""Player-facing views and receipts, derived from a verified stopping point."""

from collections import Counter
from dataclasses import dataclass, field
import json

from . import panel_domains, panel_practice, panel_record, panel_ties
from .context_turn import snapshot
from .panel_layout import Panel, Section


_VIEWS = {
    "overview": ("At a glance", panel_record.overview),
    "character": ("Cultivator record", panel_record.character),
    "body": ("Body and force", panel_record.body),
    "cultivation": ("Cultivation", panel_practice.cultivation),
    "arts": ("Martial arts", panel_practice.arts),
    "professions": ("Professions", panel_practice.professions),
    "inventory": ("Inventory", panel_record.inventory),
    "quests": ("Quests and promises", panel_record.quests),
    "competition": ("Competitions", panel_practice.competition),
    "npc": ("People in the scene", panel_record.npc),
    "relationships": ("Relationships", panel_ties.relationships),
    "family": ("Family and household", panel_ties.family),
    "sect": ("Sect and clan", panel_ties.sect),
    "faction": ("Factions and offices", panel_ties.faction),
    "beasts": ("Spirit beasts", panel_domains.beasts),
    "inner": ("Inner world", panel_domains.inner),
    "world": ("World and events", panel_domains.world),
}
VIEWS = ("menu", *_VIEWS)


@dataclass(frozen=True, slots=True)
class Reading:
    """A local comparison point. Keep it in memory only for the duration of a turn."""

    _origin: object = field(repr=False)
    _person: str = field(repr=False)
    _body: str = field(repr=False)
    _revision: int = field(repr=False)
    location: str
    money: int | None
    spendable: int | None
    reserves: tuple
    injuries: tuple
    goods: tuple
    fields: tuple
    arts: tuple
    posts: tuple
    threads: tuple


def _reading(c, origin):
    person, body = c.scenes.player(), c.scenes.body()
    work = snapshot(c)
    items = Counter()
    for name, units in work.goods:
        items[name] += units
    fields = tuple((name, reading) for name, reading in c.lives._display(person).items()
                   if name not in ("Stamina", "Qi", "Purse"))
    arts = tuple((c.martial.teaching(key).art.name, c.martial.mastery(person, key))
                 for who, key in c.martial._evidence if who == person)
    posts = tuple((c.institutions.get(s).name, role.role)
                  for s, roles in panel_ties.appointments(c, person) for role in roles)
    return Reading(origin, person, body, len(c._journal), c.scenes.resume().location,
                   work.purse, work.spendable, work.reserves, work.injuries, tuple(items.items()),
                   fields, arts, posts, tuple(t.key for t in c.continuity.threads()))


def _changes(before, after):
    rows = []
    if before.location != after.location:
        rows.append(("From", before.location))
    if before.money != after.money:
        a, b = before.money, after.money
        rows.append(("Purse", f"{a} → {b} copper" if a is not None else f"{b} copper"))
    if (before.spendable != after.spendable
            and (before.spendable != before.money or after.spendable != after.money)):
        rows.append(("Spendable", f"{after.spendable} copper"))
    old = {k: (v, cap) for k, v, cap in before.reserves}
    for name, value, cap in after.reserves:
        previous = old.get(name)
        if previous != (value, cap):
            change = f"{previous[0]} → " if previous and previous[1] == cap else ""
            rows.append((name.title(), f"{change}{value} of {cap}"))
    if rows:
        yield Section("Journey and means", rows)

    old, new = dict(before.goods), dict(after.goods)
    rows = [(name, f"{old.get(name, 0)} → {new.get(name, 0)}")
            for name in dict.fromkeys((*old, *new)) if old.get(name) != new.get(name)]
    if rows:
        yield Section("In your keeping", rows)

    rows = []
    old, new = dict(before.fields), dict(after.fields)
    # Switching reclassifies the opening practice without forgetting the art.
    if ("Cultivation method" in new and "Martial Arts" not in new and "Martial Arts" in old
            and old["Martial Arts"] == new.get("Initial practice")):
        old["Initial practice"] = old.pop("Martial Arts")
    for name in dict.fromkeys((*old, *new)):
        if old.get(name) != new.get(name):
            rows.append((name, new.get(name, "Reading withdrawn")))
    for name, mastery in after.arts:
        if mastery and (name, mastery) not in before.arts:
            rows.append((name, mastery))
    if rows:
        yield Section("Personal record", rows)

    for title, start, end, added, gone in (
        ("Condition", before.injuries, after.injuries, "Present", "Cleared"),
        ("Office", before.posts, after.posts, "Assumed", "Left"),
        ("Threads", before.threads, after.threads, "Following", "Dismissed"),
    ):
        rows = []
        for group, other, verb in ((end, start, added), (start, end, gone)):
            for value in (Counter(group) - Counter(other)).elements():
                rows.append((verb, " · ".join(value) if isinstance(value, tuple) else value))
        if rows:
            yield Section(title, rows)


class Panels:
    def __init__(self, session):
        self._session = session
        self._origin = object()

    def _panel(self, title, sections):
        still = self._session.scenes.resume()
        if not sections:
            sections = (Section("Record", (("", "No readings to display."),)),)
        return Panel(title, still.location, still.clock, sections)

    def read(self, name="overview"):
        """No turn, draw, purchase, posting or new knowledge."""
        if name == "menu":
            return self._panel("Record index", (Section("Choose a panel", tuple(
                (key, title) for key, (title, _) in _VIEWS.items())),))
        if name not in _VIEWS:
            raise ValueError("choose a view from the record index")
        self._session.scenes.player()
        title, collect = _VIEWS[name]
        return self._panel(title, tuple(collect(self._session)))

    def render(self, name="overview", *, width=42, page=None):
        return self.read(name).render(width=width, page=page)

    def book(self):
        """Render each disclosed chapter once. Empty categories stay off the index."""
        c = self._session
        c.scenes.player()
        result = {}
        for key, (title, collect) in _VIEWS.items():
            sections = tuple(collect(c))
            if sections:
                result[key] = self._panel(title, sections)
        return result

    def mark(self):
        return _reading(self._session, self._origin)

    def changes(self, before):
        """Compare a mark from here or a verified earlier journal. Silence is meaningful."""
        c = self._session
        if isinstance(before, type(c)):
            # Wire comparisons handle tuples freshly recorded as lists on reload.
            size = len(before._journal)
            if size > len(c._journal) or json.dumps(before._journal, default=str) != json.dumps(
                    c._journal[:size], default=str):
                raise ValueError("choose an earlier save on the same branch")
            before = _reading(before, self._origin)
        if (not isinstance(before, Reading) or before._origin is not self._origin
                or before._revision > len(c._journal) or before._person != c.scenes.player()
                or before._body != c.scenes.body()):
            raise ValueError("compare this viewpoint with its own earlier reading")
        sections = tuple(_changes(before, self.mark()))
        return self._panel("Changes", sections) if sections else None

    def present(self, before, *, width=42):
        """Put a receipt above the scene. Let unchanged dialogue stand alone."""
        receipt = self.changes(before)
        scene = self._session.scenes.resume().render()
        return receipt.render(width=width) + "\n\n" + scene if receipt else scene

    def folio(self):
        """Standalone, read-only player pages. No private save data or external services."""
        from .panel_folio import render
        return render(self.book())
