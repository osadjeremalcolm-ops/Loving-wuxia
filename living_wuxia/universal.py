"""One keeper-led creation path, backed by the ordinary life and campaign journals."""

import json
from secrets import token_hex

from .campaign import CharacterDraft, PLAYER, _confirm
from .chronicle import Chronicle, _unique_fields
from . import beast_origins
from .geography import label
from .universal_rolls import FIELDS, bind, encode, normalise, settle


class WorldDraft(CharacterDraft):
    """Lock the premise first. Review a complete, reproducible life before accepting it."""

    population = "Reed Sky · local survey and keeper's constraints · 1"
    fields = tuple(sorted(FIELDS))
    optional = ()
    _prepare = None

    def __init__(self, *, concept="An open draw on the Reed Sky.", choices=None):
        super().__init__(concept=concept)
        self._fixed = {}
        self._survey = True
        self._filled = False
        if choices is not None:
            if not isinstance(choices, dict):
                raise ValueError("supply the origin as a mapping")
            for key, value in choices.items():
                self.choose(key, value)

    def choose(self, field, value):
        self._open()
        if self._filled:
            raise ValueError("keep this reviewed draw or revise its constraints on a new draft")
        field = label(field)
        bind(self._fixed, field, value)
        return self._c.lives.choose(PLAYER, "fixed/" + field, encode(value),
                                    reason="Supplied origin constraint.")

    def remaining(self):
        return () if self._filled else ("world",)

    def fill(self, *, seed=None, tickets=None):
        self._open()
        if self._filled:
            if tickets or seed is not None and str(seed) != self.facts()["world-seed"]:
                raise ValueError("the reviewed draw already has a seed and tickets")
            return self
        if seed is not None and type(seed) not in (int, str):
            raise ValueError("use an integer or text as seed")
        seed = token_hex(16) if seed is None else label(str(seed))
        if tickets is not None and not isinstance(tickets, dict):
            raise ValueError("supply named tickets")
        c = Chronicle.loads(self.dumps(compact=True))
        c.lives.choose(PLAYER, "world-seed", seed, reason="Reproduce this draw.")
        c.lives.choose(PLAYER, "tickets", encode(tickets or {}), reason="Explicit draw tickets.")
        if self._survey:
            c.lives.choose(PLAYER, "estate-survey", "1", reason="Include branch operating capital.")
        settle(c, seed, normalise(self._fixed), tickets or {}, survey=self._survey)
        self._c, self._filled = c, True
        return self

    def draw(self, field, *, seed=None, **options):
        if field != "world" or options:
            raise ValueError("use --fill for the linked draw or fix a field first")
        return self.fill(seed=seed)

    def options(self, field):
        return self._c.lives.table(PLAYER, field).weights

    def reroll(self, field, *, reason, ticket=None):
        self._open()
        if not self._filled or field not in self.facts():
            raise ValueError("review a draw first")
        from .starting_arts import TABLES
        if field not in TABLES:
            raise ValueError("reroll a private aptitude or draft another linked life")
        return self._c.lives.draw(PLAYER, field, reroll=label(reason), ticket=ticket)

    def career(self):
        """Private review of a proposed history before the keeper accepts the draw."""
        if not self._filled:
            raise ValueError("fill the draft before reviewing a career")
        p = self.facts()
        return beast_origins.history(normalise(self._fixed), int(p["age"]), int(p["rank"]))

    def preview(self):
        self._open()
        if not self._filled:
            return "Reed Sky  ◇  Before play\nConstraints saved. Fill the linked draw for review."
        p = self.facts()
        lines = [f"Reed Sky  ◇  {p['name']} · {p['age']} · {p['gender']} · {p['form_name']}",
                 f"{p[p['site']]} · {p['district']} · {p['polity']} · {p['land']}",
                 p["arrival"].capitalize()]
        if "maturity" in p:
            lines.append(f"{p['maturity']} · {p['training']}")
            lines.append("Ready for review. Spirit root untested.")
            return "\n".join(lines)
        if p["arrival"] != "transmigrated":
            lines.extend(p[k] for k in ("profession", "household", "clan", "school") if k in p)
            family = self.plan("family")
            if family["name"]:
                lines.append(f"{family['status']} · {family['ordinal']} number {family['order']}")
            lines.append("Training · " + p["training"])
        elif "founding" in p:
            lines.append(p["school"])
        lines.append("Personal purse · " + p["coins"] + " copper")
        lines.append("Ready for review. Spirit root untested.")
        return "\n".join(lines)

    def plan(self, group):
        """Private generated details. Return a detached copy, never a live campaign object."""
        if not self._filled or group not in ("location", "family", "institutions"):
            raise ValueError("fill the draft before inspecting one of its three plans")
        return json.loads(self.facts()["resolved/" + group])

    @classmethod
    def restore(cls, data):
        """Reconstruct every dependency and verify bindings, weights, draws and resulting plans."""
        rows = data["events"]
        draft = cls(concept=rows[0][4])
        while len(draft._c._journal) < len(rows):
            cursor = len(draft._c._journal)
            match rows[cursor]:
                case ["life", "choose", "player", str() as field, value, _] if field.startswith("fixed/"):
                    draft.choose(field[6:], json.loads(value, object_pairs_hook=_unique_fields))
                case ["life", "choose", "player", "world-seed", seed, _] if not draft._filled:
                    tickets = json.loads(rows[cursor + 1][4], object_pairs_hook=_unique_fields)
                    # A reviewed draft from before the survey retains its exact purse.
                    draft._survey = (len(rows) > cursor + 2 and rows[cursor + 2][:4] ==
                                     ["life", "choose", "player", "estate-survey"])
                    draft.fill(seed=seed, tickets=tickets)
                case ["life", "draw", "player", field, ticket, reason] if ticket is not None:
                    draft.reroll(field, ticket=ticket, reason=reason)
                case _:
                    raise ValueError("expected a pre-entry world draft")
        if encode(data) != encode(json.loads(draft.dumps())):
            raise ValueError("origin constraints or draws changed")
        return draft

    def _enter(self, c, p, brief):
        from . import universal_map, universal_kin, universal_institutions
        from .universal_life import arrive, prepare, contacts, belongings, opening, standing_orders

        b = normalise(self._fixed)
        loc, family, org = self.plan("location"), self.plan("family"), self.plan("institutions")
        place = universal_map.establish(c, loc)
        universal_kin.community(c, p, family)
        lines = arrive(c, p, b, family)
        beast_origins.register(c, p, b)
        arts = prepare(c, p, b)
        beast_origins.enrol(c, p, b, arts)
        kin = universal_kin.establish(c, p, family)
        affiliations = universal_institutions.establish(c, p, org)
        cast = contacts(c, p, b)
        items = belongings(c, p, b)
        standing_orders(c, b)
        from .living_world import bootstrap
        bootstrap(c, p, b, loc, family, org)
        wild = beast_origins.wild(b)
        if p["arrival"] == "transmigrated":
            lines.update({k: arts[k] for k in ("Realm", "Stamina", "Qi") if k in arts})
            lines["Evidence"] = "A district slip bears this body's name, age and a local map."
            if wild:
                lines["Evidence"] = "Something moves at your bidding. This body is unfamiliar."
            if "founding" in p:
                lines.update({k: affiliations[k] for k in (
                    "Sect", "Grounds", "Rights", "Roll at founding", "Condition on arrival")
                    if k in affiliations})
        else:
            lines.update(arts if wild else {**place, **arts, **kin, **affiliations})
        lines.update(items)
        if not wild:
            for road in ("home-market", "market-home", "market-beyond", "beyond-market"):
                c.atlas.report(PLAYER, road, "District route map.")
        _confirm(c, lines)
        opening(c, p, b, loc, family, lines, cast, brief)


def start_world(*, blueprint=None, seed=None, concept=None, brief=False, tickets=None):
    """Keep the keeper's prose private. Only structured choices bind the draw."""
    from .campaign import new_campaign
    return new_campaign(origin="world", choices=blueprint, seed=seed, concept=concept,
                        brief=brief, tickets=tickets)
