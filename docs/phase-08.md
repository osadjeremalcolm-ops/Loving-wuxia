# Phase VIII · Inner Worlds, civilisations and interaction between worlds

Read the [full sixteen sections](../rules/phase-08.txt) alongside the [twenty realms](phase-07.md). A child's first experience of a world might be turning a green stone until it sings. Three generations later someone born there might know the sky by a name the creator has never heard.

Run `python3 -m living_wuxia --inner vale` to open as the painter. Add `--save saves/vale.json` to write a new private journal in an existing directory. Each example below begins independently. For a saved opening substitute `c = Chronicle.loads(path.read_text(encoding="utf-8"))` with the appropriate Python path and import `Chronicle` from `living_wuxia`. Run continuations on copies when trying alternative futures. The guide contains **keeper information**.

## Review of depth, originality and balance

| Question for play | A failure to watch for | A decision that changes the next scene |
|---|---|---|
| Depth · What continues while the host sleeps? | A thousand years pass and the same steward is waiting with the same request. | Give the office a successor, find the oldest surviving document, then ask who still recognises the seal. A successor may personally remember the event if their lifespan permits it. |
| Originality · What could people learn only by living here? | The inner country offers another shop selling the host's familiar arts. | Fruit with two ripening dates gives rise to a picking technique, a legal dispute, a pigment and a movable seam. A rider can learn from a painter. |
| Balance · Who pays for a miracle? | Every year inside becomes free experience, supplies or labour for the owner. | Establish the reserve that sustains the rate, the body that actually worked, the shelf life, the crossing and who has authority to release the goods. |
| Agency · Who takes the next action? | The host dictates every response or is always too late to matter. | A resident can cut a dangerous connection. The owner might notice the silence, ask the judge to pause a bout, or trust the residents to handle it. |
| Scale · How much detail is useful now? | Every quiet lake needs a census, a spirit and a crisis. | For an empty wheel, a remembered sound and the cost of one change can sustain a season of play. Add named places and people when a choice needs them. |

The following numbers describe particular examples. They set no universal growth rates, realm requirements, limits on population or tariff for a spell. The keeper decides what an established capability can do. Preserve an unusual success when someone has earned it.

## Starting from a life · VIII.1–4 and VIII.13

Take two students of the same Water Palm. A sluice worker has learned to send the first surge into a spare channel. Her early delta may survive one blocked arm and lose its far bank when both arms fill. A ferryman has learned to find a patch of stillness even when the pole is shaking. A turning well with a dry centre gives him somewhere to stand, provided he can find the centre again. Let them compare notes. A shared teacher can recognise both methods and still be wrong about which will support a village.

Give the player something to test. Distinguish a remembered scene, an image of circulation and a persistent place by what a later visit can establish. A nick may remain where the player cut a reed. Silt can obscure a mark. A teacher who only felt a disturbance has a different piece of evidence. When a place is established, its clock and atlas entries can precede the first reliable account of its nature.

### Seven green stones

Shen Su once slept above a turning mill. She feels the inner wheel through her teeth. On the first still evening she can afford five reversals before the next close pass. One spin costs three coastal hours and one measure of qi. The two singing stones already face inward. A curious experiment on either of them can teach her something and leave her a turn short.

```python
from living_wuxia.green_stones import green_stones, listen, spin

c = green_stones()
for stone in range(3, 8):
    spin(c, stone)
    c.advance(1440 - 180)
assert listen(c) == (1, 2, 3, 4, 5, 6, 7)
assert c.reserves.get("owner", "qi").amount == 0
assert c.progression.get("owner").rank == 6
```

Here the scoops trap air. A student might propose a scoop of paper, a new way to feel pressure, or a test that needs no reversal at all. Establish what can reach the stone and whether a temporary scoop lasts until the close pass. The helper resolves one known technique. For other solutions, record the actual change and cost. No combat art, disciple, harvest or realm advancement is required to make a recurring chord valuable.

### A world already in play

The Phase VII island town occupies a place an old diagram calls a vent. The town has a population, an economy and a potter before anyone settles whether the elder is still capable of coordinating a tide. The following continuation gives it a history as an interior and examines a proposed nursery.

```python
from living_wuxia import Habitat, Interior, Place
from living_wuxia.renewal import three_islands

c = three_islands()
c.interiors.found("basin", Interior(
    "basalt", "A lip of volcanic glass", "The western and northern returns",
    will="Send tidal pressure toward the least obstructed vent.",
    governments=("kilns",), contingency="The townspeople can open the old side sluice.",
), founder="elder", reason="Both surviving islands still answer a single tide.")
c.atlas.add_place("pool", Place("basin", "Slip pond", parent="basalt"))
c.interiors.habitat("pool", Habitat(
    ("water", "daylight", "red weed"), occupants=("silt spirit eggs",),
    cycle="Tile washers draw off the upper layer at dusk.",
), reason="The potter lifted the first bucket.")
check = c.interiors.assess("pool", needs=("water", "warmth", "red weed"),
                           laws=("return of vapour",))
assert check.missing == ("warmth", "return of vapour")
assert check.occupants == ("silt spirit eggs",)
assert c.people.bodies_in("basin") == {"potter"}
```

Those missing conditions describe this proposed method. An imported fish might survive a cold night if moved into the kiln house. A keeper might collect vapour with a roof or use a different species. Give the potter a say about who carries the buckets. If a fish eats eggs, follow the loss of the spirit's work in the silt. If the animals coexist, let them coexist.

`habitat` records a whole local description at that instant. Use `dataclasses.replace` on the last `habitat_history(place)` entry's `habitat` to keep unaffected properties. A named condition is established at a site, with no inference from similar names or a neighbouring hill. Use Phase II veins for measured flow, the atlas for terrain and routes, a census for approximate totals and People for the individuals who might do something today. Avoid counting a named person twice.

## Gates, messages and injuries · VIII.5 and VIII.10

A Phase I `Passage` tells you **when** a route opens. Register a `Gate` on its key for the two exact places, direction, kinds of contact and optional capacity. The GM establishes access and any opposition. The machinery enforces the declared physical limits.

| Operation | Required evidence | What survives |
|---|---|---|
| `gates.cross` | A directed body at the departure point, an anchor, an exit plan and a reason | A new position and the crossing history. A way back still needs its own route. |
| `gates.send` | A directed sender, a receiving body at the far end with an available sense, and one of `signal`, `sense`, `voice` or `dream` | One dated observation for that body's mind. Use the received sound or colour if the code is unknown. |
| `gates.transfer` | An untracked item the GM has established there, such as a purse, with a count and reason | A private record of capacity used. Counted lots go through `harvest.ship`. |
| `gates.conduct` | A bond capable of `power` or `injury` and a resolved effect | A dated path and load. With a power draw, the source reserve pays on departure. Resolve any healing, damage or storage at the far end separately. |

A gathered crowd might hear one shout. Resolve that broadcast once, then use the existing account methods for the other actual witnesses. A sleeping person with no receptive body cannot receive a deliberate message by this method. A dream encounter can use an active dream body. Finding a collapsed barn is evidence about the barn. Trace its relation to a vulnerable core before ruling that the host was injured.

`c.preview` is the bare schedule. `c.gates.preview` includes capacity, condition and mode. A future entry lets the GM play out the wait. A dispatch requires an opening **now**. The closing instant excludes new departures. The gate can shut after entry and the traveller still arrive. All uses consume the shared allowance for that window. With no period there is one window, so choose unlimited capacity for a permanent road if appropriate. Closing and reopening a door does not grant another load.

Transit resolves in one operation at the current rates. The traveller follows the departure clock through that interval. On arrival their body starts using the destination clock. For a contested voyage with a change of rate, interception or independent time aboard, give the intervening vessel a place and resolve shorter legs. Ask what the intruder knows, who can see their approach and what can sustain them after arrival. An open road leaves the court free to turn them away.

```python
from living_wuxia import Chronicle, Gate, Passage, Place

c = Chronicle()
c.add_world("outside")
c.add_world("middle", 2, parent="outside")
c.add_world("deep", 3, parent="middle")
c.atlas.add_place("needle", Place("deep", "Needle foot"))
c.atlas.add_place("eye", Place("outside", "Needle eye"))
c.link("thread", Passage("deep", "outside", period=60, opening_duration=5))
c.gates.open("thread", Gate("needle", "eye", ("injury",), capacity=1,
                            bypass="A single bronze needle pierces both boundaries."),
             reason="The two ends share a fracture.")
c.gates.conduct("thread", "injury", 1, effect="A chip flies from the eye.",
                reason="The needle foot froze in the rock.")
assert c.gates.preview("thread", "injury").entry == 60
assert c.gates.preview("thread", "signal") is None
c.advance(1440)
assert c.reading("deep") == 6 * 1440
```

When a direct route would skip an intervening ancestor, the gate needs a specific bypass. Without the needle, take each boundary separately. A person carrying a letter between the two doors may arrive too late, open it, lose it or decline the journey. Neither endpoint grants sight into the middle world.

## Fruit, labour and a narrow lift · VIII.6

Eight beds yield five baskets each. Four baskets go to the root spirits under the compact. Twelve belong to the two picking households. Bei has promised all twenty-four of the remaining baskets to Cai at the quay. The cracked ladle admits nine at a time. The orchard runs twice as fast as the quay.

| Reference minute | Orchard minute | Consequence under the example rates |
|---|---|---|
| 0 | 0 | First opening. Nine can leave. Fifteen remain with Bei. |
| 60 | 120 | Second opening. Nine more can leave. Six remain. |
| 90 | 180 | The six can be ready if the tender agreed and spent thirty reference minutes drying them. |
| 120 | 240 | Fresh fruit still in the orchard spoils at this instant. The third opening can take a preserved batch. |

```python
from living_wuxia import Chronicle
from living_wuxia.moon_pears import moon_pears

c = moon_pears()
h = c.harvest
assert [h.available(k) for k in ("compact", "families", "pears")] == [4, 12, 24]
for key in ("first", "second"):
    if key == "second":
        c.advance(60)
    h.ship("pears", key, 9, gate="pear-gate", recipient="buyer")
    h.receive(key)
assert h.available("pears") == 6
late = Chronicle.loads(c.dumps())
late.advance(60)
assert late.harvest.spoiled("pears")
assert late.harvest.available("first") + late.harvest.available("second") == 18

c.social.answer("dry", "keeper", "accept")
assert c.social.agreed("dry")
c.advance(30)
h.preserve("pears", workshop="drying", shelf_life=1440, method="Dried slices")
h.stow("pears", "cupboard", reason="Cool the slices on the six dry shelves.")
c.advance(30)
h.ship("pears", "third", 6, gate="pear-gate", recipient="buyer")
assert h.receive("third").preparation == "Dried slices"
assert h.balance("pears").total == 40
```

Six dried baskets may be unwelcome at a feast that requires fresh fruit. Cai has information about the boats that Bei lacks. A knotted cord tied to a handle could carry a request on the first lift if the families already know that code. A basket going out gives no assurance an answer can come back. Auntie Yi might take the peel as her fee or refuse if a rival has taken the racks. The proposal and the workshop's physical capacity answer different questions.

Keep the goods where they were left. A crossing debits the lot once, records losses, ages the cargo by reference minutes in transit, then uses the receiving shelf's local clock even before collection. A collector must be there. A damaged or spoiled load can still take up space. A locked store, a missing holder, a dangerous mixture and an overloaded shelf need different remedies. `balance` counts fresh and spoiled stock, use, discards and transit losses across the whole picking. `available` answers what this holder can access now.

For a seizure, identify the person with actual control and record the split with `allocate(..., seize=True)`. Preserve the original claim. Four Knocks might refuse to bed new silver stones at the next renewal, accept a late payment, or care more about a seedling for her own door. Change the next harvest only when its causes change.

## Keeping two promises · VIII.7

A merchant and a pattern keeper can both be punctual and still miss each other. In the White Moth halls, two exterior days at six to one give twelve local days. A torn wing slows the wheels. Three more exterior days at two to one add six. The visitor has lived eighteen days. Wu Shun is already at the quay. The inner meeting is two local days away.

```python
from living_wuxia.seasons import DAY, white_moth

c = white_moth()
assert c.calendar.active("sale")
assert c.longevity.exposure("visitor").elapsed == 18 * DAY
remaining = c.calendar.next("pattern").start - c.reading("moth")
assert c.reference_duration("moth", remaining) == DAY
c.gates.cross("return", "visitor", anchor="The brass case remains at the quay.",
              exit_plan="Keep the outer slit clear for another visit.",
              reason="Take plain silk to Wu Shun first.")
assert c.calendar.active("sale")
assert c.atlas.position("visitor") == "quay"
```

The inner book opens for an hour. What must actually happen before the tide? A sample might suffice. Wu Shun can choose to wait, send someone else or keep a promise to the crew. Attending the first meeting need not forfeit the second if the visitor finds a way back.

### Fifty years of summer

The wheel runs on one measure per exterior year. These examples use a fixed 365-day measure for both sides and an exterior clock at reference speed. The initial rate is already in effect. `sustain_rate` commits the charge for one uninterrupted interval, checks the outlet, splits at exhaustion and leaves the following rate in effect even if the reserve runs dry at the exact end. The fallback is relative to the parent clock.

```python
from fractions import Fraction
from living_wuxia import sustain_rate
from living_wuxia.seasons import YEAR, wheel_of_seasons

for charge, expected in ((50, 5000), (20, 2030)):
    c = wheel_of_seasons(charge)
    funded = sustain_rate(c, "fields", 50 * YEAR, body="sleeper", reserve="summer",
                          per_minute=Fraction(1, YEAR), fallback=1,
                          reason="The upper wheel draws on stored summer.")
    assert funded == charge * YEAR
    assert c.reading("fields") == expected * YEAR
    assert c.people.experience("sleeper").active == 0
```

Fifty exterior years have aged the sleeper's body. For a waking projection use `people.set_clock_body` to name where awareness experiences the interval. Keep the actual body's exposure and its physical training separate. A person can come home able to describe a hundred wrist turns and still lack the strength to make the last twenty.

For a populated world stop at each consequential intervention. Suppose the millers pull the pin after six exterior years. Six hundred local harvests have passed. A carved order may survive under the floor where the old wheel rested. Children still sing “lift the pin, flood the bin” to choose the next player. The miller who can read the carving wants a quiet winter. Resolve that decision before committing another charge. The engine advances clocks, bodies and established flows. It does not fabricate a millennium of social decisions.

## A country and its inventions · VIII.8 and VIII.14–15

In the Vale of Split Fruit a basket in six was promised before anyone knew the late stone was valuable. The grafting families begin as the Nine Baskets. Their children call the settlement the Two Banks. The water assembly eventually calls it the Country of Two Ripenings. The first disputed word in the old agreement is still “fruit”.

The example has two histories. If sailmakers buy the pigment, a second mill opens. A picker has a right to another weighing. Young Qiao Ru learns to paint in soot. Without that order, parents take the stones home. Painters work in the hall by turns and Ru grows up beneath a painted family story. Both histories leave someone free to accept the first small order from the dyer.

```python
from living_wuxia.split_fruit import GRAFT, THREAD, across_the_gate, split_fruit

c = split_fruit(exports=True)
assert [e.totals.residents.low for e in c.censuses.history("bank")] == [41, 78, 154]
assert not c.social.agreed("sixth")
assert not c.known("owner")
across_the_gate(c)
d = c.discoveries
assert d.lineage("stitch") == ("split", "hinge", "stitch")
assert d.trials("dye")[-1].success
assert d.assess("split", "yard", materials=(GRAFT,)).missing_laws == ("divided ripening",)
assert d.assess("stitch", "yard", body="rider", materials=(THREAD,)).possible
assert c.martial.recognised("riders", "stitch") == {"painter"}
assert not c.social.agreed("sixth")
```

`across_the_gate` is one optional continuation from the untouched opening. Use it on a copy when the player takes another path. It assumes Ru accepts and teaches. Two years pass on the coast and twelve in the Vale. The first copper goes to the factor. Eight remain in dispute. A public weighing gains a supporter while the creditor still has a voice.

| What travelled | Meaningful test | Result in this history |
|---|---|---|
| A jar of finished pigment | Wash one end of the bolt for seven days. | The colour holds. A dyer can use the jar without learning to grow the tree. |
| A dormant graft | Wait for frost, let fruit set and open it. | The scion bears a whole fruit. The coastal frost lacks the Vale's law. |
| A painter with a moving ferry on her sleeve | Let a rider copy the picture, then teach the loop under the gunwale. | The copied sleeve binds. After practice the shoulder opens freely for a bow draw. Ru is credited. |

To author another discovery, name the observer, the original place, the observation and the repeatable method. Give its parent when one insight grew from another. Name only materials, conditions, laws, practice, traits or cooperation that actually matter. `assess` reports unmet requirements at the current site. `trial` stores the evidence at that date. The keeper establishes material presence and spends counted supplies once through their owner. A failed attempt with all prerequisites present remains possible. Later changes preserve the old experiment.

A willing helper may withdraw. A local master might learn to reproduce the fruit law on a shard of the old sky. Someone might find a different dye from whole stones. Each solution changes who can work, teach and bargain. A cultivator who merely carried the gate still has to learn the seam.

## The right to disagree · VIII.9–11

At the Willow Court, ask the kitchen maid to show how the attendant cuts a cake. Each attendant saves one corner for a friend who no longer visits. The newest attendant believes she is five days old. One possible truth is that the kitchen hearth remembers a gesture and lends it to successive spirits. Quench the hearth and the current attendant can still remember her own five days. The evidence for a shared person is weaker than the evidence for a shared habit.

A different ruling might give one continuing mind several vessels and an interrupted channel. Use `people.attach`, `link` and `lose_body` for that history. Use `separate` for an actual fork, deciding which memories go with it. For independent successors, register different people and give each only what they inherited or were told. A person with a name can refuse an office. The involuntary tendency of a core to divert water needs no officeholder. Only the keeper knows which explanation fits. Let an offered remedy test it.

### The funeral embassy

Su Ban holds twelve little bells. Yu Nian has named the pier in a claim of inheritance. Ho Lam knows the white ribbon as a sign of submission. Old Apricot has already carried the envoy across and intends to return to the warm sea. Start from any of their accounts. A courier can remove a ribbon, ask an interpreter or present the gifts untouched. The envoy can recognise the family's grief while rejecting their authority.

```python
from living_wuxia.inner_scenes import funeral_embassy

c = funeral_embassy()
assert c.people.experience("ancestor").state == "ended"
assert c.interiors.get("sound").status == "released"
assert not c.social.agreed("pier")
assert c.atlas.position("envoy") == "beach"
c.gates.cross("inland", "envoy", anchor="The boats hold the new tongues.",
              exit_plan="Remain with the council if the gate closes.",
              reason="Bring the family's words home before the tide.")
for door in ("inland", "seaward"):
    c.gates.close(door, reason="Old Apricot swims back into the sea.")
c.interiors.record("sound", "pier", "The council offers one visiting berth.",
                   cause="Ho Lam brought condolences from the other shore.")
assert c.interiors.get("sound").profile.governments == ("ports",)
assert c.interiors.active("sound")
```

The tide wheels sustained the bells for six inner nights before Yu Di died. Only the gate needed the shell. In another world the shell might also bear the sky. Establish that dependency early. Make the first crack visible to someone who can act. A week of remaining support means little if the exit opens every third month.

Use `release` to end physical custody and name continuing support. Use `entrust` once a handover actually occurs, recording access, claim, consent, support and cause separately. A coerced transfer can leave every town opposed to the new keeper. Preserve that opposition in people, agreements and claims. A will alone moves nobody.

### Two skies sharing a sea

```python
from living_wuxia import Interior, Place
from living_wuxia.inner_scenes import funeral_embassy

c = funeral_embassy()
c.add_world("shoal", 2, parent="sea")
c.atlas.add_place("reef", Place("shoal", "Old Apricot's first reef"))
c.interiors.found("shoal", Interior("reef", "A nacre edge", "A returning current"),
                  founder="shell", reason="The memory of a safe current holds a reef.")
c.interiors.union("sound", "shoal", here="The western harbour shares a tide.",
                  there="The reef receives the harbour's ebb.",
                  reason="The crews and Old Apricot test an exchange of salt water.")
c.advance(60)
a, b = c.interiors.divide("sound", "shoal", here="Shut the western sluice.",
                          there="The reef retains one pool of brackish water.",
                          reason="The first fry would be swept into the wheel.")
assert a.when == b.when and a.local != b.local
assert c.ratio("shoal", "sound") * 2 == 3
```

Both sides retain a dated history. Declare any further changes to conditions, migration, roads, clocks and permitted exchanges individually. When an invasion begins with a shared tide, a coast guard may recognise brackish water before seeing an intruder. Someone who hates the old creator may still hide their harbour from a foreign army.

Before irreversible loss, check `people.bodies_in(world)`. Account for sleeping and disconnected bodies as well as active residents. Resolve evacuation, separation or death first. Establish the fate of unnamed populations and property, then record survivors, losses and consequences with `destroy`. The archive retains the old geography and clock as references. New gate crossings, placements and local work there are blocked. Disclose the loss through surviving witnesses or evidence.

## Two emergencies, one attention · VIII.16

A solid line on Lin Hui's sword means the new trees have split early. There is no agreed meaning for three red flakes. The opponent's point is already beneath the silk loop. A familiar guard may buy a glimpse, a judge may call a halt, or the orchard may have the matter in hand. Let the player choose how much attention to risk.

```python
from living_wuxia.inner_scenes import red_flakes

c = red_flakes()
p = c.people
before = c.known("owner")
c.interiors.record("vale", "orchard", "Yun braces the seventh branch.",
                   cause="The grinder cuts her apron into strips.")
c.gates.close("frost", reason="The keeper cuts the cold inlay at the gauge.")
assert c.known("owner") == before
c.bouts.exchange("sleeve", "pause", "Aunt Shi stops the bout to inspect the loop.")
p.attend("owner", ("image",))
p.perceive("image", "sight", "row", "The scrap in the tree",
           "A woman in a torn apron is holding a branch above her head.")
assert not p.mind("owner").can_direct("owner")
p.attend("owner", ("owner",))
c.bouts.exchange("sleeve", "resume", "The judge returns the silk loop to Liu Min.")
```

The warning ran through the frost gauge. The separate image used a scrap lodged in a tree. Cutting the gauge leaves that second means intact in this example. If one break takes both, disconnect the image as well. A guard survives a shift in attention until a force changes it. An opponent can act on an opening. Resolve the interruption and any change of grip before accepting a new deliberate parry.

## Three different reasons to visit · VIII.12

The funeral offers a diplomatic problem. The other two openings ask what deserves a cultivator's attention in the first place.

### Winter between doses

Three local years pass each day in the Yellow Ward. For the physician, thirty days have passed. For the farmers, ninety years have separated two withdrawals. The keepers plan to test their array in one local day, a little over a minute on the coast. The physician will try another supplier after forty-five minutes. The four cold squares on Bao Li's lid say very little about the dispute.

```python
from living_wuxia.inner_scenes import winter_sun
from living_wuxia.seasons import DAY

c = winter_sun()
c.advance(c.reference_duration("terraces", DAY))
assert c.calendar.active("test") and not c.calendar.active("order")
assert c.gates.preview("heat", "power") is None
c.interiors.record("terraces", "sundial", "The barley bed holds with two mirrors.",
                   cause="The keepers turn the rim through a cold gust.")
c.gates.reopen("heat", reason="Ma Zhu directs the two spare mirrors outward for the trial.")
c.gates.conduct("heat", "power", 2, effect="Two rays reach the kiln.",
                reason="Test the outward reflection.", draw=("keeper", "rays"))
c.gates.close("heat", reason="Zhu folds the two empty mirrors away.")
assert c.reserves.get("keeper", "rays").amount == 2
```

This branch needs no conversation. A local experiment can warm the kiln by accident. If the alchemist wants a lasting arrangement she needs a common means of communication and a reason the keepers will listen. An improved kiln might stretch two rays further. The physician can still choose another supplier. Account for the medicine actually made before promising an outcome in the ward.

### Ordinary light

At the first cup of festival tea, the middle arch casts a colour across the bowl. Nine years of red and one year of green are on record. Little Ge has lived those years. Qi has received no name, explanation or address.

```python
from living_wuxia.inner_scenes import ordinary_light

c = ordinary_light()
cups = c.known("owner", "lamp")
assert len(cups) == 10 and "Green" in cups[-1].statement
assert not c.known("owner", "colour")
assert c.gates.preview("colour", "voice") is None
```

Qi might try a green cup next year, spend an evening finding a way to send a colour back or invite a friend to see the tea. If an answering glow appears beneath the bridge, Ge might assume someone dropped a lantern. If nothing crosses, the tea seller can still remember the evening. A quiet pleasure is a complete reason to cultivate.
