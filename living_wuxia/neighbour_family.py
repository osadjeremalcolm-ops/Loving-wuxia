"""Two generations at the house of return letters. A marriage conveys no seal."""

from dataclasses import replace

from .background_estates import ClaimRight, JudgeRight
from .background_family import AnswerFamily, CelebrateMarriage, OfferMarriage
from .background_social import Overture, Respond
from .identity import Community
from .motives import Heard, View
from .personality import Goal
from .relationships import Response
from .simulation import After
from .sovereign_lands import DAY


def _register(c, house, home, elder, heir, dusk):
    """An adult descendant can petition the current holder during their lifetime."""
    proof = "Both halves of the old birth slip bear the same seal."
    c.lineages.record(heir, (elder,), reason=proof)
    c.households.recognise(house, heir, elder, "child", evidence=proof)
    for who in (elder, heir):
        person = c.people.person(who)
        c.people.revise_person(who, replace(person, households=(*person.households, house)),
                               reason="Named on the register of return letters.")
    c.households.divide(house, {"register": elder, "treasury": elder},
                        evidence="The family keeps its ledger and cash under separate seals.")
    claim = ClaimRight(house, "register", elder, elder,
                       "I matched the names of all six missing crews. Let me keep the register.",
                       relative=elder, relation="child")
    petition = house + "/claim"
    c.personality.pursue(petition, heir, home, (
        Goal("Take responsibility for missing names", "family", (claim,)),),
        first=dusk + 2 * DAY - 8 * 60, reason="Present the corrected crew lists.")
    grant = JudgeRight(house, "register", elder, heir, f"activity/{petition}/1",
                       "Take the name seal. The cash box stays with me.", clear=True)
    testimony = Heard(f"right/{len(house)}/{house}/register", statement=claim.evidence)
    c.simulation.pursue(house + "/ruling", After(petition, heard=testimony), elder, home, (
        Goal("Pass on the name seal", "family", (grant,)),),
        delay=DAY, reason="Check the lists, the current deed and any outstanding claims.")


def _court(c, house, home, heir, partner, dusk):
    """Each invitation needs a heard reply. A change of heart can stop the chain."""
    first, second = (c.people.person(who).name for who in (heir, partner))
    subject = house + "/letters"
    for actor, other, event in ((heir, partner, "accepted"), (partner, heir, "joined")):
        c.social.record(actor, other, "discretion", "trusted",
                        reason="For three seasons neither has opened the other's sealed letters.")
        c.relationships.watch(actor, Response(
            event, "courtship", "courting", "We chose to hang our ribbons together.",
            subject=subject, toward=other))
    invite = Overture(partner, subject,
                      "Shall we hang our ribbons together this year and court openly?", first)
    c.personality.pursue(house + "/ribbon", heir, home, (
        Goal("Court a trusted correspondent", "family", (invite,),
             requires=(View(partner, "discretion", "trusted"),)),),
        first=dusk, reason="The house hangs ribbons for those who made it home.")
    yes = Respond(heir, subject, "accept", "Yes. Tie yours beside mine.", second,
                  terms=invite.words)
    no = Respond(heir, subject, "decline", "Leave mine on its own.", second,
                 terms=invite.words)
    c.simulation.pursue(house + "/reply", After(house + "/ribbon", heard=Heard(
        subject, statement=invite.words)), partner, home, (
            Goal("Hang the ribbons together", "family", (yes,),
                 requires=(View(heir, "discretion", "trusted"),)),
            Goal("Refuse a courtship without trust", "family", (no,))),
        delay=30, reason="Choose how to answer the invitation.")
    proposal = house + "/proposal"
    event = f"activity/{proposal}/1"
    offer = OfferMarriage(partner, "Keep both rooms in this courtyard.",
                          "Neither partner inherits a seal through marriage.",
                          "Will you marry me when the return lamps are lit?", first)
    c.simulation.pursue(proposal, After(house + "/reply", option=0,
                        heard=Heard(subject, statement=yes.words)), heir, home, (
        Goal("Ask to marry", "family", (offer,), requires=(
            View(partner, "courtship", "courting"), View(partner, "discretion", "trusted"))),),
        delay=DAY, reason="Offer terms after a willing reply.")
    accept = AnswerFamily(heir, event, "accept", "Yes, with a key to each door.",
                          second, terms=offer.terms)
    decline = AnswerFamily(heir, event, "decline", "No. I want to keep my own calendar.",
                           second, terms=offer.terms)
    c.simulation.pursue(house + "/answer", After(proposal, heard=Heard(
        "family/" + event, statement=offer.terms)), partner, home, (
            Goal("Share a courtyard", "family", (accept,), requires=(
                View(heir, "courtship", "courting"), View(heir, "discretion", "trusted"))),
            Goal("Keep a separate calendar", "independence", (decline,))),
        delay=DAY, reason="Weigh the exact terms against present priorities.")
    ceremony = CelebrateMarriage(partner, event, "Two return lamps burn beneath a single arch.")
    c.simulation.pursue(house + "/lamps", After(house + "/answer", option=0, heard=Heard(
        "family/" + event, statement=accept.words)), heir, home, (
            Goal("Light the wedding lamps", "family", (ceremony,)),),
        delay=2 * DAY, reason="Light the lamps only with both partners present and still willing.")


def setup(c, town, cast):
    house, home = town.prefix + "/family", town.site("homes")
    c.people.add_community(house, Community(
        town.motif + " House of Return Letters", places=(home,),
        sustenance="Matching the names on river manifests to letters held for absent kin.",
        recognition="The family recognises both halves of a stamped birth slip.",
        customs=("Hang a ribbon at the gate for each traveller who returns.",)),
        reason="A family of letter keepers lives in the courtyard.")
    now = c.reading("sky")
    dusk = (now // DAY) * DAY + 17 * 60 + 13
    if dusk <= now:
        dusk += DAY
    _register(c, house, home, cast["elder"], cast["heir"], dusk)
    _court(c, house, home, cast["heir"], cast["partner"], dusk)


def details(c, town, who):
    """Only the posted register and celebrated union are public."""
    house, elder, heir, partner = (town.prefix + "/" + k
                                   for k in ("family", "elder", "heir", "partner"))
    lines = []
    if who in (elder, heir):
        holder = c.households.holder(house, "register")
        if holder:
            lines.append(f"The name seal is registered to {c.people.person(holder).name}.")
        else:
            lines.append("The name seal has no registered keeper.")
        if c.households.kin_history(house, heir, elder, "child")[-1].accepted:
            lines.append(f"The register names {c.people.person(heir).name} as "
                         f"{c.people.person(elder).name}’s child.")
    if who in (heir, partner):
        try:
            match = c.households.match(f"activity/{house}/proposal/1")
        except KeyError:
            return tuple(lines)
        if match.celebrated is not None:
            other = partner if who == heir else heir
            name = c.people.person(other).name
            if match.ended is not None:
                lines.append(f"The marriage to {name} has ended.")
            else:
                lines.append(f"The lamp record names {name} as spouse.")
    return tuple(lines)
