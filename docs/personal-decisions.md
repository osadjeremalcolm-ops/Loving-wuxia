# The Paper Bell

A bean rattles inside the paper bell tied to Min's ankle. At Ash Stair, a single stroke of the bronze gong starts a timed crossing of the plum stakes. Three strokes summon the rope crew and close the yard until noon. You hold the mallet.

```sh
python3 -m living_wuxia --paper-bell trust --save trust.json
python3 -m living_wuxia --paper-bell doubt --save doubt.json
python3 -m living_wuxia --resume trust.json
python3 -m living_wuxia --resume doubt.json --recall bell
```

Use fresh filenames. A GM can run either scene, show the player the opening, and accept any response. The commands leave the mallet on its hook. Everything below is a keeper's guide and contains information the player might never learn.

## One change in a relationship

A charcoal porter reports a muleteer caught in a fraying net. Bo repeats the warning privately to two candidates. Qiao knows the examiner hung a straw muleteer under the stair as part of a rescue trial. Min never heard that. The keeper has yet to establish what is in the net.

| Decision | Min trusts Bo's warnings | Min doubts Bo's warnings |
| --- | --- | --- |
| 05:10 and 05:12 | Qiao and Min each practise once | Same |
| 05:13 and 05:15 | Bo delivers the same warning separately | Same |
| 05:20 | Qiao suspects a false alarm and practises | Same |
| 05:24 | Min gives up her run and asks for three strokes | Min practises a second time |
| Next player decision | At 05:24 the keeper hears a request for rescue | At 05:36 the keeper hears a request for a timed run |

Only Min's opinion **of Bo's warnings** changes. Bo's opinion of Min stays the same. Qiao might be wrong. No amount of trust makes a second-hand account true. The game records the request and stops before the keeper's answer. See [the scene](../living_wuxia/bell_paper.py) and [both continuations](../tests/test_bell_paper.py).

This code runs after the shell examples. It inspects the keeper's private record of what happened and the much smaller set of words the player heard.

```python
from pathlib import Path
from living_wuxia import Chronicle

def load(name):
    return Chronicle.loads(Path(name).read_text(encoding="utf-8"))

c = load("trust.json")
other = load("doubt.json")
assert c.known("min", "stair") == other.known("min", "stair")
assert c.personality.history("min")[-1].motive == "rescue"
assert other.personality.history("min")[-1].motive == "trial"
assert c.personality.history("qiao")[-1].refused == ("rescue",)
assert c.known("keeper", "effigy") == ()
print(c.scenes.inspect())
```

Suppose the player declines and **chooses to keep watching**. The following is one possible continuation. It does not settle whether anybody needed rescuing. If the player leaves to investigate, end the watch instead and adjudicate that journey.

```python
c = load("trust.json")
request = c.background.history("min")[-1]
c.social.answer(request.event, "keeper", "decline")
c.intervals.resolve(request.review, "The mallet stays on the hook.")
c = Chronicle.loads(c.dumps())
stop = c.background.run()
assert (stop.reason, stop.when) == ("question", 40)
assert stop.due == ("review/qiao/4",)
assert c.scenes.speech("activity/qiao/4").body == "qiao"
assert not c.social.agreed("activity/qiao/4")
```

Qiao completed her own practice and now wants a timed run. Min's offer cost her a place even though the keeper declined. A fresh report could change either person's beliefs. Record what the player actually perceives and pause the new scene before handing back control.

## Giving people different reasons to act

Use `c.background.plan` for a standing instruction with a fixed preference order. Use `c.personality.pursue` when a person's **priorities** may change. Both share one clock, one set of claims and one campaign ledger. No conversion of earlier orders is needed.

Start with something the person wants, something they might give up for it, and one circumstance that could change their mind. Supply their motives in their own terms. A rival can respect a competitor's skill, distrust their discretion, and still be the first to help when a bridge fails. Write a separate opinion for each relevant aspect through `c.social.record`. A rank, a profession or a bloodline never creates a temperament on its own.

Here is a second setting. Rui usually puts paid work first. A report from a particular foreman can draw her away. Two measured bouts at the wheel give her the confidence to ask the potter for a paid trial. An invitation costs no copper and guarantees no employment.

```python
from living_wuxia import Body, Chronicle, Opportunity, Person, Place
from living_wuxia.background import Investigate, Invite, Rehearse
from living_wuxia.motives import Heard, View
from living_wuxia.personality import Experience, Goal, Reaction, Temperament

c = Chronicle()
c.add_world("valley")
c.atlas.add_place("kiln", Place("valley", "White Kiln"))
for who in ("potter", "rui", "foreman"):
    c.people.add_person(who, Person(who.title()), Body("Human", senses=("hearing",)),
                        place="kiln")
c.social.record("rui", "foreman", "wages", "keeps his word",
                reason="He paid the girls who unloaded the cracked jars.")
c.training.begin("rim", "rui", "Cut the rim in one turn")
c.leads.offer("shift", Opportunity("kiln", "Kiln office", "A sick glazier",
              "Recruit a replacement", "Dust", "overtime"), closes=12, places=1)
c.personality.set("rui", Temperament(
    ("livelihood", "craft", "curiosity"),
    reactions=(Reaction("Rui will ask about extra hours if she trusts the paymaster.",
                        when=(Heard("overtime", source="Foreman", within=30),
                              View("foreman", "wages", "keeps his word")),
                        prefer=("curiosity",)),)),
    reason="She is saving to rent a wheel of her own.")
c.personality.pursue("evening", "rui", "kiln", (
    Goal("Earn a place", "livelihood", (
        Invite("potter", "trial", "Will you pay me for the next dozen?", "Rui"),
    ), requires=(Experience("Steady the rim", "success", 2),)),
    Goal("Steady the rim", "craft", (Rehearse("rim", "cut the rim", 5),), target=2),
    Goal("Check the notice", "curiosity", (
        Investigate("shift", "Worth checking", "Ask the steward about the rate"),
    ), target=1),
), first=10, period=10, reason="Take turns at the kiln.")
c.intervals.begin("firing", "potter", 60, activity="Watch the fire.",
                  limits="Stay at the kiln.", interrupt_for="Someone asks for work.")
assert c.background.run(limit=1).when == 10
c.tell("rui", "overtime", "Foreman", "The kiln needs another glazier.")
stop = c.background.run()
assert [r.motive for r in c.personality.history("evening")] == [
    "craft", "curiosity", "craft", "livelihood"]
assert c.leads.meetings("shift")[0].state == "expired"
assert not c.leads.accepted("shift")
assert (stop.reason, stop.when) == ("question", 40)
```

The message was already out of date when Rui made her inquiry. She had no way to know that in advance. The GM still decides what the steward says, whether another opening exists, and what reaches the potter. Try omitting the `c.tell` line. Rui finishes her practice sooner and asks the potter at minute 30.

## How a decision works

1. The current body must still belong to the original person and be able to act here. A player, a protected companion, a dormant practitioner and someone on duty cannot be made available by changing priorities.
2. The engine checks reactions against that person's evidence. All conditions in a single reaction must hold. Matching preferences move to the front in written order. A matching refusal removes the motive even if another reaction favours it. The rest retain their usual order.
3. Each eligible goal has a motive, a distinct aim and one or more actions. Goals sharing a motive keep their written order. A goal can lie dormant until its requirements are met. A missing report does not count as a failure.
4. The next action must satisfy the normal [standing order checks](living-world.md). A second choice can use real supplies, time and money without advancing the first choice's target. If a preferred action was out of reach, a later decision can draw on that experience. An unanswered player decision cannot count as an in-world refusal.
5. If several people need the same resource or a simultaneous conversation could change a decision, the GM establishes precedence. The next decision is checked again. A clerk delivering a warning and a disciple deciding whether to depart at the same instant can produce a different result in either order.
6. A request that needs an answer opens a review and retires that aim. After the review, other unfinished goals remain available on their scheduled dates. A new decision to approach someone again requires an explicit revision or a fresh plan. A plan ends when all its goals have met their targets or retired, its dates run out, or the keeper withdraws it.

The engine does not read natural language to invent a person's values, opinions or acceptable actions. The GM supplies these once and revises them when warranted. A new message, a changed relationship, a failed crossing, unavailable stock or completed work can then change the next decision without a new script for that date.

## Evidence and memory

| Condition | Evidence that can change a decision |
| --- | --- |
| `Heard(subject, statement=..., source=..., within=...)` | The latest incoming primary account, optionally scoped to one source. An exact statement can be required. The age limit is inclusive in reference minutes. The speaker's own copy never renews a rumour. |
| `View(toward, aspect, value)` | The actor's current opinion of that person on that particular subject. The reverse opinion stays independent. |
| `Identity(field, value)` | A lived affiliation or experience in the current personal record, such as loyalties, occupations, households or upbringing. Hidden lineage and private development notes are excluded. |
| `Interest(lead, intent=..., belief=...)` | The actor's own latest interpretation of a prospect, even if it has since closed in secret. |
| `Crossing(outcome, course=...)` | The actor's latest resolved cultivation attempt, optionally for a particular course. Success, partial gain, failure and interruption are distinct. |
| `Experience(aim, result, count)` | Earlier primary actions taken (`success`) or missed (`setback`) by that individual under the same aim across personal plans. Asking for a crossing is an action. Only `Crossing` can establish the result. |

`Relay(guest, subject, source)` repeats the speaker's latest incoming words at the same place with attribution. It checks actual hearing, avoids repeating the same exchange and leaves traced confidences to the social service. A protected listener's receipt stops the clock for a response. `Investigate(lead, belief, intent)` records an inquiry at the site from the investigator's own report. A new report can prompt another inquiry. A closed opportunity does not disclose its closure in advance.

Use `c.personality.consider(key)` for a read-only assessment now, `history(key)` for the actual decisions, `progress(key)` for primary actions by aim and `memory(person, aim, result)` for the event identifiers. `profiles(person)` retains dated changes and their reasons. Keep all of these private. Use the speaker's actual words, visible actions and the player's accounts for narration.

Reorder or revise a person's motives with `c.personality.set`. Keep motives referenced by live plans until their goals change. Use `c.personality.revise(key, goals, reason=...)` to reconsider opportunities at the same site. Reusing an aim preserves its earned work and personal memory. A revision reopens retired aims still below target, so remove any request the person would not renew. Use a fresh aim for genuinely different work.

New personal decisions and news use journal format `lw-28` under the complete Scale IX edition. The engine rechecks personal evidence, priority, action and ledger effects during replay. A sealed handover retains the same player pause. Older chronicles need no profiles or migration. The [decision tests](../tests/test_personality.py) cover private evidence, interrupted schedules, conflicting reactions, changes of mind, replay and simultaneous messages.
