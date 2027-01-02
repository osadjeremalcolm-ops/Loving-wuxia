"""Paid cultivation outside a prescribed breakthrough course, including joint practice."""
from dataclasses import dataclass, replace
from fractions import Fraction as F

from .geography import label
from .method_refining import check_work, _check_window, route_since
from .path_guide import Tradition, tradition
from .power import STAGES
from .routes import minutes as duration
from .routines import Routine


@dataclass(frozen=True, slots=True)
class Discipline:
    path: str
    role: str
    rank: int
    stage: str
    evidence: str
    method: str
    since: F


@dataclass(frozen=True, slots=True)
class Link:
    bodies: tuple[str, str]
    people: tuple[str, str]
    agreement: str
    faculty: str
    ranks: tuple[int, int]


_ROLES = {"primary": F(1), "auxiliary": F(1, 2), "parallel": F(3, 4), "integrated": F(1)}


def _slot(c, body, method, role, rank):
    """Method switches may leave a previously bound text in a different role."""
    if method in c.pathcraft.active(body):
        for key, active_role, chapter, _ in c.pathcraft._running[body][1]:
            if key == method and active_role == role and rank <= chapter <= c.energy._rank(body):
                return chapter
    raise ValueError("activate the corresponding method in this role first")


def _unsealed_since(c, person, uses):
    """A free practice has no chapter to supply route_since's seal history."""
    since = 0
    for effect in c.progression._influences.values():
        if effect.kind != "seal" or effect.person != person or set(uses).isdisjoint(effect.functions):
            continue
        if c.progression._live(effect):
            raise ValueError("practice is sealed")
        end = effect.ended if effect.ended is not None else c.progression._until(effect)
        if end is not None:
            since = max(since, end)
    return since


class PathTraining:
    def design(self, name, *, exercise, development, vulnerability, family="Local tradition"):
        """A custom path is a way to practise. It supplies no free technique or rank."""
        school = Tradition(*map(label, (name, family, exercise, development, vulnerability)))
        key = school.name.casefold()
        if tradition(key) or key in self._traditions:
            raise ValueError("choose an original tradition or use its existing record")
        self._traditions[key] = school
        self._record(len(self._session._journal), "design", [name], exercise=exercise,
                     development=development, vulnerability=vulnerability, family=family)
        return school

    def discipline(self, body, path, *, role, rank, stage, evidence, method="", bridge=""):
        """Bind a demonstrated discipline to an optional, actually running chapter."""
        c = self._session
        body, path, evidence = map(label, (body, path, evidence))
        row = self._current(body)
        if (type(rank) is not int or not 0 <= rank <= row.rank or stage not in STAGES
                or role not in _ROLES or rank == 0 and stage != "early"):
            raise ValueError("keep the demonstrated discipline within current attainment")
        if method != "":
            method = label(method)
            _slot(c, body, method, role, rank)
        if role == "integrated" or role == "primary" and path != row.path:
            bridge = label(bridge)
        if path == row.path and role != "primary":
            raise ValueError("establish another primary before moving this discipline")
        if role == "primary" and path != row.path:
            old = self._studies.get((body, row.path))
            if old:
                self._studies[body, row.path] = replace(old, role="parallel", since=c.now)
            self._paths[body] = replace(row, path=path, evidence=evidence, since=c.now)
        result = Discipline(path, role, rank, stage, evidence, method, c.now)
        self._studies[body, path] = result
        self._record(len(c._journal), "discipline", [body, path], role=role, rank=rank, stage=stage,
                     evidence=evidence, method=method, bridge=bridge)
        return result

    def studies(self, body):
        self._current(body)
        return tuple(d for (b, _), d in self._studies.items() if b == body)

    def minimum(self, body, minutes, *, pool="stamina", path=""):
        """Price a free exercise per active hour at its demonstrated discipline."""
        row = self._current(body)
        span = duration(minutes, positive=True)
        d = self._studies.get((body, path or row.path))
        if path and path != row.path and not d:
            raise ValueError("establish this secondary discipline")
        hourly = 1
        if pool == "qi":
            rank = d.rank if d else row.rank
            hourly = self._session.energy.cost(body, "ordinary", rank=max(2, rank))
        return hourly * span / 60

    def _plan_work(self, body, course, path, span, pool, amount):
        c = self._session
        row = self._current(body)
        chosen = path or row.path
        d = self._studies.get((body, chosen))
        if not d and chosen != row.path:
            raise ValueError("establish this secondary discipline")
        if d and d.rank > row.rank:
            raise ValueError("the discipline lacks its demonstrated support")
        check_work(c, body, course, span)
        uses = tuple(dict.fromkeys(("practice", chosen)))
        since = max(row.since, c.endurance.usable_since(body, *uses), d.since if d else 0)
        rate = _ROLES[d.role] if d else F(1)
        independent = True
        support = c.development.support(body)
        method = d.method if d else ""
        if method:
            chapter = _slot(c, body, method, d.role, d.rank)
        elif chosen == row.path and body in c.pathcraft._running:
            if not support:
                raise ValueError("restore or release the unsupported primary practice")
            method, chapter = support.key, support.chapter
        if method:
            if support and method == support.key:
                rate *= support.efficiency
            # The next chapter's requirements only matter at a crossing.
            page = c.pathcraft.get(method).chapter(chapter)
            required = set(page.requires)
            for art in page.techniques:
                required.update(c.arts.ability(art).functions)
            since = max(since, route_since(c, body, method, chapter, uses),
                        *(c.progression.available_since(row.person, f) for f in sorted(required)))
            independent = required.issubset(c.progression.get(row.person).functions)
        else:
            since = max(since, _unsealed_since(c, row.person, uses))
        _check_window(c, body, span, since)
        if amount < self.minimum(body, span, pool=pool, path=chosen):
            raise ValueError("pay for the whole active interval")
        c.reserves.check(body, {pool: amount})
        return replace(row, path=chosen), rate, independent

    def _take(self, key, row, course, evidence, minutes, pool, amount, rate, faculty, independent):
        c = self._session
        c.training.record(course, row.path, spent=minutes, conditions=evidence,
                          retained=(faculty,) if faculty else ())
        c.reserves.spend(row.body, {pool: amount}, reason=evidence)
        result = self._time_credit(row, key, evidence, minutes, 3, faculty, independent, rate=rate)
        if faculty:
            self._learned[row.body, faculty] = row.rank, row.path, None
        return result

    def train(self, body, key, *, course, evidence, minutes, amount, pool="stamina",
              path="", faculty=""):
        """Close the current local interval. A payment is the cost of the named exercise."""
        c = self._session
        body, key, course, evidence, pool = map(label, (body, key, course, evidence, pool))
        faculty = label(faculty) if faculty != "" else ""
        path = label(path) if path != "" else ""
        amount, minutes = duration(amount, positive=True), duration(minutes, positive=True)
        source = "practice/" + key
        self.check_work(body, source)
        row, rate, independent = self._plan_work(body, course, path, minutes, pool, amount)
        if faculty and not independent:
            raise ValueError("repeat the exercise without borrowed support to retain a faculty")
        site = c.atlas.position(body)
        world = c.atlas.place(site).world
        start = len(c._journal)
        c.calendar.add(source, Routine(world, row.path, c.reading(world)-minutes, minutes,
                                      participants=(row.person,), place=site))
        result = self._take(source, row, course, evidence, minutes, pool, amount, rate, faculty, independent)
        self._record(start, "train", [body, key], course=course, evidence=evidence, minutes=str(minutes),
                     amount=str(amount), pool=pool, path=path, faculty=faculty)
        return result

    def invite(self, key, first, second, *, faculty):
        """Both participants must answer the exact request through Social before starting."""
        c = self._session
        names = tuple(c.people.owner(label(b)) for b in (first, second))
        agreement = "paired/" + label(key)
        c.social.propose(agreement, names[0], names, "Practise together · " + label(faculty))
        return agreement

    def pair(self, key, first, second, *, courses, minutes, amount, pools, faculty, evidence):
        c = self._session
        key, first, second, evidence, faculty = map(label, (key, first, second, evidence, faculty))
        minutes = duration(minutes, positive=True)
        payments = amount if isinstance(amount, (tuple, list)) else (amount, amount)
        if len(payments) != 2:
            raise ValueError("supply one cost for each partner")
        payments = tuple(duration(price, positive=True) for price in payments)
        source = "paired/" + key
        if (not isinstance(pools, (list, tuple)) or not isinstance(courses, (list, tuple))
                or len(pools) != 2 or len(courses) != 2):
            raise ValueError("choose a course and payment pool for each practitioner")
        pools, courses = tuple(map(label, pools)), tuple(map(label, courses))
        bodies = first, second
        parties = tuple(self.check_work(body, source).person for body in bodies)
        prop = c.social.proposal(source)
        site = c.atlas.position(first)
        if (parties != prop.participants or prop.terms != "Practise together · " + faculty
                or c.atlas.position(second) != site or not c.social.agreed(source)):
            raise ValueError("both partners must freely agree and train together")
        _check_window(c, first, minutes, max(a.when for a in c.social.answers(source)))
        plans = [self._plan_work(b, k, "", minutes, p, cost)
                 for b, k, p, cost in zip(bodies, courses, pools, payments)]
        if not all(independent for _, _, independent in plans):
            raise ValueError("both partners must demonstrate their part without borrowed support")
        world = c.atlas.place(site).world
        start = len(c._journal)
        c.calendar.add(source, Routine(world, faculty, c.reading(world)-minutes, minutes,
                                      place=site, participants=parties))
        for (row, rate, independent), course, pool, cost in zip(plans, courses, pools, payments):
            self._take(source, row, course, evidence, minutes, pool, cost, rate, "", independent)
        link = Link(bodies, parties, source, faculty, tuple(row.rank for row, _, _ in plans))
        self._partners[source] = link
        self._record(start, "pair", [key, first, second], courses=courses, minutes=str(minutes),
                     amount=list(map(str, payments)), pools=pools, faculty=faculty, evidence=evidence)
        return link

    def functions(self, body):
        """Only the actual bearer's practice can support an art. Joint arts need both minds."""
        c, row = self._session, self.get(body)
        if not row:
            return frozenset()
        present = set()
        for (b, name), (rank, path, native) in self._learned.items():
            if b != body or row.rank < rank or c.progression.sealed(row.person, path, name):
                continue
            if native:
                # A new organ can carry a remembered exercise only after it is demonstrated.
                current = c.instinct.profile(body)
                if (current.native.organ != native.organ or current.blocked
                        or c.instinct._blocked(body, row.person, native)):
                    continue
            try:
                c.endurance.require(body, *dict.fromkeys((path, name)))
            except ValueError:
                continue
            present.add(name)
        for link in self._partners.values():
            if body not in link.bodies or not c.social.agreed(link.agreement):
                continue
            try:
                for b, who, rank in zip(link.bodies, link.people, link.ranks):
                    friend = self.get(b)
                    if (not friend or friend.person != who or friend.rank < rank
                            or c.atlas.position(body) != c.atlas.position(b)
                            or c.progression.sealed(who, link.faculty, link.agreement)):
                        break
                    c.endurance.require(b, link.faculty)
                else:
                    present.add(link.faculty)
            except (KeyError, ValueError):
                continue
        return frozenset(present)
