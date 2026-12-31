"""XV.1–5, 11–13. Dated searches and maps with a direction of approach."""

from dataclasses import asdict, dataclass
from fractions import Fraction

from .atlas import Report
from .geography import Conditions, label
from .harvest import _count, _exact
from .identity import _Record
from .traces import Search
from .training import _distinct


@dataclass(frozen=True, slots=True)
class Site(_Record):
    """Private working history. The atlas owns the actual rooms and paths."""

    purpose: str
    supplied: str
    occupants: str
    traces: str
    risk: str


@dataclass(frozen=True, slots=True)
class SiteChange:
    when: Fraction
    local: Fraction
    state: Site
    reason: str


@dataclass(frozen=True, slots=True)
class Survey:
    search: Search
    area: str
    extent: str
    kind: str
    target: str
    result: str
    reach: str | None
    basis: str


@dataclass(frozen=True, slots=True)
class Calibration:
    """What the keeper has actually seen a particular trial discriminate."""

    trial: int
    kind: str
    target: str
    area: str
    sense: str
    evidence: str


@dataclass(frozen=True, slots=True)
class Strip(_Record):
    purpose: str
    measure: str
    convention: str
    limitation: str


@dataclass(frozen=True, slots=True)
class Chart:
    """The physical paper and its intended audience remain in Letters."""

    author: str
    key: str
    route: str
    report: Report
    notes: Strip
    original: str


@dataclass(frozen=True, slots=True)
class Interpretation:
    paper: str
    observer: str
    reading: str
    report: Report


class Surveys:
    def __init__(self, session):
        self._session = session
        self._sites: dict[str, list[SiteChange]] = {}
        self._calibrations: dict[str, list[Calibration]] = {}
        self._surveys: list[Survey] = []
        self._maps: dict[str, Chart] = {}
        self._readings: list[Interpretation] = []

    def _log(self, *event):
        self._session._journal.append(["survey", *event])

    def describe(self, place, state: Site, *, reason) -> SiteChange:
        """The same place can outlive any of the institutions using it."""
        place, reason = label(place), label(reason)
        if not isinstance(state, Site):
            raise TypeError("describe the use and condition of this site")
        c = self._session
        row = SiteChange(c.now, c.reading(c.atlas.place(place).world), state, reason)
        self._sites.setdefault(place, []).append(row)
        self._log("describe", place, asdict(state), reason)
        return row

    def history(self, place):
        return tuple(self._sites[label(place)])

    def _where(self, kind, target):
        c = self._session
        if kind == "ware":
            return c.markets.ware(target).place
        if kind == "body":
            c.people.owner(target)
            return c.atlas.position(target)
        if kind == "lot":
            lot = c.harvest.lot(target)
            return lot.place if lot.quantity else None
        if kind == "trace":
            return c.traces.get(target).site if c.traces.intact(target) else None
        raise ValueError("identify a ware, body, lot or trace")

    def calibrate(self, discovery, *, kind, target, area, sense, evidence) -> Calibration:
        """Resolve the reach of the last successful test before relying on it."""
        discovery, kind, target, area, sense, evidence = map(
            label, (discovery, kind, target, area, sense, evidence))
        trials = self._session.discoveries.trials(discovery)
        if not trials or not trials[-1].success or not trials[-1].body:
            raise ValueError("demonstrate the exceptional reach first")
        c, trial = self._session, trials[-1]
        self._where(kind, target)
        if (not c.atlas.contains(area, trial.place)
                or sense not in c.people.body(trial.body).senses):
            raise ValueError("use the field and sense demonstrated")
        if self._calibrations.get(discovery) and self.calibrations(discovery)[-1].trial == len(trials):
            raise ValueError("use a new trial for a different connection")
        entry = Calibration(len(trials), kind, target, area, sense, evidence)
        self._calibrations.setdefault(discovery, []).append(entry)
        self._log("calibrate", discovery, kind, target, area, sense, evidence)
        return entry

    def calibrations(self, discovery):
        return tuple(self._calibrations.get(label(discovery), ()))

    def examine(self, body, subject, *, kind, target, extent, method, senses,
                basis, decisive=False, examined=(), context=(), spent=0,
                area=None, reach=None) -> Survey:
        """Resolve a bounded question about an established object after a local search.

        A decisive method would reveal this specific target anywhere in the stated
        area. The keeper judges that reach and records why. A wider search requires
        a successful, still applicable demonstration of the means used here.
        """
        body, subject, kind, target, extent, method, basis = map(
            label, (body, subject, kind, target, extent, method, basis))
        if type(decisive) is not bool:
            raise TypeError("decide whether these means settle the question")
        c = self._session
        here = c.atlas.position(body)
        area = here if area is None else label(area)
        if not c.atlas.contains(area, here):
            raise ValueError("work from a point inside the area under examination")
        if area != here and reach is None:
            raise ValueError("a local search cannot speak for the entire district")
        if reach is not None:
            reach = label(reach)
            trials = c.discoveries.trials(reach)
            records = self.calibrations(reach)
            if not records or records[-1].trial != len(trials):
                raise ValueError("establish what the latest trial could detect")
            tested = records[-1]
            senses = _distinct(senses)
            if ((kind, target, area) != (tested.kind, tested.target, tested.area)
                    or tested.sense not in senses):
                raise ValueError("this test cannot answer that question")
            proof = trials[-1]
            if (proof.body != body or proof.place != here or
                    not c.discoveries.assess(reach, here, body=body,
                                             materials=proof.materials).possible):
                raise ValueError("the demonstration does not apply here")
        self._where(kind, target)  # Resolve identifiers before spending time.
        search = c.traces._search(body, subject, method=method, senses=senses,
                                  examined=examined, context=context, spent=spent)
        location = self._where(kind, target)
        result = "unresolved"
        covered = location == here if reach is None else (
            location is not None and c.atlas.contains(area, location))
        local_trace = kind == "trace" and reach is None
        if kind == "trace" and target in search.found:
            result = "present"
        elif local_trace and (covered or not c.traces._perceptible(
                target, search.senses, search.context)):
            # No exclusion from a method that missed or could never reveal the mark.
            result = "unresolved"
        elif decisive:
            result = "present" if covered else "absent"
            c._receive(search.observer, subject, method, f"{extent} — {subject} {result}.")
        row = Survey(search, area, extent, kind, target, result, reach, basis)
        self._surveys.append(row)
        self._log("examine", body, subject, kind, target, extent, method, search.senses,
                  basis, decisive, search.examined, search.context, search.spent, area, reach)
        return row

    def findings(self, observer, subject=None):
        """Keeper view. Exclusions have an extent and date, never an indefinite effect."""
        observer = label(observer)
        return tuple(s for s in self._surveys if s.search.observer == observer
                     and (subject is None or s.search.subject == subject))

    def draw(self, paper, route, notes: Strip, *, index) -> Chart:
        """Attach the draughtsman's particular report to a fresh original edition."""
        paper, route = label(paper), label(route)
        c = self._session
        item = c.letters.edition(paper)
        reports = c.atlas.reports(item.author, route)
        if (not isinstance(notes, Strip) or paper in self._maps or item.previous is not None
                or c.letters.deliveries(paper) or c.now != item.issued.when
                or _count(index, zero=True) >= len(reports)):
            raise ValueError("attach an existing survey when first drawing the map")
        chart = Chart(item.author, paper, route, reports[index], notes, paper)
        self._maps[paper] = chart
        self._log("draw", paper, route, asdict(notes), index)
        return chart

    def copy(self, paper) -> Chart:
        """A faithful tracing carries the original observation, including its mistakes."""
        paper = label(paper)
        c = self._session
        item = c.letters.edition(paper)
        if (paper in self._maps or item.previous not in self._maps or item.correction
                or c.letters.deliveries(paper) or c.now != item.issued.when):
            raise ValueError("use a fresh copy of a mapped edition")
        parent = self.chart(item.previous)
        if item.author != parent.author and item.author not in c.letters.recipients(parent.key):
            raise ValueError("a rumour about the map cannot supply its actual lines")
        if item.statement != c.letters.edition(parent.key).statement:
            raise ValueError("record a changed survey on a new sheet")
        chart = Chart(item.author, paper, parent.route, parent.report, parent.notes, parent.original)
        self._maps[paper] = chart
        self._log("copy", paper)
        return chart

    def chart(self, paper) -> Chart:
        return self._maps[label(paper)]

    def read(self, paper, observer, reading, *, interpreted=None) -> Interpretation:
        """Use a delivered sheet. An optional interpretation can misstate conditions."""
        paper, observer, reading = map(label, (paper, observer, reading))
        c = self._session
        chart = self.chart(paper)
        c.people._active(observer)
        if observer not in c.letters.recipients(paper) and observer != chart.author:
            raise ValueError("the observer needs the contents of this particular map")
        conditions = chart.report.conditions if interpreted is None else interpreted
        if not isinstance(conditions, Conditions):
            raise TypeError("give the apparent conditions on the route")
        source = c.letters.edition(paper).source
        report = c.atlas._interpret(observer, chart.route, source, chart.report, conditions)
        c._receive(observer, c.letters.edition(paper).subject, source, reading)
        item = Interpretation(paper, observer, reading, report)
        self._readings.append(item)
        self._log("read", paper, observer, reading, conditions.closed, conditions.delay)
        return item

    def readings(self, observer):
        observer = label(observer)
        return tuple(i for i in self._readings if i.observer == observer)

    def _replay(self, event):
        match event:
            case ["describe", place, dict() as state, reason]:
                self.describe(place, Site(**state), reason=reason)
            case ["calibrate", d, kind, target, area, sense, evidence]:
                self.calibrate(d, kind=kind, target=target, area=area, sense=sense,
                               evidence=evidence)
            case ["examine", body, subject, kind, target, extent, method, senses, basis,
                  decisive, examined, context, spent, area, reach]:
                self.examine(body, subject, kind=kind, target=target, extent=extent,
                             method=method, senses=senses, basis=basis, decisive=decisive,
                             examined=examined, context=context, spent=_exact(spent),
                             area=area, reach=reach)
            case ["draw", paper, route, dict() as notes, index]:
                self.draw(paper, route, Strip(**notes), index=index)
            case ["copy", paper]:
                self.copy(paper)
            case ["read", paper, observer, reading, closed, delay]:
                self.read(paper, observer, reading, interpreted=Conditions(closed, _exact(delay)))
            case _:
                raise ValueError("unknown survey event")
