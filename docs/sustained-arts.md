# Package XXXIV · Keeping a technique alive

Two masters can spend half a day watching the same gate without landing a blow. A minute of forcing a white-hot cutting thread against a protective shell can cost far more. The keeper establishes what is happening. One local clock settles both sides' commitments.

## When to use maintenance

1. Resolve the opening release through the ordinary arts or combat service. A defined, learned ability needs a live working at the site. Existing release costs, prerequisites and effects still apply.
2. Attach a rate to the working with `c.sustained.maintain`. Give evidence for its demands and the change it is supporting. An encounter can carry several workings. The first payment for a metered technique comes from elapsed combat time.
3. Use `c.combat.resolve` for a fresh attack, interruption or change of objective. All existing maintained techniques in that encounter draw through that interval, including a third participant's work. Use `c.combat.sustain` while the situation stays settled. Use `preview=True` to inspect the next stop privately.
4. Revise the terms of the same working to change its output, end a contact or start another stage. Supply the full new terms. Use `c.arts.end` to drop it entirely. Expiry, interruption and encounter closure end the associated draw. A genuinely independent lingering effect such as smoke can remain a separate ordinary working.

For example, Yu and Bo are already fighting at the ford. Yu knows a technique called `lattice` and can direct three independent lines. Its first stage takes six local seconds.

```python

c.arts.invoke("lanterns", "lattice", "yu", target="The pier",
              result="Three lines hold the entrance", duration=5)
c.sustained.maintain("ford", "lanterns", mode="staged", units=3,
                     intensity="relaxed", review_after=6,
                     evidence="Check the tide before closing the lattice")
plan = dict(activity="Keep the entrance covered")
estimate = c.combat.sustain("watch", "ford", 1, preview=True, **plan)
# After the player authorises the hold, settle once.
receipt = c.combat.sustain("watch", "ford", 1, **plan)
assert receipt == estimate
if "lanterns · stage review" in receipt.stops:
    c.sustained.maintain("ford", "lanterns", mode="channelled",
                         intensity="high", units=3,
                         evidence="The keeper confirms Yu is forcing three lanes shut")
```

Durations for ordinary workings and holds use local **minutes**. A stage's `review_after` is in local **seconds**. Other deadlines, loss of support or depletion can stop the hold first. If an exchange would cross a stage review or expiry, shorten it or settle the interval first. The stage never chooses a transformation, attack or victory on the player's behalf.

## Choosing terms

| Mechanism | Keeper decision |
| --- | --- |
| Sustained | Meter a continuing effect, such as a wind wall. |
| Channelled | Keep concentration available alongside the working's own requirements. |
| Autonomous | Count separately supplied units. One trained formation may govern many swords as one unit. An art that requires focus still needs it. |
| Linked | Supply one or more live working keys in `links`. A broken link requires a new decision. |
| Staged or accumulating | Use `review_after` for the next milestone. Revise units and output with evidence. Use the existing release preparation and consumption rules to spend built-up charges. |

Instantaneous and triggered releases use ordinary invocation when the trigger actually occurs. Charged releases keep their separate gathered deposits. Reserve passive protection for credible pressure. Leave dormant techniques uninvoked. The keeper must establish the effects separately. High expenditure alone cannot buy a new capability.

| Intensity | minimal | relaxed | standard | high | extreme | overdrive | unsafe |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Multiplier | 0.1 | 0.25 | 1 | 2 | 4 | 8 | 16 |

Each unit draws the art's upkeep at the measured grade, scaled by the working's established footprint and the given `factor` for a demonstrated efficiency or demand. Each extra independent working adds 25% strain divided by the practitioner's control. Domain upkeep already paid for normal output receives full credit. Only additional work draws more. Overdrive and unsafe output require the ability to exert oneself. Establish any extra risk through the actual method and the injury or sacrifice rules.

Realm I uses stamina. Realm II onward requires measured qi. The actual supply, live channels, injuries, temporary functions, control and purity matter. Above XVI the encounter also needs an established route or law. `c.sustained.paces(c.combat.get("ford"))` gives the additional draw per local second. The combined flow in the combat receipt includes the underlying stance or exertion and any recovery.

## When pressure is already in contact

Record one continuous contest once, from the pressing side. The keeper establishes contact and the pressure that survives ordinary resistance. Supply `opponent="bo", pressure=4` when the established beam is forcing Bo's compatible protective art to keep responding. For an opposed working, first maintain that working, then name it with `counter="frost-wall"` on the pressing side. Do not register the reverse contest a second time.

One local minute of pressure costs one equivalent interception, accrued continuously. At pressure four, the standard rate is 1.2% of reference reserves per minute for each side before personal efficiency adjustments. At pressure eight it is 4.8%. The attacker's ordinary maintenance is additional. Passive protection uses the actual guardian, coverage, penetration, cost and reserve orders. A continuous hold gives no conversion refund. An uncovered hit or a broken defence needs an exchange. A quiet hold spends no invented impact costs.

Reach, compatibility and changed tactics remain questions of circumstance. Stop and revise the terms when the fighters break contact. For instance, `c.sustained.maintain("ford", "lanterns", evidence="Bo slipped outside, the lattice remains")` returns the lattice to solo standard upkeep. Record injuries and collateral damage through actual resolved contacts. A partial, deflected or lethal event should not be hidden in a long interval.

## Pushing a single attack or response

Use a measured method the fighter has learned. In the coming exchange Yu chooses to spend extra qi on speed because the opponent has been slipping away as the lattice closes.

```python
c.sustained.push("ford", "yu", "lattice", "speed", steps=2,
                 evidence="Shorten the existing 90 ms activation to 60 ms")
```

Use one to three steps. Zero cancels the choice. Each step adds one point to force, guard or penetration, or adds 25% of the original reach or area radius. For speed, divide the existing activation time by one plus 25% per step, rounding up to the next whole millisecond. The choices are `force`, `guard`, `penetration`, `speed`, `reach` and `area`. They cannot create a missing property such as area on a focused release. Measured geometry and live circulation still restrict the move.

The extra cost is the larger of a quarter of the original release and 0.25% of the adjusted reference pool, multiplied by the square of the steps. Enlarging an area also covers at least the additional footprint. The first realm uses stamina. Check the combined costs in the combat preview. The selection expires on a change of encounter revision. Only actually using that technique spends the additional amount, even if it misses. A concession releases neither technique.
