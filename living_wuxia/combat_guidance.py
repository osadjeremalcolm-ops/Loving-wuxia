"""Private, read-only combat advice. A recommendation never settles an action."""

from dataclasses import dataclass
from fractions import Fraction

from .combat_moves import response
from .combat_resolution import prepare, separation
from .geography import label
from .realms import realm
from .routes import minutes

# One design question per attainment. These are possible applications of an
# achievement, never free capabilities or mandatory contents of a character.
_QUESTIONS = (
    "Which impacts can the conditioned body brace against with stamina?",
    "Which opened route catches a blow, and where does the current return?",
    "What triggers the stored qi veil?",
    "Can the foundation hold the veil while its owner strikes?",
    "What can the inner seed safely contribute without exposing itself?",
    "How does a bounded interior supply the defence?",
    "Which region can cover a neighbouring region's loss?",
    "How does the core divide supply between recovery and protection?",
    "Which threats may the world spirit answer independently?",
    "What tested law protects the bearer, and where does it fail?",
    "Where does the defensive domain end?",
    "What happens if a manifested structure is cut off?",
    "Which autonomous cycles keep the domain standing?",
    "How long can the lesser world support an incapacitated host?",
    "Which regions reconcile conflicting laws during a breach?",
    "What does mobilising the world cost its inhabitants?",
    "What carries this Dao's protection into foreign laws?",
    "How does this Dao change the meeting of two opposed principles?",
    "Which condition permits renewal after the vessel is lost?",
    "What limit still binds the defence after transcendence?",
    "Which two witnesses hold the protective thread?",
    "Which connections can reroute pressure around a lost world?",
    "Which Star Sea can replenish the defence without starving another?",
    "Whose clock governs a defence shared across separate histories?",
    "What boundary limits the universe's protective exception?",
    "Which invariant survives conflicting universal laws?",
    "What evidence preserves the same self through dissolution?",
    "What carries protection between incompatible shores?",
    "Which first distinction must the seed preserve to survive?",
    "What can independent descendant realities still restore for the founder?",
)

_ROLES = ("cultivation", "passive protection", "active defence", "offence", "movement",
          "perception", "control", "recovery", "counter", "signature", "ultimate",
          "trump card", "forbidden", "utility")


def technique_prompts():
    """Pick only the questions that matter for this application."""
    return (
        "Who taught or created it, and what principle makes it work?",
        "Which grade, aspects, forms and inheritances are compatible?",
        "What activates it, what does it change, and when does it end?",
        "What determines its scale, initial cost and cost under pressure?",
        "What limits it, what risks does it carry, and how can an opponent answer?",
        "How do mastery and later branches change these terms?",
    )


@dataclass(frozen=True, slots=True)
class RealmGuidance:
    rank: int
    name: str
    breadth: str
    question: str
    limits: str


def realm_guidance(rank):
    """Breadth describes an experienced practitioner, including unplayed variations."""
    r = realm(rank)
    breadth = next(span for top, span in (
        (3, "2–8"), (6, "5–15"), (10, "10–30"), (13, "15–45"), (16, "25–70"),
        (20, "40–120"), (25, "60–200+"), (30, "hundreds or unified inheritance branches")
    ) if r.rank <= top)
    return RealmGuidance(r.rank, r.name, breadth, _QUESTIONS[r.rank - 1], r.limits)


@dataclass(frozen=True, slots=True)
class RepertoireReview:
    realm: RealmGuidance | None
    learned: tuple[str, ...]
    answers: tuple[tuple[str, str], ...]
    questions: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class Outlook:
    pool: str
    condition: str
    usable: Fraction
    expected: Fraction
    pressure: int
    consider_yield: bool
    reason: str

    def bias(self, tactic):
        """Rank only options the combat service can actually carry out."""
        if tactic in ("yield", "surrender"):
            return 12 if self.consider_yield else 0
        if tactic in ("retreat", "evade", "withdraw", "escape"):
            return self.pressure
        if tactic in ("counter", "attack"):
            return -self.pressure
        return 0


def _band(ratio):
    if not ratio:
        return "exhausted"
    return next(name for n, name in (
        (75, "abundant"), (50, "comfortable"), (30, "noticeable expenditure"),
        (15, "conserve"), (5, "dangerous expenditure"), (0, "near exhaustion")
    ) if ratio * 100 >= n)


def _repeat(fight, body, pool, active):
    """An estimate from this fighter's own last interception, including ally protection."""
    for row in reversed(fight.history):
        for hit in (row.impact, *row.effects):
            if (hit and (paid := hit.interception) and paid.guardian == body
                    and paid.pool == pool and paid.art in active):
                return paid.spent
    return Fraction()


class CombatGuidance:
    def __init__(self, session):
        self._session = session

    def review(self, body, *, answers=None):
        """Suggest areas to explore. A cited constitution, item or weakness grants no art."""
        c = self._session
        owner = c.people.owner(body)
        rank = c.methods.profile(body).rank
        learned = c.arts.repertoire(owner)
        sources = []
        for key in learned:
            ability = c.arts.ability(key)
            method = c.methods.get(key)
            actions = set(method.actions or (ability.action,))
            roles = set()
            if actions & {"strike", "attack", "punch", "kick"} or method.force > 0:
                roles.add("offence")
            if actions & {"parry", "guard", "reinforce"} or method.guard > 0:
                roles.add("active defence")
            if actions & {"escape", "withdraw", "evade", "advance", "step"}:
                roles.add("movement")
            if actions & {"bind", "disarm", "interrupt", "restrain"}:
                roles.add("control")
            if "counter" in actions or method.counters:
                roles.add("counter")
            if actions & {"heal", "regenerate", "restore"} or key in c.integrity._remedies:
                roles.add("recovery")
            if key in c.energy._arts:
                roles.add(c.energy._arts[key][0])
            sources.extend((role, key) for role in _ROLES if role in roles)
        sources.extend(("passive protection", key) for key in c.protection.ready(body))
        if answers is not None:
            sources.extend((label(role), label(evidence)) for role, evidence in answers.items())
        addressed = {role for role, _ in sources}
        return RepertoireReview(realm_guidance(rank) if rank else None, learned,
                                tuple(dict.fromkeys(sources)),
                                tuple(role for role in _ROLES if role not in addressed))

    def _available(self, body):
        c = self._session
        if c.energy.tracked(body):
            p = c.energy.profile(body)
            if p.rank >= 2:
                try:
                    c.endurance.require(body, "circulate")
                    sealed = c.progression.sealed(c.people.owner(body), "circulate")
                except (KeyError, ValueError):
                    sealed = True
                return "qi", p, Fraction() if sealed else p.usable
        try:
            p = c.reserves.get(body, "stamina")
        except KeyError:
            return "", None, Fraction()
        return "stamina", p, min(p.amount, p.outlet)

    def _answer(self, body, fight):
        """A real, affordable counter option warrants reassessment before conceding."""
        c = self._session
        pos = fight.positions[body]
        if pos.bound_by:
            return ""
        foes = [b for b, other in fight.positions.items() if b != body and other.status == "engaged"
                and (not pos.entrant.team or pos.entrant.team != other.entrant.team)]
        if not foes:
            return ""
        target = min(foes, key=lambda b: separation(pos.entrant, fight.positions[b].entrant))
        if ordered := c.sustained.instruction(fight.key, body, target):
            return ordered.art
        now = c.reading(c.atlas.place(fight.site).world)
        for move in (*pos.entrant.options, *c.combat.repertoire(fight.key, body)):
            if move.tactic not in ("attack", "counter", "retreat", "evade") or not move.art:
                continue
            try:
                own = prepare(c, fight, pos, target, move, response("hold"), now)
                c.protection.check_release(body, dict(own.costs), at=now + own.ready_us / 60_000_000)
                if move.tactic in ("attack", "counter"):
                    distance = separation(pos.entrant, fight.positions[target].entrant)
                    if distance > own.reach:
                        continue
            except (KeyError, ValueError):
                continue
            return move.art
        return ""

    def outlook(self, encounter, body, *, expected_qi=None, escape=False, relief=False,
                stakes=None, willing=None):
        """Reconsider after an observed cost or a keeper's estimate. Never inspect enemy stores.

        'escape' means a known exit. 'relief' means a timely alternative such as
        an available pill or allied intervention. Neither grants movement or qi.
        """
        c = self._session
        f = c.combat.get(encounter)
        pos = f.positions[body]
        owner = f.owners[body]
        if any(type(b) is not bool for b in (escape, relief)) or (
                willing is not None and type(willing) is not bool):
            raise TypeError("supply boolean circumstances")
        if stakes not in (None, "duty", "duel", "survival", "last stand"):
            raise ValueError("choose duty, duel, survival or last stand")
        pool, supply, ceiling = self._available(body)
        if expected_qi is not None and pool != "qi":
            raise ValueError("a qi estimate requires measured circulating qi")
        if not supply or not supply.capacity:
            return Outlook(pool, "unmeasured", ceiling, Fraction(), 0, False, "Assess the body")
        ratio = supply.amount / supply.capacity
        active = c.protection.ready(body)
        if active and pool == "stamina" and c.methods.profile(body).rank != 1:
            active = ()
        floor = c.protection.floor(body) if active else 0
        usable = min(ceiling, max(Fraction(), supply.amount - floor))
        expected = (minutes(expected_qi, "expected protective draw") if expected_qi is not None
                    else _repeat(f, body, pool, active) if active else Fraction())
        exposed = expected > usable
        hurt = bool(c.endurance.active(body))
        danger = exposed or not ceiling and (hurt or f.sparring)
        pressure = 2 if danger else int(ratio < Fraction(3, 20) or not usable)
        goal = pos.entrant.goal
        try:
            priorities = c.personality.profiles(owner)[-1].temperament.priorities
        except (KeyError, IndexError):
            priorities = ()
        intent = " ".join((goal, *priorities)).casefold().split()
        if stakes is None:
            duty = {"protect", "defend", "guard", "hold", "save", "avenge"}.intersection(intent)
            stakes = "duel" if f.sparring else "duty" if duty else "survival"
        if willing is None:
            willing = stakes not in ("duty", "last stand") and pos.entrant.nerve < 2
        if stakes in ("last stand", "duty"):
            pressure = 0
        if (not f.attrition or pos.status != "engaged" or f.closed or owner != c.people.owner(body)
                or owner in c.background.protected()):
            willing = False
            pressure = 0
        reason = [goal]
        if exposed:
            reason.append("another comparable impact exceeds the available draw")
        elif not ceiling:
            reason.append("no usable " + pool)
        if escape:
            try:
                c.endurance.require(body, "step", "balance")
            except (KeyError, ValueError):
                escape = False
        if danger and escape and not pos.bound_by:
            reason.append("a retreat is available")
        elif danger and relief:
            reason.append("help is within reach")
        elif danger and willing:
            fallback = self._answer(body, f)
            if fallback:
                reason.append("check the opening for " + fallback)
            else:
                reason.append("consider conceding before the next release")
                return Outlook(pool, _band(ratio), usable, expected, pressure, True, " · ".join(reason))
        return Outlook(pool, _band(ratio), usable, expected, pressure, False, " · ".join(reason))

    def brief(self, fight, body):
        if fight.attrition and fight.positions[body].status == "engaged":
            o = self.outlook(fight.key, body)
            if o.pool:
                yield f"{body} · {o.pool} {o.condition} · {o.reason}"
