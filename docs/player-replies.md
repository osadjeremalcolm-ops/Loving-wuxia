# The Ink Fan · Continuing a campaign after an invitation

A strip of white mourning silk hangs from the pivot of Yan's iron fan. The first drum has sounded. If you open the ash ring, she will attempt her mother's cut. If you keep it closed, she will warm the hinge and use the last reading of the ink hidden inside.

You are the seal keeper. You have already agreed to sit at the table for fifteen minutes. You have promised Yan nothing.

## Play the first two turns

Run these commands from the repository root in a fresh directory for your saves, or choose unused filenames. The examples use Python 3. Each command that changes the story writes a new private journal. The command that inspects a scene only reads it.

```sh
python3 -m living_wuxia --ink-fan --save opening.json
python3 -m living_wuxia --reply opening.json --decision accept --say "One cut. Come back to me before you touch the bell." --advance --save ash.json
python3 -m living_wuxia --resume ash.json
python3 -m living_wuxia --reply ash.json --decision decline --say "Enough for today. Show me the closed guard." --advance --save guard.json
```

Try a different ruling from the **same** opening.

```sh
python3 -m living_wuxia --reply opening.json --decision decline --say "Keep the fan out of the ring." --save hinge.json
python3 -m living_wuxia --play-on hinge.json --save tile.json
python3 -m living_wuxia --reply tile.json --decision accept --say "Sign it with your own name, Yan." --advance --save hall.json
python3 -m living_wuxia --resume hall.json --recall fan
```

A spoken decision alone takes no time. The first command in the second sequence leaves the clock at 12:01. Continuing the watch lets Yan act on her own time. `--advance` combines those steps. The watch can end early at a new question, conflict or other stop. It cannot pass its authorised endpoint.

### Ask about the original terms

A player is free to ask for clarification or make a suggestion. The GM supplies the other character's actual response. These commands illustrate the two roles. In a chat campaign the player can simply speak in character.

```sh
python3 -m living_wuxia --reply opening.json --decision ask --say "How many breaths will the cut take?" --save question.json
python3 -m living_wuxia --clarify question.json --say "Two. The bell would take the last three, and I will ask separately." --save explanation.json
python3 -m living_wuxia --reply explanation.json --decision accept --say "The cut is yours." --advance --save trial.json
python3 -m living_wuxia --reply trial.json --decision accept --say "Try the bell." --advance --save chime.json
```

The question and explanation leave the same offer on the table. Only one explanation is attached to a particular question. A further question can follow. Asking does not commit either party, even when the words include “yes”. The player supplies an explicit decision whenever the intent is unclear. If the price, participants or obligations change, keep the old terms intact and have the GM record a fresh offer.

### What is being resolved

| First decision | Second decision | Result with the opening resources | Time | Yan's qi left |
| --- | --- | --- | --- | ---: |
| Open the ring | Permit the bell trial | Yan enters Qi Gathering. The ink remains readable. | 12:08 | 0 |
| Open the ring | Refuse the trial | Yan practises stopping the blade. The drill still cost two qi. | 12:10 | 2 |
| Keep the ring closed | Permit the lesson tile | Yan makes her own interpretation available for three rubbings. | 12:12 | 5 |
| Keep the ring closed | Keep the reading private | Yan practises the grip behind a screen. No tile enters the hall. | 12:11 | 4 |

[The scenario](../living_wuxia/ink_fan.py) prepares one successful finding for a specific demonstration. It requires the completed step and the remaining three qi. The keeper can change the circumstances. Spend even one more qi between the drill and the trial and the prepared crossing cannot go ahead. The victory scene will not appear. Reading the hinge consumes the one exposure even if the keeper later refuses the tile.

The last line in each path is a remembered verse that Yan chooses to share. It is an open scene for the GM. The engine has no outstanding offer to accept at that point. A player might ask about her mother, demonstrate a different grip or leave the table. The GM continues through the ordinary scene, activity and resolution tools.

## Continuing your own game

The following Python examples are independent. The player can see the text returned by `scenes.inspect()`. The raw journal, pending review keys, keeper recap and private rules belong with the GM.

### Keep the question open across a reload

```python
from living_wuxia import Chronicle
from living_wuxia.ink_fan import ink_fan

c = ink_fan()
offer, = c.requests.pending()
c.requests.turn("ask", "How many times can the ink be warmed?")
assert c.intervals.due() == (offer.review,)
assert len(c.social.answers(offer.event)) == 1
c = Chronicle.loads(c.dumps())
c.requests.clarify("Once. It disappears as the metal cools.")
assert c.social.proposal(offer.event).terms == offer.words
assert c.requests.pending() == (offer,)
c.requests.turn("decline", "Leave the ring closed today.")
assert c.legacies.remaining("hinge") == 1
c.requests.play_on()
assert c.legacies.remaining("hinge") == 0
print(c.scenes.inspect())
```

`turn` requires the displayed invitation, latest question or its clarification. It checks the actual received line. Another person can repeat the exact words without acquiring the proposal. The original invitation must still be due, the two bodies must still be here, and the proposer must be able to hear the player. For example, in The Split Oar, Xiu's wooden kingfisher is the speaking body. A reply reaches Xiu through that carving.

### Give an existing character a reason to come back

[North Ferry](living-world.md) starts with Luo's third boat and a single sack of seed. The exchange below can be added at the existing stopping point. The subsequent question spends two local minutes waiting for the scales. No copper or grain changes hands.

```python
from living_wuxia import After
from living_wuxia.background import Ambition, Invite
from living_wuxia.moth_rice import moth_rice

c = moth_rice()
first, = c.requests.pending()
weigh = Invite("miller", "weight", "Can we use your brass scales?", "Cook Luo")
c.simulation.follow("scales", After(first.plan, result="accepted", option=1),
    Ambition("luo", "quay", "Check the measure", (weigh,)), delay=2,
    reason="Confirm the weight before paying.")
c.requests.frame("scales", "Luo sets an empty bowl beside the red knot.")
c.requests.turn("accept", "Six coppers for the measure.", advance=True)
answer, = c.requests.history(first.review)
assert c.simulation.trace("scales") == (first.event, answer.line)
assert c.markets.balance("luo") == 6
assert c.harvest.lot("seed").holder == "miller"
assert c.requests.pending()[0].subject == "weight"
print(c.scenes.inspect())
```

`option=1` is the second option of Luo's plan. The first option was an ordinary market purchase. For other invitations omit the index unless a particular option matters. `result="declined"` activates work after a refusal. A normal success, a review, a question and a private change in the social book cannot stand in for either spoken answer.

A frame is a short GM description of what the player can perceive when a particular invitation or relay arrives. It is tied to the original plan, participants and action. A revised plan or a failed delivery cannot show that description. Keep the explanation of how the speaker got there in the private record unless the player has a way to learn it.

### Separate hearing from recognising someone

```python
from living_wuxia import After
from living_wuxia.background import Ambition, Invite
from living_wuxia.moth_rice import moth_rice
from living_wuxia.motives import Heard

c = moth_rice()
p, = c.requests.pending()
offer = Invite("miller", "basket", "Do you want my basket?", "Auntie Dou")
c.simulation.follow("basket", After(p.plan, result="accepted",
    heard=Heard("seed", source="Yun", within=5)),
    Ambition("dou", "quay", "Offer a basket", (offer,)),
    delay=2, reason="Dou is at the stall beside the miller.")
reply = c.requests.reply(p.review, p.guest, "accept", "For six, yes.",
                         source="Yun", witnesses=("dou",), recognised_by=("luo",))
assert c.known("dou", "seed")[-1].statement == reply.words
assert not c.known("lan", "seed")
assert c.simulation.cause("basket") == (reply.line,)
assert c.background.run().reason == "question"
assert c.requests.pending()[0].subject == "basket"
```

Use the lower-level `reply` when staging a conversation directly. Supply body IDs for witnesses and person IDs for people who identified the speaker. The proposer is already addressed. A witness must actually perceive the line. Another actor's response needs a matching receipt from this exchange. A prior report with identical wording cannot qualify. Recognition can engage a character's own relationship rules. It never assigns an opinion to the player.

The GM supplies `source` as the public attribution. The command line uses “You” for the player's own line. In campaigns with disguised speakers use the low-level method with the name or description the audience can hear. After narrating a custom turn, call `scenes.pause` for a new public stopping point. `turn` and `clarify` create those pauses automatically.

### Withdraw before the work begins

```python
from living_wuxia.ink_fan import ink_fan

c = ink_fan()
p, = c.requests.pending()
c.requests.turn("accept", "Enter the ring.")
answer, = c.requests.history(p.review)
assert c.requests.current(answer.line)
c.social.answer(p.event, "keeper", "withdraw")
assert not c.requests.current(answer.line)
c.background.run()
assert not c.simulation.history("trial")
assert c.reserves.get("yan", "qi").amount == 5
```

The social record governs permission. If permission is withdrawn, the scheduled response fails its next check. A later agreement needs a new plan. Work already carried out remains part of the history. Use `scenes.say` or the appropriate channel to deliver the withdrawal in the fiction. Updating consent alone gives nobody a new account of a conversation.

## Boundaries and persistence

- The player can agree, decline, ask, bargain or take another action. The three decision labels cover spoken responses to an `Invite`. The GM handles negotiation, gestures, combat, movement, expending property and other free actions with the existing books.
- An agreement does not execute a sale, spend the player's reserves, transfer an office or move a body. Authority, resources, time, current circumstances and personal priorities still govern any later action.
- For simultaneous requests, resolve the one the player addressed. A different outstanding decision stays open. The GM can set the next pause with the other invitation's exact received line. A conflict about priority requires the usual ruling.
- `--resume` stays read-only. `--reply`, `--clarify` and `--play-on` can read a private journal or a verified handover directory. They require a fresh output file. Use the [archive](archive-guide.md) for revision history, retry protection and forks.
- Opening an older journal leaves its contents intact. New reply rules, frames and exchanges use `lw-38` with the existing Scale IX edition. A reply, its speech, social decision, review resolution and the resulting appointments replay as one entry. A GM can inspect the exact sequence using `requests.history`, `simulation.trace` and `recap.keeper`. A player only receives their own viewpoint.
