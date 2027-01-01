# A starting place anywhere in the Reed Sky

Ask where the opening takes place and what the character knows of it. Use `location` to fix as much of the setting as the premise requires. A birthplace elsewhere belongs in the separate `birthplace` field. A character can call a place home without being there when play begins.

## Under a mountain empire

A keeper might turn “a small household in a city cut into the foot of an isolated mountain” into this survey. The annual opening of the pass is a local observance. The keeper decides when to establish a real mountain road and which evidence could reveal its condition.

```python
from living_wuxia.universal import start_world

c = start_world(seed="waking-lamp", blueprint={
    "site": "home",
    "location": {
        "land": "Rain Mirror", "habitat": "underground", "biome": "karst",
        "polity": "Ten Gorges Empire", "district": "Vermilion Chamber",
        "settlement": "city", "population": 500000,
        "home": "Fifth Pillar", "market": "Lantern Steps", "beyond": "The Dry Well",
        "language": "Gorge speech", "walk": 6, "haul": 9,
        "history": "The northern pass fell in during the copper wars. Only a winter road remains.",
        "years_ago": 126, "custom": "One lamp burns for each traveller still beyond the pass.",
        "festival": "Opening of the Pass", "festival_day": 311,
        "lane": "Slender white fish turn in the glass trough above the lane.",
        "path": "A chalk arrow leads down a flight of wet steps."
    },
})
assert c.atlas.position("player") == "home"
assert c.regions.containing("home").tier == "lesser"
assert c.surface.point("district").layer == "underground"
assert c.population.path("district") == ("district", "region", "underground", "reed-sky")
print(c.exploration.guide())
```

For a looser request, try `{"location": {"habitat": "sky", "tier": "world-ocean"}}`. The household lives in the sky above a great ocean. The ocean consumes a single primary allocation. The residents count once in the sky population. The keeper can give an exact district position or let the survey place it.

## Keeper inputs

All fields below are optional within `location`. Use plain text for names and descriptions and whole positive numbers for counts, areas and durations. Dotted choices such as `--choose location.habitat island` pin individual fields.

| Fields | Meaning |
| --- | --- |
| `habitat` | `continental`, `island`, `aquatic`, `underground` or `sky`. The opening survey locates the district on the surface, submerged, underground or in the sky. |
| `tier`, `area_km2`, `land` | Name and size of a primary land or water allocation. Continental tiers are `primordial`, `greater`, `major` and `lesser`. Island land uses `island`. Water uses `world-ocean`, `greater-ocean`, `lesser-ocean` or `inland`. Sky and underground settlements can project over any allocation. A tier alone selects its ordinary surface residents. |
| `latitude`, `longitude` | North and east degrees, with negative values for south or west. Give an integer or exact text such as `"-1/9"` or `"12.25"`. Limits are 90 and 180 degrees either way. |
| `polity`, `district`, `home`, `market`, `beyond` | Free names for the jurisdiction, settlement and three playable places. The civic charter covers the local bench, even when the wider country is an empire. |
| `settlement`, `population` | Settlement type and the usual resident count within that boundary. Use `isolated`, `village`, `town`, `city`, `metropolis` or `capital`. The district census covers unnamed households too. |
| `biome` | `orchard`, `steppe`, `tidal`, `kiln`, `heights`, `forest`, `river` or `karst`. This guides occupations, local growth and the next stretch of road. The keeper can supply an unusual pairing such as an orchard in an air vault. |
| `language`, `history`, `years_ago`, `custom`, `festival`, `festival_day` | Local speech, a dated account, a social practice and an annual gathering on day 1–365 of the local year. The keeper decides who can testify about the past. |
| `lane`, `walk`, `path`, `haul` | Descriptions and minutes for the home–market and market–outskirts routes. Allow at least two minutes for the lane and one for the outer path. Choose lengths the intended traveller can cross with available effort. |
| `vendor`, `carrier`, `steward` | Names of the stall keeper, the worker buying repair supplies and the official of the district bench. Their stable identifiers use those same three field names. |

The top-level `site` selects `home`, `market` or `beyond`. A founder begins at `beyond`. Describe a remote setting through the actual local names and routes. Even an isolated opening has a small exchange within reach, a civic authority and access to paths beyond the district. The keeper can close a route with `c.atlas.set_route_conditions` and decide what travellers have heard of the closure.

## What the draw assumes

An unconstrained draw uses the [resident shares](../living_wuxia/demography.py) for habitat, continental tier and settlement type. For a sky or underground projection, and for a choice among water tiers, the survey uses the relative primary surface areas as a placement assumption. Named continents and oceans default to the mean area of their tier. Islands and inland waters default to a local allocation between 4,000 and 5,000,000 km². Long Loom, Rain Mirror, Ember Stair and Long Meridian keep their surveyed tiers and areas. The survey reserves room for the Long Meridian transport network.

Settlement count ranges are starting estimates. The isolated roll spans 30–199 people, villages 200–9,999, towns 10,000–149,999 and cities 150,000–19,999,999. Metropolises start at twenty million and capitals at one million. Both draws normally stop at five hundred million. Keepers can specify larger populations within the parent roll. Local terrain, names, festival timing, civic rules, political events and coordinates are scenario details. The generated coordinates locate one district. They imply no surveyed coastline or line of sight to another settlement.

`living_wuxia.universal_map.resolve(seed, location)` produces a private survey before play. The accepted campaign records that survey through the atlas, regions, population, history, calendar, institutions, courts, services and harvest books. In play consult current records such as `c.atlas.claims("district")`, `c.censuses.latest("district")`, `c.calendar.routine("festival")` and `c.harvest.available("stock")`. A journal reload replays those records. Household members, local officials and rival institutions can disagree about them.

## After the first decision

Use `--resume FILE --paths` to see known options and `--journey FILE --way market --save NEXT` for an authorised trip. The player can travel from home or the outer grounds to `market`, return to `home`, visit `grounds`, or `buy` a piece of available stock at the market. A local worker tries to buy from the same consignment at 06:32. Their money, order, delivery, inspection and repair are independent actions. Buying first can divert the order and delay recovery of the growing beds.

At any district stop, `high` or `low` opens a neighbouring settlement. The first road uses the creation seed by default. Give `--world-seed` on that first trip to choose an independent road network. Its branch follows the starting biome. The existing relay to the Long Meridian becomes available at the neighbouring settlement. Return using `local` from the provincial city and `back` from the settlement. The [travel tests](../tests/test_universal_map.py) cover the district return, competing purchases and the continental connection.
