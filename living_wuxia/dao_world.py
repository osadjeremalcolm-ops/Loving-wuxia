"""XXXVI. Where a principle works, who maintains it, and what a pupil can see.

The keeper establishes the meaning of a law and which craft it informs. A
working, inhabited world or preserved lesson supplies the actual support.
"""

from dataclasses import dataclass

from .channels import _number
from .cosmology import Cluster, WorldProfile
from .geography import label
from .heavens import WORKINGS


# Minimum realm, depth and authority for each *application*. Knowledge remains
# with the practitioner when a seal, regression or change of host cuts access.
_SCOPES = {"inner": (10, 6, 4), "domain": (11, 6, 5), "world": (16, 7, 6),
           "essence": (17, 8, 7), "sovereign": (18, 9, 7)}


@dataclass(frozen=True, slots=True)
class Deed:
    key: str
    body: str
    owner: str
    path: str
    law: str
    place: str
    scope: str
    evidence: str
    working: str = ""
    source: str = ""


@dataclass(frozen=True, slots=True)
class Imprint:
    key: str
    author: str
    path: str
    legacy: str
    part: str
    evidence: str
    estate: str
    bench: str


class DaoWorld:
    def __init__(self, session):
        self._session = session
        self._deeds: dict[str, Deed] = {}
        self._ended: dict[str, str] = {}
        self._traces: dict[str, Imprint] = {}
        self._lessons = set()

    def _log(self, *event):
        self._session._journal.append(["dao_world", *event])

    def _require(self, body, path, scope):
        c = self._session
        who = c.people.owner(body)
        c.paths.get(path)
        if scope in WORKINGS:
            rank = WORKINGS[scope][0]
            depth = 12 if rank == 30 else 11 if rank >= 26 else 10
            authority = 9 if rank >= 29 else 8
        else:
            rank, depth, authority = _SCOPES[scope]
        if (c.progression.get(who).rank < rank or c.dao.stage(who, path) < depth
                or c.dao.level(who, path, "authority") < authority):
            raise ValueError("the realm, comprehension or authority cannot sustain this law")
        if c.dao.pressure(who, path) >= 4 or c.progression.sealed(who, "authority", path, scope):
            raise ValueError("access to this law is severed or sealed")
        c.endurance.require(body, "authority")
        return who

    def deeds(self, person=None):
        """Keeper history, including ends and temporarily inaccessible laws."""
        if person is not None:
            person = label(person)
            self._session.people.person(person)
        return tuple(d for d in self._deeds.values() if person is None or d.owner == person)

    def _rooted(self, row):
        c = self._session
        world = c.atlas.place(row.place).world
        if not c.interiors.active(world):
            return False
        if row.scope in ("inner", "world"):
            return c.interiors.held(world) and c.interiors.get(world).host == row.owner
        work = c.arts.get(row.working)
        anchors = c.expressions.field(row.working)
        if (work.body != row.body or work.person != row.owner or work.place != row.place
                or not c.dao.permits(work) or not any(v for _, v in work.costs)
                or not anchors or not anchors[0]):
            return False
        if row.source:
            prior = self._deeds[row.source]
            if not self.active(row.source) or c.atlas.place(prior.place).world == world:
                return False
            # Respect a live heavenly exception at the original seat. Only
            # independent inner/world deeds may be a source, so no grant loops.
            if c.heavens.suspended(prior.place, prior.law):
                return False
        return True

    def enact(self, key, body, path, law, *, scope, evidence, place=None, working="", source=""):
        """Recognise a lasting internal achievement or extend a paid anchored field."""
        c = self._session
        key, body, path, law, scope, evidence = map(label, (key, body, path, law, scope, evidence))
        if key in self._deeds or scope not in _SCOPES:
            raise ValueError("use a new deed and a supported scope")
        who = self._require(body, path, scope)
        place = c.atlas.position(body) if place is None else label(place)
        if scope in ("inner", "world"):
            if working != "" or source != "":
                raise ValueError("an internal law rests on the held world")
        else:
            working = label(working)
            c.harvest._present(body, place)
            if any(d.working == working and k not in self._ended
                   for k, d in self._deeds.items()):
                raise ValueError("one additional law per paid field")
            if scope == "domain":
                if source != "":
                    raise ValueError("use essence or sovereignty for a foreign law")
            else:
                source = label(source)
                base = self._deeds[source]
                if (base.scope not in ("inner", "world") or base.path != path or base.owner != who
                        or (scope == "essence") != (base.law == law)):
                    raise ValueError("carry your own law at Essence or transform it at Sovereignty")
        row = Deed(key, body, who, path, law, place, scope, evidence, working, source)
        if not self._rooted(row):
            raise ValueError("a held world or paid local field with surviving support is required")
        self._deeds[key] = row
        self._log("enact", key, body, path, law, scope, evidence, place, working, source)
        return row

    def _uphold(self, key):
        """Called by Heavens for a Dao projection. A paid cycle has its own support."""
        row = self._deeds.get(key)
        if row is None or row.scope != "cosmic":
            return True
        try:
            op = self._session.heavens.get(key).operation
            return self._require(row.body, row.path, op) == row.owner
        except (KeyError, ValueError):
            return False

    def active(self, key):
        row = self._deeds[label(key)]
        if row.key in self._ended:
            return False
        if row.scope == "cosmic":
            return self._session.heavens.active(row.key)
        try:
            return self._require(row.body, row.path, row.scope) == row.owner and self._rooted(row)
        except (KeyError, ValueError):
            return False

    def _covers(self, row, place):
        atlas = self._session.atlas
        return (row.place == place or row.scope == "world"
                and atlas.place(row.place).world == atlas.place(place).world)

    def local_laws(self, place):
        """Native expressions only. Higher projections cannot support further exports."""
        return frozenset(d.law for d in self._deeds.values() if d.scope != "cosmic"
                         and self._covers(d, place) and self.active(d.key))

    def supports(self, body, path, law):
        """Personal authority is narrower than general access to a local law."""
        c = self._session
        place, who = c.atlas.position(body), c.people.owner(body)
        return (any(d.owner == who and d.path == path and d.law == law and self._covers(d, place)
                    and self.active(d.key) and (d.scope != "cosmic" or self._uphold(d.key))
                    for d in self._deeds.values())
                and not c.interiors.assess(place, laws=(law,)).missing_laws)

    def end(self, key, *, reason):
        key, reason = label(key), label(reason)
        if key in self._ended:
            raise ValueError("this deed has already ended")
        if self._deeds[key].scope == "cosmic":
            return self._session.heavens.end(key, reason=reason)
        self._ended[key] = reason
        self._log("end", key, reason)

    def _sky(self, action, path, law, *args, **kw):
        """Keep the original measured payment and coordinates in one replayable deed."""
        c = self._session
        start = len(c._journal)
        result = action(*args, **kw)
        native = c._journal[start][1:]
        c._journal[start:] = [["dao_world", "sky", path, law, native]]
        return result

    def project(self, key, body, path, operation, destination, law, **terms):
        """Use the established price, duration, anchors and address of a higher working."""
        key, body, path, operation, law = map(label, (key, body, path, operation, law))
        if key in self._deeds or operation not in WORKINGS or operation in ("current", "seed", "birth"):
            raise ValueError("use a fresh key and a celestial projection")
        who = self._require(body, path, operation)
        row = self._sky(self._session.heavens.project, path, law, key, body, operation,
                        destination, law, **terms)
        self._deeds[key] = Deed(key, body, who, path, row.result, row.destination,
                                "cosmic", row.evidence)
        return row

    def current(self, key, body, path, recipient, *, qi, evidence):
        body, path = map(label, (body, path))
        self._require(body, path, "current")
        return self._sky(self._session.heavens.current, path, "", key, body, recipient,
                         qi=qi, evidence=evidence)

    def originate(self, key, body, path, world, profile, *, law, **terms):
        """The new order gets its own laws. Founding conveys no personal control over it."""
        body, path, law = map(label, (body, path, law))
        self._require(body, path, "seed" if terms.get("cluster") is None else "birth")
        if not isinstance(profile, WorldProfile) or law not in profile.laws:
            raise ValueError("identify a founding law of the new world")
        return self._sky(self._session.heavens.create, path, law, key, body, world, profile, **terms)

    def inscribe(self, key, body, path, *, legacy, part, evidence, estate="", bench=""):
        """Bind the observed trace to a real preserved source and, optionally, a workshop."""
        c = self._session
        key, body, path, legacy, part, evidence = map(label, (key, body, path, legacy, part, evidence))
        who, record = c.people.owner(body), c.legacies.get(legacy)
        place = c.legacies.place(legacy)
        c.harvest._present(body, place)
        c.endurance.require(body, "inscribe")
        if (key in self._traces or record.legacy.giver != who or c.legacies.loss(legacy, part)
                or c.legacies.remaining(legacy) == 0 or c.dao.level(who, path, "intent") < 6
                or not c.dao.stage(who, path) or c.dao.pressure(who, path) >= 4):
            raise ValueError("inscribe a surviving part of your own legacy with refined intent")
        if record.ware:
            c.markets._held(record.ware, body)
        if (estate, bench) != ("", ""):
            estate, bench = label(estate), label(bench)
            if (record.ware or record.instructor or record.agreement or record.uses is not None
                    or c.estates.get(estate).place != place or not c.estates.capacity(estate, bench)):
                raise ValueError("a workshop needs a standing site imprint at an active installation")
        row = Imprint(key, who, path, legacy, part, evidence, estate, bench)
        self._traces[key] = row
        self._log("inscribe", key, body, path, legacy, part, evidence, estate, bench)
        return row

    def traces(self, place, person):
        """Only surviving imprints opened to this reader at this site."""
        place, person = label(place), label(person)
        c = self._session
        c.people.person(person)
        if not c.interiors.active(c.atlas.place(place).world):
            return ()
        return tuple(t for t in self._traces.values() if c.legacies.place(t.legacy) == place
                     and c.legacies.admitted(t.legacy, person, t.part)
                     and c.legacies.remaining(t.legacy) != 0 and not c.legacies.loss(t.legacy, t.part))

    def study(self, key, body, *, observation, meaning, sense="sight"):
        """Spend a real exposure. A reading is a clue, however accomplished the author."""
        c, t = self._session, self._traces[label(key)]
        body, meaning = label(body), label(meaning)
        who = c.people.owner(body)
        c.people._active(who)
        first = len(c._journal)
        glimpse = c.legacies.study(t.legacy, body, t.part, sense=sense, observation=observation,
                                  meaning=meaning)
        result = c.paths.examine(who, t.path, glimpse.observation, interpretation=meaning,
                                 conditions=f"{t.legacy} / {t.part} at {glimpse.place}")
        c._journal[first:] = [["dao_world", "study", t.key, body, glimpse.observation,
                               meaning, glimpse.sense]]
        return result

    def reflect(self, record, path, *, meaning):
        """Carry an actual professional observation, including an unsuccessful one, into inquiry."""
        c = self._session
        record, path, meaning = map(label, (record, path, meaning))
        work = c.professions.get(record)
        if (record, path) in self._lessons:
            raise ValueError("this observation is already recorded on this path")
        first = len(c._journal)
        result = c.paths.examine(work.person, path, work.lesson.result, interpretation=meaning,
                                 conditions=work.lesson.conditions)
        self._lessons.add((record, path))
        c._journal[first:] = [["dao_world", "reflect", record, path, meaning]]
        return result

    def craft(self, body, path, estate, bench):
        """One bounded contribution to the workshop score, rechecked at completion."""
        c = self._session
        person = c.people.owner(body)
        c.paths.get(path)
        stage = c.dao.stage(person, path)
        pressure = c.dao.pressure(person, path)
        if not stage or pressure >= 4:
            raise ValueError("this design needs the maker's usable Dao insight")
        rating = 1 + (stage >= 5) + (stage >= 9)
        place = c.estates.get(estate).place
        ground = any(t.path == path and t.estate == estate and t.bench == bench
                     for t in self.traces(place, person))
        return min(3, max(0, rating + ground - pressure))

    def _replay(self, event):
        match event:
            case ["enact", k, b, p, law, scope, why, place, work, source]:
                self.enact(k, b, p, law, scope=scope, evidence=why, place=place,
                           working=work, source=source)
            case ["end", key, why]:
                self.end(key, reason=why)
            case ["inscribe", k, b, p, legacy, part, why, estate, bench]:
                self.inscribe(k, b, p, legacy=legacy, part=part, evidence=why,
                              estate=estate, bench=bench)
            case ["study", key, body, observation, meaning, sense]:
                self.study(key, body, observation=observation, meaning=meaning, sense=sense)
            case ["reflect", record, path, meaning]:
                self.reflect(record, path, meaning=meaning)
            case ["sky", path, law, ["project", k, b, op, site, native, qi, duration, why,
                                    list() as anchors, result]] if native == law:
                self.project(k, b, path, op, site, law, qi=_number(qi), duration=_number(duration),
                             evidence=why, anchors=anchors, result=result)
            case ["sky", path, "", ["current", k, b, recipient, qi, why]]:
                self.current(k, b, path, recipient, qi=_number(qi), evidence=why)
            case ["sky", path, law, ["create", k, b, world, dict() as profile, qi, why, rate, cluster]]:
                self.originate(k, b, path, world, WorldProfile(**profile), law=law, qi=_number(qi),
                               evidence=why, rate=_number(rate),
                               cluster=None if cluster is None else Cluster(**cluster))
            case _:
                raise ValueError("invalid Dao world event")
