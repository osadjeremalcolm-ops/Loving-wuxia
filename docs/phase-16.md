# Phase XVI · Autonomous simulation, continuity, narrative and presentation

The first time Ping dodges a spear on the Swaying Jetty, the spear is a sheet of paper rolled round a length of rush. Third Uncle has written the price of breakfast on it.

Ping thinks he has done something extraordinary. He has found a second pulse under his tongue.

Third Uncle, who has been looking at Ping's feet, thinks the boy has worked out how to feel the pole through the boards.

Down in the galley Ten Breaths is poking a skin of cold rice with a spoon. When the two of them finally stop congratulating themselves on the cleverness of the other, she intends to make them eat it.

Run `python3 -m living_wuxia --live wake`. Listen to what Third Uncle actually says. He can propose a test for his theory and be quite wrong about the cause of a perfectly good dodge.

## Where to begin

Read the [complete nineteen sections](../rules/phase-16.txt) with sections 1, 15–16, 30–31 and 37–52 of the [original prompt](../rules/core.txt). The examples below are independent. The continuations contain information for the keeper. A campaign can use its own setting, characters, art names, ways of speaking and arrangements about who makes which decisions.

| When the player asks for… | Start with | Try after `--live` |
|---|---|---|
| A new life, a fair draw, a history or a character panel | [Creation and presentation](life-guide.md) · XVI.2–3, 12 | `shoes`, `courier`, `draw`, `elder`, `antlers` |
| A reply, a private experiment, a familiar joke or the right account of a conversation | This guide · XVI.1, 4–5, 7, 10–11, 16–17 | `wake`, `pickles`, `edge`, `hinge` |
| A day of work, an independent contest, training, seclusion or decades away | [Time in other people's lives](interval-guide.md) · XVI.6–9 | `reminder`, `heel`, `lamps`, `plum-wood` |
| A return to a specific choice, an inspection or a complete handover | This guide · XVI.13–14, 18 | `nan`, `lantern` |
| An earlier payment, a missing reply, disputed history or two possible continuations | [Private saves and corrections](archive-guide.md) · XVI.13–15, 19 | `fare`, `crest` |

## Review of depth, originality and balance

**Depth.** Run a second telling of the same moment from the other side of a closed door. A man hears his name. He knows somebody mentioned him in the north room. He does not know who spoke, whether it was a warning or an invitation, or what lies on the table. On his side of the door there is a sack of split chestnuts and a boy who will lose a day's pay if the cook sees the damage. Give him a reason to stay where he is. The next time the player walks into that store, the man may have a far more pressing question than anything to do with the paper.

**Originality.** Let the fantastic part of a life affect an ordinary habit. In the plum stone a gardener can spend two winters refining a graft for every winter a friend spends looking after an almond stall. When they meet again, one of them remembers ten paintings of the door and the other has made twenty little wooden handles. The friend may ask why there are so many. Play the moment when the gardener realises which winter the friend is talking about.

**Balance.** Preserve benefits that have been earned. A good teacher may notice more than the student intended. A tested spiritual sense may detect circulation under the jaw. A peer can deduce the timing by repeating the exchange on a different surface. Each discovery needs a way to occur. Equally, an impressive character sheet cannot give a teacher access to words that were only said to the keeper. When an explanation is challenged, recover the evidence, say what was observed and identify any inference. Give the player room to keep the explanation private.

| Question at the table | Established result | Decision which still belongs to someone |
|---|---|---|
| Did the teacher catch on? | He saw the heel move early. He suspects the boards. | Ping can invite a test, decline it or explain. |
| What did the smith actually promise? | Two copper to sharpen, four if the heel has to come down. | The owner chooses the work after inspection. |
| Is there time to attend the rematch? | At 10:15 five pairs are complete. Five minutes to put tools away and ten to walk remain. | The worker chooses whether to go. The competitors choose whether to turn up. |
| Did the charge get counted twice? | One passenger crossed once. A duplicated twelve changed the purse from nineteen to seven. | The traveller gets the lodging decision back if that error mattered. |
| Has Nan taken the sketch downstairs? | The paper is still beneath two fingers at 17:10. Seventeen coppers remain. | The answer is still the player's. |

## XVI.1 · What kind of turn is this?

Interpret the request in its conversation. “What did she say?” may be asking the keeper to repeat the last line. Quoted to someone in the room, it may be an excellent way of getting caught listening. A person sorting a week's play into notes should be able to ask about either woman, the disputed ledger, the route home and the meaning of a term without the table paying for another hour of light.

| Player's intention | What to do now | Where to stop |
|---|---|---|
| Inspect a known fact or the present scene | Read the existing view. Keep its date, source and uncertainty. | After the answer. |
| Ask why a character knew something | Consult that character's evidence. Explain only what the player can appropriately learn. | Before changing any fact or continuing the exchange. |
| Give a line of dialogue | Preserve the line, delivery and audience. Decide who was able to hear. | At a reply or a natural chance to respond. |
| Give a conditional instruction | Separate the independent parts and the precise condition. | At a failed condition, new commitment, material risk or agreed endpoint. |
| Go away for a season | Establish what is authorised, who agrees, available resources and reasons to interrupt. | At the next decision that actually reaches the character or the agreed end. |
| Return to a saved point and act | Verify the point. Resolve only the new instruction once. | At the new opening in the scene. |

The keeper interprets natural speech. None of these labels has to appear in the player's message. A person asking “Wait, how did he know?” has neither accused a teacher in the fiction nor consented to a retcon.

## XVI.4, 7 and 17 · Where the spear went

The player has kept an experiment private. The teacher is close enough to have seen a heel move. The person making breakfast is somewhere else. Prepare the teacher's answer from the teacher's own recollection.

```python
from living_wuxia.paper_wake import paper_wake

c = paper_wake()
teacher = c.scenes.ground("master", listener="pupil")
assert "heel" in teacher.accounts[0].statement
assert "boards" in teacher.opinions[0].conclusion
assert "tongue" not in str(teacher)
assert not c.scenes.ground("sister").accounts
assert "tongue" in c.directions.order("attempt").intention
```

With no named subject, `ground` follows the subjects attached to that observer's latest account. Supply one or more subjects when the conversation turns back to something older. The result is a keeper's aid to portraying that particular person. The listener parameter retrieves the speaker's view of the relationship and earlier lines addressed to the listener on those subjects. It gives no access to the listener's memories. A person's private conclusions belong in their portrayal only to the extent they would act on or disclose them.

When Ping asks how Third Uncle knew, let the teacher put the paper spear down. Place the butt against the plank beside the pupil's bare foot and tap it. That is the teacher's proposed explanation. The player can now ask for the next thrust to come from a hanging boat. A failed explanation is useful if it suggests a test the player cares to try.

```python
from living_wuxia.paper_wake import paper_wake, name_it, ask_again

c = paper_wake()
name_it(c, "The Polite Duck")
ask_again(c)
assert c.scenes.recall("master", "name")[0].statement == "The Polite Duck"
assert not c.scenes.recall("sister", "name")
assert c.martial.mastery("master", "wake") is None
assert not c.martial.recognised("boat", "instructor")
```

If the classmate asks to see the dodge, Ping may show it to her. Record what she can actually see. A perfect reproduction of the step may still lack the second pulse. An artist who can reproduce the effect by another means has made a separate discovery. Retain the differences in the [record of martial instruction](phase-05.md) and the [history of the recovered teaching](inheritance-guide.md).

```python
from living_wuxia.paper_wake import paper_wake, ask_again

c = paper_wake()
ask_again(c)
c.people.perceive("sister", "sight", "step", "The next exchange",
                  "The heel rose while the pole was still on the opposite board.")
c.scenes.infer("sister", "step", "It might be the breath before the thrust.",
               evidence=(("step", 0),))
assert "breath" in c.scenes.ground("sister").opinions[-1].conclusion
assert not c.scenes.recall("master", "step")
assert c.martial.mastery("sister", "wake") is None
```

Use the actual practitioner, art, equipment and limits when testing extraordinary perception. In an established field that can distinguish pressure in an opponent's throat, let a successful observer notice it. Decide whether the observer can tell two pulses apart, knows a similar method or has enough control to reproduce it. A thought spoken privately to the keeper can be a useful fact to check against. It never supplies the observation itself.

### An evening seen through a reed screen

A disciple carrying a lamp walks behind a screen while a master explains the position of a sword. The screen shows the master's shadow. Breathing goes quiet. The lamp dips. The sword's shadow stays level although the master's hand has dropped. Give a watcher who can see the screen exactly that. A blind musician on the near side may hear the hilt strike a low table. The pupil holding the lamp may be watching oil run down the handle.

For an ordinary explanation put a second sword across two supports. For a supernatural one, let the master's last deliberate cut continue in reflected light for the length of an exhale. Establish the chosen cause and the teacher's ability before the student acts. A player who extinguishes the lamp has made an excellent experiment. A player who catches the oil before it burns a friend has done something worth remembering in its own right.

## XVI.17 · Ask which blade

In `edge` the father comments on the heel of Reed Cutter. His son talks about the point of Pond Light. The smith quotes two different prices depending on the work required. A promise about a child and a tentative invitation to a roof drill occupy the same few minutes. Later the son gives an opinion about Reed Cutter too. Old He has gone to the school by the time the smith asks which He the guest meant.

```python
from living_wuxia.two_edges import two_edges

c = two_edges()
smith = c.scenes.ground("smith", "reed", listener="guest")
assert [a.source for a in smith.accounts] == ["Old He", "Aunt Long", "Young He"]
assert len(smith.said_to_listener) == 1
assert "Four" in smith.said_to_listener[0]
assert "Leaf" not in str(smith)
assert c.atlas.position("old") == "school"
```

Resolve “Was he right?” in the conversation's actual context. Sometimes it is perfectly clear. If two plausible answers could start an accusation, let Aunt Long ask. A statement that she received can have been false at the time. A person can remember precisely which lie they were told.

```python
from living_wuxia.two_edges import two_edges, examine

c = two_edges()
assert len(c.scenes.recall("guest", "fee", "reed")) == 3
assert c.scenes.recall("guest", "edge", source="Old He")[0].source == "Old He"
new = examine(c)
assert "seam" in new.accounts[-1].statement
assert c.markets.ware("reed").condition == "Hairline gap at the heel"
assert c.markets.balance("smith") == 0
```

A single line may have several retrieval subjects. Give them neutral names the listener can use without learning a secret. The union above returns the price once. A later direct examination has its own date and source. It does not appoint someone to repair the blade. If the visitor pays to have it done, record the actual payment and repair once those things happen.

```python
from living_wuxia.two_edges import two_edges

c = two_edges()
assert c.scenes.recall("guest", "promise") == c.scenes.recall("guest", "leaf")
assert not c.scenes.recall("child", "promise")
assert not c.social.agreed("roof")
assert c.calendar.next("collect").start == 900
assert c.intervals.next_at("leaf") - c.reading("ford") == 11
```

Leaf might have been told yesterday that their uncle would come. The keeper can give Leaf that earlier account if it happened. The guest's promise today cannot travel across town by appearing on a calendar. In this history Old He has arrived early. Establish why he went. If he intends to take the child home himself, check whether the teacher recognises him and what instructions she received.

## XVI.5 and 16 · Give a familiar voice its limits

The kitchen scene begins with a single bowl and a familiar aunt. A small guest may know that the magistrate at the other end of the queue is a childhood friend of the family. Familiarity with one person and the habit of performing for another can pull in opposite directions. A clumsy joke may be exactly right for a hungry child.

```python
from living_wuxia.pickle_lots import pickle_lots, tease, voice

c = pickle_lots()
tease(c)
assert c.directions.outstanding("guest") == ("tease",)
toward = c.scenes.ground("guest", "bowl", listener="aunt").toward
assert toward != c.scenes.ground("guest", "bowl", listener="judge").toward
voice(c)
assert "pickles" in c.known("aunt", "bowl")[-1].statement
assert not c.scenes.recall("judge", "bowl", source="Yao")
assert c.atlas.position("guest") == "line"
```

Pan can hand over the bowl, insist the guest eat it here, offer an empty bowl for later or ask why the magistrate is wearing a child's hat. At this point the only completed action is asking. If the player withdraws permission before speaking, recover the original intended meaning and wait for the words they want.

```python
from living_wuxia.pickle_lots import pickle_lots, tease

c = pickle_lots()
tease(c)
c.directions.permit("guest", limits="Let me give the exact words from now on.")
assert not c.directions.scope("guest").allows
c.directions.cancel("tease", reason="Just laugh.")
assert not c.directions.completed("tease")
assert len(c.directions.preferences("guest")) == 2
```

A directly supplied line keeps its text. Leave the player's purpose out of the listener's account. A character trying to bluff can sound nervous, confident or genuinely ridiculous. Whether a bystander believes them is another decision.

```python
from living_wuxia import Clause
from living_wuxia.pickle_lots import pickle_lots

c = pickle_lots()
c.directions.plan("reply", "guest", (Clause("quote", "Auntie. My case rests.", "aunt"),),
                  limits="Only the line.", intention="Distract her from the latch.")
c.directions.speak("reply", "case", "bowl", source="Yao")
assert c.known("aunt")[-1].statement == "Auntie. My case rests."
assert "latch" not in str(c.scenes.ground("aunt", "bowl"))
```

The keeper decides whether the player has authorised the substance of an act. A `quote` is their wording. A `gist` permits idiomatic wording under the current permission. A `gesture` or `errand` still needs the agreed scope. An `act` records an express decision. A keeper cannot turn a wager into a gesture by filing it there. Keep each act small enough that a condition can be checked before the next one. If no instruction applies, let the other people and the physical world answer.

### Six until noon

The hinge in `hinge` is loose. Ai has asked for six copper to work through noon. The price is a condition on work. Gou can accept it, make a counteroffer or close the gate. Preserve the words that already crossed the counter.

```python
from living_wuxia.crooked_hinge import crooked_hinge, bargain

c = crooked_hinge()
bargain(c, agree=False)
assert "Five" in c.scenes.recall("worker", "wages")[-1].statement
assert len(c.directions.completed("job")) == 1
assert c.directions.pending("job")[0].agreement == "six"
assert not c.social.agreed("six")
assert c.reading("town") == 615
```

If Ai accepts five and tea, keep the reply of five on the record. Cancel the unperformed part of the original instruction. Enter the new deal with its own terms. A person who hears Ai say “I'll think about it” has no business recording a sale.

```python
from living_wuxia.crooked_hinge import crooked_hinge, bargain, fit

c = crooked_hinge()
bargain(c, agree=True)
stop = fit(c, cracked=True)
assert stop.clock == "11:00"
assert c.intervals.current().elapsed == 45
assert c.markets.balance("owner") == 13
assert c.directions.pending("job")
assert "Whose two?" in stop.last.statement
```

Give the damage its proper scale. A split reaching the hinge can mean buying timber. If Ai can demonstrate a repair with offcuts Gou has already offered, assess that repair. Where the old timber is sound, play the whole familiar job in one stretch.

```python
from living_wuxia.crooked_hinge import crooked_hinge, bargain, fit

c = crooked_hinge()
bargain(c, agree=True)
assert fit(c, cracked=False).clock == "12:00"
assert c.markets.balance("worker") == 6
assert c.markets.balance("owner") == 7
assert not c.directions.pending("job")
```

Use `ready` to check the next clause before committing resources, then record what happened with the existing owners of cash, goods and work. `settle` acknowledges the outcome. A quote goes through `speak`, which records the actual exchange and the completed clause together. When several operations must stand or fall together, use `Archive.apply` on the current checkpoint. A failure in the working copy then leaves the original revision available.

## XVI.6–9 · Who was there when the drum sounded?

Give a recurring character a source of joy, work they actually have to do, someone else whose opinion matters and one habit that can disrupt both. Sister Fu likes winning enough to keep a good jacket for her rematch. Chalk wants the jacket back. The judge likes letting the children try the drums and has promised to get the yard cleared by lunch. If the worker stays away, all three can still have a busy morning.

```python
from living_wuxia.drum_yard import drum_yard, morning, stay, bring_news

c = drum_yard()
assert morning(c).elapsed == 75
assert c.reading("canal") == 615
assert c.workshops.stock("brass") == 5
stay(c)
assert c.bouts.get("skin").winner == "red"
assert not c.scenes.recall("worker", "result")
bring_news(c)
assert c.reading("canal") == 673
assert c.scenes.recall("worker", "result")[0].source == "Sister Fu"
```

From 10:15 until 11:00 the worker completes the remaining three pairs. Fu can come along the quay and bring news at 11:13. She could choose to go somewhere else. At the shop, an impatient question at 10:40 deserves the truth as the workers know it. The keeper knows who won. Someone near enough may have heard a drum. Outside the yard it might be impossible to identify the hand that struck it.

For a season or a lifetime, first establish what people are trying to accomplish during the interval. Which supplies are present? Who can reach them? Is a sleeping character reachable through ordinary speech? What does the player actually want to be awakened for? Establish the dates on the clocks responsible for them. Use `intervals.walk` to stop at the next registered intersection and resolve the due questions there. Settle simultaneous independent events together. If one really can prevent another, resolve that interaction before committing both results.

The interval machinery advances to decisions the keeper has scheduled. It cannot infer from a prose description that the family needs to buy oil on Thursday. Ordinary `advance` and travel still commit the elapsed time supplied to them. Check for intervening events before giving them a long uninterrupted stretch. Already overdue questions retain their scheduled time and the actual time at which they were resolved. Never backdate a revelation because it would have been convenient.

### One life in the distance

Consider the woman who brings the salt to the reading room. Her youngest son grows taller in the winter and the reed flats she crosses have begun to sink. She can borrow a boat four days a month. The rest of the time she takes a western road where an old enemy collects a fee. Decide how she normally pays and what changes if the boat owner falls sick. Resolve one meaningful choice when it comes due. If she settles the matter without help from the person in seclusion, a change of brand on the salt jar may be all they ever see.

If she is an important friend, follow through. She may send a note, ask the guard to witness the debt or teach her son a footwork method that allows him to cross the flats. Check the guard's terms before assuming a note gets through. If she has no desire for a reunion, the practitioner may have to ask where she went. The [worked intervals](interval-guide.md) show one uninterrupted week, the same week in separate visits, a depleted purse, a lesson with a physical cost and an independently settled household over ten winters.

## XVI.10–12 · What belongs in the scene

An ordinary exchange can fit in a few lines.

> The spoon knocks twice against the rim. Aunt Pan has found half a pickled turnip at the bottom of the jar.
>
> “Your friend upstairs. Is he the one who eats the strings?”

Let the player answer. If the answer is yes, Pan might trim the turnip into a very long string and send it up on its own plate. No public notice, friendship score, experience gain or next-turn menu is needed.

When the player asks to see a record, choose what they can actually inspect. A tested root can carry the examiner's name. A rumour about a beast can carry the name of the person who told it. An unknown power can stay off the page. A condition the owner can feel may remain visible even after the person who identified it has died.

```python
from living_wuxia.willow_courier import willow_courier, cross

c = willow_courier()
before = c.lives.panel("yan", clock=True, purse=True)
assert "09:20" in before and "26 coppers" in before
assert "hollow beneath the seal" not in before
receipt = cross(c)
assert "09:45" in receipt and "26 → 21" in receipt
assert "White Ox" in c.lives.panel("yan", fields=("Landing",))
```

When a value has changed, show it once if useful. Keep the full description of a unique art, a private intention or a legal arrangement in its own record. A short display is useful precisely because it can be backed by a longer account. Have Lu Yan speak outside the receipt. With a tender palm and a pole in the way he might ask the ferryman to hold the bowl. Somebody else's first question might be how the noodles stayed hot.

## XVI.13–14 and 18 · The fifth evening of the market round

The [opening](../living_wuxia/oven_snow.py) places a table above a public oven. At 16:40 three people set out on separate paths. At 16:55 Nan offers to ask the baker about an address. At 17:05 Aunt Nine mentions a red coat and leaves. At 17:10 Nan has two fingers on a folded piece of paper. The player has paid for the table. Nothing further is due for it.

A keeper handling the scene may need four different accounts of the same ten minutes.

| Person | What they can use | What still needs a route into their knowledge |
|---|---|---|
| Lin | A promise to a younger brother, the red coat report, Nan's offer and the folded paper | A face, the baker's address or the picture inside |
| Nan | The earlier promise to ask and Lin's request for discretion | What the baker will say and what was said privately to Lin |
| Yao | The sound of his own name through a closed door | The rest of the request and the existence of the sketch |
| Brother Wu | The address Qiu gave him | What Lin has decided or what Nan is going to ask |

```python
from living_wuxia.oven_snow import oven_snow

c = oven_snow()
raw = c.dumps()
assert c.scenes.inspect(purse=True) == "17:10  ◇  17 coppers"
assert c.scenes.resume().last.statement.endswith("Which would you rather?")
assert c.letters.carrier("charcoal") == "nan"
assert c.scenes.recall("porter", "voice")[0].statement == "Yao"
assert not c.scenes.recall("porter", "sketch")
assert not c.letters.deliveries("charcoal")
assert c.dumps() == raw
```

For a complete spoken line, list the people addressed and the other witnesses who actually heard it. A nearby body must be able to perceive the line. The keeper still decides how the noise of a crowd, a closed window or a silencing art affects the audience. Someone across the threshold may have heard a fragment. `catch` requires the actual audible words at that instant, a local sense of hearing, a plausible path supplied by the keeper and a neutral description of the source. It gives the listener only the fragment. For a delayed report, a sign in another sense or news between worlds, use the actual channel.

```python
from living_wuxia.oven_snow import oven_snow

c = oven_snow()
c.scenes.say("flour", "baker", "batch", "Has Yao brought the flour?",
             source="Brother Wu", to=("neighbour",))
c.scenes.catch("flour", "porter", "kitchen", "flour", source="A shout downstairs",
               path="A loose slat in the floor above the oven.")
assert c.scenes.recall("porter", "kitchen")[0].statement == "flour"
assert not c.scenes.recall("porter", "batch")
```

An inspection uses the last settled view. If a turn changes the journal, use `scenes.pause` again once everything consequential has been resolved. Include only what is available from the chosen perspective. The displayed place can be “a room above the kitchen” even when the keeper has a precise name for a hidden fortress. The company list uses the names the observer would use. The most recent relevant exchange can be cited by subject, or by a subject and zero-based account number. An earlier view remains history.

### Under the box

Lin asks Nan to put the paper under the box and asks about a cake. Nan can do the first thing and still be unsure of the second.

```python
from living_wuxia.oven_snow import oven_snow, reply

c = oven_snow()
point = reply(c, under_box=True)
assert "paddle" in point.last.statement
assert c.letters.carrier("charcoal") == "guest"
assert not c.known("guest", "drawing")
assert c.markets.balance("guest") == 17
```

The keeper knows that snow has delayed the final batch. In this telling, the batch will come out at 17:36. The familiar twenty-minute walk from the oven has acquired nine minutes of snow. A person waiting for that batch and walking at the ordinary pace would arrive at 18:05. Give a local a fair chance to notice the snow. Let them look for a runner, enquire about yesterday's cakes, use a suitable movement art, bring the brother to the table or simply arrive late. None of these responses is implicit in the question about time.

### Down to the baker

```python
from living_wuxia.oven_snow import oven_snow, reply

c = oven_snow()
point = reply(c, under_box=False)
assert point.clock == "17:12"
assert c.letters.carrier("charcoal") == "baker"
assert not c.letters.deliveries("charcoal")
assert "Chestnut Court" in c.scenes.recall("nan", "visitor")[-1].statement
assert "Chestnut Court" not in c.scenes.inspect(topic="visitor")
```

Nan has carried a folded paper downstairs. The baker can know the address without reading the paper. Lin can wait for an answer, follow her or do something else. Should Nan stay downstairs to help with the last batch, let someone there ask her. News can take longer to come upstairs than a person takes to go down.

### Preserve the actual choice

For an authorised local campaign, choose its identity, branch, rule edition and starting revision. Keep the full journal private. The short handover tells the next keeper where to begin reading. The example uses a temporary directory so it leaves no real campaign on the machine.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from living_wuxia import Archive, open_book
from living_wuxia.oven_snow import oven_snow

with TemporaryDirectory() as temp:
    base = Path(temp)
    archive = Archive(base / "snow.db", "Fifth market evening", rules="Reviewed through XVI")
    start = archive.start(oven_snow(), revision=38,
                          handover="The table is paid. Nan is awaiting Lin's answer.")
    archive.transfer_book(start, base / "private", rules_dir="rules",
                          variations=("Use the narrow view only on request.",))
    recovered = open_book(base / "private", rules_dir="rules")
    assert recovered == start
    assert recovered.session().scenes.inspect(purse=True) == "17:10  ◇  17 coppers"
```

The returned directory holds the private database, the supplied rule texts and the handover with the local variations. Keep all of it together. The reader compares the branch, edition, revision, guide and rule texts. Read the variations before continuing. A verified copy establishes which point was exported. It cannot tell whether a keeper on another device has since played a later turn. Establish which history the player wants before writing.

The command `python3 -m living_wuxia --resume saves/winter` can inspect such a handover directory when the matching rule texts are present. For a simple journal, supply its filename instead. Add `--recall visitor` for the player's own testimony, `--purse` for the balance or `--record classic` for the complete traditional panel. Leave the switch off for a return to the same scene. No campaign file or technical message belongs at the foot of ordinary narration.

## XVI.15 and 19 · The earliest mistake and the smallest missing detail

A useful first move when the player challenges an outcome is to recover the event in question. What did the traveller agree to buy? How many seats did the pilot reserve? How much did the market ledger actually transfer? Which earlier decision used that balance? If the fare really paid for a passenger and a bulky load, explain both. If the same seat was entered twice, repair that point and check the rest.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from living_wuxia import Archive
from living_wuxia.twice_paid import twice_paid, landing

with TemporaryDirectory() as temp:
    book = Archive(Path(temp) / "fare", "Last ferry", rules="XVI")
    old = book.start(twice_paid())
    payments = [i for i, e in enumerate(old.events) if e[:2] == ["market", "pay"]]
    fixed = book.correct(old, "one-seat", "Remove the duplicate charge", payments[1], landing)
    assert old.session().markets.balance("traveller") == 7
    assert fixed.session().markets.balance("traveller") == 19
    assert fixed.session().now == old.session().now
    assert book.load(0) == old
```

A bed costs eight. If the traveller declined it thinking they had seven, give the choice back. The pilot's wedding rumour can survive. When the old record has a different travel time or a different destination, recover that actual crossing before using any continuation. The supplied `landing` is specific to this ferry.

### Returning from the previous chapter

```python
from living_wuxia import Chronicle
from living_wuxia.last_court import last_court
from living_wuxia.bean_lantern import at_board, move

prior = last_court()
game = at_board(Chronicle.loads(prior.dumps()))
assert not game.leads.meetings("play")
assert game.scenes.resume().awaiting == "The first move is yours."
move(game, choice="Put the cooked bean in the first street.")
assert len(game.leads.meetings("play")) == 1
assert game.forces.history("return") == prior.forces.history("return")
```

The library parcel has already been opened. The child has yet to move. If a shorter handover omits who won the wrestling match outside, the first bean can still be played. If the player asks to continue exactly after someone moved and the move itself is missing, ask which counter was played or recover the matching record. Keep the parcel open in either case.

For an authorised reconstruction, record the uncertain detail and its origin explicitly. Keep an uncertain paraphrase out of quotation marks. If two histories show the bean on different streets after the same opening, use the [branch comparison](archive-guide.md) to find the last common action. Keep both streets available until the intended branch is known.

## At the end of a session

Return to the present. Who is still here? Which question, if any, is hanging in the air? What did the last decision cost? Who is now on the road and what are they actually carrying? If the answers are in the record, let the next scene begin with the person who has a reason to speak.

For Nan, two fingers are still resting on a fold. For Ping, the paper spear has picked up a drop of water. For a gardener twenty years older, somebody has put a very small new handle on the door.
