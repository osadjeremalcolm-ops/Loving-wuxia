# Package XVI · Universal origins and starting worlds

In the Eel Crown, two leaf bridges stand on end for a funeral boat. A household at Half-Tide Court has just heard that storm grit tore the screens protecting the nursery. Across the water, a stall keeper has four screens left. Who gets there first depends on the route, the load and what the player chooses to do.

Each opening begins at 06:20 on the first day of spring in 51 OF. The engine builds one inhabited district in the existing [Reed Sky](../rules/scale-02.txt). The six districts are playable examples of the societies described in [Phase III](../rules/phase-03.txt). The GM can develop the rest of the world as travel and contact bring it into play.

## Choose a life

```sh
python3 -m living_wuxia --origins
python3 -m living_wuxia --new --origin sky --seed lantern --save surprise.json
python3 -m living_wuxia --new --origin grove --form sapling --standing wild --choose age 172 --choose training teacher --save grove.json
python3 -m living_wuxia --resume grove.json --record narrow
python3 -m living_wuxia --speak grove.json --say "When did anyone last hear the eastern roots?" --save roots.json
python3 -m living_wuxia --resume roots.json --recall morning
```

For a character still under discussion, keep a private draft. This example fixes a merchant family and a fox, asks for a district, and then gives the character a name. Review the filled draft before entering play.

```sh
python3 -m living_wuxia --create --origin sky --form fox --standing merchant --draw origin --seed silk --save first.json
python3 -m living_wuxia --create first.json --choose name "Small Pear" --fill --seed silk --save review.json
python3 -m living_wuxia --create review.json --enter --save market.json
python3 -m living_wuxia --resume market.json --recall request
```

`--origin` takes a district key or `sky` for a wider draw. `--form` supplies the `people` field. `--standing` supplies the household's social position. Use `--choose` for other details. A private `--concept` is a memo for the keeper. Translate the player's binding choices into fields. Use `--brief` at entry to start with the immediate concern. Earlier history remains available through `--recall history`.

The [Tern Harbour opening](campaign-creation.md) remains the default with its own households, health, training and seed sequence. Use `--origin tern` to select it explicitly. Its draft and save commands are unchanged. A regional draft can select a district later. Its population cannot be switched to the harbour midway through creation.

## Places, movement and time

| Key | District and region | Forms on this roll | Public way, clear or delayed | Light shortcut |
| --- | --- | --- | --- | --- |
| `quince` | Bitter Quince, Long Loom | human, fox, crane | 6 or 11 min | Fox on the orchard wall, 3 min |
| `basin` | Seven Wells, Long Loom | human, fox, crane | 9 or 15 min | Crane above the salt gullies, 4 min |
| `crown` | Eel Crown, Orchard Sea | human, eel | 8 or 15 min | Eel through the flooded arch, 4 min |
| `roof` | Red Roof, Ember Stair | human, ember, sapling | 7 or 12 min | Ember through a flue, 3 min |
| `tables` | High Nest Republic, Crane Tables | human, crane, ember | 10 or 14 min | Crane across the rim, 5 min |
| `grove` | Grove That Walks, Rain Mirror | human, sapling, eel | 8 or 14 min | Sapling up the bank, 4 min |

The two public routes are `home-market` and `market-home`. The `morning` draw sets `clear` or `delayed` with weights three to one, in both directions. The one-way `shortcut` checks the travelling body's current capability and takes at most three units including the traveller. An eel can take both pieces of kit or the breakfast and one piece. Carrying everything rules out the arch. Clothes, names and ancestry alone confer no route permissions.

Each household speaks the local language. Its sworn kin can have different forms. The annual festival, dated local history, route reports and the night watch's report are distinct records. To inspect what the player knows, use `--recall custom`, `--recall history`, `--recall road` and `--recall request`. A report can become stale.

## Household standing

| Standing | What the player can do | What another person controls |
| --- | --- | --- |
| `common` | Use the repair bench and borrow the local tool until noon | The elder owns the tool and can require its return. |
| `merchant` | Use the scales and sell a personally owned sample | The elder holds the partnership purse. |
| `noble` | Consult the family register and help identify missing names | The elder owns the seal. The branch owes two flasks of oil to the sworn sibling. |
| `sect` | Use the practice bell and try for one disciple place | The lodge checks an alarm and an all-clear before an offer. The player can decline. |
| `wild` | Use the drying racks and take three extra portions on the trail | The camp keeps separate stores and a shared treasury. |

The player begins with two pieces of `kit` and a `breakfast` suited to their form. The personal copper balance is independent of the shared purse. The character can know how to work a trade without holding authority over anyone. Every opening includes one elder and one sworn sibling. No response, promise, appointment, inspection or expenditure is made on the player's behalf.

## Form and cultivation

| Form | Starting ages | Earliest teacher | Earliest adept | Travel minutes per initial stamina point |
| --- | --- | --- | --- | --- |
| Human | 12–80 | 30 | 24 | 6 |
| Speaking fox | 12–160 | 32 | 26 | 5 |
| High Nest crane | 14–220 | 36 | 30 | 4 |
| River eel | 12–125 | 30 | 24 | 3 |
| Travelling ember | 15–180 | 34 | 28 | 4 |
| Walking sapling | 16–260 | 40 | 34 | 3 |

Age counts years of independent life. These are the ages represented in the local spring rolls. They leave the existing longevity and breakthrough rules intact. A crane needs room to spread its wings, a travelling ember needs dry fuel and a sapling needs time to take root. The GM uses the needs and senses recorded on the body when judging a situation. The engine enforces travel tags, carrying limits, supplies, walking allowances and costs specified on a turn.

Second Chime teaches balance by leaving the second beat silent. A fox steadies a forepaw. An ember steadies the tip of its flame. A teacher can demonstrate the return of a pulse, while an adept can retain a current through rest. These are different histories of instruction.

| Training | Attainment | Stamina | Further evidence |
| --- | --- | --- | --- |
| `untrained` | Before Body Tempering | 12 | The first exercise is still open. |
| `initiate` | Before Body Tempering | 13 | Guided work with a bowl and a steady beat. |
| `practitioner` | Body Tempering | 16 | Independent balance through a missed beat. |
| `teacher` | Meridian Opening | 18 | A former pupil at market and a working channel circuit paid from stamina. |
| `adept` | Qi Gathering | 18 | A circuit supplied by two points of qi in a three-point reserve. |

Ordinary starts favour limited prior instruction. Once eligible, teachers occupy 40 tickets and adepts occupy three in a local training draw of 10,000. Any history may be chosen directly when the age supports it. A sect address grants no rank. The player decides whether to practise, seek a teacher, offer lessons or do something unrelated.

```python
from living_wuxia import Chronicle, Current, new_campaign

c = new_campaign(origin="roof", choices=dict(people="ember", standing="sect",
                 age=29, training="adept"), seed="spark")
pulse = (Current(("chime-out", "chime-return"), 1),)
c.channels.use("player", pulse, reason="Hold the flame steady through one missed beat.")
c = Chronicle.loads(c.dumps())
assert c.reserves.get("player", "qi").amount == 1
assert "1/3" in c.lives.panel("player", fields=("Qi",))
assert c.reserves.get("player", "stamina").amount == 18
```

## Review the draw

The [spring rolls](../living_wuxia/origin_rolls.py) count 6,140 eligible residents across six districts. A person appears once, under one primary hearth. The rows are an authored sample of participating households. Their proportions apply only to these openings. They are independent of the planetary population shares.

The draw counts matching residents for district, form and standing. A fixed age or training history excludes forms that cannot support it. Age weights and training histories are local estimates applied after that eligibility check. Once a district is chosen, the engine preserves its complete sample in `spring-roll` with separate partitions for people, standing and the combination of the two. Only the people actually introduced in play need individual records.

You can fix `name`, `address`, `gender`, `appearance`, `birthplace`, `personality`, `voice`, `household`, `education`, `work` and `ambition` in the player's own words. Supply `work` as an activity such as “splicing tide ropes”. A custom household name leaves its rights under the chosen standing. The generated first impression leaves future conduct to the player. Set `coins` as a nonnegative whole number when the concept specifies personal money.

```python
from living_wuxia import CharacterDraft, OriginDraft

d = OriginDraft()
d.draw("origin", ticket=1)
d.choose("people", "fox")
d.choose("name", "Red Willow")
d.fill(seed="frost")
assert d.reroll_ranges("origin") == (("quince", 1, 400), ("basin", 1101, 1220))
d.reroll("origin", reason="The player wants to try the riding wards.", ticket=1101)
assert d.facts()["name"] == "Red Willow"
assert "work" in d.remaining()
d = CharacterDraft.loads(d.dumps())
d.fill(seed="frost")
print(d.preview())
c = d.start()
assert c.atlas.place("district").name == "Seven Wells"
```

The original district tickets for Bitter Quince span 1 through 1,100. Fixing a fox afterwards leaves 400 available there and 120 at Seven Wells. The second interval still starts at 1,101. Rerolling a parent reopens only dependent draws if the answer changes. Fixed choices survive. A bad ticket leaves the draft unchanged. The seed controls filling, while an authorised reroll takes a fresh draw or a specified ticket. The keeper can inspect `options`, `history` and `reroll_ranges`. Show the player `preview()`.

[Personal weighting](campaign-creation.md) also works for the regional draw. Root affinity, grade, weapon ease and the nine aptitude estimates remain private. The opening record shows only what the character knows. A root examination and a change in actual attainment need their own events. Drafts and journals contain private information and should stay with the keeper.

## The first hour

The following section contains keeper information. At 06:29 the sworn sibling tries a piece of household work. At 06:32 a local worker intends to buy supplies. At 06:38 the noble elder can settle the lamp debt if the oil, authority and recipient are still available. Time moves only through authorised play.

| District | Finite stock and price per piece | Planned order | Habitat | Potential yield after successful repair |
| --- | --- | --- | --- | --- |
| Bitter Quince | 5 rolls of mulberry cloth at 2 copper | 3 | Glass bees | 5 clear comb wax after 3 days |
| Seven Wells | 6 willow hurdles at 3 copper | 4 | Copper rushes | 7 copper rush pith after 19 days |
| Eel Crown | 4 spun kelp screens at 2 copper | 2 | Lantern shrimp | 4 lantern shells after 2 days |
| Red Roof | 5 baskets of reed charcoal at 3 copper | 3 | Vermilion lichen | 3 vermilion scales after 8 hours |
| High Nest Republic | 7 reed wind mats at 2 copper | 4 | Cloud spiders | 4 fog silk after 1 day |
| Grove That Walks | 4 pads of wet moss at 2 copper | 3 | Thread fungus | 5 echo caps after 6 days |

The worker checks the report and the stock when the purchase comes due. A changed report or shortage may lead to a smaller personal purchase. A complete order still needs a journey, an inspection and work at the damaged site. The repair consumes the supplies. A later yield remains finite and subject to the keepers' claims.

This [free-form turn](free-form-turns.md) takes the arch. The merchant arrives at 06:24 with enough money to buy all four screens. The household equipment stays at home.

```python
from living_wuxia import Buy, Clause, Step, Travel, TurnAttempt, new_campaign

c = new_campaign(origin="crown", seed=73, choices=dict(
    people="eel", standing="merchant", coins=8, morning="delayed"))
c.turns.plan("screens", "player", "Swim to the market and buy four screens.", (
    Step(Clause("act", "Swim through the arch."), Travel("shortcut"), location="Floating Steps"),
    Step(Clause("act", "Buy four."), Buy("stall", "vendor", "stock", 4, 8)),
), limits="At most eight copper.")
print(c.turns.play("screens").render())
assert c.now == 4 and c.markets.balance("player") == 0
c.turns.plan("watch", "player", "Wait here for an hour.", (
    Step(Clause("act", "Wait."), TurnAttempt("Watch", "The bell rings.",
         basis="A free seat on the steps."), duration=60),
), limits="Stay at the market.")
c.turns.play("watch")
assert c.atlas.position("carrier") == "market"
assert c.wilds.active("habitat") == ("damage",)
```

Taking `home-market` instead reaches the steps at 06:35. The lock keeper can buy two screens before then. A request for four stops at the stall and the engine waits for a decision. The traveller can walk away by cancelling the remaining order with `c.turns.cancel("screens", reason="Decline the smaller quantity.")`. The time already spent travelling remains spent. The lock keeper can take the purchase to the nursery and begin the repair without the player.

## Continuity

[Creation](../living_wuxia/origins.py) uses the ordinary life journal, [regional map](../living_wuxia/origin_regions.py), [household](../living_wuxia/origin_houses.py) and [body and training](../living_wuxia/origin_peoples.py) services. Entry builds the selected place and its inhabitants on a working copy. A failed entry leaves the draft available for review. After entry continue the campaign through its saved Chronicle, including the usual archive and handover tools. `CharacterDraft.loads` accepts unfinished creation records and rejects a campaign that has already started.
