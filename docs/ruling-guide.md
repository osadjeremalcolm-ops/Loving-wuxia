# The first ring of the bell

At Lark Lock, two long peals mean that the river gate is coming down. A single peal, by a relatively recent amendment to the harbour rules, means the bell keeper would like somebody to come up and chase a monkey off the roof.

Today the monkey has the clapper.

Keeper Dan knows the rule because he wrote it. His daughter Bao, returning after nine years in the hills, knows the old rule in which one peal calls every boat through. The new ferry pilot knows exactly what the first ring means, and has finally caught sight of the particular animal he blames for last year's incident with the red hats.

Who has to roll?

Read [XVII.1–7 and XVII.17–18](../rules/phase-17.txt) alongside [sections 13, 14, 39 and 50](../rules/core.txt). Every Python passage below starts afresh. The named people, local rules and selected faces are examples. Carry an established campaign's resolution method forward.

## Settle the facts first

Dan can read the notice from his desk. Bao cannot read it from the bend in the river. The pilot has a perfectly good speaking trumpet. If the player says “I shout, ‘Keep clear!’” and Bao is within easy earshot, give her the words. Let her decide what to do about them. A roll here would put the uncertainty in the wrong place.

```python
from living_wuxia import Chronicle

c = Chronicle()
r = c.rulings
refused = r.direct("notice", "Bao", "Read the notice from the bend",
                   possible=False, basis="The wall faces the other way.")
assert refused.face is None and not refused.success
heard = r.direct("hail", "pilot", "Make the warning audible",
                 basis="A clear morning, a speaking trumpet and one boat length.")
assert heard.success and heard.check is None
c.tell("Bao", "gate", "The new pilot", "Keep clear!")
r.settle("hail", "Bao hears the warning.")
assert not c.known("Bao", "amendment")
assert c.now == 0
```

A ruling answers a question. The keeper still records elapsed time, use of the trumpet, testimony and movement wherever they matter. For a routine exchange of a bowl for three coppers, a payment and a few words may be the entire record needed. Use `direct` where a settled question deserves a durable reason, especially if someone might challenge it later.

Start at the intended change. Can the person reach it, recognise it, apply enough force or authority, and sustain the method long enough? Could that method produce the result? State the positive evidence for a genuine comparison in `scale`. A negative answer can finish the question immediately. An open question about something smaller may remain.

> “I can hold the gate up,” says Bao. “I can't make the river wait.”

Suppose she has already held both leaves of the gate together during a flood. Let her do it now. If getting to the wheel in time is the only doubt, resolve the race once. If moving the gate dislodges the people standing on it, pause before the lift whenever Bao can see them and the danger falls outside what the player authorised.

## Name the part that can go right

The shutter at Dan's desk is jammed. Mei, who has replaced pins like this before, has checked the new pin against a spare fitting. The hinge is under a tiled eave. Rain on the roof makes a fine sound and no difference to her grip.

```python
from living_wuxia import Chronicle
from living_wuxia.rulings import Factor

c = Chronicle()
q = c.rulings.frame(
    "pin", "Mei", "Make the shutter turn freely",
    scale="Mei has an intact pin, the right punch and firm footing.",
    stake="If the pin binds, the shutter may have to stay closed.",
    partial="The pin holds the shutter closed but the latch binds.",
    danger="A hard miss could bend the only spare pin.",
    difficulty=13, obstacle="The upper hinge sits in a cramped recess.",
    terms=(Factor("skill", 2, "Mei repairs her own shutters."),
           Factor("preparation", 1, "She checked the fit against a spare.")))
assert (q.score.total, q.target, q.threshold) == (3, 13, 10)
assert (q.odds.full * 100, q.odds.at_least_partial * 100) == (55, 70)
r = c.rulings.draw("pin", face=9)
assert (r.score, r.margin, r.outcome) == (12, -1, "Partial Success")
assert not r.success
c.rulings.settle("pin", q.partial)
c.tell("Dan", "shutter", "At the desk", "The wind stops coming through the gap.")
assert c.known("Dan")[0].statement.endswith("the gap.")
```

Dan can feel the draught stop without having tested the latch. If Mei needs daylight for another job, opening the shutter is still a real problem. Decide whether she wants to risk the pin now or fetch a second one after lunch. A partial success never accepts a price on her behalf.

### Where the modifier comes from

Here is how to read the seven terms for **one** comparison. Zero is the starting point in each row. Omit a neutral term or keep it with its reason when the neutrality matters.

| Term | Bounds | An example of evidence in this scene |
|---|---:|---|
| `attribute` | −2 to +3 | A damaged thumb makes holding the pin difficult. |
| `skill` | 0 to +4 | Mei has repaired this kind of fitting without supervision. |
| `technique` | −2 to +2 | An angled tap can drive the pin while her wrist stays clear. |
| `equipment` | −2 to +2 | A forked punch has a lip that prevents the pin slipping sideways. |
| `circumstances` | −4 to +4 | Mei must finish before the lamp burns out. |
| `preparation` | 0 to +3 | She already tested the fit. |
| `experience` | 0 to +2 | She remembers that the old frame twists when the upper room fills with people. |

Mei used two of these in the example. For a factor that affects feasibility and control, identify the capacity left over after the work becomes possible. For two sources of hindrance in the same term, consider the combined effect and give one amount. A repeated reason cannot stack bonuses or duplicate a fixed obstacle, even after changes of case and spacing. Matching terms on opposite sides can describe equal training and cancel out. Two descriptions of the same cause still need human judgement.

### Surfaces and rivals

A fixed target describes a particular problem. Choose the nearest demand on the current scale. A drifting cloth within easy reach suggests 7. Distinguishing a new track in good light suggests 10. A cramped fitting starts at 13. Fine copying through warped glass might demand 16. Holding separate flows in a damaged passage might demand 19. Explain the additional demands at 22 and at 25 or above. Keep the original target when a person gets better at the same job.

An opponent who can adapt has a different role. Use 11 plus their applicable defence. In the following exchange the defender's familiarity matters only because the challenger is using the old opening. The defender's experience belongs on one side of the comparison.

```python
from living_wuxia import Chronicle
from living_wuxia.rulings import Factor

c = Chronicle()
q = c.rulings.frame(
    "cord", "Bo", "Touch the belt cord",
    scale="Both staves are already within reach of the belt.",
    stake="One point for a touch. The defender keeps it otherwise.",
    partial="The shaft slips past the guard but falls short of the cord.",
    danger="The challenger loses this point.", opponent="Lan",
    terms=(Factor("attribute", 1, "Quick hands"),
           Factor("skill", 2, "Independent staff practice"),
           Factor("technique", 1, "A hook around this guard"),
           Factor("equipment", -1, "Slippery grip")),
    defence=(Factor("skill", 3, "Expert defence"),
             Factor("experience", 2, "Lan knows this opening.")))
assert q.target == 16
r = c.rulings.draw("cord", face=13)
assert r.score == q.target and r.margin == 0 and r.success
winner = q.actor if r.success else q.opponent
assert winner == "Bo"
c.rulings.settle("cord", "Bo takes the point. Both are still standing.")
```

The single point goes to the defender on any margin below zero under these terms. In another school a lost grip can leave a key on the mat between two people. Nobody gets possession until somebody takes it. Use the competition's actual rules. If neither side has a natural claim to defend, decide how the school assigns the first challenge. Alternation, lots and a final inspection of the physical position can all make sense.

## The chalk line in the Seven Poles yard

[Phase V](phase-05.md) already knows who accepted, who can stop a bout, where the judge is and what the entrants agreed to. In this continuation both Tao and the newcomer independently choose to participate. Tao wants the freedom to take a gap. Count that cooperation once when it matters. The newcomer is trying to make the gap, and the result is still short of getting Tao all the way across.

```python
from living_wuxia.seven_poles import seven_poles
from living_wuxia.rulings import Factor

c = seven_poles()
c.bouts.answer("deck", "guest", "accept")
c.bouts.answer("deck", "tao", "accept")
c.bouts.start("deck", position="Lin at the middle pole. Tao near the side line.")
q = c.rulings.frame(
    "gap", "guest", "Open enough space for the tray",
    scale="The borrowed cloth pole reaches Lin's shaft.",
    stake="Tao's tray needs a full hand of space.",
    partial="The tray can turn but only edge on.",
    danger="The tray could tip and spill the cups.", opponent="lin",
    terms=(Factor("circumstances", 1, "Tao turns with the pole."),),
    defence=(Factor("skill", 2, "Lin can recover a pole through wet laundry."),))
r = c.rulings.draw("gap", face=10)
assert r.margin == -2
c.bouts.exchange("deck", "move", q.partial, position="Cups against the near rim.",
                 witnesses=("shen",))
c.rulings.settle("gap", q.partial)
assert c.bouts.get("deck").status == "live" and c.bouts.get("deck").winner is None
```

> Tao looks down at the cups. “Which one of you ordered soup?”

Somebody could steady the tray, try a new route, give up or wait for the drum. The judge can still intervene. Time for the move depends on the exchange. The label `guest` identifies the actor for this ruling. The bout checks actual participation and place. A crew, beast or distant working can have a label in a comparison too. Naming it grants it no means of acting.

## What exact odds can tell a teacher

Subtract the seven terms from the target to obtain the required face. Subtract the target from the actual action score to obtain the margin. A face of 1 or 20 is simply a face. On the stone steps beside the lock, Dan chalks a line for each possible throw.

| Required face | Critical failure | Failure | Partial success | Success | Strong success | Exceptional success | Full or better |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 6 | 0 | 2 | 3 | 5 | 4 | 6 | 75% |
| 11 | 1 | 6 | 3 | 5 | 4 | 1 | 50% |
| 16 | 6 | 6 | 3 | 5 | 0 | 0 | 25% |
| 22 | 12 | 6 | 2 | 0 | 0 | 0 | 0% |

```python
from fractions import Fraction
from living_wuxia import OUTCOMES
from living_wuxia.rulings import odds

equal = odds(11)
assert dict(zip(OUTCOMES, equal.counts)) == {
    "Critical Failure": 1, "Failure": 6, "Partial Success": 3,
    "Success": 5, "Strong Success": 4, "Exceptional Success": 1}
assert equal.full == Fraction(1, 2) and equal.at_least_partial == Fraction(13, 20)
assert odds(9).full - equal.full == Fraction(1, 10)
assert odds(1).full == odds(-1).full == 1
assert odds(-1).counts[-1] > odds(1).counts[-1]
```

A target that exceeds the best possible action score can leave room for real work. The apprentice can loosen a hinge in time for Bao to arrive. Tell a competent apprentice that the gate itself is beyond them. If the sole intention is an immediate lift, that question is already settled. Here the player wants to know whether the apprentice can at least leave Bao a useful opening.

```python
from living_wuxia import Chronicle

c = Chronicle()
q = c.rulings.frame(
    "west", "apprentice", "Lift the west leaf",
    scale="A lever reaches the jam. Only the first little movement is possible alone.",
    stake="Alone you might loosen the hinge. The gate will stay down.",
    partial="The hinge comes free.", danger="The lever could crack.",
    difficulty=22, obstacle="The whole weight rests on the bent pin.")
assert q.odds.full == 0 and q.odds.at_least_partial * 100 == 10
r = c.rulings.draw("west", face=20)
assert r.margin == -2 and not r.success
c.rulings.settle("west", q.partial)
assert c.rulings.consequence("west") == "The hinge comes free."
```

At the other end of the range, a master can complete ordinary work even on a 1. Compare quality only where the difference has consequences. If the only possible result is the same band on all twenty faces, `frame` refuses the comparison. A keeper can settle any case earlier when distinct bands would all mean the same thing in play.

The six margins are −10 or lower, −9 through −4, −3 through −1, 0 through 4, 5 through 8 and 9 or higher. A critical failure can realise the danger already present. A miss may just cost time. A partial can secure a smaller part. Success gets the intended change. Strong and exceptional results can improve control, reduce waste or open a credible opportunity. A cleanly separated flame can light two lamps. It cannot reveal who took the oil.

## One flame, one comparison

At [Aunt Fei's guest house](phase-09.md), a ward protects seated guests. A blade dividing a flame can coexist with it. Whether Han can see the join long enough is a separate uncertainty. The ward, the sword working and the ruling can all refer to a single comparison.

```python
from living_wuxia.expressions import guest_house
from living_wuxia.rulings import Factor

c = guest_house()
q = c.rulings.frame(
    "wick", "guard", "Light both lamps",
    scale="Han can see the join between the two tongues of flame.",
    stake="The stair needs a light.", partial="Only the near wick catches.",
    danger="Both flames could go out.", difficulty=16,
    obstacle="A guest is turning with a broad sleeve over the table.",
    terms=(Factor("skill", 3, "Han has lit the shrine from one flame."),))
r = c.rulings.draw("wick", face=12)
assert r.outcome == "Partial Success"
lamp = c.laws.rule("lighting", ("knot", "turn"), place="room",
                    question=q.goal, basis=q.scale, decision=q.partial,
                    stopped=("turn",), check=r.check)
c.rulings.settle("wick", lamp.decision)
assert c.arts.in_force("room") == ("knot",)
assert lamp.check == r.check
```

The older `Contest` represents an already known comparison here. Its bound of twenty accommodates the positive d20 face. Use `c.rulings.draw` for this procedure. `Contest.roll` samples the signed variation of the separate Phase IX example. A campaign already using that method can continue using it. Combining the two draws would change the odds.

## How often can Bao try?

If the player can cross the slates in one continuous move, decide the slip once. Four tests are justified if each solves a new problem with its own consequence. There might be a loose ridge tile, a dog on the balcony, a merchant owed a debt and an angry monkey at the end. Each can have a different threshold. A good shortcut can avoid three of them entirely.

```python
from fractions import Fraction
from living_wuxia.rulings import odds

assert odds(6).full == Fraction(3, 4)
assert odds(6).all_full(4) == Fraction(81, 256)
assert odds(16).full == Fraction(1, 4)
assert odds(16).any_full(4) == Fraction(175, 256)
```

Four independent successes required at 75% each bring the chance down to about 31.6%. Four independent tries at 25% each give about 68.4% for at least one success. These calculations assume identical odds and independent trials. A single-minded guard remembers the visitor. A snapped lever changes the work. A captive monkey has very strong opinions about a second attempt to get it into a sack.

A new key alone cannot reopen an identical act for the same actor. Give the most recent key and the changed condition. The following replay preserves the lost cake, the newly available tool and the evidence of the first try. The pilot’s hook matters because Bao can now catch the swinging clapper directly.

```python
from living_wuxia import Chronicle
from living_wuxia.rulings import Factor

c = Chronicle()
common = dict(scale="Bao can stand under the bell and reach the monkey.",
              stake="Another boat is coming round the bend.",
              partial="The monkey drops the clapper on the lower tiles.",
              danger="The clapper could go into the canal.", opponent="monkey")
c.rulings.frame("cake", "Bao", "Take back the clapper", **common)
assert c.rulings.draw("cake", face=6).outcome == "Failure"
c.rulings.settle("cake", "The monkey ate the cake and kept the clapper.")
c.advance(2)
c.rulings.frame("hook", "Bao", "Take back the clapper", **common,
                follows="cake", changed="The pilot hands up his boat hook.",
                terms=(Factor("equipment", 2, "The hook fits the brass eye."),))
assert c.rulings.draw("hook", face=9).success
c.rulings.settle("hook", "Bao has the clapper.")
d = Chronicle.loads(c.dumps())
assert d.rulings.retry_basis("hook") == ("cake", "The pilot hands up his boat hook.")
assert "ate the cake" in d.rulings.consequence("cake")
```

This example uses a simple private record. When cake and clapper are already tracked goods, record the changes with their original owners. `settle` acknowledges a consequence once. It cannot move a tracked item, erase a previous transfer or choose an action for Bao. For several writes that must succeed together, use the [private archive](archive-guide.md) to commit the work as one revision.

The retry check compares the actor label and the goal with case and spacing differences in the goal ignored. Rephrasing the same demand does not change the situation. Deciding whether there is genuinely new leverage remains the keeper's responsibility.

## What was agreed before the throw

If a pilot has already turned the boat and made the chase unnecessary, withdraw an unanswered comparison. When the clock has advanced since framing, the engine asks for reassessment. If the situation changed in the same instant, the keeper should withdraw the comparison just as readily. Place the throw at the instant of uncertainty and then account for time through the normal clock.

```python
from living_wuxia import Chronicle

c = Chronicle()
c.rulings.frame("haul", "Bao", "Pull the boat clear",
                scale="Bow line in hand.", stake="The boat may lose paint.",
                partial="Only the bow swings clear.", danger="The line may part.",
                difficulty=13, obstacle="Current at the stern")
c.advance(1)
c.rulings.withdraw("haul", reason="The pilot has already turned the boat.")
assert c.rulings.withdrawal("haul") == (1, "The pilot has already turned the boat.")
```

The selected faces throughout this guide illustrate particular cases. For a real engine draw, omit `face`. A saved frame holds the agreed comparison. A saved result holds the actual face and its source. Loading either leaves the die alone.

```python
from living_wuxia import Chronicle

c = Chronicle()
c.rulings.frame("peal", "Dan", "Strike the repaired bell cleanly",
                scale="The new clapper swings within the rim.",
                stake="A dull note may go unheard at the bend.",
                partial="The nearer crew hears it.", danger="A misstrike may jam the cord.",
                difficulty=10, obstacle="The knot can slide against the wet wheel.")
r = c.rulings.draw("peal")
assert r.source == "engine" and 1 <= r.face <= 20
d = Chronicle.loads(c.dumps())
assert d.rulings.result("peal") == r
```

### How much of that can Bao know?

Keep `stake` fit to say aloud. Everything else in a comparison may contain private facts. Asking about a probability need never cost time. In a fully open exercise a teacher can review the actual face, named factors, target and margin. For a hidden difficulty, give the player the visible problem and any known terms in ordinary language. Withhold anything else that would give the answer away, including a percentage from which the concealed target could be inferred.

```python
from living_wuxia import Chronicle
from living_wuxia.rulings import Factor

c = Chronicle()
c.rulings.frame("rope", "Bao", "Draw in the rope",
                scale="She holds the near end on a dry stone step.",
                stake="The rope pulls away hard. You could lose your grip.",
                partial="One loop comes free.", danger="The end slips into the lock.",
                opponent="Old Heron under the sill",
                defence=(Factor("experience", 2, "He knows every tooth on this wheel."),))
r = c.rulings.draw("rope", face=10)
before = c.dumps()
visible = c.rulings.explain("rope")
private = c.rulings.explain("rope", exact=True)
assert "Heron" not in visible and "13" not in visible
assert "Heron" in private and "Target 13" in private and "Margin -3" in private
assert c.dumps() == before and not c.known("Bao")
c.tell("Bao", "rope", "Under your palm", "One loop comes free. The next is moving upstream.")
```

Old Heron might have let go when he heard a familiar voice. He might still be trying to save a boat on the other side. Bao has a wet rope running backwards through her hand. Give her the chance to call out.
