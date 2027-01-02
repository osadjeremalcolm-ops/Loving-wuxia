"""XL. One minor-stage record per living practitioner, shared by humans and beasts.

The journal stores evidence, not snapshots of calculated bonuses. Work is settled
by its owner. Only a review confirms a stage. Progression still owns every rank.
"""
from dataclasses import dataclass, replace
from fractions import Fraction as F

from .geography import label
from .lifetime_scale import YEAR, life_scale
from .path_training import PathTraining
from .path_guide import milestones, tradition
from .power import STAGES
from .routes import minutes as duration
from .rulings import Factor, _normal
from .turn_checks import Attempt

_ORDER = tuple(STAGES)
# At entry, Early, Middle, Late and Peak. Density is already included in capacity.
_PROFILES = ((55, 80, 90), (75, 90, 95), (100, 100, 100), (140, 115, 110), (200, 130, 125))
_STARTS = ((0, 0, 0), (0, 0, 0), (10, 10, 5), (24, 24, 12), (36, 36, 18))
_THRESHOLDS = (0, 0, 25, 60, 90, 100)
_AXES = ('force', 'guard', 'spirit', 'speed', 'reaction')
_CAPS = (40, 40, 20)


def _int(value, low, high):
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f"choose a whole number between {low} and {high}")
    return value


@dataclass(frozen=True, slots=True)
class Practice:
    body: str
    person: str
    rank: int
    stage: str
    path: str
    refinement: F
    achievement: int
    integration: int
    aptitude: int
    evidence: str
    since: F
    obstacle: str = ""
    waiver: str = ""

    @property
    def progress(self):
        return self.refinement + self.achievement + self.integration

    @property
    def ready(self):
        return self.rank < 30 and not self.obstacle and (
            self.rank == 0 or bool(self.waiver) or self.stage == "peak" and self.progress == 100)

    @property
    def question(self):
        if not self.rank:
            return milestones(1).early
        tests = milestones(self.rank)
        i = _ORDER.index(self.stage)
        return getattr(tests, _ORDER[i+1] if i < 4 else "crossing")

    @property
    def next_mark(self):
        return _THRESHOLDS[_ORDER.index(self.stage)+1]


@dataclass(frozen=True, slots=True)
class Contribution:
    source: str
    body: str
    path: str
    rank: int
    minutes: F
    refinement: F
    achievement: int
    integration: int
    evidence: str
    retained: str
    independent: bool
    when: F


@dataclass(frozen=True, slots=True)
class Review:
    before: str
    outcome: str
    after: str
    evidence: str
    face: int | None
    when: F


class PracticeJournal:
    """Keep new actions out of the old NPC exercise event family."""
    def __init__(self, owner):
        self.owner = owner

    def _replay(self, details):
        match details:
            case [str() as op, list() as args, dict() as options] if op in (
                    "begin", "demonstrate", "review", "exception", "discipline", "refinement",
                    "foundation", "train", "work", "obstruction", "design", "pair"):
                if op == "work":
                    options['minutes'] = F(options['minutes'])
                if op in ("train", "pair"):
                    options['minutes'] = F(options['minutes'])
                    options['amount'] = (tuple(map(F, options['amount'])) if op == 'pair'
                                         else F(options['amount']))
                getattr(self.owner, op)(*args, **options)
            case _:
                raise ValueError("unknown internal practice")


class InternalPractice(PathTraining):
    def _init_practice(self):
        self.journal = PracticeJournal(self)
        self._paths = {}
        self._studies = {}
        self._learned = {}
        self._partners = {}
        self._contributions = {}
        self._reviews = {}
        self._faculties = {}
        self._foundations = {}
        self._traditions = {}

    def _record(self, start, op, args, **options):
        self._session._journal[start:] = [["internal", op, list(args), options]]

    def get(self, body):
        """An unassessed body keeps the earlier measured campaign rules."""
        row = self._paths.get(body)
        if row and self._session.people._owners.get(body) == row.person:
            return row

    def _current(self, body):
        row = self.get(label(body))
        if not row or self._session.people.experience(row.person).state == "ended":
            raise ValueError("establish this living practitioner's path first")
        return row

    def _detach(self, body):
        """A separated vessel needs its own evidence. The old mind keeps its work log."""
        for records in (self._paths, self._faculties, self._foundations, self._reviews):
            records.pop(body, None)
        for records in (self._studies, self._learned):
            for key in tuple(records):
                if key[0] == body:
                    del records[key]
        for key, link in tuple(self._partners.items()):
            if body in link.bodies:
                del self._partners[key]

    def _install(self, row):
        self._paths[row.body] = row
        c = self._session
        if c.energy.tracked(row.body):
            cfg = c.energy._bodies[row.body][0]
            c.energy._resize(row.body, cfg, c.energy._rank(row.body), row.evidence)

    def begin(self, body, *, path, evidence, stage="early", refinement=None, achievement=None,
              integration=None, aptitude=100):
        """Establish a GM-supported history. Subsequent gains require work or proof."""
        c = self._session
        body, path, evidence, stage = map(label, (body, path, evidence, stage))
        owner = c.people.owner(body)
        rank = c.energy._rank(body)
        if (body in self._paths or c.people.experience(owner).state == "ended"
                or stage not in _ORDER or (rank == 0 and stage != "early")):
            raise ValueError("establish one supported starting stage per body")
        i = _ORDER.index(stage)
        values = tuple(_int(n if n is not None else base, 0, cap)
                       for n, base, cap in zip((refinement, achievement, integration), _STARTS[i], _CAPS))
        if sum(values) < _THRESHOLDS[i]:
            raise ValueError("the established stage needs the corresponding history")
        aptitude = _int(aptitude, 80, 200)
        row = Practice(body, owner, rank, stage, path, F(values[0]), *values[1:], aptitude, evidence, c.now)
        start = len(c._journal)
        self._install(row)
        self._record(start, "begin", [body], path=path, evidence=evidence, stage=stage,
                     refinement=refinement, achievement=achievement, integration=integration,
                     aptitude=aptitude)
        return row

    def _on_rank(self, person, old, after):
        if old.rank == after.rank:
            return
        c = self._session
        for body, row in tuple(self._paths.items()):
            if row.person != person or not self.get(body):
                continue
            rank = c.incarnations.rank(body, after.rank)
            if rank == row.rank:
                continue
            self._paths[body] = replace(row, rank=rank, stage="newly advanced" if rank else "early",
                                        refinement=F(), achievement=0, integration=0, obstacle="", waiver="",
                                        evidence=after.reason, since=c.now)
            self._faculties.pop(body, None)
            self._foundations.pop(body, None)

    def _config(self, body, base):
        row = self.get(body)
        if not row or row.rank < 2:
            return base
        cap, outlet, density = _PROFILES[_ORDER.index(row.stage)]
        result = replace(base, dantian=base.dantian * F(cap, density),
                         density=base.density * F(density, 100), output=base.output * F(outlet, 100),
                         circulation=base.circulation * F(outlet, 100))
        if body in self._foundations:
            _, gain, loss, _ = self._foundations[body]
            result = replace(result, **{gain: getattr(result, gain) * F(11, 10),
                                       loss: getattr(result, loss) * F(9, 10)})
        return result

    def check_work(self, body, source):
        row = self._current(body)
        if (row.person, label(source)) in self._contributions:
            raise ValueError("this contribution has already settled")
        return row

    def contributions(self, body):
        who = self._current(body).person
        return tuple(w for (person, _), w in self._contributions.items() if person == who)

    def _credit(self, row, source, evidence, minutes, refinement, achievement, integration,
                retained="", independent=True):
        f, a, i = (min(cap-old, n) for cap, old, n in zip(_CAPS,
                   (row.refinement, row.achievement, row.integration),
                   (refinement, achievement, integration)))
        result = Contribution(source, row.body, row.path, row.rank, F(minutes), F(f), a, i, evidence,
                              retained, independent, self._session.now)
        self._contributions[row.person, source] = result
        self._paths[row.body] = replace(self._paths[row.body], refinement=row.refinement+f,
                                        achievement=row.achievement+a, integration=row.integration+i)
        return result

    def _time_credit(self, row, source, evidence, minutes, quality, faculty, independent,
                     *, rate=1):
        # Four hours of deliberate work per local day in a reference history.
        # Keep exact tiny gains even for a season in an ancient heaven.
        n = row.rank
        years = (life_scale(n+1).attainment.practitioner - life_scale(n).attainment.practitioner
                 if 0 < n < 30 else 1 if n == 0 else life_scale(30).attainment.practitioner)
        productive = minutes * F(row.aptitude, 100) * rate * F(7 + quality, 10)
        gain = 40 * productive / F(years * YEAR, 6)
        if not independent:
            gain /= 2
        return self._credit(row, source, evidence, minutes, gain, 0, 0,
                            faculty if independent else "", independent)

    def work(self, body, source, *, evidence, minutes, quality=1, faculty="", independent=True):
        """Settle an actual finished job or beast activity. No arbitrary time grants."""
        c = self._session
        body, source, evidence = map(label, (body, source, evidence))
        row = self.check_work(body, source)
        minutes = duration(minutes, "active work", positive=True)
        quality = _int(quality, 0, 5)
        if type(independent) is not bool:
            raise ValueError("specify whose control was demonstrated")
        if faculty != "":
            faculty = label(faculty)
        if source.startswith("job/"):
            owner = c.flames
        elif source.startswith("beast/"):
            owner = c.instinct
        else:
            raise ValueError("use a completed job, native practice or a training course")
        owner.verify(body, source, minutes, quality, faculty, independent)
        result = self._time_credit(row, source, evidence, minutes, quality, faculty, independent)
        if faculty and independent:
            native = c.instinct.profile(body).native if owner is c.instinct else None
            self._learned[body, faculty] = row.rank, row.path, native
        self._record(len(c._journal), "work", [body, source], evidence=evidence, minutes=str(minutes),
                     quality=quality, faculty=faculty, independent=independent)
        return result

    def demonstrate(self, body, source, *, evidence, achievement=0, integration=0,
                    independent=True, dependency="", refinement=0):
        """Keeper judgement of a particular durable change, including exceptional histories.

        The source identifies the event. A second observation can interpret a paid job,
        but cannot award that job's time or materials a second time.
        """
        c = self._session
        body, source, evidence = map(label, (body, source, evidence))
        source_key = "proof/" + source
        row = self.check_work(body, source_key)
        if type(independent) is not bool or (not independent and not dependency):
            raise ValueError("a loan proves no change. Identify a lasting integration")
        if dependency != "":
            dependency = label(dependency)
            if independent:
                raise ValueError("the relationship is part of this proof")
        scores = tuple(_int(v, 0, cap) for v, cap in zip((refinement, achievement, integration), _CAPS))
        if not any(scores) or any(_normal(w.evidence) == _normal(evidence)
                                  for w in self.contributions(body) if w.source.startswith("proof/")):
            raise ValueError("describe a new retained change")
        result = self._credit(row, source_key, evidence, 0, *scores, dependency or evidence, independent)
        self._record(len(c._journal), "demonstrate", [body, source], evidence=evidence,
                     refinement=refinement, achievement=achievement, integration=integration,
                     independent=independent, dependency=dependency)
        return result

    def obstruction(self, body, *, cause, remedy, evidence):
        """Set a particular unmet condition. Clearing it requires new evidence."""
        row = self._current(body)
        remedy, evidence = label(remedy), label(evidence)
        if cause not in ("accumulation", "physical", "spiritual", "comprehension", "method",
                         "integration", "cleared"):
            raise ValueError("identify the limiting faculty or clear an existing obstruction")
        if cause == "cleared" and (not row.obstacle or _normal(evidence) == _normal(row.evidence)):
            raise ValueError("explain what has changed since this obstruction arose")
        block = "" if cause == "cleared" else f"{cause} · {remedy}"
        self._paths[body] = replace(row, obstacle=block, evidence=evidence)
        self._record(len(self._session._journal), "obstruction", [body], cause=cause,
                     remedy=remedy, evidence=evidence)
        return self.get(body)

    def review(self, body, *, evidence, uncertain=False, face=None, circumstances=0,
               reason="", changed="", held=True):
        """Confirm a repeatable feat or settle a genuinely disputed one on the existing d20."""
        c = self._session
        body, evidence = label(body), label(evidence)
        row = self._current(body)
        i = _ORDER.index(row.stage)
        if not row.rank or i == 4 or row.progress < row.next_mark or row.obstacle:
            raise ValueError("meet the next internal test and resolve its obstruction first")
        if type(uncertain) is not bool or type(held) is not bool:
            raise ValueError("state whether this result is in doubt")
        if (not uncertain and (face is not None or circumstances or reason)
                or uncertain and not held or i == 0 and uncertain):
            raise ValueError("settle entry from evidence. Only uncertain advancement uses dice")
        if any(_normal(t.evidence) == _normal(evidence) for t in self._reviews.get(body, ())):
            raise ValueError("record a distinct demonstration")
        if c.progression.sealed(row.person, "practice", row.path):
            raise ValueError("restore access to this practice")
        c.endurance.require(body, "practice", row.path)
        start = len(c._journal)
        target = _ORDER[i+1]
        goal = f"Minor stage · {body} · {len(c.progression.history(row.person))} · {target}"
        prev = c.rulings._last.get((row.person, _normal(goal)))
        retry = dict(follows=prev, changed=label(changed) if prev else None)
        if changed and not prev:
            raise ValueError("a first review has no prior obstacle")
        if uncertain:
            terms = [Factor("preparation", min(3, row.integration // 6), "Integrated under strain")]
            if circumstances or reason:
                terms.append(Factor("circumstances", circumstances, label(reason)))
            action = Attempt(goal, evidence, scale=row.question, stake=row.path,
                             danger=milestones(row.rank).danger, obstacle="Maintain the demonstrated change",
                             failure="The change collapses under pressure.",
                             partial="The first response holds. Recovery needs another trial.",
                             terms=tuple(terms), difficulty=10+2*i, **retry)
        else:
            action = Attempt(goal, evidence, basis=row.question, possible=held, **retry)
        event = f"minor/{row.person}/{body}/{len(self._reviews.get(body, ()))}"
        _, outcome, die = action.finish(c, body, event, action.bind(c, body), face=face)
        stage = target if outcome == "success" else row.stage
        result = Review(row.stage, outcome, stage, evidence, die, c.now)
        self._reviews.setdefault(body, []).append(result)
        if stage != row.stage:
            self._install(replace(row, stage=stage, evidence=evidence))
        self._record(start, "review", [body], evidence=evidence, uncertain=uncertain, face=die,
                     circumstances=circumstances, reason=reason, changed=changed, held=held)
        return result

    def reviews(self, body):
        return tuple(self._reviews.get(label(body), ()))

    def exception(self, body, *, feat, reason):
        """An alternative demonstration replaces ordinary preparation, never the crossing."""
        row = self._current(body)
        feat, reason = label(feat), label(reason)
        if row.rank in (0, 30) or row.obstacle or row.ready:
            raise ValueError("only a missing ordinary preparation can be superseded")
        self._paths[body] = replace(row, waiver=f"{feat} · {reason}")
        self._record(len(self._session._journal), "exception", [body], feat=feat, reason=reason)

    def _check_ascent(self, person):
        # Major attainment belongs to the mind. A lesser vessel may lag behind it.
        row = self.get(person)
        if row and not row.ready:
            raise ValueError(row.obstacle or "review Peak and its remaining work or document an exceptional feat")

    def refinement(self, body, faculty, stage, *, evidence):
        """Assess bodily and spiritual development separately. A precise measurement takes priority."""
        row = self._current(body)
        faculty, stage, evidence = map(label, (faculty, stage, evidence))
        if not row.rank or faculty not in _AXES or stage not in STAGES:
            raise ValueError("choose force, guard, spirit, speed or reaction and a minor stage")
        self._faculties.setdefault(body, {})[faculty] = stage, evidence
        self._record(len(self._session._journal), "refinement", [body, faculty, stage], evidence=evidence)

    def _combat(self, body, base, measured):
        row = self.get(body)
        values = {}
        for key in _AXES:
            if key in measured:
                continue
            stage = self._faculties.get(body, {}).get(key, (row.stage,))[0]
            n = max(0, _ORDER.index(stage)-1)
            if key == "speed":
                values[key] = min(F(10**9 * 5, 18), base.speed * F(10+n, 10))
            elif key == "reaction":
                values['reaction_us'] = base.reaction_us * F(10, 10+n)
            else:
                values[key] = getattr(base, key) + (0, 1, 1, 2)[n]
        return replace(base, **values, notes=base.notes+(f"{row.path} · {row.stage}",))

    def foundation(self, body, name, *, gain, loss, evidence):
        """One demonstrated asymmetric property. A replacement retires the earlier advantage."""
        c = self._session
        row = self._current(body)
        name, evidence = label(name), label(evidence)
        axes = {"output", "circulation", "control", "renewal", "absorption"}
        if (gain == loss or gain not in axes or loss not in axes or row.rank < 2
                or row.integration < 15 or not c.energy.tracked(body)):
            raise ValueError("an exceptional foundation needs integration and distinct benefit and burden")
        start = len(c._journal)
        self._foundations[body] = name, gain, loss, evidence
        self._install(row)
        self._record(start, "foundation", [body, name], gain=gain, loss=loss, evidence=evidence)
        return self._foundations[body]

    def depth(self, body):
        row = self._current(body)
        if row.body in self._foundations:
            return "exceptional"
        if row.obstacle and row.obstacle.startswith("physical"):
            return "flawed"
        return ("ordinary", "solid", "profound", "perfect")[sum(
            row.integration >= t for t in (5, 12, 20))]

    def panel(self, body):
        row = self.get(body)
        if row:
            yield "Path", row.path
            if row.rank:
                yield "Within realm", row.stage.capitalize()
                yield "Foundation", self.depth(body).capitalize()
            if row.obstacle:
                yield "Obstacle", row.obstacle
            elif row.rank < 30 or row.stage != "peak":
                if body in self._session.instinct._native and row.rank < 2:
                    organ = self._session.instinct.profile(body).native.organ
                    aim = ("Keep the improvement after leaving the source.",
                           "Repeat the change through a new movement.",
                           "Hold steady under a changing load.",
                           "Recover and repeat under pressure.",
                           "Send and return a deliberate pulse.")
                    yield "Next test", f"{organ.capitalize()} · {aim[_ORDER.index(row.stage) if row.rank else 0]}"
                else:
                    yield "Next test", row.question

    def example(self, body):
        """One alternative for the next major crossing, tailored to species or path."""
        from .realm_examples import examples
        row = self._current(body)
        if row.rank == 30:
            return None
        options = examples(row.rank + 1)
        beasts = self._session.beasts
        if row.path == "A beast’s own cultivation" and row.person in beasts._lives:
            species = beasts.get(row.person).species.casefold()
            for candidate in options:
                if candidate.wild and species in candidate.practitioner.casefold():
                    return candidate
        return next((e for e in options if e.path.casefold() == row.path.casefold()), None)

    def brief(self, body):
        row = self.get(body)
        if not row:
            return
        for name, value in self.panel(body):
            yield f"{name} · {value}"
        if row.rank:
            hundredths = int(row.progress * 100)
            refined = int(row.refinement * 100)
            yield (f"Readiness · {hundredths // 100}.{hundredths % 100:02d}% · "
                   f"{refined // 100}.{refined % 100:02d}/40 refinement · {row.achievement}/40 achievement · "
                   f"{row.integration}/20 integration")
        yield "Last assessment · " + row.evidence
        for d in self.studies(body):
            yield f"{d.role} · {d.path} · {d.rank} {d.stage} · {d.evidence}"
        if row.waiver:
            yield "Exceptional route · " + row.waiver
        if candidate := self.example(body):
            yield f"Crossing example · {candidate.practitioner} · {candidate.feat}"
        school = self._traditions.get(row.path.casefold()) or tradition(row.path)
        if school:
            yield "Exercise · " + school.exercise
            yield "Development · " + school.development
            yield "Counter · " + school.vulnerability
        for name, (stage, why) in self._faculties.get(body, {}).items():
            yield f"{name} · {stage} · {why}"
        if body in self._foundations:
            name, gain, loss, why = self._foundations[body]
            yield f"{name} · +10% {gain} / −10% {loss} · {why}"

    def _session_credit(self, body, course, *, held, rate=1):
        """Called by the paid turn/refining owner. Its replay owns this observation."""
        row = self.get(body)
        if row:
            c = self._session
            entries = c.training.history(course)
            paid = entries[-1]
            source = f"sitting/{course}/{len(entries)}"
            if (row.person, source) not in self._contributions:
                self._time_credit(row, source, paid.conditions, paid.spent, 3 if held else 1, "",
                                  held, rate=rate)
