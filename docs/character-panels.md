# Package XXIII · Character panels and gameplay presentation

How much can I spend at the next stall? Is the hook mine to sell? How much of the climb remains? Each question has a short view into the active chronicle. Open a panel whenever play has stopped. Reading it spends no time, takes no action and makes no new discovery.

## At Birch Station

Run these commands from the repository root with fresh filenames. Qiu has just bought three Camellia pills. Chen asks to copy the footwork while the guard drill is still in progress.

```sh
python3 -m living_wuxia --pine-pass --save station.json
python3 -m living_wuxia --resume station.json --panel overview --width 32
python3 -m living_wuxia --resume station.json --panel quests
python3 -m living_wuxia --remember station.json --thread seals --after 5 --save marked.json
python3 -m living_wuxia --reply marked.json --decision accept --say "Only for those two seals." --advance --panel auto --save ridge.json
python3 -m living_wuxia --resume ridge.json --panel inventory
python3 -m living_wuxia --play-on ridge.json --panel auto --save pass.json
python3 -m living_wuxia --resume pass.json --panel changes --since station.json
```

At the station, look for six copper and two minutes remaining on the drill. The example gives a limited yes to Chen. The reminder interrupts the climb at 06:15 with seven minutes still to walk. Continuing takes Qiu through the assessment at 06:23. For a conversation before deciding, follow the [continuity example](narrative-continuity.md).

`--panel auto` puts a short account above the scene when a tracked reading changes. If the only change is time passing or somebody speaking, the scene can stand alone. The account compares the endpoints. A purchase followed by a refund of the same amount can leave the purse unchanged. Use `--context` for the conversation and the unfinished instruction.

## Start with your own character

```sh
python3 -m living_wuxia --new --origin crown --form eel --standing merchant --choose training adept --choose coins 100 --seed 4 --panel auto --save spring.json
python3 -m living_wuxia --resume spring.json --panel menu
python3 -m living_wuxia --resume spring.json --panel character --page 1 --width 32
python3 -m living_wuxia --resume spring.json --panel cultivation
python3 -m living_wuxia --resume spring.json --folio spring.html
```

A new life opens with an overview when you choose `auto`. A named view shows every section unless you select one with `--page`, counting from 1. Choose a width from 28 to 96 columns. The default is 42. Bars keep the numeric reading beside them, including fractional amounts. The original `--record narrow` and `--record classic` commands remain available.

## Choose a view

| Panel | What to look for |
| --- | --- |
| `overview` | The current place, time, reserves, purse, carried goods and unfinished business. |
| `character` | The full character sheet. Unassessed fields stay visible, so a missing reading is distinguishable from zero. |
| `body` | Physical readings, reserves, injuries and recorded recovery observations. |
| `cultivation` | Revealed foundation, practice and the next disclosed exercise. Completing two exercises out of three measures the drill. It predicts no breakthrough odds. |
| `arts` | Known martial arts and demonstrated technique mastery. |
| `professions` | Professional evidence, work at the bench and the practitioner's progress. |
| `inventory` | Spendable funds, carried lots, spoilage, goods in transit, condition, loans and appraisals. Check the lender's clock for the return deadline. |
| `quests` | The current step, pending decision, reminders and the terms of your assignments. |
| `competition` | Scores and contests available to the player. Sealed choices stay hidden. |
| `npc` | People visible in the scene and observations you have recorded about them. A disguise can hold. |
| `relationships` | Personal ties and evidence available from your side of the relationship. |
| `family` | Family and household connections. |
| `sect` | School or clan appointments and the resources your position lets you see. |
| `faction` | Other institutional roles and offices you hold. |
| `beasts` | Perceived signals and shared encounters. A signal alone grants no consent. |
| `inner` | Worlds in your care, relative clocks and the agreements you signed. A past agreement does not guarantee passage today. |
| `world` | Surroundings, previous visits, time on the road and the last route reports you received. |

An empty panel says “No readings to display.” That can mean the character has yet to learn anything on the subject. The world view does not scout a route. Carrying a letter reveals a count and leaves its contents sealed. A borrowed weapon can be in your keeping while its title belongs to someone else.

## Take a reading copy

Open `spring.html` locally. Pick a chapter, fold individual sections, switch to night mode or print the record. The export includes only chapters with readings. It uses inline artwork, styles and native controls. It needs no scripts, server or network connection.

The file is a snapshot at export time. Keep the JSON journal for continued play. Use a fresh HTML filename for each export. The command refuses to overwrite an existing file. Review the character's own knowledge and personal notes before sharing a copy. The separate `--keeper` view is for the GM.

## Integrate with a turn

```python
from living_wuxia.pine_pass import ASCENT, before_ascent

c = before_ascent()
c.scenes.pause("qiu", "At the counter.", location="Shop")
before = c.panels.mark()
c.turns.play(ASCENT, limit=1)
print(c.panels.present(before, width=32))
assert c.markets.balance("qiu") == 6
```

This first step takes the purse from 15 to 6 copper and the pill count from 0 to 3. The account omits unchanged stamina and stops before the rest of the plan. Keep the mark in memory for this turn. `c.panels.changes(before)` returns a panel or `None`. When comparing saved games, pass the earlier loaded chronicle instead. The earlier journal must be a prefix of the later one, with the same player and body. Two different decisions made from a common save cannot be compared as a single journey.

## Let the source of a claim travel with it

```python
from living_wuxia.oven_snow import oven_snow

c = oven_snow()
c.tell("guest", "coat", "The porter", "A red lining, according to the night watch.")
c.lives.pin("guest", "NPC · Coat", "coat", index=0, evidence="rumour")
c.scenes.pause("guest", "The porter lowers his voice.", location="Oven")
print(c.panels.render("npc"))
assert "Rumour" in c.panels.render("npc")
```

The GM records testimony and chooses which observation belongs on the sheet. The panel keeps the evidence label. It cannot settle the coat's true colour. For a custom client, use `c.panels.read("character").sections` for the grouped rows, `c.panels.book()` for the populated views or `c.panels.folio()` for the entire HTML string. All three read from the same stopping point without adding a presentation record to the journal.
