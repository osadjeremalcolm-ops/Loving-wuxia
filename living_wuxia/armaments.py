"""Live readiness for hand-held equipment, protection and ongoing preparations."""

from dataclasses import asdict, dataclass, replace
from fractions import Fraction

from .combat_moves import KINDS
from .creation import POWER
from .geography import label
from .harvest import _count
from .training import _distinct


@dataclass(frozen=True, slots=True)
class ArmamentReadiness:
    equipment: int = 0
    circumstances: int = 0
    force: int = 0
    penetration: int = 0
    protection: int = 0
    reach: Fraction = Fraction(1)
    delay: int | Fraction = 0
    costs: tuple[tuple[str, int], ...] = ()
    notes: tuple[str, ...] = ()
    armour_active: bool = False
    releases: tuple = ()
    scar_path: str = ""


def _between(value, low, high):
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f"expected a whole value from {low} to {high}")
    return value


@dataclass(frozen=True, slots=True)
class GearProfile:
    """One documented physical item. Forged fields follow the actual project."""

    kind: str
    material: str
    action: str = "strike"
    quality: int = 3
    grade: int = 1
    condition: int = 100
    mass_g: int = 1000
    reach_cm: int = 150
    hardness: int = 3
    toughness: int = 3
    force: int = 2
    penetration: int = 1
    protection: int = 2
    covers: tuple[str, ...] = ("torso",)
    resists: tuple[str, ...] = ("blunt", "slash", "pierce")
    traits: tuple[str, ...] = ()
    conflicts: tuple[str, ...] = ()
    pool: str = "qi"
    release: int = 0

    def __post_init__(self):
        if self.kind not in ("weapon", "armour"):
            raise ValueError("survey a weapon or armour")
        for field in ("material", "action", "pool"):
            object.__setattr__(self, field, label(getattr(self, field)))
        for field in ("covers", "resists", "traits", "conflicts"):
            object.__setattr__(self, field, _distinct(getattr(self, field)))
        if not self.covers or not self.resists or set(self.resists) - set(KINDS):
            raise ValueError("name the covered zones and resisted kinds")
        if set(self.traits).intersection(self.conflicts):
            raise ValueError("a required trait cannot also be forbidden")
        _between(self.grade, 1, len(POWER))
        _between(self.condition, 0, 100)
        for value in (self.quality, self.hardness, self.toughness):
            _between(value, 1, 5)
        for value in (self.force, self.penetration, self.protection):
            _between(value, 0, 3)
        for value in (self.release, self.mass_g, self.reach_cm):
            _count(value, zero=True)

    def protects(self, zone, kind):
        return (self.kind == "armour" and zone != "no incoming strike"
                and zone in self.covers and kind in self.resists)

    @property
    def delay(self):
        # The mass of worn armour is distributed, a weapon is moved at arm's length.
        return self.mass_g // (200 if self.kind == "armour" else 50)

    @property
    def effective(self):
        return (self.quality * self.condition + 99) // 100

    @property
    def striking_force(self):
        return max(0, self.force + (self.grade - 1) // 2 + (self.effective - 3) // 2)

    def resistance(self, zone, kind):
        if not self.protects(zone, kind) or not self.condition:
            return 0
        return self._strength(self.protection)

    def _strength(self, base):
        return max(0, base + self.grade - 1 + (self.hardness - 3) // 2
                   + (self.effective - 3) // 2)


class Armaments:
    def __init__(self, session):
        self._session = session
        self._profiles = {}
        self._wear = {}
        self._spent = {}

    def _log(self, *event):
        self._session._journal.append(["armament", *event])

    def _forge(self, key):
        f = self._session.fabrication
        return f._ready(key, "weapon", "armour") if key in f._jobs else None

    def survey(self, key, profile, *, evidence):
        """Recognise existing gear once. No new property, charges or repairs."""
        c, key, evidence = self._session, label(key), label(evidence)
        if type(profile) is not GearProfile or key in self._profiles or key in c.treasures:
            raise ValueError("give one first survey of an existing implement")
        ware = c.markets.ware(key)
        if job := self._forge(key):
            if profile.kind != job.recipe.kind:
                raise ValueError("the surveyed role must match the forge record")
        elif key in c.creation._works or key in c.creation._links or ware.stone:
            raise ValueError("resolve an existing function or stone through its own service")
        self._profiles[key] = profile
        self._log("survey", key, asdict(profile), evidence)
        return self.profile(key)

    def profile(self, key):
        key, c = label(key), self._session
        row = self._profiles.get(key)
        if job := self._forge(key):
            r = job.recipe
            if row is None:
                inputs = c.creation.get(key).components
                material = ", ".join(c.harvest.crop(c.harvest.lot(i.lot).crop).name for i in inputs)
                row = GearProfile(r.kind, material, mass_g=5000 if r.kind == "armour" else 1000)
            finish = c.creation.get(key).finish
            row = replace(row, action=r.action, quality=finish.quality or 3,
                          grade=r.grade, release=r.release, pool=r.pool)
        if row is None:
            raise ValueError("identify an existing weapon or armour first")
        return replace(row, condition=max(0, row.condition - self._wear.get(key, 0)))

    def charges(self, key):
        key = label(key)
        row = self.profile(key)
        # Appraised physical edges spend condition on impact, never an
        # invented charge. Retain measured legacy and explicit paid links.
        physical = key in self._session.treasures and not row.release
        if self._forge(key):
            link = self._session.creation.link(key)
            if link.ended or link.parts != (key,):
                return 0
            return None if physical else link.charges
        if physical:
            return None
        return 3 * row.quality * row.grade - self._spent.get(key, 0)

    def damage(self, key, amount, *, reason):
        """Record an additional chip, split or other independently observed damage."""
        key, reason = label(key), label(reason)
        before = self.profile(key).condition
        if not before:
            raise ValueError("the item is already ruined")
        self._wear[key] = self._wear.get(key, 0) + min(before, _count(amount))
        if key in self._session.treasures and amount >= before:
            first = len(self._session._journal)
            self._session.treasures._collision(key, None, "break", ruined=True)
            del self._session._journal[first:]
        self._log("damage", key, amount, reason)
        return self.profile(key).condition

    def _held(self, key, body, role, action):
        c = self._session
        g = self.profile(key)
        c.markets._held(key, body)
        c.treasures.require(key, body)
        if key in c.treasures:
            c.treasures.handling(body, g)
        if g.kind != role or c.markets.listing(key) or not g.condition or self.charges(key) == 0:
            raise ValueError("gear unavailable, exhausted or used in the wrong role")
        if role == "weapon":
            if g.action != action:
                raise ValueError("the weapon cannot perform this action")
            c.endurance.require(body, action)
        traits = set(c.people.body(body).traits)
        if not set(g.traits) <= traits or traits.intersection(g.conflicts):
            raise ValueError("the body does not fit this implement")
        if job := self._forge(key):
            if not set(job.recipe.traits) <= traits or traits.intersection(job.recipe.conflicts):
                raise ValueError("this body cannot use the equipment")
            c.creation._done(key)
        return g

    def _tonic(self, body, action, pill):
        c, term = self._session, None
        if pill:
            c.fabrication._ready(pill, "pill")
            term = c.fabrication.factor(pill, body, action)
        # A player cannot remove an adverse effect by omitting the preparation.
        for dose in c.creation.servings(body, active=True):
            if (dose in c.fabrication._toxins
                    and c.fabrication.inspect(dose.work).recipe.action == action):
                return c.fabrication.factor(dose.work, body, action)
        return term

    def ready(self, body, action, *, weapon="", pill="", armour="", zone="torso", kind="blunt"):
        """Inspect actual equipment and the whole simultaneous gear cost without spending."""
        body, action, zone = map(label, (body, action, zone))
        if kind not in KINDS:
            raise ValueError("name a supported damage kind")
        for key in (weapon, armour, pill):
            if key != "" and label(key) != key:
                raise ValueError("use the exact equipment key")
        c = self._session
        c.harvest._present(body, c.atlas.position(body))
        notes, costs = [], {}
        equipment = circumstance = force = penetration = protection = delay = 0
        reach = Fraction(1)
        armoured = False
        releases, scar_path = [], ""
        for key, role in ((weapon, "weapon"), (armour, "armour")):
            if not key:
                continue
            if role == "armour":
                if self.profile(key).kind != role:
                    raise ValueError("only armour can be worn as a defence")
                try:
                    g = self._held(key, body, role, action)
                except (KeyError, ValueError):
                    notes.append(f"{key} · armour unavailable. No protection.")
                    continue
            else:
                g = self._held(key, body, role, action)
            delay += c.treasures.handling(body, g) if key in c.treasures else g.delay
            notes.append(f"{key} · {g.material} · {POWER[g.grade-1]} Q{g.effective} · {g.condition}%")
            if role == "weapon":
                equipment = g.effective - 3
                reach = Fraction(g.reach_cm, 100)
                force = g.striking_force
                penetration = g._strength(g.penetration)
            elif zone == "no incoming strike":
                continue
            elif not g.protects(zone, kind):
                notes.append(f"{key} does not protect {zone} against {kind}.")
                continue
            if g.release:
                combined = {**costs, g.pool: costs.get(g.pool, 0) + g.release}
                try:
                    c.reserves.check(body, combined)
                except (KeyError, ValueError):
                    if role == "weapon":
                        raise
                    notes.append(f"{key} · the ward cannot draw {g.release} {g.pool}. No protection.")
                    continue
                costs = combined
            if role == "armour":
                armoured = True
                protection = g.resistance(zone, kind)
            if key not in c.treasures or not c.treasures.get(key).selection:
                continue
            try:
                release = c.treasures.preview(key, body)
            except (KeyError, ValueError) as error:
                if role == "weapon":
                    raise
                notes.append(f"{key} · physical protection only ({error})")
                continue
            power = release.power
            if power.support and any(t.power.support == power.support for _, t in releases):
                raise ValueError("a shared inscription cannot answer two simultaneous calls")
            if power.source == "bearer":
                costs["qi"] = costs.get("qi", 0) + release.cost
                c.reserves.check(body, costs)
            if power.effect == "force":
                force += release.bonus
            elif power.effect == "pierce":
                penetration += release.bonus
            elif power.effect == "reach":
                reach *= release.output / release.cost
            elif power.effect == "scar":
                scar_path = power.path
            elif power.effect == "intercept":
                protection += release.bonus
            releases.append((key, release))
            notes.append(f"{power.name} · {release.cost} {power.source} qi · {power.effect}")
        if term := self._tonic(body, action, pill):
            circumstance = term.amount
            notes.append(f"{term.reason} · {circumstance:+d}")
        return ArmamentReadiness(equipment, circumstance, force, penetration, protection,
                                 reach, delay, tuple(sorted(costs.items())), tuple(notes), armoured,
                                 tuple(releases), scar_path)

    @staticmethod
    def strain(g, load):
        """Condition loss on one actual collision. Historical uses have no measured load."""
        if load is None:
            return 6 - g.toughness
        # Material grades span successively wider cultivation bands. Toughness absorbs
        # shock, hardness resists scoring and existing cracks reduce effective quality.
        rated = 3 * (3, 4, 5, 7, 9, 11, 14, 17, 21, 25, 30)[g.grade - 1]
        excess = load - rated - 2 * (g.hardness - 3) - (g.effective - 3)
        wear = 6 - g.toughness + (3 - g.effective) // 2
        if excess > 0:
            wear += (excess + g.toughness - 1) // g.toughness
        elif excess <= -9:
            wear -= 1
        return min(g.condition, max(1, wear))

    def commit(self, body, action, *, weapon="", pill="", armour="", zone="torso", kind="blunt",
               target, contact, result, armour_contact=None, loads=None):
        """Pay for attempted use. Only physical contact wears a surface."""
        body, action, zone, target, result = map(label, (body, action, zone, target, result))
        if loads is not None:
            if not isinstance(loads, (tuple, list)) or len(loads) != 2:
                raise ValueError("give a weapon and an armour load")
            loads = tuple(_count(v, zero=True) for v in loads)
        if armour_contact is None:
            armour_contact = contact
        if type(contact) is not bool or type(armour_contact) is not bool:
            raise ValueError("state whether contact occurred")
        view = self.ready(body, action, weapon=weapon, pill=pill, armour=armour, zone=zone, kind=kind)
        c = self._session
        first = len(c._journal)
        changes = []
        for key, touched in ((weapon, contact), (armour if view.armour_active else "", armour_contact)):
            if not key:
                continue
            g = self.profile(key)
            if g.kind == "armour" and not (g.release or touched):
                continue
            if self.charges(key) is not None:
                if self._forge(key):
                    c.creation.activate(key, body, (key,), target=target, result=result)
                else:
                    self._spent[key] = self._spent.get(key, 0) + 1
            release = dict(view.releases).get(key)
            if release and (g.kind == "weapon" or touched):
                c.treasures._consume(key, body, release, target, result, metered=True)
            if touched:
                load = None if loads is None else loads[int(g.kind == "armour")]
                self._wear[key] = self._wear.get(key, 0) + self.strain(g, load)
                if key in c.treasures:
                    c.treasures._collision(key, load, kind, ruined=not self.profile(key).condition)
            change = [key, self.charges(key), self.profile(key).condition]
            if key in c.treasures:
                state = c.treasures.get(key)
                change.extend([state.charge, state.integrity, state.uses])
            changes.append(change)
        if view.costs:
            c.reserves.spend(body, dict(view.costs), reason=result)
        del c._journal[first:]
        self._log("commit", body, action, weapon, pill, armour, zone, kind, target, contact,
                  armour_contact, result, *(() if loads is None else (list(loads),)),
                  changes, dict(view.costs))
        return view

    def brief(self, body):
        """Keeper only. Show even an exhausted or damaged item still in hand."""
        c, lines = self._session, []
        place = c.atlas.position(body)
        for key, item in c.markets._goods.items():
            if item.holder != body or item.place != place or c.markets.listing(key):
                continue
            job = c.fabrication._jobs.get(key)
            if key not in self._profiles and not (job and job.recipe.kind in ("weapon", "armour")):
                continue
            g = self.profile(key)
            if g.kind == "weapon":
                use = (f"{g.action} · reach {g.reach_cm} cm · force {g.striking_force}"
                       f" · penetration {g._strength(g.penetration)}")
            else:
                use = (f"protection {g._strength(g.protection)} · {', '.join(g.covers)}"
                       f" against {', '.join(g.resists)}")
            try:
                self._held(key, body, g.kind, g.action)
            except (KeyError, ValueError) as exc:
                use = f"Unavailable ({exc}) · {use}"
            effect = f" · {job.recipe.effect}" if job else ""
            delay = g.delay
            if key in c.treasures:
                try:
                    delay = c.treasures.handling(body, g)
                except ValueError:
                    delay = "unliftable"
            uses = "physical edge" if self.charges(key) is None else f"{self.charges(key)} uses"
            lines.append(f"{key} · {item.name}{effect} · {g.material} · {POWER[g.grade-1]} Q{g.effective}"
                         f" · {use} · delay {delay} ms · {uses}"
                         f" · {g.condition}% · {g.release} {g.pool}/activation")
        seen = set()
        for dose in reversed(c.creation.servings(body, active=True)):
            if dose.work in seen or dose.work not in c.fabrication._jobs:
                continue
            seen.add(dose.work)
            r = c.fabrication.inspect(dose.work).recipe
            term = c.fabrication.factor(dose.work, body, r.action)
            lines.append(f"{dose.work} · {r.name} · {r.action} {term.amount:+d} · {term.reason}"
                         f" · {dose.ends - c.reading(dose.world)} local min left")
        return tuple(lines)

    def _replay(self, event):
        match event:
            case ["survey", key, dict() as fields, evidence]:
                self.survey(key, GearProfile(**fields), evidence=evidence)
            case ["damage", key, amount, reason]:
                self.damage(key, amount, reason=reason)
            case ["commit", body, action, weapon, pill, armour, zone, kind, target, contact,
                  bool() as armour_contact, result, *measured, list() as changes, dict() as costs]:
                if measured and (len(measured) != 1 or not isinstance(measured[0], list)):
                    raise ValueError("invalid equipment loads")
                self.commit(body, action, weapon=weapon, pill=pill, armour=armour, zone=zone,
                            kind=kind, target=target, contact=contact, result=result,
                            armour_contact=armour_contact, loads=measured[0] if measured else None)
                if self._session._journal[-1][-2:] != [changes, costs]:
                    raise ValueError("changed equipment costs or wear")
            case _:
                raise ValueError("unknown armament operation")
