"""Personal understanding. The keeper judges evidence, the journal protects its scope."""

from dataclasses import asdict, dataclass, replace
from fractions import Fraction

from .dao_scale import CONDITIONS, FAMILIES, FORMS, RELATIONS
from .dao_use import DaoUse, bounded
from .geography import _labels, label
from .rulings import Factor
from .cohorts import TALENT


@dataclass(frozen=True, slots=True)
class DaoAttainment:
    path: str
    stage: int = 0
    degree: int = 0
    intent: int = 0
    heart: int = 0
    soul: int = 0
    unity: int = 0
    authority: int = 0
    conviction: str = ""
    condition: str = "clear"
    demon: str = ""
    affinity: int = 0
    compatibility: int = 0
    sensitivity: int = 0
    pursuit: str = ""


@dataclass(frozen=True, slots=True)
class Discovery:
    when: Fraction
    attainment: DaoAttainment
    evidence: str
    inquiry: int | None = None


@dataclass(frozen=True, slots=True)
class Relation:
    first: str
    second: str
    kind: str
    context: str
    evidence: str


_LEVELS = dict(intent=9, heart=6, soul=6, unity=5, authority=9,
               sensitivity=3, affinity=3, compatibility=3)


def _check(record):
    bounded(record.stage, 12)
    bounded(record.degree, 4 if record.stage else 0, 1 if record.stage else 0)
    for key, limit in _LEVELS.items():
        bounded(getattr(record, key), limit, -3 if key == "compatibility" else 0)
    if record.condition not in CONDITIONS:
        raise ValueError("unknown condition of the Dao heart")
    if record.heart and not record.conviction:
        raise ValueError("name the practitioner's conviction")
    for word in (record.conviction, record.pursuit, record.demon):
        if word != "":
            label(word)


class DaoPractice(DaoUse):
    def __init__(self, session):
        super().__init__(session)
        self._history = {}
        self._by_person = {}
        self._known = {}
        self._taxonomy = {}
        self._links = {}
        self._inherited = set()

    def _log(self, method, *args, **options):
        self._session._journal.append(["dao", method, list(args), options])

    def classify(self, path, families, *, evidence, forms=()):
        path, evidence = label(path), label(evidence)
        dao = self._session.paths.get(path)
        families, forms = _labels(families), _labels(forms)
        if not families or set(families) - set(FAMILIES) or set(forms) - set(FORMS):
            raise ValueError("choose known families and forms for this interpretation")
        if "composite" in forms and len(dao.parents) < 2:
            raise ValueError("a composite path needs at least two recorded parent paths")
        self._taxonomy[path] = (families, forms)
        self._log("classify", path, families, forms=forms, evidence=evidence)

    def classification(self, path):
        return self._taxonomy.get(label(path), ((), ()))

    def relate(self, first, second, kind, *, context, evidence):
        a, b, kind, context, evidence = map(label, (first, second, kind, context, evidence))
        paths = self._session.paths
        paths.get(a)
        paths.get(b)
        if kind not in RELATIONS or a == b:
            raise ValueError("choose distinct paths and a recognised relationship")
        if kind == "descent" and a not in paths.lineage(b):
            raise ValueError("the recorded lineage does not support that descent")
        link = Relation(a, b, kind, context, evidence)
        self._links[a, b, context] = link
        self._log("relate", a, b, kind, context=context, evidence=evidence)
        return link

    def relation(self, first, second, *, context):
        result = self._links.get((first, second, context))
        if result is None:
            link = self._links.get((second, first, context))
            if link and link.kind in ("resonance", "overlap", "complementation",
                                      "opposition", "contradiction", "synthesis"):
                return link
        return result

    def resonance(self, person, path, other, *, context):
        link = self.relation(path, other, context=context)
        return bool(link and link.kind in ("resonance", "complementation", "generation",
                                           "synthesis") and all(
            self.stage(person, k) and self.level(person, k, "compatibility") >= 0
            and self.pressure(person, k) < 4 for k in (path, other)))

    def history(self, person, path):
        return tuple(self._history.get((person, path), ()))

    def records(self, person):
        return tuple(self._by_person.get(person, {}).values())

    def get(self, person, path):
        return self._history[label(person), label(path)][-1].attainment

    def stage(self, person, path):
        return self.level(person, path, "stage")

    def test(self, key, person, path, goal, *, focus, **terms):
        """Pose one uncertain question to the regular adjudicator. No automatic discovery."""
        c = self._session
        person, path, focus = map(label, (person, path, focus))
        c.people._active(person)
        c.paths.get(path)
        if focus not in ("notice", "interpret", "express", "conviction"):
            raise ValueError("choose the actual question under examination")
        if focus == "conviction":
            h = self.get(person, path)
            score = self.resolve(h)
        elif focus == "express":
            if self.pressure(person, path) >= 4:
                raise ValueError("the expression is suppressed")
            score = max(-2, self.level(person, path, "compatibility"))
        else:
            aptitude = "dao" if focus == "notice" else "comprehension"
            entries = c.roots.appraisals(person, aptitude)
            grades = tuple(k for k, _ in TALENT.shares)
            talent = entries[-1].potential.aptitude if entries else ""
            general = sum(grades.index(talent) >= n for n in (1, 3, 5)) if talent in grades else 0
            score = max(general, self.level(person, path,
                                             "sensitivity" if focus == "notice" else "affinity"))
        factor = Factor("attribute", score, f"{focus} · {c.paths.get(path).name}")
        return c.rulings.frame(key, person, goal, terms=(factor, *terms.pop("terms", ())), **terms)

    def level(self, person, path, kind):
        if kind not in _LEVELS and kind not in ("stage", "degree"):
            raise ValueError("unknown Dao development")
        history = self._history.get((person, path))
        return getattr(history[-1].attainment, kind) if history else 0

    def _record(self, person, state, evidence, inquiry=None):
        _check(state)
        proof = Discovery(self._session.now, state, label(evidence), inquiry)
        self._history.setdefault((person, state.path), []).append(proof)
        self._by_person.setdefault(person, {})[state.path] = state
        return state

    def establish(self, person, path, stage, *, evidence, degree=1, intent=0, heart=0,
                  soul=0, unity=0, authority=0, conviction="", condition="clear",
                  demon="", affinity=0, compatibility=0, sensitivity=0, pursuit=""):
        """Prior life or first awakening. Existing records can only change in play."""
        person, path, evidence = map(label, (person, path, evidence))
        self._session.people.person(person)
        self._session.paths.get(path)
        if (person, path) in self._history:
            raise ValueError("use advance or revise for a recorded practitioner")
        bounded(degree, 4)
        if stage == 0 and degree == 1:
            degree = 0
        state = DaoAttainment(path, stage, degree, intent, heart, soul, unity, authority,
                              conviction, condition, demon, affinity, compatibility,
                              sensitivity, pursuit)
        self._record(person, state, evidence)
        self._log("establish", person, **asdict(state), evidence=evidence)
        return state

    def advance(self, person, path, stage, *, degree=1, evidence, inquiry=None,
                pursuit=""):
        """Use a fresh demonstration. An exceptional discovery may span several degrees."""
        person, path, evidence = map(label, (person, path, evidence))
        self._session.people._active(person)
        findings = self._session.paths.history(person, path)
        if not findings:
            raise ValueError("record an observation and its finding first")
        index = len(findings) - 1 if inquiry is None else bounded(inquiry, len(findings)-1)
        fact = findings[index]
        prior = self.history(person, path)
        old = prior[-1].attainment if prior else DaoAttainment(path)
        state = replace(old, stage=stage, degree=degree, pursuit=pursuit)
        _check(state)
        if (stage, degree) <= (old.stage, old.degree):
            raise ValueError("a new understanding must go beyond the previous one")
        if fact.finding != "understood" and not (fact.finding == "partial" and stage == 1):
            raise ValueError("the finding does not demonstrate this understanding")
        for d in prior:
            if d.inquiry is None:
                continue
            previous = findings[d.inquiry]
            if index <= d.inquiry or replace(fact, when=previous.when) == previous:
                raise ValueError("use fresh evidence of transfer")
        self._record(person, state, evidence, index)
        self._log("advance", person, path, stage, degree=degree, evidence=evidence,
                  inquiry=index, pursuit=pursuit)
        return state

    def revise(self, person, path, *, evidence, **changes):
        """Attain, injure or restore a specific expression. Convictions remain authored."""
        person, path, evidence = map(label, (person, path, evidence))
        old = self.get(person, path)
        allowed = set(_LEVELS) | {"condition", "conviction", "demon", "pursuit"}
        if not changes or set(changes) - allowed:
            raise ValueError("use advance or forget for comprehension changes")
        state = replace(old, **changes)
        if state == old:
            raise ValueError("no change in expression")
        self._record(person, state, evidence)
        self._log("revise", person, path, evidence=evidence, **changes)
        return state

    def inherit(self, person, path, *, meaning, gift=None, memory=None):
        """Investigate one actual family transmission or carried recollection."""
        c = self._session
        person, path, meaning = map(label, (person, path, meaning))
        c.people._active(person)
        if (gift is None) == (memory is None):
            raise ValueError("identify one bloodline gift or one carried memory")
        if gift is not None:
            gift = label(gift)
            transmission = c.lineages.source(gift)
            if not any(member.person == person and member.key == gift
                       and member.state == "expressed"
                       for member in c.lineages.bloodline(transmission.source)):
                raise ValueError("the descendant must actually express this gift")
            origin = transmission.ancestor
            observation = c.gifts.get(gift).name
            conditions = f"Bloodline · {transmission.source} · {gift}"
        else:
            memories = c.souls.recollections(person)
            carried = memories[bounded(memory, len(memories) - 1)]
            origin, observation = carried.origin, carried.statement
            conditions = f"Recollection · {carried.safeguard} · {carried.subject}"
        key = person, path, gift, memory
        if key in self._inherited or not self.stage(origin, path):
            raise ValueError("identify new evidence from a prior practitioner of this path")
        start = len(c._journal)
        clue = c.paths.examine(person, path, observation, interpretation=meaning,
                               conditions=conditions)
        self._inherited.add(key)
        del c._journal[start:]
        self._log("inherit", person, path, meaning=meaning, gift=gift, memory=memory)
        return clue

    def forget(self, person, path, stage, *, degree, evidence):
        """Actual loss of knowledge. Ordinary cultivation regression never calls this."""
        person, path, evidence = map(label, (person, path, evidence))
        old = self.get(person, path)
        state = replace(old, stage=stage, degree=degree)
        _check(state)
        if (stage, degree) >= (old.stage, old.degree):
            raise ValueError("name the lower surviving degree")
        self._record(person, state, evidence)
        self._log("forget", person, path, stage, degree=degree, evidence=evidence)
        return state

    def disclose(self, person, path, *, evidence):
        """Freeze only the last recognised state. Later hidden changes stay private."""
        person, path, evidence = map(label, (person, path, evidence))
        self._known[person, path] = self.get(person, path)
        self._log("disclose", person, path, evidence=evidence)

    def visible(self, person):
        return tuple(state for (who, _), state in self._known.items() if who == person)

    def _replay(self, event):
        match event:
            case [str() as action, list() as args, dict() as options] if action in (
                    "classify", "relate", "establish", "advance", "revise", "forget", "inherit",
                    "disclose", "bind", "develop", "disable", "suppress", "dismiss", "scar", "heal"):
                getattr(self, action)(*args, **options)
            case _:
                raise ValueError("invalid Dao event")
