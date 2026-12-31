# Phase XV · Exploration, inheritances, opportunities and playable activities

“Has he been up the mountain again?”

The carpenter catches the old dog by the ruff. A pear blossom falls out of its ear. When he tries to look in its mouth the dog goes stiff with indignation.

“It's a stick, Uncle.”

“It's the right length for a stick. It's the wrong length for my father's measuring rod. Which is why I should like to see the other end.”

The dog has three good legs and a long lead on them both. Under the ice at the spring a second blossom begins to open.

## How to use this chapter

Read the [fifteen sections](../rules/phase-15.txt) with sections 14, 24–30 and 34–38 of the [original prompt](../rules/core.txt). Run `python3 -m living_wuxia --explore` to begin at the spring. The examples are independent. Each deliberately starts at a different decision or follows one possible past. For an ongoing campaign, keep the chronicle already in play and use the relevant operations with its own people, distances, seasons and prior events.

| Where curiosity leads | Guide and sections | Words to use after `--explore` |
|---|---|---|
| A rumour, a nearby job, a missing object or a disputed route | This guide · XV.1–5, 12–13 | `horses`, `cups`, `steam`, `plums` |
| The coast, the far bank, the road home or a wedding | [Expeditions](expedition-guide.md) · XV.2–4, 14 | `gong`, `cakes`, `quarry`, `wedding` |
| A lost school, an elected tutor, an offered memory, a manuscript or a living workshop | [Inheritances](inheritance-guide.md) · XV.6–7, 11 | `lip`, `reed`, `memory`, `print`, `tortoise` |
| The spring, the nursery and the fruit bench | This guide · XV.5–8 | `frost`, `silk`, `pear-skin` |
| A wager, a folktale, a race, an invitation to listen, a school match or a private ambition | [Games and gatherings](gathering-guide.md) · XV.9–10, 15 | `sleeves`, `endings`, `boats`, `screen`, `yards`, `shadows` |
| Something brought home after a war | This guide · XV.11 and [XIV.14](phase-14.md) | `board` |

Everything below is for the keeper. The command line prints an opening through one person's accounts. A saved journal includes the truth behind the accounts. An opening stops for the player's next move. The functions below show how to preserve the results of play. They supply neither an exclusive list of moves nor a required order of scenes.

## Review of depth, originality and balance

**Depth.** Walk a site twice. First follow someone who has to get a day's work done. Find the gate they use, the thing they carry, what they do when it rains and why they might be glad to see a stranger. Now follow someone looking for a secret. Each place where their paths cross offers a choice. A row of fresh towels tells a searcher when to abandon a shelf. To a laundress it means a safe dry path for a loaded cart. The two people may be able to settle one another's affairs over tea.

**Originality.** Give a marvel a use old enough to have acquired customs. In a valley that keeps fruit cold, children grow up knowing when the stone ought to sweat. A moth writes with the two halves of a letter on its wings. It has to close them to be understood. The first time a child asks it to explain the writing, the explanation takes an hour because the child keeps asking it to open the wings again. On a windy day the valley may need a translator who can put a hand between a moth and a draught. A cultivator who can still the wind has found an excellent reason to visit.

**Balance.** Respect the reach of an ability at the moment somebody uses it. A master can carry an entire boat if weight, weather and control allow. A pupil can ask where a towel went. Each can resolve a real problem before the planned confrontation. A careful search, a false lead, a declined offer and a paid shift should leave recognisably different histories. When a gap remains, locate it precisely enough that someone can invent a way across.

| Play question | What the worked history establishes | A decision still worth playing |
|---|---|---|
| Can the clerk promise an empty room? | At minute eight Lin has unfolded everything. Fu can return four minutes later. | Whether to sign a statement about the time of the search. |
| Will three identical drawings get a novice home? | All three can descend from the same uphill sketch. | What the novices will trade for the west trail's ice report. |
| Can the pilot fetch everybody? | After a 12:20 landing and ten minutes ashore, the pilot can return at 12:50. High water is expected at 12:40. | Where the guides choose to wait and how a signal travels. |
| Does preserving one pear qualify a successor? | An instrument supplies control over a single fruit. Warehouse damage can take a season to appear. | Who will bear the risk of a larger trial. |
| Is a journey worthwhile with no patron? | The painter can put the brush away and stay to hear the ending. | Whether to take up a friend's autumn invitation. |

## XV.1–3 · Give the rumour a mouth

Open `horses`. Nine, Wei and Gu can all speak with confidence. Play them separately. Nine has an excellent imitation of the swallowing sound and would like to try it in the guest's best teacup. Wei is more interested in getting a wet sleeve dry. Gu can name the cavalry captain buried on this side of the wall and can recite his last insult to the capital. Gu may be perfectly right about the captain.

A useful first response to “I want to explore” is the child crouching at the horse's hoof. If the player is following the water, show what happens to the leaf. If the player is listening to Gu, let the rain run out while they hear about the captain. Spending the last of a patron's money on a digging crew needs a decision. Getting a little closer to the sound usually needs none.

```python
from living_wuxia.bronze_hooves import bronze_hooves, look

c = bronze_hooves()
interest = c.leads.interest("drinking", "guest", index=2,
                            belief="Gu may know which side the stables were on.",
                            intent="Follow the surface water first.")
assert interest.source == "Gu"
assert look(c).found == ("gulp", "swirl")
assert look(c, bare=True).found == ("gulp", "swirl", "ring")
assert c.atlas.conditions("hatch").closed
```

Clearing the moss takes a few minutes in this weather. Describe water running into the visitor's cuff, then a cold line of metal folding flat beneath their thumb. They may decide the roof is unsafe. They can also ask for the stable jack. If the visiting master has already lifted the paving from a safe distance, go directly to the changed place.

```python
from living_wuxia.bronze_hooves import bronze_hooves, raise_slab

c = bronze_hooves()
raise_slab(c, "guest", method="Raise the whole course on a cushion of river qi.")
assert len(c.surveys.history("gate")) == 2
assert not c.traces.intact("ring")
assert c.atlas.plan("gate", "tank").arrival == 3
assert c.atlas.position("guest") == "gate"
```

Give an honest answer to a sound deduction. In this history the water really does feed a cistern. That can be the entire mystery. A stable hand might now have something practical to ask about the cracked paving. If the child is the only one to stay, he can spend a private minute making the two horses quarrel over which of them drank more.

```python
from living_wuxia.bronze_hooves import bronze_hooves, look

c = bronze_hooves()
c.advance(60)
assert c.leads.state("drinking") == "expired"
assert look(c).found == ()
assert look(c, bare=True).found == ("ring",)
assert len(c.known("guest", "horses")) == 3
```

The swallow ceases when the paving dries. The ring remains. Enter a further shower as its own event. Where another valley really does have bronze spirits, give those creatures their own habits, needs and observable signs before the search begins.

## XV.3–4 · A chance to earn twelve copper

In `cups`, Li has five minutes of walking to do. An has thirty. Pei has enough money to advance wages, one stool and thirty bowls due at the teahouse. Let the two prospective workers make ordinary decisions. Li may linger over her father's breakfast. An may reach the kiln early. A passing potter who never saw the notice can also ask.

```python
from living_wuxia.warm_handles import warm_handles, call_on_pei, take_shift

c = warm_handles()
c.leads.interest("handles", "guest", index=0, intent="Wait for my friend.",
                 belief="The notice was dry when we came up the steps.")
call_on_pei(c, "local")
assert take_shift(c, "local").local == 425
call_on_pei(c, "guest")
arrival = c.leads.encounter("handles", "guest", approach="Knock on the gate.",
                            outcome="Li answers with a thumb covered in slip.")
assert (arrival.local, arrival.state) == (455, "filled")
assert c.markets.balance("local") == 12
assert c.markets.balance("potter") == 23
```

Here An leaves after Li has been paid. If the two set out together, use the same departure for both. Where a decision at minute five can alter the walk, pause there. For a pair of uninterrupted walks, the [expedition guide](expedition-guide.md) shows how to move separate groups on one clock. A completed leg has no power to make an unheard conversation travel to the other walker.

Give a later job a cause. Suppose a customer asked Pei for a cup with a notch that a thumb could find in the dark. Li has been trying to make one for her father for three winters. She needs someone with clean hands to test a wrapped handle. She has no money to pay, and the customer would rather keep the design in the family.

```python
from dataclasses import replace
from living_wuxia.warm_handles import warm_handles, call_on_pei, take_shift

c = warm_handles()
call_on_pei(c, "local")
take_shift(c, "local")
need = replace(c.leads.get("handles").offer, source="Li", cause="A customer's sketch",
               purpose="Test a notched handle", obstacle="The tester must have clean hands",
               subject="notch")
c.leads.offer("test", need, places=1, previous="handles")
assert c.leads.lineage("test") == ("handles", "test")
assert not c.known("guest", "notch")
assert c.leads.state("handles") == "filled"
```

The new offer stays with Li until someone learns about it. If she tries her own design, or if the clay sets, close it with that reason. A late visitor may enjoy looking at the work. If there really is no more work today, Pei can say so and get back to the kiln.

## XV.5 and XV.12 · What an empty shelf can prove

In `steam`, separate the question from the theory. The visitor may think the seal is caught in a loose joint. When they unfold the towels they will see the new knot regardless of that theory. Before charging eight minutes, establish that Lin is willing to do the whole alcove. A glance takes one.

```python
from living_wuxia.returning_steam import returning_steam, search_shelf

c = returning_steam()
glance = search_shelf(c, thorough=False)
assert glance.result == "unresolved"
assert c.now == 1
inspection = search_shelf(c, thorough=True)
assert inspection.result == "absent"
assert inspection.search.found == ("linen",)
assert (inspection.area, inspection.search.local) == ("alcove", 9)
assert len(c.traces.visits("visitor")) == 2
```

For an ordinary search use the smallest place that actually contains the ground the method covers. A parent on the atlas can have an enclosed room below it. Looking over the paving covers the surface. Lifting a hatch can make a second search possible beneath it. For an unregistered curiosity, let a witness describe what stands out or use `traces.search`. Use `surveys.examine` when the keeper has already placed a particular body, item, batch of goods or sign.

The keeper supplies `extent` in language the observer can understand and `basis` as private reasoning for the ruling. The keeper also selects the signs physically examined, the conditions achieved and the senses actually brought to bear. Only mark the method `decisive` when it could settle the whole stated question. Sight can miss a concealed sign even when the player has the right idea. A covered sign, a missing sense and a search of the wrong surface should never whisper the correct hiding place through a status message.

```python
from living_wuxia.returning_steam import returning_steam, search_shelf, bring_back

c = returning_steam()
first = search_shelf(c, thorough=True)
bring_back(c)
second = search_shelf(c, thorough=True)
assert [(f.search.local, f.result) for f in c.surveys.findings("visitor")] == [
    (8, "absent"), (20, "present")]
assert c.markets.ware("ivory").holder == "worker"
```

A magistrate can still pay for a correct survey of the room at minute eight. Ask what the contract required. A fee for the return of the seal depends on a different event. Fu may hand it over, ask for a receipt, or wonder why the clerk lent the visitor her family's stamp. An earlier search remains evidence in a dispute.

```python
from living_wuxia.returning_steam import returning_steam, ask

c = returning_steam()
ask(c)
assert "yard" in c.known("visitor", "linen")[0].statement
assert c.markets.ware("ivory").place == "yard"
assert not c.surveys.findings("visitor")
```

There is a needle on the pressing table besides the stamp. Wan can demonstrate that the copper wrapped around this particular piece of jade answers a brass fork in every room. If this is a new ability in an ongoing campaign, play out the demonstration and settle its actual cost. The supplied continuation assumes the demonstration has succeeded.

```python
from living_wuxia.returning_steam import returning_steam, copper_echo

c = returning_steam()
proof = copper_echo(c)
found = c.surveys.examine(
    "visitor", "Wrapped needle", kind="ware", target="needle", area="house",
    reach="hum", extent="The whole laundry", method="Sound the brass fork",
    senses=("hearing",), basis="One echo from the tested wrapping.", decisive=True, spent=2)
assert (proof.sense, found.result) == ("hearing", "present")
assert "alcove" not in c.known("visitor", "Wrapped needle")[-1].statement
```

A wider result needs the demonstrated target, area, sense, observer's body and point of use. A new trial supersedes the old calibration. The keeper must still account for changed materials, silence, unusual interference or a stripped wrapping through the established owners of those effects. A positive response somewhere in the house gives no bearing. With an ability that gives a bearing, give it. With an ability that can return the object itself, settle custody too.

## XV.13 · Make the second drawing earn its price

In `plums`, give the merchant a brush and have the novice hold the paper. The novice keeps moving a thumbnail as the line climbs. The merchant finally asks why the novice is getting in the way.

“I'm leaving room for your donkey.”

There is room in the third break for a laden animal and two people. Ta asks where the merchant would draw a broken bridge. If the visitor moves the brush out into the margin, the next batch of strips may acquire a little bridge mark in the margin. That is one way a settlement changes a long habit.

```python
from living_wuxia.black_plums import black_plums, watch_brush

c = black_plums()
plan = c.atlas.plan
assert plan("below", "above", observer="merchant") is None
watch_brush(c)
assert plan("below", "above", observer="merchant")
assert plan("above", "below", observer="merchant") is None
assert len(c.surveys.readings("merchant")) == 2
```

Treat a second direction as another observation. A practitioner walking backwards might keep the two white trunks in view for part of the descent. Decide where that helps. A guide can teach the roof tile over a meal. A village that clears snow from that roof every winter may ask visitors to bring a packet of nails.

```python
from living_wuxia.black_plums import black_plums

c = black_plums()
c.tell("novice", "ice", "Yan", "Old snow lies across the western stair to the first bell.")
c.letters.deliver("back", ("merchant",))
home = c.surveys.read("back", "merchant", "Look for a tile set on edge.")
assert home.report.route.origin == "above"
assert c.atlas.plan("above", "below", observer="merchant")
assert c.atlas.position("merchant") == "below"
```

A truthful map can be obsolete. In this history the slide occurs before Pin receives the tracing. The keeper can see the obstruction. Pin may set out in excellent spirits. Decide how far away the first sign of trouble is visible. If travellers can reach a bend short of the slide, put that bend on the atlas and allow the walk.

```python
from living_wuxia.black_plums import black_plums, trace_copy

c = black_plums()
c.advance(1440)
c.atlas.set_route_conditions("up", closed=True, reason="A slide above the third gap.")
copy = trace_copy(c)
assert copy.report.survey == c.surveys.chart("out").report.survey
assert not copy.report.conditions.closed
assert c.atlas.plan("below", "above", observer="pupil")
assert c.atlas.plan("below", "above") is None
```

When Pin returns with fresh evidence, allow a new drawing. A map can be sold or passed along by the same means as another manuscript. Keep the terms of any sale, the identity of the carrier and the recipient of the contents straight. A rider who has a sealed roll in a saddlebag can get lost.

```python
from living_wuxia import Strip
from living_wuxia.black_plums import black_plums

c = black_plums()
c.atlas.set_route_conditions("up", delay=12, reason="A queue at the rope ladder.")
c.atlas.report("pupil", "up", "Pin's morning count")
c.letters.write("ladder", "pupil", "climb", "Take the rope ladder in pairs.",
                source="A strip tucked through a sandal strap")
chart = c.surveys.draw("ladder", "up", Strip(
    "Climb with a basket", "One mark per rest", "Hollow circles mean shade",
    "The queue changes at the noon bell"), index=0)
c.letters.deliver("ladder", ("merchant",))
c.surveys.read("ladder", "merchant", "Allow another twelve minutes for the queue.")
assert c.atlas.reports("merchant", "up")[-1].conditions.delay == 12
assert chart.report.source == "Pin's morning count"
```

A generation later, the little circles might be the only continuous record of trees that disappeared in a fire. A great-grandchild looking for evidence of shade needs a different map expert from a caravan travelling tomorrow. Keep the measurement convention, survey date and the old maker's mistake. A new inherited copy can be a treasured possession even if it would lead a walker off the path.

## XV.5–8 · Spend a winter in the Orchard of Second Frost

### Two ways to follow the dog

At the spring let Peng finish his story. His father marked a growing child's height on the rod until the child reached the end of it. The second cut is lower than the first. The first was made with the child in cold-weather boots. A visitor can ask to see those boots, follow the dog or wait for the ice to change. A disciple able to track a familiar scent may settle the whole affair before supper.

```python
from living_wuxia.second_frost import second_frost, walk

c = second_frost()
for road in ("notch-back", "eaves-back", "dog"):
    walk(c, road)
assert c.reading("high") == 71
mark = c.traces.search("walker", "stick", method="Look at the stick by the wheel",
                       senses=("sight",), examined=("rod",), spent=1)
assert mark.found == ("rod",)
assert c.atlas.position("carpenter") == "spring"
```

Yan has a sighting. To bring back the rod, first decide whether the dog yields it. It likes a game of exchange. If it gives up half a stick, decide what broke the stick and whether the other half is worth finding. Peng might be quite happy to accept the two notches alone. Give the rod physical custody if it will travel. When news is the only thing carried home, the walk and a conversation can suffice.

```python
from living_wuxia.second_frost import second_frost, walk

c = second_frost()
for road in ("notch-back", "eaves-back", "dog"):
    walk(c, road)
c.traces.search("walker", "stick", method="Study the notch spacing",
                senses=("sight",), examined=("rod",))
for road in ("dog-back", "eaves", "notch"):
    walk(c, road)
assert c.atlas.position("walker") == c.atlas.position("carpenter")
c.tell("carpenter", "stick", "Yan", "At the mill wheel. Two marks, just as you said.")
assert c.reading("high") == 142
```

If the player stays for another freezing night, confirm the weather and the intervening plans. The worked gate appears on a later night before four in the morning. Its handholds fit small fingers. The descent takes twelve minutes. Beneath the cliff, people who take the east wall arrive at the houses six minutes later. From a terrace window one can see the pool. Someone crossing behind the shed disappears from that line of sight.

```python
from living_wuxia.second_frost import DAY, second_frost, freeze, descend, walk

c = second_frost()
c.advance(DAY)
freeze(c)
descend(c)
walk(c, "wall")
assert c.reading("high") == c.reading("fold") == DAY + 18
assert c.atlas.position("walker") == "terrace"
assert c.atlas.position("son") == "terrace"
```

Little Mountain keeps a model boat in the window. He has made the hull from the wood of a packing case. Ask what he would have to give up to spend a year at the boatyard. Cao taught him to count pears in sevens. He has used the same method to reckon the weeks until the shipwright takes on another hand. A willing visitor can offer to help with the count. A visitor deciding his future for him may find the model gone from the window next morning.

The descent and return have different causes. Current carries a suitable craft down to the mill, including after the frost lifts. The covered run is narrow. Judge the craft and the passenger before allowing the float. The supplied example assumes a safe place on a grower's empty packing raft.

```python
from living_wuxia.second_frost import at_shed, walk

c = at_shed()
c.advance(240)
assert c.gates.preview("descent", "body") is None
walk(c, "rack")
walk(c, "water")
c.gates.cross("outflow", "walker", anchor="A rope under the last beam",
              exit_plan="Climb out by the mill race.", reason="Ride with the empty cases.")
assert c.atlas.position("walker") == "mill"
assert c.atlas.position("cao") == "shed"
```

A master who can fold the road into the orchard may arrive whenever their art permits. Establish the other end, what the road admits and how long the caster can hold it. A permanent opening deserves at least one winter of consequences. The mill may gain power while the first families to trade directly lose their winter contracts. The old rite of eating windfalls under the racks may acquire an audience. Ask which household wants visitors at that meal.

### A letter that has to close its wings

In `silk` Yan has followed the sunken path to the drying shed, read the folded paper, heard Cao's account of clearing the lower mouths and climbed the switchback. Old Dust's first letter looks like an invitation to eat. When the strokes meet a second time, the dot that made the character for food is a tiny white grub hanging on by its tail.

```python
from living_wuxia.cold_silk import cold_silk, one_finger

c = cold_silk()
assert [s.found for s in c.traces.visits("walker", "release")] == [
    ("shelves", "note"), ("line",)]
assert not c.social.agreed("finger")
c.social.answer("finger", "walker", "accept")
one_finger(c)
assert c.reading("fold") == 1531
assert c.wilds.active("vent") == ("upper",)
assert c.discoveries.assess("bare", "shed", body="cao").possible
```

Play the visitor's answer before recording it. Either participant can withdraw. The agreement covers one shutter while the nursery moves. Forty-five minutes of work recover half an hour of afternoon warmth and leave one brood in place. Someone can stay for the first moult. Someone else may offer to build a windbreak from discarded cases so the elder can open both wings without losing the children.

A visitor can approach the moths directly. Keep the information from the skipped conversation out of the resulting account. A cultivator who can sense the pressure under the stones may learn more than the note could tell them.

```python
from living_wuxia.second_frost import at_shed, walk
from living_wuxia.cold_silk import meet_elder

c = at_shed()
walk(c, "switch")
meet_elder(c)
assert [s.found for s in c.traces.visits("walker")] == [("line",)]
assert not c.known("walker", "vents")
```

The faster release is a real physical possibility. Describe the stain and the height of the nursery if visible. Give an informed player the chance to change their mind before the weight comes off the stone.

```python
from living_wuxia.cold_silk import cold_silk, lift_both

c = cold_silk()
lift_both(c)
assert c.wilds.active("moths") == ("wet",)
assert not c.discoveries.assess("bare", "shed", body="cao").possible
assert c.harvest.available("pale") == 28
```

The pool runs warm. The brood is in danger now. A rescuer need only reach the cradles they can actually reach. The food is still in the shed. Cao can sell some early, ask a visiting array master for help, or offer the mill a share of the crop in return for hauling blocks of lake ice. Settle the time and price of the proposed remedy before imposing a season's loss.

### When the visitor goes home

This history follows an unworked pair of shutters through day 180. Use it only when the table has authorised the interval and the households have the described fruit and bench. The first loss comes at day 90. Play up to an interruption if an earlier decision comes due. The general clock leaves social and seasonal decisions to the keeper.

```python
from living_wuxia.cold_silk import cold_silk, summer
from living_wuxia.second_frost import walk

c = cold_silk()
for road in ("switch-back", "rack", "water"):
    walk(c, road)
c.gates.cross("outflow", "walker", anchor="Last beam", exit_plan="The mill steps",
              reason="Ride the cases home.")
summer(c)
assert c.harvest.available("pale") == 24
assert c.services.quote("wrap").service.capacity == 4
assert c.known("cao", "loss") and not c.known("walker", "loss")
assert c.traces.intact("peg holes")
```

On a return visit, show the ladder leaning against the door, four people sitting where six once sat, two peg holes that a child has filled with hazelnuts. A tightly held contract, a sympathetic patron and a buyer who has already found another supplier deserve distinct treatment. The missing pears need not occupy a whole session. Let someone mention how much more slowly the family wraps fruit nowadays while the visitor hangs up their coat.

### What can be learned from one pear

In `pear-skin`, Cao gives the visitor three of the six windfalls, an attuned hoop and an invitation to learn by touch. Start with the underside. Take one breath. A small moment after the thumb goes cold a bead of juice stands up in the split. Cao asks whether the juice is cold. If the visitor says yes, she offers a second pear that has been in the snow overnight.

An invitation to feel the difference covers one lesson. The decision about the warehouse cord belongs to seven households. A visitor might spend the whole winter at the bench without ever asking for it.

```python
from living_wuxia.pear_skin import pear_skin, feel

c = pear_skin()
feel(c)
assert c.legacies.understood("skin", "walker") == {"touch"}
assert not c.legacies.admitted("skin", "walker", "boundary")
assert not c.discoveries.assess("bare", "shed", body="walker").possible
assert c.harvest.available("practice") == 3
assert c.harvest.available("pale") == 28
```

Give each attempt a thread. Settle the guiding action and the result in private. The hoop has to be present, attuned and free for use. Someone already able to guide frost may set it aside and attempt the work with `hoop=False`. Each experiment uses one windfall and ten local minutes. Both fruit can look sound when they go on the shelf.

```python
from living_wuxia import Chronicle
from living_wuxia.pear_skin import pear_skin, feel, seal, cut
from living_wuxia.second_frost import DAY

c = pear_skin()
feel(c)
seal(c, "red-thread", success=False)
seal(c, "gold-thread", success=True)
assert c.harvest.available("practice") == 1
assert not c.known("walker", "Cut fruit red-thread")
c = Chronicle.loads(c.dumps())
c.advance(c.reference_duration("fold", 2 * DAY + 360 - c.reading("fold")))
assert "brown" in cut(c, "red-thread")
assert "Clear juice" in cut(c, "gold-thread")
assert c.legacies.version("gold-thread").sources == (("skin", "touch"),)
```

If a learner strikes on a different rhythm, preserve their reasoning, a function it fulfils and the conditions under which they have actually seen it work. A fruit that survives a night is a good reason to try two baskets under observation. A season of stable stores with a working array might change a teacher's opinion of the pupil. If the pupil can already establish a field around a warehouse, give them the reach they have earned. The families can ask how they plan to detect the first bad seal.

To carry a visit across scenes, continue from the same chronicle. The following history starts at the first frost. It assumes that Yan stays for another freezing night, accepts the work, walks back down the hill and agrees to Cao's lesson. At the table, stop at any of those decisions.

```python
from living_wuxia.second_frost import DAY, second_frost, freeze, descend, walk
from living_wuxia.cold_silk import read_shed, meet_elder, one_finger
from living_wuxia.pear_skin import offer_lesson, feel, seal

c = second_frost()
c.advance(DAY)
freeze(c)
descend(c)
walk(c, "sunken")
read_shed(c)
walk(c, "switch")
meet_elder(c)
c.social.answer("finger", "walker", "accept")
one_finger(c)
walk(c, "switch-back")
offer_lesson(c)
feel(c)
seal(c, "winter-blue", success=True)
assert c.wilds.active("vent") == ("upper",)
assert c.harvest.available("practice") == 2
```

A sudden release changes this very lesson. Cao still knows the method. The field she needs to demonstrate it has gone. A cultivator could offer a substitute, a boatbuilder could propose a trip to the ice lake, and a child could save the last pear for a cousin who has never tasted one.

## XV.9–11 · The library gets its road back

At the end of [the previous chapter](phase-14.md) a soldier's grandson has returned a book to the Library of the Blue Bell. The porter is judging a wrestling match. His old release sign still works. A player returning to this history may know about the sleeve and have never touched the board.

```python
from living_wuxia import Chronicle
from living_wuxia.empty_shelf import empty_shelf, open_sleeve
from living_wuxia.last_court import after_wrestling, first_move

old = empty_shelf()
open_sleeve(old)
c = Chronicle.loads(old.dumps())
after_wrestling(c)
first_move(c, move="Let the cooked bean go to the bakery.")
assert "blue door" in c.known("child", "game")[-1].statement
assert c.forces.history("return") == old.forces.history("return")
assert c.markets.ware("parcel").condition == "Sleeve open"
```

Run `--explore board` for the moment just before play. For a continuing game that already holds the open sleeve, start with `after_wrestling`. The first move above uses the bean that will leave a stain. Agree on what the children are trying before choosing a continuation. The supplied move shows the baker at the first street. A player trying to learn the name of a lost city by looking under the shelf instead can find three dents, a greasy heel mark and the corner of an old lending slip.

Give the game a rule the children can discover. In one telling, a street stays lit only while a counter is warm. Each inhabitant can pass a little heat into a visitor's hands by offering hospitality. The children can share, pocket the loaf, or go out and warm more beans. A fire cultivator can light every street in a breath. Let the whole city wake. The last inhabitants to go to bed remember a bronze bell still hanging in the market. A child born after the flight might recognise it as the library bell.

A witness who remembers an empty square has learned something different from the one who remembers the bell. Let the librarian decide whom to ask for a statement. The old court claims maps, and the district admits everyone who wants to read. A game that children can teach one another is going to make the terms of that settlement very interesting.

## XV.10 and XV.15 · A life that can grow between visits

Ask what a person finds themselves doing again when nobody has set them a task. A traveller can collect ways of packing a winter pear. In the valley, people test one cheek with a thumb. On the mill road they wrap each fruit in a sheet still damp from the press. At the capital buyers untie the paper and judge the quality of the handwriting first. Whose idea was it to write a letter on the wrapper?

```python
from living_wuxia.second_frost import at_shed, walk

c = at_shed()
c.gatherings.record("wrappers", "walker", "shed", purpose="See how a pear reaches winter.",
                    activity="Ask Cao for the torn corner of a wrapper.",
                    result="A thumbprint and half a line about a boat.")
walk(c, "rack")
c.gatherings.record("wrappers", "walker", "pool", purpose="Find out who wrote it.",
                    activity="Compare the ink on the packing cases.",
                    result="Each case carries a different line of the same letter.")
assert len(c.gatherings.history("wrappers")) == 2
assert c.markets.balance("walker") == 0
```

If Yan follows the letter, decide whether the author wants it found. Little Mountain may have been practising an application to the shipwright. What would it mean for Cao to hear the first line of that letter from a buyer three districts away? The author might pay to recover it, laugh at the discovery, or discover a taste for writing.

If Yan never asks, the wrapper can simply be a keepsake. A more striking ending than a reward may be the day a familiar hand reaches into the visitor's pack, finds an autumn pear and turns it over to check the underside.

## At the next session

Keep the date of the last actual observation, the observer, the people still away, their means of return and any promise somebody is expecting to be kept. Let a timed opening expire on its own clock. Give a changed place a new history entry when a real change occurs. Carry a physical object by the appropriate market, harvest or letter operation. Describe news only when someone can receive it. Enter a payment, a practice, a formal recognition or a new technique with its established owner when the story warrants one.

The next time the party reaches the spring, open with what they would recognise. An empty place on the sill. A different knot on the rope. The old dog, asleep, with its chin on a straight piece of wood.
