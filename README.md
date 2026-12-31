# Living Wuxia

A text RPG about martial lives in a world of cultivation. The game master invents the people and decides what their circumstances allow. The Python package keeps exact time and preserves the difference between what happened and what somebody heard.

## Phase I

Read the [52 original sections](rules/core.txt) together with [cosmology, creation, world structure and history](rules/phase-01.txt). These are the complete texts for this stage of development. The Many Shores is an optional setting. Running the example does not start a campaign or select a setting.

## Run the example

From this directory, use Python 3.11 or newer. Everything uses the standard library.

```sh
python3 -m living_wuxia
python3 -m unittest discover -s tests
```

After 25 reference minutes the three local readings are 25, 75 and 150. The gate has just closed. Its next opening is minute 80, with arrival at 84. The courier hears a report from the pilot. Only the keeper has the explanation.

## Use a chronicle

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

Use an integer or a Fraction for time. A parent must exist before a dependent clock can be anchored. A rate change takes effect at the current instant and changes the future pace of dependants. A route has its own schedule in reference minutes. The closing instant excludes entry. Admitted travellers can finish crossing. Give the return direction its own route.

The keeper decides access, cargo, costs, exposure, interruptions and whether to go. Previewing a passage spends nothing. Split an advance at a consequential change. The model covers positive rates and stable schedules. Reversals of history, suspended time, disappearing bridges, unattended simulation, character choices and full combat are outside this first package.

The calendar helpers in [calendar.py](living_wuxia/calendar.py) use signed year labels without a year zero. Negative one immediately precedes year one. The difference between the same anniversary in years 1 and 51 is 50.

## Preserve a session

The private JSON journal contains all established facts, changes and accounts. The keeper can inspect any of them. Give a player only the appropriate account text. The observer view is a storytelling aid in trusted code. Access control remains the host’s responsibility. Use a neutral subject name for reports. Give later facts new keys to preserve earlier events.

Use `python3 -m living_wuxia --save saves/example.json` after creating the local `saves` directory. The example writes a new file, checks it by reading it back and refuses an existing path. Keep private journals outside public commits. The example never uses a real player's save.

This repository contains the first engineering package. The tests check its arithmetic and persistence. Numerical correctness alone cannot establish the fairness of a campaign.
