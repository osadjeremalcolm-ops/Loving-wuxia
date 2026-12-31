# Phase XV · The people on the far bank

Two sisters are helping an old boatman haul in his net. The younger hears a sound like one piece of china being set very carefully inside another.

“That's my aunt,” the boatman says. “She wears two bowls on the end of her pole so we can hear her coming through the reeds.”

At the next sound the older girl turns. “You said she was on the high road.”

“She was when we left.”

Give the aunt a reason for taking the water path. She knows a shortcut, wants to avoid the toll collector, or has just dropped her pole and would like someone to catch it. All three beginnings can put a boat in an unexpected place. Each gives a different answer to the question of who can use the boat to bring a stranger home.

Read [the full chapter](../rules/phase-15.txt), especially XV.2–4 and XV.13–15. These are independent keeper examples. Run the command for an opening to hear one person's share of the story. Each Python block starts afresh. In a campaign preserve the people, positions, promises and provisions that have already changed.

## An arrangement among travellers

Settle what the person actually wants. “Get me through the pass” may mean a single journey for the merchant, a chance to hear the first ice crack for the porter and an obligation to come all the way home for the interpreter. Give them terms they can understand. A planned meeting can go ahead when the merchant changes employers. A new obligation may require a fresh conversation.

Use `expeditions.organise` once for the shared purpose, intended reunion and means of contact. Add existing bodies with `join` when they come into the story. Each traveller has a private purpose and a limit. Neither is a script. Their current location comes from the atlas. The total number of people who have joined a journey can exceed the number on any one road.

An ordinary companion can agree in conversation. When the exact terms have consequences, record them in `social` and give the traveller that agreement key. A group relying on that agreement needs the latest assent of everyone involved. A withdrawal leaves all the roads in place. Resolve what the people now want to do, then use `revise` for changed conditions or a genuinely different arrangement. The earlier terms survive. Someone is free to walk away under their own steam.

### A short journey with a long return

Open `python3 -m living_wuxia --explore gong`. At 17:30 the tide guide has one reassuring fact. There is a departure right now. There will be one more at 17:52. The evening gong sounds at 18:00. A child has brought sleeping mats for reasons nobody has yet asked her about.

```python
from living_wuxia.crane_tide import crane_tide
from living_wuxia.expeditions import Manifest

c = crane_tide()
way = Manifest("flats", ("visitor",))
now = c.expeditions.preview("gong", way)
assert (now.leg.departure, now.leg.arrival) == (1050, 1076)
c.advance(22)
assert c.expeditions.preview("gong", way).leg.departure == 1072
assert c.atlas.position("visitor") == "temple"
```

The last group has a guide who can identify the shallow ridges under water by touch. The crossing takes twenty-six minutes. If the visitor leaves on that last walk, the gong will sound while they are still on the flats. Decide what carries over the water, who can afford to look up and what a visitor might hear from the middle of the marsh. Give the sight or sound if the circumstances allow. There is no reward for staying in a particular square of the temple.

One possible choice is to wait on the temple rail. The first crane's call comes at 18:01. The next guided party goes at 06:10 tomorrow. The old ridge track is locked. The guide can tell the visitor who keeps the key.

```python
from living_wuxia.crane_tide import crane_tide, listen
from living_wuxia.expeditions import Manifest

c = crane_tide()
next_walk = listen(c)
assert next_walk.leg.departure - c.reading("marsh") == 729
assert c.expeditions.preview("gong", Manifest("ridge", ("visitor",))) is None
assert c.known("visitor", "call")
assert c.expeditions.results("gong", "visitor")[0][1] == "Heard the cranes."
```

The novice knows the crane before the visitor hears it. He feels the rail shake. Ask what he does with his hand and why the village children put theirs in the same place. He might be the person who wants to see the walker safely off the ridge before he goes to bed. A visitor may spend the whole evening learning the crane answer with their fingers. Give that evening the time and attention it earns.

```python
from living_wuxia.crane_tide import crane_tide, listen
from living_wuxia.expeditions import Manifest

c = crane_tide()
listen(c)
c.tell("visitor", "key", "The ridge keeper", "Leave it in the bread jar at my sister's.")
c.expeditions.cross("gong", Manifest("ridge", ("visitor",), tags=("ridge key",)),
                    reason="The keeper lends the visitor the key.")
assert c.reading("marsh") == 19 * 60 + 20
assert c.atlas.position("visitor") == "village"
```

A tag records a condition already met in play. Establish how the visitor got the key, its permitted use and whether the jar can be found in the dark. If the key is a contested treasure, follow the actual item in its existing custody record. A route tag does not produce a second key.

## Twenty-four cakes

Open `python3 -m living_wuxia --explore cakes`. Four days of food for six travellers comes to twenty-four person-days. Each cake is a full daily portion. In this district twelve cakes weigh one common load unit. A person with a light kit occupies one unit. The party, with both full sacks, takes eight units on a road that carries ten. The first two days of walking take the party to the weir, where Rain and Shower have been waiting for fog.

```python
from living_wuxia.expeditions import Manifest
from living_wuxia.mist_rations import CREW, arrive, mist_rations

c = mist_rations()
e = c.expeditions
out = Manifest("east", CREW, packs=("cakes",))
assert e.preview("ice", out).load == 8
assert e.provisions("ice", "cakes", CREW).days == 4
arrive(c)
assert c.reading("ice") == 2880
assert c.harvest.lot("cakes").place == "weir"
assert e.passages("ice")[0].load == 7
assert e.provisions("ice", "cakes", CREW).days == 2
```

The two-day issue was made before the march. The porter carries twelve unissued cakes. This scene treats each walker's issued portions as part of their personal field kit. If a meal will matter on the way, use a shorter leg. Let a meal stay with the cook until the point of issue. Give it its proper burden on the road.

Rain and Shower have eaten the last cloud above the weir. In clear weather they can live on millet like the others. Accepting them on the return creates a shortage of four cakes, exactly half a day for eight.

```python
from fractions import Fraction
from living_wuxia.mist_rations import CREW, GUESTS, arrive, invite, mist_rations

c = mist_rations()
arrive(c)
invite(c)
party = CREW + GUESTS
food = c.expeditions.provisions("ice", "cakes", party)
assert (food.units, food.daily, food.days) == (12, 8, Fraction(3, 2))
assert 2 * food.daily - food.units == 4
```

The cook wants to take a detour and ask about a plum orchard. Shi remembers a letter mentioning the trees. The keeper knows frost took the fruit. The orchard keeper has salt to spare and a cousin who makes snowshoes. Does the party want to incur a debt, change the route, try to buy food or ask a practitioner to hold mist in a bowl? An old plan may be worth changing. A costly invention should have a working mechanism, time to perform it and someone willing to meet the expense.

If the dense mist really does last along the entire route, neither guest needs millet. They still occupy room on the ice. That difference matters when someone suggests bringing home a stone as well.

```python
from living_wuxia.expeditions import Manifest
from living_wuxia.mist_rations import CREW, GUESTS, arrive, invite, mist_rations

c = mist_rations()
arrive(c)
invite(c, mist=True)
party = CREW + GUESTS
e = c.expeditions
assert e.provisions("ice", "cakes", party).days == 2
assert e.provisions("ice", "cakes", GUESTS).days is None
e.issue("ice", "cakes", party, 2, reason="Each of the six takes two cakes.")
e.cross("ice", Manifest("west", party), reason="The low cloud moves with the walkers.")
assert len(e.at("ice", "post")) == 8
assert c.harvest.balance("cakes").used == 24
```

If the fog lifts before the return, preserve both the conditions under which Rain joined and the new problem. A single mist bowl can matter to one person without changing the other seven.

```python
from dataclasses import replace
from fractions import Fraction
from living_wuxia.mist_rations import CREW, GUESTS, arrive, invite, mist_rations

c = mist_rations()
arrive(c)
invite(c, mist=True)
e = c.expeditions
old = e.traveller("ice", "left")
e.revise("ice", "left", replace(old, share=1), reason="Rain's mist bowl springs a leak.")
assert e.history("ice", "left")[0][1].share == 0
assert e.provisions("ice", "cakes", CREW + GUESTS).days == Fraction(12, 7)
```

### What travels

A manifest carries the named bodies and the listed loose, measured lots. One whole lot travels with its actual holder. To take part of a lot, allocate that share before departure. Take a pack out of storage before naming it. A pack left in a cellar stays there. A holder who walks off without a pack cannot reach inside it from the next district. The keeper resolves handling and transport of distinct artifacts, animals, prepared creations and awkward cargo through the relevant owners and actual measures. No free baggage is implied.

Use the same load unit for traveller, carried goods and route capacity. On the ice road the limiting factor is weight. On the skiff it is floor area. Reassess the relevant loads when that factor changes. Check further constraints such as headroom or whether a cargo will tolerate an air passage before committing the move. A route with a demonstrated speed instead of a duration takes one shared speed for this group. The keeper decides the speed the party can sustain together. A road with a fixed duration uses its own time and current delays.

`provisions` gives the quantity, current daily demand and local expiry of an ordinary food lot. The number of days is a quantity estimate. A perishable pack can spoil before those days are up. Apply the earliest constraint that actually interferes. Repeat the calculation for a new party. The issue action consumes whole units in the harvest record and takes no extra time. For half portions, issue enough whole cakes for the people actually sharing them. Carrying food, handing it out and eating it belong at the moments they matter.

## The quarry at noon

Open `python3 -m living_wuxia --explore quarry`. Tao has already made one crossing with two guides. It is noon at the low bank. Zhu asks to lie flat. The three upright places include the pilot's own place. Two mats laid side by side take both of the remaining places. A stretcher will make Zhu more comfortable. It will not make the boat wider.

```python
from living_wuxia.expeditions import Manifest
from living_wuxia.reed_quarry import reed_quarry

c = reed_quarry()
e = c.expeditions
assert e.landing("skiff") == "low"
assert e.preview("reed", Manifest("homeward", ("pilot",), ("cutter",))).load == 3
assert e.preview("reed", Manifest("homeward", ("pilot",), ("cutter", "aunt"))) is None
assert c.reading("pit") == 720
```

Use `dedicate` when the same craft serves several directed routes. The designated pilot must operate it, the craft must be present and the entire load must fit that leg. A second boat can have its own routes, limits and pilot. The parties in the example have a forecast of high water at 12:40. A forecast is a reason to act. Decide whether the water actually rises, what it covers and how it affects the landing.

### Counting the trips

First test the plan under favourable conditions. The water stays low. There is no delay loading the boat. Yong needs ten minutes with Tao to carry Zhu away from the landing. The second outward crossing reaches the guides ten minutes after the forecast. A working first trip does not settle the safety of the second.

```python
from living_wuxia.expeditions import Manifest
from living_wuxia.reed_quarry import GUIDES, evacuate, handover, reed_quarry

c = reed_quarry()
evacuate(c, climb=False)
assert c.reading("pit") == 740
handover(c)
assert c.reading("pit") == 750
e = c.expeditions
out = Manifest("out", ("pilot",))
assert e.preview("reed", out).leg.arrival == 770
e.cross("reed", out, reason="The wind changes and high water holds off.")
e.cross("reed", Manifest("homeward", ("pilot",), GUIDES), reason="The guides board.")
assert c.reading("pit") == 13 * 60 + 10
```

### Let the guides move

Now suppose Fen and Bai decide to climb immediately. Fen used to carry slate down this path. Bai knows the song that starts the steam winch. Tao is rowing away while they climb. The ten-minute climb ends at 12:10. The boat comes in at 12:20. Nobody on the boat has learned what Bai knows about the winch simply by spending time with her.

```python
from living_wuxia.reed_quarry import GUIDES, evacuate, reed_quarry

c = reed_quarry()
boat, climb = evacuate(c, climb=True)
assert (climb.leg.arrival, boat.leg.arrival) == (730, 740)
assert c.reading("pit") == 740
assert c.expeditions.at("reed", "shelf") == GUIDES
assert c.expeditions.landing("skiff") == "home"
assert c.known("niece", "song") and not c.known("pilot", "song")
```

`cross` accepts several groups beginning at the present moment. Preview checks the same live map, each active body's endurance, the group's load and any agreement before anyone leaves. Each body, pack, dedicated craft and directed leg appears at most once in the batch. Put all the travellers sharing one leg together so capacity can be checked. The results are returned in the order requested. The history is in order of arrival. The last arrival ends the shared interval. Travellers arriving earlier wait where they landed.

Use this operation for uninterrupted movements. If a serious choice will occur in the middle, break the routes at real stopping points and play that part first. A roll of thunder might tell the pilot it is time to turn. A nearby spirit boat might have room to take one person. Decide who actually saw it and who can signal.

### A different place to meet

The old winch landing can change the plan. In this version Bai frees the brake. The agreed signal is audible from the stone steps, and Tao recognises it. Give the sound its actual transmission time. Here Tao hears it before starting back, as Yong takes the last turn of the blanket. From the dry shelf it takes twelve minutes to reach the winch landing. There are no two extra minutes of travel to add to Tao's twenty-minute crossing.

```python
from living_wuxia.expeditions import Manifest
from living_wuxia.reed_quarry import GUIDES, evacuate, handover, reed_quarry

c = reed_quarry()
evacuate(c, climb=True)
handover(c)
c.tell("pilot", "signal", "The winch chain", "Two blows. The pulley is turning above the shelf.")
e = c.expeditions
e.cross("reed", Manifest("hookward", ("pilot",)),
        Manifest("winch", GUIDES, tags=("brake released",)),
        reason="The guides descend in the cage as Tao rows to the other landing.")
assert set(e.at("reed", "hook")) == {"pilot", "aunt", "niece"}
e.cross("reed", Manifest("from-hook", ("pilot",), GUIDES), reason="Return by the deep cut.")
assert c.reading("pit") == 790
```

The signal “above the water” is imprecise. If Tao has never seen the winch landing, let that matter. He might stand at the old landing and send his own signal. The guides could stay on the shelf, find a patch of sunlight, eat the lunch left for them and watch the water lift the cutter's boots out of a crack. A good plan can save everyone. There is no need for a last-minute capsize to restore the danger.

## A wedding in the third district

Open `python3 -m living_wuxia --explore wedding`. The scholar and the caravan leader have travelled together for two districts. The scholar wants to attend the wedding and ask for an impression of the last tree. Mai needs to find a seller at the pass. The invitation says to come alone. Mai offers to deliver the separate request unopened after the guest arrives.

```python
from living_wuxia.wedding_bark import part, wedding_bark

c = wedding_bark()
part(c)
assert c.now == 75
assert c.expeditions.at("tree", "court") == ("scholar",)
assert c.expeditions.at("tree", "pass") == ("leader",)
assert c.letters.carrier("packet") == "leader"
assert not c.known("host", "bark")
assert not c.known("leader", "bark")
```

At the fork, their last shared intention survives in the expedition plan. The keeper can see both locations. A guest in the courtyard might know nothing about the state of the pass. If Mai sends word with someone else, move the packet to that person's custody at a meeting or let the messenger carry a separate account.

```python
from living_wuxia.wedding_bark import deliver, part, wedding_bark

c = wedding_bark()
part(c)
deliver(c)
assert c.now == 125
assert c.letters.recipients("packet") == {"host"}
assert c.expeditions.at("tree", "court") == ("scholar", "leader")
assert not c.known("leader", "bark")
```

A person can change their mind. If the scholar withdraws permission to carry the packet, establish how Mai learns this before playing her reaction. The keeper may know about the change before Mai does. The movement using that agreement can no longer be recorded as an authorised delivery. Mai might return the packet or have a reason to walk to the wedding on her own. Preserve what actually happens.

```python
from dataclasses import replace
from living_wuxia.expeditions import Manifest
from living_wuxia.wedding_bark import part, wedding_bark

c = wedding_bark()
part(c)
c.social.answer("help", "scholar", "withdraw")
c.tell("leader", "news", "A hill singer", "Tao calls from the courtyard. Bring the packet back.")
e = c.expeditions
earlier = e.traveller("tree", "leader")
e.revise("tree", "leader", replace(earlier, agreement="", aim="Return the letter privately."),
         reason="Mai agrees to bring it straight to Tao.")
e.cross("tree", Manifest("descent", ("leader",)), reason="Meet Tao outside the court.")
c.letters.hand_over("packet", "scholar")
assert not c.letters.recipients("packet")
assert c.letters.carrier("packet") == "scholar"
```

The tree chooses a name at every wedding. It might insist on signing its own impression. Or the bark might be ordinary, and the family might only be telling the children that the tree names itself. Keep the private answer consistent with earlier observations. A scholar who returns with two rubbings, a new relative and an invitation to come back in spring may consider the expedition a complete success.
