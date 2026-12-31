# Scale V · Who can keep the seventh lamp alight?

Lin has twenty minutes before the boat crews arrive. Aunt Yan teaches a free circle for eighteen minutes. Jin of Shell Bell has a different method, six minutes to spare and a fee of three coppers.

```sh
python3 -m living_wuxia --cultivators
python3 -m living_wuxia --cultivators --save lamp-yard.json
python3 -m living_wuxia --resume lamp-yard.json
python3 -m living_wuxia --resume lamp-yard.json --purse
python3 -m living_wuxia --rules S5.5 S5.11 S5.12
```

Use a fresh filename. The command line opens or inspects the scene. The keeper can play either offer in Python or adjudicate another approach. Only the selected branch affects that copy.

```python
from living_wuxia import Chronicle, Count
from living_wuxia.wickfire import hire_guest, join_circle, teachers, wickfire

opening = wickfire().dumps()
public = Chronicle.loads(opening)
private = Chronicle.loads(opening)
contacts = teachers(public)
assert (contacts.at, contacts.qualified_population) == (Count(7), Count(8))
assert contacts.away == {"rong"}
assert contacts.visitors == {"jin"}
assert contacts.present == {"yan", "jin"}
assert join_circle(public).local == 17 * 60 + 58
assert hire_guest(private).local == 17 * 60 + 46
assert public.markets.balance("lin") == 5
assert private.markets.balance("lin") == 2
print(private.scenes.inspect(topic="threading wickfire"))
```

The keeper supplies the guild's contacts. The [search](../living_wuxia/practitioners.py) checks independent people, their enduring realm, a qualified available practice, teaching status and, when requested, access to a particular function. The two aggregate counts describe the realm alone. The contact sets describe only the supplied names. A guild recommendation gives no permission to spend money or speak for a student. The [scene](../living_wuxia/wickfire.py) checks the offer, ability, body, senses, time, price and funds again before committing. A moth can watch on Jin’s behalf. The offer requires Jin at the yard.

## Inspect the opening estimates

```sh
python3 -m living_wuxia --cultivators scale
python3 -m living_wuxia --cultivators long-loom
python3 -m living_wuxia --cultivators middle-reach
python3 -m living_wuxia --cultivators willowwake
python3 -m living_wuxia --cultivators regions
python3 -m living_wuxia --cultivators roots
python3 -m living_wuxia --cultivators talent
python3 -m living_wuxia --cultivators constitutions
python3 -m living_wuxia --cultivators bloodline
```

These read-only views use the [opening estimates](../living_wuxia/realm_map.py) and [cohort tables](../living_wuxia/cohorts.py). For a campaign use the live chronicle. Its world, continent, Middle Reach and town surveys belong to the same [population](../living_wuxia/population.py). The basin still has an uncertain population and no invented realm distribution.

```python
from fractions import Fraction
from living_wuxia import Count, cultivation_estimate, rarity
from living_wuxia.examples import reed_sky

c = reed_sky(cosmology=True)
world = c.practitioners.current("reed-sky")
assert world is c.standards.current("reed-sky")
assert world.at_least(1) == Count(120_000_000_000_000)
assert world.at("Dao Lord") == Count(1)
assert world.at_least("Dao Lord") == Count(2)
assert rarity(world, 10, or_higher=True) == (Fraction(1, 10**9),) * 2
assert cultivation_estimate("spiritually depleted", 4200) == Count(0, 5)
groups = dict(c.population.current("reed-sky", "practice").groups)
assert groups["martial only"] + groups["both"] == 144_000_000_000_000
assert groups["cultivation only"] + groups["both"] == world.at_least(1).low
```

## Follow someone already counted

A crossing requires the keeper's decision about the evidence. In this separate example an existing resident at Meridian Opening sustains a reserve for the first time. All four measured rolls update in the same event.

```python
from living_wuxia import Body, Chronicle, Count, Demonstration, Person
from living_wuxia.examples import reed_sky

c = reed_sky(cosmology=True)
c.people.add_person("pei", Person("Pei", homes=("willowwake",)), Body("Human"), place="quay")
c.progression.establish("pei", 2, basis="Returns a current through both hands")
c.practitioners.track("willowwake", "pei", martial=True, source="Pei's garden household")
c.progression.offer("watch", "pei", "A reserve forms on the night watch", kind="natural")
proof = Demonstration("Lit a new lamp after leaving the workshop", "Pei's own current",
                      "independent", retained="A stable reserve through the next watch")
c.progression.resolve("watch", "success", proof, changes="Pei can retain gathered qi")
saved = Chronicle.loads(c.dumps())
assert saved.practitioners.current("willowwake").at(2) == Count(51)
assert saved.practitioners.current("willowwake").at(3) == Count(8)
assert saved.practitioners.current("middle-reach").at(3) == Count(1081)
assert saved.practitioners.current("reed-sky").at_least(3) == Count(6_000_000_000_001)
assert saved.population.report("willowwake").residents == Count(4200)
```

Track each recurring person once at their most specific surveyed primary home. Use zero in progression for someone without a lasting realm. The martial flag tells the engine which group to adjust on entering or leaving cultivation. The original surveys and decisions remain in the journal. Temporary aid, seals and failed attempts leave resident ranks unchanged.

For a permanent move, release the old association with `c.practitioners.release("pei", source="New household at the quay")`. Resolve travel, change the person's home, use the actual population transfer and survey the affected rolls before tracking again. Revisit associations when a finer local survey becomes available. Unchanged enclosing rolls retain their total. A census revision retires the previous classification. After attendance changes alone, `carry` can confirm the unchanged resident bands and any matching practice split. If a tracked person crossed during a gap, supply fresh counts. Read history through `c.standards.distributions(series)`.

## Use a chosen pool at character creation

```python
from living_wuxia import ROOTS, TALENT
from living_wuxia.examples import reed_sky

c = reed_sky(cosmology=True)
c.lives.begin("min", "Willowwake cultivators", concept="Apprentice ferry pilot")
t = c.practitioners.weigh("min", "willowwake", cultivators_only=True)
assert t.total == 360
assert c.lives.draw("min", "attainment", ticket=353).value == "Qi Gathering"
assert ROOTS.project(120_000_000_000_000)["Primordial"] == 6
t = TALENT.weigh(c.lives, "min", field="current reading",
                 pool="Young pilots with one flood season on this reach",
                 generation="golden", threshold="Genius", factor=5,
                 depends=("attainment",))
roll = c.lives.draw("min", "current reading", ticket=t.total - t.total // 2000 + 1)
assert roll.value == "Genius"
assert not c.known("min")
```

Omit the ticket for an ordinary draw. Replace the cultivator-only choice with the default to include the other 3,840 residents. Each table is a dated comparison. Check the existing cast before establishing a new life. Draws grant no ability, appointment or public reputation. Use `ROOTS`, `CONSTITUTIONS`, `BLOODLINE` and `TALENT` separately where the group is appropriate. The bloodline illustration assumes one specific family. The final individual exceptions in [S5.8–10](../rules/scale-05.txt) need their own evidence. The era factor adjusts the named threshold and its rarer grades together, taking the difference from the adjoining grade. An impossible overlap is rejected before saving a table.

## Continue an earlier campaign

The unqualified `reed_sky()` remains the small geography example. Opening a previous journal leaves the existing world intact. A private classification or tracking change by itself preserves a paused choice. Real actions such as a breakthrough or the passage of time require a fresh pause. A sealed Scale IV handover opens with `--through 21`. Use `--through 22` for a sealed Scale V handover. The current edition includes [Scale VI](scale-06.md). A practitioner event requires `lw-22`. For an existing linked census, use verified local counts. This example shows how to bring an old, still-current Willowwake survey into the new service.

```python
from living_wuxia import Census, Chronicle, Count, Place, REALMS

c = Chronicle()
c.add_world("sky")
c.atlas.add_place("town", Place("sky", "Willowwake"))
c.censuses.record("town", "town", Census(4200), boundary="Town and gardens",
                  meaning="Usual residents", source="Household slips")
c.population.link("town", source="Only territory in this small example")
c.standards.count("town", (360, 60, 8, 1), source="Earlier school count")
c = Chronicle.loads(c.dumps())
prior = c.standards.current("town")
counts = [prior.at(r.rank) for r in REALMS]
assert all(n.low == n.high for n in counts)
row = c.practitioners.classify("town", [n.low for n in counts], source="Verified local count")
assert row.at(3) == Count(7)
```

The original `standards.count` takes cumulative thresholds and accepts ranges. The new `classify` takes distinct whole counts in realm order. Omitted upper ranks are zeros. Keep uncertain distributions in Standards until a precise survey is justified. A new direct Standards entry supersedes the linked observation. Supply `practice` with all four groups to revise classification and martial overlap together. Existing campaigns can use their own world and region names throughout.
