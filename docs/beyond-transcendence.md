# Higher workings in play

The Reed Sky's rain has stopped. Across the same cluster two shrines still hear the
storm. Lin can bring rain to the ferry landing through a single thread. A second anchor
would let the ferry keep running if one shrine goes silent. Mei has learned Rain Palm,
which needs the law of rain at the place where she uses it. The fate of the shrines can
therefore change her options in the middle of a fight.

## A playable example

Run this Python example from the repository root. The two shrines are on different
worlds. The ferry clock runs twice as fast as the first shrine's clock.

```python
from living_wuxia import Ability, Body, Chronicle, Person, Place, Reserve
from living_wuxia.cosmology import LOCAL_CLUSTER, WorldProfile

c = Chronicle()
for place in ("east", "west", "ferry"):
    c.add_world(place, 2 if place == "ferry" else 1)
    c.atlas.add_place(place, Place(place, place))
    laws = () if place == "ferry" else ("rain",)
    sky = WorldProfile(place, "Sister worlds", "Returning monsoon", laws=laws)
    c.cosmos.chart(place, sky, cluster=LOCAL_CLUSTER, reason="Ferry survey")

for actor, site, rank in (("lin", "east", 22), ("mei", "ferry", 4)):
    c.people.add_person(actor, Person(actor), Body("Human"), place=site)
    c.progression.establish(actor, rank, basis="The trials at West Shrine")
    c.reserves.set(actor, "qi", Reserve(6, 6, 3), reason="Dawn")

palm = Ability("Rain Palm", "Shrine school", "strike", "Raider", "Break a grip",
               "One qi", "One breath", "Shelter", "Practice", laws=("rain",))
c.arts.define("palm", palm, costs={"qi": 1})
c.arts.learn("mei", "palm", evidence="Three seasons with the ferryman")
assert not c.arts.assess("palm", "mei").possible

bond = c.heavens.project("storm", "lin", "weave", "ferry", "rain",
                         anchors=("west",), qi=2, duration=10,
                         evidence="Both shrine bells answer the ferry bell")
assert c.methods.ready("mei", "strike", art="palm").costs == (("qi", 1),)
c.methods.commit("rescue", "mei", "strike", art="palm", target="Raider",
                 result="The ferryman pulls the rope free")
assert c.reserves.get("lin", "qi").amount == 4
assert c.reserves.get("mei", "qi").amount == 5

c = Chronicle.loads(c.dumps())
assert c.heavens.get("storm") == bond
c.advance(5)
assert not c.heavens.active("storm")
assert not c.arts.assess("palm", "mei").possible
```

The GM supplied the outcome of Mei's attempt. The engine checked its supporting
law, availability and costs. Use the encounter system for a contested exchange.
The five elapsed reference minutes in this example demonstrate expiry.

## What each working changes

Each row gives the minimum current rank. A higher practitioner may use an earlier
working within that working's own scope. The scope is the widest common address of
the named sites. An act at one destination leaves other places in that scope alone.

| Rank | Operation | Widest scope or placement | Effect |
| --- | --- | --- | --- |
| 21 | `thread` | World cluster | Project a locally supported law to a second site. |
| 22 | `weave` | World cluster | Project from at least two source sites. One surviving source keeps the law in force. |
| 23 | `current` | Star Sea | Transfer an exact amount of qi to a different person's replenishable reserve. |
| 24 | `axis` | Universe | All participating sources must uphold the same law. Additional anchors improve a combat art that requires it. |
| 25 | `exception` | Universe | Suspend an existing local law at a destination. Its export from there also stops. |
| 26 | `translate` | Multiverse | Carry a law under a different name supplied in `result`. The receiving art must recognise that name. |
| 27 | `cycle` | Multiverse | Preserve one paid projection through a loss of source, control or rank, until destination expiry or severance. |
| 28 | `relay` | Many Shores | Carry a supported law across independent multiverses. |
| 29 | `seed` | Dependent world | Start a mapped subsidiary clock relative to the practitioner's present world. |
| 30 | `birth` | Independent world | Start a root clock and place an independent world at an explicit cluster address. |

### Projections

Pass a fresh key, body, operation, destination place and law to `c.heavens.project`.
Supply positive `qi` and `duration` and record the supporting `evidence`. Duration is
in minutes at the destination. A later change of clock rate affects when the bond
expires. The body's site supplies the first anchor. For `weave` and `axis`, supply
additional distinct sites in `anchors`. Other projections take only the first source.

Each source must independently support the law when the working begins, except
that `exception` identifies a law at the destination. A source can draw on world
laws, local habitat or a living art. A projection by itself cannot sustain another
projection. The GM decides whether a translation preserves the meaning claimed.
Each site must be a real Atlas place in a supported, charted world.
A change of cosmic address can cut a working off from a former neighbour.

Read the original record with `c.heavens.get(key)`. Check current support with
`c.heavens.active(key)` and the laws available to an art with
`c.interiors.assess(place, laws=("rain",))`. An exception takes precedence over
simultaneous grants. For an axis, the strongest applicable working supplies one
point of technique per extra anchor. Combat technique is capped at two. Multiple
axes cannot stack. A projected law enables a matching learned technique subject
to the art's normal requirements and separate activation costs.

Temporary interruptions can resolve before expiry. `c.heavens.end(key, reason=...)`
permanently severs a bond. An expired or severed bond keeps its original evidence.
A cycle can preserve a law through a disaster. It cannot restore the dead or erase
an established loss.

### Currents and creation

`c.heavens.current(key, body, recipient, qi=amount, evidence=reason)` checks both
sites, the sender's outlet and the recipient's remaining capacity. Both bodies
must be under voluntary control. The full amount leaves one reserve and reaches
the other in the same event. A failed transfer leaves both balances intact.

`c.heavens.create(key, body, world, profile, qi=amount, evidence=reason, rate=1)`
takes a new clock key and a `WorldProfile`. Omit `cluster` for a seed. Supply a
`Cluster` for an independent birth. The new world receives a clock, geography and
its stated world laws. Its creator still needs to establish any sites, inhabitants,
roads or gates. The choice to name a particular cluster remains a GM decision.

### Costs, protection and replay

The contextual GM establishes the scale of the offering, duration, method and
fictional evidence. Supply integers or exact fractions. An empty justification,
zero cost, insufficient reserve, excessive outlet, absent authority or repeated
key rejects the operation. A seal or injury affecting the operation, `authority`
or `anchor` can interrupt a bond. Opening a working also checks `invoke`. Losing
the cultivated anchor to cumulative trauma can therefore disable a projection.
The independent cycle is the exception after its original payment.

Every successful working uses a unique key across the three entry points.
A `heavens` journal event requires format `lw-51`. Replay reconstructs the
working, its checks and payment once. Knowledge of a hidden site or distant event
still requires evidence in the fiction. See [Thirty realms](thirty-realms.md)
for the progression and the GM's questions at each crossing.
