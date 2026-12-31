# Phase V · The Jianghu, Murim and independent martial society

The [full chapter](../rules/phase-05.txt) covers fifteen sections. These four optional openings show how the keeper can run a martial life between fights as well as on the mat. Each Python block starts fresh. To continue an actual opening from disk, replace its initial scene creation with `c = Chronicle.loads(path.read_text(encoding="utf-8"))` using a Python `Path` and the imported `Chronicle`. The private journal includes everybody's secrets.

```sh
mkdir -p saves
python3 -m living_wuxia --martial poles --save saves/yard.json
```

## An invitation at the seventh pole

Tao has brought a visitor into the [Low Practice Yard](../living_wuxia/seven_poles.py) on the strength of a note written behind a ferry ticket. Shen will lend the visitor a cloth pole until noon. It costs nothing to watch. On the deck the visitor has to escort Tao and a tray past Lin. At one o'clock Tao has paid work writing petitions. He wants to keep his fingers whole.

> Tao lifts the tray to the height of his chin. “If I see a gap, do I take it or wait for your word?”

The newcomer might ask to practise alone, borrow a pole, ask Tao to lead, or go and price the tea next door. Lin has already accepted. Tao has asked a question. Give each person room to answer in their own time.

```python
from living_wuxia import Chronicle
from living_wuxia.seven_poles import seven_poles

c = seven_poles()
match = c.bouts.get("deck")
assert c.martial.recognised("poles", "morning lesson") == {"guest"}
assert not c.martial.recognised("lantern", "morning lesson")
assert not c.social.agreed(match.proposal)

# One possible conversation leaves Tao free to choose his own route.
c.bouts.answer("deck", "guest", "accept")
assert not c.social.agreed(match.proposal)
c.bouts.answer("deck", "tao", "accept")
c.bouts.start("deck", position="Lin in the centre, Tao at the near rail")
c.bouts.exchange("deck", "move", "The two poles bind beside the tray.",
                 position="Lin underneath, Tao a pace from the left line",
                 witnesses=("shen",))
again = Chronicle.loads(c.dumps())
assert again.bouts.get("deck").position == "Lin underneath, Tao a pace from the left line"
assert again.bouts.get("deck").outcome is None
```

Now ask what the escort does about the bind. If Lin lets go, Tao may have an open lane and a tray suddenly tipping towards him. Spillage was never settled in the terms. A claim about it belongs before Shen. Let a disagreement matter even if the chalk mark disappears at sunset.

Use `challenge` with a fresh key and `Terms` whenever the parties change their agreement. Every entrant and companion must accept the same terms. A new version cannot inherit their answers. Starting also needs the judge and everyone involved to be active and attentive at the venue. Name only witnesses in a position to see that exchange. Use `tell` for the part someone actually takes away. Overhearing the judge is a different source from seeing the fall.

| Call on a bout | What it keeps |
|---|---|
| `move` | The last position persists unless a replacement is supplied. |
| `reset` | Supply the new position. Spent intervals remain spent. |
| `pause`, `resume` | An interruption holds the exchange. Check the parties again on resumption. |
| `stop` | The bout closes without a winner. A later attempt needs a new agreement. |
| `win`, `ruling` | Name the winner as `actor`. A present judge can rule after a participant is incapacitated. |
| `concede` | Name the entrant yielding as `actor`. The other entrant wins. |
| `interval`, `draw` | The last timed interval produces a draw. An untimed exhibition can end level by explicit decision. Deciders require a winner. |

The drum on the chalk deck is a deadline for an objective. Resolve who crossed when it sounds. The sandglasses in the north are a different custom with a draw at expiry. Advance time, exertion and injury according to the exchange. A call to `exchange` spends no time itself.

## Two schools, one flag

Teachers once signalled across a closed river. Both banks saw the rising flag. Neither could reliably see the wrist beneath it. The same opening phrase now produces two useful but incompatible first movements.

```python
from living_wuxia.seven_poles import seven_poles

c = seven_poles()
m = c.martial
assert m.lineage("turn") == ("staff", "turn")
assert m.lineage("lift") == ("staff", "lift")
assert m.mastery("lin", "turn") == "Skilled"
assert m.mastery("lin", "lift") is None
assert m.evidence("lin", "lift")[-1].witnesses == ("shen",)
assert m.assess("lin", "turn", conditions=("cloth pole", "room at the ribs")).possible
assert m.assess("lin", "turn", conditions=("cloth pole",)).missing_conditions == (
    "room at the ribs",)
```

Lin's northern turn brings the tip safely under cover. A falling passenger needs the southern lift to leave it within reach. A competent defence can spoil a rescue. The test here is whether the pupil can change the decision under pressure. Ask for the first movement, then show the passenger's hand.

Register a distinct variation with `teach`. An `Art` names its purpose, force, movement, drill, strength and limitation. Record the source, and the parent where there is one. With `demonstrate`, a failed attempt can teach something precise without changing the recorded level. The eight descriptions in V.6 apply to the particular practice. The keeper awards the demonstrated level and judges how rusty or reliable it is today.

`assess` checks the currently directed body. It needs every listed trait, sense and required condition, plus at least one of the listed supports if the list has any. The result includes bodily conditions and the latest evidenced level. A possible attempt can still be a beginner's first try. Check actual equipment, resistance, fatigue, attention and the cost of using an internal method before deciding what follows.

```python
from living_wuxia.white_pines import white_pines

c = white_pines()
m = c.martial
assert m.mastery("mari", "balance") == "Grandmaster"
assert not m.assess("mari", "balance").possible
assert m.assess("mari", "balance", conditions=("contact",)).possible
assert not m.assess("im", "gate", conditions=("shaft",)).possible
assert m.assess("im", "gate", conditions=("shaft", "tested resonance")).possible
assert not m.assess("dal", "gate", conditions=("shaft", "known gate")).possible
```

Mari can read the pressure at an elbow with an ordinary mortal body. She has good reason to avoid a rival able to lift the whole platform. Im can make his spear hum under the right roof. Changing courtyards gives an observer time to notice him tapping the shaft. Buying the spear does little for someone who lacks his shoulder route.

## Who will answer for a stranger?

At the yard, compare the laundry workers' vote in the Seven Poles, the hiring judgement of Far Lantern Escorts, the neutral second door at Snow Thread, the street contacts of Loose Straw and the salaried authority of River Pursuit. A single introduction can have five different consequences. Start with the person who actually heard it.

Here is one way a debt could arise. During a rainstorm a petition writer gives his last sheet of oiled paper to a pupil whose ink is running. By the time the claims open, the writer has three customers and nothing to write on. One party remembers a favour, the other a promise. Shen offers to listen before anybody approaches a disciplinary officer.

```python
from living_wuxia.seven_poles import seven_poles

c = seven_poles()
c.social.propose("paper", "shen", ("tao", "lin"), "Replace what kept the claim legible.",
                 consequences="The writer can still take the matter to the officers.")
c.martial.obligation("paper", cause="The last dry sheet was used on Lin's claim",
                     limits="This morning's rain", fulfilment="Supply a usable sheet",
                     witnesses=("shen",))
c.martial.interpret("paper", "lin", "One sheet today", reason="I borrowed one sheet")
c.martial.interpret("paper", "tao", "Oiled paper", reason="The customers queue outside")
c.social.answer("paper", "lin", "accept")
c.social.answer("paper", "tao", "undecided")
assert len(c.martial.positions("paper")) == 2
assert not c.social.agreed("paper")
```

A neighbour might supply the paper, Tao might forgive it or the officers might recognise a claim for lost work. Record the actual settlement and who heard it. `social.agreed` answers only whether all parties currently accept those words. A sworn formation requires its own established mechanism. Neither an introduction nor a favour grants authority over another person.

For a longer campaign, keep refusals in `recognition` alongside earlier invitations. Check a dated grant's stated limits and any later change of standing. Record a revocation with `accepted=False` when appropriate. An expired loan, a retired teacher's private skill and a freshly painted sign can all coexist. The last decision on a roll remains on file until changed.

## Two panels before rehearsal

At 05:30 Aunt Qiu has paid for [Sun and Moon](../living_wuxia/panels.py) to stand upright at Shell Bell Quay before rehearsal. Zhu will leave for a wedding at 14:00. Old Yu can sign for a delivery even if he disputes its condition. The difference between those two people matters to the captain.

| Option at the rack | Expected arrival | What remains unsettled |
|---|---|---|
| The dawn boat | 10:00 | The open deck takes spray. The traveller with the awning expects another passenger. |
| The south cart | 12:30 | Fair weather leaves 90 minutes before Zhu goes. Rain may close the ford. |
| Yan Swift with a letter | 06:00 | She can warn Zhu if asked. Her sword cannot balance the frame. |

Only the keeper has the complete manifest of risks. Reed has heard about the deck and ford. Plum has yet to hear about the wedding. Let them talk to each other. A dry strip of wrapping paper stuck to Moon might tell a careful inspector more than either briefing.

```python
from living_wuxia.panels import glazed_panels

c = glazed_panels()
e = c.escorts
goods = ("sun", "moon")
boat = e.plan("panels", "reed", goods, modes=("boat",), observer="reed")
cart = e.plan("panels", "reed", goods, modes=("cart",), observer="reed")
assert (boat.arrival, cart.arrival, c.reading("sky")) == (600, 750, 330)
# A possible quiet trip after the crew arranges cover.
e.travel("panels", "reed", goods, boat.legs[0])
assert c.calendar.active("fitting")
assert e.outstanding("panels") == goods
e.inspect("panels", "moon", condition="Upright, gilt intact", source="Yu in the wings")
receipt = e.deliver("panels", "reed", goods, evidence="Yu signed both lines of the tally")
assert receipt.on_time and not e.outstanding("panels")
assert c.atlas.position("plum") == "willowwake"
```

An escort contract records agreed work. Each named item takes one unit of capacity. For bulky pieces define the route limit in the same units. Commit an uninterrupted leg for a carrier and the named items only. A second guard and anything left on the rack stay where they are. Split trips run in sequence on one clock. For journeys that overlap, resolve the shared timeline with the keeper before committing movement. Calling two whole trips spends both durations.

Reed or Qiu can authorise `reroute`. Establish how the crew learns new orders. A hidden closure can invalidate a plan based on an old report. Recheck the weather before the crossing, add a route delay or closure if warranted, and make a fresh plan if conditions have changed. For a passenger use an actual person with their own movements and answers. The manifest tracks goods.

In this example the cart takes seven hours, the two screens cost twelve strings to escort and fitting is possible from 09:00 until 14:00. Rehearsal starts at 18:00. An arrival exactly at rehearsal is late. A handover records the actual evidence and condition even if it was partial or late. Ask what the customer accepts, who pays for a repair and who gets invited back. An uneventful trip can earn the entire fee.

## The last blanket

The [White Pines](../living_wuxia/white_pines.py) opening starts at 06:00. A watch or a host's word can secure a traveller a place in this circle. There are two places near the kitchen, and one night of hospitality. The prize is a whole winter indoors. Asking the host for work is a perfectly good alternative to entering.

```python
from living_wuxia.white_pines import PRIZE, white_pines

c = white_pines()
assert c.services.quote("shelter", 2).possible
assert not c.services.quote("shelter", 3).possible
# The keeper has established that a local sent word from the stable before the draw.
c.meetings.enter(PRIZE, "guest")
draw = c.meetings.lock(PRIZE)
assert len(draw.pending) == 6
assert c.atlas.position("guest") == "stable"
```

Entering a name leaves the person where they were. Allow travel and rest before starting that bout. With three wrestlers the house needs three appointments. With four it needs six. Use the optional order in `lock` to set the actual lots, listing each pair once. The default uses entry order. The order suggests whom to invite next. An unresolved appointment can wait for a doctor while two other people compete.

For a played bout, `offer_wrestling` gives the next pair the house terms. Take both answers and call `start` after both arrive. Keep permanent bodily refinement. Blows, weapons, deliberate qi discharge and borrowed enhancements are outside the agreement. For other contests give `challenge` its own terms and optional meeting key. Use `meetings.record` for a resolved offstage appointment, including the reason for a walkover. A live bout occupies its appointment until stopped or settled.

The second opening jumps to 15:00 after Dal and Jisu drew and Yun beat Jisu. The demonstration uses three minutes per glass. One clean grounding can end a meeting before the first runs out. The keeper establishes the contact, how much time passes and which witnesses can follow it.

```python
from living_wuxia import Chronicle
from living_wuxia.white_pines import PRIZE, last_bout, wool

c = last_bout()
assert c.meetings.get(PRIZE).standings == {"dal": 1, "jisu": 1, "yun": 2}
restart = wool(c, "afternoon", touching=("dal", "yun"))
assert restart.position == "Standing" and restart.outcome is None
saved = c.dumps()

# Dal holds Yun down while his own strip stays clear.
wool(c, "afternoon", touching=("yun",), witnesses=("cook",))
assert c.bouts.file("afternoon").winners == ("dal",)

# The same position with a different continuation.
even = Chronicle.loads(saved)
for glass in range(3):
    even.advance(3)
    even.bouts.exchange("afternoon", "interval", "Both strips still clear.")
assert even.bouts.file("afternoon").winners == ("yun",)
```

| Observed finish | Dal | Jisu | Yun | Rooms |
|---|---:|---:|---:|---|
| Both still standing at expiry | 2 | 1 | 3 | Yun |
| Dal's strip alone touches | 1 | 1 | 4 | Yun |
| Yun's strip alone touches | 3 | 1 | 2 | Dal |

Leaving the mat or grounding both strips together restores standing. A pause for injury preserves position. A concession or a judge's award settles that appointment. File a concluded result once. A withdrawal records the reason, concedes outstanding appointments and preserves earlier results. The strongest lifter could finish last without anyone having to diminish their strength.

When the highest eligible totals tie, the keeper establishes whether all the remaining contenders want to share. Pass their names to `share` only after agreement. Otherwise provide the actual lot order to `lots`. The final odd name waits. Deciding bouts are untimed and leave the original marks intact.

```python
from living_wuxia.white_pines import PRIZE, white_pines

c = white_pines()
m = c.meetings
for a, b in m.lock(PRIZE).pending:
    m.record(PRIZE, a, b, "draw", reason="No clean fall after three glasses")
c.advance(24 * 60)
assert m.lots(PRIZE, ("dal", "jisu", "yun")).bye == "yun"
m.record(PRIZE, "dal", "jisu", "concession", winner="dal", reason="Jisu yields")
c.advance(7 * 60)
m.lots(PRIZE, ("dal", "yun"))
end = m.share(PRIZE, ("yun", "dal"))
assert end.standings == {"dal": 2, "jisu": 2, "yun": 2}
assert set(end.winners) == {"dal", "yun"}
```

In a three-way tie the first surviving wrestler faces the waiting entrant after the midday meal. For larger ties bring the survivors back the following day. These are local customs. The keeper advances the clock, checks recovery, hears any objection and can move an appointment if the people involved actually do so. The meetings service checks the field and scores. It has no universal lunch hour.

## A second ending on paper

Cho saw the second bout and then left. Baek the cook stayed. Suppose Cho puts Yun's name over the picture of the rooms and a reader takes the caption literally.

```python
from living_wuxia import Chronicle
from living_wuxia.white_pines import PRIZE, last_bout, wool

c = last_bout()
wool(c, "afternoon", touching=("yun",), witnesses=("cook",))
c.bouts.file("afternoon")
c.letters.write("hill", "writer", "winter-report", "Yun won the rooms.",
                source="Pine Pass copy", previous="first")
trip = c.letters.preview("hill", "stable")
assert trip.arrival == 15 * 60 + 45
c.atlas.travel(trip.actor, trip.legs[0])
c.letters.deliver("hill", ("guest",))
assert not c.known("haejin", "winter-report")

# Baek knows the morning sheet and issues a separate correction from the mat.
c.letters.write("cook-copy", "cook", "winter-report", "Dal won the rooms.",
                source="Baek at the mat", previous="first", carrier="runner", correction=True)
trip = c.letters.preview("cook-copy", "stable")
for leg in trip.legs:
    c.atlas.travel(trip.actor, leg)
c.letters.deliver("cook-copy", ("guest", "haejin"))
back = Chronicle.loads(c.dumps())
assert back.letters.lineage("cook-copy") == ("first", "cook-copy")
assert [a.statement for a in back.known("guest", "winter-report")] == [
    "Yun won the rooms.", "Dal won the rooms."]
assert len(back.known("haejin", "winter-report")) == 1
assert back.meetings.get(PRIZE).winners == ("dal",)
```

Each edition has a writer, source and carrier. A writer continuing a version must have written it or learned that account. A courier can carry a sealed page. The courier travels in their primary body. Use `hand_over` at an actual meeting to transfer the paper and `deliver` for the people who read it or hear it read. A preview leaves the carrier in place. Its optional arrival deadline includes the specified minute. A correction remains somebody's claim. It can be ignored, copied or disputed.

At 18:00 the stable hand has heard both accounts. Haejin has only heard Baek. One might send a pupil to Yun on the strength of the illustrated throw, even while accepting Dal's claim to the rooms. Another might want the cook to write next year's letter. Ask what each wants from the news. The innkeeper still has the keys.

## A review at the table

**Depth.** Play one day through two households. Follow the use of a borrowed pole, a promise, an injury or a paid crossing into the following morning. Check what changed for the person who waited at home. Keep quiet days when the answer is very little.

**Originality.** Try carrying the same story between the two societies. A return journey with a dead escort's lantern may count as a fine act of loyalty on the river. In the winter valleys a host may be more concerned about who covered the missing watch. Give each speaker an ordinary reason for caring.

**Balance.** Change a single circumstance and play the exchange again. Remove contact from Mari, move Im to an unfamiliar gate or give Lin only a hand's breadth behind the elbow. A real advantage should remain useful wherever its conditions hold. A famous name can open the right door without determining the outcome inside. Scoring and journal checks are reproducible. The relative difficulty of different opponents still needs campaign play.
