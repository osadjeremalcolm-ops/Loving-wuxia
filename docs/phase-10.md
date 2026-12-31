# Phase X · Heaven, tribulations, karma, souls and reincarnation

A priest names a stranger's nightmare. That night she sleeps soundly for the first time in a month. A girl who works at the shrine would like someone to tell her why the floor under her cot has started knocking.

Read [all fifteen sections of the chapter](../rules/phase-10.txt) with [the original rules, especially section 40](../rules/core.txt). Try `python3 -m living_wuxia --heaven shrine` to start with the sleeper. The ten openings in the [command list](../README.md) stand on their own. Each stops while there is still a decision to make. **Keeper information follows.** Run each Python block independently. The named continuations illustrate specific rulings. Leave them aside when the player, another person or the world has changed their premises.

## Review of depth, originality and balance

| Question to bring to the table | What to watch for | A useful test |
|---|---|---|
| What did Heaven actually do? | A sign can hide two causes. A title can outlast its power. | Remove the shrine keeper's lease. See who still wakes exhausted. |
| What is original about this particular god? | A local need, a private pleasure and a limit to what the god can recognise. | Offer a god of paths a holiday. Find out who can do her work tomorrow. |
| Does a good deed settle every claim? | The rescuer, a child, a neighbour and the child's grandmother all have different accounts. | Trace the fire. Then ask who is going to keep the rain out tonight. |
| Can an expensive precaution work completely? | Preparation must change the danger it actually reaches. | Divert every discharge. Test whether the bell can still receive its first sound. |
| How much does a second prediction add? | A repeated image might travel down two branches from one mistaken record. | Remove the sailing agreement and compare two different laws of foresight. |
| Can an ordinary person matter to a crossing? | A kiln foreman knows a fact absent from the cultivator's training. | Measure how much stored heat his four-minute climb saves. |
| Who comes home? | A body, a passenger and a memory can reach home on different days. | Give the family the seedling first. Ask it about the last ferry. |
| What remains the player's decision? | A test of the heart can quietly prescribe an acceptable personality. | Let the scribe protect the ledger and leave the name blank. Keep the question open. |

Use only the detail the situation needs. An ordinary funeral can turn on who is bringing the chairs. An ordinary storm can close a road. A breakthrough with no established external danger can proceed under [Phase VII](phase-07.md) alone. The keeper should be able to answer what changed in this particular case before opening an ordeal or recording a soul.

## X.1, X.2 and X.15 · Who hears the first stone?

Old Ji has repaired shoes for nine generations. She knows the double tap of a cracked heel. Every step repaired under her seal warns her when stone begins to move. Her grandson thinks these are the same talent. Min Shu, who hopes to take the watch, has learnt the colours of the flowers above each ledge. Tomorrow morning he could know exactly where a slab will fall and still be unable to name the person walking under it.

Keep three questions distinct. What gives Ji standing on these paths? What keeps her present when the seal changes hands? What would she do with an evening to herself? Here the masons confer the office, the family sustains the ancestor and somebody on the eastern terrace has invited her to dance. If she wishes to keep working, play out that decision. A deputy may have counted on a wage, bought boots and given up another post. Those facts give the decision weight without deciding it for her.

```python
from living_wuxia.western_terrace import western_terrace, retire, warning

c = western_terrace()
assert c.heaven.powers("cobbler", "steps") == {"first warning"}
assert not c.heaven.powers("cobbler", "east")
c.social.answer("watch", "cobbler", "accept")
c.advance(720)
retire(c)
warning(c)
assert c.heaven.holder("paths") == "deputy"
assert c.gifts.owner("seal") == "deputy"
assert "name a walker" in c.gifts.expressions("cobbler")
assert not c.known("cobbler", "fall")
assert c.heaven.get("fall").holder == "deputy"
```

The office covers the named places and their parts on the atlas. A neighbouring repair on the same mountain can fall outside the compact. A sealed office depends on the actual gift and its holder. Separation from the seal, a sleeping holder or a form unable to bear it can interrupt the work. Keep the appointment history. A week later witnesses can still establish who was on watch when the warning sounded. For a vacant or unsealed post, record the exact terms and support local custom allows.

A petition can wait. The terms of an address determine who can receive it after the change. A personal offering can reach the old cobbler long after the masons stop paying her. A runner from the watch box might bring Min Shu only a broken piece of a warning. Record exactly what arrived.

```python
from living_wuxia.western_terrace import western_terrace, retire

c = western_terrace()
c.social.answer("watch", "cobbler", "accept")
c.advance(720)
retire(c)
h = c.heaven
assert h.hearing("stones") is None
h.receive("stones", "deputy", sense="hearing", via="An out-of-breath runner",
          heard="Milk cart. The upper stair.")
h.receive("shoes", "cobbler", sense="scent", via="The peel around the soles",
          heard="Orange peel and the warm straw of a very small pair.")
assert h.hearing("shoes").recipient == "cobbler"
assert c.known("deputy", "stones")[0].statement == "Milk cart. The upper stair."
```

The keeper establishes how an offering got there, how long that took and who handled it. The check covers the addressee, official reach where applicable, the receiving body and its available sense. For a petition lost outside the district, a pilgrim might find the stone in a ditch and carry the news to a new office. Keep the first address. Give the pilgrim her own account and the new petition its own key.

### A divinity that grew in a workshop

The Five Sisters of the Floodgate began as five pins. Three spirits now answer. The youngest knows where a mitten fell because it can feel every warm thing caught in the grating. At the beginning of spring the opening sister is missing. Give the youngest a boatman's daughter who wants her mitten back, a lock keeper who wants the flood released before dusk and a steward who keeps setting out five portions of rice.

If the youngest agrees to take the missing sister's duty, first settle what the sister's absence means. A new appointment might be lawful for a single tide. The spirit's sensitivity to warmth would let it stop the gates for a swimmer. Does it know the difference between a boiling dye pot drifting loose and a swimmer? The boat families can teach it. The steward can object. A fourth presence could be growing in the grating where the fifth bowl is emptied each night. Look for evidence before deciding it has awakened.

```python
from living_wuxia import Body, Chronicle, Office, Person, Place

c = Chronicle()
c.add_world("locks")
c.atlas.add_place("grate", Place("locks", "The first grating"))
c.people.add_person("youngest", Person("Little Catch", spiritual_source="Warm lost things"),
                    Body("Pin spirit", senses=("heat",)), place="grate")
c.heaven.install("rise", Office(
    "Lift the inner gate", ("grate",), ("lift a pin",),
    "Open on the signal of the boats.", "An agreement among the banks.",
    "One pin on the rising tide.",
), holder=None, reason="The opening sister has gone upstream.")
c.heaven.transfer("rise", "youngest", reason="The two banks lend one tide of authority.",
                  support="The opening sister still receives her rice on the upper bank.")
c.heaven.sign("steam", "grate", "Something warm turns in the foam.",
              causes=("A broken painter lets a dye boat drift.",
                      "The pin rises on the boats' signal."),
              effects=("The loose pot tips into the current.",),
              office="rise", power="lift a pin")
assert len(c.heaven.get("steam").causes) == 2
assert not c.known("youngest", "steam")
```

Here a court could recognise the appointment years after the first local miracle. Elsewhere a new god might grow from a burial custom without ever entering a register. Keep the history of a change in status alongside the person's occupations, means of survival and obligations. When the tide turns, record the actual end or renewal of the appointment. A written limit needs someone or something in the fiction to enforce it. A star changing course may record the birth of a new law while the families underneath still have to move their boats.

## X.13 · What the salt rakers paid for

Zou's lease entitles him to collect a copper. Behind a partition Yu paints what she hears. Zou reads the slip. Bitter Well has been taking the painted dreams into its roots. Long before the petitioner's first good night, the tree liked the novelty of seeing a sailor's sea. Now it dreads a crowd outside the shrine. Its only way of reaching the painter is under her bed.

A visitor could try the partition with a nonsense phrase, inspect the bark, ask a raker when the first cures occurred or speak to the tree. Give each witness the evidence that route can supply. A priest who lies about his source could be perfectly sincere when he says the headaches come back after a woodcutter visits.

```python
from living_wuxia.salt_shrine import salt_shrine, close_shrine, follow_root, release_dream

c = salt_shrine()
assert c.heaven.get("voice").holder == "priest"
assert c.heaven.hearing("bark").recipient == "tree"
close_shrine(c)
assert c.heaven.holder("shrine") is None
assert c.arts.active("night")
follow_root(c, "painter")
assert "ink-black finger" in c.known("painter", "ox")[-1].statement
assert "ink-black finger" not in str(c.known("petitioner"))
release_dream(c)
assert not c.arts.active("night")
assert c.reserves.get("tree", "rest").amount == 1
```

The market may refund the copper. The tree has still spent a night of rest. Ask what it would consent to next market day, whether Yu wants to stay and how the salt rakers will hear the news. The outcome of the next night is open. Use the [social record](phase-04.md) for confidences and relayed observations. Use [arts and workings](phase-09.md) for the price and duration of the relief. An accusation made in public is a new event even when the keeper already knows it is true.


## X.3 · The surname, the burnt roof and the three sacks

A raider's sandal falls into the thatch while Yan Su carries Ming out of the grafting shed. Three days later a famine court recognises the rescue. Seventeen days after that, Ming changes the name on his seal. The boy's grandmother has spent every winter since her son's death oiling his old stamp. She is wondering who will want it now.

Begin with Tao asking for rafters, Ma offering a room and Ming asking whether the lamp knows him. Let Su choose where to give her attention. If the first rain starts during a conversation, a look at the gutter may settle where the spark came from. That same rain is coming through Tao's roof.

```python
from living_wuxia.orchard_fire import orchard_fire, first_rain

c = orchard_fire()
k = c.karma
first_rain(c)
assert not k.active("cinders")
assert "sandal" in c.known("sword", "roof")[-1].statement
assert k.relation("roof").settled is None
k.draw("grain", "sword", 1, reason="Food for the household staying in the shed.")
k.transfer("grain", "sword", "neighbour", reason="Su hands Tao the rest of the court slip.")
assert k.merit("grain").remaining == 2
assert k.merit("grain").holder == "neighbour"
assert "roof" in k.unresolved("sword")
k.settle("roof", reason="After the repairs Tao and Su agree that neither owes the other.")
assert k.relation("surname").settled is None
```

Record each consequential act once. Keep intention with the deed and a separate relation for each affected party. An actor can be mistaken about responsibility. A grateful recipient can impose an unwanted burden by publicly promising their own children in service. A person with a claim can forgive a debt privately while their relatives continue to press it. Use a new account to preserve the disagreement.

Merit has an issuer and a particular benefit. A draw uses whole units. A permitted transfer passes the entire remainder. A clerk could challenge a forged slip, the granary could burn or the road could close. Establish actual delivery when it matters. The court's acknowledgement alone will never feed a snowbound household. Link a thread to a relation only where the local law makes that connection operative. Follow it to a continuing benefit, an instrument or a place if those are the terms. Give descendants their own actions and interests.

## X.4 and X.5 · Two readings, one winter roll

A reed reader tells a guide that everyone on the ferry will be lost. A shell listener thinks everyone disembarks. Both saw the same empty boat under the first snow. Both spent breath. Ask about the source. The keeper knows both practices consult the winter roll. Someone who saw the ferryman leave at dawn has a different kind of evidence, even if they know nothing about the first snow.

```python
from living_wuxia.red_ferry import red_ferry, cancel_sailing

for fixed in (False, True):
    c = red_ferry(fixed=fixed)
    r = c.readings
    assert r.sources(("reed", "shell")) == ("winter roll",)
    assert r.get("reed").reading.interpretation != r.get("shell").reading.interpretation
    assert c.reserves.get("reed", "breath").amount == 1
    cancel_sailing(c)
    assert r.current("reed") == fixed
    assert len(r.get("shell").interventions) == 1
    c.advance(240)
    assert not r.current("reed")
```

The ordinary version is conditional on the morning sailing. In the fixed version only the literal image survives a changed premise. The red ferry might lie empty while a second boat carries everyone safely. No one has to drown to justify a reader's reputation. A local horizon ends at its named instant. If an observer travels into a faster world, the original place still supplies the horizon.

A better question can justify another price. The owner wants to know whether a replacement rudder is already on the quay. A reader of knots can consult the last porter who tied the load. The result may be partial, and the porter may feel the tug. Decide who notices and which part the reader will share. Give each ultimate witness a consistent key so two names for the same record cannot manufacture corroboration.

```python
from living_wuxia import Reading
from living_wuxia.red_ferry import red_ferry

c = red_ferry()
c.readings.cast("rope", "reed", Reading(
    "Where was the replacement rudder when it was tied?", "Follow the porter's knot.",
    "A square of blue cloth beside a quay stone.", "It may be on this bank.",
    ("last porter",), ("same packing rope",), "Only the instant the knot was tied.",
    "The porter feels a tug.", "One last breath.",
), horizon=30, costs={"breath": 1})
assert c.readings.sources(("reed", "shell", "rope")) == ("winter roll", "last porter")
assert c.reserves.get("reed", "breath").amount == 0
assert not c.known("guide", "rope")
```

Luck needs a route too. A road spirit might nudge abandoned things into a hungry traveller's path. A lunch left under a carriage seat is plausible. A lost immortal's sword needs a history that brought it to this road. An innkeeper who learns how the blessing works might start leaving wrapped cakes in empty carts. Decide if a deliberate gift counts as an abandoned thing. The answer could matter to the spirit as much as to the hungry.

### What exactly did the guide swear?

The guide believes protection means using every reasonable means. The parent expects safe arrival. Both can knowingly assent to the very same words. Ask them about a detour before the boat leaves. A fresh offer can clarify the meaning, a worried parent can decline and a witness can remember their disagreement.

```python
from living_wuxia.red_ferry import red_ferry, swear

c = red_ferry()
assert not c.social.agreed("passage")
for person in ("guide", "parent"):
    c.social.answer("passage", person, "accept")
bond = swear(c)
assert bond.proposal == "passage"
assert c.karma.active("protection")
assert "unavoidable" in bond.rule.exceptions
c.karma.release("protection", reason="At the far bank the parent releases Du. Ping unties it.")
assert not c.karma.active("protection")
```

The original obligation and the parties' interpretations remain in [the martial record](phase-05.md). The supernatural bond records what the witness or mechanism can actually do. A witness can weigh unavoidable peril. A seal might fire at the first literal breach while the ferrymen later clear the guide. Where the oath turns on a disputed principle, resolve the conflict under the actual competing laws before recording an invocation. Remember to record a release when its conditions are met.

### A blessing and a curse can operate on the same road

Ming has taken a second surname. Suppose the gate keeper recognises him, the winter oil still burns and the last pear tree lies inside the blessed stretch. A raider's old curse on a stolen brass bell can still betray his location in fog. Put the decision to carry that bell in the hands of somebody who knows what it does.

```python
from living_wuxia import Binding
from living_wuxia.orchard_fire import orchard_fire

c = orchard_fire()
k = c.karma
k.bind("bell", Binding(
    "curse", "The banished watch", "stolen bell", "fog",
    "The bell repeats the carrier's last word.", "An iron tongue under the rim.",
    "Return the tongue to its socket in the tower.", "While the tongue remains loose.",
    "Within earshot of the bell.", exceptions="Silence leaves it nothing to repeat.",
))
k.invoke("lamp", "boy", anchor="gate lamp", trigger="fog",
         result="Ming sees the last tree through the mist.")
k.invoke("bell", "boy", anchor="stolen bell", trigger="fog",
         result="The word Grandmother rings out behind the hedge.")
k.release("bell", reason="At dawn the tower keeper fits the tongue back into its socket.")
assert k.active("lamp") and not k.active("bell")
assert len(k.binding("bell").invocations) == 1
```

The engine checks the live bond, named anchor and trigger. The keeper decides whether an exception applies, whether there is still winter oil, who heard the word and what the sound gave away. A released curse leaves the old evidence in place. Record an actual listener through perception when there is one.

## X.6 to X.8 and X.12 · Running a tribulation

Start with the cause. If a practitioner has been balancing two winters in their channels, ask what happens at the first thaw. If a rival has buried a lightning rod under the courtyard, ask who sold the copper. A natural danger, an expected transformation and a concealed attack can coincide. Give a trained observer enough to make a meaningful choice before they commit their longest preparation.

1. Locate each danger and the people or things within reach. Name what must still happen for the desired change. A storm can threaten a stair while the student needs a sound.
2. Give the player the signs their position, senses and training support. Ask what they try. Establish what others do with their own time, motives and resources.
3. Advance only the elapsed time. Read the clocks that matter. A threshold tells the keeper what needs attention. It never selects a wound, a death or a new rank.
4. Record a turn for an actual change. Clear a hazard when resolved, replace it if it moves or changes form, and record any new exposure. A requirement that was once met can be lost. Charge a reserve once through the service doing the work.
5. A completed ordeal needs its requirements met and all dangers accounted for. An ended ordeal can leave the intended change unfinished. Record the advance itself through progression when earned. Keep collateral effects and witnesses even if everyone survives.

### A danger can follow a body

Paper Aunt carries a second voice away from the flooded deck. The source will call her name after three hours on its own clock. At the dock a separate danger remains. Give the people on both ends a chance to act. This sketch uses the judge's ferry road for its geography.

```python
from living_wuxia import Hazard, Ordeal
from living_wuxia.travelling_judge import travelling_judge

c = travelling_judge()
o = c.ordeals
o.begin("call", Ordeal(
    "ford", "A loose address answers in another hand.", "Two voices answer to Paper Aunt.",
    "The letter and the hands drying it.", "The ink will take a name at the third hour.",
    "Keep the two addresses distinct.", needs=("one clear reply",),
), hazards=(Hazard("voice", "ford", "The second hand begins to write.",
                   ("Paper Aunt",), due=180, follows="servant"),
            Hazard("wash", "ford", "Loose ink reaches the deck.", ("ferrymen",))))
a = c.atlas
a.travel("servant", a.plan("ford", "home", actor="servant").legs[0])
assert o.location("call", "voice") == "home"
assert o.location("call", "wash") == "ford"
assert [h.name for h in o.due("call")] == ["voice"]
o.turn("call", "reply", change="Yu recognises her own childhood address.",
       basis="She still reverses the final stroke.", clear=("voice",), fulfil=("one clear reply",))
o.turn("call", "sand", change="The ferrymen scrub the boards.",
       basis="The old address lifts with the sand.", clear=("wash",), outcome="completed")
assert len(o.history("call")) == 3
```

Here the three-hour journey ends at the threshold. A danger following a body has a current location and a deadline tied to the clock of the named place. Use a fresh hazard if the clock itself changes. When a crossing lasts longer than the next important event, stop for the event before resolving the whole journey.


### The School of the Sleeping Drum

The school needs the first sound in a bell of unfired clay. Lightning threatens the children on the stair. Dan knows how to carry a vibration from bronze into porcelain. The weaver has explained how the fastenings change the air inside the pipe. Give Dan the same warning whether the family is rich, poor, proud of its canopy or embarrassed about asking for help.

```python
from living_wuxia import Chronicle
from living_wuxia.sleeping_drum import sleeping_drum, raise_canopy, first_thunder

c = sleeping_drum()
raise_canopy(c, seals_air=True)
c.advance(8)
assert [h.name for h in c.ordeals.due("bell")] == ["silence"]
other = Chronicle.loads(c.dumps())
quiet = first_thunder(c)
sounding = first_thunder(other, along_bronze=True)
assert quiet.effects[0] == sounding.effects[0]
assert quiet.outcome == "ended" and quiet.missing == ("first sound",)
assert sounding.outcome == "completed"
assert other.reserves.get("student", "breath").amount == 0
```

| Preparation from the opening | Stair | Clay | Breath left |
|---|---|---|---|
| Ground the canopy, let the air move | Safe | Holds the first sound | 1 |
| Ground it and seal the mouth | Safe | Silent | 1 |
| Seal it, then conduct along the bronze | Safe | Holds the first sound | 0 |

The first action takes two local minutes. The first wave comes at ten. A teacher can object to the canopy in all three versions. The method works on its own terms. If a pupil tries to cast a second bell from an echo, examine the origin of that echo. Compare the second gong, a physical vibration that outlasts the first and an impression in a listener's ear. The keeper's choice is recorded under `c.fact("echo")` in this opening. Tell a student only what a test or a reliable teacher could establish.

Let a good invention outlive the scene. The ridge inn may lose a season of anxious parents. A weaver might make enough on ordinary covers to lend the first safe canopy to a school across the pass. An elder who sells a book on the old ordeal has an incentive to call the new students cowards. Another might buy every canopy the weaver can make. Carry the changes into trade, teaching and who can afford the next intake.

### The twelve kilns

Zhu trained on a bare hill. The common flue went in last winter. Its new crack joins the heat above to the salt below. Her first warning is the rhythm of the smoke flags, and Lin can see which stretch of the flue he can isolate. Six loads of tiles set at minute six. Six loads of spirit stoves set at minute twelve. Four clinics have sent carts. The two regions of Zhu's Inner World run through three minutes for every minute on the hill.

```python
from living_wuxia import Chronicle
from living_wuxia.kiln_heights import kiln_heights, close_shutters, finish_firing

c = kiln_heights()
close_shutters(c)
assert c.now == 4
other = Chronicle.loads(c.dumps())
rescued = finish_firing(c, return_heat=True)
crossed = finish_firing(other, return_heat=False)
assert "finish normally" in rescued.effects[0]
assert "leave for the clinics" in rescued.effects[1]
assert c.progression.result("core").outcome == "interrupted"
assert c.progression.get("potter").rank == 7
assert c.reserves.get("potter", "heat").amount == 6
assert "carts leave empty" in crossed.effects[1]
assert other.progression.get("potter").rank == 8
assert other.interiors.get("chambers").local == 36
```

| If nobody else can help | Tiles saved | Stoves saved | Heat spent | Realm after the firing |
|---|---|---|---|---|
| Return heat immediately | Six loads | Six loads | 12 | 7 |
| Isolate the new branch in time, then return heat | Six loads | Six loads | 6 | 7 |
| Wait until the tiles set cold, then return heat before minute twelve | None | Six loads | 6 | 7 |
| Isolate the new branch, then let the core form | Six loads | None | 0 | 8 |
| Let the core form with both branches drawing | None | None | 0 | 8 |

These are consequences of this flue and this particular coil. Let another plan succeed on its merits. A rival might lend warmth for the sake of a sister at one of the clinics. An assistant might have six measures earmarked for an egg on the verge of hatching. Establish the time, compatibility, willingness and path for the transfer. The person who supplies the warmth should pay for it. If the regulator remains stable, test it after the rival's help ends. The evidence for World Core Formation is the continuing relation of the regions when the outside source goes away.

The helper records the two firings, the association's response and the surviving possibility of an intake. Record further decisions separately. A ban on the crown can remain in force after the advance. A potter who interrupted her crossing might return later with a map of the district flue and a method that saves far more fuel. Give Lin a chance to say what he saw and his daughter a chance to disagree.

### A sixth bowl at supper

Ji has just watched a dead teacher set a place for a pupil four people have called a traitor. The old lesson was to attach memories to smells. The oil is about to spit across the watch ledger. Ask what Ji does. Protecting a book, speaking to the figure, making room for a hungry pupil, sending for the person on the far bank and refusing to sign are all intelligible choices.

```python
from living_wuxia.sixth_place import sixth_place, compare_places, bank_fire

a = sixth_place()
b = sixth_place(visitor=True)
assert a.known("scribe") == b.known("scribe")
for c, marks in ((a, "five rings"), (b, "six rings")):
    compare_places(c)
    assert marks in c.known("scribe", "count")[-1].statement
    bank_fire(c, words="Leave the name open until morning.")
    assert c.now == 2
    assert c.ordeals.get("supper").outcome == "ended"
assert a.souls.get("master").state == "gone"
assert b.souls.get("master").person == "guest"
```

The cook's count is valuable because she used her fingers on the flour and had her own reason to count bowls. A real visitor could still be wrong about Yan. The disappearance of a likeness tells Ji little about what Yan saw across the river. If Ji banks the coals silently there is no secret personality test and no compulsory epiphany. Leave the question of the broken rope in the world.

### Other trials worth preparing

| Kind | Early evidence | An intervention worth taking seriously | What to carry forward |
|---|---|---|---|
| Elemental | A beast drops a wing feather on every downstroke while new pinions open. | A pilot holds a sail across the gorge to give it lift for the last turn. | The direction of the wind, the pilot's torn cloth and which wings can bear a passenger. |
| Soul | Two memories answer to the same courtesy name. Only one knows a song in the fisherman's dialect. | A sister hums the unfinished line. An intruder might have learnt it too. | Who recognised the singer, which craft survived and what each remembers of the gap. |
| Karmic | A sealed shrine opens on the day a guide can finally enter a ruined world. | The beneficiaries call for a hearing because they disagree on what rescue meant. | The precise words, anyone still waiting across the gate and whether the seal remains active. |
| Dao | A healer restores a seaborn patient's old lungs. The patient begins to drown. | Stop the working, restore an underwater breath and ask the divers how their bodies change with depth. | The people actually affected, any revised limits to the art and the remedy that worked. |
| Hostile interference | The well reflects storm clouds on clear days only when a certain cart passes. | Follow the cart, examine the buried conductor or divert it to empty stone. | Who paid the driver, who understood the cargo and where the next charge can travel. |

## X.9, X.10 and X.14 · What reached Wren Ford?

At Wren Ford, play Paper Aunt first. The rope breaks, a hook swings and a deckhand reaches for the only dry fold in her fan. The spirit is free to help the deckhand, protect her letters, catch the rail, call to the judge or try something else. Establish how the hook travels and whether it reaches skin. The fish's trigger is narrow enough that an excellent defence can work and a drowning can still be possible.

```python
from living_wuxia.travelling_judge import travelling_judge, take_cut

c = travelling_judge()
take_cut(c)
s = c.souls
assert s.get("lan").state == "embodied"
assert s.spent("clay").safeguard == "fish"
assert s.spent("paper") is None
assert "no departing soul" in s.obstacles("fan", trigger="departure")
assert c.people.experience("judge").state == "active"
```

That is the chapter's first balance test. A dry plank, a good swimmer or a deckhand who recognises the judge can end the emergency here. Allow that rescue to stand. Paper Aunt still has her promise and the family still has a seed. Ask who will tell the household the clay fish broke and whether anyone knows how to fire a replacement.

### When the fan closes

In a second history the hook misses. Lan drowns under the ferry. For three reference minutes the last stroke hangs on the water. The servant must be present, able to direct the body holding the fan in this example and able to reach the stroke. At exactly three minutes the opportunity has passed. A successful catch replaces that short opportunity with a passenger carried in the fan. Even a used fan has a location.

```python
from living_wuxia import Chronicle
from living_wuxia.travelling_judge import travelling_judge, drown, catch

c = travelling_judge()
drown(c)
c.advance(2)
catch(c)
assert c.souls.spent("clay") is None
assert c.souls.get("lan").state == "held"
assert "subject out of reach" in c.souls.obstacles("wake", trigger="the old pulse")
a = c.atlas
a.travel("servant", a.plan("ford", "home", actor="servant").legs[0])
assert c.souls.get("lan").place == "home"
assert c.souls.history("lan")[-1].place == "ford"
assert c.souls.obstacles("wake", trigger="the old pulse") == ("the original body is elsewhere",)
c.atlas.locate("judge", "home", reason="The second ferry brings Lan's recovered body home.")
c.souls.intervene("wake", trigger="the old pulse",
                  result="After the healer repairs the lungs, the pearl takes the first breath.")
assert c.people.experience("judge").state == "active"
assert c.souls.spent("pearl").safeguard == "wake"
assert Chronicle.loads(c.dumps()).dumps() == c.dumps()
```

A keeper must establish that the body really survived, the healer could repair it, the second ferry could make the journey and the family had time to attempt the rite. Record the time where it matters. A support's position alone cannot establish any of that. The example assumes the second party travelled in parallel. An enemy at the landing could intercept the fan. Change custody at the actual site with `hand_over`, or leave it there with `accessible=False` until a key or a suitable technique becomes available.

### What the seed knows

Suppose Paper Aunt spends a year trying to find her way home. Bei has kept one pip alive. Yu never had an answer to her letters. The pip was entrusted with one memory before the judge heard a ferrywoman's appeal. In this history it grows around that memory and opens its own eyes. The family's description of what was planted is fallible.

```python
from living_wuxia import Body, Person
from living_wuxia.seasons import YEAR
from living_wuxia.travelling_judge import travelling_judge, drown, catch, germinate

c = travelling_judge()
drown(c)
catch(c)
c.advance(YEAR)
germinate(c)
s = c.souls
assert [a.subject for a in c.known("sapling")] == ["Yu"]
assert not c.known("sapling", "appeal")
assert s.get("lan").anchor == "paper"
a = c.atlas
a.travel("servant", a.plan("ford", "home", actor="servant").legs[0])
s.intervene("reed", trigger="the reed opens", result="The last stroke enters the reed.",
            successor="rush", person=Person("Rush"), body=Body("Reed child"))
assert s.get("lan").person == "rush"
assert c.people.experience("judge").state == "ended"
assert s.spent("pearl").safeguard == "reed"
assert not s.recollections("rush")
assert c.people.person("sapling").name == "Little Wheel"
```

Little Wheel might be the first to ask why nobody ever takes the family near moving water. Yu can tell it her name, take it to the mill, keep her father's letters private or refuse the old title on its behalf. If the family starts treating the sapling as a judge, decide how the court reacts and who benefits from the appointment. Rush has the continuing stroke in this version. Neither the sapling's single memory nor the family's affection confers jurisdiction.

### Keeper procedure for an unfamiliar road of return

| When | What to establish | What the record protects |
|---|---|---|
| While alive | Trace only an established continuity. Register a real support at a fixed site or with a primary carrier. Specify each method and trigger. | Two rites can name the same pearl. Only one can spend it. An indexed memory must already exist. |
| At the threat | Resolve prevention before a death. Ask who can act and what their defence reaches. | A protection can spend its support while the person stays alive. |
| At actual death | Name the cause, remains, any continuing subject and the length of the opportunity. Resolve other occupied vessels first. | The former life ends. A blank continuation closes this road. A new body cannot be attached to manufacture a surviving copy. |
| In transit | Follow the carrier, access, operator, local conditions, opposing claims and actual elapsed time. | A held soul follows its vessel. An unclaimed departure stays where it occurred. The original body has its own atlas position. |
| On arrival | Check obstacles, settle opposition and record the effective intervention once. | A restoration needs the original body. Rebirth and a continuing ghost need a fresh identity. A memory echo can grow independently. |
| Afterwards | Ask what the new person perceives, who knows about them and which promises or powers still have support. | Carried memories keep their origin. A newborn has no inherited journal of discoveries, travel reports, stamina, gifts or advancement. |

One `Support` represents one indivisible use. Model a store with several genuinely separate charges through its existing reserves or name the separate objects. A `Safeguard` can also require site conditions through the [Inner World assessment](phase-08.md). A named operator follows a particular person acting through a particular body. An empty obstacle list is permission to consider the action. The keeper still resolves opposition, readiness, intent and whether the trigger actually occurred. A delayed seed has both a time condition and a narrative condition. A year on the clock alone cannot tell you whether someone answered a letter.

Use whole or fractional **reference minutes** for `window` and `delay`. For a known interval on a different clock, `c.reference_duration(world, local_minutes)` converts at the current rate. If a ritual follows a changing local rate, keep the relevant deadline on that local clock and have the keeper resolve it when reached. `get` reflects expiry without inventing an eyewitness or adding a new journal event. `history` retains where the passage started. A deliberate final release is an event with its own reason.

A tracked death goes through `souls.die`. Ordinary mortality in older campaigns continues through the established people records. A sleeping immortal with a surviving means of reconstruction can still follow the [dying star](phase-09.md) rules. Decide whether a blow actually ended the living person before using the death procedure. The same bell should never finance both bodily reconstruction and a second independent return. A body restored to its former owner keeps that person's records. Settle any lasting injury, missing faculty or depleted reserve in its own record. A new life begins with the specific body, training and means the keeper establishes for it.


## X.11 · A lantern at the wrong house

Yan Su makes paper kites. Her husband carved doors. The boy in the shuttered shop wants to make a cricket with long paper legs. None of the three knows at the opening how much those skills might one day matter to the others. The widow wants a private answer. Mistress Tu offers supper and refuses an examination of her grandson.

Choose the cause before the first lantern moves. In one history a carpenter salvaged a sliver of an old door. In another the chestnut brazier retained an impression. In a third a single breath crossed the winter inside a burr. All three support the same first description. A child who has a memory of chestnuts could still be wrong about the source of a smell today.

```python
from living_wuxia.afterlives import wrong_house, examine_lamp

histories = [wrong_house(cause=x) for x in ("wood", "hearth", "rebirth")]
assert len({c.known("widow") for c in histories}) == 1
for c in histories:
    c.social.answer("supper", "widow", "accept")
    examine_lamp(c)
    assert c.people.person("boy").households == ("The Tu family",)
    assert not c.known("boy", "carving")
assert len({c.known("widow", "test") for c in histories}) == 3
assert histories[2].souls.get("ting").person == "boy"
assert histories[2].souls.recollections("boy")[0].subject == "chestnuts"
```

In this continuation the adults agree to move the shutter and pan after supper. The agreement to share a meal gives no further permission. Offer a carpenter's recollection, a test with the pan or a change in the direction of the flame as appropriate. Even a flame that follows the loft has yet to identify what is in the loft. Someone may reasonably ask about draughts. A good answer about the door can end the investigation. A request for kite paper can begin a new friendship on entirely different terms.

## X.9 and X.10 · A guest who wants a wage

Jin Cai sang at the bow. A winter accident left a last note in the sounding board. Six months later a voice under the wedding raft asks for a stool. Low Note has the old two-knock call and no memory of the bride's mother. A waxed seam interrupts vibration near the stern. The singer can form a new memory, negotiate a fee and decide what to do with an invitation.

```python
from living_wuxia.afterlives import song_guest, tap

c = song_guest()
assert c.souls.get("voice").person == "guest"
tap(c, stern=True)
assert not c.known("guest", "tap")
tap(c)
assert c.known("guest", "tap")
assert not c.known("guest", "kin")
assert not c.social.agreed("hire")
c.social.answer("hire", "host", "accept")
assert c.social.agreed("hire")
```

A captain could call the old crew, set out a seat, ask for a different song or leave the crossing to another raft. Let the guests discover the seam before anyone assumes a silent singer is angry. Wet wood and contact with the river sustain this voice. Moving the board, drying the planks or lifting the raft out of the current calls for a ruling about the guest's safety and reach. Record the new position and condition when the fiction supports it. The singer's actual payment, any dispute over Jin's outstanding winter wages and the right to lead the next crossing can all have different outcomes.

## After a death, before the next opening

Keep the burial, messages, estate and surviving dependants on their own clocks. A family might pay for a procession while the message that a fan has been found is still on the road. An apprentice can keep a workshop open. A gate bearer can decline a position. A living Inner World may have entire governments who never met the dead cultivator. An unresolved passenger inside that world must have a fate before the world is destroyed. A list of people who escaped the gate cannot silently dispose of everyone waiting in a vessel.

For a genuine division, first identify the continuing minds and the vessels they occupy. [People and attention](phase-03.md) support a deliberate separation with or without shared memories. Trace each independent life on its own evidence. If two survivors remember the same promise, check the witness, the agreed words and what happened after their paths diverged. Each may be capable of fulfilling a different part. Neither should be written over to simplify a claimant's problem.

State the confirmed outcome to the player from the last perspective they have. A passenger with no means of hearing cannot narrate the family's debate. A reborn person may have a name without a map. Keep carried impressions, later testimony and direct confirmation separate. Let the player decide whether to follow a surviving spirit, a lawful return, another person, a descendant or the close of the chronicle. Preserve the old save before following an alternative.

### Saving and checking a continuation

The private journal upgrades on its first event from any of the five new services. Reading an older save leaves its version alone. Older facts remain where they were. Never send a player the keeper's JSON or a complete list of readings, causes, preparations or earlier lives.

```python
from living_wuxia import Chronicle
from living_wuxia.dying_star import dying_star

earlier = dying_star().dumps()
c = Chronicle.loads(earlier)
assert c.dumps() == earlier
before = c.known("caller")
c.souls.trace("pilot", "caller", basis="The last living pilot knows the call by its rhythm.")
later = Chronicle.loads(c.dumps())
assert later.known("caller") == before
assert later.progression.get("caller").rank == 19
assert later.souls.get("pilot").state == "embodied"
```

At the table, watch for three things the examples cannot measure. Can players predict which preparations still have a chance? Do they have enough information to spend a scarce resource knowingly? Do ordinary people have a reason to act after the cultivator's part is over? If the answer is unclear, change what an appropriate witness can explain, show an earlier sign or follow a consequence into the next scene. Keep any successful preparation and any cost already paid.
