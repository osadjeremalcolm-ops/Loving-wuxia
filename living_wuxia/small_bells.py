"""XI.9. A village paid for a brass fitting. The mountain has a new echo."""

from dataclasses import replace

from .chronicle import Chronicle
from .commissions import Commission
from .geography import Place, Route
from .identity import Body, Person
from .institutions import Institution


def small_bells() -> Chronicle:
    c = Chronicle()
    c.add_world("pass")
    c.atlas.add_place("ridge", Place("pass", "The old chime"))
    c.atlas.add_place("ledge", Place("pass", "The shepherds' turning"))
    c.atlas.add_route("go", Route("ridge", "ledge", duration=12))
    c.atlas.add_route("back", Route("ledge", "ridge", duration=18))
    for who, name, job in (("maker", "Old Ma", "Chime maker"), ("junior", "Ash", "Fitter"),
                           ("client", "Fang", "Village steward"), ("shepherd", "Zhi", "Shepherd")):
        c.people.add_person(who, Person(name, occupations=(job,)),
                            Body("Human", senses=("sight", "hearing")), place="ridge")
    i = c.institutions
    i.found("hall", Institution(
        "Hall of Small Bells", "A league of brass workshops", "ridge",
        "Keep the safe descents audible.", "An annual subscription from each village",
        "The pass villages", "Fit the youngest goat in every flock with a new bell.",
    ), founder="maker", powers=("appoint", "assign", "review"),
            reason="The villages pool brass from three ruined gongs.")
    i.grant("hall", "junior", "journeyman", by="maker", duties=("inspect the wind chime",),
            reason="Ash takes the autumn inspection route.")
    c.commissions.assign("chime", "hall", ("junior",), Commission(
        "client", "ridge", "Inspect the chime and replace the fitting if broken.",
        "Mist travellers", "Two fittings and a mule", "Leave the tree standing.",
        "The descent is blind after midday.", "A working fitting demonstrated to Fang.",
        "Tell the village about damage to its trees.",
    ), by="maker", duty="inspect the wind chime", reason="Fang calls in the annual service.")
    c.establish("cut", "The new quarry face throws the loudest echo over a cliff.")
    c.tell("junior", "inspection", "Fang", "I can hear it from here. Show me the pin still turns.")
    c.tell("junior", "walk", "Zhi", "My goats won't follow the loud note. Walk down with me?")
    c.tell("junior", "tools", "Your work slip",
           "Replace a broken fitting. The village keeps its own trees.")
    return c


def inspect(c: Chronicle):
    """Zhi has offered the walk. The player chooses whether to take it."""
    if c.commissions.get("chime").outcome:
        raise ValueError("this job is closed")
    a = c.atlas
    walk = a.plan("ridge", "ledge", actor="junior", load=2)
    escort = a.plan("ridge", "ledge", actor="shepherd", load=2)
    if (not walk or not escort or walk.legs != escort.legs or len(walk.legs) != 1
            or a.position("junior") != "ridge" or a.position("shepherd") != "ridge"
            or "hearing" not in c.people.body("junior").senses):
        raise ValueError("the two walkers must be ready to hear the chime")
    c.people._check_travel("shepherd")
    leg = walk.legs[0]
    a.travel("junior", leg, load=2)
    remaining = a.budgets("shepherd").get(leg.mode)
    if remaining is not None:
        a.set_budget("shepherd", leg.mode, remaining - (leg.arrival - leg.departure),
                     reason="Zhi leads the party to the turning.")
    a.locate("shepherd", "ledge", reason="Zhi walks alongside Ash with the goats.")
    c.commissions.record("chime", "ledge", c.fact("cut"), witnesses=("junior", "shepherd"))
    c.people.perceive("junior", "hearing", "echo", "Beneath the new cut",
                      "The note above the cliff is louder than the one above Zhi's path.")


def broaden(c: Chronicle) -> Commission:
    """Propose a different job after the walk. No assent is presumed."""
    current = c.commissions.get("chime")
    if (current.outcome or not c.known("junior", "echo")
            or c.atlas.position("junior") != "ridge" or c.atlas.position("client") != "ridge"):
        raise ValueError("bring the evidence back to Fang first")
    new = replace(current.warrants[-1].brief, request="Hang an answering bell at the turning.",
                  provision="One small brass bell and Fang's written permission.",
                  fulfilment="A traveller finds the safe path in mist from both directions.")
    c.social.propose("second", "junior", ("client", "junior"), new.terms())
    return new
