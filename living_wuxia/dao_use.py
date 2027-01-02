"""Live Dao expressions. No prospective payment or second combat engine."""

from dataclasses import asdict, dataclass

from .dao_scale import HASTE, SAVING
from .geography import _labels, label


def bounded(number, maximum, minimum=0):
    if type(number) is not int or not minimum <= number <= maximum:
        raise ValueError(f"expected a whole number from {minimum} to {maximum}")
    return number


@dataclass(frozen=True, slots=True)
class DaoProfile:
    path: str = ""
    stage: int = 0
    intent: int = 0
    unity: int = 0
    saving: int = 0
    haste: int = 0
    heart: int = 0
    strike: int = 0
    guard: int = 0
    repair: int = 0
    scar: bool = False
    pressure: int = 0


@dataclass(frozen=True, slots=True)
class Application:
    path: str
    stage: int = 0
    intent: int = 0
    unity: int = 0
    heart: int = 0
    soul: int = 0
    authority: int = 0
    scar: bool = False
    strike: int = 0
    guard: int = 0
    repair: int = 0
    refine: bool = True
    properties: tuple[str, ...] = ()
    law: str = ""
    partner: str = ""
    context: str = ""
    minimums: tuple[tuple[str, int], ...] = ()


@dataclass(frozen=True, slots=True)
class Property:
    """Acquired features stay on a body. A soul function follows the individual."""
    path: str
    name: str
    kind: str
    degree: int
    effect: str
    body: str
    art: str
    working: str
    trait: str
    sense: str
    strike: int
    guard: int
    repair: int


@dataclass(frozen=True, slots=True)
class Pressure:
    source: str
    victim: str
    path: str
    working: str
    depth: int
    evidence: str


_EMPTY = DaoProfile()


class DaoUse:
    def __init__(self, session):
        self._session = session
        self._bindings = {}
        self._properties = {}
        self._disabled = set()
        self._suppression = {}
        self._scars = {}

    def bind(self, art, path, *, evidence, stage=0, intent=0, unity=0, heart=0,
             soul=0, authority=0, scar=False, strike=0, guard=0, repair=0,
             refine=True, properties=(), law="", partner="", context="", minimums=()):
        """Describe *one* actual application. Never change an already bound school form."""
        art, path, evidence = map(label, (art, path, evidence))
        c = self._session
        ability = c.arts.ability(art)
        c.paths.get(path)
        if art in self._bindings or ability.path and ability.path != path:
            raise ValueError("give a changed teaching a new art")
        for amount, limit in ((stage, 12), (intent, 9), (unity, 5), (heart, 6),
                              (soul, 6), (authority, 9), (strike, 2), (guard, 2), (repair, 2)):
            bounded(amount, limit)
        if type(scar) is not bool or type(refine) is not bool:
            raise TypeError("choose whether the form scars or admits refinement")
        if context != "":
            context = label(context)
        if partner != "":
            partner, context = label(partner), label(context)
            if partner == path:
                raise ValueError("a combined art needs distinct paths")
            c.paths.get(partner)
        if law != "":
            law = label(law)
        grades = tuple((label(name), bounded(n, 6, 1)) for name, n in minimums)
        app = Application(path, stage, intent, unity, heart, soul, authority, scar,
                          strike, guard, repair, refine, _labels(properties), law, partner, context,
                          grades)
        self._bindings[art] = app
        self._log("bind", art, evidence=evidence, **asdict(app))
        return app

    def application(self, art):
        if not art:
            return None
        if art in self._bindings:
            return self._bindings[art]
        try:
            path = self._session.arts.ability(art).path
        except KeyError:  # A martial practice need not be a supernatural ability.
            return None
        return Application(path) if path else None

    def develop(self, body, path, name, *, kind, effect, evidence, degree=1, art="",
                working="", trait="", sense="", strike=0, guard=0, repair=0):
        """Body, soul, manifested and passive functions. Reactors use an actual learned art."""
        body, path, name, kind, effect, evidence = map(
            label, (body, path, name, kind, effect, evidence))
        c = self._session
        who = c.people.owner(body)
        record = self.get(who, path)
        if kind not in ("embodiment", "soul", "manifestation", "innate", "reactive",
                        "sustained", "conditional"):
            raise ValueError("choose a supported form of expression")
        bounded(degree, 6 if kind == "soul" else 5, 1)
        for amount in (strike, guard, repair):
            bounded(amount, 2)
        if kind == "soul" and record.soul < degree:
            raise ValueError("establish the supporting soul first")
        if (kind == "reactive" and not art) or (kind in ("manifestation", "sustained") and not working):
            raise ValueError("name the responding art or supporting manifestation")
        if kind == "conditional" and not (art or working):
            raise ValueError("identify the triggering application or supporting working")
        if art != "":
            art = label(art)
            if art not in c.arts.repertoire(who):
                raise ValueError("the property requires a learned application")
            if kind == "reactive" and c.arts.ability(art).action != "protect":
                raise ValueError("reactive protection requires a protective art")
        if working != "":
            working = label(working)
            source = c.arts.get(working)
            source_app = self.application(source.ability)
            if (source.body != body or not c.arts.active(working)
                    or not source_app or source_app.path != path):
                raise ValueError("the manifestation needs its own live working")
        trait = label(trait) if trait != "" else ""
        sense = label(sense) if sense != "" else ""
        item = Property(path, name, kind, degree, effect, "" if kind == "soul" else body,
                        art, working, trait, sense, strike, guard, repair)
        key = who, path, name, item.body
        prior = self._properties.get(key)
        if prior and (prior.kind != kind or prior.degree > degree or item == prior):
            raise ValueError("show how the existing function developed")
        self._properties[key] = item
        self._log("develop", body, path, name, kind=kind, effect=effect, evidence=evidence,
                  degree=degree, art=art, working=working, trait=trait, sense=sense,
                  strike=strike, guard=guard, repair=repair)
        return item

    def disable(self, body, path, name, *, evidence, disabled=True):
        body, path, name, evidence = map(label, (body, path, name, evidence))
        who = self._session.people.owner(body)
        key = who, path, name, body
        if key not in self._properties:
            key = who, path, name, ""
        if key not in self._properties or type(disabled) is not bool or (key in self._disabled) == disabled:
            raise ValueError("identify an expression whose state changed")
        if disabled:
            self._disabled.add(key)
        else:
            self._disabled.remove(key)
        self._log("disable", body, path, name, disabled=disabled, evidence=evidence)

    def properties(self, body, art=None):
        if not self._properties:
            return ()
        c = self._session
        owner = c.people.owner(body)
        return tuple(item for key, item in self._properties.items()
                     if key[0] == owner and key not in self._disabled
                     and (not item.body or item.body == body)
                     and (not item.art or item.art == art and art in c.arts.repertoire(owner))
                     and (item.kind != "soul" or self.level(owner, item.path, "soul") >= item.degree)
                     and (not item.working or self._supported(body, item.working))
                     and self.pressure(owner, item.path) < 4)

    def traits(self, body, art=None):
        return set(self._session.people.body(body).traits).union(
            p.trait for p in self.properties(body, art) if p.trait)

    def senses(self, body, art=None):
        return set(self._session.people.body(body).senses).union(
            p.sense for p in self.properties(body, art) if p.sense)

    def _supported(self, body, working):
        c = self._session
        if not c.arts.active(working):
            return False
        w = c.arts.get(working)
        return (w.person == c.people.owner(body)
                and working in c.arts.in_force(c.atlas.position(body)))

    def permits(self, work):
        """Interference can suspend an existing local influence without undoing its cost."""
        if not self._history:
            return True
        app = self.application(work.ability)
        if not app:
            return True
        return (self.pressure(work.person, app.path) < 4 and
                (not app.partner or self.resonance(work.person, app.path, app.partner,
                                                   context=app.context)))

    def suppress(self, working, body, path, depth, *, evidence):
        """The GM resolves the clash. Interference lasts only under the source working."""
        working, body, path, evidence = map(label, (working, body, path, evidence))
        bounded(depth, 5)
        c = self._session
        target = c.people.owner(body)
        self.get(target, path)
        w = c.arts.get(working)
        key = working, body, path
        if depth:
            app = self.application(w.ability)
            if not app or not self.stage(w.person, app.path) or w.person == target:
                raise ValueError("identify the opposing Dao expression")
            if working not in c.arts.in_force(c.atlas.position(body)):
                raise ValueError("the target is beyond the working")
            if depth == 5 and self.level(w.person, app.path, "authority") < 1:
                raise ValueError("domination needs authority")
            self._suppression[key] = Pressure(w.person, body, path, working, depth, evidence)
        elif key in self._suppression:
            del self._suppression[key]
        else:
            raise ValueError("no such suppression to lift")
        self._log("suppress", working, body, path, depth, evidence=evidence)

    def _sealed(self, person, path):
        try:
            return bool(path and self._session.progression.sealed(person, path))
        except KeyError:
            return False  # A mortal may have no cultivation record.

    def pressure(self, person, path):
        c = self._session
        if self._sealed(person, path):
            return 4
        result = 0
        for mark in self._suppression.values():
            if mark.path != path or not c.arts.active(mark.working):
                continue
            w = c.arts.get(mark.working)
            source = self.application(w.ability)
            if not self.stage(w.person, source.path) or self._sealed(w.person, source.path):
                continue
            try:
                if c.people.owner(mark.victim) != person:
                    continue
                site = c.atlas.position(mark.victim)
            except KeyError:
                continue
            a = c.arts.ability(w.ability)
            if site == w.place or (a.area and c.atlas.contains(w.place, site)):
                result = max(result, mark.depth)
        return result

    def dismiss(self, working, seized, *, evidence):
        """At domination, dismiss one contested manifestation. Its source is never learnt."""
        c = self._session
        working, seized, evidence = map(label, (working, seized, evidence))
        target = c.arts.get(seized)
        app = self.application(target.ability)
        controller = c.arts.get(working)
        if (not app or not c.arts.active(seized)
                or not self._supported(controller.body, working)):
            raise ValueError("choose a live contested Dao expression")
        mark = self._suppression.get((working, target.body, app.path))
        origin = self.application(controller.ability)
        if (not mark or mark.depth != 5 or self.pressure(target.person, app.path) != 5
                or self.level(controller.person, origin.path, "authority") < 1
                or working not in c.arts.in_force(target.place)):
            raise ValueError("only domination at the contested site can dismiss an expression")
        c.arts._finish(seized, evidence)
        self._log("dismiss", working, seized, evidence=evidence)

    def scar(self, person, path, *, wound, evidence, severity=1):
        person, path, wound, evidence = map(label, (person, path, wound, evidence))
        c = self._session
        c.paths.get(path)
        bounded(severity, 3, 1)
        if not any(wound in c.endurance.active(link.body) for link in c.people.mind(person).bodies):
            raise ValueError("identify a real wound")
        if (person, wound) in self._scars:
            raise ValueError("the obstruction is already recorded")
        self._scars[person, wound] = (path, severity)
        self._log("scar", person, path, wound=wound, severity=severity, evidence=evidence)

    def heal(self, person, wound, *, evidence):
        person, wound, evidence = map(label, (person, wound, evidence))
        del self._scars[person, wound]
        self._log("heal", person, wound, evidence=evidence)

    def obstruction(self, person, wound):
        return self._scars.get((person, wound), ("", 0))[1]

    def resolve(self, record):
        cap = {"clear": 3, "resolute": 3, "troubled": 2, "recovering": 1,
               "shaken": 1, "conflicted": 1}.get(record.condition, 0)
        return 0 if record.demon else min((record.heart + 1) // 2, cap)

    def missing(self, body, art):
        app = self.application(art)
        if not app:
            return ()
        c, path = self._session, app.path
        who = c.people.owner(body)
        missing = []
        if self.pressure(who, path) >= 4:
            missing.append(f"{path} suppressed")
        for field in ("stage", "intent", "heart", "unity", "soul", "authority"):
            if self.level(who, path, field) < getattr(app, field):
                missing.append(f"{path} {field} {getattr(app, field)}")
        if app.heart and self.level(who, path, "heart") and self.get(who, path).condition in (
                "fractured", "corrupted"):
            missing.append("unsettled Dao heart")
        if app.properties or app.minimums:
            present = {p.name: p.degree for p in self.properties(body, art) if p.path == path}
            missing.extend(k for k in app.properties if k not in present)
            missing.extend(f"{k} grade {n}" for k, n in app.minimums if present.get(k, 0) < n)
        if app.law and not c.dao_world.supports(body, path, app.law):
            missing.append(f"authority over {app.law}")
        if app.partner and not self.resonance(who, path, app.partner, context=app.context):
            missing.append(f"resonance with {app.partner}")
        return tuple(missing)

    def profile(self, body, art=None):
        """Use the strongest relevant property once. Historical forms need no new unlock."""
        if not self._history:
            return _EMPTY
        app = self.application(art)
        who = self._session.people.owner(body)
        path = app.path if app else ""
        history = self._history.get((who, path))
        entry = history[-1].attainment if history else None
        stage = entry.stage if entry else 0
        pressure = self.pressure(who, path) if path else 0
        unity = entry.unity if entry and app.unity else 0
        if entry and app.partner:
            stage = min(stage, self.stage(who, app.partner))
        saving = SAVING[stage] if entry and app.refine and entry.compatibility >= 0 else 0
        heart = max((self.resolve(r) for r in self.records(who)
                     if self.pressure(who, r.path) < 4),
                    default=0)
        effects = list(self.properties(body, art))
        if app and entry and pressure < 4:
            effects.append(app)

        def best(kind):
            return max((getattr(e, kind) for e in effects), default=0)

        return DaoProfile(path, stage, entry.intent if entry else 0, unity, saving, HASTE[unity],
                          heart, best("strike"), best("guard"), best("repair"),
                          bool(entry and app.scar and pressure < 4), pressure)

    def edge(self, body, art, foe, other_art):
        """Only directly comparable claims. Mere kinship is never a counter."""
        a, b = self.application(art), self.application(other_art)
        if not a or not b:
            return 0
        if a.path != b.path:
            if not a.context or a.context != b.context:
                return 0
            link = (self.relation(a.path, b.path, context=a.context)
                    or self.relation(b.path, a.path, context=a.context))
            if not link or link.kind not in ("opposition", "contradiction", "restraint", "overlap"):
                return 0
        delta = self.profile(body, art).stage - self.profile(foe, other_art).stage
        return (1 if delta > 0 else -1) * min(3, abs(delta).bit_length())
