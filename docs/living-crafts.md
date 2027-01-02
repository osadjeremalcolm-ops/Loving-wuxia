# Workshops, dispensaries and teaching

All sites use the same service, from a roadside forge to an imperial compound.
The keeper determines what the design could do, who consented to the work,
whether the named inputs suffice, who may use the premises and what the
craftsperson has demonstrated. The engine enforces custody, attendance,
availability, elapsed local minutes, payment, output and use. A successful
finish establishes the object's existence. A field test of its claims is a
separate `c.creation.test` with observed evidence.

## A firing at the Reed Circle

Suppose the keeper sees three clean stems of spirit reed in the healer's hands,
a sound furnace, and stable coals. With an existing estate and a real harvest lot
at the same place, the keeper can call the following.

```python
from living_wuxia.fabrication import Recipe

f = c.fabrication
recipe = Recipe("pill", "Still Rain", "Steady a wavering breath",
                minutes=60, potency=3, duration=90, action="practise",
                limitation="Requires an uninjured lower field.")
work = f.begin("rain/1", "circle", "healer", recipe, inputs={"stems": 3},
               skill=3, material=3, evidence="Three intact stems. Fine, even coals.")
# Advance the scene through work.duration on the local clock.
# At ordinary time, if nothing interrupts, c.advance(work.duration) suffices.
batch = f.finish("rain/1")
if batch.state == "finished":
    serving = f.dose("rain/1", "patient")
    term = f.factor("rain/1", "patient", "practise")
```

Ask permission before risking a harmful dose. A same-site holder can administer
one portion. A sound batch in this example yields three doses that each restore
up to three qi. Recovery is capped at the patient's existing pool capacity.
Innate essence is excluded. Overlapping preparations, missing required traits,
forbidden traits or rough purity require `risked=True`. Taking that risk consumes
a portion, grants no reserve recovery and incurs a channel injury that blocks
`refine` until a documented reassessment. The temporary practice penalty ends
with the active serving. The injury can persist. The keeper still assesses
descriptive limitations and calls the appropriate rule for the attempted action.

## What changes the outcome

* One attempt reserves one station until resolved. It consumes all lots up front.
  The first lot limits pill output. Put the limiting ingredient first. Every five
  units or fraction thereof require another firing. Wages in copper are optional,
  paid at the start from the estate account under `by` authority. Neither an
  abandoned job nor a spoiled firing refunds supplies or wages.
* Skill, material and effective station quality each run from one to five. Known
  estate harvests cap the material rating, including split lots. A named
  `Recipe.skill` also requires that qualification. Grade gates the station.
  `rank` gates the maker and pupil. `fuel` requires actual branch delivery since
  the firing began. The furnace and forge accept a heat assessment from −2 to
  +2. All stations accept a control assessment in the same range.
* Sum skill, material, station, control, applicable heat and tool adjustment.
  Subtract twice the difference between difficulty and two. Divide by three,
  round down and clamp to zero through five. Zero spoils the work. Three gives
  the stated potency and full yield. Five improves potency to five thirds,
  rounded down. Every resolved attempt wears the station. Restore a damaged
  station if it dropped below its opening quality, or use `f.abandon`.
* `factor` previews a relevant Section 39 term. Give that term to the ruling
  once. For a weapon or tool, call `f.use(key, body, action, target=..., result=...)`
  to record the outcome and spend a charge plus any `release` cost. A tool
  designed for the station's action, such as `action="furnace"`, can instead
  be supplied as `tool=...` on a new job. That automatically applies its modifier
  and spends one use. A durable starts with three uses per quality per grade.

## Circulation and teaching

`f.sell(key, buyer, market, reason=...)` uses a local quote or a negotiated
`price` per unit, transfers the whole remaining batch or one durable and records
the payment. The maker starts with custody. Manual and technique buyers gain
reading access. The keeper can admit other readers through `c.legacies.access`
for the part called `working instructions`.

A manual or researched technique consumes materials and library time. A
`parent` requires prior mastery. Use `f.study(lesson, source, pupil,
observation=..., meaning=..., fee=...)` to reserve time and optionally pay
the author. After the interval call `f.demonstrate(lesson, evidence=...,
succeeded=True, correction=...)`. Poor accuracy or execution demands an
explicit correction. Failure leaves evidence. A successful first demonstration
grants novice mastery and an invokable art. `c.arts.invoke` checks its cost
and conditions when used. The keeper resolves the target's response.

A steward on the dispensary rota can process one fresh spirit reed daily
under NPC spending authority. The worker receives a skilled hour's wage and
holds the finished tonic. A paid batch made with `commission=True` remits its first sale to the estate. A later resale pays the buyer who now holds it. The next visit checks elapsed time before unloading.
Missed visits never multiply the yield. No automatic player expense or sale
is implied.
