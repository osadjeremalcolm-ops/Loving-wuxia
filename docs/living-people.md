# Package XX · The house of return letters

A paper lantern hangs over the quay. Under its rim, someone has copied out the addresses of people willing to hold a letter for a boat family. The writer left a blank space beside each address. When a family comes home, you tie a ribbon there.

Each [Long Meridian ward](urban-life.md) has a letter round. Use `meet` at the quay to bring six of the city's residents into detailed play. This is a free look at the watch register. It takes no time, promises nothing on the player's behalf and starts each resident's plans from that point. Existing saves can join at their next visit. Walking past the lantern leaves those lives at census scale.

## A first conversation

Run the commands from the repository root in a fresh directory of saves. Each example keeps its starting save so you can follow another branch later.

```sh
python3 -m living_wuxia --new --origin crown --form eel --standing merchant --choose training adept --choose coins 100 --seed 4 --save home.json
python3 -m living_wuxia --journey home.json --way low --world-seed kelp --save crofts.json
python3 -m living_wuxia --journey crofts.json --way city --save landing.json
python3 -m living_wuxia --journey landing.json --way streets --save quay.json
python3 -m living_wuxia --journey quay.json --way meet --save round.json
python3 -m living_wuxia --resume round.json --paths
python3 -m living_wuxia --journey round.json --way talk --option courier --save letters.json
python3 -m living_wuxia --speak letters.json --say "Where do you send a letter to a boat that never moors?" --save question.json
python3 -m living_wuxia --journey question.json --way talk --option courier --save remembered.json
```

This seed gives you Zhu Su, who mapped new channels after a flood and wants an address for every drifting family. Try visiting another city. The local seed chooses names, ages, forms, memories of growing up, priorities and ambitions. The two generations of letter keepers share a surname. A prospective spouse keeps their own.

| Role for `--option` | Where to look | What can change |
| --- | --- | --- |
| `courier` | Quay or bazaar | Morning deliveries, return trips, a choice of home |
| `elder` | `homes` from the quay | Control over the name seal and the family treasury |
| `heir` | `homes` | The copyist's claim to the register and a courtship |
| `partner` | `homes` | A bookbinder's answer to the copyist and any later marriage |
| `seeker` | `hall` from the terrace | A working art, demonstrations and a first realm |
| `artisan` | `guild` from the terrace | Apprenticeship, independent work, rank and earnings |

Use `--resume FILE --paths` to check who is available here. Follow `bazaar` and then `terrace` from the quay for the last two addresses. A role selects a particular resident in this city. Even if you know another letter carrier, the city across the border has its own people and its own memories.

## Two fourth evenings

These branches both start with `letters.json` above. On the first branch you leave the carrier to decide alone. Wait in the courtyard, then go looking for Zhu Su. The stop on the bazaar street is an actual greeting. The game lets you answer it directly.

```sh
python3 -m living_wuxia --journey letters.json --way homes --save courtyard.json
python3 -m living_wuxia --journey courtyard.json --way wait --option 1440 --save day1.json
python3 -m living_wuxia --journey day1.json --way wait --option 1440 --save day2.json
python3 -m living_wuxia --journey day2.json --way wait --option 1440 --save day3.json
python3 -m living_wuxia --journey day3.json --way wait --option 1440 --save day4.json
python3 -m living_wuxia --journey day4.json --way quay --save empty-step.json
python3 -m living_wuxia --journey empty-step.json --way bazaar --save market.json
python3 -m living_wuxia --speak market.json --say "I'll write the new address on the ferry board." --save promise.json
```

Zhu Su has taken a room above the market. The first time you actually meet after the move, you hear where to send a letter. Merely advancing the clock reveals no new address. Saying you'll write on the board preserves your exact words. Any later work to change a public record still needs its own turn.

Now try the other branch. Two lantern watches separated by a full day give Zhu Su a reason to keep the old address. The oath is an additional choice. Friendship alone changes the weight of the decision.

```sh
python3 -m living_wuxia --journey letters.json --way lendhand --option courier --save watch.json
python3 -m living_wuxia --journey watch.json --way wait --option 1440 --save tomorrow.json
python3 -m living_wuxia --journey tomorrow.json --way lendhand --option courier --save friend.json
python3 -m living_wuxia --journey friend.json --way swear --option courier --save sibling.json
python3 -m living_wuxia --journey sibling.json --way homes --save away.json
python3 -m living_wuxia --journey away.json --way wait --option 1440 --save second.json
python3 -m living_wuxia --journey second.json --way wait --option 1440 --save third.json
python3 -m living_wuxia --journey third.json --way wait --option 1440 --save fourth.json
python3 -m living_wuxia --journey fourth.json --way quay --save reunion.json
```

The courier tries to leave at 08:00 and return at 15:00. A completed leg takes six, seven or eight minutes according to city size. Each leg needs a usable directed route, free time and enough walking allowance. The engine settles the leg at its scheduled arrival. Talking during the time needed for a journey can cost the carrier that trip.

On the fourth afternoon a market room is an option only after three successful morning runs and actual arrival. Enterprise favours a move, attachment to the quay favours the return walk. A grudge can shift the choice toward moving. A friend gives the carrier a reason to rule it out. If a flood blocks the route home, a courier can be stranded at the market and still have a quay address.

## The lantern watch

Talk first. Each other verb uses the same `--option ROLE` and spends time with the person. These are specific authored actions. Use `--speak FILE --say "..."` for exact free dialogue in response to a displayed line. The keeper can interpret more complex intentions through the existing turn system.

| Action | Minutes | Player's choice and possible consequence |
| --- | ---: | --- |
| `talk` | 5 | Ask how someone is keeping. Meet them or hear what has changed. |
| `lendhand` | 30 | Keep watch together. Friendship can develop after two watches at least 1,440 minutes apart. |
| `rivalry` | 10 | Propose a friendly contest of lantern riddles. A willing rival gives you the first riddle. |
| `mock` | 1 | Insult their livelihood by saying a straw dummy could do it. They can hold a grudge. |
| `apologise` | 5 | Own that insult. The listener can remain wary until later acts restore trust. |
| `swear` | 15 | Offer a voluntary sibling oath. A friend may still prefer privacy and refuse. |
| `part` | 5 | Release both names from an existing oath. The friendship has its own history. |

Each participant has a separate view of the other. Another person's friendship leaves the player's feelings open. An accepted oath enters the watch's kin register for both people. Neither owes automatic service, money, obedience or inheritance. Speaking during a conversation never silently accepts a proposal.

### How a story travels

The elder can tell the heir, the heir can tell the bookbinder and the bookbinder can tell the elder. Only a firsthand witness gets a chance to retell a particular experience, roughly an hour later. Both need to be present. A neighbour who has heard a story can form an opinion without having met the visitor. A correction also needs time to travel.

```sh
python3 -m living_wuxia --journey courtyard.json --way talk --option elder --save elder.json
python3 -m living_wuxia --journey elder.json --way mock --option elder --save insult.json
python3 -m living_wuxia --journey insult.json --way wait --option 61 --save rumour.json
python3 -m living_wuxia --journey rumour.json --way talk --option heir --save challenge.json
python3 -m living_wuxia --journey challenge.json --way apologise --option elder --save apology.json
python3 -m living_wuxia --journey apology.json --way wait --option 61 --save correction.json
```

## Lives beyond the conversation

**The courtyard.** The copyist is already the genealogist's adult child. The bookbinder and the copyist have exchanged sealed letters for three seasons. At the next 17:13 the copyist may ask to hang ribbons together. An invitation, a reply half an hour later, a marriage proposal a day after that, a separate answer the following day and a ceremony two days later all depend on the people and circumstances at that moment. A partner can decline. The pair need trust, mutual assent and the opportunity to meet. A private decision stays private. The lamps and the public marriage record can be discussed after a ceremony.

**The name seal.** Two mornings after that first dusk, the copyist can petition the parent for the register. A day later the elder can judge the actual claim. The treasury remains a separate right. Unpaid household obligations may hold up the transfer even if the wedding goes ahead. The child exists before play. No birth, death or player romance is imposed to create an heir.

**The practice hall.** A pupil who has trained for years comes to the last tests of Willow Ferry, Silent Kiln or Egrets at Dusk. At 10:00 on alternate practice days the pupil can complete a 45-minute demonstration or seek a crossing. A successful control exercise shows Novice mastery. A transfer to unfamiliar equipment can show Familiar mastery. A separate lasting result can establish Body Tempering and move the named resident in the current census. Injury, insufficient time or a failed test can prevent progress. The six opportunities cover the end of this pupil's preparation. They set no training rate for a new practitioner.

**The guild.** At 09:00 a worker can try for a place, observe a demonstration, make a guided sample, work independently and deliver a first paid order on successive mornings. The worker has up to eight opportunities. The same supervisor, hours, evidence and money serve player and resident. A successful order pays eight copper from the bench. Missing staff, competing commitments and an empty purse can delay it.

## Keeper checks and future visits

The city roll is an index. Inspect the ordinary owners for what a person actually did. The example reads the first branch's fourth evening without exposing the keeper's view to the player.

```python
from pathlib import Path
from living_wuxia import Chronicle

c = Chronicle.loads(Path("day4.json").read_text())
hub, = c.neighbours.history()
cast = c.neighbours.residents(hub)
carrier = cast["courier"]
assert c.people.person(carrier).homes == (c.atlas.position(carrier),)
choice, = c.personality.history(carrier + "/lodgings")
assert choice.motive == "enterprise"
assert c.lineages.descendants(cast["elder"])[cast["heir"]] == 1
assert c.personality.memory(cast["seeker"], "Adapt to fresh equipment", "success")
assert c.households.holder(hub + "/ward/family", "register") == cast["heir"]
```

The six residents draw from the existing city population. Their bodies, calendars, journeys, agreements, training, institutions and memories remain in the shared chronicle. These opening plans have finite deadlines. Afterward people and relationships persist, visits and gossip remain playable, and the keeper can give them new ambitions through `personality.pursue` and `simulation.pursue`. The engine avoids running a daily job for every inhabitant.

Reading a route board is a preview. A first `meet` writes an `lw-44` journal that can travel in a Scale IX archive. Old journeys replay their recorded events without adding residents. Loading a populated ward reconstructs its registered people and choices without generating another cast.
