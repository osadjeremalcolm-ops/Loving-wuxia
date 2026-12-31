# The fox who bowed twice

An optional keeper’s trial for Scale Reference I. Give the company the opening at the theatre. Keep the rest for questions, journeys and consequences. The play can go on without a visitor.

## A matinee on the Long Loom

In a courtyard on the Reed Sky, a little leather fox bows to its bride. Its head stays down. Its tail rises slowly until it points straight at the magistrate.

The front bench wants to see that again.

Behind the screen, Auntie Lu is laughing too hard to get the rod back through the shoulder. Her apprentice Jian has just returned from a rehearsal in a place the players call Apricot Heaven. He swears he fixed the shoulder there. A seller of medicinal bark has brought a complaint from another world, the Hollow Drum. Somebody has been performing Lu’s wedding scene there without the musicians.

Lu wants a working fox by the second act. Jian wants her to see the repair before she cuts it out. The bark seller wants to learn the part of the disappointed groom. He has been putting on the voice all morning.

## What the keeper knows

Apricot Heaven and the Hollow Drum are two names for one independent world in the Reed Sky’s cluster. A cultivator once grew it inside a stone fruit. Its people kept the spring rains and the long dry winter through the founder’s death, centuries after release. Three families still tend the tree on the Reed Sky where the first door appeared. They own the orchard. The theatre across the boundary chooses its own company.

The players arrive among flowering branches high on the inner curve of the hollow world. The bark merchants enter through a different door at the foot of the trunk. Each has a route home of its own. A covered stair joins the two landings. Between them hangs a thin, habitable fold called the Gallery. The tree inside the hollow world feeds it a strip of shadow from dawn to dusk. When the strip narrows, the Gallery loses its outer rows. Ushers move the benches in before they move the audience.

The Gallery is a dependent realm. The doors, the two names and the Gallery together account for one independent neighbour of the Reed Sky. A second independent world becomes relevant only if someone follows the performance farther.

## Take a needle through the door

If someone examines the fox, the new stitches are sound. Roll the leather between finger and thumb. A hard ridge runs down one side of the joint. Lu can tell by touch which face of the hide lay against the animal. Jian pieced the shoulder from scraps with the grain running in opposite directions.

In the Gallery a shadow bears the weight of the thing that casts it. The little animal can stand on the shadow of its own forepaws. Under that load the shoulder sits square. Back in the courtyard the twisted strips pull it crooked. An expert might sustain the pose with qi. Lu can cut a matching strip from a worn drumhead and fit a loose washer so a child can play the fox on either stage. The drummer wants a new skin before he gives up the old one.

If the company follows Jian, a demonstration takes a few minutes. If they stay, he can bring back a strip of leather with a charcoal mark showing how far the joint turns. Someone has to decide whether the accidental salute belongs in the play.

## Two invitations

At noon on the Reed Sky both landing bells read eight in the morning. Three minutes pass in the hollow world for each minute in the courtyard. The Gallery keeps the same hours as the landings.

A party leaving at noon spends four courtyard minutes crossing. They arrive above at 08:12. Walking the full stair takes thirty local minutes, bringing them to the lower landing at 08:42, or 12:14 at home. The bark merchants’ return passage admits travellers from 08:45 until just before 08:51. Transit takes two courtyard minutes. Enter at 08:45 and arrive home at 12:17. Miss that opening and the next is tomorrow by the merchants’ calendar. The upper passage only admits travellers coming in today.

Matching bells alone prove little. On the stair, a visitor can follow the scar of a lightning strike down a single living trunk, pass the Gallery and come out beside the bark seller’s rehearsal room. Ask a descending musician which world lies below. She may think the question concerns the cellar.

## Where the music went

The local children have been copying a silent performance from the Gallery ceiling. During rehearsal an old pair of polished bronze leaves carried the silhouettes to a theatre in another cluster of the same Star Sea. Its stagehand turned the receiving leaf towards a practice screen. A second pair carries the image of that screen back to the Gallery ceiling. Both pairs transmit only flat outlines. A moving shape comes back six Gallery heartbeats later. A shadow traced on the ceiling has none of the weight it carried on the stage.

The distant stagehand has been teaching a nephew to work the fox. The first bow is Jian’s. The second, always a little late, is the boy’s. A sleeve crosses the light between bows. Its embroidered cuffs are the only part of the distant theatre the children have seen.

The keeper can establish the far address from the history of the bronze leaves. The players can test for a second performer by pausing in an awkward pose or holding up a question in cut paper. A reply requires someone present who understands the script and wishes to answer. A copied gesture alone cannot tell them how far it travelled.

Lu may welcome a new pupil. Her musicians may ask for a share of the distant receipts. The distant theatre gives free lessons and sells hot pears at the interval. Its owner can offer the recipe. Covering the outgoing leaf ends the live lesson. By then three children at the lower landing know how to make the fox bow twice.

## Run the crossing in the engine

Start with a fresh filename under the private saves directory. The scale command shows the keeper's reference figures. The opening and the resumed scene both use the visitor's perspective.

```sh
mkdir -p saves
python3 -m living_wuxia --cosmos scale
python3 -m living_wuxia --cosmos fox --save saves/puppet.json
python3 -m living_wuxia --resume saves/puppet.json
python3 -m living_wuxia --resume saves/puppet.json --recall performance
```

The following Python example takes a route the player has chosen. Each step can also stand on its own. Inspect the shoulder with `inspect_fox(c)` at the opening to spend a minute beside Jian instead.

```python
from living_wuxia import Chronicle
from living_wuxia.fox_stage import depart, descend, enter, fox_stage, inspect_fox

c = fox_stage()
assert c.cosmos.worlds_named("Apricot Heaven") == ("hollow",)
assert c.cosmos.report().subsidiary == ("gallery",)
assert c.cosmos.shared("gallery", "far") == "Star Sea"
assert c.cosmos.crossings("gallery", "far", mode="signal")[0][0] == "leaf"
assert not c.cosmos.crossings("gallery", "far", mode="body")
assert enter(c).clock == "08:12"
c = Chronicle.loads(c.dumps())
assert descend(c).clock == "08:42"
assert depart(c).clock == "12:17"
assert c.people.experience("visitor").elapsed == 43
```

The traveller experiences four minutes on the outward crossing, thirty on the stair, three waiting and six on the return. The origin clock applies during transit. Delaying the return past admission may leave a visitor in the market until the next day. The helper refuses to make that decision for them.

## What travels with a world

Use the established world key when changing a classification, support or address. `c.cosmos.revise` takes the complete new profile and one destination, either a cluster or a supporting parent. Write a reason for the change. The dated history keeps the old profile. A child follows the address of its supporting parent without changing its own clock. To change the rate as well, resolve the cause separately through the chronicle.

A release through `c.interiors.release` ends custody. When the world can actually continue and it joins a neighbourhood, record the independent placement there. Retain the previous dependency in its history. A self-sustaining world may still choose to import tea. Once a world is destroyed, its addresses remain available for research. Dependants that lost essential support need a new source before their crossings work again. Existing bodies, obligations and surviving stores need individual rulings.

A keeper can search the complete chart. A character can only act on information they have. Two names may belong to the same world and copying the same mistake into three guidebooks still gives one source. Record testimony with the existing accounts and give a player only the relevant scene.

## Review in play

- For depth, count elapsed time once for the visitor, the two landings and the audience. Test a missed departure and an interruption separately.
- For originality, try an ordinary repair and a demonstration in the Gallery. Each can teach the company something different. Preserve the accidental joke if the players want it.
- For balance, try carrying a living person through the bronze leaves. A silhouette may pass. A body needs an established means of crossing. Neither the distant theatre nor its audience owes a visitor an explanation.

The full [Scale I reference](../rules/scale-01.txt) includes the ten world classes, ranges and examples. For the underlying principles see [Phase I](../rules/phase-01.txt), [Inner Worlds](../rules/phase-08.txt), [arts and laws](../rules/phase-09.txt) and [the private archive](archive-guide.md).
