"""Keeper-directed, replayable combat with one shared clock and one ruling per exchange."""

from copy import deepcopy
from dataclasses import asdict, dataclass, replace
from fractions import Fraction
from secrets import randbelow

from . import combat_harm
from .combat_moves import MS, ExchangeAction, Fighter, Ground, Move, Position, response
from .combat_resolution import evaluate, readable_move, separation
from .geography import label


@dataclass(frozen=True)
class ExchangeReport:
    event: str
    when: Fraction
    action: ExchangeAction
    outcome: str
    face: int | None
    margin: int | None
    impact: combat_harm.Impact | None
    observed: bool
    exposed: tuple[str, ...]
    text: str
    effects: tuple[combat_harm.Impact, ...] = ()
    power: int = 0
    penetration: int = 0
    counter: bool = False
    scar_path: str = ""


def _pattern(m):
    return m.signal or (m.action, m.tactic, m.weapon, m.art)


@dataclass(frozen=True)
class Encounter:
    key: str
    site: str
    purpose: str
    ground: Ground
    positions: dict
    owners: dict
    sparring: bool
    first_touch: bool
    bout: str
    authority: str
    revision: int = 0
    history: tuple[ExchangeReport, ...] = ()
    closed: str = ""
    advanced: bool = True
    cultivated: bool = True
    enduring: bool = True
    attrition: bool = True

    def recognition(self, watcher, actor, move):
        if move.concealed:
            return 0
        return min(2, sum(h.observed and h.action.target == watcher and h.action.actor == actor
                          and _pattern(h.action.move) == _pattern(move) for h in self.history))


@dataclass(frozen=True)
class Decision:
    reply: Move
    reason: str


class Combat:
    def __init__(self, session):
        self._session = session
        self._fights = {}
        self._stretches = {}

    def _log(self, *values):
        family = {"engage": "engagement", "cultivate": "cultivated_fight",
                  "endure": "enduring_fight", "enter": "attrition"}.get(values[0], "combat")
        self._session._journal.append([family, *values])

    def get(self, key):
        f = self._fights[label(key)]
        return replace(f, positions=dict(f.positions), owners=dict(f.owners))

    def _live(self, key):
        f = self.get(key)
        if f.closed:
            raise ValueError("this encounter is closed")
        if (f.sparring and f.key in self._session.social._proposals
                and not self._session.social.agreed(f.key)):
            raise ValueError("consent to this practice has been withdrawn")
        if f.bout:
            c = self._session
            bout = c.bouts.get(f.bout)
            if (bout.status != "live" or set(bout.parties[:2]) != set(f.owners.values())
                    or bout.terms.place != f.site or not c.social.agreed(bout.proposal)):
                raise ValueError("resume an agreed bout with these participants at this site")
        return f

    def open(self, key, fighters, *, purpose, ground=None, sparring=False,
             first_touch=False, bout="", authority="", _legacy=False, _prior=False, _cultivate=False,
             _endure=False):
        c, key, purpose = self._session, label(key), label(purpose)
        if key in self._fights:
            raise ValueError("use a fresh encounter key")
        people = tuple(fighters)
        if len(people) < 2 or not all(type(p) is Fighter for p in people):
            raise ValueError("establish at least two combatants")
        site = c.atlas.position(people[0].body)
        if ground is None:
            ground = Ground(site)
        if type(ground) is not Ground or not all(type(b) is bool for b in (sparring, first_touch)):
            raise ValueError("establish the ground and limits")
        if first_touch and (not sparring or len(people) != 2):
            raise ValueError("first touch needs a two-party practice bout")
        positions = {p.body: Position(p) for p in people}
        owners = {b: c.people.owner(b) for b in positions}
        if len(set(owners.values())) != len(people):
            raise ValueError("each participant must be independently directed")
        for p in people:
            c.harvest._present(p.body, site)
            if any(not f.closed and p.body in f.positions and f.positions[p.body].status == "engaged"
                   for f in self._fights.values()):
                raise ValueError("resolve the existing engagement first")
            if p.facing and (p.facing not in owners or p.facing == p.body):
                raise ValueError("face another participant")
        bout = label(bout) if bout != "" else ""
        authority = label(authority) if authority != "" else ""
        self._fights[key] = Encounter(key, site, purpose, ground, positions, owners,
                                      sparring, first_touch, bout, authority, advanced=not _legacy,
                                      cultivated=not (_legacy or _prior),
                                      enduring=not (_legacy or _prior or _cultivate),
                                      attrition=not (_legacy or _prior or _cultivate or _endure))
        try:
            row = self._live(key)
        except (ValueError, KeyError):
            del self._fights[key]
            raise
        code = ("open" if _legacy else "engage" if _prior else
                "cultivate" if _cultivate else "endure" if _endure else "enter")
        self._log(code, key, [asdict(p) for p in people], purpose, asdict(ground),
                  sparring, first_touch, bout, authority)
        return row

    def position(self, key, body, *, evidence, recover="", **changes):
        f, body, evidence = self._live(key), label(body), label(evidence)
        p = f.positions[body]
        if (p.status != "engaged" or not (changes or recover)
                or not set(changes) <= {"at_mm", "altitude_mm", "cover", "facing", "hand",
                                        "alert", "goal", "armour", "poise", "nerve"}):
            raise ValueError("change only the observed position or equipment of an active participant")
        if recover and recover not in p.lost:
            raise ValueError("identify a weapon lost in this encounter")
        who = replace(p.entrant, **changes)
        if who.facing and (who.facing == body or who.facing not in f.positions):
            raise ValueError("face another participant")
        f.positions[body] = replace(p, entrant=who, lost=tuple(x for x in p.lost if x != recover))
        self._fights[f.key] = replace(f, revision=f.revision + 1)
        self._log("position", f.key, body, evidence, recover, changes)

    def terrain(self, key, ground, *, evidence):
        f, evidence = self._live(key), label(evidence)
        if type(ground) is not Ground:
            raise TypeError("establish the changed ground")
        self._fights[f.key] = replace(f, ground=ground, revision=f.revision + 1)
        self._log("terrain", f.key, asdict(ground), evidence)

    def close(self, key, *, reason):
        f, reason = self.get(key), label(reason)
        if f.closed or any(h.exposed for h in f.history):
            raise ValueError("close only an active encounter after resolving exposure")
        if f.attrition:
            self._session.sustained.close(f)
        self._fights[f.key] = replace(f, closed=reason, revision=f.revision + 1)
        self._log("close", f.key, reason)

    def assess(self, action, *, start=None):
        c, f = self._session, self._live(action.encounter)
        if any(h.exposed for h in f.history):
            raise ValueError("settle the people still exposed to the previous release")
        world = c.atlas.place(f.site).world
        now = c.reading(world)
        return evaluate(c, f, action, now if start is None else start, now, world)

    def sustain(self, key, encounter, duration, *, activity, intensity="intense", preview=False,
                review_at=()):
        """Delegate local minutes, optionally stopping at (body, pool, percent) decisions."""
        from .combat_duration import sustain
        c = self._session
        if type(preview) is not bool:
            raise ValueError("state whether to preview this interval")
        review_at = tuple(tuple(entry) for entry in review_at)
        if preview or not c.reserves._loading:
            # The existing shared interval validates agendas, simultaneous draw,
            # and exact renewal. A rejected proposal must leave no opened watch.
            trial = deepcopy(c, {id(c._journal): list(c._journal)})
            estimate = sustain(trial, key, encounter, duration, intensity, activity, review_at)
            if preview:
                return estimate
        return sustain(c, key, encounter, duration, intensity, activity, review_at)

    def stretch(self, key):
        return self._stretches[label(key)]

    def recognition(self, f, watcher, actor, move):
        """Memory follows the two actual people. Only a seen signal carries across fights."""
        p, q = f.positions[actor].entrant, f.positions[watcher].entrant
        if not readable_move(self._session, f, q, actor, move, separation(p, q)):
            return 0
        known = f.recognition(watcher, actor, move)
        if not move.signal or known == 2:
            return known
        for old in reversed(self._fights.values()):
            if old.key != f.key and old.closed:
                for h in old.history:
                    if (h.observed and h.action.move.signal == move.signal
                            and old.owners[h.action.actor] == f.owners[actor]
                            and old.owners[h.action.target] == f.owners[watcher]):
                        known += 1
                        if known == 2:
                            return known
        return known

    def repertoire(self, key, body, *, responding=False):
        """Draft straightforward uses of personal arts. Complex intent stays with the keeper."""
        c, f = self._session, self._live(key)
        candidates = []
        directed = {c.arts.get(k).ability for k in c.sustained.active(key, body)
                    if (key, k) in c.sustained._commands}
        for art in c.arts.repertoire(f.owners[body]):
            if art not in c.methods._methods:
                continue
            rule = c.expressions._rules.get(art)
            if rule and rule[0].working in directed:
                continue  # Do not silently reoffer a conditional order as an unconditional attack.
            ability, method = c.arts.ability(art), c.methods.get(art)
            for action in method.actions or (ability.action,):
                if responding and action in ("guard", "counter", "parry", "evade"):
                    tactic = action
                elif not responding and action in ("strike", "attack", "punch", "kick"):
                    tactic = "attack"
                else:
                    continue
                candidates.append(Move(ability.name, tactic=tactic, action=action, art=art,
                                       kind=method.kind or "blunt"))
        return tuple(candidates)

    def decide(self, key, actor, target, move, **timing):
        """Compare the NPC's own options. Never choose a protected person's response."""
        c, f = self._session, self._live(key)
        person, p = f.owners[target], f.positions[target]
        if person in c.background.protected():
            raise ValueError("ask the player for an explicit response")
        ordered = c.sustained.instruction(key, target, actor, incoming=move, **timing)
        if ordered:
            return Decision(ordered, "Standing response · " + ordered.intent)
        npc = p.entrant
        try:
            values = c.personality.profiles(person)[-1].temperament.priorities
        except (KeyError, IndexError):
            values = ()
        goals = " ".join((npc.goal, *values)).casefold()
        bold = npc.nerve + int(any(v in goals for v in ("win", "revenge", "honour", "attack")))
        escape = any(v in goals for v in ("escape", "survive", "preserve", "flee"))
        protect = any(v in goals for v in ("protect", "defend", "hold", "guard"))
        read = self.recognition(f, target, actor, move)
        hurt = bool(c.endurance.active(target))
        visible = readable_move(c, f, npc, actor, move, separation(f.positions[actor].entrant, npc))
        outlook = c.guidance.outlook(key, target)
        options = npc.options
        if f.advanced and not options:
            options = self.repertoire(key, target, responding=True)
        choices = (*options, response("guard"), response("evade"), response("counter"),
                   response("hold"))
        candidates = []
        for reply in choices:
            try:
                row = self.assess(ExchangeAction(key, actor, target, move, reply, **timing))
            except (KeyError, ValueError):
                continue
            side = row.defence
            tired = bool(side.profile.capacity and side.profile.stamina * 4 < side.profile.capacity)
            cost = bool(side.costs) * (2 if hurt or tired else 1)
            tactic = reply.tactic
            score = side.method.technique + side.equipment.equipment - cost
            score += c.expressions.priority(side)
            if f.advanced and visible and reply.art:
                score += min(3, max(0, side.method.guard) + max(0, side.method.technique))
            if tactic == "guard":
                score += 2 + 2 * protect
            if tactic in ("evade", "retreat"):
                if visible and reply.advance_mm and row.lead_us >= 0:
                    score += 1
                score += 1 + escape + 2 * hurt + tired + f.ground.footing - 2 * protect
            if tactic == "counter":
                score += 1 + bold + read - 2 * hurt - 2 * tired
                if not visible or not row.counter or f.sparring and not bold:
                    score -= 5
            if tactic == "parry":
                score += 1 + read + protect
            if tactic in ("yield", "hold"):
                score -= 10
            if visible and row.lead_us < 0 and tactic != "guard":
                score -= 4
            score += outlook.bias(tactic)
            reason = (f"{npc.goal} · {tactic} · observed pattern {read}/2 · "
                      f"{'hurt' if hurt else 'unhurt'} · {'conserving strength' if tired else 'ready'}")
            candidates.append((score, Decision(reply, reason)))
        if not candidates:
            raise ValueError("no legal response to this approach. Review reach, costs and control")
        choice = max(candidates, key=lambda pair: pair[0])[1]
        if (choice.reply.tactic == "hold" and choice.reply not in npc.options and not p.bound_by
                and c.methods.profile(target).stamina is None and move.tactic != "surrender"):
            raise ValueError("measure stamina first or explicitly confirm a passive response")
        return choice

    def initiative(self, key):
        """Read the first possible voluntary response for each fighter, in local minutes."""
        c, f = self._session, self._live(key)
        now = c.reading(c.atlas.place(f.site).world)
        moments = []
        for b, p in f.positions.items():
            if p.status != "engaged" or p.bound_by:
                continue
            try:
                c.harvest._present(b, f.site)
                c.endurance.require(b, "combat")
                delay = c.methods.profile(b, legacy=not f.cultivated).reaction_us * (1 if p.entrant.alert else 2)
            except (ValueError, KeyError):
                continue
            moments.append((b, max(now, p.ready_at) + delay / 60_000_000))
        return tuple(sorted(moments, key=lambda pair: pair[1]))

    def propose(self, key, actor, target, options=None, **circumstances):
        """Rank keeper-authored NPC approaches without consulting an opponent's secret defences."""
        c, f = self._session, self._live(key)
        if f.owners[actor] in c.background.protected():
            raise ValueError("ask the player for a decision")
        npc = f.positions[actor].entrant
        hurt = bool(c.endurance.active(actor))
        goals = npc.goal.casefold()
        candidates = []
        outlook = c.guidance.outlook(key, actor, **circumstances)
        if options is None:
            if not outlook.consider_yield:
                ordered = c.sustained.instruction(key, actor, target)
                if ordered:
                    return ordered
            options = self.repertoire(key, actor)
            if outlook.consider_yield:
                options = (*options, Move("Concede before the next breach.", tactic="surrender"))
        for move in options:
            try:
                # Check feasibility against a passive target. Never commit that assumption.
                row = self.preview(key, actor, target, move, reply=response("hold"))
            except (ValueError, KeyError):
                continue
            side = row.attack
            spent = bool(side.profile.capacity and side.profile.stamina * 4 < side.profile.capacity)
            danger = int(spent) + int(hurt)
            score = side.equipment.equipment + side.method.technique - bool(side.costs) * (1 + danger)
            score += c.expressions.priority(side)
            if f.advanced and row.exposed and any(k in goals for k in ("protect", "save", "guard")):
                score -= 3
            score -= sum(1 for h in f.history[-2:] if h.action.actor == actor
                         and _pattern(h.action.move) == _pattern(move)
                         and h.margin is not None and h.margin < 0)
            if move.tactic in ("withdraw", "escape"):
                score += 3 * danger + 3 * ("escape" in goals) - npc.nerve
            if move.tactic in ("bind", "rescue", "disarm", "interrupt"):
                score += 2 * any(word in goals for word in ("protect", "save", move.tactic))
            if move.tactic in ("attack", "touch"):
                score += 1 + npc.nerve
            if move.tactic == "surrender":
                score -= 4
            score += outlook.bias(move.tactic)
            candidates.append((score, move))
        if not candidates:
            raise ValueError("no available approach fits. Reconsider the objective")
        return max(candidates, key=lambda pair: pair[0])[1]

    def action(self, encounter, actor, target, move, *, reply=None, **timing):
        if reply is None:
            reply = self.decide(encounter, actor, target, move, **timing).reply
        return ExchangeAction(encounter, actor, target, move, reply, **timing)

    def preview(self, *args, **kwargs):
        return self.assess(self.action(*args, **kwargs))

    def step(self, *args, face=None, viewpoint=None, **kwargs):
        from .turns import Clause, Step
        a = self.action(*args, **kwargs)
        row = self.assess(a)
        if not viewpoint:
            protected = self._session.background.protected()
            viewpoint = a.target if self._session.people.owner(a.target) in protected else a.actor
        intent = a.reply.intent if viewpoint == a.target else a.move.intent
        return Step(Clause("act", intent), a, paces=row.paces, face=face)

    def resolve(self, key, encounter, actor, target, move, *, viewpoint=None, **kwargs):
        step = self.step(encounter, actor, target, move, viewpoint=viewpoint, **kwargs)
        turns = self._session.turns
        if viewpoint is None:
            protected = self._session.background.protected()
            viewpoint = target if self._session.people.owner(target) in protected else actor
        words = move.intent if viewpoint == actor else step.action.reply.intent
        turns.plan(key, viewpoint, words, (step,), limits="One exchange, then return control.")
        return turns.run(key)

    def sequence(self, key, actions, *, viewpoint=None):
        """Resolve explicit choices one at a time, stopping at the first new decision."""
        key, actions = label(key), tuple(actions)
        if (not actions or any(type(a) is not ExchangeAction for a in actions)
                or len({a.encounter for a in actions}) != 1
                or viewpoint and any(viewpoint not in (a.actor, a.target) for a in actions)):
            raise ValueError("supply agreed exchanges from one encounter")
        c, results = self._session, []
        for i, a in enumerate(actions, 1):
            f = self.get(a.encounter)
            if f.closed or c.turns.current() or c.intervals.due():
                break
            try:
                outcome = self.resolve(f"{key}/{i}", a.encounter, a.actor, a.target, a.move,
                                       reply=a.reply, elapsed_ms=a.elapsed_ms, warning_ms=a.warning_ms,
                                       evidence=a.evidence, viewpoint=viewpoint)
            except (KeyError, ValueError):
                if not results:
                    raise
                break
            results.append(outcome)
            f = self.get(a.encounter)
            if f.closed or outcome.reason != "complete" or outcome.reminders or not f.history:
                break
            last = f.history[-1]
            if (last.exposed or last.impact and last.impact.injury
                    or a.move.tactic in ("rescue", "bind", "disarm", "break", "interrupt", "withdraw")):
                break
        return tuple(results)

    def _finish(self, event, action, row, face, viewpoint):
        c = self._session
        if row.certain is None and face is None:
            if c.reserves._loading:
                raise ValueError("missing combat die")
            face = 1 + randbelow(20)
        # A compound release may contend for the same ward, formation or channel.
        # Prove the *whole* release against a private copy before writing any part.
        if not c.reserves._loading:
            deepcopy(c, {id(c._journal): list(c._journal)}).combat._apply(event, action, row, face, viewpoint)
        return self._apply(event, action, row, face, viewpoint)

    def _apply(self, event, action, row, face, viewpoint):
        c, f = self._session, self._live(action.encounter)
        a, d, m, r = action.actor, action.target, action.move, action.reply
        goal = f"{f.key} · exchange {len(f.history)+1} · {m.intent}"
        if row.certain is not None:
            result = c.rulings.direct(event, f.owners[a], goal, possible=row.certain, basis=row.reason)
        else:
            c.rulings.frame(event, f.owners[a], goal, scale=f.purpose, stake=m.intent,
                            partial="Gain an opening without settling the objective",
                            danger="Lose the initiative or suffer a prepared counter",
                            terms=row.terms, opponent=f.owners[d], defence=row.resistance)
            result = c.rulings.draw(event, face=face)
        margin = result.margin or 0
        partial = -3 <= margin < 0
        success = result.success and m.tactic != "surrender"
        completed = success and r.tactic != "yield"
        counter = row.counter and margin <= -5
        connected = completed and m.tactic in ("attack", "touch", "bind", "disarm", "break", "interrupt")
        conceding = m.tactic == "surrender" or r.tactic == "yield"
        if not conceding:
            clash = partial and r.tactic in ("guard", "parry")
            row.attack.commit(c, event + "/a", f.site, d, m, r, connected or clash, counter,
                              result.outcome, opponent=row.defence if f.enduring else None)
            row.defence.commit(c, event + "/d", f.site, a, r, m, counter or clash, connected,
                               result.outcome, opponent=row.attack if f.enduring else None)
            if f.enduring:
                c.last_resort.consume(f, a, m)
                c.last_resort.consume(f, d, r)
            if f.attrition:
                c.regeneration.exert(f.key, a, m)
                c.regeneration.exert(f.key, d, r)
        impact = None
        if counter or completed and m.tactic in ("attack", "touch"):
            hit, victim, method = ((row.defence, row.attack, r) if counter
                                   else (row.attack, row.defence, m))
            impact = combat_harm.apply(c, event, victim.body, method, hit.force,
                                       victim.defence(method.kind), victim.equipment.protection,
                                       hit.equipment.penetration, abs(margin) - 5 if counter else margin,
                                       f.sparring, fight=f, reinforced=victim.buffer,
                                       actor=hit.body, incoming=dict(hit.method.costs).get("qi", 0),
                                       committed={s.body: dict(s.costs) for s in (hit, victim)})
            c.incarnations._impact(impact)
            if f.advanced:
                c.integrity.impair(impact)
                if f.attrition and impact.injury:
                    c.regeneration.trauma(impact, method.art, hit.method.scar_path)
        p, q = f.positions[a], f.positions[d]
        seen = readable_move(c, f, q.entrant, a, m, row.distance_mm)
        if f.advanced and not conceding:
            c.expressions.complete(row.attack, connected)
            c.expressions.complete(row.defence, counter)
            if counter:
                c.expressions.scar(f, event, row.defence, a, r,
                                   advance_mm=m.advance_mm if f.enduring and m.tactic != 'withdraw' else 0)
            elif completed:
                c.expressions.scar(f, event, row.attack, d, m)
            if f.enduring:
                c.battlefield_damage.resolve(f, event, row, action, margin, completed, counter)
        now = c.reading(row.world)
        direction = 1 if p.entrant.at_mm <= q.entrant.at_mm else -1
        advance = m.advance_mm if m.tactic != "withdraw" else -m.advance_mm if success else 0
        give = r.advance_mm if not (success or partial) else 0
        if conceding:
            advance = give = 0
        opening = 2 if completed and m.tactic == "feint" else int(partial)
        p = _reset(p, d, now, row.attack, m, direction * advance, int(not success and not partial))
        q = _reset(q, a, now, row.defence, r, direction * give, opening)
        gap = separation(p.entrant, q.entrant)
        if completed and m.tactic == "bind":
            q = replace(q, bound_by=a)
        if completed and m.tactic == "disarm":
            q = replace(q, lost=q.lost + (r.weapon,))
        if completed and m.tactic == "interrupt":
            c.arts.end(m.working, reason=m.intent)
        if completed and m.tactic == "break":
            damage = max(1, row.attack.force + 2 + margin - row.structure)
            c.estates.wear(m.estate, m.facility, damage, reason=m.intent)
        if completed and m.tactic == "rescue":
            friend = f.positions[m.rescue]
            f.positions[m.rescue] = replace(friend, bound_by="", status="rescued")
        if completed and m.tactic == "escape":
            p = replace(p, bound_by="")
        if completed and m.tactic == "withdraw" and gap >= f.ground.escape_mm:
            p = replace(p, status="withdrawn")
        if give and r.tactic == "retreat" and gap >= f.ground.escape_mm:
            q = replace(q, status="withdrawn")
        concession = a if m.tactic == "surrender" else d if r.tactic == "yield" else None
        if concession == a:
            p = replace(p, status="conceded")
        if concession == d:
            q = replace(q, status="conceded")
        f.positions.update({a: p, d: q})
        for who, pos in f.positions.items():
            if pos.bound_by and f.positions[pos.bound_by].status != "engaged":
                f.positions[who] = replace(pos, bound_by="")
        victory = d if counter else a if impact else None
        winner = victory if f.first_touch else None
        text = _consequence(m, success, partial, counter, viewpoint == a, impact, concession == d)
        if f.bout:
            c.bouts.exchange(f.bout, "move", text, position=f"Separation {gap} mm")
            if concession or winner:
                c.bouts.exchange(f.bout, "concede" if concession else "win", text,
                                 actor=f.owners[concession or winner])
        exposed = row.counter_exposed if counter else row.exposed if completed else ()
        closed = ""
        if winner:
            closed = "First touch · " + f.owners[winner]
        elif sum(pos.status == "engaged" for pos in f.positions.values()) < 2 and not exposed:
            closed = "Concession" if concession else "Disengaged"
        if closed and f.attrition:
            c.sustained.close(f)
        c.rulings.settle(event, text)
        source = row.defence if counter else row.attack
        report = ExchangeReport(event, now, action, result.outcome, result.face, result.margin,
                                impact, seen and not conceding, exposed, text, power=source.force,
                                penetration=source.equipment.penetration, counter=counter,
                                scar_path=source.method.scar_path if exposed else "")
        self._fights[f.key] = replace(f, revision=f.revision+1, history=f.history+(report,), closed=closed)
        record = asdict(report)
        if not report.scar_path:
            del record["scar_path"]  # Preserve the exact shape of historical turns.
        if not f.attrition and impact:
            del record["impact"]["interception"]
        if not f.enduring and impact:
            # The turn verifier compares the exact wire shape of historical results.
            del record["impact"]["reinforced"], record["impact"]["warded"]
        self._log("result", f.key, record)
        won = success if viewpoint == a else not success
        return text, ("partial" if partial else "success" if won else "failure"), result.face

    def exposure(self, key, body, *, sheltered, evidence):
        """Settle a bystander in the named area once, using the original release."""
        c, f = self._session, self._live(key)
        body, evidence = label(body), label(evidence)
        if type(sheltered) is not bool or not f.history or body not in f.history[-1].exposed:
            raise ValueError("identify an unresolved exposure and its cover")
        h, p = f.history[-1], f.positions[body]
        if c.people.owner(body) != f.owners[body]:
            raise ValueError("the exposed person's identity has changed")
        first = len(c._journal)
        effects = h.effects
        if not sheltered:
            c.harvest._present(body, f.site)
            m = h.action.reply if h.counter else h.action.move
            actor = h.action.target if h.counter else h.action.actor
            margin = abs(h.margin) - 5 if h.counter else h.margin or 0
            if (body, h.event + "/area") in c.endurance._injuries:
                raise ValueError("the impact has already been applied")
            resistance = c.methods.profile(body).resistance(m.kind) + c.dao.profile(body, None).guard
            shell = c.armaments.commit(body, "guard", armour=p.entrant.armour, zone=m.zone,
                                        kind=m.kind, target=actor, contact=True, result=evidence,
                                        loads=(0, h.power + h.penetration) if f.enduring else None)
            effects += (combat_harm.apply(c, h.event + "/area", body, m, h.power, resistance,
                                          shell.protection, h.penetration, margin, f.sparring, fight=f,
                                          actor=actor),)
            if f.advanced:
                c.integrity.impair(effects[-1])
                if f.attrition and effects[-1].injury:
                    c.regeneration.trauma(effects[-1], m.art, h.scar_path)
        updated = replace(h, exposed=tuple(b for b in h.exposed if b != body), effects=effects)
        self._fights[key] = replace(f, revision=f.revision+1, history=(*f.history[:-1], updated))
        del c._journal[first:]
        self._log("exposure", key, body, sheltered, evidence)

    def brief(self, body):
        """Private facts for the GM. Player views receive only settled, visible consequences."""
        c = self._session
        yield from c.treasures.brief(body)
        yield from c.incarnations.brief(body)
        if c.energy.tracked(body):
            yield from c.energy.brief(body)
        if not any(not f.closed and body in f.positions for f in self._fights.values()):
            for name, injury in c.endurance.active(body).items():
                yield f"{name} · {injury.site} · {injury.function}"
            if c.integrity.tracked(body):
                yield from c.integrity.brief(body)
            if c.armaments._profiles or c.fabrication._jobs:
                yield from c.armaments.brief(body)
            return
        for f in self._fights.values():
            if f.closed or body not in f.positions:
                continue
            yield f"{f.key} · {f.purpose} · {f.ground.name} · visibility {f.ground.visibility_mm} mm"
            try:
                order = self.initiative(f.key)
            except (KeyError, ValueError):
                yield "Check the agreement and participants before resuming."
            else:
                yield "Ready order · " + " → ".join(b for b, _ in order)
            for b, p in f.positions.items():
                yield (f"{b} · {p.status} · {p.entrant.goal} · {p.entrant.at_mm} mm · "
                       f"height {p.entrant.altitude_mm} mm · ready {p.ready_at} · opening {p.opening}")
                if p.entrant.options:
                    yield "Prepared responses · " + ", ".join(o.intent for o in p.entrant.options)
                if p.bound_by or p.lost:
                    yield f"Bound by {p.bound_by or 'nobody'} · disarmed {', '.join(p.lost) or 'none'}"
                try:
                    yield from c.methods.brief(b)
                    if f.advanced:
                        yield from c.integrity.brief(b)
                        yield from c.expressions.brief(f, b)
                    if b != body and c.energy.tracked(b):
                        yield from c.energy.brief(b)
                    if f.enduring:
                        yield from c.last_resort.brief(b)
                        yield from c.defences.brief(f, b)
                    if f.attrition:
                        yield from c.protection.brief(f, b)
                        yield from c.sustained.brief(f, b)
                        yield from c.guidance.brief(f, b)
                    yield from c.armaments.brief(b)
                except (ValueError, KeyError):
                    yield f"Review {b} before resuming."
                for name, injury in c.endurance.active(b).items():
                    yield f"{name} · {injury.site} · {injury.function}"
            stretch = next((s for s in reversed(self._stretches.values())
                            if s.encounter == f.key), None)
            if stretch:
                yield (f"Last sustained effort · {stretch.activity} · {stretch.elapsed} local minutes"
                       + (" · " + ", ".join(stretch.stops) if stretch.stops else ""))
            if f.history:
                h = f.history[-1]
                yield h.text
                if h.impact and (h.impact.warded or h.impact.reinforced):
                    yield (f"{h.impact.body} · reinforcement absorbed {h.impact.reinforced}"
                           f" · ward absorbed {h.impact.warded}")
                if h.exposed:
                    yield "Resolve exposure · " + ", ".join(h.exposed)

    def _replay(self, event):
        match event:
            case ["open" | "engage" | "cultivate" | "endure" | "enter", key, people, purpose, ground, practice, touch, bout, authority]:
                self.open(key, tuple(Fighter.read(p) for p in people), purpose=purpose,
                          ground=Ground(**ground), sparring=practice, first_touch=touch,
                          bout=bout, authority=authority, _legacy=event[0] == "open",
                          _prior=event[0] == "engage", _cultivate=event[0] == "cultivate",
                          _endure=event[0] == "endure")
            case (["sustain", key, encounter, duration, intensity, activity, elapsed, stops] |
                  ["review", _, key, encounter, duration, intensity, activity, elapsed, stops]):
                result = self.sustain(key, encounter, Fraction(duration), activity=activity, intensity=intensity,
                                      review_at=event[1] if event[0] == "review" else ())
                if str(result.elapsed) != elapsed or list(result.stops) != stops:
                    raise ValueError("the time or cause of interruption has changed")
            case ["position", key, body, evidence, recover, changes]:
                self.position(key, body, evidence=evidence, recover=recover, **changes)
            case ["terrain", key, ground, evidence]:
                self.terrain(key, Ground(**ground), evidence=evidence)
            case ["close", key, reason]:
                self.close(key, reason=reason)
            case ["exposure", key, body, sheltered, evidence]:
                self.exposure(key, body, sheltered=sheltered, evidence=evidence)
            case _:
                raise ValueError("resolve exchanges only through authorised turns")


def _reset(p, target, now, side, move, distance, opening):
    entrant = replace(p.entrant, facing=target, alert=True, at_mm=p.entrant.at_mm + distance)
    delay = side.method.recovery + 50 * move.commitment
    return replace(p, entrant=entrant, opening=opening, ready_at=now + Fraction(delay, MS))


def _consequence(m, success, partial, counter, acting, impact, yielded):
    if m.tactic == "surrender":
        return "You concede." if acting else "Your opponent concedes."
    if yielded:
        return "Your opponent concedes." if acting else "You concede."
    if counter:
        text = "The counter reaches you." if acting else "Your counter lands."
    elif partial:
        return "The first move creates an opening, but the objective remains contested."
    elif not success:
        return "Your attempt is stopped." if acting else "You stop the attempt."
    else:
        text = {
            "attack": "The strike lands.", "touch": "A clean touch.",
            "bind": "The hold closes.", "disarm": "The weapon is knocked free.",
            "escape": "The hold breaks.", "rescue": "The companion is pulled clear.",
            "withdraw": "The distance opens.", "advance": "The distance narrows.",
            "break": "The installation takes damage.", "interrupt": "The working breaks.",
            "feint": "The feint draws a response and leaves an opening.",
        }[m.tactic]
    if impact:
        if impact.severity == "touch":
            return ("You touch first." if acting != counter else "Your opponent touches first.")
        text += f" {impact.zone.capitalize()} · {impact.severity}."
    return text
