# The drum across the canal

“Miss it again and I'll have to describe my victory to you.”

Last year Fu spent a week demonstrating on the lid of Wen's rice pot. The dent still fills with water when the roof leaks.

## XVI.6–9 · Work in other people's time

A person can arrive early to warm their hands on the drumhead. A friend can miss the whole thing while making a good living at a workbench across the canal. When the two meet again, one will give a very particular account of the morning.

The [chapter](../rules/phase-16.txt) leaves the cause, interpretation and significance of a development to the keeper. These examples keep its date, the remaining time and the portions of a person's life already used. Run each Python passage independently. All code in this guide works with the private chronicle. Before answering in character, go back to what that speaker has actually heard, inferred or witnessed.

**Depth.** Play a single morning first from the shop, then from the yard. Compare what the same person would be free to say at the canal bridge at 10:20, 10:40 and 11:15. The appointment, the contestants turning up, the result, the decision to tell a friend and the walk to that friend's workplace all have their own circumstances. A missing step between two of these events can be the most interesting thing that happened.

**Originality.** A second childhood spent in a fast garden can turn someone younger than their teacher into the older of the two. A tiny change in a familiar material can convey that history. In the seed store, a gardener works with the same plum stock for twenty springs. Outside, a friend renews the paint each winter. Decide which coat the returning gardener would recognise if a piece flaked off.

**Balance.** Give the player the whole benefit of a precise instruction. Five spare minutes can be enough to put away the files. No amount of care at the bench can make an opponent stay at the yard. In a month of instruction, count the days with a willing teacher, what can still be practised alone, how much work fits the available stores and the reason to stop. Ask the same of a rival spending the month in another district.

## A morning measured in hinges

Run `python3 -m living_wuxia --live reminder`. The summer orders have arrived. Wen can make a pair of screen hinges from the prepared blanks in a quarter of an hour. The spindle needs oil after five pairs. Fu wants a witness to a victory she expects to have. The two opponents have already agreed to a rematch. The judge will lend them a floor at half past ten.

After a request to work until eleven and give a timely reminder, allow ten minutes to walk and five for putting away the tools. Check that bridge before relying on it. The worked morning assumes the ordinary journey is still available.

```python
from living_wuxia.drum_yard import drum_yard, morning

c = drum_yard()
order = morning(c)
assert order.until == 660
assert order.elapsed == 75
assert c.reading("canal") == 615
assert c.workshops.stock("brass") == 5
assert order.paused == ("Leave for the drum yard?",)
assert c.atlas.position("worker") == "forge"
```

At 10:15 describe the file on its hook, five finished pairs on the shelf and the time available to reach the canal. Wen could still go. An enquiry about spare blanks deserves a number. Keep the reminder in the same state until Wen decides.

```python
from living_wuxia import Chronicle
from living_wuxia.drum_yard import drum_yard, morning, stay

c = drum_yard()
morning(c)
saved = c.dumps()
c = Chronicle.loads(saved)
assert c.workshops.blanks("brass") == 3
assert c.dumps() == saved
order = stay(c)
assert order.elapsed == 120
assert c.workshops.stock("brass") == 8
assert c.bouts.get("skin").winner == "red"
assert not c.known("worker", "result")
```

The last forty-five minutes include the opening of the yard and a seven-minute contest. Both opponents can act during Wen's work. The private example gives Fu the first touch. When bringing these events into another game, use the actual combatants, position and adjudicated exchanges in [the martial chapter](phase-05.md).

What does Fu say if she wins? Perhaps she asks to see the pot first. Let the walk take its thirteen minutes along the quay if she calls at the shop after the shift.

```python
from living_wuxia.drum_yard import drum_yard, morning, stay, bring_news

c = drum_yard()
morning(c)
stay(c)
bring_news(c)
assert c.reading("canal") == 673
assert c.known("worker", "result")[0].source == "Sister Fu"
```

The weather could change. Chalk might refuse to risk his shins on a wet floor. A provider can close the yard. The original arrangement is still part of the morning's history.

```python
from living_wuxia.drum_yard import drum_yard, morning, stay

c = drum_yard()
morning(c)
c.bouts.answer("skin", "blue", "withdraw")
stay(c)
assert c.bouts.get("skin").winner is None
assert "called off" in c.intervals.history("match")[0].outcome
assert not c.known("worker", "result")
```

Play the other morning. Wen chooses to go, tidies the tools and reaches the yard at 10:30. These two short legs are clear of other intersections. The keeper judges that Chalk has learned to turn the long way around Fu's extended elbow. Wen sees the last touch.

```python
from living_wuxia.drum_yard import drum_yard, morning, contest

c = drum_yard()
morning(c)
c.intervals.end("Go and watch.")
c.advance(5)
trip = c.atlas.plan("forge", "yard", actor="worker")
c.atlas.travel("worker", trip.legs[0])
assert c.intervals.due() == ("match",)
contest(c)
c.advance(7)
contest(c, winner="blue")
assert "Chalk" in c.known("worker", "result")[0].statement
assert c.workshops.stock("brass") == 5
```

Let the loser speak first if that feels natural. “I should have stayed and oiled the spindle” has a different meaning in each history.

## Put another life on the same clock

A `Turning` holds one question the keeper will need to resolve. Give it a world, an absolute reading on that world's clock, a cause and a question. Use `period` and an inclusive `through` for a recurring decision. Omit the latter for a continuing obligation. Keep regular hours and invitations in the calendar. Mark the consequential occasions that might intersect the current order. A closure can change the answer to a question already on the books. Withdraw a future question with a reason if its cause disappears.

A `Span` is one permission to use a stretch of time. Record the body doing the work, local endpoint, activity, limits and conditions for interruption. Companions retain their own agreements and activities. The body needs present control to start an order and advance it. If the body moves into a different world, reconsider the order in light of the new clock.

```python
from living_wuxia.intervals import Turning
from living_wuxia.drum_yard import drum_yard

c = drum_yard()
i = c.intervals
i.schedule("silver", Turning("canal", 570, "A buyer in another town", "Does she bid?"))
i.begin("tea", "worker", 600, activity="Share a pot of tea.", limits="At the shop",
        interrupt_for="A visitor asking to see me.")
before = c.dumps()
assert i.preview().duration == 30
assert c.dumps() == before
assert i.step().due == ("silver",)
i.resolve("silver", "She buys both pieces from a different smith.")
assert i.step().endpoint
assert i.end("Back to work.").elapsed == 60
assert not c.known("worker", "silver")
```

The keeper can pause privately to settle a distant bid and continue the scene in a single response. A personal interruption should have a cause that affects the order, calls for a decision or fulfils an agreed reminder. The interruption field is private. Decide how the information reached the participant and give them only that much.

```python
from living_wuxia.intervals import Turning
from living_wuxia.drum_yard import drum_yard

c = drum_yard()
i = c.intervals
i.schedule("caller", Turning("canal", 550, "A rider reaches the shutters", "Does Wen hear?"))
i.begin("tea", "worker", 600, activity="Drink tea.", limits="At the shop",
        interrupt_for="A visitor.")
i.step()
c.people.perceive("worker", "hearing", "door", "Under the eaves", "Three taps.")
i.resolve("caller", "A rider seeks a receipt for the missing saddle.",
          interrupt="Answer the door?")
assert i.preview().duration == 0
assert "saddle" not in str(c.known("worker"))
i.resume("Leave it to the shopkeeper.")
assert i.step().duration == 50
```

When several questions coincide, `due` lists their keys in a stable order for reference. Resolve their actual priority from the fiction. Two independent arrivals can both happen. If each claims the same berth, settle that conflict before recording either traveller as aboard. A pause can wait for the other rulings at that instant.

```python
from living_wuxia.intervals import Turning
from living_wuxia.drum_yard import drum_yard

c = drum_yard()
c.add_world("pocket", 3, parent="canal")
i = c.intervals
i.schedule("hatch", Turning("pocket", 90, "The egg moves.", "Is the chick free?"))
i.schedule("cart", Turning("canal", 570, "The carter stops.", "Who meets him?"))
i.begin("chalk", "worker", 600, activity="Mark the boards.", limits="No cutting.",
        interrupt_for="Delivery of the fittings.")
assert set(i.step().due) == {"cart", "hatch"}
i.resolve("hatch", "The chick breaks one corner of the shell.")
i.resolve("cart", "A wheel needs greasing. No delivery.")
assert i.step().endpoint
```

A change of rate can move the next intersection. Ask for a fresh projection after a change. `duration` is in common reference minutes. `local` is the arrival on the worker's clock. `elapsed` counts local time actually stepped for this order. The training book and workshop settle how much of it produced anything.

```python
from fractions import Fraction
from living_wuxia.intervals import Turning
from living_wuxia.drum_yard import drum_yard

c = drum_yard()
c.add_world("jar", 2, parent="canal")
i = c.intervals
i.schedule("pour", Turning("jar", 5, "Steam lifts the lid.", "Is there enough tea?"))
i.begin("brew", "worker", 550, activity="Brew tea.", limits="One pot.",
        interrupt_for="Boiling over.")
assert i.preview().duration == Fraction(5, 2)
c.change_rate("jar", 3, "The jar touches the stove.")
assert i.step().duration == Fraction(5, 3)
```

`walk` yields each boundary for the keeper to settle, including the endpoint. It stops on an outstanding pause. The low-level clock, movement and crossing operations still support their existing uninterrupted journeys. They do not run a calendar by themselves. Before using one, check that the way is clear to that arrival. An overdue question retains both the scheduled time and the actual time of resolution. For an incompatible intervening decision, return to a verified earlier state and follow the chapter's correction procedure.

## Seven nights in a warm room

Open `--live lamps`. Outside the door Sparrow has a debt to her sister, fourteen coppers in the authorised allowance and a wick that must last a week. Inside, Wu has seven packets of food. Master Ta is out on the step trying to decide what the fourth verse means.

```python
from living_wuxia.seven_lamps import seven_lamps, shut, read_until

c = seven_lamps()
shut(c)
read_until(c)
assert c.markets.balance("guard") == 14
assert c.harvest.available("rice") == 0
assert c.training.get("verses").spent == 42 * 60
assert c.letters.carrier("slip") == "guard"
assert not c.known("reader", "verse")
```

On the third night Ta sends advice as far as the threshold. Sparrow can leave a sealed note with the reader after the door opens. A later delivery cannot improve a line Wu already practised last week.

```python
from living_wuxia.seven_lamps import seven_lamps, shut, read_until

c = seven_lamps()
shut(c)
for night in range(1, 8):
    read_until(c, night)
assert len(c.intervals.history("lamp")) == 7
assert len(c.intervals.history("paper")) == 1
assert c.training.get("verses").spent == 42 * 60
c.atlas.locate("reader", "outer", reason="Wu steps over the sill.")
c.letters.deliver("slip", ("reader",))
assert "twice" in c.known("reader", "verse")[0].statement
```

A different lock can change everything. The caretaker spends nine coppers of the allowance on an urgent repair. Sparrow can be paid twice. On the third night Wu sees the slit go dark. The missing money, the repair and the folded note are three things to discover.

```python
from living_wuxia.seven_lamps import DAY, seven_lamps, shut, read_until

c = seven_lamps()
shut(c)
c.markets.pay("allowance", "smith", 9, "The lock froze.")
assert read_until(c).paused
assert c.now == 3 * DAY
assert c.markets.balance("allowance") == 1
assert c.harvest.available("rice") == 4
```

The worked histories assume an available packet, six hours for study each day and an ordinary climate inside the room. If the rice gets wet, stop at the damage. A question still due in the private record needs a keeper's ruling. Allow a neighbour to offer food or Sparrow to negotiate a new arrangement. A new expense needs its own authority.

## A basket at the heel

Run `--live heel`. Master Te's passenger once caught a buckle in the cuff of his turning sleeve. He now puts a basket behind every beginner's heel. Eleven knows what it costs to buy eggs in winter.

```python
from living_wuxia.basket_turn import basket_turn, first

c = basket_turn()
first(c)
assert c.reading("pass") == 430
assert c.training.get("heel").spent == 6
assert c.reserves.get("pupil", "stamina").amount == 9
assert c.intervals.current().paused
assert not c.services.quote("lesson").possible
```

The handle catches a cuff. Let Saffron decide whether to tuck up the sleeve, shift the foot, consult Eleven or finish early. A good answer may render this particular exercise easy. If Eleven offers the chalk mark and Saffron accepts, one possible continuation follows.

```python
from living_wuxia.basket_turn import basket_turn, first, repeat

c = basket_turn()
first(c)
repeat(c)
assert c.training.get("heel").remaining == ("Moving cart",)
assert c.training.get("heel").spent == 20
assert c.reserves.get("pupil", "stamina").amount == 6
```

The half hour includes preparation and six final minutes in the shade. Four repetitions settle the still basket in this history. Next time, a passenger can lean. Even a perfect recovery might upset a pot of hot soup. Ask Eleven what happens when the soup belongs to the paymaster.

## A door painted every winter

Run `--live plum-wood`. The plum stone grows grain, and the gardener tends the grain bed before experimenting with grafts. This history assumes no crop failure. Each planting season leaves a hundred hours for experiments. Ten years of good rain can teach a great deal about wet wood.

```python
from living_wuxia.plum_calendar import YEAR, plum_calendar, winters, return_home

c = plum_calendar()
before = c.known("guest")
winters(c, marry=True)
assert c.reading("seed") == 20 * YEAR
assert c.reading("vale") == 10 * YEAR
assert c.longevity.exposure("guest").age == 48
assert c.longevity.exposure("friend").age == 41
assert c.households.match("home").partners == ("painter", "friend")
assert c.known("guest") == before
return_home(c)
assert c.known("guest", "door")[-1].statement == "The door is gold."
```

The answer to the marriage question belongs to Song and Nine Reds. The keeper can play either history. The gardener has agreed only to the work inside the seed. Even a friend who has waited ten years can leave a light on without having spent those years waiting.

```python
from living_wuxia.plum_calendar import plum_calendar, winters, return_home

c = plum_calendar()
winters(c, marry=False)
assert c.training.get("bloom").remaining == ("Bloom on dry wood",)
assert len(c.intervals.history("paint")) == 10
return_home(c)
assert c.known("guest", "door")[-1].statement == "The door is gold."
```

In either history the paint on the latch has worn through to green. The gardener could knock or ask for a paper cone of almonds from the window. Let Song decide how to greet an old friend.
