# A working estate through the seasons

A private kitchen garden, a leased city field and a sect mountain all use
`c.husbandry`. A local steward needs to be present at the produce. The owner
has the claim recorded on the original crop. Physical custody, seasonal
shortfalls, locked storage, spoilage and sales can all change what is actually
available to the next worker.

## A divided spring

An old mill has ten sound beds of quality 3. Its brewer needs fire at the
same time the garden needs water. The steward holds ten measures of viable
seed in `seed` on the premises. This example uses an accelerated ten-minute
growing interval to make the arithmetic easy to check.

```python
from living_wuxia.husbandry import Cultivar

h = c.husbandry
spring = h.link("mill", grade=2, affinity="Wood", reason="Survey of the old channel")
h.allocate("mill", {"garden": 2, "furnace": 2}, reason="Split the morning flow")
grain = Cultivar("Spire grain", "stem", 10, 1, qi=2, affinity="Wood")
h.plant("bed", "mill", "keeper", grain, seed="seed", plots=10, reason="Sow")
c.advance(10)
result = h.pick("bed", "stems")
assert result.quantity == 5
assert h.available("mill", "furnace") == 10
```

A new grade-2 spring starts empty, renews two units each local minute,
stores up to 120 and can discharge four per minute. Both branches received
ten units. The five stems each used two. Closing the furnace *before*
planting would have given the garden twenty units, enough for ten stems.
A conflicting affinity doubles the cost. A neutral affinity is compatible
with any crop. Another tenant uses `link(..., vein=spring.vein)` with the
same physical properties at that place. Each tenant can set their own
demands. Atlas apportions shortages across all users.

Use `revise` with a reason for a documented change to the spring. Condition
scales renewal and outlet. Grade also scales storage. Raising limits adds no
stored qi. A collapse affects every linked estate. The GM establishes the
physical cause through play, including any work or expense needed for repair.
A workshop consumes real deliveries via `spend`. Gardens, practising bodies
and wild blooms share the existing delivery ledger. A rerouting cannot
create past deliveries or make spent qi available again.

For a completed session use `h.chamber("mill", "keeper", reason="River breath")`.
Route qi to `chamber` first. The practitioner must have been on site for the
session, have free time, have reached Qi Gathering and have room in a
non-innate qi reserve. A 45-minute sitting can restore at most quality + 2.
Each unit costs two delivered qi, reduced to one for matching roots or a
quality 4–5 room. The calendar records attendance. Other users compete for
the remaining rooms. The reserve changes without advancing a realm.

## Cultivation and inventory

A cultivar states the local minutes to maturity, baseline units per plot,
optional qi per unit, shelf life and acceptable harvest quarters 1–4 in
the local 365-day year. The GM chooses a suitable crop, propagation lot
and calendar for the region. Each plot actually consumes one unit of seed.
Harvest uses the lower quality at planting and picking. Quality 1–5 gives
80–120% of baseline, rounded to whole units. Older beds have priority if
usable space shrinks. A wrong season, ruined garden, failed supply or
waiting a shelf life past ripeness can leave an empty field.

`h.seed` opens an established garden with three plantings of propagation
stock, including the first planting. It is an opening inventory ruling.
Founders receive no free crop. A linked sect or clan grows seven-day spirit
reed with a fourteen-day shelf life. Other openings grow twenty-one-day
mustard greens with a three-day shelf life. `h.work(estate, steward)` picks
due crops and replants only the beds still usable with the remaining seed.
If a storm destroys half of ten quality-3 beds before a spirit reed harvest,
the five surviving beds now work at quality 2. The steward cuts fourteen
stems instead of thirty and uses only five cuttings to replant. A completely
ruined garden produces nothing and leaves reserved seed untouched.

The steward processes a single
cycle without extrapolating missed harvests into profit. Check `plots`,
`yields` and `stock` for standing crops, historical output and accessible
original lots. A split or shipment can be traced through `c.harvest.balance`.
The GM can plant a new crop with another suitable stock lot.

## Raising wind mink

Record the species and two adult animals in `c.beasts`. Give the keeper
physical grain, record how the mink express assent, and obtain their
answers to the specific proposal `pair` through `c.social`.

```python
from living_wuxia.era_scale import DAY

h.house("family", "mill", "keeper", ("dawn", "dew"), feed="grain",
        product="Wind fur", unit="lock", reason="Loose fur combed at feeding",
        gestation=30 * DAY, maturity=90 * DAY)
h.breed("family", ("dawn", "dew"), "kit", name="Sleet", inherited_from="dew",
        evidence="The breeder traces the silver tips through Dew.", agreement="pair")
```

The pregnancy reserves a third pasture slot. Call `h.tend("family", lot)`
once per feeding cycle with a fresh lot key, or let the steward's daily
`work` do it. Default rations are one unit per individual each day. The GM
determines which food and product suit the species. `resupply` switches to
a physically available lot. Missing feed, absent animals and overcrowding
interrupt output. Missed cycles reduce the following yield. Only adults
contribute, and pasture quality scales their yield.

At a successful feeding after gestation, the kit enters the world as its
own person with a body, location, age clock, two recorded parents and the
chosen parent's beast bloodline. Lessons, wounds and cultivation are
individual. Only fed cycles advance the young animal towards adulthood.
If the birth identity has been taken, the steward reports a review and
keeps the pregnancy pending without spending feed. If a protected character
is among the animals, the steward waits for a personal decision.
Use `resolve_brood` if a birth will be resolved elsewhere, and `release` to
record departure or death on the pasture roster. Handle actual travel or
death through its own system. Never disclose the roster or the nature of
a hidden spring to a player without an in-world source.
