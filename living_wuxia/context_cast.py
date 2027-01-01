"""XVI.4 and XVI.16. A private cast note assembled from the current books.

The keeper can see positions, plans and authority. Only the separate personal
record can support what a character remembers hearing, thinking or saying.
Looking up a character neither brings them into the scene nor asks them to act.
"""

from dataclasses import dataclass
from heapq import nsmallest
from itertools import islice

from .geography import label
from .harvest import _count
from .personality import _evidence
from .scenes import SceneRecall
from .training import _distinct


@dataclass(frozen=True, slots=True)
class Portrayal:
    actor: str
    name: str
    state: str
    listener: str | None
    private: tuple[str, ...]
    memory: SceneRecall

    def lines(self) -> tuple[str, ...]:
        rows = [f"GM only  ◇  {self.name} · {self.state}", *self.private]
        if self.memory.accounts or self.memory.opinions or self.memory.said_to_listener:
            rows.append(f"{self.name}  ◇  Personal recollection")
        for a in self.memory.accounts:
            rows.append(f"Account · {a.source} — {a.statement}")
        for idea in self.memory.opinions:
            rows.append(f"Personal inference · {idea.conclusion}")
        for words in self.memory.said_to_listener:
            rows.append(f"Already said to this listener · {words}")
        return tuple(rows)

    def render(self) -> str:
        return "\n".join(self.lines())


def _places(c, who):
    """An occupied site alone implies neither recognition nor an audience."""
    if c.people.experience(who).state != "active":
        return set()
    mind = c.people.mind(who)
    return {c.atlas.position(a.body) for a in mind.bodies
            if mind.can_sense(a.body) and not c.turns.travelling(a.body)
            and c.interiors.active(c.atlas.place(c.atlas.position(a.body)).world)}


def _presence(c, actor, listener, limit):
    mind = c.people.mind(actor)
    active = c.people.experience(actor).state == "active"
    for part in sorted(mind.bodies, key=lambda p: p.body not in mind.focus)[:limit]:
        body = c.people.body(part.body)
        place = c.atlas.place(c.atlas.position(part.body))
        here = place.name
        if c.turns.travelling(part.body):
            here = "in transit"
        elif not c.interiors.active(place.world):
            here += " (lost)"
        details = [body.form, here]
        if part.body in c.longevity._clocks:
            age = c.longevity.exposure(part.body).age
            details.append(f"{age // 1} full years")
        if not active or not mind.can_sense(part.body):
            details.append("no perception")
        elif not mind.can_direct(part.body):
            details.append("passive only")
        if part.hold:
            details.append(part.hold)
        details.extend(body.conditions[:limit])
        for injury in tuple(c.endurance.active(part.body).values())[:limit]:
            details.extend((injury.sign, injury.function))
        yield "Body · " + " · ".join(details)
    if listener:
        shared = sorted(_places(c, actor) & _places(c, listener))
        where = ", ".join(c.atlas.place(p).name for p in shared[:limit])
        yield f"Shared site with {c.people.person(listener).name} · {where or 'none confirmed'}"


def _profile(c, actor, limit):
    p = c.people.person(actor)
    if p.occupations:
        first = c.people.person_history(actor)[0].record
        heading = "Occupation at registration" if p.occupations == first.occupations else "Revised occupation"
        yield heading + " · " + ", ".join(p.occupations[:limit])
    for memory in p.upbringing[:limit]:
        yield "Background · " + memory
    if p.development:
        yield "Development · " + p.development
    if actor in c.personality._profiles:
        profiles = c.personality.profiles(actor)
        if len(profiles) > 1:
            yield "Original priorities · " + ", ".join(profiles[0].temperament.priorities)
        current = profiles[-1].temperament
        yield "Current priorities · " + ", ".join(current.priorities)
        if c.people.experience(actor).state == "active":
            reactions = (r for r in current.reactions if _evidence(c, actor, r.when) is not None)
            for reaction in islice(reactions, limit):
                parts = [reaction.reason]
                if reaction.prefer:
                    parts.append("favours " + ", ".join(reaction.prefer))
                if reaction.avoid:
                    parts.append("avoids " + ", ".join(reaction.avoid))
                yield "Present concern · " + " · ".join(parts)
    if c.people.experience(actor).state == "ended":
        return
    offices = c.institutions
    roles = ((school, r) for school in offices._rolls if offices.active(school)
             for r in offices.roles(school, actor))
    for school, role in sorted(roles, key=lambda pair: pair[1].since, reverse=True)[:limit]:
        line = f"Post · {offices.get(school).name} · {role.role}"
        powers = [power for power in role.powers if offices.has(school, actor, power)]
        if powers:
            line += " · " + ", ".join(powers)
        if role.duties:
            line += " · " + " ".join(role.duties[:limit])
        yield line


def _schedule(c, actor, limit):
    """Compare projected delays across clock rates. Keep the dates in local minutes."""
    dates = []
    rates = c._rates()
    for key in c.calendar._versions:
        event = c.calendar.next(key, participant=actor)
        if event is None:
            continue
        world = event.routine.world
        delay = event.start - c.reading(world)
        when = "Under way" if delay <= 0 else "Scheduled"
        text = f"{when} · {world} {event.start}–{event.end} · {event.routine.title}"
        dates.append((delay / rates[world], text))
    for slot in c.background.agenda(owner=actor)[:limit]:
        kind = "Awaiting review" if slot.review else "Plan"
        text = f"{kind} · {slot.world} {slot.at} · {slot.aim}"
        dates.append((slot.projected - c.now, text))
    for _, text in nsmallest(limit, dates):
        yield text


def _recent(c, actor, limit):
    """Read the actual result, including a setback. A future aim predicts no choice."""
    rows = []
    for key, revisions in c.background._plans.items():
        if revisions[-1].owner != actor:
            continue
        if key in c.personality._history:
            for reflection in c.personality._history[key][-limit:]:
                if reflection.aim:
                    result = f"motive · {reflection.motive}"
                    if reflection.primary:
                        result += " · primary action taken"
                    rows.append((reflection.when, reflection.aim, result))
                elif reflection.setbacks:
                    rows.append((reflection.when, ", ".join(reflection.setbacks[:limit]), "setback"))
        else:
            for decision in c.background._decisions[key][-limit:]:
                revision = revisions[decision.revision - 1]
                rows.append((decision.when, revision.ambition.aim, decision.outcome))
    for _, aim, outcome in sorted(rows, key=lambda row: row[0])[-limit:]:
        yield f"Past attempt · {aim} · {outcome}"


def _relationship(c, actor, listener, limit):
    name = c.people.person(listener).name
    history = c.social.history(actor, listener)
    latest = {}
    for row in history:
        previous = latest.pop(row.aspect, None)
        view = row.view if not previous else f"{previous[0]} → {row.view}"
        latest[row.aspect] = row.view, f"Toward {name} · {row.aspect} · {view} · {row.reason}"
    for _, text in tuple(latest.values())[-limit:]:
        yield text
    for event in c.relationships.history(actor, listener)[-limit:]:
        if event.event not in ("speech", "report"):
            yield f"Encounter with {name} · {event.event} · {event.detail}"


def portrayal(c, actor, subjects=(), *, listener=None, limit=4) -> Portrayal:
    """Read a person by identity, with an optional distinct conversational partner.

    The limit applies per strand. With no subjects, use the topics of this
    person's own last account, even if the player heard something else.
    """
    limit = _count(limit)
    actor, subjects = label(actor), _distinct(subjects)
    if listener is not None:
        listener = label(listener)
        if listener == actor:
            raise ValueError("choose a different listener")
    person = c.people.person(actor)
    state = c.people.experience(actor).state
    details = [*_presence(c, actor, listener, limit), *_profile(c, actor, limit)]
    if state != "ended":
        details.extend(_schedule(c, actor, limit))
    details.extend(_recent(c, actor, limit))
    if listener:
        details.extend(_relationship(c, actor, listener, limit))
    memory = c.scenes.ground(actor, *subjects, listener=listener)
    excerpt = SceneRecall(memory.accounts[-limit:], memory.opinions[-limit:],
                          memory.toward[-limit:], memory.said_to_listener[-limit:])
    return Portrayal(actor, person.name, state, listener, tuple(details), excerpt)
