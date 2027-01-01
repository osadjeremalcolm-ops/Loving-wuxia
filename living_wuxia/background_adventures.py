"""An account can motivate a visit. Only a real encounter can earn a place."""

from dataclasses import KW_ONLY, dataclass

from .background_careers import _occupied
from .background_news import _check, _latest
from .background_trade import _purse
from .geography import _fields, label
from .routines import Routine


@dataclass(frozen=True, slots=True)
class Approach:
    """Try to take a place, including an honest attempt on an outdated report."""

    lead: str
    belief: str
    intent: str
    _: KW_ONLY
    source: str = ""
    statement: str = ""
    question: str = ""

    def __post_init__(self):
        _fields(self, required=("lead", "belief", "intent"))
        if self.source != "":
            _fields(self, required=("source",))
        if self.statement != "":
            label(self.statement)
        if self.question != "":
            _fields(self, required=("question",))

    def validate(self, c, body, place):
        if c.adventures.offer(self.lead).place != place:
            raise ValueError("make the approach at the actual site")

    def prompt(self, c, owner):
        site = c.adventures.offer(self.lead)
        _, report = _latest(c, owner, site.subject)
        if (not report or self.source and self.source != report.source
                or self.statement and self.statement != report.statement):
            return ""
        return f"{owner} heard “{report.statement}” from {report.source} at {report.received}."

    def claims(self, c, body, place):
        return (f"lead/{self.lead}",)

    def blocked(self, c, body, place, protected):
        owner = c.people.owner(body)
        if owner in protected:
            return "The traveller must decide for themselves."
        if not self.prompt(c, owner):
            return "No matching report or observation."
        state = c.adventures.state(self.lead)
        if state == "latent":
            return "There is no encounter here yet."
        if owner in c.leads.accepted(self.lead):
            return "This person has already taken a place."
        # Early arrivals may return once the doors open. An old visit through
        # Investigate is not an attempt to take the place.
        if state != "open" and (self.lead, owner, state) in c.adventures._visits:
            return "Already encountered this state of the opening."
        agreement = c.adventures.offer(self.lead).agreement
        if state == "open" and agreement:
            if not c.social.agreed(agreement) or owner not in c.social.proposal(agreement).participants:
                return "The terms still need the participants' agreement."
        return ""

    def succeeds(self, c):
        return c.adventures.state(self.lead) == "open"

    def apply(self, c, body, place, key, reason):
        self.validate(c, body, place)
        _check(self, c, body, place)
        owner = c.people.owner(body)
        site = c.adventures.offer(self.lead)
        index, report = _latest(c, owner, site.subject)
        state = c.adventures.state(self.lead)
        if not any((r.received, r.source, r.statement, r.belief, r.intent) ==
                   (report.received, report.source, report.statement, self.belief, self.intent)
                   for r in c.leads.choices(self.lead, owner)):
            c.leads.interest(self.lead, owner, index=index, belief=self.belief, intent=self.intent)
        observation = {
            "early": "The opening has yet to begin.",
            "open": "I took a place.",
            "closed": "The opening was withdrawn.",
            "filled": "All places were taken.",
            "expired": "The window had passed.",
        }[state]
        c.leads.encounter(self.lead, body, approach=self.intent, outcome=observation,
                          accepted=state == "open")
        c.adventures._visits.add((self.lead, owner, state))
        c.tell(owner, f"arrival/{self.lead}", place, observation)
        question = f" {self.question}" if state == "open" and self.question else ""
        return f"{owner} at {place} — {observation}{question}"


@dataclass(frozen=True, slots=True)
class Undertake:
    """Settle a specific method authorised for this opening and version of the site."""

    lead: str
    method: str

    def __post_init__(self):
        _fields(self, required=("lead", "method"))

    def validate(self, c, body, place):
        if c.adventures.offer(self.lead).place != place:
            raise ValueError("pursue the opportunity at its site")
        m = c.adventures.method(self.lead, self.method)
        if m.cost:
            c.reserves.get(body, m.pool)

    def prompt(self, c, owner):
        if c.adventures.state(self.lead) != "latent" and owner in c.leads.accepted(self.lead):
            return f"{owner} took a place on {self.lead}."
        return ""

    def claims(self, c, body, place):
        m = c.adventures.method(self.lead, self.method)
        keys = [f"lead/{self.lead}"]
        if m.reward:
            keys.extend((f"account/{m.fund}", f"account/{c.people.owner(body)}"))
        if m.legacy:
            keys.append(f"legacy/{m.legacy}")
        keys.append(f"site/{place}")
        return tuple(keys)

    def succeeds(self, c):
        return c.adventures.method(self.lead, self.method).result == "success"

    def blocked(self, c, body, place, protected):
        owner = c.people.owner(body)
        if owner in protected or not self.prompt(c, owner):
            return "This person must have taken a place of their own."
        prospect = c.leads.get(self.lead)
        world = c.atlas.place(place).world
        now = c.reading(world)
        if c.leads.closure(self.lead) or (prospect.closes is not None and now >= prospect.closes):
            return "The window for work has closed."
        entry = next(row for row in c.leads.meetings(self.lead)
                     if row.observer == owner and row.accepted)
        if entry.body != body:
            return "This body did not enter."
        past = c.adventures.results(self.lead, owner)
        if any(row.result == "success" or row.method == self.method for row in past):
            return "Already finished or tried this method."
        m, prepared, version = c.adventures._methods[self.lead, self.method]
        changes = c.surveys._sites.get(place, ())
        if m.requires_site:
            if not changes or changes[-1].state != m.requires_site:
                return "The required conditions at the site are absent."
            prepared = max(prepared, changes[-1].when)
        elif version != len(changes):
            return "The site has changed. Reassess the method."
        since = max(entry.when, prepared, c.atlas.arrived(body),
                    past[-1].when if past else entry.when)
        if m.signs:
            visits = c.traces.visits(owner)
            for sign in m.signs:
                seen = next((v for v in visits if v.site == place and sign in v.found), None)
                if not seen:
                    return "This approach needs firsthand evidence at the site."
                since = max(since, seen.when)
        if m.needs:
            try:
                since = max(since, *(c.progression.available_since(owner, f) for f in m.needs))
            except (ValueError, KeyError):
                return "A required function is unavailable."
        try:
            uses = dict.fromkeys((self.method, *m.needs))
            since = max(since, c.endurance.usable_since(body, *uses))
            if m.cost:
                c.reserves.check(body, {m.pool: m.cost})
        except ValueError as exc:
            return str(exc)
        if now - c.history.reading_at(world, since) < m.minutes or _occupied(c, owner, place, m.minutes):
            return "Need an uninterrupted interval after admission and discovery."
        if m.reward:
            if m.fund in c.people._people:
                return "A personal purse is not a prize fund."
            if issue := _purse(c, m.fund, protected, m.reward, 0):
                return issue
        if m.legacy:
            try:
                present = c.legacies.place(m.legacy) == place
            except KeyError:
                present = False
            if not present or c.legacies.loss(m.legacy, m.part) or c.legacies.remaining(m.legacy) == 0:
                return "The promised source is no longer available here."
            if c.legacies.decisions(m.legacy, owner, m.part):
                return "An existing access decision needs review."
        return ""

    def apply(self, c, body, place, key, reason):
        self.validate(c, body, place)
        _check(self, c, body, place)
        m = c.adventures.method(self.lead, self.method)
        if m.injury and (body, key) in c.endurance._injuries:
            raise ValueError("an injury already uses this event")
        world = c.atlas.place(place).world
        c.calendar.add(f"background/venture/{key}", Routine(
            world, self.method, c.reading(world) - m.minutes, m.minutes, place=place,
            participants=(c.people.owner(body),)))
        if m.cost:
            c.reserves.spend(body, {m.pool: m.cost}, reason=reason)
        row = c.adventures._finish(self.lead, self.method, body, key)
        return f"{self.lead} — {row.result}. {row.outcome}"


ACTIONS = (Approach, Undertake)
