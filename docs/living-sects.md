# Package XXI · The schools at the sluice

Jade Sluice teaches disciples to turn the pull of a rising current. Its gate elder wants the first exercise taught to anyone who works the locks. The archive elder fears the school will lose the subscriptions that keep its roof dry. Across the courtyard, Ember Stair needs the same water to make medicine vessels. A pupil you turn away today can be standing watch at the other gate tomorrow.

## Reach the compound

Take the road below from a fresh start, or walk from a city quay through the bazaar and up the teaching terrace. `convene` opens that ward's two charters and starts their schedules once. You can still visit the compound and observe a lesson without committing the city to this story. The [letter round](living-people.md) can run alongside it.

```sh
python3 -m living_wuxia --new --origin crown --form eel --standing merchant --choose training adept --choose coins 100 --seed 4 --save home.json
python3 -m living_wuxia --journey home.json --way low --world-seed kelp --save crofts.json
python3 -m living_wuxia --journey crofts.json --way city --save landing.json
python3 -m living_wuxia --journey landing.json --way streets --save quay.json
python3 -m living_wuxia --journey quay.json --way bazaar --save bazaar1.json
python3 -m living_wuxia --journey bazaar1.json --way terrace --save terrace2.json
python3 -m living_wuxia --journey terrace2.json --way compound --save compound3.json
python3 -m living_wuxia --journey compound3.json --way rest --save rest4.json
python3 -m living_wuxia --journey rest4.json --way convene --save convene5.json
python3 -m living_wuxia --resume convene5.json --paths
```

Keep `convene5.json`. The following branches return to that same evening. Each journey runs a normal turn. Check `--paths` after a change of office, an injury or an absence. An engagement with a pupil needs their time, shared speech and a usable body. If a dawn review would interrupt a lesson or spend money already promised for rent, wait until it finishes.

## A place at Ember Stair

The wandering defender offers a demonstration and a return bout. Two exchanges teach the player Passing Cloud at Novice and provide evidence for the road test. Each established school has two supported places. Take one, stay for the next round of applications and try Coal Beneath Snow.

```sh
python3 -m living_wuxia --journey convene5.json --way exchange --option cloud --save lesson.json
python3 -m living_wuxia --journey lesson.json --way exchange --option cloud --save road.json
python3 -m living_wuxia --journey road.json --way enlist --option ember --save sash.json
python3 -m living_wuxia --journey sash.json --way wait --option 1440 --save first.json
python3 -m living_wuxia --journey first.json --way wait --option 1440 --save applicants.json
python3 -m living_wuxia --journey applicants.json --way rehearse --option ember --save coal.json
python3 -m living_wuxia --journey coal.json --way resign --option ember --save free.json
```

In this branch the archive guard takes the other Ember place. The rooftop runner looks to Jade Sluice instead. Try the same two days without enlisting and compare the rolls. Resigning returns the place and the licence. You remember the movements you already demonstrated. You must leave a rival school before founding a house in this ward.

## Whose hands may touch the rubbing?

Take the case to the chair in person with `advocate --option gate` or `advocate --option archive`. At the next 17:00 the elders start voting. The chair considers a witnessed appeal before casting the third vote at 17:16. A rumour about your position carries no vote. The count at 17:24 requires all three ballots and a majority of two.

The council records its decision before attempting to install the winner three days later at 17:50. A missing officer or a candidate who has withdrawn can prevent the transfer. Only a successful installation of the gate elder opens Jade Lock to the public. Compare `council` on the first and fourth evenings.

```python
from pathlib import Path
from living_wuxia import Chronicle

city = Chronicle.loads(Path("convene5.json").read_text())
city.exploration.go("advocate", option="gate")
city.exploration.go("terrace")
for evening in range(4):
    city.exploration.go("wait", option="1440")
city.exploration.go("compound")
print(city.exploration.go("council").moment)
print(city.exploration.go("rehearse", option="jade").moment)
assert not city.turns.current()
```

## Found Cloud Ladder

`found` deposits 20 personal copper into a separate treasury. Choose `sect` or `clan`, optionally followed by `=` and a name of up to 60 characters. Each ward supports one player charter over its history. A clan opens a household register for the ancestral seal and custody of the manual. Both kinds have a master, a bursar and the school form Threading the Mooring Ring.

```sh
python3 -m living_wuxia --journey convene5.json --way found --option 'clan=Cloud Ladder' --save found1.json
python3 -m living_wuxia --journey found1.json --way scout --option swift --save scout2.json
python3 -m living_wuxia --journey scout2.json --way recruit --option swift --save recruit3.json
python3 -m living_wuxia --journey recruit3.json --way raise --option yard --save raise4.json
python3 -m living_wuxia --journey raise4.json --way retain --save retain5.json
python3 -m living_wuxia --journey retain5.json --way roll --save roll6.json
```

The five copper yard and the eight copper intake leave seven before rent. The intake adds four novices and four watch hands once. Count the named pupil, founder and bursar and the roll has eleven members. The founder occupies two roles and counts once. This school can now earn **Mortal Sect** in a ward assessment. `roll --option jade` and `roll --option ember` give public assessments. Only authorised officers see the treasury balance.

### Recruit and teach

Meet a candidate with `scout`, then make the offer with `recruit` using the same option. A scout's demonstration proves a qualification. The candidate still weighs the terms. Free applicants approach the two schools a day after the next 11:07, at eleven-minute intervals.

| Option | Background | What matters to them |
| --- | --- | --- |
| `swift` | Ferry escort | Wants a watch that serves people. Will consider succeeding a teacher. |
| `reed` | Archive guard | Requires a living elder to sponsor the application. |
| `kite` | Rooftop runner | Will take a teaching post and refuse the master's seat. |
| `cloud` | Wandering defender | Trades forms through `exchange` and stays independent. |

This example picks up just after recruitment. The founder practises twice, supervises one exercise for an inner disciple, two more for core disciple and three more for elder. Senior examinations require a yard. The two `transmit` sessions grant supervised readings and record Novice and Familiar separately. Taking an office conveys no extra realm.

```python
from pathlib import Path
from living_wuxia import Chronicle

house = Chronicle.loads(Path("recruit3.json").read_text())
school = house.sects.schools(house.sects.history()[0])[-1]
heir = school.removesuffix("/banner") + "/swift"

def act(way, option=""):
    house.exploration.go(way, option=option)
    assert not house.turns.current()

act("rehearse")
act("rehearse")
for lessons in (1, 2, 3):
    for lesson in range(lessons):
        act("mentor", "swift")
    act("promote", "swift")
    if lessons == 1:
        act("transmit", "swift")
        act("transmit", "swift")
        act("rest")
        act("raise", "yard")

act("bequeath", "swift")
assert house.households.holder(school, "ancestral seal") == heir
assert house.institutions.members(school, "sect master") == {"player"}
act("handover", "swift")
assert house.institutions.members(school, "sect master") == {heir}
assert not house.institutions.has(school, "player", "spend")
assert Chronicle.loads(house.dumps()).dumps() == house.dumps()
```

`bequeath` needs a clan, a willing qualified elder or successor familiar with the form, and clear accounts. It transfers the ancestral seal and archive together. `handover` offers command to a qualified elder. The founding record endures after that appointment. An heir may accept custody while you keep governing.

### Develop a related technique

From `road.json`, found a sect, `rehearse` twice, then `raise --option vault`. Spend three school copper and an hour on `research`. The engine preserves **Cloud Through the Eye** as a commentary and links its movement to the road defence and the school exercise. Use `variation` twice to work through the new technique. Once an inner or more senior pupil is Familiar with the base form, `variation --option swift` can teach that pupil one reading at a time. Losing access to a source or losing the vault can interrupt that work.

## Keep the school solvent

The treasury pays for leases, supplies and construction. `endow --option 8` gives eight personal copper to your school. `endow --option jade/4` and `endow --option ember/4` support the other schools. `annex --option garden` or `annex --option ridge` takes 15 minutes and four copper per new lease. Use `raise` with one of the following options. Fitting out and inspecting each facility takes 45 minutes.

| Facility | Lease | Copper | Effect |
| --- | --- | ---: | --- |
| `yard` | Court | 5 | Senior examinations, a larger cohort, and a drill on pivoting beams |
| `vault` | Court | 6 | Saves one copper per morning and houses research |
| `field` | Garden | 5 | Supplies spirit reeds for four copper per morning with orders |
| `kiln` | Ridge | 7 | Fires medicine vessels for five copper per morning with orders |

Try `exercise` twice in a working yard, leaving a full day between the end of the first session and the start of the second. Step between Eaves tests whether the student can keep balance on a shifting surface. Injury or a closed yard can prevent the test.

The bursars have eight morning reviews under the opening contract. Jade Sluice starts at 06:15 with its field, Ember Stair at 06:20 with its kiln and your school at 06:25. Rent starts at two copper and rises by one per extra plot. Workshop orders draw on finite reserves. A solvent rival with enough surplus can start fitting a vault on the sixth morning. The vault only works after inspection. Once the contract ends, these reviews and orders stop.

For a quick test, leave the house in `roll6.json` alone for four days. Seven copper cannot cover eight in rent. `roll` shows default and the yard closes. `endow --option 10` followed by `tend` clears the overdue account and restores access. A rival with two unpaid assessments can lose its charter. Your own house requires an explicit `disband --option 'Cloud Ladder'` with the exact registered name and clear accounts. It gives up its leases, stands down the watch and directs remaining funds to pupil relief.

## Resolve the water dispute

The two masters can call their watches at the next 13:11 and 13:23, then press their claims on a later day. Their opening dispute has a three-day schedule. A master who can afford a second force may also respond to your school's challenge.

| Order at the compound | What happens |
| --- | --- |
| `mediate` | Spend five school copper to fit a water clock and arrange alternating use. This works before the levy or while the rival watches are engaged. |
| `pact --option jade` | Offer an exclusive mutual lookout agreement. An accepted pact costs two copper. A school unable to spare a lookout can decline. |
| `campaign --option ember` | Contest a gate outside your agreements. Each side spends three copper to call three guards. |
| `sortie --option ember` | Compare ready guards, up to three local guides, a working yard and treaty lookouts. The losing side risks an outer plot and its fixtures. A draw spares both estates. |
| `parley --option ember` | Pay three copper for repairs and settle the challenge. |
| `withdrawal --option ember` | Recall the watch and surrender the claim. |

You can substitute the other gate for `jade` or `ember`. Resolve a challenge using the same gate you challenged. Settling the claim releases the guards. You cannot repeat a completed levy against that gate. The clash settles the local claim to the sluice.

## Reading the record as game master

`chronicle.sects.history()` lists the wards opened in play. `chronicle.sects.schools(hub)` returns their registered charters in order. `chronicle.sects.review(school)` builds a private report from the current officers, school roll, highest attested realm, funds, plots, works, sources, allies, pupils and watch. Use `roll` for the information a visitor or officer may see. The public assessment uses the [Scale VIII bands](../rules/scale-08.txt). A stronger title needs corroboration outside the ward, even if the name on the door already claims it.

The schedules belong to the existing city clock and background actors. A second ward has its own people, works, treasury and succession. These are local openings with a finite intake, a contested succession and independent contracts. For a larger lineage, use the existing institutions, historical records and [Phase XI rules](../rules/phase-11.txt) to establish further generations and duties. Earlier saves keep their original history. A city gains these commitments only when someone convenes the schools.
