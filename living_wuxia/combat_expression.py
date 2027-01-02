"""How a demonstrated method scales, accumulates power and changes its surroundings."""

from contextlib import contextmanager
from dataclasses import asdict, dataclass, replace
from fractions import Fraction

from .geography import label
from .harvest import _count
from .power import STAGES
from .reach import reach
from .training import _distinct

_STAGES = tuple(STAGES)


@dataclass(frozen=True, slots=True)
class Release:
    """Additional, immutable terms for an existing combat art."""

    produces: str = ""
    gain: int = 1
    needs: str = ""
    consume: int = 0
    on_hit: bool = False
    working: str = ""
    ranged: bool = False
    velocity_kmh: int = 0
    stamina: int = 0
    qi: int = 0
    shape: str = "measured"

    def __post_init__(self):
        for term in (self.produces, self.needs, self.working):
            if term != "":
                label(term)
        for cost in (self.consume, self.velocity_kmh, self.stamina, self.qi):
            _count(cost, zero=True)
        _count(self.gain)
        if type(self.ranged) is not bool or type(self.on_hit) is not bool:
            raise ValueError("specify range and contact requirements")
        if bool(self.needs) != bool(self.consume) or (self.on_hit or self.gain != 1) and not self.produces:
            raise ValueError("identify the preparation and its actual quantity")
        if self.shape not in ("measured", "focus", "spread"):
            raise ValueError("choose a measured, focused or spreading release")


@dataclass(frozen=True, slots=True)
class Scar:
    site: str
    centre_mm: int
    altitude_mm: int
    radius_m: Fraction
    force: int
    kind: str
    event: str

    def covers(self, entrant):
        return ((self.centre_mm - entrant.at_mm)**2 + (self.altitude_mm - entrant.altitude_mm)**2
                <= (1000 * self.radius_m)**2)


@dataclass(frozen=True, slots=True)
class Charge:
    scope: tuple
    rule: Release

    @property
    def costs(self):
        return tuple((pool, n) for pool, n in (("stamina", self.rule.stamina),
                                                ("qi", self.rule.qi)) if n)

    def flight(self, distance_mm):
        speed = self.rule.velocity_kmh
        return Fraction(3600 * distance_mm, speed) if speed else Fraction()


class Expressions:
    def __init__(self, session):
        self._session = session
        self._rules = {}
        self._senses = {}
        self._measured = {}
        self._counts = {}
        self._invoking = None
        self._fields = {}
        self._scars = {}
        self._repairs = {}
        self._landmarks = {}

    def _log(self, *args):
        self._session._journal.append(["expression", *args])

    def attune(self, body, *, evidence, stage="early", detail_m=None, detection_m=None):
        """Permit a cultivated sense only where someone has actually demonstrated it."""
        c, body, evidence = self._session, label(body), label(evidence)
        if stage not in _STAGES:
            raise ValueError("choose newly advanced, early, middle, late or peak")
        rank = c.methods.profile(body).rank
        spec = reach(rank) if rank else None
        if detail_m is None:
            detail_m = self._limit(spec.detail_m, stage) if spec else 0
        if detection_m is None:
            detection_m = max(detail_m, (spec.detection_m or 0) if spec else 0)
        _count(detail_m, zero=True)
        _count(detection_m, zero=True)
        if detection_m < detail_m:
            raise ValueError("detection must cover the field of detail")
        self._senses[body] = c.methods._form(body), stage, detail_m, detection_m, evidence
        self._log("attune", body, stage, detail_m, detection_m, evidence)

    @staticmethod
    def _limit(bounds, stage):
        n = max(0, _STAGES.index(stage) - 1)
        return bounds[0] + (bounds[1] - bounds[0]) * n // 3 if bounds else 0

    def _live(self, body):
        row = self._senses.get(body)
        if row and row[0] == self._session.methods._form(body):
            return row

    def profile(self, body, base, *, measured=()):
        if base.rank and self._session.cultivation.get(body):
            return self._session.cultivation._combat(body, base, measured)
        row = self._live(body)
        if not row or not base.rank:
            return base
        n = max(0, _STAGES.index(row[1]) - 1)
        ratio = Fraction(10 + n, 10)
        # Two points across a realm, against three for crossing the next threshold.
        bonus = (0, 1, 1, 2)[n]
        return replace(base, speed=base.speed * ratio, reaction_us=base.reaction_us / ratio,
                       force=base.force + bonus, guard=base.guard + bonus, spirit=base.spirit + bonus,
                       notes=base.notes + (row[1] + " · " + row[4],))

    def perception(self, body, distance_mm):
        _count(distance_mm, zero=True)
        row = self._live(body)
        if row and row[3] and distance_mm <= row[3] * 1000:
            try:
                self._session.endurance.require(body, "sense", "concentration")
            except ValueError:
                return ""
            return "detail" if distance_mm <= row[2] * 1000 else "presence"
        return ""

    def bind(self, art, rule, *, evidence):
        c, art, evidence = self._session, label(art), label(evidence)
        if type(rule) is not Release or art in self._rules or art not in c.methods._methods:
            raise ValueError("choose a defined combat method without release terms")
        if rule.working:
            c.arts.ability(rule.working)
        if rule.shape == "spread" and not c.methods.get(art).area:
            raise ValueError("measure the affected radius before spreading the release")
        self._rules[art] = rule, evidence
        self._log("bind", art, asdict(rule), evidence)

    def measure(self, art, key):
        """Use one existing Scale VI attack measurement and its single activation price."""
        c, art, key = self._session, label(art), label(key)
        m = c.power.get(key)
        if (art not in self._rules or m.kind != "attack" or not m.function
                or m.function not in c.arts.ability(art).functions
                or dict(m.costs) != dict(c.arts._charges[art])):
            raise ValueError("match the measured attack function and activation price")
        self._measured[m.body, art] = key
        self._log("measure", art, key)

    def require_context(self, body, art):
        if art in self._rules and self._invoking != (body, art):
            raise ValueError("resolve this release through a combat exchange")

    @contextmanager
    def committing(self, body, art, charge):
        if charge is not None:
            self._invoking = (body, art)
        try:
            yield
        finally:
            self._invoking = None

    def _scope(self, fight, body, working):
        c = self._session
        if working:
            matches = [key for key in c.arts.in_force(fight.site)
                       if (w := c.arts.get(key)).ability == working and w.body == body
                       and w.person == fight.owners[body]]
            if len(matches) != 1 or c.inner_worlds.missing(working) or c.dao.missing(body, working):
                raise ValueError("the preparation requires a single live supporting working")
            c.endurance.require(body, "domain", working)
            working = matches[0]
        return fight.key, body, working

    def prepared(self, encounter, body, name, *, working=""):
        f = self._session.combat.get(encounter)
        if body not in f.positions:
            raise ValueError("unknown participant")
        return self._counts.get(self._scope(f, body, working), {}).get(label(name), 0)

    def prepare(self, fight, body, art, profile, method):
        if art not in self._rules:
            return method, None
        rule, evidence = self._rules[art]
        scope = self._scope(fight, body, rule.working)
        n = self._counts.get(scope, {}).get(rule.needs, 0)
        if n < rule.consume:
            raise ValueError(f"prepare {rule.needs} · {n}/{rule.consume}")
        distance, area, force = method.reach, method.area, method.force
        notes = [*method.notes, evidence]
        measured = self._measured.get((body, art))
        if measured:
            m = self._session.power._ready(measured)
            distance = m.value
            notes.append(f"Measured · {m.basis}")
        elif rule.ranged and not distance:
            row = self._live(body)
            grade = self._session.energy.grade(art, profile.rank)
            band = reach(grade).attack_m if grade else None
            distance = self._limit(band, row[1] if row else "early")
            if not distance:
                raise ValueError("measure the actual reach of this law or technique")
        if rule.shape == "focus":
            force, area = force + 1, 0
        if rule.shape == "spread":
            force -= 1
        if rule.needs:
            notes.append(f"{rule.needs} · spend {rule.consume} of {n}")
        if profile.rank:
            spec = reach(profile.rank)
            notes.append(f"Reference · {spec.strike} · {spec.authority}")
        return (replace(method, reach=distance, area=area, force=force, notes=tuple(notes)),
                Charge(scope, rule))

    def geometry(self, body, art, gap, area):
        key = self._measured.get((body, art))
        if key:
            self._session.power.check(key, Fraction(gap, 1000), radius_m=area)

    def complete(self, side, hit):
        if not side.charge:
            return
        rule = side.charge.rule
        counts = self._counts.setdefault(side.charge.scope, {})
        if rule.consume:
            counts[rule.needs] -= rule.consume
        if rule.produces and (not rule.on_hit or hit):
            counts[rule.produces] = counts.get(rule.produces, 0) + rule.gain

    def priority(self, side):
        if not side.charge:
            return 0
        rule = side.charge.rule
        return 3 if rule.consume else 1 if rule.produces else 0

    def anchor(self, formation, anchors, *, evidence, radius_m=None, backlash=0):
        """Tie the field to a specific working. Alternate uses share its surviving anchors."""
        c, evidence = self._session, label(evidence)
        kind, body, _, _, data, _ = c.battlefields._supports[label(formation)]
        anchors = _distinct(anchors)
        if (kind != "domain" or not anchors or data["working"] in self._fields
                or not c.arts.active(data["working"])):
            raise ValueError("choose a live domain and a new set of supporting anchors")
        _count(backlash, zero=True)
        if backlash > 100 or backlash and c.integrity.assess(body).inner_world is None:
            raise ValueError("identify a vulnerable inner world for this backlash")
        if radius_m is None:
            rank = c.methods.profile(body).rank
            band = reach(rank).domain_m if rank else None
            row = self._live(body)
            radius_m = data["reach"] or self._limit(band, row[1] if row else "early")
        _count(radius_m)
        self._fields[data["working"]] = anchors, anchors, radius_m, backlash
        self._log("anchor", formation, anchors, evidence, radius_m, backlash)

    def field(self, working):
        if working in self._fields:
            all_nodes, live, radius, _ = self._fields[working]
            if not live or not self._session.arts.active(working):
                return 0, 0
            return len(live), Fraction(radius * len(live), len(all_nodes))

    def sever(self, working, anchor, *, evidence):
        c, evidence = self._session, label(evidence)
        nodes, live, radius, backlash = self._fields[label(working)]
        if anchor not in live or not c.arts.active(working):
            raise ValueError("choose an intact anchor in a living domain")
        first = len(c._journal)
        if len(live) == 1:
            if backlash:
                body = c.arts.get(working).body
                c.integrity.harm(body, working + "/collapse", losses={"inner_world": backlash},
                                 site="projected inner world", evidence=evidence)
            c.arts.end(working, reason=evidence)
        self._fields[working] = nodes, tuple(x for x in live if x != anchor), radius, backlash
        del c._journal[first:]
        self._log("sever", working, anchor, evidence)

    def contest(self, side, move, other, reply, gap, *, enduring=False):
        def strength(acting, option):
            if not option.formation:
                return None
            data = self._session.battlefields._supports[option.formation][4]
            field = self.field(data.get("working"))
            if field:
                count, radius = field
                if gap > radius * 1000:
                    raise ValueError("the target is outside the surviving domain")
                strain = self._session.battlefield_damage.strain(data["working"]) if enduring else 0
                return acting.profile.spirit + min(4, count) - strain
        a, b = strength(side, move), strength(other, reply)
        if a is None or b is None or a >= b:
            return side
        delta = min(2, b - a)
        return replace(side, aid=replace(side.aid, circumstances=side.aid.circumstances - delta,
                                         notes=side.aid.notes + (f"Domain suppression · −{delta}",)))

    def landmark(self, estate, facility, at_mm, *, evidence):
        c, evidence = self._session, label(evidence)
        if type(at_mm) is not int or not c.estates.capacity(estate, facility):
            raise ValueError("locate a standing installation on this line")
        self._landmarks[estate, facility] = c.estates.get(estate).place, at_mm
        self._log("landmark", estate, facility, at_mm, evidence)

    def footprint(self, fight, event, side, target, move, *, advance_mm=0):
        if fight.sparring or not side.method.area or move.tactic not in ("attack", "counter", "break"):
            return
        if side.force <= 0 or move.kind in ("mental", "spiritual", "causal", "meridian", "internal"):
            return
        p = fight.positions[target].entrant
        direction = 1 if p.at_mm <= fight.positions[side.body].entrant.at_mm else -1
        return Scar(fight.site, p.at_mm + direction * advance_mm, p.altitude_mm,
                    side.method.area, side.force, move.kind, event)

    def scar(self, fight, event, side, target, move, *, advance_mm=0):
        scar = self.footprint(fight, event, side, target, move, advance_mm=advance_mm)
        if scar is None:
            return
        c = self._session
        self._scars[event] = scar
        for (estate, facility), (place, at_mm) in self._landmarks.items():
            if (place != fight.site or (estate, facility) == (move.estate, move.facility)
                    or not c.estates.capacity(estate, facility)
                    or (at_mm - scar.centre_mm)**2 + scar.altitude_mm**2 > (1000 * scar.radius_m)**2):
                continue
            resistance = 3 * (c.estates.grade(estate, facility) - 1) + c.estates.quality(estate, facility)
            if side.force > resistance:
                c.estates.wear(estate, facility, side.force - resistance, reason=move.intent)

    def scars(self, site):
        return tuple(s for k, s in self._scars.items() if s.site == site and k not in self._repairs)

    def repair(self, event, *, evidence):
        scar = self._scars[label(event)]
        if event in self._repairs:
            raise ValueError("the ground was already restored")
        self._repairs[scar.event] = label(evidence)
        self._session.battlefield_damage._restore(event, evidence)
        self._log("repair", event, evidence)

    def footing(self, fight, entrant):
        return int(any(s.covers(entrant) for s in self.scars(fight.site)))

    def brief(self, fight, body):
        for (key, who, working), values in self._counts.items():
            if (key, who) == (fight.key, body) and (not working or self._session.arts.active(working)):
                for name, n in values.items():
                    if n:
                        yield f"Prepared · {name} × {n}"
        if fight.enduring:
            yield from self._session.battlefield_damage.brief(fight, body)
        if self.footing(fight, fight.positions[body].entrant):
            yield "Damaged ground · movement at a disadvantage"

    def _replay(self, event):
        match event:
            case ["attune", body, stage, detail, detection, why]:
                self.attune(body, stage=stage, detail_m=detail, detection_m=detection, evidence=why)
            case ["bind", art, data, why]:
                self.bind(art, Release(**data), evidence=why)
            case ["measure", art, key]:
                self.measure(art, key)
            case ["anchor", key, anchors, why, radius, backlash]:
                self.anchor(key, anchors, evidence=why, radius_m=radius, backlash=backlash)
            case ["sever", key, anchor, why]:
                self.sever(key, anchor, evidence=why)
            case ["landmark", estate, facility, at, why]:
                self.landmark(estate, facility, at, evidence=why)
            case ["repair", key, why]:
                self.repair(key, evidence=why)
            case _:
                raise ValueError("unknown expression")
