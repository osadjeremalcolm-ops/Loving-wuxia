# Phase XIII · Spirit beasts, supernatural ecology and natural treasures

The first person to tell you about the lion has never seen it. He sells bowls in the lower street. His mother saw a tail, his youngest apprentice put a hand in a footprint, and every glazed bowl on the front shelf has acquired a little red beast in a different pose.

“Three cubs at least,” he says. “Pick one.”

He means the bowls.

Start at the kiln with `python3 -m living_wuxia --beasts ash`. The shop above is an optional approach to the [seventeen independent openings](../README.md). Read [the full reviewed chapter](../rules/phase-13.txt) alongside [original sections 21–23 and 28](../rules/core.txt). The examples below are independent continuations and contain **keeper information**. In a continuing game, carry forward the people, conditions, promises and lost opportunities of that particular history.

## Review of depth, originality and balance

| Question to put to the chapter | What to play through | What a good answer preserves |
|---|---|---|
| Does this animal have a life outside the encounter? | Leave the shell kite with its family for two local summers. | An old tune still matters. An appointment with the chorus matters too. |
| Can two witnesses be right and still mislead a traveller? | Compare marks on opposite sides of the kiln with the warmth in its wall. | One animal can leave several tracks. A real clue may have an entirely different cause. |
| What is the price of a faculty? | Ask a salt horn to keep a road open or a cliff ray to listen with a wing. | The keeper has to stay behind. The listening fin cannot steer. |
| Does a hunting technique have a life beyond combat? | Follow a moving reflection from a predator's eye to an inner harbour. | A precise relationship between image and source supports both a ferry incident and a science of navigation. |
| Can a large act have a small cause? | Read one name per family during the spring ceremony. | The same guardian can keep the same promise faithfully and leave a child outside it. |
| Can someone succeed at the wrong job? | Pay for a visitor's jaw. | A competent party fulfils a real contract. The three residents and the danger to boats remain. |
| Is a treasure connected to anything the buyer would miss? | Remove both slopes to find more stones. | A perfect specimen can survive the destruction of the condition that made it useful. |

Three things deserve particular attention over a long campaign. The first is **memory**. An animal can outlive the road that taught it a cue. The second is **dependence**. A hatchling, a host civilisation and a market can each rely on something a traveller considers portable. The third is **evidence**. Ask what the speaker has actually seen before letting a rumour put another cub, hunter or vein of treasure into the world.

## XIII.1 and XIII.7 · A search with an animal at the other end

Set down one private sentence about what was happening a minute before the scene. At the ash kiln, the bank has slipped. A foster parent is moving a youngster away from it. A cooling fire draws a thin line of ash through a seam in the wall. The child who saw a red nose, the carter who saw an axle's length of white and the herder who has counted every lamb are each telling the truth.

Think about where the traveller is likely to start. A potter may put a hand to the mortar. A hunter might look at the fire door. Someone who wants to buy a cub might spend the entire morning negotiating with the man who sells bowls. Let the last approach yield something real if there is something he can give. His apprentice might know the time of the next firing. The shopkeeper might have embellished the story to sell bowls and still be worried about the child.

```python
from living_wuxia.kiln_lion import kiln_lion, look, follow

c = kiln_lion()
assert len(c.known("walker", "search")) == 3
assert not c.traces.makers("walker", "search")
first = look(c, behind=True)
assert first.found == ("front", "back", "ash")
assert c.traces.makers("walker", "search") == {"cub"}
assert c.atlas.position("cub") == "bank"
assert follow(c).found == ("tail",)
assert c.traces.makers("walker", "search") == {"cub", "foster"}
assert c.now == 24
```

Nine minutes behind the jars, twelve down the road and three beneath the willow. The carter's sign lasts thirty local minutes. A conversation that delays departure can cost the last six. The two little prints both have a split toe. That is evidence a careful traveller can put together. `makers` is private bookkeeping about who made the marks. Keep the names, precise count and family relationship out of the narration until someone earns them.

```python
from living_wuxia.kiln_lion import kiln_lion, follow

c = kiln_lion()
c.advance(15)
attempt = follow(c)
assert attempt.local == 30 and not attempt.found
assert c.atlas.position("walker") == "bend"
assert len(c.known("walker", "search")) == 3
```

The empty bend is a perfectly playable scene. Ning has followed the carter's route, walked the ground and learned how the river scours it. A toll collector might offer to call if a large tail crosses again. A stranger who promised a cub by evening may now have to explain a deposit. Neither development requires the animal to return for a second attempt.

### Keeping evidence honest

Give a `SignOfPassage` a source the observer could name, an observable detail, the sense it reaches and its private cause. `leave` ties it to an actual place and, when known, a body present at that instant. Use a maker for a person forging tracks too. An old landslip, a kiln seam or a lightning strike needs no invented creature. Keep a separate sign for a different sense if the two would tell different stories. Give each the life its medium supports.

`search` covers the places and details a particular method could examine. The keeper selects that ground, the conditions actually present and the cost of the look. An unhurried search ends at the moment of observation. A mark that vanishes at that instant is gone. Break an interrupted search into the parts the traveller actually reached. One can see the front door before the rain and miss everything behind it. Even a search that finds nothing can cost the time agreed in advance.

```python
from living_wuxia.kiln_lion import kiln_lion

c = kiln_lion()
t = c.traces
row = t.search("walker", "kiln", method="Feel the seam and look below the door",
               senses=("touch", "sight"), examined=("ash", "front"),
               context=("thick smoke",), spent=2)
assert row.found == ("ash",)
assert not t.makers("walker", "kiln")
t.erase("front", reason="A potter rolls a jar across the sill.")
assert not t.intact("front") and t.intact("back")
assert c.known("walker", "kiln")[0].source == "Mortar seam"
```

A child who can see the split toe cannot necessarily date it. A blind hunter with a heat sense might establish when a bed was last occupied yet have no way to know the colour of the sleeper. Let the traveller combine skills. The original practitioner, the holder of a copied map and someone repeating the map seller's advertisement can all trace back to the same observation.

**An optional complication.** The bowl seller gives Ning a bowl with a chipped foot. Water collects in the chip and flows to the same side as the little lion's split toe. He swears it was a firing accident. Establish privately whether his apprentice made the mould from a real print, stamped the wall with the bowl or copied an old design. A rare beast can become a profitable local industry before anyone in the district learns what it eats.

## XIII.2 · The Grottoes of Soft Thunder

A child at a dance and a temple listener both need the grotto. The child wants a beetle's rhythm in a gourd. The listener wants a thin fan to take an echo out of a room. Each will have a different opinion of a morning when the cave falls quiet. Aunt Mu can pay for a ribbon because the new entrance gave her work. Let her tie it to the doorway and discover the draught herself.

Start from the summer thunder vein. The fans hold its tremor. Beetles eat the edges. Cats follow the drumming. Their new resting place feeds ferns, and the ferns bring the goats to a step that nobody has seen in living memory. The first change reduces the draw on the vein. The next reaches the cats only after a day. The birth of a footpath could take an entire grazing season.

```python
from living_wuxia.soft_thunder import DAY, soft_thunder, new_growth, screen

c = soft_thunder()
w = c.wilds
assert not w.active("cats")
c.advance(DAY)
new_growth(c)
screen(c)
assert not w.active("fans") and w.active("cats") == ("prints",)
c.advance(90 * DAY)
assert w.active("goats") == ("graze",)
```

The straw screen removes the draught. It cannot put the droppings back where the cats used to sit. If the children lead the cats away in time, resolve the forecast before the goats arrive. The decision has different consequences depending on how far the disturbance had already travelled.

```python
from living_wuxia.soft_thunder import DAY, soft_thunder, new_growth

c = soft_thunder()
c.advance(DAY)
new_growth(c)
c.wilds.resolve("graze", "The herder fences the steps before the flocks come down.")
c.advance(90 * DAY)
assert not c.wilds.active("goats")
assert c.wilds.active("ferns") == ("green",)
```

For another habitat, build only the parts that explain play. Give each `Ecology` entry its activity, what returns to the place and any direct supports. `dependants` gives the next relationships worth checking. An effect attributed to another through `via` needs a live change in a direct support. The keeper chooses whether it actually carries across. A predator with a second source of food might remain in the original cave. A temple that can buy skins downriver may never hear about the quarry.

When a link crosses worlds, use the receiving place's local minutes for the delay. Establish how anything reached that place. A disturbed Inner World forest can affect a port through a missed timber shipment while the fish upstream continue to spawn normally. Use the existing gate, order and calendar when those dates matter. A keeper who can name the first person to notice a change can usually find the right scale of time to play next.

### A quieter way into the cave

The dancers send Bean back with a request for silence. One of the oldest dances has a missing beat in the middle. Everybody used to wait for the beetle to fill it. This year the oldest dancer wants to leave the silence intact for a friend who died during the winter. Mu wants her niece to have the same first dance she had. Neither knows the doorway has been uncovered.

If a player sets a new rhythm by striking the quarry tools, let the dancers try it. A successful evening may change what instrument makers sell next year. It may also leave the cats hunting the steps. Solving a cultural problem and reversing a disturbance can proceed separately.

## XIII.3 · Whose age, whose rank, whose authority?

Use `Species` for recurring ways of feeding, perceiving, moving, resting, renewing, learning and using qi. Then give a particular individual a `Person` and a `Body`. The person can be a non-speaking animal. This lets the existing owners of attention, injury, memories, relationships, spiritual gifts and local time apply without making human speech a condition of participation. Add a `Beast` history when the individual matters beyond a single encounter.

| Keeper's question | Where to look | What could mislead an observer |
|---|---|---|
| Which creature was here? | A named life, its bodies, physical signs and dated sightings | One mother can move a brood between three dens. |
| What does it need today? | Body, current territory, recent events, fear and aim | A visitor waiting beside an inn might be waiting for a smell. |
| What can it do naturally? | Actual traits, gifts, expressions and their limits | A luminous organ may be a memory or the start of a future body. |
| What can it do reliably? | Learned cues, recorded practice, witnessed responses and failures | A winter demonstration may rely on the quiet of falling snow. |
| How far has it cultivated? | Demonstrated lasting transformations in the twenty realms | A giant can overturn a ferry before its first lasting refinement. |
| Who listens to it? | Recognition, institutions, titles, reciprocal obligations and present relationships | A king chosen to settle migrations may have lost every contest of strength. |

Territory is the range that matters to a history. Atlas holds actual location. Time spent alive, time awake, maturity and social rank may all tell different stories. A newly awakened cliff ray can remember where a city stood ninety winters ago and know four human words. An ordinary flock can remember a route through correction across generations. Kill the last bird that recognises an old headland and even a healthy brood may have to discover the crossing again.

In `ray` a bell founder inherits the right signal for the wrong coastline. A double note once sent the rays offshore. The bell that taught the turn now hangs on a salvage barge. Give Tai a chance to hear the returning call before deciding that Soft Iron has become hostile.

```python
from living_wuxia.cliff_bells import WINTER, cliff_bells, listen

c = cliff_bells()
life = c.people.experience("ray")
assert life.elapsed == 90 * WINTER and life.active == 0
assert not c.beasts.missing("veer", "ray", context=("open water",))
change = listen(c)
assert change.outcome == "temporary"
assert c.beasts.missing("veer", "ray", context=("open water",)) == ("wide fins",)
assert c.reserves.get("ray", "tide").amount == 1
c.advance(3)
c.forms.restore("ray", duration=0, costs={}, reason="The ray reaches the shallows.")
assert not c.beasts.missing("veer", "ray", context=("open water",))
```

This coast uses 360 days to a winter cycle for the example. The ninety winters are elapsed history, with no credited practice during dormancy. The older skill is still known when the fin curls into an ear. It is physically unavailable until the wing opens. A partner beneath the ray might need to steer, catch a towline or abandon the salvage. Restoring the old form does not put the tower back on the headland.


## XIII.4 · How an animal teaches

At the drowned library, Nine Turns keeps floating a branch into Dot's path. To a passer-by it looks like a game. To the pup, the branch is a reminder to roll a fraction earlier. Wei sees a line of escaping bubbles beside an elbow. A human swimmer can imitate the timing of that turn and still lack the coat and passages needed to carry air against a current.

The keeper can record an imperfect lesson. Give it a cue the animal could actually receive, an action it tried, how the lesson was taught and where it stops working. A teacher named in a direct lesson needs to be present. A technique remembered from watching a long-dead animal can have its origin in the teaching description. Credit the work when the learner did it. If a training course supplies the evidence, link that learner's latest actual practice at the time it happened.

```python
from living_wuxia.lacquer_otters import lacquer_otters

c = lacquer_otters()
b = c.beasts
assert not b.lesson("roll").reliable
assert b.missing("roll", "pup") == ("steady flow",)
b.respond("roll", "pup", attempted=False, outcome="Dot waits under the bank for the eddy to pass.")
b.respond("roll", "pup", context=("steady flow",), attempted=True,
          outcome="The bubble lasts one turn and then splits.", costs={"air": 1})
assert c.reserves.get("pup", "air").amount == 2
assert len(b.responses("roll")) == 2
```

An empty list of missing conditions answers a narrow question about means. Dot might choose a crab over a lesson. A mounted courier may know a hand signal perfectly well but lose sight of it among banners. A second cue taught by pressure through the saddle could work there. Record that as a new learning event with its own practical limits. If the examiner ties a bell to the saddle and the mount learns to follow the sound instead, preserve the unexpected lesson.

Nine Turns wants the square chest. Wei thinks she is interested in the books. She is trying to get at the underside. The two can solve an engineering problem together before either understands the other.

```python
from living_wuxia.lacquer_otters import lacquer_otters, trial

c = lacquer_otters()
c.advance(20)
result = trial(c)
assert result.met == ("hold a bubble at a corner",)
assert result.failed == ("keep the seal legible",)
assert not c.creation.proven("hood")
assert c.reserves.get("elder", "air").amount == 1
assert c.reserves.get("pup", "air").amount == 3
```

The twenty minutes here are Wei's choice to fit the hood. With one measure of air left, Nine Turns cannot immediately spend another two. A player could dry the silk, take a rubbing of the seal first, move the reed to the corners or ask why the otter keeps rolling the chest over. Let an animal demonstrate a correction. If she presses her paw against the scribe's brush until he stops trying to read the lid, that is a perfectly good piece of dialogue.

## XIII.5–6 · One heel, several futures

Between the western lakes, Blue Lip has followed an old cow whose bad leg leaves holes in a road of remembered weight. One might expect a juvenile on that trail to develop an exceptional talent for bridging gaps. Blue Lip has also spent the last three days watching a hungry calf mouth the buds in the prints. A drover can be right about the famous Path Keepers and mistaken about this particular animal.

Keep an open change specific. Name the faculty that already exists, the pressure on it, the means of supporting a change, a perceptible sign and something at risk. Let the sign come into the scene in a way somebody can sense. Record the outcome only after the part of the story that determines it. A keeper can decide it directly when the evidence is clear. An uncertain interval may deserve a choice, a contest, an ordeal or an experiment. Avoid rolling three times for the same uncertainty.

| Outcome | What the traveller can see | What the animal still needs |
|---|---|---|
| Path keeper | Two disconnected tracks meet under a planted hoof. | Strength for the hold and a way to get across after the last traveller. |
| Loose-step runner | A print fades inward from the edges, leaving nothing for a pursuer to follow. | A private signal for a calf that used to follow the trail. |
| Salt gardener | Three flowers burst through the road. | A place to graze after the migratory family has gone. |
| Partial change | A print survives its maker's turn but fails under the next hoof. | A chance to test the effect with a lighter load. |
| Refusal or interruption | Blue Lip backs away before the living flake dissolves. | The original opportunity might return. The family still has to eat. |

The named possibilities below are example outcomes for the keeper. The general `ChangePath` accepts the player's or an NPC's distinct proposal. There is no compulsory species tree. The same individual can later combine compatible discoveries. A creature that refuses a human form can still develop powerful new faculties, win an office or found a school.

```python
from living_wuxia.pale_hoof import pale_hoof, discover, hold

c = pale_hoof()
change = discover(c, "keeper")
assert change.before.form == change.after.form
assert c.progression.get("blue").rank == 0
assert c.harvest.available("salt") == 0
assert c.atlas.plan("lake", "bank", actor="merchant").arrival == 95
hold(c)
assert c.now == 4 and c.atlas.position("merchant") == "bank"
assert c.atlas.position("blue") == "lake" and c.atlas.conditions("prints").closed
assert c.reserves.get("blue", "weight").amount == 1
```

One flake and one measure of weight supported the change. Three more measures sustained a single crossing. The keeper remained on the near shore. The old ninety-five-minute detour was always available to someone prepared to take it. A trader who promised to carry the calf might prefer the longer walk. The private `preview_without` checks what changing one obstacle would do to a proposed journey. An unrelated closure, wind delay, insufficient travel budget or oversized load can still prevent it. A preview spends nothing.

```python
from living_wuxia.pale_hoof import pale_hoof, discover

c = pale_hoof()
discover(c, "gardener")
assert c.harvest.available("flowers") == 3
c.harvest.use("flowers", 1, reason="The calf noses a bud from Blue Lip's hoof.")
assert c.harvest.available("flowers") == 2
assert c.atlas.conditions("prints").closed
assert c.beasts.get("blue").aim == "Feed a calf on the near shore"
```

A clever trader can offer an earlier crop to a winter town and hire the very creature whose choice delayed the caravan. Ask whether Blue Lip has any reason to plant a second field. An early bloom could make the spring road impassable a week before the carts usually cross. A settlement can put up a notice, pay for a bridge or offer to protect a pasture. Reconsider the real passengers, plants and prices the next time the season turns.

### An original possibility · A road that remembers the way back

A player notices that old animals walk beside a calf on the way out and directly behind it on the return. They wonder whether a hoof can preserve a single **direction** of pressure. A return road that yields under the first step away from home could keep young animals in a safe basin. It could also strand a rescuer on the wrong side. Start with a recent print where two trails meet. Powder laid across the edges might reveal whether the track is closing behind the calf or responding to its own weight.

Here the old legend has already been set aside. A second opportunity arises while the calf experiments. The twelve minutes represent the observed interval between the sinking and reappearance of one particular print. The same principle might emerge instantly in a different animal.

```python
from dataclasses import replace
from living_wuxia import ChangePath
from living_wuxia.pale_hoof import pale_hoof

c = pale_hoof()
b = c.beasts
b.resolve("turn", "declined", evidence="Blue Lip turns away from the flake.",
          cost="The morning caravan leaves.", limits="No held road.", legacy="The old gait remains.")
b.open("home", "blue", ChangePath(
    "A heel can preserve weight", "A calf wanders past the last pole",
    "A line of fresh prints", "Powder tilts toward the near lake",
    "The rescuer may have to swim back", traits=("weight memory",)),
    lessons=("step",), interval=12)
c.advance(12)
old = c.people.body("blue")
b.resolve("home", "partial", evidence="The print takes the calf only on its return.",
          cost="A living flake and two measures of weight", limits="One familiar hoof",
          legacy="An elder can demonstrate the turn.", lot="salt", quantity=1,
          costs={"weight": 2}, after=replace(old, traits=(*old.traits, "homeward print")))
assert len(b.changes("blue")) == 2
assert c.reserves.get("blue", "weight").amount == 3
assert c.progression.get("blue").rank == 0
```

Record **stable**, **partial**, **temporary**, **failed**, **declined** or **interrupted** according to what occurred. A failure can cost a treasure or leave a wound. On a refusal or interruption retain earlier expenses where they happened. A body that has been injured since the initial proposal needs a fresh assessment before a replacement form is written. Resolve a temporary shape through `forms.assume` and keep its own return conditions, time and costs. A stable change can alter a trait in the same form. A visible change alone establishes no new rank.

For bloodline awakening, identify the actual inherited faculty in `gifts`. A path or a learned action may depend on currently available expressions. A sealed faculty or an unsuitable body can prevent its use. An animal can learn to apply a new gift later. If devouring a rival leaves a second pulse of intent, decide where the interference resides and how it can be noticed. If a soul has survived, respect its actual continuation through Phase X. A family legend about remembered songs is a lead. Let a new life demonstrate what crossed.

## XIII.8–10 · Approach, permission, partnership and a way out

Give first contact a direction. Which way is the animal facing? Where could it go? What part of a person would it notice first? When a stranger raises a hand, a pack animal may read the angle of a familiar whistle cord before it sees the palm. A bird can be fond of the tune and furious about the cage. Offer the player an action they could actually take, including doing nothing.

The shell kite at the shrine has a soft tail wrapped around a downdraft. A traveller has found it close enough to lift. Its dam, Loop, is currently looking in exactly the sort of place a young bird would visit to hear a flute.

```python
from living_wuxia.shell_kite import shell_kite

c = shell_kite()
p = c.companions
assert p.response("play").allows
p.contact("hand", "kite", "flute", "lift the chick", allows=False,
          signal="The soft tail knots twice around the banner.",
          motive="The wind above the tiles is too strong.",
          way_out="Slide under the lower eave", sense="sight")
assert not p.response("hand").allows
assert "too strong" not in str(c.known("flute"))
```

An encounter response keeps the action, the private reason and the visible signal separate. If the participant misses the signal, omit the observer's sense. A mutual action needs the current exchange for that action, an answering cue the other party can sense, and both bodies in place. A new gesture or a later encounter can change the answer. For work that lasts longer, agree the terms and track the undertaking, instruction or care through its own record.

### What a bell can tell you

Yun and Shell agreed to use one low note for danger. The otter has reached the far bank. Three barges are turning. Give a player who hears the bell a chance to decide which matter is urgent. The agreement can carry a sensation across the river. It supplies neither a heading nor a description of the obstruction.

```python
from living_wuxia.reed_bell import reed_bell

c = reed_bell()
assert c.companions.ring("reed", "otter")
assert c.known("courier", "bell")[0].statement == "A low note thrums in your teeth."
c.companions.interfere("reed", True, reason="A stilling array under the barge.")
assert not c.companions.ring("reed", "otter")
assert len(c.known("courier", "bell")) == 1
```

For this bond the partners must be awake, able to use the relevant sense, still in their agreed world and willing under the continuing proposal. A jammed link, a sleeping partner, a change of body and a withdrawal can all produce the same silence. If a party tries to teach a code of long and short groups of notes, give them the opportunity. Resolve the time it takes, the rhythms both can distinguish, the likelihood of dropped notes and what they actually practised. A code begun after a missed signal cannot explain that earlier silence.

### A shadow has room for one

Pin has agreed to take excess wind if Mo and Pin fly together. She wants a place to catch her breath first. The air post can supply a pocket of wind in the shadow under Mo's heel. The second bird also wants in. Check real space, air, duration, agreement and the means of getting out.

```python
from living_wuxia.storm_perch import storm_perch, rest, request

c = storm_perch()
c.social.answer("perch", "host", "accept")
rest(c)
assert c.companions.supported("air")
assert c.rosters.preview("post", (request(c, "guest"),)).missing == ("rest guest",)
c.advance(30)
assert not c.companions.supported("air")
```

This booking covers the rest on the ledge. The flight still needs a decision and a route. Pin may discover the blue egg and remain to brood. Mo could postpone the run, take a slower route, find another partner or reduce the load to what a solitary flyer can manage. A rider who depends on a particular partner should know what happens when a command goes unheard. Settle each creature's footing, injury, costs and room to act. A bird can spot an updraft before its rider, choose to take it and leave the rider with a very different decision.

### Six legs, a seal and a bargain

Six Tracks has an old dam, a stack of blankets and a persuasive argument for travelling slowly. A former toll keeper put a restraint on the hindmost pair of paws at the low arch. The hound has four other paws, an excellent voice and a clear idea of what he will carry.

```python
from living_wuxia.winter_hound import winter_hound

c = winter_hound()
c.karma.release("boundary", reason="The keeper lifts the nail.")
assert not c.companions.response("load").allows
assert not c.social.agreed("ridge")
c.social.answer("ridge", "guide", "accept")
assert c.social.agreed("ridge")
```

Apply a coercive working to its actual trigger, anchor and reach. Here the hind legs stop at the arch when the keeper resolves the crossing. The rest of the animal can speak and act. Another way up the hill, a lifted nail and a negotiated release all have different costs. After release, the refusal to carry the packs is still a refusal. If Spring accepts the hound's terms, the guide has agreed to carry the blankets and rest when the dam needs it. Reward that reliability in the next conversation if the family remembers it.

When a partnership ends, look at what has become habitual. A courier may wake a few minutes before the absent otter used to call. A cultivator who learned a shared circulation might need to discover which part of the return the bird supplied. A person can put an extra bowl on the floor for weeks after a companion has gone home. Some departures deserve only a quiet evening and an open window.


## XIII.15 · Two summers away

Return to the unaltered kite opening. Suppose Lin stays with the chick, the tile setter looks for Loop and the family chooses the shrine. Write down who is responsible for each part of the care. A parent might supply warmth and wind, a human might be able to get a trapped tail off a nail, and the chorus might be the only place a youngster can learn the opening turn. A friend willing to feed the bird has offered one part of that work.

```python
from living_wuxia.shell_kite import shell_kite, find_family, two_summers

c = shell_kite()
find_family(c)
assert not c.social.agreed("nest")
c.social.answer("nest", "flute", "accept")
stay = two_summers(c)
assert stay.lived == 720 * 1440
assert c.training.get("flight").spent == 720 * 15
assert c.beasts.get("kite").maturity == "Independent flyer"
assert not c.companions.response("reunion").allows
assert c.social.standing("kite", "flute")["affection"] == "Still loves the low refrain."
```

Lin spends sixty days in a quiet cell. Twelve local days pass on the roof for each day in the cell. These birds count a year as 360 days. Across 720 days Pip gets a quarter hour of actual practice each day in this history, a total of 10,800 minutes. Pip has lived considerably more than that. Feeding, weather, quarrels, games, naps and listening to older birds fill the rest. Decide which few things the player would be most glad, surprised or hurt to learn.

> Something taps twice against your flute case. Before you can lift the latch a bird settles on your shoulder, much too heavy for the perch you remember. It puts a warm cheek against yours and sings the low refrain from beginning to end.
>
> The first high call comes from the tiles. For a moment Pip appears to be listening to both of you. Then he is in the air. Every bird on the roof waits for him to turn.

Let the player speak before offering a journey, an apology or a concert seat. A delighted reunion can coexist with a very definite intention to stay tonight. If Lin plays the old first phrase in a different key, Pip may improvise, scold the interruption or do something the chorus has practised all season.

### Alternative histories worth retaining

| Arrangement | What to establish during the absence | A possible reunion |
|---|---|---|
| Lin takes Pip into the slow cell. | How does a soft tail sleep in still air? Can Loop visit? What survives the vow of silence? | Sixty days later Pip can recognise the rhythm of Lin's hands but misses the answering calls his family expects. |
| A new keeper buys fine food and leaves a whole pavilion empty. | Space and nourishment can be excellent. Who demonstrates the return through the downdraft? | Pip invents a low turn adapted to the roof beams. High chorus work is still unfamiliar. |
| A storm forces the family off the shrine. | End the old stay where it failed. Follow the actual flight, lost equipment, volunteers and new court. | Lin finds a tile in the old nest with a rhythm pecked into it. Somebody local might know who taught it. |
| Loop keeps a place and the other birds teach Pip. | Establish elapsed time, real practice, injuries and what Pip does for the group in return. | A competent flyer with friends, obligations and a preference about the next journey. |

`arrange` uses a plan for feeding, shelter, exercise, company, departure and present stage. Specify the basis for another party taking responsibility where the dependent cannot assent for itself. Care requires an actual carer. `supported` checks the present agreement, location, availability and any live booking. A check at the end of two years cannot certify the intervening days. Break a time skip where circumstances change enough to matter. `conclude` keeps the lived and active interval, outcomes, commitments and the relevant practice entries. No automatic skill or loyalty accrues from possession of an egg, payment of a bill or time spent in a room.

## XIII.11 · The promise under the courtyard

Water Table carries the Hall of Summer Attendance on a shell. Every evening someone reads a chapter of a comic travelogue while the pool is cleared. The tortoise likes the donkey. The children have several theories about why. An unfamiliar steward can easily dismiss this ritual as an expensive way to keep the pool clean.

At the spring assembly the steward shortens the roll to one name per house. Water Table asks where the children have gone. Let the reader and steward bring different assumptions into the conversation. The steward may sincerely believe that a household name covers everyone. The reader may remember having to pronounce the names of two stillborn children one spring and realising just how literally the tortoise heard them.

```python
from living_wuxia.summer_attendance import summer_attendance, read_again

c = summer_attendance()
c.advance(3)
assert c.companions.ready("dome", "aunt")
assert not c.companions.ready("dome", "child")
read_again(c)
assert not c.companions.ready("dome", "child")
c.advance(3)
assert c.companions.ready("dome", "child")
assert len(c.companions.rolls("dome")) == 2
```

This tortoise takes three local minutes to weave a reading into the shell. A replacement reading supersedes the old list. In a fire those minutes could make the decision dangerous. A second reading at the next meal costs little. Check the guardian's ability to hear and act, the place, the actual promise and the location of each person seeking shelter. Readiness means the protection can reach that person. Resolve the fire, the descent of the courtyard, the supply of air and the return to the surface in the scene.

The old roll still makes sense if some relatives live in the fields. A steward who wants everyone covered may ask whether the promise can instead recognise a basket of family tokens. Water Table might prefer the roll, because hearing names is how it learns about each new generation. A willing successor may understand voices differently. If a protector proposes retirement, hear the reason, the claims of those who still depend on it and the successor's actual capacity. An institution can keep its grand title for a century after its original guardian has gone away.

## XIII.12–13 · A treasure comes from somewhere

For an important find, identify the actual property and ask what sustains it. A ripe plum can contain more than its flesh. A stone may rely on a relationship between two slopes. The broken edge of a comb fan can be aesthetically precious after it loses the power a lens maker needs. Record the history of the site, the evidence of maturity, the unit, the handling that preserves it and the existing claims. The right to touch something, the power to gather it and the right to sell it may belong to different people.

### One dawn, several listeners

Ning hopes to hear her father. Pin hopes to hear a bird that disappeared before the musician was born. Blind Pei holds the last fruit, with ninety local minutes left before its remembered sound is lost. Decide whether to wait for a late family member. The listener who bought the fruit might not be the person whose answer it contains.

```python
from living_wuxia.dawn_plum import dawn_plum, open_plum

c = dawn_plum()
open_plum(c, ("daughter", "musician"), record=True)
assert c.harvest.balance("plum").used == 1
assert len(c.known("daughter", "morning")) == 1
assert c.creation.link("trill").charges == 1
assert not c.known("keeper", "morning")
```

Here the keeper selected two listeners. Add Pei if she stays to listen. The sound includes a wren beneath a bucket and someone laughing. The fruit can give the event, but the identity of the person who laughed still needs evidence. Ask what Ning remembers of her father's laugh. A keeper who wants to leave real uncertainty can let her recognise a catch in the breath and then hear the same catch in her aunt.

A wax throat was ready in this continuation. Pin uses it to preserve one rising trill. A latecomer could hear that part once. The human sound and the silence that followed it are absent. A new technique might record both, but it needs an unspent source. Opening the last plum already changed which experiments are possible.

```python
from living_wuxia.dawn_plum import dawn_plum, open_plum

c = dawn_plum()
open_plum(c, ("musician",), record=True)
c.creation.activate("trill", "musician", ("wax",), target="daughter",
                    result="A rising trill ends where the laughter began.")
c.people.perceive("daughter", "hearing", "copy", "The wax throat", "One rising trill.")
assert not c.known("daughter", "morning")
assert c.creation.link("trill").charges == 0
```

A singer who heard the whole thing might still imitate the laugh. Such testimony can be generous, deliberately misleading or a work of extraordinary art. Keep the listener's account of the imitation distinct from the sound in the grove. Record what the tree actually heard before settling a wish for an answer from the dead.

### The stone that refuses the summit

At the Folded Stair a single avalanche has been travelling between two faces of the mountain for forty winters. A guide hangs a polished pebble on a thread and feels the thread lean up the wall. A schoolgirl has been telling people for weeks that the downhill road starts at the third nail. A buyer offers a silver bar to sieve both banks.

```python
from living_wuxia import Habitat
from living_wuxia.lower_stone import lower_stone, weigh

c = lower_stone()
c.wilds.gather("fall", "Two-faced stone", "pebble", 1, collector="guide",
               method="Lift the loose stone", owner="School", remains="Both slopes undisturbed.")
assert weigh(c).success
c.interiors.habitat("step", Habitat(("one slope",)), reason="The buyer cuts the upper bank.")
assert not weigh(c).success
assert c.harvest.available("pebble") == 1
```

The specimen is still in Lu's possession. The school still has a claim. The test has lost a prerequisite. A formation artist could try to restore the relationship between the slopes, test the stone at a different fold or build a stair around the one reliable observation. An ordinary road supplies a useful control. A treasure that fails there could be genuine. A merchant advertising a universal mountain compass might be lying or might have performed the only test available in the wrong place.

### Four good fans

| Part of the reckoning | Fine | Dulled | Where they are |
|---|---:|---:|---|
| Last season under twelve mature trees | 18 | 0 | Already gone before this year's count |
| This season before hard rain | 9 | 0 | Fallen under eight standing trees |
| After rain | 6 | 3 | Still at the meeting ground |
| After Hao gathered two dry fans | 4 | 3 | Seven at the site and two in Hao's bundle |

Only four fine fans remain free to gather. A second pair can be bought from Hao if he is willing. Yan still owes a difficult answer to an observatory expecting ten. Three other fans can go to a jeweller. They never became fine again just because the buyer changed.

```python
from living_wuxia.comb_deer import comb_deer, lift, FINE, DULL

c = comb_deer()
year = c.wilds.history("fans")[-1]
assert (year.formed, year.available(FINE), year.available(DULL)) == (9, 4, 3)
lift(c)
c.markets.buy("hao", "maker", "rival", 2, share="extra")
assert c.harvest.available("yan") + c.harvest.available("extra") == 6
assert c.markets.balance("maker") == 0
assert c.wilds.history("fans")[-1].available(DULL) == 3
```

A season records an observed yield once. Use `change` to move surviving pieces to another grade, or account for losses without creating a sale. A `gather` operation creates an actual local lot and removes the same quantity from the wild count. The collector must be at the site. A claim can be violated. Record who saw the cut, which rights the buyer accepted and how the herd responds. The journal preserves the origin and what the collector left behind.

If the site renews, settle the previous season's remaining grades and allow a full local renewal interval. A blocking disturbance can interrupt formation. Its resolution starts a fresh recovery interval if the disruption actually took effect. Another year passing does not establish another eighteen. Inspect the trunks, the rain, the route and how many deer actually returned.

```python
from living_wuxia.comb_deer import comb_deer, lift, YEAR, FINE, DULL

c = comb_deer()
lift(c)
w = c.wilds
w.change("fans", DULL, 3, reason="The lower valley's jewellers collect the last dull fans.")
c.advance(YEAR)
next_year = w.season("fans", FINE, 7, evidence="Seven dry fans on the surviving trunks.")
assert next_year.available(FINE) == 7 and len(w.history("fans")) == 3
```

If the resin trees are felled, use `cut(c)` to follow the meeting scent into the neighbouring valley. A new site needs a reason, a local history, a count and an answer from the people already using that ground. A farmer may prefer the deer to the new protection levy. A beast court may claim the right to keep the trees standing while agreeing to sell the fallen fans. Yan could offer a yearly share to whoever protects the meeting place. The best outcome for a lens maker might be refusing a profitable shipment this year.

### When a migration reaches a bridge

At Ice Ferry a child sees seventy feet. Thirty-five flightless cranes arrive as the spring freezes. The bridge can take twelve at once. An orchard gate can take forty if Snow agrees to open it. The route joins a winter market that expects twelve trays at eight copper apiece. A passing guard who wants a clear bridge and an orchard household that needs the full winter income are looking at the same arithmetic.

```python
from living_wuxia.orchard_bridge import orchard_bridge, open_yard

c = orchard_bridge()
assert c.atlas.plan("ford", "mill", actor="lead", load=35) is None
assert c.atlas.plan("ford", "mill", actor="lead", load=12)
open_yard(c)
assert c.harvest.balance("winter").discarded == 12
assert c.atlas.route("gate").duration == 6 and not c.atlas.conditions("bridge").closed
assert c.wilds.active("traders") == ("short",)
```

Opening the gate saves the bridge and costs the twelve trays. Ninety-six copper is their possible gross receipt. Whether any buyer had paid in advance matters. The newly uncovered path shortens the approach from ten minutes to six. A year later children may be walking that way to school. If a player wants to split the flock instead, find out whether the lead bird can be induced to pause, how a separated chick behaves and how fast the rear of the flight is arriving. A plan that works for twelve birds on an empty road can fail when thirty-five are pushing behind them.

Give a larger beast tide fronts with different motives. The first animals may have heard the cracking ice. The next group knows only that the leaders turned. A fishing beast may follow the wounded. An armed court bringing refugees could keep a deliberate distance to avoid alarming the villagers. When an adept diverts the path in a single blow, honour the force and follow its destination. The next district may send a delegation asking who laid a road across its winter gardens.


## XIII.14 · Two bright parasols

Give Fishhook a place to wait, a reason to strike and something it will abandon the hunt to protect. It has learned that a bright thing falling from a ferry can mean food. The pilot sees two coloured marks sliding together on the water. The people holding the parasols are standing quite still. Nobody needs to see a monster break the surface.

Before anyone rolls for a contest, identify which reflections are clear. A bright painted canopy tied at four corners presents a different problem from a parasol balanced on two fingers. What will move first? A passenger may release the handle, brace it against a rail, jump clear or call to the boatman. A capable cultivator could redirect the force and still send the canopy into the sail of the next boat. A hungry animal can be a serious danger to an ordinary ferry without being able to survive a duel on the bank.

```python
from living_wuxia.bright_parasols import bright_parasols, PARASOLS, pull

c = bright_parasols()
h = c.hunts
assert h.check("hook", "draw", PARASOLS).count == 2
assert c.reserves.get("hook", "pull").amount == 3
attack = pull(c)
assert len(attack.outcomes) == 2
assert c.reserves.get("hook", "pull").amount == 0
assert "bruised arm" in c.people.body("bride").conditions
assert len(c.known("bride", "impact")) == 1
```

A `Pursuit` belongs to a particular hunter. It names a sense, a cue, the number of distinct subjects, a reserve and its cost, the action, circumstances for withdrawal and any required anatomy or features of the site. A `Lure` identifies what presents the cue and the body carrying it. In this case the parasols move first. Resolve the hands and the boat from the established grip, wind and balance. The three measures of strength are one expenditure even if both parasols escape. Three is the available amount in this morning's history. A different animal, tide or recent meal may support another judgement.

An inspection commits nothing. An intervening gust can ruin a previously possible strike. The following passengers beat the water to break its surface. They have all chosen the same side of the boat.

```python
from living_wuxia.bright_parasols import bright_parasols, PARASOLS, roughen

c = bright_parasols()
c.hunts.check("hook", "draw", PARASOLS)
roughen(c)
assert c.atlas.environments("ford")["oars"].kind == "chop"
assert not c.hunts.strikes("hook")
assert c.reserves.get("hook", "pull").amount == 3
```

A person who can calm the waves faces an interesting choice. Calm water will steady the boat and restore the image. Fishhook has spent nothing. The pilot could close the parasols first, hang a cloth over the gunwale or offer a decoy. If the predator feeds, record its changed purpose. Mere passage of a minute need not bring it back for a second dramatic attack.

```python
from living_wuxia.bright_parasols import bright_parasols

c = bright_parasols()
c.hunts.track("hook", "reach", "resident", habits=("boats", "birds"), seeking=False,
              reason="Fishhook takes a gull below the far rail and drifts into the roots.")
assert not c.hunts.history("hook")[-1].seeking
assert c.hunts.living("reach", habit="boats", present=True) == {"hook"}
```

The learned habit still matters next season. A famous boatman may make a living using it. A tourist boat with a low dark roof, an extra hand on the tiller and a bright silk bird on a long outrigger may be able to show visitors the crossing of two reflections. Decide who takes the risk when a guest leans out with a new parasol. The pilots who have been asking the court to remove the animal may now have an opponent at their own table.

## XIII.16 · A navigator under someone else's sky

Begin with the narrowest property that survived a change. In the Lower Dark a lantern jaw can affect two moving reflections. An exceptional elder spends years following the interval between a star leaving one pool and appearing in another. What if an image could keep its position a little longer? What else, if anything, would survive with it?

| Development | What this particular discovery demonstrates | What would still need its own evidence |
|---|---|---|
| Natural pull | A pair of moving reflections can draw their sources sideways for a breath. | Acting on an unreflected target or keeping the effect after the surface breaks. |
| Inner Seed, realm five | The relationship between a light and its last position can persist within the seed. | A stable inside, space for a visitor or an inhabited sky. |
| Developed interior | Two surfaces hold distinguishable places and their tides can differ. | Which features survive sleep, how food is renewed and whether there is any route outside. |
| World Core Formation, realm eight | In this older beast the return of borrowed light regulates both tides under changes of load. | Which beings live below, whether the host knows them and how an inner navigator could reach an outer court. |

The last row describes a separate elder with an established history. Use the actual [realm achievements](../rules/phase-07.txt) and [Inner World requirements](../rules/phase-08.txt) for any player or NPC on this road. Keep the intermediate transformations. A shining eye, a strong pull or the death of a rival never substitutes for the missing achievements.

At Copper Needle Harbour the boats have been waiting through years of fixed constellations. The old creature has been resting. In the sky the Needle goes out first. Yin's chart predicts an inward turn. If the captain trusts a single observation too soon the whole floating fleet may be pinned against a harbour wall. If the captain waits too long, the winter nets will go out empty.

```python
from living_wuxia.turning_stars import turning_stars, inward_turn

c = turning_stars()
assert c.progression.get("old").rank == 8
assert inward_turn(c).success
assert c.reading("undersky") == 60 and c.reading("dark") == 5
assert c.known("examiner", "eye") and not c.known("old", "sky")
assert c.interiors.get("undersky").host == "old"
```

A successful forecast gives the navigator evidence for another trial. It tells the host nothing about an observatory. Lan, the examiner outside, can recognise an enduring world without seeing a single house. The court has two buyers for the eye. One could be paying to save a city that lies in another predator's path. Let the people involved find a means of contact before anyone receives a full account of the lives on the other side.

### A festival in the fixed years

At the beginning of every fixed year, families of Copper Needle carry small mirrors onto the roofs. Each mirror must catch a different star. A marriage can be delayed for months because the two houses have always shown two particular lights at their joint feast. A poor family with an unobstructed roof may lend its table to half the harbour. When the lights move, an old engagement can suddenly become possible and a long reliable anchorage can become dangerous on the very same evening.

A maker of silver spoons notices that every borrowed star goes out a fraction earlier in a concave surface. The captain wants to buy the entire breakfast service. The grandmother who owns it agrees to lend one spoon if the captain brings her youngest home before the wedding. This can become a craft trial, an apprenticeship in navigation, a rescue or a dispute about the family right to the discovery. A good answer may turn the fleet in time. If the elder later chooses a different hunting ground, let the people of Copper Needle adapt to a new sky.

An inner delegation that does find a route out can ask the court to spare the host. Ask who speaks for the ferry families. An agreement to move the beast might save the houses outside and destroy the tide calendar inside. Evacuation needs actual time, gate capacity, refuge and a way to convince people who have never seen a jaw. No discovery about one population cancels the claims of the other.

## XIII.17 · The hunt that paid and the ferry that remained dangerous

The autumn tally has five outlines. Two arrive with the moths and three stay under the ice. The public notice promises eighty copper for any jaw taken in the reach. The private record identifies the boat hunter. A party after the bounty can follow the most accessible visitor, provide honest proof and return with exactly what the court asked for.

```python
from living_wuxia.five_outlines import five_outlines, take_visitor

c = five_outlines()
h = c.hunts
assert len(h.living("reach", species="jaw", maturity="adult")) == 5
take_visitor(c)
h.pay("levy", "thread", judgement="Court verifies the white beads.")
assert c.markets.balance("hunter") == 80
assert c.markets.balance("court") == 320
assert len(h.living("reach")) == 4
assert len(h.living("reach", tenure="resident")) == 3
assert h.living("reach", habit="boats", present=True) == {"hook"}
assert len(c.known("pilot", "outlines")) == 5
```

The pilot's five old sightings remain true observations. Four identified adults survive. If Basket departs before winter, three remain physically present. Sleeping residents can still be part of a winter count. The living register tracks the individuals the keeper has actually entered. It makes no claim about an unseen sixth animal. Avoid adding those individuals to a census that already includes them.

```python
from living_wuxia.five_outlines import five_outlines, take_visitor

c = five_outlines()
take_visitor(c)
c.atlas.locate("basket", "sound", reason="The autumn moths have gone.")
c.people.set_state("dice", "dormant", reason="Ice covers the quiet end of the reach.")
assert len(c.hunts.living("reach")) == 4
assert c.hunts.living("reach", present=True) == {"dice", "ox", "hook"}
assert c.hunts.living("reach", tenure="visitor") == {"basket"}
```

When the district commissions a second hunt, the parties can name an individual or require a particular tenure. Decide how the hunter would recognise the distinction. The court cannot fairly expect a party to match a private identifier. Peng could show the hooked return of Fishhook's left outline or agree to witness the crossing. A reward for safer crossings might instead pay a roof maker or a pilot's cooperative. Give that offer a measurable period and a way of checking safety during weather that would normally bring the hunter close.

### A plate under the slipway

Resolve the encounter and any defence or soul continuation first. Use `people.set_state` for an ordinary ended life and `souls.die` for a tracked soul. At that event account for the physical evidence. A hunter present can collect immediately, or the keeper can leave identifiable remains with their condition, claims and any local expiry. Later recovery still needs someone on the spot. A plate can go missing in a flood or be reclaimed by kin through `hunts.lose`. Neither outcome permits a duplicate claim.

```python
from living_wuxia import Chronicle
from living_wuxia.five_outlines import five_outlines

c = five_outlines()
c.people.set_state("thread", "ended", reason="The resolved hunt ends below the slipway.")
c.hunts.leave("thread", condition="A ring of white beads under the lowest stair.",
              claims="Return the eyes to the brood.", life=60)
c.advance(55)
c = Chronicle.loads(c.dumps())
c.hunts.collect("thread", "hunter", evidence="Low water reveals the white beads.")
c.hunts.pay("levy", "thread", judgement="The clerk compares the plate with Peng's sketch.")
assert c.hunts.trophy("thread").paid == 55
assert c.hunts.remains("thread").claims == "Return the eyes to the brood."
```

The receipt settles that proof once. Payment uses real funds. The proof gives no automatic title to a core, a living fragment, a dependent brood or an inhabited eye. If the remains include a separate treasure, determine what actually survived and who controls it. Carry the surviving quantity into the relevant harvest, market or creation record once. If the core continues to speak, listen to what it wants before assuming that anyone has decided its future.

## Returning to an existing campaign

A Phase XII apprentice can have learned to read an antler before encountering the stag whose voice it carries. Let the earlier evidence stand. The living animal may know an entirely different call. The following adds an individual to an existing history without awarding the apprentice another lesson.

```python
from living_wuxia import Beast, Body, Chronicle, Person, Species
from living_wuxia.cast_antler import cast_antler, make_contact

c = cast_antler()
make_contact(c)
old = c.dumps()
c = Chronicle.loads(old)
assert c.dumps() == old
c.people.add_person("stag", Person("Seven Returns"),
                    Body("White stag", senses=("hearing",)), place="smithy")
c.beasts.describe("white", Species(
    "White stag", "Grey lichen", "A voice through bone", "Bound over ditches",
    "Kneel in tall grass", "A calf learns its mother's call",
    "Answer the keeper at evening", "The cast tine can carry a returning note."))
c.beasts.identify("stag", Beast(
    "white", "Adult", "Counts echoes", "Careful with strangers",
    "Tian raised the stag beside a forge.", "Find the herd", "The first hammer blow"))
resumed = Chronicle.loads(c.dumps())
assert resumed.training.get("harness").spent == 15
assert resumed.professions.history("apprentice", "read cast antler")[-1].mode == "assisted"
assert not resumed.known("stag", "fork")
```

The journal keeps the minimum format the recorded history needs. A new beast, trace, wild habitat, companion or hunt event brings the journal to `lw-13`. Keep that private history outside the public repository. Narrate the observations available to the person in the scene. Private causes, unspoken affection, hidden court offers and the actual number of hunters belong to the keeper.

For a campaign review, return after one season to a person who depended on the place, an animal that had somewhere else to go and a practice that people developed in response to danger. See whether each could have changed without the player. A court can keep paying bounties after the pilots discover a cheaper solution. A family can still forbid bright parasols a generation after the hunter dies. Peng might by then be painting the undersides of festival boats with splendid, wholly imaginary teeth.
