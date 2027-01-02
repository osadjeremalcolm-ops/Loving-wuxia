"""Meter a demonstrated working in an encounter, on the existing local clock."""

from collections import Counter
from dataclasses import asdict, dataclass, replace
from fractions import Fraction

from .combat_moves import Move
from .combat_orders import choose, command
from .endurance import Pace
from .energy import _ratio
from .energy_scale import capacity
from .geography import label
from .training import _distinct

_OUTPUT = {"minimal": Fraction(1, 10), "relaxed": Fraction(1, 4), "standard": 1,
           "high": 2, "extreme": 4, "overdrive": 8, "unsafe": 16}
_MODES = ("sustained", "channelled", "autonomous", "linked", "staged", "accumulating")


@dataclass(frozen=True, slots=True)
class Maintenance:
    mode: str
    intensity: str
    units: int
    factor: Fraction
    links: tuple
    conditions: tuple
    opponent: str
    pressure: int
    counter: str
    zone: str
    review_after: Fraction | None
    evidence: str


class Sustained:
    """The art owns the release. Only its continuing, unprepaid work is billed here."""

    def __init__(self, session):
        self._session = session
        self._terms = {}
        self._commands = {}
        self._pushes = {}

    def push(self, encounter, body, art, aspect, *, steps=1, evidence):
        """Commit a choice for the coming exchange. Only an actual release spends it."""
        body, art, aspect, evidence = map(label, (body, art, aspect, evidence))
        c = self._session
        f = c.combat._live(encounter)
        if (not f.attrition or f.positions[body].status != "engaged" or c.turns.current()
                or c.intervals.current() or c.intervals.due() or any(h.exposed for h in f.history)
                or c.people.owner(body) != f.owners[body] or c.energy._rank(body) < 1
                or art not in c.methods._methods or art not in c.arts.repertoire(f.owners[body])
                or type(steps) is not int or not 0 <= steps <= 3
                or aspect not in ("force", "guard", "speed", "reach", "area", "penetration")):
            raise ValueError("choose a learned combat method and up to three increments")
        self._pushes[f.key, body] = f.revision, art, aspect, steps
        c._journal.append(["sustained", "push", f.key, body, art, aspect, steps, evidence])

    def release(self, fight, body, art, method, gear, conditions):
        entry = self._pushes.get((fight.key, body))
        if not entry or entry[:2] != (fight.revision, art) or not entry[-1]:
            return method, gear, ()
        c = self._session
        _, _, aspect, steps = entry
        c.endurance.require(body, "exertion")
        rank = c.energy._rank(body)
        if rank == 1:
            pool, scale = "stamina", c.reserves.get(body, "stamina").capacity
        else:
            if not c.energy.tracked(body):
                raise ValueError("measure this body's release capacity first")
            p = c.energy.profile(body)
            pool, scale = "qi", capacity(rank) / (p.control * p.purity)
        # The same gain costs progressively more. Large existing releases also
        # scale with their original commitment, including any gathered portion.
        initial = dict(method.costs).get(pool, 0)
        path = ()
        if pool == "qi" and c.energy.scaled(body, art):
            price = c.energy.price(body, art, conditions=conditions)
            initial, path = price.total, price.path
        increment = max(scale / 400, initial / 4)
        if aspect in ("reach", "area", "speed"):
            field = "activation" if aspect == "speed" else aspect
            base = getattr(method, field)
            if not base:
                raise ValueError("amplify an existing measured property")
            if aspect == "speed":
                value = max(1, (base * 4 + 3 + steps) // (4 + steps))
                if value >= base:
                    raise ValueError("no measurable speed gain at this output")
            else:
                value = base * Fraction(4 + steps, 4)
                if aspect == "area":
                    increment = max(increment, initial * ((value / base)**2 - 1) / steps**2)
            method = replace(method, **{field: value})
        elif aspect == "penetration":
            gear = replace(gear, penetration=gear.penetration + steps)
        else:
            method = replace(method, **{aspect: getattr(method, aspect) + steps})
        cost = increment * steps**2
        if path:
            c.energy._flow(body, path, dict(method.costs).get(pool, 0) + cost)
        note = f"Extra output · {aspect} +{steps} · {cost} {pool}"
        return replace(method, notes=(*method.notes, note)), gear, ((pool, cost),)

    def running(self):
        """Raw clock jumps would bypass this encounter's metered commitments."""
        c = self._session
        for encounter, key in self._terms:
            if c.arts.active(key) and self.active(encounter, c.arts.get(key).body):
                return True
        return False

    def active(self, encounter, body):
        c, f = self._session, self._session.combat.get(encounter)
        if f.closed or f.positions[body].status != "engaged":
            return ()
        return tuple(key for fight, key in self._terms if fight == f.key
                     and c.arts.get(key).body == body and c.arts.active(key))

    def direct(self, encounter, working, target, *priorities, evidence):
        """Give a live autonomous working an ordered list of (cue, Move) permissions."""
        c = self._session
        f = c.combat._live(encounter)
        body = c.arts.get(working).body
        if (working not in self.active(encounter, body)
                or self._terms[encounter, working][1].mode != "autonomous"
                or c.turns.current() or c.intervals.current() or c.intervals.due()
                or any(h.exposed for h in f.history)):
            raise ValueError("direct a live autonomous working between decisions")
        self.paces(f)
        order = command(c, f, working, target, priorities, evidence)
        self._commands[encounter, working] = order
        c._journal.append(["standing_command", "direct", encounter, working, asdict(order)])
        return order

    def recall(self, encounter, working, *, reason):
        """Cancel the orders without dismissing or refunding the working."""
        c, reason = self._session, label(reason)
        if ((encounter, working) not in self._commands or c.turns.current()
                or c.intervals.current() or c.intervals.due()):
            raise ValueError("recall an existing order between decisions")
        del self._commands[encounter, working]
        c._journal.append(["standing_command", "recall", encounter, working, reason])

    def instruction(self, encounter, body, target, *, incoming=None, **timing):
        """Read the first currently feasible instruction. No orders implies no choice."""
        c = self._session
        if not self._commands or c.turns.current() or c.intervals.current() or c.intervals.due():
            return None
        f = c.combat._live(encounter)
        for key in self.active(encounter, body):
            order = self._commands.get((encounter, key))
            if order:
                move = choose(c, f, body, target, order, incoming, timing)
                if move:
                    return move
        return None

    def maintain(self, encounter, working, *, evidence, mode="sustained", intensity="standard",
                 units=1, factor=1, links=(), conditions=(), opponent="", pressure=0,
                 counter="", zone="torso", review_after=None):
        """Set or revise a running rate. A contact requires an actual, supported answer."""
        c = self._session
        f = c.combat._live(encounter)
        encounter, working, evidence, zone = map(label, (encounter, working, evidence, zone))
        w = c.arts.get(working)
        if (not f.attrition or not c.arts.active(working) or w.place != f.site
                or w.body not in f.positions or f.positions[w.body].status != "engaged"
                or c.turns.current() or c.intervals.current()):
            raise ValueError("set maintenance on a live local working between decisions")
        links, conditions = _distinct(links), _distinct(conditions)
        if (mode not in _MODES or intensity not in _OUTPUT or type(units) is not int or units < 1
                or working in links or (mode == "linked" and not links)):
            raise ValueError("choose a supported mode, output and number of units")
        opponent, counter = (label(v) if v != "" else "" for v in (opponent, counter))
        if (type(pressure) is not int or not 0 <= pressure <= 8 or bool(pressure) != bool(opponent)
                or (counter and not opponent)):
            raise ValueError("identify the opposing contact and its sustained pressure")
        if review_after is not None:
            review_after = _ratio(review_after, "seconds to the next stage")
        entry = Maintenance(mode, intensity, units, _ratio(factor), links, conditions,
                            opponent, pressure, counter, zone, review_after, evidence)
        previous = self._terms.get((encounter, working))
        stamp = c.energy._stamp(w.body)
        if previous and previous[0] != stamp:
            raise ValueError("re-establish the working after changing vessel, place or attainment")
        # Check all simultaneous paths before publishing the new terms.
        clock = c.reading(c.atlas.place(f.site).world)
        terms = {**self._terms, (encounter, working): (stamp, entry, clock)}
        self._meter(f, terms, reviewing=True)
        self._terms = terms
        if mode != "autonomous":
            self._commands.pop((encounter, working), None)
        c._journal.append(["sustained", encounter, working, asdict(entry)])
        return entry

    def close(self, fight):
        """End the metered workings with their encounter. Independent effects survive."""
        for encounter, key in self._terms:
            if encounter == fight.key and self._session.arts.active(key):
                self._session.arts.end(key, reason="The maintained contest ended")

    def _support(self, f, key, stamp, entry, ends):
        c = self._session
        w = c.arts.get(key)
        b = w.body
        a = c.arts.ability(w.ability)
        rank = c.energy._rank(b)
        if (stamp != c.energy._stamp(b) or w.person != f.owners[b] or rank < 1
                or c.dao.missing(b, w.ability)
                or rank > 16 and not f.authority or rank > 1 and not c.energy.tracked(b)
                or not set(a.expressions) <= c.gifts.expressions(b)
                or c.inner_worlds.missing(w.ability) or c.interiors.assess(f.site, laws=a.laws).missing_laws
                or any(not c.arts.active(k) or (support := c.arts.get(k)).place != f.site
                       or c.dao.missing(support.body, support.ability) for k in entry.links)):
            raise ValueError("restore the working's support or end it")
        uses = [w.ability, a.action, *a.functions, *a.occupies, *a.expressions]
        if a.focus or entry.mode == "channelled":
            uses.append("concentration")
        if entry.intensity in ("overdrive", "unsafe"):
            uses.append("exertion")
        uses = tuple(dict.fromkeys(uses))
        c.endurance.require(b, *uses)
        if c.progression.sealed(w.person, *uses):
            raise ValueError("the maintained function is sealed")
        world = c.atlas.place(f.site).world
        for function in a.functions:
            end = c.progression.available_until(w.person, function)
            if end is not None:
                ends.append((c.reading(world) + (end - c.now) * c._rates()[world],
                             key + " · " + function + " withdrawn"))
        for support in (key, *entry.links):
            work = c.arts.get(support)
            if work.until is not None:
                ends.append((work.until, "working " + support))
            if work.closes is not None:
                ends.append((c.reading(world) + (work.closes - c.now) * c._rates()[world],
                             "conduit " + support))

    def _price(self, work, entry, count):
        c, body, art = self._session, work.body, work.ability
        rank, prepaid, path = c.energy._rank(body), False, ()
        if rank == 1:
            base = c.reserves.get(body, "stamina").capacity / 600
        else:
            scale = 1
            if c.energy.scaled(body, art):
                view = c.energy.price(body, art, conditions=entry.conditions)
                rank, path = view.rank, view.path
                scale = c.energy._arts[art][2] if art in c.energy._arts else 1
                scale *= view.total / view.base
                prepaid = view.tier == "domain"
            base = c.energy.cost(body, "upkeep", rank=rank, factor=scale)
        # One prepared formation can govern a swarm. Unrelated workings divide attention.
        dao = c.dao.profile(body, art)
        if rank > 1 and not c.energy.scaled(body, art):
            # A scaled release already carries refinement through total/base.
            base *= Fraction(100 - dao.saving, 100)
        load = _OUTPUT[entry.intensity] * entry.units * entry.factor
        load *= Fraction(10 + dao.pressure, 10)
        control = c.energy.profile(body).control if rank > 1 else 1
        strain = 1 + Fraction(count - 1, 4) / control
        return base * max(0, load * strain - int(prepaid)), path

    def _contest(self, body, pressure):
        # One local minute of unchanged pressure costs one equivalent impact.
        c = self._session
        n = c.energy._rank(body)
        if n == 1:
            store = c.reserves.get(body, "stamina").capacity
        else:
            p = c.energy.profile(body)
            store = capacity(n) / (p.control * p.purity)
        return store * Fraction(pressure ** 2, 80_000)

    def _meter(self, f, terms, *, reviewing=False):
        c = self._session
        ends, protected, rates, channels = [], set(), {}, {}
        if not f.attrition or not terms:
            return (), (), protected
        live = {k: v for (enc, k), v in terms.items() if enc == f.key and c.arts.active(k)
                and f.positions[c.arts.get(k).body].status == "engaged"}

        loads = Counter(c.arts.get(k).body for k in live)

        def add(body, amount, path=()):
            if amount:
                rates[body] = rates.get(body, 0) + amount
                for channel in path:
                    channels[body, channel] = channels.get((body, channel), 0) + amount

        for key, (stamp, entry, clock) in live.items():
            self._support(f, key, stamp, entry, ends)
            if entry.review_after:
                at = clock + entry.review_after / 60
                if not reviewing and at <= c.reading(c.atlas.place(f.site).world):
                    raise ValueError("reassess the next stage of " + key)
                ends.append((at, key + " · stage review"))
            w = c.arts.get(key)
            b, other = w.body, entry.opponent
            bill, path = self._price(w, entry, loads[b])
            if other:
                team = f.positions[b].entrant.team
                if (other == b or other not in f.positions or f.positions[other].status != "engaged"
                        or team and f.positions[other].entrant.team == team):
                    raise ValueError("reassess the opposing contact")
                c.harvest._present(other, f.site)
                if c.people.owner(other) != f.owners[other]:
                    raise ValueError("reassess the opposing practitioner")
                bill += self._contest(b, entry.pressure)
                if entry.counter:
                    if (entry.counter not in live or c.arts.get(entry.counter).body != other
                            or live[entry.counter][1].opponent == b):
                        raise ValueError("identify a live opposing working once per contest")
                    _, counter_path = self._price(c.arts.get(entry.counter),
                                                  live[entry.counter][1], loads[other])
                    add(other, self._contest(other, entry.pressure), counter_path)
                else:
                    method = c.methods.get(w.ability)
                    guard = c.protection.quote(f, other, method.kind or "blunt", entry.pressure,
                                               zone=entry.zone, actor=b, art=w.ability, steady=True,
                                               area=bool(method.area))
                    if not guard or guard.remaining:
                        raise ValueError("resolve the uncovered pressure as a combat exchange")
                    add(guard.guardian, guard.spent / 60)
                    protected.add((guard.guardian, guard.pool))
                    until = c.protection.expiry(guard.guardian, guard.art)
                    if until is not None:
                        ends.append((until, guard.art + " · protection expires"))
            add(b, bill, path)
        for (body, channel), draw in channels.items():
            c.energy._flow(body, (channel,), draw)
        paces = []
        for b, draw in rates.items():
            qi = c.energy._rank(b) > 1
            pace = Pace(b, "qi" if qi else "stamina", Fraction(1, 60), draw=draw,
                        uses=("circulate",) if qi else ("combat",))
            c.endurance._supply(pace)
            paces.append(pace)
        return tuple(paces), tuple(dict.fromkeys(ends)), protected

    def paces(self, fight):
        return self._meter(fight, self._terms)[0]

    def _combine(self, base, additions):
        c = self._session
        combined = {(p.body, p.pool): p for p in base if p}
        for extra in additions:
            key = extra.body, extra.pool
            if key in combined:
                prior = combined[key]
                extra = replace(extra, draw=extra.draw + prior.draw / (prior.per * 60),
                                uses=tuple(dict.fromkeys((*prior.uses, *extra.uses))))
            c.endurance._supply(extra)
            combined[key] = extra
        return combined

    def _limits(self, paces, protected, now):
        c = self._session
        for p in paces:
            pool = c.reserves.get(p.body, p.pool)
            floor = c.protection.floor(p.body, steady=True) if (p.body, p.pool) in protected else 0
            free = pool.amount - floor
            if free < 0:
                raise ValueError("the protected reserve has been reached")
            rate = p.draw / (60 * p.per)
            if p.pool == "qi" and c.renewal_flow.connected(p.body):
                seconds = c.renewal_flow.status(p.body).exhaustion(free, rate)
            else:
                seconds = free / rate
            if seconds is not None:
                yield now + seconds / 60, p.body + " · " + p.pool + (" floor" if floor else " exhausted")

    def stretch(self, fight, base, now):
        additions, ends, protected = self._meter(fight, self._terms)
        combined = self._combine(base, additions)
        guarded = (combined[key] for key in sorted(protected)
                   if self._session.protection.floor(key[0], steady=True))
        limits = tuple(self._limits(guarded, protected, now))
        if any(end <= now for end, _ in limits):
            raise ValueError("reassess protection at the reserve floor")
        return tuple(combined.values()), ends + limits

    def exchange(self, fight, atk, defence, start, duration, now):
        additions, ends, protected = self._meter(fight, self._terms)
        if not additions and not ends:
            return atk, defence, ()
        if any(end <= start + duration for end, _ in ends):
            raise ValueError("a maintained support expires first, shorten the exchange or sustain")
        combined = self._combine((atk.pace, atk.qi_pace, defence.pace, defence.qi_pace), additions)
        touched = [combined[p.body, p.pool] for p in additions]
        limits = self._limits(touched, protected, now)
        if any(end < start + duration for end, _ in limits):
            raise ValueError("a sustained output reaches its limit before the exchange")

        def adjust(side):
            return replace(side, pace=combined.pop((side.body, "stamina"), None),
                           qi_pace=combined.pop((side.body, "qi"), None))
        return adjust(atk), adjust(defence), tuple(combined.values())

    def brief(self, fight, body):
        for key in self.active(fight.key, body):
            entry = self._terms[fight.key, key][1]
            yield f"Maintaining {key} · {entry.mode} · {entry.intensity} × {entry.units}"
            if order := self._commands.get((fight.key, key)):
                rules = " → ".join(f"{cue} · {move.intent}" for cue, move in order.priorities)
                yield f"{key} against {order.target} · {rules}"
        try:
            for pace in self.paces(fight):
                if pace.body == body:
                    yield f"Additional maintenance · {pace.draw} {pace.pool} per local second"
        except (KeyError, ValueError) as exc:
            yield f"Reassess sustained support · {exc}"

    def _replay(self, event):
        match event:
            case ["direct", encounter, working, dict() as data]:
                rules = tuple((cue, Move(**move)) for cue, move in data["priorities"])
                self.direct(encounter, working, data["target"], *rules, evidence=data["evidence"])
            case ["recall", encounter, working, reason]:
                self.recall(encounter, working, reason=reason)
            case ["push", encounter, body, art, aspect, steps, evidence]:
                self.push(encounter, body, art, aspect, steps=steps, evidence=evidence)
            case [encounter, working, dict() as terms]:
                self.maintain(encounter, working, **terms)
            case _:
                raise ValueError("unknown maintenance event")
