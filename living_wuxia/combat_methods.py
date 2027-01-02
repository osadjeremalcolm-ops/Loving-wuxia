"""Private capability views and paid combat uses of existing practices.

Scale VI supplies favourable burst and reaction references. A keeper can
substitute a measurement or describe a conditional property of one body.
Nothing here chooses a target, advances time or decides who won.
"""

from dataclasses import asdict, dataclass
from fractions import Fraction
from math import ceil

from .channels import Current, _number
from .combat_moves import KINDS
from .geography import label
from .kinetics import kinetics
from .martial import MASTERY
from .routes import minutes
from .training import _distinct


SPIRIT = ("spiritual", "meridian", "mental", "spatial", "dao", "causal")
_SOURCES = ("trait", "condition", "expression", "function", "channel", "affinity", "injury", "working")
_SKILL = (1, 1, 2, 3, 3, 4, 4, 4)
_CONTROL = (-1, 0, 0, 1, 1, 2, 2, 2)
_MS = 60_000


def _integer(n, low=0, high=None):
    if type(n) is not int or n < low or high is not None and n > high:
        raise ValueError("combat measurement outside its permitted range")
    return n


def _activation(delay, dao):
    """Unity affects alignment only. Travel, gathering and recovery stay separate."""
    return ceil(Fraction(delay * (100 - dao.haste) * (125 if dao.pressure >= 2 else 100), 10000))


def _resistances(values):
    if values is None:
        return {}
    if not isinstance(values, dict) or not set(values) <= set(KINDS):
        raise ValueError("name the particular kind of damage resisted")
    return {kind: _integer(n, -6, 6) for kind, n in values.items()}


@dataclass(frozen=True, slots=True)
class CombatProfile:
    rank: int
    force: int
    guard: int
    spirit: int
    speed: Fraction
    reaction_us: Fraction
    skill: int
    experience: int
    stamina: Fraction | None
    capacity: Fraction | None
    adjustments: tuple[tuple[str, int], ...]
    notes: tuple[str, ...]

    @property
    def reaction(self):
        return ceil(self.reaction_us / 1000)

    def resistance(self, kind):
        if kind and kind not in KINDS:
            raise ValueError("unknown combat damage type")
        base = self.spirit if kind in SPIRIT else self.guard
        return max(0, base + dict(self.adjustments).get(kind, 0))


@dataclass(frozen=True, slots=True)
class CombatMethod:
    """Terms for one already recorded art. Distances are metres, times local ms."""

    actions: tuple[str, ...] = ()
    kind: str = ""
    force: int = 0
    guard: int = 0
    reach: Fraction = 0
    area: Fraction = 0
    activation: int = 0
    recovery: int = 0
    duration: int = 0
    minimum_rank: int = 0
    counters: tuple[str, ...] = ()
    channels: tuple[str, ...] = ()
    load: Fraction = 1

    def __post_init__(self):
        for name in ("actions", "counters", "channels"):
            object.__setattr__(self, name, _distinct(getattr(self, name)))
        for name in ("reach", "area", "load"):
            object.__setattr__(self, name, minutes(getattr(self, name), name, positive=name == "load"))
        for n in (self.activation, self.recovery, self.duration):
            _integer(n)
        for n in (self.force, self.guard):
            _integer(n, -6, 6)
        _integer(self.minimum_rank, 0, 30)
        if self.kind != "" and self.kind not in KINDS:
            raise ValueError("name the effect's damage type")
        if self.load != 1 and not self.channels:
            raise ValueError("a circulation load needs a channel path")


@dataclass(frozen=True, slots=True)
class CombatUse:
    force: int = 0
    guard: int = 0
    technique: int = 0
    reach: Fraction = Fraction()
    activation: int = 0
    recovery: int = 0
    costs: tuple[tuple[str, Fraction], ...] = ()
    notes: tuple[str, ...] = ()
    area: Fraction = Fraction()
    kind: str = ""
    scar_path: str = ""


class CombatMethods:
    def __init__(self, session):
        self._session = session
        self._ratings = {}
        self._edges = {}
        self._methods = {}
        self._uses = {}

    def _log(self, *event):
        self._session._journal.append(["combat_method", *event])

    def _form(self, body):
        c = self._session
        owner = c.people.owner(body)
        return owner, len(c.people.body_history(body)), len(c.progression._history.get(owner, ()))

    def calibrate(self, body, *, reason, force=None, guard=None, spirit=None,
                  speed=None, reaction=None, skill=None, experience=None, resistances=None):
        """Replace measurements for this form and attainment. Omitted values use defaults."""
        body, reason = label(body), label(reason)
        data = {}
        for name, n in (("force", force), ("guard", guard), ("spirit", spirit)):
            if n is not None:
                data[name] = _integer(n, 0, 100)
        for name, n in (("speed", speed), ("reaction", reaction)):
            if n is not None:
                data[name] = minutes(n, name, positive=True)
        if skill is not None:
            data["skill"] = _integer(skill, 0, 4)
        if experience is not None:
            data["experience"] = _integer(experience, 0, 2)
        data["resistances"] = _resistances(resistances)
        self._ratings[body] = (self._form(body), data, reason)
        self._log("calibrate", body, reason, data)

    def adapt(self, body, source, name, *, evidence, force=0, guard=0, spirit=0, resistances=None):
        """An observed strength or weakness only operates while its named source exists."""
        body, source, name, evidence = map(label, (body, source, name, evidence))
        self._session.people.owner(body)
        if source not in _SOURCES:
            raise ValueError("identify an existing kind of capability")
        terms = tuple(_integer(n, -3, 3) for n in (force, guard, spirit))
        adjustments = _resistances(resistances)
        self._edges.setdefault(body, {})[source, name] = (terms, adjustments, evidence)
        self._log("adapt", body, source, name, evidence, *terms, adjustments)

    def _training(self, owner, traits, senses, blocked):
        c = self._session
        skill = 0
        for who, key in c.martial._evidence:
            if who != owner or not (level := c.martial.mastery(who, key)):
                continue
            art = c.martial.teaching(key).art
            if blocked.intersection((key, *art.traits, *art.senses)):
                continue
            if set(art.traits) <= traits and set(art.senses) <= senses:
                skill = max(skill, _SKILL[MASTERY.index(level)])
        completed = sum(b.outcome is not None and owner in b.parties[:2]
                        and any(e.action == "move" for e in b.exchanges)
                        for b in c.bouts._bouts.values())
        # Count participants in actual exchanges, excluding bystanders and
        # encounters already represented by a formal bout.
        for fight in c.combat._fights.values():
            if not fight.closed or fight.bout or owner not in fight.owners.values():
                continue
            for report in fight.history:
                a = report.action
                if a.move.tactic == "surrender" or a.reply.tactic == "yield":
                    continue
                if ((fight.owners[a.actor] == owner and a.move.tactic != "surrender")
                        or (fight.owners[a.target] == owner and a.reply.tactic not in ("hold", "yield"))):
                    completed += 1
                    break
        return skill, int(completed > 0) + int(completed >= 5)

    def profile(self, body, *, legacy=False):
        c, body = self._session, label(body)
        stamp = self._form(body)
        who = stamp[0]
        form = c.people.body(body)
        rank = c.energy._rank(body) if stamp[2] else 0
        notes = [form.form, *form.conditions]
        if rank > 16:
            notes.append("Embodied motion only. Establish the applicable law.")
        scale = kinetics(rank, legacy=legacy) if rank else None
        speed = Fraction(scale.burst_kmh * 5, 18) if scale else Fraction(5)
        reaction = Fraction(scale.reaction_us) if scale else Fraction(220_000)
        injuries = c.endurance.active(body)
        blocked = {name for wound in injuries.values() for name in wound.blocked}
        if c.integrity.tracked(body):
            blocked.update(c.integrity.assess(body).blocked)
        traits = c.dao.traits(body)
        skill, experience = self._training(who, traits, c.dao.senses(body), blocked)
        base = {}
        if body in self._ratings:
            style, values, reason = self._ratings[body]
            if stamp == style:
                base = values
                notes.append(reason)
            else:
                notes.append("The earlier measurements need review after a change of form or attainment.")
        speed = base.get("speed", speed)
        if "reaction" in base:
            reaction = base["reaction"] * 1000
        skill = base.get("skill", skill)
        experience = base.get("experience", experience)
        scores = [base.get(name, rank * 3) for name in ("force", "guard", "spirit")]
        adjustments = dict(base.get("resistances", {}))
        open_now = c.channels.openings(body).independent
        sources = {"trait": traits - blocked, "condition": form.conditions,
                   "injury": injuries, "working": set(), "channel": set(),
                   "function": set(c.progression.available(who)) - blocked if stamp[2] else (),
                   "expression": c.gifts.expressions(body) - blocked,
                   "affinity": set(c.roots.responses(body)) - blocked}
        for key in open_now:
            road = c.channels.get(body, key)
            if (key not in blocked and road.limit > 0 and set(road.traits) <= sources["trait"]
                    and set(road.gifts) <= sources["expression"] and set(road.responses) <= sources["affinity"]):
                sources["channel"].add(key)
        if any(source == "working" for source, _ in self._edges.get(body, {})):
            for key, work in c.arts._current():
                if work.body == body and c.atlas.position(body) == work.place:
                    sources["working"].add(work.ability)
        if open_now:
            notes.append(f"Independent channels with flow · {len(sources['channel'])}/{len(open_now)}")
        if sources["expression"]:
            notes.append("Active expressions · " + ", ".join(sorted(sources["expression"])))
        mods = [0, 0, 0]
        for (source, name), (terms, resist, evidence) in self._edges.get(body, {}).items():
            if name not in sources[source]:
                continue
            notes.append(f"{name} · {evidence}")
            for index, value in enumerate(terms):
                mods[index] += value
            for kind, value in resist.items():
                adjustments[kind] = adjustments.get(kind, 0) + value
        for index, value in enumerate(mods):
            scores[index] = max(0, scores[index] + max(-4, min(4, value)))
        for key, injury in injuries.items():
            notes.append(f"{key} · {injury.function}")
        try:
            pool = c.reserves.get(body, "stamina")
            stamina, capacity = pool.amount, pool.capacity
        except KeyError:
            stamina = capacity = None
            notes.append("Stamina unmeasured. Establish a reserve before sustained expenditure.")
        if c.integrity.tracked(body):
            loss = c.integrity.effects(body)
            scores = [max(0, n + change) for n, change in zip(scores, (loss.force, loss.guard, loss.spirit))]
            speed *= loss.speed
            reaction *= loss.reaction
        resistances = tuple((k, max(-6, min(6, n))) for k, n in adjustments.items())
        profile = CombatProfile(rank, *scores, speed, reaction, skill, experience, stamina,
                                capacity, resistances, tuple(notes))
        return c.incarnations.profile(body, c.expressions.profile(body, profile, measured=base))

    def brief(self, body):
        p = self.profile(body)
        stamina = "unmeasured" if p.stamina is None else f"{p.stamina}/{p.capacity}"
        return (f"{body} · rank {p.rank} · force {p.force} · guard {p.guard} · spirit {p.spirit}",
                f"Burst {p.speed} m/s · response {p.reaction_us} µs · skill {p.skill} · "
                f"experience {p.experience} · stamina {stamina}", *p.notes)

    def _art(self, key):
        c = self._session
        if key in c.arts._abilities:
            return c.arts.ability(key)
        if key not in c.martial._arts:
            raise ValueError("record the ability or martial practice first")
        return None

    def define(self, art, method, *, evidence):
        """Describe timing and effects without granting anyone the art itself."""
        art, evidence = label(art), label(evidence)
        ability = self._art(art)
        if type(method) is not CombatMethod or art in self._methods:
            raise ValueError("describe a recorded art once, or establish a separate branch")
        if method.area and not (ability and ability.area):
            raise ValueError("the ability must cover an area")
        if method.duration and not ability:
            raise ValueError("a sustained effect needs a recorded ability")
        self._methods[art] = (method, evidence)
        self._log("define", art, asdict(method), evidence)
        return method

    def get(self, art):
        art = label(art)
        self._art(art)
        return self._methods[art][0] if art in self._methods else CombatMethod()

    def ready(self, body, action, *, art="", conditions=()):
        """Check live readiness. Even costs spread across several services must fit at once."""
        body, action = label(body), label(action)
        c, conditions = self._session, _distinct(conditions)
        who = c.people.owner(body)
        c.endurance.require(body, action)
        if art == "":
            innate = c.dao.profile(body, None)
            return CombatUse(force=innate.strike, guard=innate.guard)
        art = label(art)
        ability, method = self._art(art), self.get(art)
        if action not in (method.actions or ((ability.action,) if ability else ("strike",))):
            raise ValueError("this application of the art has not been established")
        if method.minimum_rank and self.profile(body).rank < method.minimum_rank:
            raise ValueError("the method requires a higher attainment")
        notes = [self._methods[art][1]] if art in self._methods else []
        charges = {}
        practice = ability.technique if ability else art
        job = c.fabrication._jobs.get(practice)
        if job and job.state == "finished" and job.recipe.kind in ("manual", "technique"):
            r = job.recipe
            if r.rank and self.profile(body).rank < r.rank:
                raise ValueError("this teaching exceeds current cultivation")
            if set(r.conflicts).intersection(c.dao.traits(body)):
                raise ValueError("this teaching conflicts with the current form")
            notes.append(f"{r.name} · grade {r.grade} · quality {job.quality}")
        if ability:
            c.energy.duration(art, Fraction(method.duration, _MS))
            check = c.arts.assess(art, body, conditions=conditions)
            if not check.possible:
                raise ValueError(f"unavailable art · {check.missing or check.occupied or check.shortage}")
            charges.update(check.costs)
            notes.append(ability.name)
        technique = 0
        if practice:
            record = c.martial.assess(body, practice, conditions=conditions)
            if not record.level or not record.possible:
                raise ValueError("the practice requires mastery and its working conditions")
            school = c.martial.teaching(practice).art
            c.endurance.require(body, *dict.fromkeys((practice, *school.traits, *school.senses)))
            technique = _CONTROL[MASTERY.index(record.level)]
            notes.append(f"{school.name} · {record.level}")
        if any("against/" + name in conditions for name in method.counters):
            technique = min(2, technique + 1)
            notes.append("The recorded counter applies.")
        if ability and ability.laws:
            backing = c.heavens.reinforcement(c.atlas.position(body), ability.laws)
            if backing:
                technique = min(2, technique + backing)
                notes.append(f"Heaven Axis · {backing} supporting anchors")
        if method.channels:
            try:
                uses = set(method.channels)
                for key in method.channels:
                    road = c.channels.get(body, key)
                    uses.update(road.traits, road.gifts, road.responses)
                c.endurance.require(body, *uses)
                flow = c.channels.preview(body, (Current(method.channels, method.load),),
                                          conditions=conditions)
            except KeyError as exc:
                raise ValueError("the channel path or its supply is absent") from exc
            if not flow.possible:
                raise ValueError(", ".join(flow.issues))
            for pool, n in flow.costs:
                charges[pool] = charges.get(pool, 0) + n
            notes.append(" → ".join(method.channels))
        c.reserves.check(body, charges)
        force, guard = method.force, method.guard
        if c.energy.scaled(body, art):
            release = c.energy.price(body, art, conditions=conditions)
            if action in ("guard", "parry", "evade"):
                guard += release.force
            else:
                force += release.force
            notes.append(f"{release.tier} · grade {release.rank} · {release.total} qi"
                         f" · {release.gathered} already gathered")
        dao = c.dao.profile(body, art)
        activation = _activation(method.activation, dao)
        if art in c.pathcraft._designs:
            force, guard, activation, note = c.pathcraft._combat(body, art, action, force, guard, activation)
            notes.append(note)
        if dao.path:
            notes.append(f"{dao.path} · comprehension {dao.stage} · intent {dao.intent}"
                         f" · Unity {dao.unity} · suppression {dao.pressure}")
        # Disturbance impairs control, hindrance also costs time, restriction
        # weakens delivery. Severance and domination already block the art.
        if dao.pressure:
            technique = max(-2, technique - 1)
        loss = 2 if dao.pressure >= 3 else 0
        return CombatUse(force + dao.strike - loss, guard + dao.guard - loss, technique,
                         method.reach, activation, method.recovery, tuple(charges.items()),
                         tuple(notes), method.area, method.kind, dao.path if dao.scar else "")

    def commit(self, key, body, action, *, art="", conditions=(), target, result):
        """Commit one paid attempt even on a miss. The encounter owns the action clock."""
        key, body, action, target, result = map(label, (key, body, action, target, result))
        conditions = _distinct(conditions)
        c = self._session
        if key in self._uses or key in c.arts._works:
            raise ValueError("a use already has this key")
        view = self.ready(body, action, art=art, conditions=conditions)
        if art == "":
            return view
        art = label(art)
        method = self.get(art)
        c.expressions.require_context(body, art)
        first = len(c._journal)
        if method.channels:
            c.channels.use(body, (Current(method.channels, method.load),), reason=result,
                           conditions=conditions)
        if self._art(art):
            c.arts.invoke(key, art, body, target=target, result=result, conditions=conditions,
                          duration=Fraction(method.duration, _MS) or c.energy.duration(art, None) or 0)
        self._uses[key] = view
        c._journal[first:] = [["combat_method", "use", key, body, action, art, conditions,
                               target, result]]
        return view

    def _replay(self, event):
        match event:
            case ["calibrate", body, reason, dict() as data]:
                values = data.copy()
                for key in ("speed", "reaction"):
                    if key in values:
                        values[key] = _number(values[key])
                self.calibrate(body, reason=reason, **values)
            case ["adapt", body, source, name, evidence, force, guard, spirit, resist]:
                self.adapt(body, source, name, evidence=evidence, force=force, guard=guard,
                           spirit=spirit, resistances=resist)
            case ["define", art, dict() as data, why]:
                values = data.copy()
                for key in ("reach", "area", "load"):
                    values[key] = _number(values[key])
                self.define(art, CombatMethod(**values), evidence=why)
            case ["use", key, body, action, art, conditions, target, result]:
                self.commit(key, body, action, art=art, conditions=conditions,
                            target=target, result=result)
            case _:
                raise ValueError("unknown combat method event")
