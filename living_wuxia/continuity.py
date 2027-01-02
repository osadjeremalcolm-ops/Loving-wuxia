"""XVI.4, 14 and 16. Prepare a turn from one verified stop without playing it."""

from dataclasses import dataclass, field

from .context_cast import Portrayal, _schedule, portrayal
from .context_recall import Recall, recall
from .context_threads import Threads, _address
from .context_turn import TurnSnapshot, snapshot
from .harvest import _count
from .scenes import Still
from .training import _distinct
from .turns import Step


@dataclass(frozen=True, slots=True)
class Context:
    """This object contains only what the viewpoint may read."""

    scene: Still
    work: TurnSnapshot
    memory: Recall
    reminders: tuple[str, ...]
    previous_visit: Still | None

    def render(self):
        lines = [self.scene.render(), *self.work.lines()]
        if prior := self.previous_visit:
            lines.append(f"Previous visit · {prior.location} · {prior.clock}")
            lines.append(prior.moment)
            if prior.last and prior.last is not self.scene.last:
                lines.append(f"{prior.last.source} — {prior.last.statement}")
        if self.reminders:
            lines.extend(("Open threads", *self.reminders))
        seen = {id(self.scene.last), id(prior.last) if prior else None}
        past = [entry.render() for entry in self.memory.entries if id(entry.account) not in seen]
        if past or self.memory.omitted:
            lines.extend(("Earlier accounts", *past))
            if self.memory.omitted:
                lines.append(f"{self.memory.omitted} more in memory.")
        return "\n".join(lines)


@dataclass(frozen=True, slots=True)
class Briefing:
    """Never render this to a player. The Context is safe to pass on its own."""

    player: Context
    instructions: tuple[str, ...]
    facts: tuple[str, ...]
    cast: tuple[Portrayal, ...]
    _revision: int = field(repr=False)

    def render(self):
        lines = ["GM only  ◇  Current viewpoint", self.player.render(),
                 "GM only  ◇  Scope of the instruction", *self.instructions]
        if self.facts:
            lines.extend(("GM only  ◇  Established records", *self.facts))
        for actor in self.cast:
            lines.extend(actor.lines())
        return "\n".join(lines)


def _instructions(c, owner, body, limit):
    permission = c.directions.scope(owner)
    yield "Delegated · " + (", ".join(permission.allows) or "none")
    yield "Boundary · " + permission.limits
    yield from _schedule(c, owner, limit)
    for key in c.directions.outstanding(owner):
        order = c.directions.order(key)
        if order.actor != body:
            continue
        if order.intention:
            yield f"Original instruction · {order.intention}"
        yield f"Limits · {order.limits}"
        if c.turns.current() == key:
            yield "Stop for · " + c.turns.get(key).interrupt_for
        i = len(c.directions.completed(key))
        part = order.parts[i]
        yield f"Unresolved {part.kind} · {part.text}"
        if listener := order.listeners[i]:
            yield "Intended listener · " + c.people.person(listener).name
        if part.agreement:
            answers = {r.person: r.decision for r in c.social.answers(part.agreement)}
            state = "agreed" if c.social.agreed(part.agreement) else "unconfirmed"
            if "decline" in answers.values():
                state = "declined"
            yield f"Terms {state} · {c.social.proposal(part.agreement).terms}"
    for offer in c.requests.pending():
        if offer.guest == body:
            yield f"Still awaiting a decision · {offer.source} — {offer.words}"


class Continuity(Threads):
    def __init__(self, session):
        super().__init__(session)
        self._visits = {}
        self._previous = None

    def _visit(self, owner, body, place, stop):
        """A prior visit needs this actual site and a new arrival, even after reload."""
        c = self._session
        self._previous = None
        if c.turns.travelling(body):
            return
        key = owner, body, place
        arrived = c.atlas.arrived(body)
        if past := self._visits.get(key):
            self._previous = past[1] if past[0] != arrived else past[2]
        self._visits[key] = (arrived, stop, self._previous)

    def _focus(self, subjects):
        if subjects:
            return _distinct(subjects)
        c = self._session
        last = c.scenes.resume().last
        if last:
            return (last.subject,)
        rows = c._accounts.get(c.scenes.player())
        return (rows[-1].subject,) if rows else ()

    def _reminders(self, focus, limit, memory):
        c, owner = self._session, self._session.scenes.player()
        site = c.atlas.position(c.scenes.body())
        other = _address(c) if self._open.get(owner) else None
        listener = c.people.owner(other) if other else None
        visible = {id(e.account) for e in memory.entries}
        current = c.scenes.resume()
        visible.add(id(current.last))
        if self._previous:
            visible.add(id(self._previous.last))
        candidates = []
        for row in self._open.get(owner, {}).values():
            update = None
            if row.subject:
                positions = c.scenes._topics[owner][row.subject]
                if len(positions) > row.index + 1:
                    update = c._accounts[owner][positions[-1]]
            now = c.reading(row.world)
            due = row.due is not None and row.due <= now and row.notified is None
            partner = row.speaker is not None and listener == row.speaker
            relevant = row.subject in focus
            priority = (due, partner, relevant, update is not None, row.site == site, row.when)
            parts = [row.key, row.location]
            if row.notified is not None:
                parts.append("reminder shown")
            elif row.due is not None:
                parts.append("due" if due else f"in {row.due - now} min there")
            if partner:
                parts.append("speaker here")
            quoted = row.subject and id(c._accounts[owner][positions[row.index]]) in visible
            if (not quoted and row.excerpt != current.moment
                    and row.excerpt not in current.moment.splitlines()
                    and not any(s.endswith(" · " + row.excerpt) for s in current.moment.splitlines())):
                parts.append(row.excerpt)
            if update is not None and id(update) not in visible:
                parts.append(f"Later · {update.source} — {update.statement}")
            candidates.append((priority, " · ".join(parts)))
        candidates.sort(key=lambda pair: pair[0], reverse=True)
        for _, line in candidates[:limit]:
            yield line
        if len(candidates) > limit:
            yield f"{len(candidates) - limit} more open threads."

    def player(self, *subjects, limit=6, partner=None):
        """Use personal accounts only. Name subjects for a change of conversation."""
        c, limit = self._session, _count(limit)
        owner, still = c.scenes.player(), c.scenes.resume()
        focus = self._focus(subjects) if partner is None else _distinct(subjects)
        memory = recall(c, owner, focus, limit=limit, partner=partner)
        return Context(still, snapshot(c), memory, tuple(self._reminders(focus, limit, memory)),
                       self._previous)

    def keeper(self, *subjects, cast=None, limit=4):
        """Recover a GM briefing. Default to the observed company at the last stop."""
        c, limit = self._session, _count(limit)
        owner, body = c.scenes.player(), c.scenes.body()
        focus = self._focus(subjects)
        if cast is None:
            others = [c.people.owner(b) for b, _ in c.scenes._company]
            others.extend(c.people.owner(o.speaker) for o in c.requests.pending() if o.guest == body)
            cast = tuple(a for a in dict.fromkeys(others) if a != owner)[:limit]
        actors = tuple(portrayal(c, who, focus, listener=owner, limit=limit)
                       for who in _distinct(cast))
        topics = focus
        if (not subjects and "origin" in c._facts and "origin" not in focus
                and c.lives.current(owner).get("origin") == "world"):
            topics = (*focus, "origin")
        facts = tuple(f"{topic} · {c.fact(topic)}" for topic in topics if topic in c._facts)
        if c.economy.keys() or c.estates.keys():
            from .living_world import local_brief
            facts += tuple(local_brief(c, body, focus))
        from .dao_origins import dao_brief
        facts += tuple(dao_brief(c, (owner, *(a.actor for a in actors))))
        facts += tuple(c.combat.brief(body))
        return Briefing(self.player(*focus, limit=limit), tuple(_instructions(c, owner, body, limit)),
                        facts, actors, len(c._journal))

    def _check(self, briefing):
        c = self._session
        # Identity also rejects a different branch with the same date and event count.
        if (not isinstance(briefing, Briefing) or len(c._journal) != briefing._revision
                or c.scenes.resume() is not briefing.player.scene):
            raise ValueError("prepare a fresh briefing from this campaign before acting")
        return c

    def play(self, briefing, *, key, words, steps, limits, **options):
        """Bind a fresh free-form plan to the exact stop the GM used to prepare it."""
        c = self._check(briefing)
        return c.turns.submit(key=key, words=words, limits=limits,
                              steps=[s.record() if isinstance(s, Step) else s for s in steps],
                              **options)

    def reply(self, briefing, decision, words, *, advance=False):
        """Resolve only the invitation the keeper actually reviewed."""
        c = self._check(briefing)
        return c.requests.turn(decision, words, advance=advance)

    def continue_turn(self, briefing, *, limit=256):
        """Resume already authorised work, preserving any pending decision."""
        return self._check(briefing).requests.play_on(limit=limit)
