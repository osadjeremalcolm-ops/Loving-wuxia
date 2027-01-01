# The Split Oar

The last bronze race tag hangs beside your inkstone. A kingfisher carved from blue cedar lands on the counter at Lower Lock. Its beak taps three times. The grain in its throat opens like a fan and a woman's voice comes through.

Run either opening with a fresh filename. The game pauses for the clerk's answer. Show the player only their scene and the accounts they have actually received.

```sh
python3 -m living_wuxia --split-oar paired --save paired.json
python3 -m living_wuxia --split-oar short --save short.json
python3 -m living_wuxia --resume paired.json
python3 -m living_wuxia --resume short.json --recall tag
```

## What happened upstream

Keeper notes follow. Xiu took the spring pennant by a fingernail. Tan has trained all winter to beat her. Last night the river tore the roof off Tan's mother's tea stall. Before either woman mentions racing, Xiu tries to help.

| Local time | Xiu starts with seven copper | Xiu starts with six copper |
| --- | --- | --- |
| 05:05 | Gives Tan two copper for willow splints | Gives Tan the same two copper |
| 05:10 | Gives another two for oilcloth and keeps three for passage | Keeps four because another gift would leave her stranded |
| 05:13 | Offers Tan the stern and half the purse for one race | Makes the same offer |
| 05:16 | Tan accepts and promises a rematch tomorrow | Tan thanks Xiu for the splints and declines |
| 05:20 | Xiu asks the clerk to enter both racers | Xiu asks to enter alone in the red skiff |

Tan remembers her mother's advice to judge a crewmate on dry land. She values steering and dependability separately. The second gift gives her a reason to reconsider Xiu as a neighbour. Both women still want to beat each other. Neither has bought a roof or received the tag.

The carved bird is a second body Xiu can attend to. If it breaks before she speaks, the clerk hears nothing. The upstream agreement survives. Auntie Qing remains at the stall and receives no automatic account of either conversation.

## Try changing a different fact

Keep both payments and change what Tan sees at the tiller. The same goals produce a refusal. This also demonstrates saving just before a decision.

```python
from living_wuxia import Chronicle
from living_wuxia.split_oar import before_race

c = before_race()
c.background.run(limit=3)
assert c.markets.balance("tan") == 4
assert len(c.social.answers("activity/pair/1")) == 1
c.social.record("tan", "xiu", "steering", "unsafe",
                reason="Tan sees Xiu's hand tremble on the tiller.")
c = Chronicle.loads(c.dumps())
assert c.background.run().due == ("review/tag/1",)
assert c.social.answers("activity/pair/1")[-1].decision == "decline"
assert c.social.standing("tan", "xiu")["neighbours"] == "stands by the family"
assert "Just me" in c.known("clerk", "tag")[0].statement
```

The player may speak, ask for a witness, check the rules of the race, refuse or take another approach. For example, **only if the player refuses** and ends the watch, the keeper can record that choice as follows.

```python
from living_wuxia.split_oar import split_oar

c = split_oar()
c.social.answer("activity/tag/1", "clerk", "decline")
c.intervals.resolve("review/tag/1", "Keep the last tag on its hook.")
c.intervals.end("Close the desk.")
assert c.social.agreed("activity/pair/1")
assert not c.social.agreed("activity/tag/1")
```

## Give an NPC a reason to change

Use `c.social.record` for established history and individual GM rulings. A `Response` describes a future change a particular NPC could make. Choose words that mean something to that person. An older sister can resent a younger brother's boasting while still trusting him with the family accounts.

```python
from living_wuxia.relationships import Response
from living_wuxia.split_oar import before_race

c = before_race()
rule = Response("aid", "friendship", "willing to talk",
                "Xiu came back a second time before the rain.",
                toward="xiu", after=2, within=30, gap=5)
c.relationships.watch("tan", rule)
c.background.run(limit=2)
first, second = c.relationships.history("tan", "xiu")
assert first.shifts == ()
change = next(s for s in second.shifts if s.aspect == "friendship")
assert change.causes == (first.origin, second.origin)
c.relationships.unwatch("tan", rule, reason="The morning's work is done.")
assert c.social.standing("tan", "xiu")["friendship"] == "willing to talk"
```

- `toward` selects one person. Omit it to apply the same tendency independently to different people. `subject` narrows the experience and `words` matches the exact detail. A `report` can also require a named witness through `via`.
- `previous` defaults to an unset aspect. Supply the current view to describe a particular transition, or `None` to allow any prior view. A manual reversal starts a fresh count. Removing a response retires its partial count and preserves the history.
- `after` counts distinct incidents. `within` and `gap` set a rolling window and minimum spacing in reference minutes. Retellings of one credited incident cannot drive a second step on the same aspect.
- `when` takes the NPC's own [personal conditions](personal-decisions.md). For example, a witness's warning might matter only while the listener trusts that witness. Qualifying responses use the opinions held before the event's changes. The first qualifying response per aspect wins. Different aspects can change together.
- Use the resulting `View` in a later goal or reaction. The ordinary [background checks](living-world.md) still apply. A grudge can change whom a merchant approaches. The merchant still needs stock and a route to the buyer.

## Encounters the keeper can use

The five new actions can be used in `Ambition` or `Goal`. Give each its own opportunity and reason. A guest is a body at the meeting place. Views, witnesses and memories belong to people. Protect player characters before running background time. A question requiring the player goes through `Invite` and waits for a decision.

| Interaction | Whose perspective changes if a response matches | Subject |
| --- | --- | --- |
| `Support` | Recipient `aid` and giver `gave` after actual payment from the giver's purse | Stated purpose |
| `Overture` | Recipient `offer` after hearing the proposal | Topic |
| `Respond` | Proposer `accepted`, `declined` or `undecided` and respondent `joined` on acceptance | Topic |
| `Disclose` | Outside listener `disclosure` | Confidence key |
| `Recount` | Listener `report` about the person described, with the speaker recorded as witness | Report topic |
| Guided `Rehearse` | Pupil `lesson` and tutor `student` | Skill |
| `Purchase` | Buyer `sale` and seller `customer` | Quote key |
| Live bout conclusion | Competitors `win`, `loss` or `draw` | Bout key |
| `scenes.say` | Identifying listeners `speech` | Topic |

Use `c.relationships.follow("jun", "mei")` to retain future training, sales and bout memories without prescribing a reaction. Watching a response also enables this tracking. A missed lesson, a rejected purchase, a walkover or a later ruling supplies no such experience. Existing campaigns need no new profiles. The keeper decides who cares about what.

A spoken offer opens a proposal with the sender's answer only. `Respond` checks the actual offer and the line its recipient heard. A revised offer requires a fresh reply matching `terms`. Silence, a private choice and an answer delivered to the proposer remain distinct. An ordinary agreement gives no automatic legal power, debt, marriage, transfer of property or authority to speak for a house.

For speech, `to` and `witnesses` are hearing bodies. Use `recognised_by` with the person IDs of listeners who identified the speaker. A masked rider's voice can be remembered without being attributed to a particular rival.

## A confidence broken in private

In [the seal tests](../tests/test_relationships.py), Jun trusts Mei with an old secret. Mei tells Su. Jun still trusts Mei when deciding whom to bring aboard. Su can warn Jun later. If Jun trusts Su's testimony, he now seeks a guard. If he doubts Su, he remembers the warning and still trusts Mei's discretion. His opinion of her medical skill survives either way.

1. Record the request, understanding and original circle with `c.social.confide`. A deliberate `Disclose("su", "seal", "Mei")` by the confidant creates a trace to an actual listener outside the circle.
2. Give Su a separate opportunity to use `Recount("jun", "mei", "disclosure", "warning", "Mei told me about your seal.", "Su", on_subject="seal")`. This selects Su's own experience of that breach. Supply `origin` as well to tie the account to one particular occurrence. The keeper authors Su's version, which can be biased.
3. A `Response` to `"report"` can require `via="su"` and `when=(View("su", "testimony", "reliable"),)`. The engine preserves the account even if Jun doubts it. A second listener cannot turn the report into a firsthand account. Use the existing confidence trace for further deliberate relays.

## Inspect a network in private

```python
from living_wuxia.split_oar import split_oar

c = split_oar()
crew = c.network.pair("tan", "xiu")
assert crew.outward.standing["racing"] == "rival"
assert crew.inward.standing["crew"] == "partner"
assert c.network.contacts("xiu", aspect="crew", view="partner", mutual=True) == ("tan",)
assert c.network.pair("tan", "mother", house="willow").kin[0].relation == "daughter"
route = c.network.route("xiu", "mother", max_hops=2)
assert route.people == ("xiu", "tan", "mother")
assert c.network.route("mother", "xiu", max_hops=2) is None
assert not c.known("mother")
```

`pair` returns both histories. `last_initiators` preserves ties when different people initiated changes at the same instant. `contacts` and `common` can look outward or inward. `mutual=True` requires a shared aspect and, if supplied, the same view. `route` follows current directed opinions, defaults to active people and returns the supporting changes on each link. An unfiltered route can include an enemy. Check willingness, distance and channels before an introduction. The query sends no news.

Private journals using these additions use `lw-29` with the existing Scale IX rules. Reloading recomputes the events and checks the recorded consequences. Keep the journal and the network out of player-facing narration unless somebody has learned those facts.
