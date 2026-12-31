# When the garden bell rings

A courier leaves Willowwake with news of a shipment. Twenty kilometres away, a clerk at Shell Bell Quay is waiting for the receipt. Inside a willow leaf the bank is slipping. The crew will ring a bell in ninety minutes by their clock. Which happens first?

This review follows one decision through all nine scales. It also tests whether the present population can sustain the schools in the setting and whether the twenty realms leave room for different life histories. **Keep the approved scale values.** The problems found in play concerned when the engine spends time, whose resources it counts and which evidence it uses.

## One journey, two possible outcomes

Start with [Six Harvests](scale-07.md). Ninety days have passed outside. Inside, the crews have raised six crops in 540 days. From 480 baskets they used 300 for households and 60 for seed. The first three lifts carried 36. At the fourth opening, 64 baskets have dried and just 20 are still fresh.

In this particular continuation Lan accepts the order. A [guild agreement](scale-08.md) allows twelve baskets through the bough. Min collects all twelve and the agreement ends. Eight fresh baskets remain, four short of what Ya requested to stitch the bank. The engine leaves the repair and its consequences open. Min tells Yu the goods arrived. Yu flies with the news. The twelve baskets stay with Min.

Yu has a demonstrated sword flight of 80 km/h, sixteen minutes of endurance in this mode and five qi. One leg costs three qi. The [integration test](../tests/test_scale_integration.py) forks a single save after the delivery and before departure.

| What happens | Six garden minutes per outer minute | Xu spends one qi to raise the rate to nine |
| --- | --- | --- |
| Earliest bell on the outer clock | In 15 minutes | In 10 minutes |
| Uninterrupted flight | 15 minutes | 15 minutes |
| Result when the keeper tries to commit the leg | Yu arrives at the quay. The bell is due. | The engine stops before departure. Resolve the earlier question or plan a shorter action. |
| Actual elapsed minutes outside, in the garden and on Root Island | 15, 90, 180 | 0, 0, 0 |
| Yu's remaining qi and time in flight | 2 qi and 1 minute | 5 qi and 16 minutes |
| Xu's remaining qi | 5 | 4 |

The earlier question belongs to the keeper. Yu can remain unaware of the bell. If the keeper wants Yu in the air when it rings, establish an intermediate point or handle the interrupted journey in parts. No one loses resources for an uncommitted leg. Xu's separate decision to drive the spring faster stands.

Try both outcomes from the repository root. The setup in the test chooses a branch for comparison. In a campaign Lan's choice belongs to the player.

```python
from living_wuxia import Chronicle
from tests.test_scale_integration import dispatch

c, source = dispatch()
before = c.dumps()
leg = c.power.plan("blade", "flight").legs[0]
c.power.travel("blade", leg)
assert c.intervals.due() == ("bell",)
assert c.harvest.available(source) == 8
assert c.harvest.lot("delivery").holder == "min"
assert c.atlas.position("yu") == "quay"

faster = Chronicle.loads(before)
faster.inner_worlds.retime("garden", 9, body="xu", function="turn the spring",
                          costs={"qi": 1}, support="Three additional vanes")
assert faster.intervals.intersections(15) == (10, ("bell",))
assert faster.atlas.position("yu") == "willowwake"
```

## What the nine scales establish

| Reference | Check in the engine | Consequence for play |
| --- | --- | --- |
| [I · Existence](scale-01.md) | Root Island depends on Six Harvests, which depends on the Reed Sky. | A route to the garden grants no direct crossing to the island. An ability that depends on a lost source can fail while an unaided local action remains possible. |
| [II · Surface](scale-02.md) | A million Earth surface areas means a thousand times Earth's reference radius. The world uses a rounded allocation of 510,000,000,000,000 km². | Yu's route uses the surveyed 20 km. A global area multiplier never multiplies the local distance a second time. |
| [III · Geography](scale-03.md) | The 3,600 continents, islands, 36 ocean basins and inland waters take 30%, 5%, 64% and 1% respectively. The allocations sum to the entire reference area. | Both piers are on Long Loom. An actual route, its permissions and its conditions still matter. |
| [IV · Residents](scale-04.md) | The opening world count is 1.2 quadrillion. The inner valley has its own census of 2,400. | A visit changes presence. Crossing the quay does not move a household or add its whole home district to the destination. |
| [V · Practitioners](scale-05.md) | 120 trillion cultivators are 10% of the opening population. Of those cultivators 95% are in the first two realms. | A named practitioner occupies an existing place on a surveyed home roll. A second body adds no second resident. |
| [VI · Power](scale-06.md) | Sustained speed, burst range, current function, movement budget and reserve costs have separate checks. | A short combat burst cannot pay for the full 20 km. A rank alone grants no sword flight. |
| [VII · Inner Worlds](scale-07.md) | The sixfold wheel produces six harvests. The bough opens four times for twelve baskets each. | At most 48 of the 120 surplus baskets can leave by this route in this season. Wet roots and dried cuttings have different uses. |
| [VIII · Institutions](scale-08.md) | The growers consent to a particular shipment. Elsewhere, admission capacity depends on actual teaching, lodging and food. | An agreement ending after shipment leaves the existing cargo collectable. Loss of a tutor can close an opening and leaves existing pupils in place. |
| [IX · History](scale-09.md) | Each clock keeps its actual elapsed history. The date of a generation also selects the local boundaries then in force. | A later change of rate or jurisdiction cannot give an older cohort a new childhood. A deadline only raises a question. |

## Are ordinary journeys still meaningful?

The Lark takes 24 hours to cross 960 km of Orchard Sea at 40 km/h. The pears sing for 30 hours. Waiting six hours for the fleet consumes the whole margin. Expiry occurs at the deadline. Arriving then is too late for singing pears even though the boat can still make the crossing.

The same distance gives these **ideal movement times** if the traveller can sustain a suitable method for the full route. The calculation excludes launch, landing, rest, detours, permission and the weight of cargo.

| Realm | Sustained comparison | Time for 960 km |
| --- | ---: | ---: |
| 1 · Body Tempering | 12 km/h | 80 hours |
| 4 · Foundation Establishment | 80 km/h | 12 hours |
| 6 · Inner World Formation | 400 km/h | 2 hours 24 minutes |
| 8 · World Core Formation | 2,000 km/h | 28 minutes 48 seconds |
| 16 · World Lord | 1,000,000 km/h | 3.456 seconds |

The first row is arithmetic alone. A runner needs a way over water. At World Lord the voyage can be shorter than explaining the request, but the traveller still needs a reason to carry someone else's pears. Ranks 17–20 retain individual methods. The table supplies no invented speed for them.

## Can the sects find enough senior practitioners?

Try assigning one different resident expert to each school at the lower end of its usual range. Include every higher standing whose lower end is at least the specified rank. This is a test of numerical feasibility. The counts overlap down the column. Never sum them or assume the people are available to recruit.

| Reed Sky schools | Minimum rank in this comparison | Schools at that standing or higher | Residents of that rank or higher |
| --- | ---: | ---: | ---: |
| Great | 6 | 124,127,572 | 6,000,000,000 |
| Peak | 8 | 4,127,572 | 240,000,000 |
| Sacred | 10 | 7,572 | 1,200,000 |
| Saint | 12 | 372 | 36,000 |
| Immortal | 13 | 12 | 3,600 |

The lower ends fit at every rank on the Reed Sky and on Long Loom. Requiring the upper end everywhere would break the setting. Twelve Immortal Sects cannot each have a different rank 16 resident when only nine residents worldwide reach that threshold. Long Loom has 1,200 Peak Sects and only 360 residents of rank 10 or higher. An exceptional founder, an absent patron, an inherited formation and a resident willing to teach are different sources of power. Establish each separately.

In the Estuary kingdom, 80 people at rank 6 or higher, 18 at rank 7 or higher and three at rank 8 or higher call a cultivation or martial sect their primary affiliation. Counting Returning Tide's 15, three and zero against that pool leaves 65, 15 and three respectively for the remaining 2,443 schools. Giving all four Great Sects their own resident World Core master would exceed that last pool. Returning Tide's 15,000 direct members include 3,000 conventional members. A person holding two posts still eats only one evening meal.

The Great Golden Age offers a different kind of scarcity. The peak counts at ranks 6, 8 and 10 or higher were 30, 50 and 100 times today's. Modern sects can inherit docks, halls and obligations on a scale their remaining members struggle to maintain. A change of era in a story never repopulates the current survey automatically.

## Can people live long enough to advance?

For ranks 1–16, even the latest of the three illustrative attainment ages falls below the lower end of the preceding finite lifespan band. At rank 4 the examples are 85, 32 and 16 years old. At rank 8 they are 780, 250 and 75. These are ages at attainment. Adding them as successive training durations would make the journey artificially long. All three example histories increase through rank 19. The last realm retains an open age.

This check establishes that the illustrative histories can fit within the lifetimes. It says nothing about an individual's chance to break through. Illness, lost years, available teachers, resources, a slower local clock and a decision to pursue another life all matter. For a particular character, compare lived exposure with the actual record of cultivation.

## Running the corrected rules

**Keep the decision in the right scene.** Before a new uninterrupted activity, `c.intervals.require_clear(reference_minutes)` checks pending questions on all clocks. A positive action must wait if another authorised interval is still open. An immediate answer can take place while a question is due. A question precisely at arrival remains due. Gate crossings, messages, cargo, power transmission, ordinary and measured legs, split expeditions, searches, changes of form and paid clock operation use this boundary. A wheel that runs out of fuel midway checks both rates, including its descendants. The keeper can still advance time explicitly to record missed events. For a delegated interval, use `step` or `history.review` to stop at the next boundary.

**Name the actual source.** A wheel-driven method can depend on a living Inner World. Supply `support_world` when calibrating the method or declaring a sustained effort. The engine checks the named world and its chain of support. A source adds a requirement. Crossing rights, habitat, costs and the ability to act still need their own evidence. Omit this field for independent work. In the [loss and recovery test](../tests/test_inner_worlds.py), the wheel stops lifting carts when its parent fails. Yun still carries a bucket by hand. After the pool gains a new source of support, the wheel can work again.

```python
from living_wuxia import Pace
from living_wuxia.six_harvests import garden

c = garden()
c.power.calibrate("hoist", "xu", "reinforced", function="turn the spring",
                  support_world="garden", costs={"qi": 1}, value=200,
                  basis="The spring wheel raised two hundred kilograms at the mill.")
c.power.exert("first", "hoist", 150, result="The basket clears the lip.")
assert c.reserves.get("xu", "qi").amount == 4
pace = Pace("xu", "qi", per=10, draw=1, uses=("turn the spring",), support_world="garden")
c.intervals.begin("winch", "xu", 10, activity="Raise the spillway gate",
                  limits="One turn", interrupt_for="A cry from below")
c.endurance.step("raise", pace, reason="The wheel turns once.")
c.intervals.end("The lock engages.")
assert c.reserves.get("xu", "qi").amount == 3
```

**Follow people home.** In new Wickfire openings, the visiting teacher Jin belongs to the Middle Reach roll, the finest measured roll covering Shell Bell Quay. A loss of attainment follows Jin once through the reach, Long Loom and the Reed Sky. Willowwake remains the place of the lesson. Existing journals retain their original associations. If a finer local survey becomes available, [revisit the association](scale-05.md) using the actual home and the new roll.

**Check the promised class again.** `c.rosters.staffed(key)` tests the booked workers and facility over the remainder of the shift. An injury matters when it blocks this skill. A cancellation, withdrawal, conflicting duty or recovery can remove a place before enrolment. After enrolment the same shortage becomes a problem the school must solve. The keeper decides whether to reschedule, hire another instructor, combine classes or explain the failure to the family.

**Use the historical map.** `c.atlas.areas_at(site, local_minute)` returns the site and its enclosing places on the date in question. At the same minute the last recorded boundary applies. A floating pier changes jurisdiction in the [generation test](../tests/test_epoch_scale.py). For the same 10,000-person sample the earlier setting gives five expected geniuses and the later setting gives one. The expected numbers leave individual talent undecided. For dates before a site was recorded, establish the historical context separately.

## Reproduction and limits

Run the focused examples from a repository checkout with Python 3.11 or newer.

```sh
python3 -m unittest tests.test_scale_integration tests.test_action_boundaries tests.test_seasons
python3 -m unittest tests.test_epoch_scale tests.test_power_travel tests.test_inner_worlds
python3 -m unittest tests.test_returning_tide tests.test_wickfire
```

All nine opening journals from the merged Scale IX engine were loaded, compared byte for byte, continued with a choice and replayed. Legacy journeys retain their individual movement and payment events. Newly measured journeys record the method, traveller, leg, costs and duration together. The updated reader recalculates the trip. Use the updated engine for saves that include the new events or explicit support fields.

A historical journal that already spent time through an unresolved decision or booked an ineligible teacher may fail the stricter checks on replay. Keep the original journal and review the reported event with the keeper. There is no automatic rewrite of past decisions.

The comparisons cover the stated surveys, all twenty realm references and specific playable branches. Long campaigns still need observation of actual promotion rates, the concentration of scarce experts, access to fast routes and the effects of repeated Inner World harvests on local prices. No campaign was advanced for the sake of this review.
