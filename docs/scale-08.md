# Scale VIII · The night boat

Lin and An both heard the third mooring post in the fog. Dai only has room to take one of them back out tonight. The place carries night duty throughout flood season. At dawn, Lin's family will need another pair of hands.

```sh
python3 -m living_wuxia --organisations --save lin.json
python3 -m living_wuxia --resume lin.json
python3 -m living_wuxia --resume lin.json --recall boat
```

The scene stops at the offer. The register and other people's private answers stay with the keeper. Ask what Lin does. If Lin wants to barter for a different shift, play that conversation. An can change her mind and the captains can amend their terms. Use the two continuations below only if the opening circumstances hold.

## One seat, two futures

```python
from living_wuxia import Chronicle
from living_wuxia.returning_tide import returning_tide, take_watch, keep_dawn

start = returning_tide().dumps()
for decision, pupil in ((take_watch, "lin"), (keep_dawn, "an")):
    c = Chronicle.loads(start)
    before = c.organisations.report("tide")
    assert (before.direct, before.cultivators, before.conventional) == (15_000, 12_000, 3_000)
    assert c.organisations.intake("inner").occupied == 1_800
    assert c.admissions.vacancies("inner") == 1
    decision(c)
    assert c.institutions.members("tide", "inner disciple") == {pupil}
    assert c.organisations.occupied("tide", "outer disciple") == 8_999
    assert c.organisations.occupied("tide", "inner disciple") == 1_801
    assert c.organisations.report("tide") == before
    assert Chronicle.loads(c.dumps()).scenes.inspect() == c.scenes.inspect()
```

`members` returns the named members. `occupied` includes everyone holding that post. Of 15,000 people in Returning Tide, four have individual records. Dai holds two roles. The school appoints one person to the inner court and releases one outer berth. The pupil keeps the same attainment, relationships and primary affiliation. See [the opening](../living_wuxia/returning_tide.py) for the division of ranks between posts. It is one way of fitting both tables in [S8.5](../rules/scale-08.txt). A particular instructor might be much weaker or stronger.

## What the school can support

A published place needs somewhere to live or permission to commute, food and instruction. The school can cover 1,800 pupils through its ordinary teaching commitments. The captains have arranged a bunk, meals and a separate lesson for one more. The booking names a qualified worker with the authority to teach, a time and a particular skiff. A booking can support only one open intake at a time.

```python
from living_wuxia.returning_tide import returning_tide, take_watch

for already_appointed in (False, True):
    c = returning_tide()
    if already_appointed:
        take_watch(c)
    c.rosters.release("night", by="zhu", reason="A snag has split the hull.")
    status = c.organisations.intake("inner")
    assert status.unavailable == ("night",)
    assert status.supported == 1_800 and status.vacancies == 0
    assert status.shortfall == int(already_appointed)
```

Before appointment the captains have to find another boat or defer the offer. Afterwards, someone owes the pupil a lesson. A shortage never expels a member. If the school arranges different provision, record it with `c.organisations.support`. Set `teaching` to the places already covered independently of the extra `bookings`. Supply only the meals, beds and commuter places actually committed to this intake. The keeper establishes these quantities and the reach of each lesson. The engine checks the resulting limit at appointment. Release a booking if the vessel breaks, a crew withdraws or the lesson is cancelled.

## Follow an ordinary person into play

```python
from living_wuxia import Body, MemberGroup, Person
from living_wuxia.returning_tide import returning_tide

c = returning_tide()
o = c.organisations
before = o.report("tide")
c.people.add_person("qiu", Person("Qiu"), Body("Human"), place="jetty")
c.progression.establish("qiu", 0, basis="The register lists no cultivation.")
o.identify("tide", MemberGroup("support", 0, 1, "jetty"), "qiu",
           by="zhu", evidence="Qiu has repaired the sweeps for thirty years.")
o.affiliate("qiu", "tide", evidence="Qiu chooses the ferry house.")
assert o.report("tide").direct == before.direct
assert o.report("tide").ranks == before.ranks
assert o.occupied("tide", "support") == 3_000
assert o.primary("qiu") == "tide"
```

Open the [register](../living_wuxia/organisations.py) of any existing institution with `census(school, groups, source=...)`. Exclude everyone who already holds a named role. Give each unnamed person a single principal post, rank and station. Use zero for someone known to have no cultivation. A named holder without a known attainment stays in `report.unknown`. A register comparison is an estimate. Record who actually recognises the school's standing through `c.institutions.assess`.

For a departure, promotion or change of station among unnamed members, record the resolved difference with `change`. Confirm the journey first for people moving to a new place. When a branch breaks away, found its institution, open its register and use `transfer`. The engine checks both sides before changing either. The same members remain at their existing station. For named members, use their own choices, appointments and departures. Leaving the final role removes the primary tie. Respect a missing holder's existing seat until formally released.

```python
from living_wuxia import Institution, MemberGroup
from living_wuxia.returning_tide import returning_tide

c = returning_tide()
o = c.organisations
house = Institution("Three Reeds", "Guild", "jetty", "Repair boats",
                    "Workshop dues", "Rent", "A seat for every apprentice")
c.institutions.found("reeds", house, founder="dai", powers=("appoint",),
                     reason="Dai takes a second office at the boatyard.")
o.census("reeds", (), source="Dai alone signed the first charter.")
crew = MemberGroup("support", 0, 12, "jetty")
o.transfer("tide", "reeds", (crew,), evidence="The twelve join the independent workshop.")
assert o.report("tide").direct == 14_988 and o.report("reeds").direct == 13
assert o.primary("dai") == "tide"
```

Adding those two direct totals would count Dai twice. Likewise, an estate can have far more residents than members, and a school can have members all across the sea.

## Compare a district with the wider world

Use `python3 -m living_wuxia --organisations` followed by any single view below. These private comparisons leave the journal untouched.

| View | Question |
| --- | --- |
| `scale` | What membership, strongest experts, headquarters and territory are usual at each of ten standings? |
| `affiliations` | Which relationship is primary for a particular census? |
| `reed-sky`, `long-loom`, `kingdom` | How many independent headquarters and direct members might there be? |
| `willowwake` | Who might be represented among 4,200 residents? |
| `martial`, `academy`, `clan`, `merchant`, `underworld`, `beast` | What does each type count, and where do the ranges overlap? |
| `army` | How large are the standing forces, reserves and cooperative formations? |

The broad comparison assigns 10% of cultivating residents to cultivation and martial sects together. The narrower Reed Sky estimate assigns 7.8% to independent cultivation sects. A kingdom with unusually strong independent sects uses its own roll. The [regional models](../living_wuxia/organisation_scale.py) use the same people in different comparisons.

| Region | Independent sects | Direct members | Primary cultivating members |
| --- | ---: | ---: | ---: |
| Reed Sky | 73,324,127,572 | 15,450,520,000,000 | 9,360,000,000,000 |
| Long Loom | 21,997,238 | 4,634,600,000 | 2,808,000,000 |
| Estuary kingdom | 2,444 | 500,000 | 300,000 |

```python
from living_wuxia import Count, military_roll, organisation_bands, sect_estimate, sect_scale
from living_wuxia.returning_tide import returning_tide

c = returning_tide()
assert c.population.path("estuary")[:2] == ("estuary", "long-loom")
people = c.practitioners.current("estuary")
assert people.at_least(8) == Count(6)
assert sect_estimate(people, model="kingdom").sects == (2_444, 2_444)
assert sect_scale("Great Sect").members == Count(5_000, 100_000)
assert len(organisation_bands("clan", 80_000)) == 2
army = military_roll(c, "estuary", "example")
assert (army.standing, army.reserves) == (Count(150_000), Count(450_000))
```

The kingdom has 30 million residents, including three million cultivators. S8.17 supplies six thresholds. The example fills the two intermediate thresholds from S5, with 25% of cultivators at Meridian Opening or higher and 5% at Qi Gathering or higher. The kingdom and the Long Loom are nested. Neither the school nor the army adds extra residents. A projection for a small town can contain a fraction of a headquarters. Find out which officials actually live there before deciding who can act.

## Can the watch turn the flood?

The kingdom can have 150,000 standing personnel and still lack a single person who knows how to turn a spring at Willowwake. The [field check](../living_wuxia/musters.py) below uses one qualified worker and two local roll marks. It can also check several people in one working.

```python
from living_wuxia import Command, Objective, formation, invoke_formation
from living_wuxia.six_harvests import garden

c = garden()
c.forces.commission("watch", Command("Min", "Move the flood", "One turn",
                    "Ring the bell", "High water", "Willow roots"), promised=30)
c.forces.muster("watch", ("one", "two"), "willowwake", reason="First watch")
c.forces.ask("ford", Objective("willowwake", "Will the bank hold?", ("watch",), "A minute"))
c.forces.engage("xu", "turn the spring", authority="Min", until=1, willing=True)
team = {"one": "xu"}
work = dict(needed=1, function="turn the spring", until=1, costs={"qi": 1})
check = formation(c, "ford", team, **work)
assert (check.present, check.ready) == (2, ("xu",))
invoke_formation(c, "ford", team, **work, answer="Water recedes a handspan.",
                 reason="Xu turns the spring.", consequence="One cart gets through.")
assert c.reserves.get("xu", "qi").amount == 4
```

The keeper identifies who occupies each mark, judges the terrain and opposition, and rules on the result. Check `blocked` and `shortfall` before choosing the final participants. Invocation checks the entire team before it spends anyone's reserves. Use the ordinary time and endurance rules for continuing work.

## Negotiate one visit

The [Six Harvests](scale-07.md) garden already has a host, residents and its own clock. A [pact](../living_wuxia/world_pacts.py) gives the hall one agreed route. Decide who can speak for the residents and why.

```python
from living_wuxia import Gate, Institution, Passage
from living_wuxia.six_harvests import garden

c = garden()
c.institutions.found("hall", Institution("Moonwort Hall", "Guild", "willowwake",
                     "Care for travellers", "Fees", "Staff", "Tea"), founder="min",
                     powers=("passage",), reason="The first harvest")
c.link("leaf", Passage("sky", "garden"))
c.gates.open("leaf", Gate("willowwake", "beds", ("body",), 1), reason="One place")
c.social.propose("terms", "min", ("min", "lan"), "Hall visits by leaf")
for person in ("min", "lan"):
    c.social.answer("terms", person, "accept")
c.pacts.ratify("visit", "hall", "garden", "leaf", by="min", delegate="lan",
               modes=("body",), agreement="terms", basis="The growers elect Lan.")
c.pacts.cross("visit", "min", by="min", anchor="Willow", exit_plan="Wait for the ferry",
              reason="Inspection")
assert c.atlas.position("min") == "beds" and c.interiors.get("garden").host == "xu"
c.pacts.revoke("visit", by="lan", reason="The inspection has ended.")
assert c.pacts.preview("visit", "body") is None
```

The passage is directional. A return, future visit or shipment still needs its own means and permission. The gate controls timing and shared capacity. A pact confers no title to the garden, its people or their harvests.

## Send a harvest through an agreed gate

Suppose Lan elects to fill the order in Six Harvests. The growers authorise a single delivery and one of the twelve baskets spoils on the crossing. The keeper records the agreed quantity, the loss and the end of the agreement. Goods still have to be collected on the other side.

```python
from living_wuxia import Chronicle, Institution
from living_wuxia.six_harvests import six_harvests

c = six_harvests()
source = f"moonwort @ {c.reading('garden')}"
c.institutions.found("hall", Institution("Moonwort Hall", "Guild", "willowwake",
                     "Care for travellers", "Fees", "Staff", "Tea"), founder="min",
                     powers=("passage",), reason="The first harvest")
c.social.propose("order", "lan", ("min", "lan"), "Send twelve fresh baskets by bough")
for who in ("min", "lan"):
    c.social.answer("order", who, "accept")
c.pacts.ratify("sale", "hall", "garden", "bough", by="min", delegate="lan",
               agreement="order", modes=("cargo",), basis="The growers agree.")
c.pacts.ship("sale", source, "delivery", 12, by="min", recipient="min",
             loss=1, reason="Lan releases the cuttings.")
c.pacts.revoke("sale", by="lan", reason="The agreed order has been dispatched.")
assert c.harvest.available(source) == 8
assert c.harvest.receive("delivery").quantity == 11
assert len(Chronicle.loads(c.dumps()).gates.history("bough")) == 4
```

The keeper interprets the words of a proposal and confirms the release of the goods. Access to a gate alone leaves the ownership of the crop unchanged. A shipment checks the lot, its holder, available stock, shelf life, units and the live gate limit. A shipment already on the receiving shelf remains there after the agreement ends.

## Keep the record

Read the complete chapter with `python3 -m living_wuxia --rules S8`. Organisation events, formation invocations and pacts use journal format `lw-25`. A formation records the participating roll marks, function, time, costs and field ruling together. Loading a save checks the participants again before paying the costs. A journey or shipment made under a pact also rechecks the agreement. Looking up the references leaves an older journal in its original format. Use `--through 25` for a sealed handover of all 26 rule files, or `--through 24` for [Scale VII](scale-07.md). [Scale IX](scale-09.md) dates the history of an older campaign without changing the last scene.
