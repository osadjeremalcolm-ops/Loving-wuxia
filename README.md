# Living Wuxia

A text RPG about martial lives in a world of cultivation. The game master invents the people and decides what their circumstances allow. The Python package keeps exact time and preserves the difference between what happened and what somebody heard.

## Rules

Read the [52 original sections](rules/core.txt) together with [Phase I on cosmology, creation, world structure and history](rules/phase-01.txt), [Phase II on geography, territories and supernatural environments](rules/phase-02.txt), [Phase III on races, intelligent species, civilisations and populations](rules/phase-03.txt), [Phase IV on culture, religion, relationships and everyday life](rules/phase-04.txt), [Phase V on the Jianghu, Murim and independent martial society](rules/phase-05.txt), [Phase VI on cultivation anatomy, constitutions, bloodlines and innate abilities](rules/phase-06.txt), [Phase VII on the twenty realms, progression, longevity and breakthroughs](rules/phase-07.txt), [Phase VIII on Inner Worlds, civilisations and interaction between worlds](rules/phase-08.txt), [Phase IX on Dao, laws, supernatural abilities, manifestations and transformations](rules/phase-09.txt), [Phase X on Heaven, tribulations, karma, souls and reincarnation](rules/phase-10.txt), [Phase XI on sects, ancient families, organisations and institutional life](rules/phase-11.txt), [Phase XII on economy, professions, industry and Free Creation](rules/phase-12.txt), [Phase XIII on spirit beasts, supernatural ecology and natural treasures](rules/phase-13.txt), [Phase XIV on politics, kingdoms, warfare and territorial development](rules/phase-14.txt), [Phase XV on exploration, opportunities, inheritances and activities](rules/phase-15.txt), [Phase XVI on autonomous simulation, continuity, narrative and presentation](rules/phase-16.txt) and [Phase XVII on integration, consistency and progression balance](rules/phase-17.txt). The Many Shores and the Reed Sky are optional settings. Running an example does not start a campaign or select a setting.

### Read the complete prompt

The original 52 sections and 297 sections across seventeen phases make up the 108,513-word reviewed edition. [Scale Reference I](rules/scale-01.txt) adds twelve sections on the size of existence, bringing the first scale edition to 112,369 words. [Scale Reference II](rules/scale-02.txt) adds twelve sections on the dimensions and everyday geography of the Reed Sky, bringing that edition to 115,518 words. [Scale Reference III](rules/scale-03.txt) adds twelve sections on its continents, oceans and terrain, bringing the third edition to 120,186 words. [Scale Reference IV](rules/scale-04.txt) adds twelve sections on civilisations, population and demographics, bringing the fourth edition to 125,583 words. [Scale Reference V](rules/scale-05.txt) adds twelve sections on cultivator populations, realm distributions, inherited gifts and talent, bringing the fifth edition to 130,784 words. [Scale Reference VI](rules/scale-06.txt) adds twelve sections on physical capabilities and combat across all twenty realms, bringing the sixth edition to 138,169 words. [Scale Reference VII](rules/scale-07.txt) adds sixteen sections on Inner Worlds, creation, evolution and independent existence, bringing the seventh edition to 146,467 words. [Scale Reference VIII](rules/scale-08.txt) adds twenty-one sections on sects, clans, schools, associations, armies and institutional power, bringing the eighth edition to 156,495 words. [Scale Reference IX](rules/scale-09.txt) adds twenty sections on time, history, lifespans, generations and the passage of ages. In Python 3.11 or newer, use `python3 -m living_wuxia --rules all` for the unabridged 169,687-word edition. It begins with the original prompt and includes the reading instructions and chapter index. You can also look up related passages together, with no campaign open.

```sh
python3 -m living_wuxia --rules index
python3 -m living_wuxia --rules 39 50 XVII.3 XVII.4 XVII.5 XVII.6
python3 -m living_wuxia --rules XVII
python3 -m living_wuxia --rules S1
python3 -m living_wuxia --rules S2
python3 -m living_wuxia --rules S3
python3 -m living_wuxia --rules S4
python3 -m living_wuxia --rules S5
python3 -m living_wuxia --rules S6
python3 -m living_wuxia --rules S7
python3 -m living_wuxia --rules S8
python3 -m living_wuxia --rules S9
python3 -m living_wuxia --rules I.18 VII.24 S9.6 S9.8 S9.12 S9.17 S9.19
python3 -m living_wuxia --rules XI.4 XI.5 S8.4 S8.5 S8.16
python3 -m living_wuxia --rules VIII.5 VIII.7 S7.5 S7.10 S7.16
python3 -m living_wuxia --rules VII.1 S6.3 S6.8 S6.10 S6.12
python3 -m living_wuxia --rules VI.5 VII.2 S5.3 S5.7 S5.11
python3 -m living_wuxia --rules III.10 S4.9 S4.10 S4.12
python3 -m living_wuxia --rules II.3 S3.4 S3.6 S3.12
python3 -m living_wuxia --rules II.2 S2.6 S2.7 S2.12
python3 -m living_wuxia --rules 2 I.2 S1.4 S1.5 VIII.11
python3 -m living_wuxia --odds 11
```

For a playable introduction, start with [one morning in Willowwake](docs/phase-17.md). Try the [single roll and its stakes](docs/ruling-guide.md), [sustained effort and injury](docs/endurance-guide.md) or [practice, populations and changing standards](docs/standards-guide.md) when those questions arise.

## Cultivate in your own way

[**Package XL · Internal progression and cultivation paths**](docs/internal-progression.md) follows practitioners through four stages in each of thirty realms. Try [life as a wild carp](docs/beast-openings.md), [a beast's first adaptation](docs/beast-cultivation.md) or [a firing that changes the alchemist](docs/soul-fire.md). Run `python3 -m living_wuxia.path_examples` for two short scenes with replay checks, or `python3 -m living_wuxia.path_examples 11` for ten ways to demonstrate Domain Formation.

## Make something in the Reed Sky

[**Package XXXIX · Cultivation under a method**](docs/method-progression.md) follows a pupil from a damaged or directly taught chapter to paid refining, foundation practice and a consensual breakthrough test. The guide compares identical Realm XI pupils under four different inheritances.

[**Package XXXVIII · Invention trials**](docs/invention.md) connects method and technique design to live experiments. The keeper can compare an invention with a pupil’s copy, estimate the effort, test an uncertain idea and follow a failure into a revised attempt. The player’s panels follow the currently active circulation.

[**Package XXXVII · Free creation**](docs/creation.md) covers the 44 grades, 30 cultivation realms and 220 design responsibilities. Run `python3 -m living_wuxia --workshop` to repair a school, build its rain chime and verify the resulting campaign. Use `python3 -m living_wuxia --creation 24 11` for the keeper's grade comparison. The [architecture guide](docs/creation-architecture.md) follows the actual money, materials and admissions through both jobs.

## Follow a personal Dao

[**Package XXXVI · Dao, comprehension and supernatural authority**](docs/dao.md) connects evidence of discovery to the arts a practitioner can use. Start with [character histories](docs/dao-origins.md), [a measured exchange](docs/dao-combat.md) or [a school furnace and a law of the inner world](docs/dao-world.md). Run `python3 -m living_wuxia --dao 11` to see a realm reference without opening a campaign.

## Give the cicadas their orders

[**Package XXXV · Endurance, autonomous techniques and battlefield consequences**](docs/endurance-and-command.md) lets the keeper take a standing instruction into a real exchange and skip an unchanged contest to the next meaningful decision. [Reserve defensive flow](docs/flow-reserve.md), [weigh the rising cost of repeated repair](docs/repair-load.md) and [follow a strike into a damaged market or gate](docs/scar-consequences.md). The keeper decides what is visible, who changes tactics and what the characters risk.

## Survive the next hit

[**Package XXXIV · Protective arts and attrition**](docs/protective-arts.md) includes a playable twenty-hit test. A cultivator can spend their last safe reserves without suffering a single wound. Set standing orders, [maintain a contested technique or spend extra on one strike](docs/sustained-arts.md), [press an injury or interrupt its repair](docs/trauma.md), and [assess whether a fighter would yield](docs/combat-guidance.md). The keeper can review strengths and gaps at all thirty realms without assigning mandatory techniques.

## Defend, recover and survive

[**Package XXXIII · Combat across thirty realms**](docs/enduring-combat.md) follows a fight from a single decisive hit to a two-day contest. Choose protection, assess [timed regeneration and limb reconstruction](docs/combat-recovery.md), adjudicate [colliding domains and damage to the surrounding world](docs/battlefield-damage.md), or weigh [sacrificing years, damaging an inner world and escaping into a prepared second body](docs/last-resort.md). The GM establishes the fiction and the player's limits. The campaign keeps time and records every cost.

## Follow qi through a campaign

[**Package XXXII · Qi, physical power and lifespan**](docs/energy.md) follows a Domain Formation ferryman from character creation to a paid release. Check the [body and lifespan comparisons](docs/physical-scale.md), [recovery and inner worlds](docs/renewal-flow.md), [stones, veins, pills and artefacts](docs/spiritual-resources.md) and [the cost of higher workings](docs/beyond-transcendence.md). For any of the thirty realms, substitute its number in these commands.

```sh
python3 -m living_wuxia --power 11
python3 -m living_wuxia --history 11
```

## Cultivate through thirty realms

[**Package XXXI · Cultivation in combat**](docs/realm-combat.md) includes a playable three-pass sword lesson. Read [the thirty realms](docs/thirty-realms.md), [workings across the Many Shores](docs/beyond-transcendence.md), [ages and histories](docs/cultivation-history.md) and [wounds, reinforcement and recovery](docs/integrity.md). The original editions remain available in full. Use `python3 -m living_wuxia --rules R31` for the ten new crossings, or `--rules R31.30` for Origin Ancestor.

Domain Formation at 600 is an ordinary example for someone who reaches that realm. The GM can establish any age and attainment together, including an Origin Ancestor aged ten. An opening history can explain what was inherited, what the character demonstrated and what remains unresolved.

## Resolve a fight

[**Package XXX · Combat at the table**](docs/universal-combat.md) follows a free-form move from the player's words through timing, a reply and a lasting result. Try a [first-touch lesson with a willing teacher](docs/combat-world.md), inspect [techniques and capabilities](docs/combat-methods.md), or see how a [forged weapon, armour and active pill](docs/combat-gear.md) change the outcome. The GM chooses the stakes and narrates the result. The shared campaign clock handles effort and interruptions.

## Run an estate or earn a living

[**Package XXIX · Living estates, production and local economies**](docs/living-economy.md) connects [working buildings](docs/living-estates.md), [veins, crops and beasts](docs/living-husbandry.md), and [crafts, alchemy and teaching](docs/living-crafts.md) to the campaign clock and existing ledgers. Start penniless, work a shift and buy rice. The guide also follows a school's harvest into a paid firing and the patient's qi reserve.

```sh
python3 -m living_wuxia --new --origin world --choose site market --choose coins 0 --seed 42 --save market.json.gz
python3 -m living_wuxia --journey market.json.gz --way labour --save shift.json.gz
python3 -m living_wuxia --journey shift.json.gz --way provisions --save shop.json.gz
python3 -m living_wuxia --resume shop.json.gz --panel inventory
```

## Begin anywhere on the Reed Sky

[**Universal character creation and dynamic origins**](docs/universal-character-creation.md) lets the contextual GM fix the player's premise and draw the rest. The engine records the district, kin, institutions, possessions, past training, private knowledge and first conversation in the ordinary campaign. Play can leave home immediately.

```sh
python3 -m living_wuxia --new --origin world --choose age 15 --choose gender Male --choose birth cultivation-clan --seed 0 --save branch.json.gz
python3 -m living_wuxia --new --origin world --form human --choose age 21 --choose gender Male --choose arrival transmigrated --choose founding ruined-sect --save new-school.json.gz
```

Use `--blueprint life.json` to supply an original location, individual relatives, competing loyalties, an unusual body, past-life fragments or a scene of your own. See the [location](docs/universal-map.md), [household](docs/universal-kin.md) and [clan and sect](docs/universal-institutions.md) guides.

## Start with a family or a life already in progress

[**Character creation trials**](docs/character-origins.md) separate birth into a cultivation clan, arrival from another world and founding a school on abandoned grounds. Choose any combination on the regional roll. The keeper can fix individual facts and leave the remaining draws open.

```sh
python3 -m living_wuxia --new --choose age 15 --choose gender Male --choose birth cultivation-clan --seed 76552250 --save pear.json.gz
python3 -m living_wuxia --resume pear.json.gz --panel family
python3 -m living_wuxia --new --form human --choose age 21 --choose gender Male --choose arrival transmigrated --choose founding ruined-sect --seed 22678751 --save orchard.json.gz
python3 -m living_wuxia --resume orchard.json.gz --panel sect
```

Omit `--seed` for a new draw. Use `--form human` on the first command if the boy must be human. Each example is an independent life.

## Play through a season and check a save

[**Package XXVI · Campaign playtests and release readiness**](docs/campaign-playtests.md) runs two versions of the same season from each of the seven starting districts. At the end of the Eel Crown route, Zhu Su is back at the quay. You can keep that campaign and decide what to say.

```sh
python3 -m living_wuxia --playtest crown --save quay.json.gz
python3 -m living_wuxia --resume quay.json.gz --verify
python3 -m living_wuxia --speak quay.json.gz --say "Until the ferry bell. Where did my letter go?" --save answer.json.gz
python3 -m living_wuxia --resume answer.json.gz --context
```

Use `--playtest all` for all fourteen histories. Use `--resume FILE --verify` to check your own playable journal or handover without advancing it. Each playtest starts a separate life in temporary storage.

## Keep a long campaign moving

[**Package XXV · Performance, persistence and runtime**](docs/runtime.md) lets you carry the complete history in a compressed journal or keep a campaign open between turns. Save with a `.json.gz` ending to compress it. Plain JSON continues to work alongside these saves.

```sh
python3 -m living_wuxia --new --seed 4 --save harbour.json.gz
python3 -m living_wuxia --journey harbour.json.gz --way guard --panel auto --save watch.json.gz
python3 -m living_wuxia --resume watch.json.gz --panel changes --since harbour.json.gz
python3 -m living_wuxia --journey watch.json.gz --way rest --save rested.json
python3 -m living_wuxia --resume rested.json --context
```

For a continuing game, [play through a single open archive](docs/runtime.md). The archive verifies the new events against a second copy of the campaign and remembers which requests it has already handled. Earlier revisions, corrections and branches remain available.

## Test your footing and your reserves

[**Package XXIV · Balance and progression calibration**](docs/progression-balance.md) lets a beginner work on the first turn, a practitioner test a guard under pressure and an adept spend qi to rehearse a difficult return. A keeper can inspect the next real obstacle and compare three paths through a lifetime.

```sh
python3 -m living_wuxia --new --origin crown --form eel --standing merchant --choose training adept --choose coins 8 --seed 4 --save morning.json
python3 -m living_wuxia --resume morning.json --paths
python3 -m living_wuxia --journey morning.json --way practice --option pulse --panel auto --save turn.json
python3 -m living_wuxia --resume turn.json --panel cultivation
python3 -m living_wuxia --journey turn.json --way guard --option prolonged --panel auto --save watch.json
python3 -m living_wuxia --resume watch.json --keeper --pacing --course foundation
```

The last command is private. See the [practice guide](docs/progression-balance.md) to compare methods, recover qi from a shared spring or a city inn and examine a breakthrough without letting a practice roll settle it.

## Open the cultivator record

[**Package XXIII · Character panels and gameplay presentation**](docs/character-panels.md) gives you 17 views of the current campaign. At Birch Station, check your supplies and the unfinished guard drill. Answer Chen in your own words, then see what changed on the climb. You can also take a reading copy away from the game.

```sh
python3 -m living_wuxia --pine-pass --save station.json
python3 -m living_wuxia --resume station.json --panel overview --width 32
python3 -m living_wuxia --reply station.json --decision accept --say "Only for those two seals." --advance --panel auto --save pass.json
python3 -m living_wuxia --resume pass.json --panel changes --since station.json
python3 -m living_wuxia --resume pass.json --folio pass.html
```

Use `--panel menu` to find a view. With `--panel auto`, a turn that changes your holdings, condition or progress puts a short account above the scene. Dialogue can stand on its own. Open `pass.html` offline to browse the player record.

## Pick up an unfinished scene

[**Package XXII · Narrative continuity and contextual GM integration**](docs/narrative-continuity.md) remembers the last visit, the exact words exchanged, who heard them and what remains of your instruction. Try a five-minute reminder while climbing Pine Pass. You can ask for clarification before deciding whether Chen may copy your footwork.

```sh
python3 -m living_wuxia --pine-pass --save station.json
python3 -m living_wuxia --resume station.json --context
python3 -m living_wuxia --remember station.json --thread seals --after 5 --save marked.json
python3 -m living_wuxia --reply marked.json --decision ask --say "Whose wedding?" --save question.json
python3 -m living_wuxia --clarify question.json --say "My sister's." --save answer.json
python3 -m living_wuxia --reply answer.json --decision accept --say "For that pair only." --advance --save ridge.json
python3 -m living_wuxia --resume ridge.json --context --subject plum
python3 -m living_wuxia --play-on ridge.json --save pass.json
```

At 06:15 the reminder catches you three minutes up the ridge. The next command to continue the climb honours the remaining seven minutes and the assessment at the pass. Use `--resume FILE --context` for the player view. The separate `--keeper` view contains private GM information.

## Convene the schools on the teaching terrace

[**Package XXI · Dynamic sects, clans and cultivation organisations**](docs/living-sects.md) opens a contest over who may learn Jade Lock. Speak for the gate elder, take one of Ember Stair’s two places, or found your own school. The vote, the applicants and the dispute over irrigation all move forward while you travel.

```sh
python3 -m living_wuxia --new --origin crown --form eel --standing merchant --choose training adept --choose coins 100 --seed 4 --save home.json
python3 -m living_wuxia --journey home.json --way low --world-seed kelp --save crofts.json
python3 -m living_wuxia --journey crofts.json --way city --save landing.json
python3 -m living_wuxia --journey landing.json --way streets --save quay.json
python3 -m living_wuxia --journey quay.json --way bazaar --save bazaar1.json
python3 -m living_wuxia --journey bazaar1.json --way terrace --save terrace2.json
python3 -m living_wuxia --journey terrace2.json --way compound --save compound3.json
python3 -m living_wuxia --journey compound3.json --way rest --save rest4.json
python3 -m living_wuxia --journey rest4.json --way convene --save convene5.json
python3 -m living_wuxia --resume convene5.json --paths
python3 -m living_wuxia --journey convene5.json --way found --option 'clan=Cloud Ladder' --save found1.json
python3 -m living_wuxia --journey found1.json --way scout --option swift --save scout2.json
python3 -m living_wuxia --journey scout2.json --way recruit --option swift --save recruit3.json
python3 -m living_wuxia --journey recruit3.json --way raise --option yard --save raise4.json
python3 -m living_wuxia --journey raise4.json --way retain --save retain5.json
python3 -m living_wuxia --journey retain5.json --way roll --save roll6.json
```

Read the [teaching gate guide](docs/living-sects.md) to try the other outcomes from `convene5.json`. The example above opens Cloud Ladder as a clan. You can later pass on its ancestral seal and appoint a new master separately.

## Meet the people on the letter round

[**Package XX · Living NPCs, relationships and independent lives**](docs/living-people.md) follows six residents in each city you choose. A courier may change address, a copyist can inherit the family seal, and a pupil can reach Body Tempering while you are elsewhere. Your last conversation still matters when you meet again.

```sh
python3 -m living_wuxia --new --origin crown --form eel --standing merchant --choose training adept --choose coins 100 --seed 4 --save home.json
python3 -m living_wuxia --journey home.json --way low --world-seed kelp --save crofts.json
python3 -m living_wuxia --journey crofts.json --way city --save landing.json
python3 -m living_wuxia --journey landing.json --way streets --save quay.json
python3 -m living_wuxia --journey quay.json --way meet --save round.json
python3 -m living_wuxia --resume round.json --paths
python3 -m living_wuxia --journey round.json --way talk --option courier --save letters.json
python3 -m living_wuxia --speak letters.json --say "Where do you send a letter to a boat that never moors?" --save question.json
```

Already on a quay in a saved city? Start with `--way meet` once there. Use `--paths` to find someone present, then `--way talk --option ROLE`. The [letter round guide](docs/living-people.md) includes two ways Zhu Su's fourth evening can play out.

## Spend an evening in the city

[**Package XIX · Urban life and settlement development**](docs/urban-life.md) opens the streets around each Long Meridian landing. Walk to an inn, buy a courtyard, study with a craft master, practise a licensed reading or follow a forged certificate to the watch. A public works subscription can open a new crossing and bring paid work to the guild.

```sh
python3 -m living_wuxia --new --origin crown --form eel --standing merchant --choose training adept --choose coins 100 --seed 4 --save home.json
python3 -m living_wuxia --journey home.json --way low --world-seed kelp --save crofts.json
python3 -m living_wuxia --journey crofts.json --way city --save landing.json
python3 -m living_wuxia --journey landing.json --way streets --save quay.json
python3 -m living_wuxia --resume quay.json --paths
python3 -m living_wuxia --journey quay.json --way stage --save square.json
python3 -m living_wuxia --journey square.json --way festival --option lantern --save feast.json
python3 -m living_wuxia --journey feast.json --way beans --option boat1 --save game.json
```

For an existing city save, start with `--way streets`. Look at `--paths` for the neighbouring streets, available work and local opening hours. At the quay, `--way station` returns to the long-distance services.

## Travel the Long Meridian

[**Package XVIII · Procedural civilisations and large-scale world generation**](docs/large-civilisations.md) connects the towns you explore to provincial cities, capitals and cultivation metropolises. Carry a sealed audit before the regent votes, earn a place in a sect, or follow a consignment across a border. Each crossing takes time. Workshops and courts keep working while you travel.

```sh
python3 -m living_wuxia --new --origin crown --form eel --standing merchant --choose training adept --seed 4 --save home.json
python3 -m living_wuxia --journey home.json --way low --world-seed kelp --save coast.json
python3 -m living_wuxia --journey coast.json --way city --save city.json
python3 -m living_wuxia --resume city.json --paths
python3 -m living_wuxia --journey city.json --way audit --save packet.json
python3 -m living_wuxia --journey packet.json --way capital --save capital.json
python3 -m living_wuxia --journey capital.json --way deliver --save receipt.json
python3 -m living_wuxia --journey receipt.json --way east --save dynasty.json
python3 -m living_wuxia --resume dynasty.json --paths
```

If you already have a save in a [settlement beyond home](docs/persistent-exploration.md), start at `--way city`. Use `--way local` at the first provincial city for the return relay. Several districts can share a city. Choose the numbered `--line` shown on the board when there is more than one.

## Follow a road beyond home

[**Package XVII · Procedural world generation and persistent exploration**](docs/persistent-exploration.md) opens two roads from each starting district. Discover a settlement, follow a trail to its gathering ground, inspect old markers and decide what to carry home. The next visit uses the same people, claims, prices and remaining stock, including whatever changed in your absence.

```sh
python3 -m living_wuxia --new --origin crown --form eel --standing merchant --choose training adept --seed 4 --save home.json
python3 -m living_wuxia --resume home.json --paths
python3 -m living_wuxia --journey home.json --way low --world-seed kelp --save coast.json
python3 -m living_wuxia --journey coast.json --way wild --save pools.json
python3 -m living_wuxia --journey pools.json --way survey --save marks.json
python3 -m living_wuxia --resume marks.json --paths
```

The world seed fixes the geography of new roads. Skip it for a surprise. Existing Tern Harbour and regional campaign saves can set out directly.

## Start elsewhere on the Reed Sky

[**Package XVI · Universal origins and starting worlds**](docs/starting-worlds.md) adds six starting districts. A travelling ember can seek a place at a sect lodge, a speaking fox can join a frontier household, and a river eel can slip under the market bridges while the public way slows for a funeral procession. Each start has a household, an elder with a question and neighbours with plans of their own.

```sh
python3 -m living_wuxia --origins
python3 -m living_wuxia --new --origin crown --form eel --standing noble --choose name "Ni Shui" --choose morning delayed --save crown.json
python3 -m living_wuxia --resume crown.json --record narrow
python3 -m living_wuxia --speak crown.json --say "Did both families take in the brood?" --save lamps.json
```

Use `--new --origin sky` for a weighted draw across all six districts. Use `--create --origin sky --fill --save review.json` to review a life before entering it. The original `--new` command still begins at Tern Harbour.

## Begin a life at Tern Harbour

[**Package XV · Character creation and campaign initialization**](docs/campaign-creation.md) opens a new campaign at 06:20 on the first morning of spring. A household of fishers, potters or herbalists has work to do. The people repairing the riverbank have been up all night. Your aunt has a question.

```sh
python3 -m living_wuxia --new --choose name "Huo Yun" --choose age 15 --choose household ferry --choose training untrained --save spring.json
python3 -m living_wuxia --resume spring.json --record narrow
python3 -m living_wuxia --speak spring.json --say "Hold the net still. How big is the hole?" --save reply.json
```

For a surprise, use `--new --save spring.json` on its own. For a character you can review and reroll before play, start with `--create --save draft.json`. A campaign save can take a [free-form turn](docs/free-form-turns.md) immediately. Resume an existing life with `--resume FILE`.

## Climb to Pine Pass

[**Package XIV · Free-form turns**](docs/free-form-turns.md) follows one player's instruction from an apothecary to a mountain tea stall. Buy three pills, practise the Plum Sword on the way and try to read a stranger's cultivation quietly. Halfway through a drill, a seal carver asks for something only you can give.

```sh
python3 -m living_wuxia --pine-pass --save station.json
python3 -m living_wuxia --reply station.json --decision accept --say "Just the two marks. Leave my name off the paper." --advance --save pass.json
python3 -m living_wuxia --resume pass.json --recall breath
```

The GM can turn new player instructions into ordered steps with `c.turns.plan` or `--turn FILE --plan JSON`. Each step uses the current world state. The engine keeps the exact words, costs already paid and work still due through a save. The [guide](docs/free-form-turns.md) includes a fresh turn at the pass, a free reply to Yan and a way to handle improvised acts.

## Answer Yan at the Festival of Moths

[**The Ink Fan**](docs/player-replies.md) takes you beyond the opening question. You hold the seal at the Cinnabar Kiln sect. Yan wants to use her mother's iron fan in the ring. You can question her, permit the ash cut or refuse it. The second petition depends on what she actually manages to do.

```sh
python3 -m living_wuxia --ink-fan --save noon.json
python3 -m living_wuxia --reply noon.json --decision accept --say "One cut. Ask again before you touch the bell." --advance --save ring.json
python3 -m living_wuxia --resume ring.json
```

These commands work with a displayed, open `Invite` from an existing watch. Each reply preserves the earlier journal. Omit `--advance` to stay at the moment of speech. The [campaign guide](docs/player-replies.md) covers GM clarifications, replies from older saves, competing requests and consequences that can fail.

## Decide who gets the spring at Lantern Weir

At [**Lantern Weir**](docs/integrated-world.md), two council seals can send spirit qi to a cultivation school. The same spring ripens the pears that pay a family's debts. Compare `python3 -m living_wuxia --lantern-weir share` and `python3 -m living_wuxia --lantern-weir keep`. Only one ballot changes. You play the ferry keeper, and the decision on the landing stays yours.

Package XIII lets actual decisions start other work. Build a response with `c.simulation.follow`, leave the choice of goal to a character with `c.simulation.pursue`, or date a local environmental consequence with `c.simulation.effect`. The [guide](docs/integrated-world.md) covers evidence, delays, competing claims, shared qi and separate recaps for the keeper and each witness. New events use `lw-37` with the existing Scale IX rulebook.

## Take the ferry at Rain Lock

In [**Rain Lock**](docs/living-lineages.md), Xie Fei hears the current his grandmother heard. His adopted sister Yun has a claim on the brass key. A potter is still waiting for nine copper. Compare `python3 -m living_wuxia --rain-lock paid` and `python3 -m living_wuxia --rain-lock short` to see what one missing coin changes over the course of a succession.

The guide follows three generations through a birth, a skipped gift, a death, a petition for the key and a single surviving chance to read a flood diagram. It also shows how to arrange a marriage or foster relationship, trace a bloodline and pass a teaching to another branch.

## Hear the fifth bell

In [**Thunder Orchard**](docs/living-ecology.md), a pair of hush apricots can swallow the echo of a thunderclap. A fruit picker has an order for four. Compare `python3 -m living_wuxia --thunder-orchard four` and `python3 -m living_wuxia --thunder-orchard five`. You keep the bells in the town below. What will Mei ask of you at morning practice?

The guide shows how a harvest can affect a nesting cliff, the road to market and the next bloom. It includes a third outcome you can bring about by intervening before the echo reaches the nests.

## Get the treaty to the last ferry

In [**Ash Pass**](docs/living-statecraft.md), two councils agree to lift a chain across the river. Captain Wen still has orders to secure it. You keep a shrine hearth beside the landing. Run `python3 -m living_wuxia --ash-pass early` and `python3 -m living_wuxia --ash-pass late`. The envoy leaves ten minutes later in the second run. The votes, treaty and boat schedule stay the same.

The guide follows a decision from the two chambers to the people at the landing. It also shows how to run a disputed succession, split a coalition, staff a post and turn a public appropriation into a working service.

## Trade silk before the festival

In [**The silk tide**](docs/living-commerce.md), you keep a loom that weaves the names of the dead. While you thread it, Lin borrows Aunt Qiu’s winter savings and goes upriver for silk. Run `python3 -m living_wuxia --silk-tide dry` and `python3 -m living_wuxia --silk-tide rain`. Only the number of bolts lost on the way back changes. See what Lin asks of you at the loom.

The guide shows how to let traders hear dated prices, fund orders, compete for stock, move a cargo, run workshops, settle loans and bid for a single original. It also follows what happens when the buyer withdraws before the merchant gets back.

## Race a rival to a disappearing stair

In [**The Drowned Register**](docs/living-opportunities.md), the ebb tide exposes a single dry footprint. A river pilot's daughter and a boatman have different reasons to reach it. You mind the floodgate. Run `python3 -m living_wuxia --drowned-register trust` or `python3 -m living_wuxia --drowned-register doubt`. Only the daughter's opinion of the ferryman changes at the start.

The guide shows how to open a lead in response to a real event, let people follow imperfect reports, settle competing arrivals and leave a changed site for the next visitor.

## Let a rival cultivate while you are away

In [**Paper Moons**](docs/cultivation-lives.md), Yao buys the last moon reed at Tallow Ferry. Her brother Bo has one evening left to qualify for the lantern race. Try `python3 -m living_wuxia --paper-moons boast` and `python3 -m living_wuxia --paper-moons quiet`. The only difference at the start is whether Yao thinks Bo likes being teased. You judge the race.

The same engine lets named practitioners pursue all twenty realms. They can spend supplies, test a lesson, suffer a setback, find care and try another method. The guide shows how to settle a well-understood crossing in advance and how to leave an uncertain one for the game master.

## Follow a sword school through a contested election

In [**The Cinder Bell**](docs/group-politics.md), five martial artists found a school while you tend a shrine across the pass. Two of them organise a faction to teach the children of the kiln. One voter receives a warning about the founder. Try `python3 -m living_wuxia --cinder-bell believe` and `python3 -m living_wuxia --cinder-bell doubt`. The same words can change who holds the school seal and what the visitors ask of you.

The guide also covers autonomous recruitment, rival offers, defections, sponsorships, succession, mergers and the records a group leaves behind.

## Let a rivalry change offscreen

In [**The Split Oar**](docs/social-networks.md), two rival racers have twenty minutes to decide whether to enter together. You hold the last bronze tag downstream. Try `python3 -m living_wuxia --split-oar paired` and `python3 -m living_wuxia --split-oar short`. One extra copper in Xiu’s purse determines whether she can help Tan twice and still get home.

The guide shows how to give NPCs their own reasons to trust a mentor, hold a grudge, mend a friendship or form an alliance. It also covers tracing a broken confidence, asking who knows whom and keeping the player's answer open.

## Let NPCs reconsider their plans

In [**The Paper Bell**](docs/personal-decisions.md), a warning reaches two rivals at the plum stakes. Try `python3 -m living_wuxia --paper-bell trust` and `python3 -m living_wuxia --paper-bell doubt`. Change only Min's opinion of the messenger and see which request reaches the gong keeper first.

Use `c.personality` to give a recurring person several possible aims and reasons to change course. An NPC can act on a relationship, a report they actually heard, a setback, a cultivation result or a new opportunity. These choices share the existing `c.background` schedule, local clocks and campaign records. The [keeper's guide](docs/personal-decisions.md) includes a second playable example at a kiln and shows what each person can know.

## Run a living world between scenes

[**Moth Rice at the North Ferry**](docs/living-world.md) begins with two measures of rice and three hungry crews. Run `python3 -m living_wuxia --living-world --save ferry.json` to reach the miller's decision. Return to the unanswered offer with `python3 -m living_wuxia --resume ferry.json`.

Use `c.background` in your own chronicle to give a person an aim, local dates and a choice of actions. A vendor can sell out, an official can lose authority, a pupil can request a crossing and a guard can be unavailable after a watch. Each decision uses the current campaign records. The [keeper's guide](docs/living-world.md) includes a separate cultivation example, both sides of the ferry decision and instructions for resolving competing plans.

## Play 240 years later at Warm Ford

[The ninth measure](docs/warm-ford.md) follows nine stewards, a potter, a small sect and two outside levies from 51 to 291 OF. Start at Lan Zhi's first disputed delivery with `python3 -m living_wuxia --centuries`. The engine resolves the earlier years in a fresh chronicle and stops before Zhi acts.

Use `python3 -m living_wuxia --centuries compare` for the keeper's five histories under the same weather. Add `--blight` to halve three harvests or `--weather 7` to repeat the comparison with a different pattern of rainfall.

## How the nine scales work together

[When the garden bell rings](docs/scale-review.md) follows a shipment, a sword flight and a decision inside a willow leaf. Run the same journey with two different clock rates. The review also checks which sects can find masters, how far a cultivator can travel and whether the twenty realms leave room for different life histories.

## Scale I · Worlds, realms and working roads

In [the puppet courtyard](docs/scale-01.md), Jian insists that the fox worked in Apricot Heaven. The bark seller knows a place called the Hollow Drum. Try the opening with `python3 -m living_wuxia --cosmos`. To see the keeper's numerical references without creating a session, run `python3 -m living_wuxia --cosmos scale`.

Every chronicle has a private [cosmology](living_wuxia/cosmology.py). Use `c.cosmos.reed_sky(world_key)` to associate an existing Reed Sky clock with its place in the Many Shores. A new map with the setting already in place is available below. The geography command uses it too. The older, unqualified Python geography example keeps its original two-chapter journal.

```python
from living_wuxia import Chronicle, LOCAL_CLUSTER, WorldProfile
from living_wuxia.examples import reed_sky

c = reed_sky(cosmology=True)
c.add_world("salt", 3, parent="sky")
c.cosmos.chart("salt", WorldProfile("Salt Lens", "Broken sea", "Own tides",
               classification="Fragmented", aliases=("The Low Moon",)),
               cluster=LOCAL_CLUSTER, reason="The old tidal charts agree.")
survey = c.cosmos.report()
assert survey.estimate == 3000
assert survey.independent == ("salt", "sky")
assert c.cosmos.shared("sky", "salt") == "World cluster"
assert c.cosmos.crossings("sky", "salt", mode="body") == ()
assert Chronicle.loads(c.dumps()).cosmos.report() == survey
```

A clock parent sets a rate. A supporting world sustains a dependent realm. An independent neighbour can share a rate with the Reed Sky and have no road home. A named world-wide law reaches the existing habitat, discovery and art checks in that world. Local support stays local. A world class grants no personal rank or permission.

## Scale II · How far can you see across the bay?

Run `python3 -m living_wuxia --surface` to meet Lan at the salt steps. Two minutes separate her question from a signal across 240 km of water. The [keeper’s guide](docs/scale-02.md) shows how to take the stair, watch from below or change the haze. To inspect the dimensions and horizon table without opening a session, use `python3 -m living_wuxia --surface scale`.

The Reed Sky has one million Earth surface areas. The [survey](living_wuxia/surface.py) works with the atlas, clocks and existing route budgets. On the illustrative map, a 20 km direct flight, a 26 km road and 30 km of winding river connect the same two places.

```python
from living_wuxia.examples import reed_sky

c = reed_sky(cosmology=True)
assert c.surface.distance("willowwake", "quay") == 20
trip = c.atlas.plan("willowwake", "quay", modes=("flight",), speeds={"flight": 40})
assert trip.arrival - trip.start == 30
```

## Scale III · Can the pears still sing at the far shore?

Run `python3 -m living_wuxia --terrain` for the [Orchard Sea voyage](docs/scale-03.md). The Lark has thirty hours of wind. Three baskets of fruit will spoil at noon tomorrow. The player can sail at dawn, wait for the fleet or make another arrangement.

The [regional accounts](living_wuxia/continents.py) track the named share of 3,600 continents, 36 major oceans, islands and inland waters. Uncharted country remains in the totals. The [terrain survey](living_wuxia/terrain.py) keeps the ranges reported for a landscape and works with the live atlas for vertical routes. Run `python3 -m living_wuxia --terrain scale` for world totals, or replace `scale` with `river`, `sky` or `submerged` for local comparisons.

```python
from living_wuxia.orchard_sail import orchard_sail, passage

c = orchard_sail()
assert c.regions.containing("loom-pier").place == "long-loom"
assert c.regions.containing("mirror-pier").place == "rain-mirror"
assert passage(c).arrival - c.now == 1440
assert c.atlas.position("pilot") == "loom-pier"
```

## Scale IV · One wish at the noon bell

Open [Willowwake fair](docs/scale-04.md) with `python3 -m living_wuxia --population`. The steward has 6,000 green leaves. Boatmaster Su has offered blue scales from her dance dragon. How many wishes will they need when the day boats arrive?

The [linked population accounts](living_wuxia/population.py) use ordinary census records and the [measured map](living_wuxia/many_dawns.py). A change of home can affect two towns without changing their district's population. The keeper can compare [settlements, polities and land densities](living_wuxia/demography.py) with `--population settlements`, `--population polities` and `--population scale`.

```python
from living_wuxia import Count
from living_wuxia.willow_fair import demand, willow_fair

c = willow_fair()
assert c.population.report("willowwake").residents == Count(4200)
assert demand(c).people == Count(6040)
assert demand(c).shortfall == Count(40)
```

## Scale V · The seventh lamp

Run `python3 -m living_wuxia --cultivators` for the [lamp yard at dusk](docs/scale-05.md). Willowwake has seven residents at Qi Gathering and one at Foundation Establishment. Who can actually show Lin how to keep the last lamp lit before the crews leave?

Use `--cultivators scale` for all twenty realms, `--cultivators willowwake` for the town or `--cultivators roots` for root rarity. The [practitioner rolls](living_wuxia/practitioners.py) follow lasting changes to named residents across the measured map. The [creation tables](living_wuxia/cohorts.py) let the keeper choose a relevant comparison group and a generation for a particular trait.

```python
from living_wuxia import Count
from living_wuxia.wickfire import teachers, wickfire

c = wickfire()
guild = teachers(c)
assert guild.qualified_population == Count(8)
assert guild.present == {"yan", "jin"}
assert guild.away == {"rong"}
assert guild.visitors == {"jin"}
```

## Scale VI · First knot on the red reed

Run `python3 -m living_wuxia --power` to play [Fei’s spar with Wen](docs/scale-06.md). Wen is faster. Fei can read the yellow thread on Wen’s heel or spend most of the remaining stamina to cross a loose float. The first person to tie a clean knot wins.

Use `--power 4` to inspect Foundation Establishment, or `--power scale`, `--power reach`, `--power authority` and `--power endurance` to compare all twenty realms. The [measured actions](living_wuxia/power.py) check the current body, abilities, injuries, reserves, course and time. The GM determines what the opening allows.

```python
from living_wuxia.reed_race import reed_race, straight_race, read_the_heel

c = reed_race()
assert straight_race(c).margin_us == -22_000
read_the_heel(c)
assert c.power.race_result("rush").margin_us == 8_000
assert c.bouts.get("reed").winner is None
```

## Scale VII · Six Harvests

Run `python3 -m living_wuxia --worlds` to play [the fourth opening](docs/scale-07.md) from inside an Inner World. Lan has twenty living cuttings. The apothecary outside needs twelve, and Gardener Ya needs twelve to save a crumbling riverbank. The branch will rise in six local minutes.

Use `--worlds 8` to inspect World Core Formation, `--worlds scale` for all twenty realms and `--worlds people` for the opening population estimates. [Measured land](living_wuxia/inner_worlds.py) supports real plantings and projected arts. A change to the valley clock affects the age of its residents, the [harvest](living_wuxia/inner_trade.py) and the world growing inside Ya’s shoot.

```python
from living_wuxia.inner_trade import forecast
from living_wuxia.six_harvests import garden, SEASON

c = garden()
plan = forecast(c, c.inner_worlds.farm("moonwort"), "bough", SEASON)
assert (plan.cycles, plan.surplus, plan.exported, plan.remaining) == (6, 120, 48, 72)
assert c.inner_worlds.report("shoot", exterior="sky").relative_rate == 12
```

## Scale VIII · The night boat

Start [the night boat](docs/scale-08.md) with `python3 -m living_wuxia --organisations`. Returning Tide Sect has 15,000 members, two qualified pupils and one extra place. Lin can take the night watch or keep rowing the family ferry at dawn. The opening stops before Lin answers.

Try `--organisations scale` for the ten sect standings, `--organisations kingdom` for a kingdom of 30 million, or `--organisations army` for mixed forces. The [membership register](living_wuxia/organisations.py) feeds admissions. The [formation check](living_wuxia/musters.py) uses actual field duties. A [world pact](living_wuxia/world_pacts.py) can authorise passage through a particular Inner World gate.

```python
from living_wuxia.returning_tide import returning_tide, take_watch

c = returning_tide()
assert c.organisations.report("tide").direct == 15_000
assert c.admissions.vacancies("inner") == 1
take_watch(c)
assert c.organisations.occupied("tide", "inner disciple") == 1_801
assert c.admissions.vacancies("inner") == 0
assert c.organisations.report("tide").direct == 15_000
```

## Scale IX · The square seal

Run `python3 -m living_wuxia --history` to play [The square seal](docs/scale-09.md). The last public Court road closed 2,190 years ago. The clerk at the far desk has lived through thirty of those years. Now he has a single minute to check a record for Yan.

Use `--history eras` to see the 24 ages, `--history timeline` for the Long Loom, `--history 8` for World Core Formation and `--history generations` to compare local and worldwide golden generations. [Historical dates and recollections](living_wuxia/history.py) follow the clocks in the actual campaign, including rate changes in nested worlds.

```python
from living_wuxia import ReedDate, YEAR
from living_wuxia.square_seal import ask_clerk, square_seal

c = square_seal()
assert c.history.date("sky", subject="road") == ReedDate(-2140, 1, 1)
assert c.intervals.span("service").elapsed == 30 * YEAR
assert c.history.memories("seal", "clerk")[0].age == 21
start = c.now
ask_clerk(c, "marks")
assert c.now - start == 73
assert c.known("yan", "marks") and not c.known("yan", "list")
```

## Run the examples

From this directory, use Python 3.11 or newer. Everything uses the standard library.

```sh
python3 -m living_wuxia
python3 -m living_wuxia --geography
python3 -m living_wuxia --people kiln
python3 -m living_wuxia --people valleys
python3 -m living_wuxia --people census
python3 -m living_wuxia --culture summer
python3 -m living_wuxia --culture beans
python3 -m living_wuxia --culture painting
python3 -m living_wuxia --culture oar
python3 -m living_wuxia --martial poles
python3 -m living_wuxia --martial panels
python3 -m living_wuxia --martial pines
python3 -m living_wuxia --martial blanket
python3 -m living_wuxia --anatomy roads
python3 -m living_wuxia --anatomy clay
python3 -m living_wuxia --anatomy coals
python3 -m living_wuxia --anatomy pearl
python3 -m living_wuxia --anatomy mask
python3 -m living_wuxia --progression paper
python3 -m living_wuxia --progression lamps
python3 -m living_wuxia --progression sleep
python3 -m living_wuxia --progression islands
python3 -m living_wuxia --progression shelter
python3 -m living_wuxia --inner stones
python3 -m living_wuxia --inner pears
python3 -m living_wuxia --inner moth
python3 -m living_wuxia --inner vale
python3 -m living_wuxia --inner flakes
python3 -m living_wuxia --inner embassy
python3 -m living_wuxia --inner winter
python3 -m living_wuxia --inner light
python3 -m living_wuxia --dao ladder
python3 -m living_wuxia --dao watch
python3 -m living_wuxia --dao rain
python3 -m living_wuxia --dao clay
python3 -m living_wuxia --dao coat
python3 -m living_wuxia --dao ink
python3 -m living_wuxia --dao flock
python3 -m living_wuxia --dao guest
python3 -m living_wuxia --dao star
python3 -m living_wuxia --dao thread
python3 -m living_wuxia --heaven terrace
python3 -m living_wuxia --heaven shrine
python3 -m living_wuxia --heaven orchard
python3 -m living_wuxia --heaven ferry
python3 -m living_wuxia --heaven drum
python3 -m living_wuxia --heaven kiln
python3 -m living_wuxia --heaven sixth
python3 -m living_wuxia --heaven judge
python3 -m living_wuxia --heaven lantern
python3 -m living_wuxia --heaven ghost
python3 -m living_wuxia --sect eaves
python3 -m living_wuxia --sect pier
python3 -m living_wuxia --sect court
python3 -m living_wuxia --sect market
python3 -m living_wuxia --sect verse
python3 -m living_wuxia --sect rooms
python3 -m living_wuxia --sect bells
python3 -m living_wuxia --sect hands
python3 -m living_wuxia --sect chestnuts
python3 -m living_wuxia --sect orchards
python3 -m living_wuxia --sect silk
python3 -m living_wuxia --sect roads
python3 -m living_wuxia --trade sword
python3 -m living_wuxia --trade wages
python3 -m living_wuxia --trade lamp
python3 -m living_wuxia --trade silk
python3 -m living_wuxia --trade jar
python3 -m living_wuxia --trade geese
python3 -m living_wuxia --trade antler
python3 -m living_wuxia --trade soundings
python3 -m living_wuxia --trade reed
python3 -m living_wuxia --trade broth
python3 -m living_wuxia --trade fish
python3 -m living_wuxia --trade lamps
python3 -m living_wuxia --trade cups
python3 -m living_wuxia --trade song
python3 -m living_wuxia --trade clappers
python3 -m living_wuxia --trade receipt
python3 -m living_wuxia --beasts ash
python3 -m living_wuxia --beasts grotto
python3 -m living_wuxia --beasts ray
python3 -m living_wuxia --beasts otters
python3 -m living_wuxia --beasts salt
python3 -m living_wuxia --beasts kite
python3 -m living_wuxia --beasts names
python3 -m living_wuxia --beasts bell
python3 -m living_wuxia --beasts shadow
python3 -m living_wuxia --beasts seal
python3 -m living_wuxia --beasts fans
python3 -m living_wuxia --beasts plum
python3 -m living_wuxia --beasts stone
python3 -m living_wuxia --beasts tide
python3 -m living_wuxia --beasts ferry
python3 -m living_wuxia --beasts bounty
python3 -m living_wuxia --beasts stars
python3 -m living_wuxia --politics stakes
python3 -m living_wuxia --politics fish
python3 -m living_wuxia --politics sleep
python3 -m living_wuxia --politics plain
python3 -m living_wuxia --politics tiles
python3 -m living_wuxia --politics arch
python3 -m living_wuxia --politics ford
python3 -m living_wuxia --politics causeway
python3 -m living_wuxia --politics chests
python3 -m living_wuxia --politics ribbon
python3 -m living_wuxia --politics song
python3 -m living_wuxia --politics fires
python3 -m living_wuxia --politics wagons
python3 -m living_wuxia --politics roof
python3 -m living_wuxia --politics lake
python3 -m living_wuxia --politics truce
python3 -m living_wuxia --politics roll
python3 -m living_wuxia --politics kilns
python3 -m living_wuxia --politics shelf
python3 -m living_wuxia --politics shade
python3 -m living_wuxia --explore steam
python3 -m living_wuxia --explore plums
python3 -m living_wuxia --explore horses
python3 -m living_wuxia --explore cups
python3 -m living_wuxia --explore quarry
python3 -m living_wuxia --explore cakes
python3 -m living_wuxia --explore gong
python3 -m living_wuxia --explore wedding
python3 -m living_wuxia --explore lip
python3 -m living_wuxia --explore reed
python3 -m living_wuxia --explore memory
python3 -m living_wuxia --explore print
python3 -m living_wuxia --explore tortoise
python3 -m living_wuxia --explore frost
python3 -m living_wuxia --explore silk
python3 -m living_wuxia --explore pear-skin
python3 -m living_wuxia --explore sleeves
python3 -m living_wuxia --explore endings
python3 -m living_wuxia --explore boats
python3 -m living_wuxia --explore screen
python3 -m living_wuxia --explore yards
python3 -m living_wuxia --explore shadows
python3 -m living_wuxia --explore board
python3 -m living_wuxia --live nan
python3 -m living_wuxia --live shoes
python3 -m living_wuxia --live courier
python3 -m living_wuxia --live draw
python3 -m living_wuxia --live elder
python3 -m living_wuxia --live antlers
python3 -m living_wuxia --live wake
python3 -m living_wuxia --live pickles
python3 -m living_wuxia --live edge
python3 -m living_wuxia --live hinge
python3 -m living_wuxia --live reminder
python3 -m living_wuxia --live lamps
python3 -m living_wuxia --live heel
python3 -m living_wuxia --live plum-wood
python3 -m living_wuxia --live fare
python3 -m living_wuxia --live crest
python3 -m living_wuxia --live lantern
python3 -m living_wuxia --balance willow
python3 -m living_wuxia --balance south
python3 -m living_wuxia --balance block
python3 -m living_wuxia --balance flag
python3 -m living_wuxia --balance flood
python3 -m living_wuxia --balance pin
python3 -m living_wuxia --balance cord
python3 -m living_wuxia --balance belt
python3 -m living_wuxia --balance wind
python3 -m living_wuxia --balance siege
python3 -m living_wuxia --balance bell
python3 -m living_wuxia --balance circuits
python3 -m living_wuxia --balance returns
python3 -m living_wuxia --balance herons
python3 -m living_wuxia --balance anchors
python3 -m living_wuxia --balance basin
python3 -m living_wuxia --balance granary
python3 -m living_wuxia --balance bread
python3 -m living_wuxia --realm 8
python3 -m unittest discover -s tests
```

In the first example, after 25 reference minutes the three local readings are 25, 75 and 150. The gate has just closed. Its next opening is minute 80, with arrival at 84. The courier hears a report from the pilot. Only the keeper has the explanation.

The geography example opens at 09:00 at Willowwake. Mei has an old road sheet. The keeper knows the ford is flooded. Each row below is a preview to Shell Bell Quay.

| Choice | Arrival | What matters |
|---|---|---|
| South road on Mei’s map | 15:30 | The road sheet predates the flood. |
| Walk via Teacup Hollow | 19:00 | Both hill paths are still open. |
| Midday boat | 16:00 | Three hours remain before boarding. |
| Direct flight at 40 km/h | 09:30 | The 20 km crossing takes thirty minutes aloft. Ten minutes of endurance will leave the destination out of reach. |

The same example finds three addresses called Bell Court. The lift goes straight past Apricot Walk. A visitor bound for the paper yard can walk along the rim and descend the west stair in 35 minutes.

## Phase I · Use a chronicle

```python
from fractions import Fraction
from living_wuxia import Chronicle, Passage

c = Chronicle()
c.add_world("Shore")
c.add_world("Mine", 3, parent="Shore")
c.add_world("Pool", 2, parent="Mine")
c.link("stair", Passage("Shore", "Mine", first_opening=20,
                        period=60, opening_duration=5, transit_duration=4))
c.establish("signal", "A worn peg delayed the bell.")
c.tell("runner", "signal", "forewoman", "The basket descended late.")
c.advance(120)
c.change_rate("Mine", 1, "The wheel stopped")
c.advance(120)
assert c.reading("Mine") == 480
assert c.reading("Pool") == 960
assert c.ratio("Pool", "Shore") == Fraction(1, 2)
assert c.preview("stair").entry == 260
assert c.known("runner")[0].statement == "The basket descended late."
resumed = Chronicle.loads(c.dumps())
assert resumed.now == 240
```

Use an integer or a Fraction for time. A parent must exist before a dependent clock can be anchored. A rate change takes effect at the current instant and changes the future pace of dependants. A passage between worlds has its own schedule in reference minutes. The closing instant excludes entry. Admitted travellers can finish crossing. Give the return direction its own route.

The keeper decides access, cargo, costs, exposure, interruptions and whether to go. Previewing a passage spends nothing. Split an advance at a consequential change. World clocks run at positive rates. The GM handles interrupted crossings, changes of intention and encounters.

The calendar helpers in [calendar.py](living_wuxia/calendar.py) use signed year labels without a year zero. Negative one immediately precedes year one. The difference between the same anniversary in years 1 and 51 is 50.

## Phase II · Plan and resolve a journey

```python
from living_wuxia import Environment
from living_wuxia.examples import reed_sky

c = reed_sky()
a = c.atlas
a.locate("Mei", "willowwake", reason="Staying at the ferry market")
a.report("Mei", "south-road", "Old road sheet")
c.advance(540)
a.set_environment("ford", Environment(
    "willowwake", "Flood", "Blue silt", "A tributary overtopped its banks",
    ("south-road", "south-road-return"), closed=True,
), reason="Flood at the ford")

assert a.plan("willowwake", "quay", observer="Mei").arrival == 930
detour = a.plan("willowwake", "quay")
assert [leg.route for leg in detour.legs] == ["ridge", "cuttings"]
assert c.now == 540

# After Mei learns of the flood and chooses the hill path, play to the village.
a.report("Mei", "south-road", "A soaked carter")
a.travel("Mei", detour.legs[0])
assert a.position("Mei") == "hollow"
assert c.reading("sky") == 780
```

Each chronicle owns its [atlas](living_wuxia/atlas.py). Use permanent keys for places. A name can match several places. Record landmarks, residents, water, shelter and local knowledge as they become relevant. Use `revise_place` when a place changes and `revise_route` when a connection moves. Update both directions if both change. A bridge or new gate needs its own route.

**Time and distance.** Local routes use local minutes and kilometres. A fixed duration includes ordinary travel conditions. For distance alone, give a demonstrated speed in km/h through `speeds`. Add any approach, landing and recovery separately. A route can leave immediately, follow a finite list of departures, or repeat that list over a period. Boarding at the exact departure time counts. Previewing assumes the current conditions persist and waiting is possible.

**Travel decisions.** Give `plan` the modes the traveller can use and any relevant `tags`, such as `full-width-cart` or `orchard-permission`. Use the same units for `load` and route capacity. The GM handles unusual access, trespass, payment and risk. Use `allowed_routes` to restrict a search. If no itinerary is feasible, the planner returns `None`. The earliest route is one option and never moves anyone.

**Exertion.** Use `set_budget` to record remaining minutes in a mode. Pass `actor` when planning with those reserves. A temporary `limits` value can tighten a stored budget for one request. Each committed leg consumes its travel time including delays. Waiting advances the world without consuming that budget. The keeper records actual recovery. Unspecified budgets impose no limit.

**Movement.** Call `travel` with one uninterrupted leg and the actual tags, speeds, load and temporary limits. It checks the traveller’s position and the live route again. An unavailable leg raises `ValueError` without spending time. It converts waits and travel into reference time once. If a scene intervenes, advance only to the interruption, record the position and exertion, then replan. Plan each side of a world passage separately.

**What people know.** With no observer, the planner sees the keeper’s map. Supply `observer` to use only that person’s latest report for each route. Earlier accounts remain available in `reports`. A default `report` copies the whole route and its current conditions. Supply both a limited `Route` and `Conditions` for an incomplete or mistaken account. Use `copy_report` to pass on an existing version. Copies keep the original survey identifier, so two copies can be recognised as one source. Only narrate what a traveller can actually sense.

**Weather and territory.** Each environment records a perceptible sign and a private cause. Its effects apply to the listed routes. Delays add together and any closure blocks the route. Keep rain and a washed-out ford separate so clearing skies leave the damage in place. Record interests with `set_claim` and look them up by place and layer. A right to collect tolls can coexist with another family’s ownership of the planks. The keeper decides enforcement and records its practical consequences.

## A shared spirit vein

```python
from dataclasses import replace
from living_wuxia import Vein
from living_wuxia.examples import reed_sky

c = reed_sky()
a = c.atlas
a.add_vein("mist", "hollow", Vein(reserve=30, capacity=60, renewal=2, outlet=4))
a.set_draw("mist", {"drying floor": 2, "baths": 1}, reason="The baths open")
assert a.preview_flow("mist", 60).shortage_at == 30
c.advance(30)
assert a.vein("mist").reserve == 0
assert a.delivered("mist") == {"drying floor": 60, "baths": 30}
a.revise_vein("mist", replace(a.vein("mist"), renewal=4), reason="Spring thaw")
c.advance(10)
assert a.vein("mist").reserve == 10
```

Use one consistent local unit for a vein. Renewal, outlet and simultaneous draws are rates per local minute. `preview_flow` accepts reference minutes and reports the first shortage as an offset in local minutes. Actual delivery advances with the chronicle, including time spent travelling elsewhere. Excess above capacity spills away. When supply falls short, branches share in proportion to demand. To model priority or negotiated shifts, change draws at each decision. The keeper decides how the qi manifests, which practices it suits and who can recognise the cause of a cold drying floor.

## Assumptions in the optional examples

The [two maps](living_wuxia/examples.py) contain 15 places and 34 directed routes. Minute zero is midnight. The ferry runs from 06:00 through 17:30. The return tow leaves at 06:00. Allow 5 hours 15 minutes down from Dapple Pass and 5 hours down through the orchard. The orchard example assumes open gates. The lift descends on the hour and ascends on the half hour, taking 12 minutes each way. The narrow turn is on the upper stair. For a capable flier the two balconies are directly aligned across a 60 m drop. These choices fill gaps in the examples. The keeper can change them. The maps leave the sea crossing between the two regions unexplored.

## Phase III · People, bodies and populations

[The Phase III guide](docs/phase-03.md) includes playable situations, Python examples, and the limits of each ruling. The optional examples stop before the next consequential decision.

| Run with | What the keeper can check |
|---|---|
| `--people kiln` | Qiao Lan controls two bodies. While she talks, her clay hands keep their grip. Lu An can act independently. |
| `--people valleys` | Of 24 qualified local guides, 15 are at rehearsal. Of three in Frost Gorge, one is busy. A deadline of 08:30 leaves one candidate. |
| `--people census` | Willowwake has 4,200 usual residents, 4,940 people overnight and 6,040 at noon during the fair. |

The atlas owns each body's location. `c.people` keeps the identities, histories, attention, experience and qualifications of named individuals. `c.censuses` records dated estimates or counts for whole populations. A visitor can be present without becoming a resident. A single person can have two homes, three bodies and one place on a regional roll.

## Phase IV · An evening at the Little Summer

On the sixth evening Nan keeps the door in her coat. The oven is out, Diao is absent and somebody has left a book under a table. The [Phase IV guide](docs/phase-04.md) shows how to play the games, follow the source of a rumour and keep household duties separate from personal beliefs. The keeper chooses what happens next.

| Run with | Where the example stops |
|---|---|
| `--culture summer` | Nan offers to take a message. The workshop is ten minutes away. |
| `--culture beans` | Old Luo has sealed his first move. The guest has all six beans. |
| `--culture painting` | The first drawing is folded away. Two line ends cross the crease. |
| `--culture oar` | An unlit lamp stands on the shore. Two people have been asked to help. |

These commands print a scene and optionally save it. Continue in conversation using the Python calls in the guide. The keeper handles descriptions, intent, difficult actions, costs, consent and the passage of time. A scheduled visit never moves the visitor.

## Phase V · From the practice yard to the winter letter

A ferry pupil wants to try a rescue grip. A captain has to get two painted screens to a theatre. In the north a writer leaves the wrestling yard before the deciding bout. The [Phase V guide](docs/phase-05.md) follows the choices and shows how to continue each opening in Python.

| Run with | Where the example stops |
|---|---|
| `--martial poles` | Lin has agreed to the chalk deck exercise. Tao wants a say in how to cross. |
| `--martial panels` | Reed can take the dawn boat or risk the ford. Both panels are still at the rack. |
| `--martial pines` | Three wrestlers have put down their names. A local can still enter. |
| `--martial blanket` | Yun leads by one mark. Dal can still take the winter rooms. |

A martial reputation belongs to a particular circle. The keeper can follow what a learner has actually done, who saw it and which version reached the next village. A formal challenge can end at the invitation. A delivery without a fight can be the beginning of a career.

## Phase VI · What a body can carry

A boatwoman can work a shift without completing her school's circuit. A potter can live for years with the wrong affinity on the school roll. The [Phase VI guide](docs/phase-06.md) shows how to check a proposed use, record what it costs and decide what the witnesses actually learnt.

| Run with | Where the example stops |
|---|---|
| `--anatomy roads` | A drifting log threatens Tan Su's pole. The cuff can disperse one light shock. |
| `--anatomy clay` | Yi Lan has a rehearsal in two hours. Master Dai wants to try one more bowl. |
| `--anatomy coals` | The fuel cart is late and a tea merchant wants two cups nobody can tell apart. |
| `--anatomy pearl` | A grandmother offers the pearl of first snow. Her granddaughter only wants the tune. |
| `--anatomy mask` | A funerary mask has lost two names. A retired actor offers to take one of the parts. |

Use only the anatomy relevant to the action. The keeper can describe an ordinary shift in a line. For a disputed feat, check current reserves, routes, support and evidence of practice. The examples leave choices, consequences and advancement to the people at the table.

## Phase VII · The twenty realms

Use `python3 -m living_wuxia --realm 8` to look up World Core Formation. Any rank from 1 through 20 gives the central achievement, an example, a limit, lifespan guidance and a question the keeper can ask. This lookup needs no campaign. The [Phase VII guide](docs/phase-07.md) follows five independent lives through different kinds of change.

| Run with | Where the example stops |
|---|---|
| `--progression paper` | A porter stops spilling paste and gets an invitation to dance. Will the new balance last away from the shop? |
| `--progression lamps` | A hundred lamps are burning. A runner needs one light away from the yoke. |
| `--progression sleep` | Six of eight returns held through a casting. A 152-year-old bell founder would like a night's sleep. |
| `--progression islands` | Two surviving islands face the first tide. A town occupies the old repair site. |
| `--progression shelter` | An immortal innkeeper has a door into a slower world. A guest needs to catch the post home. |

Use the training record for work completed and outstanding difficulties. Establish a crossing from what the person can sustain. A temporary seal, impaired structure and genuine loss have different histories. A new lifespan estimate counts the years already lived.

## Phase VIII · Inner Worlds

The [Phase VIII guide](docs/phase-08.md) follows life on both sides of a boundary. Start with one of these eight independent openings. Each prints a single perspective. The guide contains private explanations, alternative histories and examples for continuing a session.

| Opening | Decision |
|---|---|
| `--inner stones` | Five quiet evenings remain. Can a millwright make seven pieces of jade sing? |
| `--inner pears` | Bei promised twenty-four baskets. Only eighteen can leave fresh. |
| `--inner moth` | Wu Shun is waiting at the quay. The book opens in two inner days. |
| `--inner vale` | A painter receives an invitation to bring a ferry stitched on her sleeve to the coast. |
| `--inner flakes` | A warning of uncertain meaning appears on a blade in the middle of a ceremonial bout. |
| `--inner embassy` | A courier carries gifts, an envoy proposes a border and the tortoise bearing the gate wants to go home. |
| `--inner winter` | Three generations of farmers have prepared for an alchemist's second withdrawal. |
| `--inner light` | For the first time in ten festivals the reflection in a tea bowl turns green. |

`interiors` keeps dated changes to a world and its local conditions. `gates` applies directed crossings to existing schedules and attention. `harvest` follows a picking through division, storage, loss and delivery. `discoveries` records who learned a method, what it requires and what survived a trial elsewhere. Changes of host, realm, government and knowledge each need their own evidence.

## Phase IX · Dao, laws, supernatural abilities, manifestations and transformations

The [Phase IX guide](docs/phase-09.md) follows ten independent openings from the first quiet footstep to the last note of a dying star. It includes keeper information and optional continuations. Each command shows one person's perspective.

| Opening | Decision |
|---|---|
| `--dao ladder` | An acrobat wants to trade for a skill the student discovered by mistake. |
| `--dao watch` | The chain at the sluice is moving. The guard practised with rope. |
| `--dao rain` | A courier can pass through brass mesh as rain. The sealed score is another matter. |
| `--dao clay` | A clay messenger has one sentence left. The captain has two ferries. |
| `--dao coat` | A courier has tested the road on a donkey. Two carts of wedding noodles are waiting. |
| `--dao ink` | Two versions of the same order name different landings. |
| `--dao flock` | An awakened crane spots a rider in the fog and wants an answer. |
| `--dao guest` | The innkeeper promises safety from drawn steel. A knife already lies beside the melon. |
| `--dao star` | Two immortals, twelve lost ships and one unbroken note. |
| `--dao thread` | An immortal offers a mender an estate if she can find his teacher's final stitch. |

`paths` records how practitioners reached their interpretations and what a lesson conveyed. `arts` checks a body's real means and preserves each working. `forms` tracks changes, returns, costs and additional vessels. `laws` records the exact point of conflict, the keeper's ruling and any interrupted work. Technique mastery, personal understanding, public recognition and realm remain separate.

## Phase X · Heaven, tribulations, karma, souls and reincarnation

Read the [Phase X guide](docs/phase-10.md) for the review, alternative histories and worked continuations. Each opening shows only what one person knows. The guide includes the keeper's answers.

| Command | Opening |
|---|---|
| `--heaven terrace` | An old god has been invited to dance. Someone must listen for falling stone. |
| `--heaven shrine` | The priest knew the nightmare. The sleeper wakes in peace. The painter comes knocking. |
| `--heaven orchard` | A swordswoman saved a boy. His grandmother has brought two family seals. |
| `--heaven ferry` | Two diviners see an empty boat. They disagree about the passengers. |
| `--heaven drum` | A canopy can turn aside every strike. The clay bell still needs the sound. |
| `--heaven kiln` | Twelve kilns cool in time with a potter's first attempt to form a World Core. |
| `--heaven sixth` | A dead teacher sets out a sixth bowl. Four hands have written “traitor” in the ledger. |
| `--heaven judge` | A ferry rope snaps. A deckhand reaches for the last dry fold of a spirit's fan. |
| `--heaven lantern` | The widow's lamp has found the same noodle shop for eight years. Tonight a boy takes it inside. |
| `--heaven ghost` | A voice under the wedding raft asks for a proper seat and a singer's wage. |

`heaven` keeps offices, petitions, hearings and signs. `karma` follows the people affected by a deed, the rights they can use and the terms of supernatural bonds. `readings` separates an image from its interpretation and traces common sources. `ordeals` tracks danger, timing and the conditions of transformation. `souls` follows an established continuity, the actual means of intervention and the memories a new life can carry. The keeper resolves the causes and the player chooses whom to follow.

## Phase XI · Sects, ancient families, organisations and institutional life

The [Phase XI guide](docs/phase-11.md) reviews the chapter and follows twelve openings through decisions, discoveries, disappointments and changes of household. Start with one observer below. The guide contains keeper information.

| Command | Opening |
|---|---|
| `--sect eaves` | The gate may close. The cook has thirty protected guests and sixty bowls of rice. |
| `--sect pier` | The mirror measured a still body. The applicant draws qi on a turn. |
| `--sect court` | Xiong flew over the false turn. A novice still needs to understand it on foot. |
| `--sect market` | A fox tries to give directions to customers who have human noses. |
| `--sect verse` | A guide’s old recording gives a route that runs straight into a tree. |
| `--sect rooms` | Three pupils need different things from the last two quiet chambers. |
| `--sect bells` | The mountain chime still rings. The shepherd’s goats refuse to follow it. |
| `--sect hands` | Two pairs carry a paper pavilion through the rain. Someone wants its ribbon. |
| `--sect chestnuts` | A groom stands accused of teaching a step the breeders claim as their own. |
| `--sect orchards` | The heir owns the land. A foster sister knows the song that brings the cliffs together. |
| `--sect silk` | The ancestral loom needs a blood key and a reader of a lost court language. |
| `--sect roads` | Two departures, three available guides and a fourth pair of hands at the market. |

`institutions` keeps charters, roles, decisions and dated assessments of standing. `admissions` records what an applicant demonstrated, which terms people accepted and who received a place. `rosters` checks real timetables, qualifications and room features. `commissions` keeps the agreed work, field events, reports and judgements separate. `households` follows kinship, succession, property, payment and marriage through changes of generation. These services reuse the existing people, gifts, calendars, travel, martial arts, proposals, harvests and discoveries.

## Phase XII · Economy, professions, industry and Free Creation

The [Phase XII guide](docs/phase-12.md) follows a sword from an immediate offer to a possible commission sale, a painted flock through a failed test and a kiln order through two local calendars. Run `python3 -m living_wuxia --trade` for the sword or choose one of sixteen independent openings.

| Command | Opening |
|---|---|
| `--trade sword` | Take cash now or consign a blade with a swollen sheath. |
| `--trade wages` | Five days without boats put the house payment in doubt. |
| `--trade lamp` | Keep a little light aboard or sell inspected lamp stones. |
| `--trade silk` | Choose a buyer after a wet landing and settle the freight. |
| `--trade jar` | Bid for a glaze, a remedy or a mourning inscription. |
| `--trade geese` | A paid sample outlasts the guest rotation. |
| `--trade antler` | Test the first cast antler under supervision. |
| `--trade soundings` | Two navigators must date a safe channel. |
| `--trade reed` | A porter needs to feel the very knock her yoke muffles. |
| `--trade broth` | The fire students are hungry and the ice boat is late. |
| `--trade fish` | A child wins the instructor’s new game by lifting the bird. |
| `--trade lamps` | A second tuner can finish ten lamps. Eight have buyers. |
| `--trade cups` | Carry eighteen cups through two nine-place openings. |
| `--trade song` | A singer sets terms as the last three cups fall silent. |
| `--trade clappers` | A buyer wants ten pairs of clappers that speak to one mountain. |
| `--trade receipt` | An immaculate repair could cost a widow her proof of payment. |

`markets` handles local purchases, inspected stones, physical custody, auctions, advances and actual payments. `professions` links a worker’s contribution to a course, a job or a creation. `creation` records a design, consumes materials, tests particular functions and follows preparations or enduring powers. `workshops` follows a production run through losses, storage, shipment, inspection and settlement. A player can invent a new profession, product or market. The keeper decides what people will accept and who hears about it.

## Phase XIII · Spirit beasts, supernatural ecology and natural treasures

The [Phase XIII guide](docs/phase-13.md) follows living individuals from first evidence through evolving abilities, negotiated relationships and long absences. Start with `python3 -m living_wuxia --beasts` to investigate the ash kiln or choose one of seventeen independent openings.

| Command | Opening |
|---|---|
| `--beasts ash` | Three reports lead to a hot wall, a pale tail and two sets of small tracks. |
| `--beasts grotto` | A quiet gourd leads into a dispute over a working quarry. |
| `--beasts ray` | The city moved while its oldest visitor slept. The warning bells still ring. |
| `--beasts otters` | An otter needs a new way to carry air around a square corner. |
| `--beasts salt` | A salt horn can keep the road open or feed a hungry calf. |
| `--beasts kite` | A stranded chick has parents, a favourite tune and a future of its own. |
| `--beasts names` | A guardian hears only the names the steward reads. |
| `--beasts bell` | A silent bell can mean sleep, distance or a severed link. |
| `--beasts shadow` | One shadow can shelter only one storm bird at a time. |
| `--beasts seal` | A seal can hold a snow hound at the boundary. His loyalty is his own. |
| `--beasts fans` | A lens maker must account for rain, rivals and the trees that guide a herd. |
| `--beasts plum` | One ripe plum holds a sound two families want. |
| `--beasts stone` | Opening the banks could destroy the very effect that makes a stone valuable. |
| `--beasts tide` | A frightened flock can cross at the cost of a winter crop. |
| `--beasts ferry` | A sideways pull catches two bright parasols in still water. |
| `--beasts bounty` | Five adults are known. The court pays for any one jaw. |
| `--beasts stars` | An inner navigator tries to predict the turn of a sky. |

`beasts` keeps species, individual histories, learned responses and evidence for change. `traces` preserves the signs an observer actually found. `companions` follows a creature’s choices, care, shared signals and the people a guardian recognises. `wilds` connects living places to delayed disturbances and counted harvests. `hunts` tracks distinct individuals, prey cues, the cost of a strike and the proof behind a bounty. The keeper judges causes and consequences. Reuse the existing body, gift, cultivation, soul and Inner World records for each creature.

## Phase XIV · Politics, kingdoms, warfare and territorial development

A carpenter has the king’s thumbprint and enough money for the first instalment on four beams. Start with `python3 -m living_wuxia --politics` or choose one of twenty openings. The [Phase XIV guide](docs/phase-14.md) connects the [full chapter](rules/phase-14.txt) to the [court](docs/court-guide.md), [district](docs/district-guide.md) and [field](docs/field-guide.md) guides. Keep the continuations private until a player has earned the relevant information.

| Command | Opening |
|---|---|
| `--politics stakes` | The royal warrant reaches the village before a second rider. |
| `--politics fish` | A widow brings a year of mooring receipts into the hearing room. |
| `--politics sleep` | A ruler has time to hear only part of a century of petitions. |
| `--politics plain` | A rider’s command ends when the last household arrives. |
| `--politics tiles` | An honest witness identifies a blue sleeve. Two courts want different proof. |
| `--politics arch` | A bridge gift and a winter shelter compete for the same last five hundred copper. |
| `--politics ford` | A teacher and a dye merchant each need the village’s last roof timbers. |
| `--politics causeway` | A cultivator can raise the road before tea. Who will lift the first cart onto it? |
| `--politics chests` | A pilgrim can cross for four copper. The envoy refuses to part with his baggage. |
| `--politics ribbon` | Transport across a tortoise’s shell leaves an argument over the pier. |
| `--politics song` | A sea serpent signs a proposal. The harbour has yet to vote. |
| `--politics fires` | Six market sheets agree about the fires on the summit. |
| `--politics wagons` | An estate promises a hundred hands. Eighty answer and ten more bowls appear. |
| `--politics roof` | One keeper can shelter either camp. The passage opens on the hour. |
| `--politics lake` | Both escorts can take the terrace. Neither has brought a reader. |
| `--politics truce` | The two valleys might agree on water. A third wants its mules back. |
| `--politics roll` | The surgeon, the baker and the prison clerk each know a different part of the story. |
| `--politics kilns` | A displaced potter can restore a shuttered bathhouse, but her neighbours still need a home. |
| `--politics shelf` | An old frontier tower has become a library. A soldier’s grandson sends a parcel. |
| `--politics shade` | A lawful bounty leaves the court enough to cover eight of nine boats. |

`courts` follows delegations, motions, succession, warrants and movements. `justice` connects heard evidence to separate proceedings, enforcement and appeals. `diplomacy` keeps the exact terms, parties, reports, war aims and reasons for withdrawal. `districts` connects receipts, restricted accounts, public works and local services to the existing markets and places. `forces` follows people, provisions, field commitments and the outcome of each objective. The keeper decides what an act accomplishes and who actually hears about it.

## Phase XV · Exploration, opportunities, inheritances and activities

A petal moves underneath the ice. A carpenter is asking about the dogs at the old mill. Start with `python3 -m living_wuxia --explore` for the first frost or choose a different visit below. Each command opens a scene through one person's eyes. The [Phase XV guide](docs/phase-15.md) contains private continuations for the [full chapter](rules/phase-15.txt), with separate guides to [expeditions](docs/expedition-guide.md), [inheritances](docs/inheritance-guide.md) and [games and gatherings](docs/gathering-guide.md).

| Command | Opening |
|---|---|
| `--explore steam` | An ivory seal has gone missing from the west alcove. |
| `--explore plums` | An ink stroke breaks halfway up the road to the monastery. |
| `--explore horses` | A boy, a clerk and a scholar disagree about why the bronze horses drink. |
| `--explore cups` | One potter needs help before noon. A neighbour can get there first. |
| `--explore quarry` | The reed boat fits three upright travellers or one pilot and a reclining passenger. |
| `--explore cakes` | After two days, twelve portions remain. Eight walkers need sixteen to get home. |
| `--explore gong` | The last dry crossing leaves before the cranes answer the evening gong. |
| `--explore wedding` | A caravan and a scholar part company before a wedding in the last district. |
| `--explore lip` | Two masters dispute the third turn. The fisher family needs its gauge back. |
| `--explore reed` | A reed whistle opens a city for one minute. A new tutor waits outside. |
| `--explore memory` | An offered memory will outlive its teacher. The body receiving it still has limits. |
| `--explore print` | A travelling print passes between owners while a printer’s debt survives. |
| `--explore tortoise` | A tortoise chooses whom to train. Her workshop carries an unfinished commission. |
| `--explore frost` | A carpenter searches for a measuring rod at a spring that blooms under ice. |
| `--explore silk` | Old Dust offers to move one nursery while the release stones still hold. |
| `--explore pear-skin` | Learn to feel two temperatures and cut open a practice pear the next morning. |
| `--explore sleeves` | A laundry wager turns on which rings still cover copper at the final beat. |
| `--explore endings` | A table of brewers can give an old story a new ending and earn dinner tomorrow. |
| `--explore boats` | The last boat home earns a privilege that the fastest cannot win. |
| `--explore screen` | A workshop hides inside a concert. A good ear can earn next week’s invitation. |
| `--explore yards` | Three schools compete on the mats. The crowd votes on what to learn. |
| `--explore shadows` | A painter has a season to spare and no commission to fulfil. |
| `--explore board` | A returned library game is missing three counters. A child offers beans. |

## Phase XVI · Autonomous simulation, continuity, narrative and presentation

A visitor has left a sketch on the table above a public oven. At 17:10 Nan is waiting for an answer. Open `python3 -m living_wuxia --live` to return to that moment. The [Phase XVI review and keeper’s guide](docs/phase-16.md) develops the [full nineteen sections](rules/phase-16.txt) alongside the guides to [character creation and panels](docs/life-guide.md), [independent lives and time skips](docs/interval-guide.md) and [private saves, corrections and handovers](docs/archive-guide.md).

| Command | Opening |
|---|---|
| `--live nan` | Nan has two fingers on a folded sketch. A hot cake is due home by six. |
| `--live shoes` | A caller below the shutters pronounces every syllable of your name. |
| `--live courier` | Lu Yan has ten minutes to buy noodles and make the crossing. |
| `--live draw` | A school draws its first intake from three fishing communities. |
| `--live elder` | A retired sword teacher receives a request from a former pupil. |
| `--live antlers` | Three accounts of a rain elk reach the keeper before the animal does. |
| `--live wake` | A teacher sees a pupil evade the paper spear and offers a theory. |
| `--live pickles` | The last bowl is on the counter. An upstairs latch clicks twice. |
| `--live edge` | Two men disagree about one blade and a child needs collecting. |
| `--live hinge` | A worker names a price. The pawnbroker has yet to answer. |
| `--live reminder` | A hinge maker has two hours of work and a reminder before a friend's match. |
| `--live lamps` | A reader goes into seclusion while someone outside pays for the lamps. |
| `--live heel` | An escort teaches a turn that keeps a passenger safe, then leaves a classmate to help. |
| `--live plum-wood` | Twenty years inside a seed store pass while an old friend starts a different life outside. |
| `--live fare` | One ferry crossing appears twice in the ledger. There is still time to ask for a bed. |
| `--live crest` | A companion offers a closed case from the theatre. A question hangs in the air. |
| `--live lantern` | Return to the library at the exact moment before the first bean is played. |

### Return without spending a minute

Choose a fresh filename under the ignored `saves` directory. These commands use a sample journal. The first opens the scene and saves it once. The remaining commands are read only.

```sh
mkdir -p saves
python3 -m living_wuxia --live nan --save saves/oven.json
python3 -m living_wuxia --resume saves/oven.json --purse
python3 -m living_wuxia --resume saves/oven.json --recall visitor
python3 -m living_wuxia --resume saves/oven.json
```

The purse shows 17 coppers at 17:10. The final scene still ends on Nan’s question. For Lu Yan, save `--live courier` and inspect it with `--resume saves/yan.json --record narrow` or `--record classic`. Use the matching filename. The CLI also accepts a complete private handover directory from `Archive.transfer_book` with its matching rules. For a handover made before Phase XVII, use `--resume saves/earlier --through 16` to check that exact set of earlier pages. Use `--through 17` for the complete pre-scale edition. Use `--through 18`, `--through 19` or `--through 20` for editions through Scale I, II or III respectively. Use `--through 21` for Scale IV. Use `--through 22` for Scale V. Use `--through 23` for Scale VI, `--through 24` for Scale VII and `--through 25` for Scale VIII. The current rule set through Scale IX is selected by default. When a current stopping point is missing, the keeper must recover it from the last reliable exchange. The reader never starts a replacement life.

The command line shows an opening or an existing view. Continue the conversation with the keeper. Use the guide’s Python operations to settle further choices, save revisions and move a campaign between chats. No fictional time passes between requests.

## Phase XVII · One morning in Willowwake

Your cousin is holding out a wooden blade. Teacher Fang is still rubbing a dusty footprint off her shoulder. You can see the ferry from the yard, and you have somebody else's parcel to take home before noon.

`python3 -m living_wuxia --balance` opens at 09:20. The [full guide](docs/phase-17.md) follows the choices and includes an example that carries the library game through four chapters. These openings are independent. Use `--save` with a fresh filename and `--resume` to inspect the same point later.

| Opening | Where play resumes |
|---|---|
| `--balance willow` | At 09:20 a cousin holds out a wooden blade. The ferry leaves in ten minutes. |
| `--balance south` | The return fare is paid. The staff and parcel are still in your hands. |
| `--balance block` | Gan has signed for the parcel. His next request is a separate decision. |
| `--balance flag` | The teacher has agreed to a second demonstration. How do you take the weight? |
| `--balance flood` | Both ferries stop. The ink seller is still expecting you. |
| `--balance pin` | The shutter holds, but the pin sticks. Are two eggs worth another hour? |
| `--balance cord` | A wet grip, a familiar rival and one chance to hook the red cord. |
| `--balance belt` | A belt caught one thread too far to the left. Who judges tomorrow? |
| `--balance wind` | Five wind steps remain after a rest. The shoulder still catches. |
| `--balance siege` | The supply line breaks halfway through a two-hour siege. |
| `--balance bell` | On the third morning, a singer has to decide what a damaged voice can still do. |
| `--balance circuits` | Two school standards rise from eight to twelve. Six routes are real. |
| `--balance returns` | A pupil and teacher count the same twelve landings differently. |
| `--balance herons` | A school with sixty beds advertises three hundred pupils. |
| `--balance anchors` | The lake has risen over the next twelve anchor sites. |
| `--balance basin` | A drowned mill turns in a chipped family rice basin. |
| `--balance granary` | Stone Aunt has saved the crowd. Who will keep the next roof standing for eighty winters? |
| `--balance bread` | A game carried from Phase XIV acquires a second rule on the lid of a bean tin. |

When a comparison is warranted, the optional d20 method uses the seven terms in section 39. `--odds 11` means an eleven or better is required for full success. This command counts faces without drawing one. Keep any undisclosed defence and the reasons behind it in the private journal. A different method already agreed for a campaign can continue.

## Preserve a session

The private JSON journal contains all established facts, changes and accounts. The keeper can inspect any of them. Give a player only the appropriate account text. The observer view is a storytelling aid in trusted code. Access control remains the host’s responsibility. Use a neutral subject name for reports. Give later facts new keys to preserve earlier events.

Use `python3 -m living_wuxia --save saves/example.json` after creating the local `saves` directory. The example writes a new file, checks it by reading it back and refuses an existing path. Keep private journals outside public commits. The example never uses a real player's save.

Combine `--save` with any example. The optional future in the valleys demonstration uses a separate copy. The saved session remains at the first rehearsal. The reader accepts the earlier seventeen journal versions, `lw-18` for charted worlds, `lw-19` for measured globes and surveys, `lw-20` for regions and terrain, `lw-21` for linked population records, `lw-22` for practitioner rolls, `lw-23` for measured actions, `lw-24` for measured Inner Worlds, plantings and bound arts, `lw-25` for organisation rolls, support, formation actions and world pacts, and `lw-26` for dated history, witnesses and local generations. When reopening an older sealed directory use `--through 17` for Phase XVII, `--through 18` for Scale I, `--through 19` for Scale II or `--through 20` for Scale III. Use `--through 21` for Scale IV. Use `--through 22` for Scale V and `--through 23` for Scale VI. Use `--through 24` for Scale VII. Use `--through 25` for Scale VIII. The current edition includes Scale IX. It writes `lw-1` for the original chronicle, `lw-2` once geography appears, `lw-3` with people or census records, `lw-4` with Phase IV records, `lw-5` with martial arts, bouts, meetings, escorts or letters, `lw-6` with reserves, channels, spiritual roots or gifts, `lw-7` with training, advancement or longevity records, `lw-8` with interior, gate, harvest or discovery records, `lw-9` with path, art, form or law records, `lw-10` with divine offices, petitions, signs, karma, readings, ordeals or soul records, `lw-11` with institutional, admission, roster, commission or household records, `lw-12` with market, profession, creation or workshop records, `lw-13` with beast, trace, companion, wild habitat or hunt records, `lw-14` with court, justice, diplomatic, district or force records, `lw-15` with survey, lead, expedition, legacy or gathering records, `lw-16` with life, interval, scene or direction records, and `lw-17` with loan, declared load, decision, endurance or practice standard events. The private journal includes hidden game choices, folded drawings and what other people know. Show only the relevant scene, account or public game view to a player. The tests cover arithmetic, individual agency, travel choices and persistence. Campaign balance still needs play at the table.
