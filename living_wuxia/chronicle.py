"""Campaign time, directed passages and observer-specific accounts for a GM."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from fractions import Fraction

from .adventures import Adventures
from .admissions import Admissions
from .arts import Arts
from .atlas import Atlas
from .background import Background
from .beasts import Beasts
from .beast_cultivation import BeastCultivation
from .bouts import Bouts
from .channels import Channels
from .commerce import Commerce
from .commissions import Commissions
from .companions import Companions
from .cosmology import Cosmos
from .continents import Regions
from .courts import Courts
from .creation import FreeCreation
from .cultivation import Cultivation
from .culture import Culture
from .diplomacy import Diplomacy
from .directions import Directions
from .discoveries import Discoveries
from .districts import Districts
from .armaments import Armaments
from .heavens import Heavens
from .energy import Energy
from .regeneration import Regeneration
from .defences import Defences
from .protection import ProtectiveArts
from .combat_guidance import CombatGuidance
from .sustained import Sustained
from .last_resort import LastResort
from .battlefield_damage import BattlefieldDamage
from .renewal_flow import RenewalFlow
from .spiritual_resources import SpiritualResources
from .integrity import Integrity
from .combat_expression import Expressions
from .combat import Combat
from .combat_methods import CombatMethods
from .combat_world import Battlefields
from .economy import Economy
from .endurance import Endurance
from .estates import Estates
from .fabrication import Fabrication
from .husbandry import Husbandry
from .escorts import Escorts
from .expeditions import Expeditions
from .exploration import Exploration
from .civilisations import Civilisations
from .urban_life import UrbanLife
from .neighbours import Neighbours
from .sect_charters import Sects
from .continuity import Continuity
from .presentation import Panels
from .lifetime_balance import LifetimeBalance
from .combat_balance import CombatBalance
from .practice_balance import PracticeBalance
from .folds import Folds
from .frontiers import Frontiers
from .forces import Forces
from .forms import Forms
from .gates import Gates
from .gatherings import Gatherings
from .geography import label as _label
from .gifts import Gifts
from .groups import Groups
from .harvest import Harvest
from .heaven import Heaven
from .history import History
from .households import Households
from .hunts import Hunts
from .institutions import Institutions
from .organisations import Organisations
from .interiors import Interiors
from .inner_worlds import InnerWorlds
from .intervals import Intervals
from .justice import Justice
from .karma import Karma
from .keeping import Keeping
from .laws import Laws
from .leads import Leads
from .legacies import Legacies
from .letters import Letters
from .lineages import Lineages
from .lives import Lives
from .longevity import Longevity
from .markets import Markets
from .martial import Martial
from .meetings import Meetings
from .ordeals import Ordeals
from .pastimes import Pastimes
from .paths import Paths
from .dao import DaoPractice
from .dao_world import DaoWorld
from .studio import Studio
from .worldcraft import Worldcraft
from .architecture import Architecture
from .incarnations import Incarnations
from .formations import Formations
from .treasures import Treasures
from .pathcraft import Pathcraft
from .invention import Invention
from .development import Development
from .soul_fire import SoulFire
from .alchemy import Alchemy
from .people import People
from .personality import Personality
from .requests import Requests
from .turns import Turns
from .simulation import Simulation
from .world_recap import WorldRecap
from .population import Population
from .practitioners import Practitioners
from .power import Power
from .professions import Professions
from .progression import Progression
from .readings import Readings
from .register import CensusBook
from .reserves import Reserves
from .roots import Roots
from .rosters import Rosters
from .routes import Passage, PassagePreview, minutes
from .routines import Routines
from .rulings import Rulings
from .scenes import Scenes
from .services import Services
from .social import Social
from .social_network import SocialNetwork
from .relationships import Relationships
from .souls import Souls
from .standards import Standards
from .surface import Surface
from .terrain import Terrain
from .surveys import Surveys
from .traces import Traces
from .training import Training
from .wilds import Wilds
from .ecology import EcologyClock
from .workshops import Workshops
from .world_pacts import WorldPacts

Number = int | Fraction
_VERSIONS = {f"lw-{number}": number for number in range(1, 61)}


def _unique_fields(pairs: list[tuple]) -> dict:
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate field in chronicle")
        obj[key] = value
    return obj


def _decode(token: str) -> Fraction:
    if not isinstance(token, str):
        raise ValueError("expected a rational string")
    return Fraction(token)


def _encode(value: Fraction) -> str:
    if not isinstance(value, Fraction):
        raise TypeError("unsupported journal value")
    return str(value)


def _journal_text(data, *, compact=False):
    if compact:
        return json.dumps(data, ensure_ascii=False, separators=(",", ":"), default=_encode) + "\n"
    return json.dumps(data, ensure_ascii=False, indent=2, default=_encode) + "\n"


@dataclass(frozen=True)
class Account:
    received: Fraction
    subject: str
    source: str
    statement: str


@dataclass
class _Clock:
    parent: str | None
    rate: Fraction
    reading: Fraction


class Chronicle:
    """Single GM, exact reference minutes. New events only affect the present.

    All mutable state is reconstructed from the same small set of operations
    during load. The journal is private. Give players only their own accounts.
    """

    def __init__(self) -> None:
        self._time = Fraction(0)
        self._clocks: dict[str, _Clock] = {}
        self._speeds: dict[str, Fraction] = {}
        self.history = History(self)
        self._routes: dict[str, Passage] = {}
        self._facts: dict[str, str] = {}
        self._accounts: dict[str, list[Account]] = {}
        self._journal: list[list] = []
        self.atlas = Atlas(self)
        self.people = People(self)
        self.censuses = CensusBook(self)
        self.population = Population(self)
        self.practitioners = Practitioners(self)
        self.power = Power(self)
        self.calendar = Routines(self)
        self.games = Pastimes(self)
        self.folds = Folds(self)
        self.social = Social(self)
        self.culture = Culture(self)
        self.services = Services(self)
        self.escorts = Escorts(self)
        self.letters = Letters(self)
        self.martial = Martial(self)
        self.meetings = Meetings(self)
        self.bouts = Bouts(self)
        self.channels = Channels(self)
        self.reserves = Reserves(self)
        self.gifts = Gifts(self)
        self.roots = Roots(self)
        self.longevity = Longevity(self)
        self.training = Training(self)
        self.progression = Progression(self)
        self.gates = Gates(self)
        self.harvest = Harvest(self)
        self.interiors = Interiors(self)
        self.inner_worlds = InnerWorlds(self)
        self.cosmos = Cosmos(self)
        self.surface = Surface(self)
        self.regions = Regions(self)
        self.terrain = Terrain(self)
        self.discoveries = Discoveries(self)
        self.arts = Arts(self)
        self.laws = Laws(self)
        self.forms = Forms(self)
        self.paths = Paths(self)
        self.dao = DaoPractice(self)
        self.dao_world = DaoWorld(self)
        self.heaven = Heaven(self)
        self.karma = Karma(self)
        self.readings = Readings(self)
        self.ordeals = Ordeals(self)
        self.souls = Souls(self)
        self.institutions = Institutions(self)
        self.organisations = Organisations(self)
        self.pacts = WorldPacts(self)
        self.admissions = Admissions(self)
        self.rosters = Rosters(self)
        self.households = Households(self)
        self.commissions = Commissions(self)
        self.markets = Markets(self)
        self.professions = Professions(self)
        self.creation = FreeCreation(self)
        self.workshops = Workshops(self)
        self.beasts = Beasts(self)
        self.companions = Companions(self)
        self.wilds = Wilds(self)
        self.ecology = EcologyClock(self)
        self.hunts = Hunts(self)
        self.traces = Traces(self)
        self.courts = Courts(self)
        self.diplomacy = Diplomacy(self)
        self.districts = Districts(self)
        self.forces = Forces(self)
        self.justice = Justice(self)
        self.expeditions = Expeditions(self)
        self.legacies = Legacies(self)
        self.gatherings = Gatherings(self)
        self.surveys = Surveys(self)
        self.leads = Leads(self)
        self.lives = Lives(self)
        self.lineages = Lineages(self)
        self.intervals = Intervals(self)
        self.scenes = Scenes(self)
        self.directions = Directions(self)
        self.keeping = Keeping(self)
        self.rulings = Rulings(self)
        self.endurance = Endurance(self)
        self.standards = Standards(self)
        self.background = Background(self)
        self.personality = Personality(self)
        self.relationships = Relationships(self)
        self.groups = Groups(self)
        self.cultivation = Cultivation(self)
        self.adventures = Adventures(self)
        self.commerce = Commerce(self)
        self.frontiers = Frontiers(self)
        self.network = SocialNetwork(self)
        self.requests = Requests(self)
        self.turns = Turns(self)
        self.exploration = Exploration(self)
        self.civilisations = Civilisations(self)
        self.urban = UrbanLife(self)
        self.neighbours = Neighbours(self)
        self.sects = Sects(self)
        self.estates = Estates(self)
        self.husbandry = Husbandry(self)
        self.fabrication = Fabrication(self)
        self.economy = Economy(self)
        self.armaments = Armaments(self)
        self.methods = CombatMethods(self)
        self.battlefields = Battlefields(self)
        self.energy = Energy(self)
        self.regeneration = Regeneration(self)
        self.defences = Defences(self)
        self.protection = ProtectiveArts(self)
        self.guidance = CombatGuidance(self)
        self.sustained = Sustained(self)
        self.last_resort = LastResort(self)
        self.battlefield_damage = BattlefieldDamage(self)
        self.renewal_flow = RenewalFlow(self)
        self.spiritual_resources = SpiritualResources(self)
        self.heavens = Heavens(self)
        self.integrity = Integrity(self)
        self.expressions = Expressions(self)
        self.combat = Combat(self)
        self.continuity = Continuity(self)
        self.panels = Panels(self)
        self.lifetime_balance = LifetimeBalance(self)
        self.combat_balance = CombatBalance(self)
        self.balance = PracticeBalance(self)
        self.simulation = Simulation(self)
        self.recap = WorldRecap(self)
        # First supporting format and owner of each journal event family.
        self.alchemy = Alchemy(self)
        self.pathcraft = Pathcraft(self)
        self.invention = Invention(self)
        self.development = Development(self)
        self.instinct = BeastCultivation(self)
        self.flames = SoulFire(self)
        self.treasures = Treasures(self)
        self.formations = Formations(self)
        self.incarnations = Incarnations(self)
        self.architecture = Architecture(self)
        self.studio = Studio(self)
        self.worldcraft = Worldcraft(self)
        self._services = {
            "atlas": (2, self.atlas),
            "people": (3, self.people),
            "census": (3, self.censuses),
            "routine": (4, self.calendar),
            "game": (4, self.games),
            "fold": (4, self.folds),
            "social": (4, self.social),
            "culture": (4, self.culture),
            "service": (4, self.services),
            "escort": (5, self.escorts),
            "letter": (5, self.letters),
            "martial": (5, self.martial),
            "meeting": (5, self.meetings),
            "bout": (5, self.bouts),
            "channel": (6, self.channels),
            "reserve": (6, self.reserves),
            "gift": (6, self.gifts),
            "root": (6, self.roots),
            "longevity": (7, self.longevity),
            "training": (7, self.training),
            "progression": (7, self.progression),
            "gate": (8, self.gates),
            "harvest": (8, self.harvest),
            "interior": (8, self.interiors),
            "discovery": (8, self.discoveries),
            "art": (9, self.arts),
            "law": (9, self.laws),
            "form": (9, self.forms),
            "path": (9, self.paths),
            "dao": (56, self.dao),
            "dao_world": (56, self.dao_world),
            "studio": (57, self.studio),
            "worldcraft": (57, self.worldcraft),
            "architecture": (57, self.architecture),
            "incarnations": (57, self.incarnations),
            "formations": (57, self.formations),
            "treasures": (57, self.treasures),
            "pathcraft": (57, self.pathcraft),
            "invention": (58, self.invention),
            "development": (59, self.development),
            "beast_practice": (60, self.instinct),
            "internal": (60, self.cultivation.journal),
            "flames": (60, self.flames),
            "alchemy": (57, self.alchemy),
            "heaven": (10, self.heaven),
            "karma": (10, self.karma),
            "reading": (10, self.readings),
            "ordeal": (10, self.ordeals),
            "soul": (10, self.souls),
            "institution": (11, self.institutions),
            "admission": (11, self.admissions),
            "roster": (11, self.rosters),
            "household": (11, self.households),
            "commission": (11, self.commissions),
            "market": (12, self.markets),
            "profession": (12, self.professions),
            "creation": (12, self.creation),
            "workshop": (12, self.workshops),
            "beast": (13, self.beasts),
            "companion": (13, self.companions),
            "wild": (13, self.wilds),
            "hunt": (13, self.hunts),
            "trace": (13, self.traces),
            "court": (14, self.courts),
            "diplomacy": (14, self.diplomacy),
            "district": (14, self.districts),
            "force": (14, self.forces),
            "justice": (14, self.justice),
            "expedition": (15, self.expeditions),
            "legacy": (15, self.legacies),
            "gathering": (15, self.gatherings),
            "survey": (15, self.surveys),
            "lead": (15, self.leads),
            "life": (16, self.lives),
            "interval": (16, self.intervals),
            "scene": (16, self.scenes),
            "direction": (16, self.directions),
            "keeping": (17, self.keeping),
            "ruling": (17, self.rulings),
            "endurance": (17, self.endurance),
            "standard": (17, self.standards),
            "cosmos": (18, self.cosmos),
            "surface": (19, self.surface),
            "region": (20, self.regions),
            "terrain": (20, self.terrain),
            "population": (21, self.population),
            "practitioners": (22, self.practitioners),
            "power": (23, self.power),
            "inner": (24, self.inner_worlds),
            "organisation": (25, self.organisations),
            "pact": (25, self.pacts),
            "history": (26, self.history),
            "background": (27, self.background),
            "news": (28, self.background),
            "personality": (28, self.personality),
            "relationships": (29, self.relationships),
            "encounters": (29, self.background),
            "intentions": (29, self.personality),
            "groups": (30, self.groups),
            "associations": (30, self.background),
            "collective": (30, self.personality),
            "cultivation": (31, self.cultivation),
            "practice": (31, self.background),
            "pursuit": (31, self.personality),
            "recognition": (31, self.relationships),
            "adventure": (32, self.adventures),
            "excursion": (32, self.background),
            "ventures": (32, self.personality),
            "commerce": (33, self.commerce),
            "trade": (33, self.background),
            "trading": (33, self.personality),
            "statecraft": (34, self.background),
            "politics": (34, self.personality),
            "wild_weight": (35, self.wilds),
            "ecology": (35, self.ecology),
            "wildlife": (35, self.background),
            "instinct": (35, self.personality),
            "lineage": (36, self.lineages),
            "family": (36, self.background),
            "household_goals": (36, self.personality),
            "simulation": (37, self.simulation),
            "shared_flow": (37, self.reserves),
            "world_action": (37, self.background),
            "world_goal": (37, self.personality),
            "requests": (38, self.requests),
            "turn": (39, self.turns),
            "resident": (40, self.lives),
            "exploration": (41, self.exploration),
            "fieldwork": (41, self.turns),
            "civilisation": (42, self.civilisations),
            "citywork": (42, self.turns),
            "urban": (43, self.urban),
            "streetwork": (43, self.turns),
            "neighbours": (44, self.neighbours),
            "neighbour_goal": (44, self.personality),
            "neighbour_action": (44, self.background),
            "neighbourwork": (44, self.turns),
            "sect_action": (45, self.background),
            "sect_goal": (45, self.personality),
            "sectwork": (45, self.turns),
            "sects": (45, self.sects),
            "continuity": (46, self.continuity),
            "practicework": (47, self.turns),
            "examination": (47, self.balance),
            "arrival": (48, self.souls),
            "estate": (49, self.estates),
            "fabrication": (49, self.fabrication),
            "husbandry": (49, self.husbandry),
            "economy": (49, self.economy),
            "enterprise": (49, self.background),
            "livelihood": (49, self.turns),
            "armament": (50, self.armaments),
            "art_check": (50, self.arts),
            "combat_method": (50, self.methods),
            "battlefield": (50, self.battlefields),
            "combat": (50, self.combat),
            "fight": (50, self.turns),
            "engagement": (51, self.combat),
            "expression": (51, self.expressions),
            "heavens": (51, self.heavens),
            "energy": (52, self.energy),
            "renewal_flow": (52, self.renewal_flow),
            "spiritual_resource": (52, self.spiritual_resources),
            "cultivated_fight": (52, self.combat),
            "combat_review": (55, self.combat),
            "standing_command": (55, self.sustained),
            "reconstruction": (55, self.regeneration),
            "protection_flow": (55, self.protection),
            "scar_consequence": (55, self.battlefield_damage),
            "attrition": (54, self.combat),
            "protection": (54, self.protection),
            "trauma": (54, self.regeneration),
            "sustained": (54, self.sustained),
            "enduring_fight": (53, self.combat),
            "regeneration": (53, self.regeneration),
            "defence": (53, self.defences),
            "last_resort": (53, self.last_resort),
            "battlefield_damage": (53, self.battlefield_damage),
            "integrity": (51, self.integrity),
            "answer_rule": (38, self.simulation),
        }

    @property
    def now(self) -> Fraction:
        return self._time

    def add_world(self, name: str, rate: Number = 1, *,
                  parent: str | None = None, reading: Number = 0) -> None:
        """Anchor a clock at the present. Its rate is relative to its parent."""
        name = _label(name)
        if name in self._clocks:
            raise ValueError("world already registered")
        if parent is not None:
            parent = _label(parent)
            if parent not in self._clocks:
                raise KeyError(parent)
        speed = minutes(rate, "rate", positive=True)
        initial = minutes(reading)
        self._clocks[name] = _Clock(parent, speed, initial)
        self._speeds[name] = speed if parent is None else self._speeds[parent] * speed
        self.history._start(name, parent, speed)
        self._journal.append(["world", name, str(speed), parent, str(initial)])

    def change_rate(self, name: str, rate: Number, reason: str) -> None:
        reason = _label(reason)
        speed = minutes(rate, "rate", positive=True)
        self._set_rate(name, speed)
        self._journal.append(["rate", name, str(speed), reason])

    def _set_rate(self, name, speed):
        self._clocks[name].rate = speed
        # Parents are always registered first, so descendants see the new rate now.
        for world, clock in self._clocks.items():
            rate = clock.rate if clock.parent is None else self._speeds[clock.parent] * clock.rate
            self._speeds[world] = rate
            self.history._clock(world, rate)

    def reading(self, name: str) -> Fraction:
        return self._clocks[name].reading

    def _rates(self) -> dict[str, Fraction]:
        return self._speeds.copy()

    def _skips_layer(self, route: Passage) -> bool:
        """A direct descendant-to-ancestor link may need to bypass another layer."""
        mapped = self.cosmos.skips_layer(route.origin, route.destination)
        if mapped is not None:
            return mapped
        for child, ancestor in ((route.origin, route.destination),
                                (route.destination, route.origin)):
            parent = self._clocks[child].parent
            if parent == ancestor:
                return False
            while parent is not None:
                parent = self._clocks[parent].parent
                if parent == ancestor:
                    return True
        return False

    def ratio(self, origin: str, destination: str) -> Fraction:
        """Destination minutes per origin minute at the current rates."""
        return self._speeds[destination] / self._speeds[origin]

    def reference_duration(self, name: str, local_minutes: Number) -> Fraction:
        """Projection under current conditions. Recompute at any rate change."""
        return minutes(local_minutes) / self._speeds[name]

    def advance(self, reference_minutes: Number) -> None:
        """Resolve one interval of fixed rates, with no implicit travel or rolls."""
        duration = minutes(reference_minutes)
        if duration == 0:
            return
        if self.turns.current():
            raise ValueError("advance the active instruction through its own watch")
        if self.sustained.running():
            raise ValueError("use combat.sustain or end the maintained working first")
        if self.renewal_flow.active or self.regeneration.active:
            self.intervals.require_clear(duration)
        self._advance(duration)
        self._journal.append(["advance", str(duration)])

    def _advance(self, duration: Fraction) -> None:
        """Advance all clocks inside a validated operation that owns its journal event."""
        elapsed = {name: duration * rate for name, rate in self._speeds.items()}
        renewal = self.renewal_flow._preview(elapsed)
        self.longevity._advance(elapsed)
        self.regeneration._advance(elapsed)
        self.forms._advance(elapsed)
        self.people._advance(elapsed)
        self.atlas._advance(elapsed)
        for name, delta in elapsed.items():
            self._clocks[name].reading += delta
        self._time += duration
        self.renewal_flow._advance(elapsed, renewal)
        self.incarnations._expire()

    def link(self, name: str, route: Passage) -> None:
        name = _label(name)
        if name in self._routes:
            raise ValueError("route already registered")
        if not isinstance(route, Passage):
            raise TypeError("expected a Passage")
        for world in (route.origin, route.destination):
            if world not in self._clocks:
                raise KeyError(world)
        data = asdict(route)
        for key in ("first_opening", "period", "opening_duration", "transit_duration"):
            if data[key] is not None:
                data[key] = str(data[key])
        self._routes[name] = route
        self._journal.append(["link", name, data])

    def passage(self, name: str) -> Passage:
        return self._routes[name]

    def preview(self, name: str) -> PassagePreview | None:
        return self.passage(name).preview(self.now)

    def establish(self, subject: str, fact: str) -> None:
        """Record one historical fact under a unique key. Later events get new keys."""
        subject, fact = _label(subject), _label(fact)
        if subject in self._facts:
            raise ValueError("settled fact already exists")
        self._facts[subject] = fact
        self._journal.append(["fact", subject, fact])

    def fact(self, subject: str) -> str:
        """GM only. A known rumour may have no established answer yet."""
        return self._facts[subject]

    def tell(self, observer: str, subject: str, source: str, statement: str) -> None:
        """Disclose exactly what was heard. Never derive testimony from a GM fact."""
        observer, subject, source, statement = map(
            _label, (observer, subject, source, statement)
        )
        self._receive(observer, subject, source, statement)
        self._journal.append(["tell", observer, subject, source, statement])

    def _receive(self, observer: str, subject: str, source: str, statement: str, *, about=()) -> None:
        """Apply an already validated disclosure. Its parent event owns replay."""
        account = Account(self.now, subject, source, statement)
        accounts = self._accounts.setdefault(observer, [])
        self.scenes._index(observer, len(accounts), (subject, *about))
        accounts.append(account)

    def known(self, observer: str, subject: str | None = None) -> tuple[Account, ...]:
        accounts = self._accounts.get(observer, ())
        if subject is None:
            return tuple(accounts)
        positions = self.scenes._topics.get(observer, {}).get(subject, ())
        # A related topic supports recall, but is not the primary subject.
        return tuple(accounts[i] for i in positions if accounts[i].subject == subject)

    def _inherit_memories(self, original: str | None, new: str) -> None:
        """Called only during a split. Preserve dates and sources, not GM facts."""
        if new in self._accounts:
            raise ValueError("new observer already has personal accounts")
        self.atlas._inherit_reports(original, new)
        if original is not None:
            self._accounts[new] = list(self.known(original))
            self.scenes._inherit(original, new)
            self.social._inherit(original, new)
            self.culture._inherit(original, new)

    def _segment(self, start=0, *, previous=1):
        """A suffix carries the minimum format required by the whole surviving branch."""
        events = self._journal[start:] if start else self._journal
        kinds = {e[0] for e in events}
        version = max((self._services[k][0] for k in kinds if k in self._services), default=1)
        return {"format": f"lw-{max(previous, version)}", "events": events}

    def dumps(self, *, compact=False) -> str:
        """Preserve the canonical readable journal by default, including unresolved testimony."""
        return _journal_text(self._segment(), compact=compact)

    @classmethod
    def loads(cls, text: str) -> Chronicle:
        """Build fresh state. Reject invalid saves without touching a live session."""
        return cls._from_data(json.loads(text, object_pairs_hook=_unique_fields))

    @classmethod
    def _from_data(cls, data):
        result = cls()
        result._extend(data)
        return result

    def _extend(self, data):
        """Replay parsed wire events into a private verifier. Discard it on any exception."""
        if not isinstance(data, dict) or data.keys() != {"format", "events"}:
            raise ValueError("invalid chronicle")
        version = data["format"]
        if (not isinstance(version, str) or version not in _VERSIONS
                or not isinstance(data["events"], list)):
            raise ValueError("unsupported chronicle format")
        # Old saves could assign the same flow to both crops and cultivation.
        # Replay those decisions as recorded, then preview with one shared balance.
        self.reserves._loading = True
        for index, event in enumerate(data["events"], start=len(self._journal)):
            try:
                match event:
                    case ["world", name, speed, parent, initial]:
                        self.add_world(name, _decode(speed), parent=parent,
                                         reading=_decode(initial))
                    case ["rate", name, speed, reason]:
                        self.change_rate(name, _decode(speed), reason)
                    case ["advance", duration]:
                        self.advance(_decode(duration))
                    case ["link", name, dict() as fields]:
                        values = fields.copy()
                        for key in ("first_opening", "period", "opening_duration",
                                    "transit_duration"):
                            if values[key] is not None:
                                values[key] = _decode(values[key])
                        self.link(name, Passage(**values))
                    case ["fact", subject, fact]:
                        self.establish(subject, fact)
                    case ["tell", observer, subject, source, statement]:
                        self.tell(observer, subject, source, statement)
                    case [str() as kind, *details] if kind in self._services:
                        minimum, owner = self._services[kind]
                        if _VERSIONS[version] < minimum:
                            raise ValueError("event requires a later journal version")
                        owner._replay(details)
                        if (owner in (self.background, self.personality, self.bouts,
                                      self.scenes, self.relationships, self.wilds, self.reserves,
                                      self.simulation, self.lives, self.turns, self.souls, self.arts,
                                      self.combat, self.expressions, self.integrity, self.heavens,
                                      self.energy, self.renewal_flow, self.spiritual_resources,
                                      self.regeneration, self.last_resort, self.battlefield_damage,
                                      self.studio, self.architecture, self.worldcraft, self.alchemy,
                                      self.formations, self.incarnations, self.pathcraft, self.treasures,
                                      self.invention, self.development, self.defences, self.protection, self.sustained)
                                and self._journal[-1][0] != kind):
                            raise ValueError("wrong journal family for this action")
                    case _:
                        raise ValueError("unknown event")
            except (KeyError, TypeError, ValueError, ZeroDivisionError) as exc:
                raise ValueError(f"invalid event at index {index}") from exc
        self.reserves._loading = False
