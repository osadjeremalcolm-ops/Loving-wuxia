"""Section 41 and XVI.2–3. A playable first sitting in Tern Harbour.

Keep creation on the ordinary life ledger. A review is still a draft. Registration,
possessions and speech happen together on a working copy only on entry.
"""

from collections.abc import Mapping
import json
from random import Random
from secrets import randbelow

from .chronicle import Chronicle, _unique_fields
from .geography import label
from .harvest import _count
from .identity import Body, Person
from .reed_harbour import DATE, HISTORY, HOUSEHOLDS, PLACES, WALKS, district
from .reserves import Reserve
from .starting_arts import BASES, TABLES, TRAINING, establish, training_weights
from .starting_home import COINS, STATUS, WORK, family, home

PLAYER = "player"
_POPULATION = "Tern Harbour, 240 residents aged 12–60 on the spring roll of three trades."
_DEFAULT = "An open draw from the households of Tern Harbour."


def _equal(*values):
    return tuple((value, 1) for value in values)


# These are local possibilities. No gender, family name or calling selects a gift.
_COMMON = {
    "household": HOUSEHOLDS,
    "name": _equal("Luo Yan", "Hu Jing", "Lin Yu", "Bai Zhen", "He Shu", "Song Chun",
                   "Xu An", "Rong Wei", "Xie Lei", "Fan Li", "Chen Hui", "Mo Lan"),
    "gender": _equal("Female", "Male", "Nonbinary"),
    "appearance": _equal("A short fringe and a spray of freckles across the nose.",
                         "A straight black braid bound twice with faded indigo.",
                         "One dark eyebrow split by a thin white scar.",
                         "Short curls and a dimple that shows on only one side.",
                         "Long fingers and a crescent birthmark under the left ear."),
    "birthplace": (("Tern Harbour", 9), ("Pear Weir", 1)),
    "personality": _equal("Quick to laugh when surprised.", "Quiet around an unfamiliar voice.",
                          "Restless hands when waiting.", "Inclined to ask how a thing works.",
                          "A habit of counting the beats between sounds."),
    "voice": _equal("Soft, with the vowels of the lower river.", "Short phrases, quick laughter.",
                    "A carrying voice and a local drawl.", "Measured, with very precise names."),
    "health": (("Rested", 6), ("Light sleep after the storm", 3),
               ("Tired after a long night moving bedding above the water", 1)),
    "education": _equal("Household tallies and the tide marks on the old bell tower.",
                        "A winter at the ferry school reading petitions aloud.",
                        "Weights learned by ear and the common trade seals.",
                        "Can read a short letter and copy a cargo list."),
}
_LOCAL = {"work": WORK, "status": STATUS, "coins": COINS}
_FREE = frozenset(("name", "address", "gender", "appearance", "birthplace", "voice",
                   "personality", "education", "ambition"))
_FIELDS = ("household", "age", "name", "address", "gender", "appearance", "birthplace",
           "personality", "voice", "education", "health", *_LOCAL, "training", *TABLES)
_LABELS = {
    "name": "Name", "address": "Called at home", "age": "Age", "gender": "Gender",
    "birthplace": "Birthplace", "appearance": "Appearance", "health": "Health at dawn",
    "education": "Education", "status": "Standing", "work": "Familiar work",
    "voice": "Voice", "personality": "First impression", "ambition": "Ambition",
}
_PERSONAL = "Supplied for this character."
_CUSTOM = "Personal weights agreed before drawing. "


def _age_bins(training):
    # Relative age weights per year for the working population of this harbour.
    return tuple((str(n), 3 if n < 25 else 2 if n < 45 else 1)
                 for n in range(12, 61) if training is None or training in dict(training_weights(n)))


def _distribution(field, facts):
    if field == "household":
        return HOUSEHOLDS, "One entry per resident on the spring roll.", (), "hearths"
    if field == "age":
        return _age_bins(facts.get("training")), "Working ages compatible with prior study.", (), None
    if field in _COMMON:
        return _COMMON[field], "Local possibilities at the spring opening.", (), None
    if field in TABLES:
        return TABLES[field], BASES[field], (), None
    if field == "training":
        if "age" not in facts:
            raise ValueError("choose or draw an age before drawing past training")
        return training_weights(facts["age"]), "Access to lessons by age.", ("age",), None
    if field == "address":
        if "name" not in facts:
            raise ValueError("settle the name before drawing a familiar address")
        given = facts["name"].split()[-1]
        return ((given, 4), ("Ah-" + given, 1)), "Names at home.", ("name",), None
    if field in _LOCAL:
        if "household" not in facts:
            raise ValueError("settle the household before drawing its circumstances")
        return (_LOCAL[field][facts["household"]], "Circumstances of this trade.",
                ("household",), None)
    raise ValueError("unknown creation field")


def _value(field, value, facts):
    if field in ("age", "coins"):
        if type(value) is str and value.isdecimal():
            value = int(value)
        _count(value, zero=True)
        if field == "age":
            options = dict(training_weights(value))
            if "training" in facts and facts["training"] not in options:
                raise ValueError("the supplied age cannot support this history of instruction")
        return str(value)
    value = label(value)
    if field in _FREE:
        return value
    if field == "training":
        if value not in TRAINING or ("age" in facts and value not in dict(training_weights(facts["age"]))):
            raise ValueError("choose a local training history compatible with this age")
    elif value not in dict(_distribution(field, facts)[0]):
        raise ValueError(f"choose a supported value for {field}")
    return value


class CharacterDraft:
    """Keeper interface for an incomplete, restartable creation. Preview is player-safe."""

    fields = _FIELDS
    optional = ("ambition",)
    population = _POPULATION
    seed_scope = "tern"
    _prepare = staticmethod(district)
    _distribution = staticmethod(_distribution)

    def __init__(self, *, concept=_DEFAULT, choices=None):
        self._c = Chronicle()
        if self._prepare is not None:
            self._prepare(self._c)
        self._c.lives.begin(PLAYER, self.population, concept=concept)
        self._closed = False
        if choices is not None:
            if not isinstance(choices, Mapping) or set(choices) - {*self.fields, *self.optional}:
                raise ValueError("supply a mapping of supported character choices")
            for field in (*self.fields, *self.optional):
                if field in choices:
                    self.choose(field, choices[field])

    def _open(self):
        if self._closed:
            raise ValueError("creation has ended, continue the saved campaign")

    def facts(self):
        """Private choices and draws, including all undisclosed aptitudes."""
        return self._c.lives.current(PLAYER)

    def history(self):
        return self._c.lives.history(PLAYER)

    def remaining(self):
        facts = self.facts()
        return tuple(k for k in self.fields if k not in facts)

    def choose(self, field, value):
        self._open()
        field = label(field)
        if field in ("work", "status") and not any(
                r.field == "household" and r.table is None for r in self.history()):
            raise ValueError("fix the household before supplying a trade-specific detail")
        result = _value(field, value, self.facts())
        return self._c.lives.choose(PLAYER, field, result, reason=_PERSONAL)

    def options(self, field):
        """The keeper may inspect the actual one-based bins before drawing."""
        field = label(field)
        if field in self.facts():
            last = next(r for r in reversed(self.history()) if r.field == field)
            return last.table.weights if last.table else ()
        return self._distribution(field, self.facts())[0]

    def draw(self, field, *, ticket=None, weights=None, basis=None, seed=None):
        self._open()
        field = label(field)
        bins, why, depends, census = self._distribution(field, self.facts())
        if weights is not None:
            if field not in TABLES or not isinstance(weights, Mapping) or not weights:
                raise ValueError("supply relative weights for one private aptitude")
            if not weights.keys() <= dict(bins).keys():
                raise ValueError("unknown outcome in the personal weights")
            bins = tuple((k, _count(v)) for k, v in weights.items())
            why = _CUSTOM + label(basis)
        elif basis is not None:
            raise ValueError("a personal weighting needs its actual weights")
        if seed is not None and type(seed) not in (int, str):
            raise TypeError("use text or a whole number as the draw seed")
        if seed is not None and ticket is None:
            ticket = Random(f"{self.seed_scope}/{seed}/{field}").randint(1, sum(n for _, n in bins))
        if ticket is not None and _count(ticket) > sum(n for _, n in bins):
            raise ValueError("ticket outside the table")
        lives = self._c.lives
        lives.weigh(PLAYER, field, bins, basis=why, depends=depends, census=census)
        return lives.draw(PLAYER, field, ticket=ticket)

    def reroll(self, field, *, reason, ticket=None):
        """Replace one draw only. Children of a changed answer reopen for review."""
        self._open()
        field = label(field)
        if field not in self.facts() or not self.options(field):
            raise ValueError("only an existing draw can be rerolled")
        if field == "age" and any(r.field == "training" and not r.table for r in self.history()):
            stage = self.facts()["training"]
            # A teaching history can be fixed after an age was already drawn.
            # Keep the original bins and ticket numbers, conditional on that choice.
            allowed = [stage in dict(training_weights(age)) for age, weight in self.options(field)
                       for _ in range(weight)]
            if ticket is None and not all(allowed):
                eligible = [i for i, ok in enumerate(allowed, 1) if ok]
                ticket = eligible[randbelow(len(eligible))]
            if ticket is not None and (_count(ticket) > len(allowed) or not allowed[ticket - 1]):
                raise ValueError("that age cannot support the fixed training history")
        return self._c.lives.draw(PLAYER, field, ticket=ticket, reroll=reason)

    def fill(self, *, seed=None, tickets=None):
        """Fill only open fields. A deterministic draw is scoped to its field."""
        self._open()
        if seed is not None and type(seed) not in (int, str):
            raise TypeError("use text or a whole number as the draw seed")
        tickets = {} if tickets is None else tickets
        if not isinstance(tickets, Mapping) or set(tickets) - set(self.remaining()):
            raise ValueError("tickets can only select pending draws")
        # A late bad ticket must not consume earlier draws on the live draft.
        original = self._c
        if tickets:
            self._c = Chronicle.loads(original.dumps(compact=True))
        try:
            for field in self.remaining():
                ticket = _count(tickets[field]) if field in tickets else None
                self.draw(field, ticket=ticket, seed=seed)
        except (ValueError, TypeError, KeyError):
            self._c = original
            raise
        return self

    def preview(self):
        """Review known facts without showing the GM's weights, intent or results."""
        facts = self.facts()
        lines = ["Tern Harbour  ◇  Before play"]
        for key, title in _LABELS.items():
            if key in facts:
                lines.append(f"{title}  ·  {facts[key]}")
        if "household" in facts:
            lines.append("Home  ·  " + PLACES[facts["household"]])
        if "training" in facts:
            lines.append("Training  ·  " + facts["training"])
        if "coins" in facts:
            lines.append(f"Personal purse  ·  {facts['coins']} coppers")
        return self._review(lines)

    def _review(self, lines):
        pending = [k for k in self.remaining() if k not in TABLES]
        if pending:
            lines.append("Open  ·  " + ", ".join(pending))
        elif self.remaining():
            lines.append("The keeper still has private draws to make.")
        else:
            lines.append("Ready to enter. Your spirit root has yet to be tested.")
        return "\n".join(lines)

    def dumps(self, *, compact=False):
        self._open()
        return self._c.dumps(compact=compact)

    @classmethod
    def loads(cls, text):
        """Replay creation on the original sampling population and verify every entry."""
        data = json.loads(text, object_pairs_hook=_unique_fields)
        if not isinstance(data, dict) or not isinstance(data.get("events"), list):
            raise ValueError("expected a private creation journal")
        rows = data["events"]
        try:
            begin = next(e for e in rows if e[:2] == ["life", "begin"])
            from .universal import WorldDraft
            if cls in (CharacterDraft, WorldDraft) and begin[3] == WorldDraft.population:
                return WorldDraft.restore(data)
            if cls is CharacterDraft and begin[3] != _POPULATION:
                from .origins import OriginDraft
                if begin[3] != OriginDraft.population:
                    raise ValueError("unknown starting population")
                cls = OriginDraft
            draft = cls(concept=begin[4])
            pos = len(draft._c._journal)
            while pos < len(rows):
                match rows[pos]:
                    case ["life", "choose", "player", field, value, _]:
                        draft.choose(field, value)
                    case ["life", "weigh", "player", field, bins, why, _, _]:
                        _, action, who, key, ticket, again = rows[pos + 1]
                        if action != "draw" or who != PLAYER or key != field or again is not None:
                            raise ValueError("expected the corresponding draw")
                        custom = {}
                        if why.startswith(_CUSTOM):
                            custom = dict(weights=dict(bins), basis=why[len(_CUSTOM):])
                        draft.draw(field, ticket=_count(ticket), **custom)
                    case ["life", "draw", "player", field, ticket, reason] if reason is not None:
                        draft.reroll(field, ticket=_count(ticket), reason=reason)
                    case _:
                        raise ValueError("only pre-play choices belong in a draft")
                pos = len(draft._c._journal)
        except (TypeError, KeyError, AttributeError, IndexError, StopIteration) as exc:
            raise ValueError("invalid creation journal") from exc
        if json.dumps(data, sort_keys=True) != json.dumps(json.loads(draft.dumps()), sort_keys=True):
            raise ValueError("the recorded district, weights or choices have changed")
        return draft

    def start(self, *, brief=False):
        """Open a fully settled life exactly once. Return a playable ordinary Chronicle."""
        self._open()
        if type(brief) is not bool or self.remaining():
            raise ValueError("complete the draw before opening the campaign")
        c = Chronicle.loads(self.dumps(compact=True))
        self._enter(c, self.facts(), brief)
        self._closed = True
        return c

    @staticmethod
    def _enter(c, profile, brief):
        _open_life(c, profile, brief)


def new_draft(*, origin=None, concept=None, choices=None):
    """Keep unqualified starts at Tern. The wider draw is explicit or implied by its fields."""
    if choices is not None and not isinstance(choices, Mapping):
        raise ValueError("supply a mapping of supported character choices")
    values = dict(choices) if choices is not None else {}
    options = {} if concept is None else {"concept": concept}
    if origin == "world":
        from .universal import WorldDraft
        return WorldDraft(choices=values, **options)
    from .origin_rolls import PREMISES
    regional = values.keys() & {"origin", "people", "standing", "morning", *PREMISES}
    if origin == "tern" or (origin is None and not regional):
        return CharacterDraft(choices=values, **options)
    from .origins import OriginDraft
    if origin is not None and origin != "sky":
        if "origin" in values:
            raise ValueError("supply the district only once")
        values["origin"] = origin
    return OriginDraft(choices=values, **options)


def new_campaign(*, origin=None, concept=None, choices=None, tickets=None, seed=None, brief=False):
    """Start immediately, drawing any facts left open by a supplied concept."""
    draft = new_draft(origin=origin, concept=concept, choices=choices)
    return draft.fill(seed=seed, tickets=tickets).start(brief=brief)


def _confirm(c, lines):
    for title, text in lines.items():
        topic = "opening/" + title.lower().replace(" ", "-")
        c.tell(PLAYER, topic, "What you know at the start of spring", text)
        c.lives.pin(PLAYER, title, topic, index=0, evidence="known")
    c.lives.confirm(PLAYER)


def _open_life(c, p, brief):
    origin, age = p["household"], int(p["age"])
    family(c, origin)
    trade = c.people.community("hearth").sustenance
    experience = (trade, "Reed Balance teacher") if p["training"] == "teacher" else (trade,)
    person = Person(
        p["name"], homes=(origin,), households=("hearth",), communities=("tern", "hearth"),
        origin=p["birthplace"], languages=("Harbour speech",),
        upbringing=(p["education"], p["status"]), familiar_skills=(p["work"],),
        development="Young household member" if age < 18 else "Adult household member",
        occupations=experience)
    conditions = () if p["health"] == "Rested" else (p["health"],)
    body = Body("Human", senses=("sight", "hearing", "touch", "smell", "taste"),
                needs=("food", "water", "sleep"), traits=(p["appearance"],), conditions=conditions,
                familiarity="Knows the covered lane to Bell Market.")
    c.lives.arrive(PLAYER, person, body, age=age, place=origin, reason="The spring household roll.")
    c.souls.trace(PLAYER, PLAYER, basis="One continuing life at Tern Harbour.")
    c.background.protect(PLAYER)
    c.relationships.follow(PLAYER)
    c.directions.permit(PLAYER, limits="Only my explicit directions. Leave commitments to me.")
    for route in (f"{origin}-market", f"market-{origin}"):
        c.atlas.report(PLAYER, route, "A familiar walk along the covered lane.")

    # Local estimates for a morning in this district, independent of hidden potential.
    capacity = {"untrained": 12, "initiate": 13, "practitioner": 16, "teacher": 18}[p["training"]]
    shortfall = {"Rested": 0, "Light sleep after the storm": 2}.get(p["health"], 4)
    c.reserves.set(PLAYER, "stamina", Reserve(capacity - shortfall, capacity, 2),
                   reason=f"Usual morning effort after this history of work. {p['health']}.")
    c.atlas.set_budget(PLAYER, "walk", 5 * (capacity - shortfall),
                       reason="Familiar walking allowance before a proper rest.")
    arts = establish(c, PLAYER, p)
    hearth = home(c, PLAYER, p)
    c.tell(PLAYER, "history", "Stories told by the bell tower", HISTORY)
    c.tell(PLAYER, "custom", "At home", c.people.community("hearth").customs[0])
    c.tell(PLAYER, "clock", "Spring almanac", DATE)
    lines = {title: p[key] for key, title in _LABELS.items() if key in p}
    lines.update({
        "Language": "Harbour speech",
        "Route": f"{PLACES[origin]} to Bell Market on foot in {WALKS[origin]} minutes.",
        "Spirit Root": "Untested",
        "Stamina": f"{capacity - shortfall}/{capacity}",
        "Opening exercise": c.training.get("foundation").goal,
        **arts,
        **hearth.lines,
    })
    _confirm(c, lines)
    opening = [DATE]
    if not brief:
        opening.extend((HISTORY, f"You are {p['name']}, aged {age}. {hearth.lines['Family']}",
                        c.people.community("hearth").customs[0]))
    opening.append(hearth.moment)
    c.scenes.pause(PLAYER, "\n\n".join(opening), location=PLACES[origin] + " · Tern Harbour",
                   company=hearth.company, last=hearth.subject)
