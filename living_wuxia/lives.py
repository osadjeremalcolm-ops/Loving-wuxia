"""XVI.2–3 and 12. The keeper's draw and the observer's record are separate."""

from dataclasses import asdict, dataclass
from fractions import Fraction
from secrets import randbelow
from textwrap import wrap
from unicodedata import combining, east_asian_width

from .geography import _labels, label
from .harvest import _count
from .identity import Body, Person
from .roots import POTENTIAL_DOMAINS
from .training import _distinct


@dataclass(frozen=True, slots=True)
class Table:
    field: str
    weights: tuple[tuple[str, int], ...]
    basis: str
    depends: tuple[str, ...]
    census: str | None
    revision: int | None

    @property
    def total(self):
        return sum(n for _, n in self.weights)


@dataclass(frozen=True, slots=True)
class Roll:
    when: Fraction
    field: str
    value: str
    table: Table | None  # None for a supplied fact
    ticket: int | None
    reason: str
    invalidated: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class RecordLine:
    field: str
    subject: str
    index: int
    evidence: str
    source: str
    statement: str

    @property
    def reading(self):
        plain = " ".join(self.statement.split())
        if self.evidence == "known":
            return plain
        return f"{self.evidence.title()} · {' '.join(self.source.split())} · {plain}"


_GROUPS = (
    ("Foundation", ("Name", "Age", "Realm", "Cultivation Progress", "Spirit Root",
                    "Root Quality", "Overall Potential", "Dao Comprehension")),
    ("Body", ("Strength", "Constitution", "Speed", "Perception", "Stamina", "Qi")),
    ("Combat", ("Main Weapon", "Martial Arts", "Technique Mastery")),
    ("Professions", ("Alchemy", "Artifact Refining", "Formation", "Medicine")),
    ("Resources", ("Purse", "Spirit Stones", "Important Items")),
    ("Relationships", ("Allies", "Rivals", "Reputation")),
)


def _short(text):
    return " ".join(label(text).split())


def _box(lines, width=36):
    """Wrap long fields inside the original border, counting wide characters twice."""
    for raw in lines:
        rendered, cells = "", 0
        for char in raw:
            n = 0 if combining(char) else 2 if east_asian_width(char) in "WF" else 1
            if cells + n > width:
                yield "║" + rendered + " " * (width - cells) + "║"
                rendered, cells = "  ", 2
            rendered += char
            cells += n
        yield "║" + rendered + " " * (width - cells) + "║"


class Lives:
    def __init__(self, session):
        self._session = session
        self._concept = {}
        self._history = {}
        self._tables = {}
        self._current = {}
        self._entered = set()
        self._residents = set()
        self._openings = set()
        self._lines = {}

    def _log(self, *event):
        self._session._journal.append(["life", *event])

    def _fresh(self, who):
        if who in self._entered:
            raise ValueError("creation has ended")
        try:
            self._session.people.owner(who)
        except KeyError:
            return
        raise ValueError("this body already has a history")

    def begin(self, who, population, *, concept):
        """Name the actual sampling population even for a wholly supplied start."""
        who, population, concept = map(label, (who, population, concept))
        self._fresh(who)
        if who in self._concept:
            raise ValueError("continue the existing draw")
        self._concept[who] = population, concept
        self._history[who], self._tables[who], self._current[who] = [], {}, {}
        self._log("begin", who, population, concept)

    def concept(self, who):
        return self._concept[label(who)]

    def history(self, who):
        return tuple(self._history[label(who)])

    def current(self, who):
        """Private results. Only the separate disclosures belong in a panel."""
        return {k: r.value for k, r in self._current[label(who)].items()}

    def _free(self, who, field):
        self._fresh(who)
        if field in self._current[who] or field in self._tables[who]:
            raise ValueError("already supplied or weighted")

    def choose(self, who, field, value, *, reason):
        """A fixed part of the concept survives every draw."""
        who, field, value, reason = map(label, (who, field, value, reason))
        self._free(who, field)
        row = Roll(self._session.now, field, value, None, None, reason)
        self._history[who].append(row)
        self._current[who][field] = row
        self._log("choose", who, field, value, reason)
        return row

    def weigh(self, who, field, weights, *, basis, depends=(), census=None):
        """Set the bins before the draw. A census means a complete resident partition."""
        who, field, basis = map(label, (who, field, basis))
        self._free(who, field)
        depends = _distinct(depends)
        if not set(depends) <= self._current[who].keys():
            raise ValueError("settle earlier fields first")
        weights = tuple((label(name), _count(n)) for name, n in weights)
        if not weights or len({k for k, _ in weights}) != len(weights):
            raise ValueError("name each possibility once")
        revision = None
        if census is not None:
            census = label(census)
            entries = self._session.censuses.history(census)
            revision = len(entries)
            if not entries:
                raise ValueError("no census for this sampling frame")
            count = entries[-1].totals.residents
            if count.low != count.high or count.low != sum(n for _, n in weights):
                raise ValueError("a complete partition must match an exact count")
        table = Table(field, weights, basis, depends, census, revision)
        self._tables[who][field] = table
        self._log("weigh", who, field, weights, basis, depends, census)
        return table

    def table(self, who, field):
        return self._tables[label(who)][label(field)]

    def draw(self, who, field, *, ticket=None, reroll=None):
        """A fair one-based draw, or the exact ticket from a supplied method.

        A changed result retires all dependent bins, including unrolled ones.
        Rerolls use the same weights. Keep unrelated choices and previous rolls.
        """
        who, field = label(who), label(field)
        self._fresh(who)
        previous = self._current[who].get(field)
        if (previous is None) != (reroll is None) or previous and previous.table is None:
            raise ValueError("only a drawn result can receive an authorised reroll")
        reason = "First draw" if reroll is None else label(reroll)
        table = self.table(who, field)
        ticket = 1 + randbelow(table.total) if ticket is None else _count(ticket)
        if ticket > table.total:
            raise ValueError("ticket outside the table")
        cursor = 0
        for value, weight in table.weights:
            cursor += weight
            if ticket <= cursor:
                break
        invalid = []
        if previous and previous.value != value:
            # Every prerequisite has to have been settled before its dependants.
            changed = {field}
            for k, t in self._tables[who].items():
                if changed.intersection(t.depends):
                    changed.add(k)
                    invalid.append(k)
            for k in invalid:
                del self._tables[who][k]
                self._current[who].pop(k, None)
        row = Roll(self._session.now, field, value, table, ticket, reason, tuple(invalid))
        self._history[who].append(row)
        self._current[who][field] = row
        self._log("draw", who, field, ticket, reroll)
        return row

    def _ready(self, who, person, body):
        self._fresh(who)
        facts = self.current(who)
        if self._tables[who].keys() - facts.keys():
            raise ValueError("finish the pending draw")
        if not isinstance(person, Person) or not isinstance(body, Body):
            raise TypeError("use a Person and a Body")
        if facts.get("name", person.name) != person.name:
            raise ValueError("keep the established name")
        return facts

    def enter(self, who, person: Person, body: Body, *, place, reason):
        """Apply the keeper's resulting profile through the ordinary people service."""
        who, place, reason = map(label, (who, place, reason))
        self._ready(who, person, body)
        self._session.people._register(who, person, body, place=place, reason=reason, newborn=True)
        self._entered.add(who)
        self._log("enter", who, asdict(person), asdict(body), place, reason)

    def arrive(self, who, person: Person, body: Body, *, place, age, reason):
        """Register a resident whose earlier years precede the first campaign instant."""
        c = self._session
        who, place, reason = map(label, (who, place, reason))
        facts = self._ready(who, person, body)
        if facts.get("age", str(age)) != str(_count(age, zero=True)):
            raise ValueError("keep the established starting age")
        if who in c.people._people or who in c.atlas._positions or c.atlas.budgets(who):
            raise ValueError("introduce a new identity")
        c._inherit_memories(None, who)
        # Prior memories can have evidence from years before registration. Only a
        # recorded birth or separation establishes an independent beginning now.
        first = len(c._journal)
        c.people.add_person(who, person, body, place=place, reason=reason)
        c.longevity.register(who, age, reason=reason)
        self._entered.add(who)
        self._residents.add(who)
        c._journal[first:] = [["resident", "arrive", who, asdict(person), asdict(body),
                              place, age, reason, facts]]

    def confirm(self, who):
        """Cross-check the opening books once. Later changes have their own causes."""
        c, who = self._session, label(who)
        if who not in self._residents or who in self._openings or c.people.owner(who) != who:
            raise ValueError("confirm a newly introduced resident once")
        root = c.roots.root(who)
        pool = c.reserves.get(who, "stamina")
        summary = dict(
            name=c.people.person(who).name, age=str(c.longevity.exposure(who).age),
            place=c.atlas.position(who), coins=c.markets.balance(who),
            stamina=[str(pool.amount), str(pool.capacity)], rank=c.progression.get(who).rank,
            root=list(root.affinities), quality=root.grade,
            aptitude={d: c.roots.potential(who, d).aptitude for d in POTENTIAL_DOMAINS},
            courses=list(c.training.courses(who)))
        self._openings.add(who)
        c._journal.append(["resident", "confirm", who, summary])

    def pin(self, observer, field, subject, *, index, evidence):
        """Choose an account already received by this observer. No keeper facts."""
        observer, field, subject = label(observer), _short(field), label(subject)
        self._session.people.person(observer)
        accounts = self._session.known(observer, subject)
        if field in ("Purse", "Time") or _count(index, zero=True) >= len(accounts):
            raise ValueError("use an available account and a free field")
        if evidence not in ("known", "tested", "reported", "rumour", "suspected"):
            raise ValueError("say how the person knows")
        account = accounts[index]
        line = RecordLine(field, subject, index, evidence, account.source, account.statement)
        self._lines.setdefault(observer, {})[field] = line
        self._log("pin", observer, field, subject, index, evidence)
        return line

    def unpin(self, observer, field):
        """Retire a stale line. Its source remains in the observer's memory."""
        observer, field = label(observer), _short(field)
        del self._lines[observer][field]
        self._log("unpin", observer, field)

    def lines(self, observer):
        return tuple(self._lines.get(label(observer), {}).values())

    def _time(self, observer):
        c = self._session
        place = c.atlas.position(c.people.experience(observer).clock_body)
        local = int(c.reading(c.atlas.place(place).world))
        return f"{local // 60 % 24:02}:{local % 60:02}"

    def _circulation(self, observer):
        """Only describe the observer's own practice in the current vessel."""
        c = self._session
        body = c.scenes._viewpoint
        if c.people._owners.get(body) != observer:
            body = observer
        if (observer, body) not in c.pathcraft._switched or c.people._owners.get(body) != observer:
            return None
        owner, slots = c.pathcraft._running.get(body, (None, ()))
        if owner != observer:
            # A release removes the slots without restarting the original practice.
            return "None active"
        active = c.pathcraft.active(body)
        rows = []
        for key, role, chapter, _ in slots:
            status = role if key in active else f"{role}, suspended"
            rows.append(f"{c.pathcraft.get(key).name} ({status}, chapter {chapter})")
        return " · ".join(rows)

    def _display(self, observer):
        """Refresh only self-observations pinned at entry. Keep earlier testimony intact."""
        c = self._session
        rows = self.lines(observer)
        values = {row.field: row.reading for row in rows}
        method = self._circulation(observer)
        if method:
            values["Cultivation method"] = method
        if observer not in self._openings:
            return values
        opening = {row.field for row in rows if row.evidence == "known"
                   and row.subject == "opening/" + row.field.lower().replace(" ", "-")}
        if method and "Martial Arts" in opening:
            values["Initial practice"] = values.pop("Martial Arts")
        if c.people._owners.get(observer) == observer:
            if "Age" in opening:
                values["Age"] = str(int(c.longevity.exposure(observer).age))
            for field in opening.intersection(("Stamina", "Qi")):
                try:
                    pool = c.reserves.get(observer, field.lower())
                except KeyError:
                    # A keeper may have pinned a qualitative observation before
                    # this resident ever acquired a reserve.
                    continue
                values[field] = f"{pool.amount}/{pool.capacity}"
        else:
            for field in opening.intersection(("Age", "Stamina", "Qi")):
                values.pop(field)
        if "Realm" in opening:
            current = c.progression.get(observer).current
            values["Realm"] = current.name if current else "Before Body Tempering"
        if "Cultivation Progress" in opening and "foundation" in c.training.courses(observer):
            course = c.training.get("foundation")
            if course.history:
                values["Cultivation Progress"] = (
                    f"{course.spent} minutes, {len(course.completed)} of {len(course.steps)} "
                    "exercises demonstrated in the opening course.")
        return values

    def panel(self, observer, *, fields=None, classic=False, clock=False, purse=False,
              heading="Cultivator Record"):
        """A read-only view. Opt into the observer's own clock and purse when known."""
        observer, heading = label(observer), _short(heading)
        self._session.people.person(observer)
        if any(type(x) is not bool for x in (classic, clock, purse)):
            raise TypeError("set display flags explicitly")
        values = self._display(observer)
        if purse:
            values["Purse"] = f"{self._session.markets.balance(observer)} coppers"
        if fields is not None:
            if classic:
                raise ValueError("use the complete classic view or a focused view")
            values = {f: values[f] for f in _distinct(fields) if f in values}
        if classic:
            text = ["╔" + "═" * 36 + "╗", "║" + "CULTIVATOR STATUS".center(36) + "║",
                    "╠" + "═" * 36 + "╣"]
            if clock:
                text.extend(_box([" Time · " + self._time(observer)]))
            for group, keys in _GROUPS:
                if group != "Foundation":
                    text.extend(_box(["", " " + group.upper()]))
                text.extend(_box(f" {k} · {values.pop(k, 'Unassessed')}" for k in keys))
            if values:
                text.extend(_box(["", " NOTES"]))
                text.extend(_box(f" {k} · {v}" for k, v in values.items()))
            return "\n".join(text + ["╚" + "═" * 36 + "╝"])
        if fields is None and "Name" in values:
            heading += "  ·  " + values.pop("Name")
        rows = [f"❖  {heading.upper()}  ❖"]
        if clock:
            rows.append("◇  " + self._time(observer))
        groups = (*_GROUPS, ("Notes", tuple(values))) if fields is None else (("", tuple(values)),)
        for group, keys in groups:
            if any(k in values for k in keys):
                if group:
                    rows.extend(("", "✦  " + group))
                for k in keys:
                    if k in values:
                        rows.extend(wrap(f"{k}  ·  {values.pop(k)}", 42, subsequent_indent="  "))
        return "\n".join(rows)

    def receipt(self, observer, heading, *, since, captions, clock=False):
        """Public captions for each cash movement since a recorded ledger offset."""
        who, heading = label(observer), _short(heading)
        self._session.people.person(who)
        entries = self._session.markets.entries(who)[_count(since, zero=True):]
        captions = _labels(captions)
        if not entries or len(entries) != len(captions) or type(clock) is not bool:
            raise ValueError("give every change its own caption")
        after = self._session.markets.balance(who)
        amounts = [e.amount if e.recipient == who else -e.amount for e in entries]
        rows = [f"❖  {heading.upper()}  ❖"]
        if clock:
            rows.append("◇  " + self._time(who))
        for name, n in zip(captions, amounts):
            rows.append(f"{_short(name)}  {'+' if n > 0 else '−'}{abs(n)}")
        rows.append(f"Purse  {after - sum(amounts)} → {after} coppers")
        return "\n".join(rows)

    def _replay(self, event):
        match event:
            case ["begin", who, population, concept]:
                self.begin(who, population, concept=concept)
            case ["choose", who, field, value, reason]:
                self.choose(who, field, value, reason=reason)
            case ["weigh", who, field, weights, basis, depends, census]:
                self.weigh(who, field, weights, basis=basis, depends=depends, census=census)
            case ["draw", who, field, int() as ticket, reroll]:
                self.draw(who, field, ticket=ticket, reroll=reroll)
            case ["enter", who, dict() as profile, dict() as body, place, reason]:
                self.enter(who, Person(**profile), Body(**body), place=place, reason=reason)
            case ["arrive", who, dict() as profile, dict() as body, place, age, reason, facts]:
                if self.current(who) != facts:
                    raise ValueError("the starting profile differs from the recorded draws")
                self.arrive(who, Person(**profile), Body(**body), place=place, age=age, reason=reason)
            case ["confirm", who, dict() as summary]:
                self.confirm(who)
                if self._session._journal[-1][-1] != summary:
                    raise ValueError("the initial campaign books disagree with the opening")
            case ["pin", who, field, subject, index, evidence]:
                self.pin(who, field, subject, index=index, evidence=evidence)
            case ["unpin", who, field]:
                self.unpin(who, field)
            case _:
                raise ValueError("unknown life event")
