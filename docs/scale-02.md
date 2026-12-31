# Scale II · The light across the bay

The Reed Sky has a million Earth surface areas. Lan wants to know whether to keep the drummers another hour. Let the player hear her question before showing any figures.

```sh
python3 -m living_wuxia --surface
python3 -m living_wuxia --surface scale
python3 -m living_wuxia --rules S2.7 S2.12
```

The first command opens the scene and accepts `--save` with a new file path. The other two are private references. The [full chapter](../rules/scale-02.txt) covers weight, air, time, the circulation of qi, overlapping territories, journeys and the cause of the flashes.

## At the salt steps

Use a separate copy of the opening for each alternative.

```python
from living_wuxia import Chronicle
from living_wuxia.salt_light import salt_light, stay, climb

opening = salt_light().dumps()
below = Chronicle.loads(opening)
above = Chronicle.loads(opening)
mist = Chronicle.loads(opening)
print(stay(below).render())
print(climb(above).render())
print(climb(mist, clarity_km=180).render())
assert above.reading("sky") == below.reading("sky") == 18 * 60 + 57
assert not above.known("lan", "bay")
```

The same two minutes pass at either height. The stair uses an actual atlas route. A closure or an intervening event can change the decision. A watcher with eyes at two metres has a horizon of 159.637 km. The eight-metre climb extends that to 356.959 km. Both heights share the same horizontal position. Clear air is helpful only where the curvature allows a view. Use `noticed=False` if the watcher missed the flash.

For a different action, inspect a line between surveyed places with `c.surface.sight(origin, destination, eye_m=2, target_m=0, clarity_km=300, blocked=False)`. The result includes the distance, combined horizon and whether the line is possible. Heights above sites are in metres. Supply both site elevations relative to the same reference level. A ridge or opaque screen can block the line. The helper assumes a smooth sphere and no refraction. It cannot decide whether someone recognises a face, perceives the signal or believes its meaning. Record actual testimony separately. The example leaves speaking to Lan to the player.

## A pilot returns with a correction

The optional map uses the Willowwake ferry pole for latitude and longitude zero. This is a convenient example survey. Keep the campaign's meridian if one exists. At this scale the angular span of twenty kilometres is less than one second of arc. Bearings use integers or fractions of degrees, with north and east positive. Use a minus sign for south and west.

```python
from living_wuxia import Bearing, REED_GLOBE
from living_wuxia.examples import reed_sky

c = reed_sky(cosmology=True)
a = c.atlas
a.report("pilot", "flight", "The near beacon")
opts = dict(modes=("flight",), speeds={"flight": 40})
before = a.plan("willowwake", "quay", **opts)
c.surface.resurvey("quay", Bearing(0, REED_GLOBE.longitude_span(22)),
                   reason="The landing is beyond the beacon.")
after = a.plan("willowwake", "quay", **opts)
heard = a.plan("willowwake", "quay", observer="pilot", **opts)
assert (before.arrival, after.arrival, heard.arrival) == (30, 33, 30)
assert a.plan("willowwake", "quay", limits={"flight": 30}, **opts) is None
assert (a.route("south-road").distance, a.route("boat").distance) == (26, 30)
assert c.now == 0
```

The correction affects both flights because each was explicitly tied to the survey. The earlier report survives. A stale flight plan will fail the ordinary live travel check. A subsequent `a.revise_route` gives the route an independently authored length or duration. Use that for a detour. The survey never changes an unrelated road. If a river actually moves, check the bridge, toll rights, local environment and any occupied ground as well.

## Opening a route

A position alone grants no journey. Here a keeper has established a clear one-way run and a pilot's licence requirement. Carrying a second passenger exceeds the declared capacity.

```python
from living_wuxia import Bearing, REED_GLOBE
from living_wuxia.examples import reed_sky
from living_wuxia.geography import Place

c = reed_sky(cosmology=True)
a = c.atlas
a.add_place("reed-bank", Place("sky", "Reed Bank"))
c.surface.pin("reed-bank", Bearing(0, REED_GLOBE.longitude_span(960)),
              reason="The beacon survey")
a.add_course("east", "willowwake", "reed-bank", mode="flight", capacity=2,
             requires=("pilot",), reason="The sail trials are complete.")
options = dict(modes=("flight",), tags=("pilot",), speeds={"flight": 120})
assert a.plan("willowwake", "reed-bank", load=3, **options) is None
trip = a.plan("willowwake", "reed-bank", load=2, **options)
assert trip.arrival - trip.start == 480
assert a.plan("reed-bank", "willowwake", **options) is None
```

Use `c.surface.follow(key, reason=...)` to bind an existing distance-based route that already matches the direct arc. Distances round to the nearest metre. The atlas retains exact fractional times, schedules, closures, loads, travel permissions and budgets. An uninterrupted leg needs a means of sustaining the speed. Divide a long voyage at real stops and resolve events along the way.

`surface`, `sky`, `submerged`, `underground` and `fold` identify a site's physical layer. A measured course connects primary surface positions. A projection over another layer gives horizontal separation only. Use the actual climb, descent or internal journey for those layers. Use a passage across world boundaries. A charted neighbour needs its own measurements.

## Clocks, air and cultivation

`c.surface.solar(place)` projects the local world clock onto the surveyed meridian. Elapsed years start at zero and days start at one. West of the origin the earliest reading can belong to the previous year. The two edges of the date seam share a physical position and can differ by a calendar day. The salt steps at 60 degrees east have a mean solar reading four hours ahead of the harbour clock used by Lan and the drummers. The projection never reschedules a departure or changes elapsed time.

The Reed Sky's ordinary open sites in these examples supply breathable air and 1 g through the existing habitat records. Check them with `c.interiors.assess(place, needs=("breathable air", "1 g"), laws=("Return of a Pulse",))`. Change the particular habitat when smoke or a local working affects it. Keep renewal, outlet and demand on the local vein. All share the existing world clock.

## Continuing an older game

Reading a journal leaves its edition intact. To adopt the globe for an existing Reed Sky, use `c.cosmos.reed_sky("sky")` only if that clock has no chart, then `c.surface.measure("sky")` once. Use the campaign's own clock key. Pin known sites with a reason. The keeper decides which routes follow the survey. For another spherical world give `measure` an explicit `Globe`. Existing habitats and reports survive adoption.

A measured globe introduces journal edition `lw-19`. Keep earlier sealed handovers with their matching texts. Select `--through 17` for an edition ending with the seventeen phases and `--through 18` for one ending with Scale I. The complete current handover includes both scales. Use `--rules all` to reproduce the unabridged book, or `--rules S2` for this chapter alone.
