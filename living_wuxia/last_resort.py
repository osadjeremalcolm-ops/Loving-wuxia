"""A sacrifice funds one exchange. A prepared retreat saves attention, never the body."""

from dataclasses import dataclass, replace
from fractions import Fraction

from .geography import label


@dataclass(frozen=True, slots=True)
class Offering:
    source: str
    bonus: int
    years: Fraction = Fraction()
    damage: int = 0
    world: str = ""
    place: str = ""


@dataclass(frozen=True, slots=True)
class Refuge:
    vessel: str
    function: str
    form: tuple
    receiving_form: tuple
    site: str
    pool: str
    paid: Fraction
    evidence: str


class LastResort:
    def __init__(self, session):
        self._session = session
        self._charges = {}
        self._refuges = {}

    def _log(self, first, *args):
        self._session._journal[first:] = [["last_resort", *args]]

    def _participant(self, encounter, body):
        c = self._session
        f = c.combat._live(encounter)
        if (not f.enduring or body not in f.positions or f.positions[body].status != "engaged"
                or f.owners[body] != c.people.owner(body) or any(h.exposed for h in f.history)):
            raise ValueError("choose a current participant and settle any outstanding exposure")
        c.harvest._present(body, f.site)
        return f

    def _require(self, body, source):
        c = self._session
        use = {"world": "inner world", "years": "lifespan", "anchor": "anchor"}[source]
        owner = c.people.owner(body)
        c.endurance.require(body, "combat", "sacrifice", use)
        if c.progression.sealed(owner, "sacrifice", use):
            raise ValueError("the sacrifice is sealed")
        return owner

    def quote(self, body, *, source="years", steps=1, world="", place=""):
        """Only a finite forecast can pay in years. An immortal may have a real decline."""
        c, body = self._session, label(body)
        if type(steps) is not int or not 1 <= steps <= 3:
            raise ValueError("choose one, two or three steps")
        if source not in ("world", "years", "anchor") or source != "world" and (world or place):
            raise ValueError("name one source and identify a site only for a world")
        owner = self._require(body, source)
        if source == "years":
            forecast = c.longevity.forecast(body) if body in c.longevity._clocks else None
            if not forecast or forecast.remaining is None:
                raise ValueError("establish a finite lifetime or decline before burning years")
            r = forecast.renewal
            basis = r.total if r.total is not None else forecast.age + forecast.remaining
            years = basis * Fraction(steps**2, 100)
            if (not years or years > forecast.remaining
                    or r.total is not None and years > r.total - r.loss - forecast.age):
                raise ValueError("insufficient remaining years")
            return Offering(source, 2 * steps, years)
        score = c.integrity.assess(body)
        if source == "world":
            world, place = label(world), label(place)
            if (not c.interiors.held(world) or c.interiors.get(world).host != owner
                    or c.people.experience(owner).clock_body != body or not c.cosmos.supported(world)
                    or c.atlas.place(place).world != world):
                raise ValueError("use a supported interior held by the current host body")
            health = score.inner_world
        else:
            health = score.anchor
        damage = 6 * steps**2
        if not health or health < damage:
            raise ValueError("the source is absent or too damaged")
        return Offering(source, 2 * steps, damage=damage, world=world, place=place)

    def burn(self, encounter, body, *, evidence, source="years", steps=1, world="", place=""):
        """Pay immediately. A miss or retreat cannot buy back what was sacrificed."""
        c, body, evidence = self._session, label(body), label(evidence)
        f = self._participant(encounter, body)
        if self.pending(f.key, body):
            raise ValueError("one sacrifice at a time")
        offer = self.quote(body, source=source, steps=steps, world=world, place=place)
        first = len(c._journal)
        if offer.years:
            forecast = c.longevity.forecast(body)
            r = forecast.renewal
            # The horizon was measured from the previous review. Preserve elapsed decline.
            adjusted = replace(r, loss=r.loss + offer.years if r.total is not None else 0,
                               horizon=forecast.remaining - offer.years if r.horizon is not None else None)
            automatic = c.energy._ages.get(body) == len(c.longevity.history(body))
            c.longevity.revise(body, adjusted, reason=evidence)
            if automatic:
                c.energy._ages[body] += 1
                c.energy._burned[body] = c.energy._burned.get(body, 0) + offer.years
        else:
            layer = "inner_world" if source == "world" else "anchor"
            site = offer.place or "anchor"
            c.integrity.harm(body, f"sacrifice/{f.key}/{first}", losses={layer: offer.damage},
                             evidence=evidence, site=site)
            if source == "world":
                c.interiors.record(offer.world, offer.place, "Sacrificed part of the inner world",
                                   cause=evidence, effects=(f"Host world integrity −{offer.damage}",))
        self._charges[f.key, body] = offer, c.methods._form(body)
        self._log(first, "burn", f.key, body, evidence, source, steps, offer.world, offer.place)
        return offer

    def pending(self, encounter, body):
        c = self._session
        item = self._charges.get((encounter, body))
        if item:
            f = c.combat.get(encounter)
            if (not f.closed and f.positions[body].status == "engaged"
                    and body in c.people._owners and item[1] == c.methods._form(body)):
                return item[0]

    def enhance(self, fight, body, profile):
        offer = self.pending(fight.key, body)
        if not offer:
            return profile
        try:
            owner = self._require(body, offer.source)
        except ValueError:
            return profile
        if offer.world and (not self._session.cosmos.supported(offer.world)
                            or self._session.interiors.get(offer.world).host != owner):
            return profile
        n = offer.bonus
        return replace(profile, force=profile.force + n, guard=profile.guard + n,
                       spirit=profile.spirit + n,
                       notes=(*profile.notes, f"Sacrifice · {offer.source} +{n} for this exchange"))

    def consume(self, fight, body, move):
        """Only called by the encounter that owns the replayable exchange."""
        if move.tactic not in ("hold", "yield", "surrender"):
            self._charges.pop((fight.key, body), None)

    def _link(self, body, vessel, function):
        c = self._session
        owner = c.people.owner(body)
        if (vessel in (owner, body) or c.people._owners.get(vessel) != owner
                or not c.people.mind(owner).attachment(vessel).connected
                or function not in c.progression.available(owner)):
            raise ValueError("the prepared function needs a connected secondary body of the same person")
        # The destination can be off focus. Check its impairments without moving the mind.
        c.incarnations.ready(vessel, "receive")
        target = c.integrity.assess(vessel)
        if (not target.vitality or target.spirit <= 32
                or set(target.blocked).intersection(("concentration", "receive", function))
                or c.progression.sealed(owner, "receive", "withdraw")
                or not c.cosmos.supported(c.atlas.place(c.atlas.position(vessel)).world)
                or any(not f.closed and vessel in f.positions for f in c.combat._fights.values())):
            raise ValueError("the receiving vessel is unavailable")
        c.endurance.require(body, "concentration", "withdraw", function)
        return owner

    def prepare(self, body, vessel, *, function, evidence):
        """Prepay a single retreat into an existing secondary incarnation."""
        c = self._session
        body, vessel, function, evidence = map(label, (body, vessel, function, evidence))
        owner = self._link(body, vessel, function)
        c.endurance.require(body, "invoke", "combat")
        if c.progression.sealed(owner, "invoke"):
            raise ValueError("invocation is sealed")
        if c.progression.get(owner).rank >= 2:
            pool, cost = "qi", c.energy.cost(body, "signature")
        else:
            pool = "stamina"
            cost = c.reserves.get(body, pool).capacity / 20
            if not cost:
                raise ValueError("the vessel bond needs vital effort")
        first = len(c._journal)
        c.reserves.spend(body, {pool: cost}, reason=evidence)
        bond = Refuge(vessel, function, c.methods._form(body), c.methods._form(vessel),
                      c.atlas.position(vessel), pool, cost, evidence)
        self._refuges[body] = bond
        self._log(first, "prepare", body, vessel, function, evidence)
        return bond

    def escape(self, encounter, body, *, evidence):
        """Explicit withdrawal of the mind. Possessions, injury and restraints stay behind."""
        c, body, evidence = self._session, label(body), label(evidence)
        f = self._participant(encounter, body)
        bond = self._refuges.get(body)
        if not bond:
            raise ValueError("prepare the secondary incarnation before withdrawing")
        vessel = bond.vessel
        owner = self._link(body, vessel, bond.function)
        if (c.methods._form(body) != bond.form or c.methods._form(vessel) != bond.receiving_form
                or c.atlas.position(vessel) != bond.site):
            raise ValueError("reassess the changed incarnation and its anchor")
        first = len(c._journal)
        incident = f"withdrawal/{f.key}/{first}"
        if (vessel, incident) in c.endurance._injuries:
            raise ValueError("a withdrawal already bears this name")
        if f.bout:
            c.bouts.exchange(f.bout, "concede", evidence, actor=owner)
        c.people.attend(owner, (vessel,))
        c.people.set_clock_body(owner, vessel, reason=evidence)
        c.people.link(body, False, reason=evidence)
        c.integrity.harm(vessel, incident, losses={"spirit": 12}, site="spirit", evidence=evidence)
        f.positions[body] = replace(f.positions[body], status="withdrawn")
        for other, position in f.positions.items():
            if position.bound_by == body:
                f.positions[other] = replace(position, bound_by="")
        active = sum(p.status == "engaged" for p in f.positions.values())
        c.combat._fights[f.key] = replace(f, revision=f.revision + 1,
                                         closed="Withdrawal into a second body" if active < 2 else "")
        self._charges.pop((f.key, body), None)
        del self._refuges[body]
        self._log(first, "escape", f.key, body, evidence)
        return vessel

    def brief(self, body):
        if body in self._refuges:
            yield f"Prepared vessel · {self._refuges[body].vessel} · recheck before withdrawal"
        for encounter, who in self._charges:
            if body == who and (offer := self.pending(encounter, body)):
                yield f"{encounter} · {offer.source} sacrificed · +{offer.bonus} on the next active exchange"
        if bond := self._refuges.get(body):
            yield f"Prepared refuge · {bond.vessel} at {bond.site} · check link and {bond.function}"

    def _replay(self, event):
        match event:
            case ["burn", encounter, body, evidence, source, steps, world, place]:
                self.burn(encounter, body, evidence=evidence, source=source, steps=steps,
                          world=world, place=place)
            case ["prepare", body, vessel, function, evidence]:
                self.prepare(body, vessel, function=function, evidence=evidence)
            case ["escape", encounter, body, evidence]:
                self.escape(encounter, body, evidence=evidence)
            case _:
                raise ValueError("unknown last resort event")
