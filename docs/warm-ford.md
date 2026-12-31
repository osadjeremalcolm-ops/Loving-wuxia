# Warm Ford · The ninth measure

Lan Zhi is thirty on the morning she takes charge of the granary. Eight members of her family have held the district measure before her. Her mother hands her two levelling sticks. Both have the notch she learned to find in the dark. One is a finger shorter.

The east boat leaves in eight minutes. Weighing the bread again will take all eight.

## Begin at the landing

```sh
python3 -m living_wuxia --centuries stores --save lan.json
python3 -m living_wuxia --resume lan.json
python3 -m living_wuxia --resume lan.json --recall tally
python3 -m living_wuxia --resume lan.json --recall lan-first-notch
```

Each opening generates a new private chronicle from 51 to 291 OF. No existing campaign advances. The last command retrieves the family account Zhi actually heard. Other sources in the journal belong to the keeper. Stop here if you want to play without knowing the history.

## The keeper's comparison

```sh
python3 -m living_wuxia --centuries compare
python3 -m living_wuxia --centuries compare --blight
python3 -m living_wuxia --centuries compare --weather 7
```

The same weather record gives every branch the same per-plot yield each year. Changing the available plots, distribution of food or safety of the river changes what the town can do with it. A comparison creates separate histories. Save a single branch to play in it. The default branch is `stores` and the default weather record is 51.

| Branch | Two wars | Bonded loft | Annual gate capacity in portions |
| --- | --- | --- | ---: |
| `peace` | No | No | 100 |
| `war` | Yes | No | 100 |
| `stores` | Yes | Yes | 100 |
| `wide` | Yes | No | 400 |
| `both` | Yes | Yes | 400 |

### What happened under weather record 51

| Over 240 years | Peace | War | Stores | Wide | Both |
| --- | ---: | ---: | ---: | ---: | ---: |
| Guards killed across two outside levies | 0 | 20 | 13 | 11 | 6 |
| Trading seasons lost | 0 | 9 | 7 | 5 | 3 |
| Millet portions sold | 368,920 | 352,120 | 346,180 | 425,850 | 420,890 |
| Gross receipts in coppers | 51,292 | 49,000 | 48,425 | 56,491 | 56,041 |
| Unspent public money at handover | 11,611 | 10,849 | 9,936 | 13,343 | 12,472 |
| Millet portions in reserve at handover | 0 | 0 | 1,350 | 0 | 1,350 |
| Pupils admitted | 1,420 | 1,358 | 1,347 | 1,381 | 1,379 |
| Pupils who finished six years | 1,384 | 1,322 | 1,311 | 1,345 | 1,343 |
| Of those, confirmed at Meridian Opening | 686 | 644 | 638 | 662 | 659 |
| Simulation year Fen formed a world | 147 | 163 | 163 | 163 | 147 |

**The wider gate moves food away from someone else.** The Burr lives through 480 years while the ford lives through 240. The gate can open only once per outer year. A 600-portion picking reserves 150 for the orchard households and 50 for planting. The narrow husk carries 100 to Warm Ford, leaving 300 for the herds. The wide husk takes the entire remaining 400. Over this experiment that transfers an additional 72,000 portions away from the herds. Establish alternative feed and the orchard council's terms before treating this as a durable gain.

**Storing grain helps survival and can delay investment.** Under record 51 the wide gate alone yields the largest public balance. Adding the loft gives up 871 coppers of that balance and two new admissions, saves five more guards and leaves three full racks. The figures describe choices in one district. A town valuing military survival, school places or the herds could reach different decisions.

### Twenty weather records and three ruined harvests

Run each branch over records 0 through 19, then repeat with `--blight`. The result covers 200 independent runs of 240 years, or 48,000 district-years. The records are paired across branches. Only the annual millet yield varies between records. The levy dates, outside forces, pupil trial rules, prices and individual biographies stay fixed.

The first four numerical columns below are means over the twenty ordinary-weather runs in each branch. The last two columns use the twenty corresponding runs with half yields in years 63, 64 and 65. The shortfall counts missing portions from the ferry kitchens' annual allotment. It does not estimate district-wide starvation or deaths.

| Branch | Guards killed | Seasons closed | Receipts in coppers | Admissions | Missing portions with blight | Blighted runs with full provision |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Peace | 0 | 0 | 50,934.75 | 1,416.85 | 929.60 | 0/20 |
| War | 17.8 | 8.45 | 48,543.40 | 1,353.20 | 1,183.05 | 0/20 |
| Stores | 11.7 | 5.65 | 48,055.75 | 1,344.60 | 129.85 | 6/20 |
| Wide | 9.0 | 4.90 | 56,049.75 | 1,380.20 | 233.20 | 4/20 |
| Both | 6.0 | 3.00 | 55,710.10 | 1,380.05 | 0 | 20/20 |

The ordinary weather range protects the kitchen even at the lowest yield. The blight exposes a more interesting difference. The gate helps every year, including long wars. The racks can concentrate earlier harvests into three bad seasons. With only one measure available, stores protect the kitchen better on average during blight, while the wider gate protects trade better during the wars.

### A shortage the council can prevent

On record 51 with the loft and the blight, the third failed harvest leaves the kitchen 49 portions short. The ceiling on annual releases is a council decision. The grain is still there. In the alternate history the council hears a petition and releases exactly 49 more portions from a younger rack. This option uses the same harvest lots and records the exception as a dated event.

```python
from living_wuxia.warm_ford import simulate

strict = simulate("stores", years=65, blight=True)
relief = simulate("stores", years=65, blight=True, emergency=True)
assert strict.rows[:-1] == relief.rows[:-1]
assert strict.rows[-1].shortfall == 49
assert relief.rows[-1].shortfall == 0
assert strict.rows[-1].reserve - relief.rows[-1].reserve == 49
assert relief.session.history.years_since("extra-ration-65") == 0
```

## What persists in the engine

### Nine generations under one roof

The [Lan household](../living_wuxia/ford_house.py) keeps the seal. The district appoints the public steward. In these lives each new keeper starts assisting at sixteen, earns the post at thirty and retires at sixty. Seven recorded deaths occur between ages 71 and 87. The physician's estimate of eighty is allowed to be wrong in either direction.

The first keeper, Lan Shu, cut a notch so a boy in a dark hold could feel the mark. The story changes during eight handovers. By Zhi's time the boy has acquired a disability in some versions, and in others he has caught a thief. A source, a witnessed event and a rumour remain separate even after the source dies. Neither kinship nor a household seal gives Zhi Shu's first-hand memory.

### Potter Fen and the Reed Pole school

[Fen](../living_wuxia/ford_cultivation.py) begins at age 35 with a gathered current. A first attempt can leave a useful discovery while falling short of a durable change. The engine records practice, an agreed attempt, demonstrated retention, a charge against qi and a revised lifespan after success. The main trials for Inner Seed and Inner World Formation require sounding jars carried by the grain boats. A closure can delay the next attempt.

In the ordinary baseline war, Fen reaches Inner World Formation in year 163 at age 198. With both forms of support, Fen does so in year 147 at age 182. At the opening of play both versions of Fen are 275. One shore has existed for 77 years and the other for 93. This is a specific life with authored opportunities and evidence. It creates no waiting period for another cultivator.

At [Reed Pole](../living_wuxia/ford_school.py), a formal intake needs an available teacher. Du Jian can take six beginners. Su Yin can take two while Du serves the levy. The exercise tests one unaided return per complete pair under Du or per trio under Su Yin in the final term. These are fixed observations for the comparison, separate from any rule for a named player's breakthrough. A pupil can finish without advancing. The 36 pupils still enrolled at the end of each default run explain the difference between admissions and graduates.

### Food, money and the two levies

The [trading accounts](../living_wuxia/ford_trade.py) model the assessed share of twenty millet plots. Each yields 148 to 198 portions in ordinary years. Four plots are inaccessible during war. Ferry dues pay for three possible cuts at 1,800 coppers each. A funded cut adds one working plot from the next season. No household is credited with all the land or population of the Middle Reach.

The ferry kitchens receive first claim on 2,300 portions a year. At handover this includes 80 still on the landing. The loft can store 1,350 portions. Up to 450 enter in a peaceful season. The oldest grain rotates after three years, before its four-year expiry. War or a kitchen shortage permits an earlier draw. The ordinary annual release limit is 450. Three coppers pay for annual loft care when available.

The [Salt Steps and Nine Weirs levies](../living_wuxia/ford_war.py) each bring forty outside guards. The first serves in years 53–57, the second in years 145–150. A season needs 28–36 days of actual rations for the surviving force. Each uncovered week or part of a week costs one relief guard under these orders. Cutting the boom costs one guard in each longest siege even with full supplies. Full rations and two watches of sixteen survivors keep the trade route open. The court can use different tactics and casualty rulings elsewhere.

For a new school place the compact asks to see 180 free portions and charges twenty for the feast. A full sack of ten remaining portions sells for one copper, with a second copper for each of the first sixty sacks. The council collects one third of gross receipts rounded down. Buyers start with 120,000 coppers. Every payment has a counterparty, including loft keepers and diggers. Remaining unsold millet goes to relief. The experiment values neither civilian labour nor foregone herd production in money. Prices and the initial gate architecture are assumptions, so gross sales alone cannot establish which policy makes the entire region wealthiest.

## Continue from a decision

The two examples below branch the same save. Choose only the action the player takes in a live session. The underlying scene, testimony, harvest and time systems also support a different proposal.

```python
from living_wuxia import Chronicle
from living_wuxia.warm_ford import BELL, respond, simulate

opening = simulate("both").session.dumps()
weigh = Chronicle.loads(opening)
send = Chronicle.loads(opening)
respond(weigh, "weigh")
respond(send, "send")
assert weigh.harvest.available("last-load") == 80
assert send.harvest.available("last-load") == 0
assert weigh.intervals.due() == send.intervals.due() == (BELL,)
assert Chronicle.loads(weigh.dumps()).scenes.inspect() == weigh.scenes.inspect()
```

A weighing can uncover a mark under the grip. Sending the bread leaves that evidence unexamined. Both paths stop when the bell rings. The keeper still decides what the boatman does in response to Zhi's next action. A dispatch is evidence of departure from the granary, and confirmation from the receiving kitchen must travel back separately.

## Reproduce the checks

The [integration tests](../tests/test_warm_ford.py) reconcile food, money, admissions, deaths, records of time and the player's two choices. They also check that changing the policy leaves weather unchanged.

```sh
python3 -m unittest tests.test_warm_ford tests.test_ford_house tests.test_ford_war tests.test_ford_school
```

Use the following optional batch from the repository root to reproduce the twenty paired weather comparisons. It constructs 200 separate histories. Each annual record covers the season's resolved activity at the annual accounting date. Individual days of campaigning and individual students in the aggregate classes are outside the resolution of this exercise.

```python
from statistics import mean
from living_wuxia.warm_ford import PATHS, simulate

for path in PATHS:
    ordinary = [simulate(path, seed=s).totals() for s in range(20)]
    failed = [simulate(path, seed=s, blight=True).totals() for s in range(20)]
    stats = [mean(r[k] for r in ordinary) for k in
             ("guards lost", "closed seasons", "receipts", "pupils admitted")]
    gaps = [r["kitchen shortfall"] for r in failed]
    print(path, *stats, mean(gaps), gaps.count(0))
```
