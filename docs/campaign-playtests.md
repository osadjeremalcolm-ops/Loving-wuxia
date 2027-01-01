# Package XXVI · A letter after the rains

“There's my friend. Long night ahead. Stay a while?”

Zhu Su has a basket of letters and a free evening. Ninety days ago, you tied lanterns together on this quay. There was a room to let above the bazaar, right at the far end of the delivery route. In another telling of this season, you let Zhu Su work alone. Would the same person still be standing here?

## Take over the conversation

Run these commands at the repository root with Python 3.11 or newer. Use fresh names for saves. The first command plays an authored example from creation to the reunion. Like every campaign journal, the result contains private keeper information.

```sh
python3 -m living_wuxia --playtest crown --save letters.json.gz
python3 -m living_wuxia --resume letters.json.gz --verify
python3 -m living_wuxia --resume letters.json.gz --panel cultivation --width 32
python3 -m living_wuxia --resume letters.json.gz --paths
python3 -m living_wuxia --speak letters.json.gz --say "I'll stay. Who still needs a letter carried?" --save stay.json.gz
python3 -m living_wuxia --resume stay.json.gz --context
```

The reply belongs to the player. Offering to carry a letter does not put one in your pack. The keeper can decide what the courier says and frame any new delivery using the [ordinary turn system](free-form-turns.md). To make a different choice from the same moment, start with `letters.json.gz` again.

The command prints the two outcomes for the keeper before displaying the reunion. Only the shared-watch branch is exported. The other branch's events, knowledge and choices do not enter that save. Running without `--save` leaves no campaign behind.

## Run all seven openings

```sh
python3 -m living_wuxia --playtest all
```

The [campaign runner](../living_wuxia/playtests.py) uses the same character creation, rulings, turns, markets, neighbours, world simulation and [archive](runtime.md) as regular play. Each run creates a separate temporary database. Life seed 4 fixes the starting draws. The district, form, experience, road seed and supplied d20 faces exercise different parts of the game. They are example inputs for this test. Players can choose their own origins, risks, opponents and methods in an ordinary campaign.

| District | Form and training | Road seed | Spar / drill faces | Courier | Address after resting | Address after helping |
| --- | --- | --- | --- | --- | --- | --- |
| `tern` | Harbour draw | net | 1 / 5 | Lin Lan | Quay | Quay |
| `quince` | Fox practitioner | pear | 6 / 7 | Qian Su | Bazaar | Quay |
| `basin` | Human teacher | dust | 9 / 9 | Lu Yue | Quay | Quay |
| `crown` | Eel adept | kelp | 10 / 11 | Zhu Su | Bazaar | Quay |
| `roof` | Untrained ember | flame | 14 / 13 | Luo Tong | Quay | Quay |
| `tables` | Crane initiate | wing | 17 / 15 | Qiu Su | Bazaar | Quay |
| `grove` | Sapling adept | sprout | 20 / 17 | Zhu Xin | Bazaar | Quay |

The addresses are expected outcomes for these particular people. The runner compares them with the decisions people actually make. No address is assigned by the test. The two different outcomes for couriers left alone are important. Someone who likes living near the boats can keep that address for reasons of their own.

### What each campaign checks

1. **One exchange at home.** A relative guards a red cord beside a post. The player knows how the cord is tied. One opposed attempt costs two stamina and one minute. The ruling and face remain in the journal.
2. **An interrupted lesson.** A ferry bell catches the player five minutes into a fifteen-minute exercise. The archive closes and reopens. Continuing twice with the same request identifier must finish the exercise once. The course records fifteen minutes and the exercise costs three stamina.
3. **An actual sale.** After resting, the player follows the lower road and buys one local item. The stall loses a unit, the player's purse loses the quoted price and the item appears in the local pack. A retried request cannot sell a second unit. The traveller leaves the purchase at that stop.
4. **Two histories.** At the city quay, the player meets six residents and speaks to the courier. The archive forks at that conversation. On one branch the player rests for half an hour on each of two evenings. On the other they spend the same time sharing the lantern watch. Both branches then move to the letter keepers' courtyard.
5. **Ninety days of rain.** The household offers shelter. A reminder on day 43 interrupts the stay. The runner reopens both branches and resumes the remaining 47 days. It checks equal elapsed time, the courier's friendship and housing decision, and a pupil's independent advancement to Body Tempering with a working art.
6. **The return.** The original fork point is still readable. The player walks back to the quay. The person who speaks must be present and address the player. A compressed save is written, read back and checked before the runner gives the keeper a playable result.

### Inspect your own campaign

`--resume FILE --verify` accepts a plain journal, a compressed journal or a sealed handover directory. Earlier sealed editions still use the [matching chapter selection](archive-guide.md). Verify the existing file directly. The command refuses `--save`, never rolls a pending die and leaves every open invitation for the player. It reports a scene, an unfinished turn, a watch or an open invitation. An invitation takes precedence when it interrupts a turn.

The [verification code](../living_wuxia/verification.py) rebuilds the journal, compares the original events with the saved events, then reconstructs from compact JSON. It checks the scene, all populated panels at 28 columns, the offline folio, the player and keeper briefings, remaining steps, active watch, due decisions and pending invitations. The report contains counts and the kind of stop. It omits the content of both briefings.

A draft or a record without a current player scene cannot pass this check. Finish creation or recover the last playable stopping point. A valid earlier save can also pass. Confirm you selected the right revision with the keeper before replacing any later progress.

```python
from living_wuxia import playtest, verify_campaign

report, life = playtest("quince")
print(report.render())
before = life.dumps()
check = verify_campaign(before)
assert check == report.check
assert life.dumps() == before
print(life.scenes.resume().render())
```

## Release checks

Run both commands on the proposed release. A nonzero exit means a check failed. Keep the first failing district, command and engine revision for reproduction. The runner accepts `--save` only with a single district.

```sh
python3 -m unittest discover -q
python3 -m living_wuxia --playtest all
```

The automated suite also covers these cases outside the two histories.

- [Combat and cultivation](../tests/test_campaign_conflict.py) compare failure, partial success and success at each opening. A practitioner wounded during a spar must regain the use of an injured function before that body can demonstrate it in a directed examination. The failed validation spends no qi. An intact second body and previously recorded rulings remain valid.
- [Long watches](../tests/test_campaign_horizon.py) cover one full year, 300 autonomous drills, a reminder and a limit on decisions per batch. At the last instant of a watch, unfinished business can resume without extending the deadline. A pending invitation still needs its player's answer.
- [Street schedules](../tests/test_campaign_roads.py) check the time each interaction takes against both participants' commitments. If a five-minute talk fits and a thirty-minute watch does not, the player sees only choices that fit.
- [Taking over a campaign](../tests/test_campaign_release.py) covers answering the courier, damaged saves, mismatched handovers, interrupted work and read-only checks.

These are fixed, reproducible histories. They catch changes in the tested rules and persistence paths. They leave open questions for human play, including whether missed opportunities are understandable, whether a relationship feels earned and whether long stretches of travel are enjoyable. Passing the checks does not publish a release.
