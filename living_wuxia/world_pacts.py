"""VIII.16. An institution may negotiate a use of one directed gate.

Custody, government, membership, passage schedules and shared capacity remain
with their original owners. A lawful route need not be physically open today.
"""

from dataclasses import dataclass, replace
from fractions import Fraction

from .geography import label
from .training import _distinct


@dataclass(frozen=True, slots=True)
class WorldPact:
    when: Fraction
    institution: str
    world: str
    gate: str
    by: str
    delegate: str
    agreement: str
    modes: tuple[str, ...]
    basis: str
    power: str
    function: str | None
    revoked: Fraction | None = None
    ended_by: str = ""
    reason: str = ""


class WorldPacts:
    def __init__(self, session):
        self._session = session
        self._pacts: dict[str, WorldPact] = {}

    def get(self, key):
        return self._pacts[label(key)]

    def _represents(self, world, delegate):
        """Verify a connection. The keeper supplies evidence of the actual mandate."""
        c = self._session
        entry = c.interiors.get(world)
        who = c.people.person(delegate)
        return (c.people.experience(delegate).state != "ended"
                and (delegate == entry.host or delegate in entry.profile.spirits
                     or not set(who.communities).isdisjoint(entry.profile.governments)
                     or any(c.atlas.place(home).world == world for home in who.homes)))

    def ratify(self, key, institution, world, gate, *, by, delegate, agreement, modes,
               basis, power="passage", function=None):
        """Record agreed terms. A gate either into or out of the interior may qualify."""
        key, institution, world, gate = map(label, (key, institution, world, gate))
        by, delegate, agreement, basis, power = map(label, (by, delegate, agreement, basis, power))
        c = self._session
        modes = _distinct(modes)
        if key in self._pacts or not modes or not set(modes) <= set(c.gates.get(gate).modes):
            raise ValueError("choose a fresh pact and uses the gate supports")
        if function is not None:
            function = label(function)
            if "body" not in modes:
                raise ValueError("a traveller's function requires bodily passage")
        route = c.passage(gate)
        if world not in (route.origin, route.destination) or not c.cosmos.supported(world):
            raise ValueError("the gate must serve the living interior")
        c.institutions.require(institution, by, power)
        parties = c.social.proposal(agreement).participants
        if (by == delegate or by not in parties or delegate not in parties
                or not c.social.agreed(agreement) or not self._represents(world, delegate)):
            raise ValueError("the institution and the represented world must agree")
        entry = WorldPact(c.now, institution, world, gate, by, delegate, agreement,
                          modes, basis, power, function)
        self._pacts[key] = entry
        c._journal.append(["pact", "ratify", key, institution, world, gate, by, delegate,
                           agreement, modes, basis, power, function])
        return entry

    def revoke(self, key, *, by, reason):
        key, by, reason = map(label, (key, by, reason))
        c, entry = self._session, self.get(key)
        if entry.revoked is not None:
            raise ValueError("this grant has already ended")
        if by == entry.delegate:
            c.people._active(by)
        else:
            c.institutions.require(entry.institution, by, entry.power)
        self._pacts[key] = replace(entry, revoked=c.now, ended_by=by, reason=reason)
        c._journal.append(["pact", "revoke", key, by, reason])
        return self._pacts[key]

    def active(self, key):
        c, entry = self._session, self.get(key)
        return (entry.revoked is None and c.institutions.active(entry.institution)
                and c.social.agreed(entry.agreement) and c.cosmos.supported(entry.world)
                and self._represents(entry.world, entry.delegate))

    def preview(self, key, mode, units=1, *, unit=None, at=None):
        """An opportunity on present terms. Recheck at departure after any wait."""
        entry = self.get(key)
        mode = label(mode)
        if mode not in entry.modes or not self.active(key):
            return None
        return self._session.gates.preview(entry.gate, mode, units, unit=unit, at=at)

    def cross(self, key, body, *, by, anchor, exit_plan, reason):
        """One member or named signatory. Recheck the pact when replaying the journey."""
        key, body, by, reason = map(label, (key, body, by, reason))
        anchor, exit_plan = label(anchor), label(exit_plan)
        c, entry = self._session, self.get(key)
        c.institutions.require(entry.institution, by, entry.power)
        trip = self.preview(key, "body")
        if not trip or trip.entry != c.now:
            raise ValueError("no agreed bodily passage now")
        person = c.people.owner(body)
        if (person not in c.social.proposal(entry.agreement).participants
                and not c.institutions.roles(entry.institution, person)):
            raise ValueError("the traveller needs membership or a place in the agreement")
        c.endurance.require(body, "crossing")
        if entry.function:
            c.endurance.require(body, entry.function)
            try:
                until = c.progression.available_until(person, entry.function)
            except KeyError as exc:
                raise ValueError("the traveller lacks an established function") from exc
            if until is not None and until < trip.arrival:
                raise ValueError("the traveller's support ends in transit")
        trip = c.gates._cross(entry.gate, body, anchor, exit_plan)
        c._journal.append(["pact", "cross", key, body, by, anchor, exit_plan, reason])
        return trip

    def ship(self, key, source, shipment, quantity, *, by, recipient, reason, loss=0):
        """Dispatch a confirmed release from a real lot through the agreed gate."""
        key, source, shipment = map(label, (key, source, shipment))
        by, recipient, reason = map(label, (by, recipient, reason))
        c, entry = self._session, self.get(key)
        c.institutions.require(entry.institution, by, entry.power)
        if "cargo" not in entry.modes or not self.active(key):
            raise ValueError("this agreement does not allow cargo now")
        cargo = c.harvest._ship(source, shipment, quantity, entry.gate, recipient, loss, reason)
        c._journal.append(["pact", "ship", key, source, shipment, quantity, by,
                           recipient, loss, reason])
        return cargo

    def _replay(self, event):
        match event:
            case ["ratify", key, institution, world, gate, by, delegate, agreement, modes,
                  basis, power, function]:
                self.ratify(key, institution, world, gate, by=by, delegate=delegate,
                            agreement=agreement, modes=modes, basis=basis, power=power,
                            function=function)
            case ["revoke", key, by, reason]:
                self.revoke(key, by=by, reason=reason)
            case ["cross", key, body, by, anchor, plan, reason]:
                self.cross(key, body, by=by, anchor=anchor, exit_plan=plan, reason=reason)
            case ["ship", key, source, shipment, quantity, by, recipient, loss, reason]:
                self.ship(key, source, shipment, quantity, by=by, recipient=recipient,
                          loss=loss, reason=reason)
            case _:
                raise ValueError("unknown world pact event")
