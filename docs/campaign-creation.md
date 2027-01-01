# Package XV · Begin a campaign

The river used to run under the market bell. The channel shifted four centuries ago. Today the fishmongers hang scales from the mooring rings. A cup of unglazed clay will hum just before the tide turns. Children at the spring fair compete to silence one with a fingertip.

On the first morning of spring, the bank has given way at Pear Weir. Two people spent the night packing mud against the breach. In town, a baker is lifting the lid off her first steamer.

## Choose how to begin

All three paths create an ordinary [Chronicle](../living_wuxia/chronicle.py). They use [Tern Harbour](../living_wuxia/reed_harbour.py) on the Reed Sky. This first district covers human residents aged 12 through 60 in three working households. These are local limits for one sampled population. The wider engine still supports other ages, peoples, worlds and the full twenty realms.

### Draw a complete life

```sh
python3 -m living_wuxia --new --save surprise.json
python3 -m living_wuxia --resume surprise.json --record narrow
python3 -m living_wuxia --resume surprise.json --recall history
```

The game stops on an actual line of dialogue at 06:20. Add `--brief` to skip the introductory paragraphs. The character can recall the district's history and a family custom later. No time passes when inspecting a save.

### Supply a concept

Tell the GM who you want to be. The GM records the words privately with `--concept` and translates every binding detail into a `--choose` pair. The free-text memo alone does not constrain a draw. Where a requested history lies outside the local roll, use the [general life tools](life-guide.md) to build a fitting setting.

```sh
python3 -m living_wuxia --new --concept "An untrained fisher's daughter who wants to see the capital" --choose household ferry --choose name "Huo Yun" --choose address "Little Cloud" --choose age 15 --choose gender Female --choose training untrained --choose ambition "See the capital" --choose coins 3 --save net.json
python3 -m living_wuxia --resume net.json --record classic
python3 -m living_wuxia --speak net.json --say "Hold the net still. How big is the hole?" --save reply.json
python3 -m living_wuxia --resume reply.json --recall morning
```

The reply reaches the person who actually addressed Yun. Hearing the same words from somebody else does not transfer that right. The engine checks the original receipt, both bodies, place, hearing and time. Only the spoken line is shared. The GM still voices the other people in the scene. For a formal invitation, use [the proposal and reply commands](player-replies.md).

### Make decisions in stages

```sh
python3 -m living_wuxia --create --choose name "Lin Yu" --choose age 32 --save sketch.json
python3 -m living_wuxia --create sketch.json --draw household --choose training teacher --save household.json
python3 -m living_wuxia --create household.json --fill --save review.json
python3 -m living_wuxia --create review.json --reroll household --reason "The player asked for one new household draw." --fill --save revised.json
python3 -m living_wuxia --create revised.json --enter --save first-day.json
python3 -m living_wuxia --resume first-day.json --record narrow
```

Omit the fourth command to keep the first household and enter from `review.json`. Inspect a private draft with `--create FILE`. Use `--draw FIELD` for one field or `--fill` to settle the remaining details for review. `--enter` fills anything left open and starts play. All writes use fresh paths. Keep the original save for a different branch. A played campaign cannot be reloaded as a draft.

## The spring roll

The keeper states the sample before selecting any gifts. Of the 240 residents on this roll, each falls under one primary trade even when they work in two places. A selected person already belongs to the population. Creating the character does not add another resident to the count.

| Household and tickets | Home | Walk to Bell Market | First concern | Personal copper draws |
| --- | --- | --- | --- | --- |
| `ferry` · 1–144 | Net Loft | 4 minutes | A silver carp is caught on the roof above the neighbour's chimney. | 0, 3 or 6 |
| `kiln` · 145–216 | Swallow Kiln | 7 minutes | Twelve painted cups have grown an extra swallow. | 1, 4 or 8 |
| `clinic` · 217–240 | Rain Cup Dispensary | 5 minutes | A sparrow is imitating a receipt. Another voice comes from the cash drawer. | 2, 5 or 9 |

The local census anchors the first draw. Age bins, typical jobs, sleep, prior lessons and the composition of the three households are authored assumptions for this district. The working age draw assigns three tickets per year through 24, two from 25 through 44, and one from 45 through 60. A fixed history restricts eligible ages. Other scenarios can use their own population, dates and assignments.

| Fields | Effect |
| --- | --- |
| `name`, `address`, `age`, `gender`, `appearance`, `birthplace` | Register a person, a body and the age reached before the first instant of play. A generated form of address depends on the name. |
| `personality`, `voice`, optional `ambition` | Record the starting impression and any wishes supplied by the player. The player chooses how to respond, who to trust and what to pursue. |
| `household`, `status`, `work`, `coins` | Set home, standing, known work and actual spending money. Fix the household first when specifying a local trade or status. |
| `education`, `health` | Record what the character has learned and the effect of last night's sleep on today's starting stamina. |
| `training` | Establish attained capability, prior instruction, the current exercise and any history of teaching. |
| `root`, `quality`, `weapon` | Private affinity, grade and ease with a weapon's movement. There are 29 affinity choices including three combinations and all ten standard grades. |
| `potential`, `talent`, `comprehension`, `combat`, `profession_potential`, `weapon_potential`, `dao`, `leadership`, `beast` | Nine separate judgements with conditions for reassessment. A weapon affinity does not grant ownership of a weapon. |

The keeper can inspect choices with `draft.options(field)`. Select an age before drawing training and a household before drawing trade details. Ordinary draws use one uniform integer across the positive weights recorded in [Lives](../living_wuxia/lives.py). `--seed` reproduces the first draw for each field independently. The journal records actual tickets, so loading a save never needs its seed. An authorised reroll gets a fresh ticket unless the keeper supplies one directly in Python. A repeated result is possible.

### Change one cause

```python
from living_wuxia import CharacterDraft

d = CharacterDraft(concept="An ordinary harbour upbringing.", choices={"name": "An"})
d.fill(seed="silver", tickets={"household": 1})
d = CharacterDraft.loads(d.dumps())
before = d.facts()
roll = d.reroll("household", reason="One replacement requested before play.", ticket=237)
assert set(roll.invalidated) == {"work", "status", "coins"}
assert d.facts()["quality"] == before["quality"]
assert d.facts()["name"] == "An"
d.fill(seed="silver")
print(d.preview())
c = d.start()
assert c.atlas.position("player") == "clinic"
```

An age change reopens a drawn training history. A changed name reopens a drawn household address. Supplied facts remain fixed. A new age must still fit a fixed teaching history. The audit trail retains old results and reasons. Use `draft.preview()` for the player. Keep `facts()`, `history()`, raw journals and private plans with the GM.

### A special request for this person alone

```python
from living_wuxia import CharacterDraft, Chronicle

d = CharacterDraft(choices={"household": "kiln", "training": "untrained", "age": 15})
d.draw("quality", weights={"Common": 8, "Good": 2}, ticket=9,
       basis="The player asked for this specific draw for the new character.")
c = d.fill(seed="swallow").start()
assert c.roots.root("player").grade == "Good"
assert c.progression.get("player").rank == 0
assert not c.roots.history("cousin")
assert "Untested" in c.lives.panel("player")
assert Chronicle.loads(c.dumps()).dumps() == c.dumps()
```

The personal weighting replaces the bins for that one draw. The default grade and nine aptitude tables use [Scale V](../rules/scale-05.txt) as a local estimate. Other residents keep their own circumstances. A [root examination](../living_wuxia/roots.py) requires a separate decision and disclosure. A keeper can later revise an appraisal on evidence. Earlier testimony and the original draw stay in history.

## What carries into play

| Training history | Established ability | First exercise |
| --- | --- | --- |
| `untrained` | No cultivation lessons, rank zero | Carry a familiar load steadily around a corner. |
| `initiate` | Experience with Reed Balance under guidance, rank zero | Work towards a stable independent movement. |
| `practitioner` | Body Tempering, demonstrated footing | Return a pulse through the heel while turning. |
| `teacher` | Meridian Opening, two usable channels and a former student | Attempt to retain a current through rest. |

The teaching history needs at least thirty years on this roll. Fan Zhi left class for work at the market weighhouse. She remembers a correction from her teacher. Her opinion and present work belong to her. A teacher can use the existing channel system to circulate at a real stamina cost. Nothing in creation grants a breakthrough on the next exercise.

Morning stamina capacity is 12, 13, 16 or 18 in the order above. A disturbed night costs two points and moving bedding above the water costs four. The initial walking allowance is five minutes per available point. The GM sets actual pace costs on a timed step. The family recognises the player, their aunt and a cousin. The player has the right to use a bench, two pieces of personal kit and one wrapped portion of breakfast. The aunt owns the household tool. The cousin has it on loan until noon. Each right has its own record.

### Turn the first morning into a journey

The following independent example continues through [Package XIV](free-form-turns.md). The GM judges that three minutes of even steps are compatible with the walk. The player specifies both items to carry. Goods left behind remain there.

```python
from living_wuxia import Buy, Clause, Pace, Step, Travel, TurnAttempt, TurnPractice, new_campaign

c = new_campaign(choices={"name": "Huo Yun", "age": 15, "household": "ferry",
                          "training": "untrained", "coins": 3}, seed="silver")
c.turns.respond("reply", "I'll ask the net sellers. Please mind the chimney.")
drill = TurnPractice("foundation", "even steps", 3, "Dry boards along the covered lane.")
walk = Travel("ferry-market", carry=(("kit", 2), ("breakfast", 1)), practice=drill,
              basis="The covered lane has a broad clear stretch.")
words = "Practise on my way to market, buy a bun and watch the tide for half an hour."
c.turns.plan("tide", "player", words, (
    Step(Clause("act", "Walk to market."), walk, location="Bell Market",
         paces=(Pace("player", "stamina", 5, draw=1),)),
    Step(Clause("act", "Buy a sesame bun."), Buy("bun-stall", "su", "buns", 1, 2)),
    Step(Clause("act", "Watch the river."), TurnAttempt(
        "Wait on a dry step", "The tide reaches the lowest ring.",
        basis="The steps are open."), duration=30),
), limits="Spend two copper. Stop for a new decision.")
print(c.turns.play("tide").render())
assert c.markets.balance("player") == 1
assert c.training.get("foundation").spent == 3
assert c.training.history("home-craft")
assert c.atlas.position("wei") == "weir"
assert c.harvest.available("turn/tide/1/cargo/1") == 2
```

At 06:29 the cousin has an opportunity to try a piece of work for the spring fair. At 06:32 Wei Jin intends to buy two buns from Su Lan. If the report still holds and there are buns to buy, Wei can carry them to Pear Weir by 06:50. A correction, an empty steamer or a closed bank path changes the outcome. The player does not automatically know what happened elsewhere.

## Continuity

The player can inspect the original scene, purse, local time, personal recollections and both existing panel styles. The panel updates the resident's age, stamina, attainment and recorded exercise progress. Dated household accounts preserve what was known at the opening. The keeper can replace a pinned observation when new evidence arrives.

Drafts are ordinary pre-play journals. The creation loader rebuilds the district, declared weights and ordered decisions and checks the results before reopening one. A finished `lw-40` campaign uses the existing [archive and handover system](archive-guide.md) with the full Scale IX rule edition. Registration preserves years lived before play. The opening cross-check covers initial identity, location, funds, stamina, rank, roots, aptitudes and course IDs. Later changes use the existing domain records. An old campaign resumes from its own last scene without a new draw.
