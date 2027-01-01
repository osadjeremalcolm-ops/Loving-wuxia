# Rain Lock and the children of House Xie

Every year the potter cuts a line into the gatepost at the height of the flood. This year he has started the mark twice. The water keeps passing his knife.

Twenty years ago he heard a baby cry inside the lock house. Today that child can hear a second river below the stone floor. His grandmother heard it too. His father never did.

You keep the ferry. Young Xie Yun is coming down the steps.

```sh
python3 -m living_wuxia --rain-lock paid
python3 -m living_wuxia --rain-lock short
```

Each version stops at a request for the ferry. You can ask what has happened, make your own inspection, decide whether the boat can be held in the current or suggest another course. The story leaves the answer with you.

## What changes behind the landing

The [scene](../living_wuxia/rain_lock.py) changes exactly one input. Bo either has nine copper or he has eight. In both runs the potter wants all nine and Bo tries to pay the whole bill. This family's charter requires a clear account before Lan may hand over the key. Other houses can choose different terms.

| At the lock | Nine copper | Eight copper |
| --- | --- | --- |
| Twenty years earlier | Fei is born with a sealed gift. | The same child is born. |
| Two years earlier | Fei reaches the locally recognised adult stage. | The same stage is recorded. |
| 05:01 | Zhen dies. The key still bears her name. | The same office awaits settlement. |
| 05:03 | Fei spends two qi to hear the undertow. | The same gift opens. |
| 05:04 | Yun petitions as Bo's adopted daughter. | Lan hears the same petition. |
| 05:05 | Shi receives nine copper. | Bo keeps his eight. The full nine remain due. |
| 05:06 | Lan awards Yun the key. | Lan cannot yet grant it. The petition stays open. |
| 05:07–05:12 | Yun is admitted, reads the glaze and works out the gate sequence. | The single reading remains available. |
| 05:15 | Yun asks you to hold the ferry steady. | Yun asks for passage to warn the farmers. |

Bo still manages the boats in both histories. The key does not give Yun personal use of your ferry. Fei alone knows what he heard. His sister's second plan relies on the flood mark she saw herself.

Run each Python example independently from the repository root. The commands above show the player's view. The examples below use the keeper's private records.

```python
from living_wuxia.rain_lock import rain_lock

paid, short = rain_lock(), rain_lock(short=True)
for c in (paid, short):
    assert c.gifts.expressions("fei") == {"hear the undertow"}
    assert not c.gifts.held("yun")
    assert not c.known("keeper", "awakening/fei-ear")
    assert c.background.run().due == ("review/request/1",)
assert paid.legacies.understood("tiles", "yun") == {"opening"}
assert short.legacies.remaining("tiles") == 1
assert short.households.unpaid("xie") == ("clay",)
assert not short.households.can_act("xie", "key", "grand")
print(short.scenes.inspect())
```

### A late passenger

A ruling can change while the parties are still waiting. Give Bo another coin between the petition and his attempt to pay. Once that payment opportunity has passed, finding money alone cannot backdate a settlement. Schedule another payment and another hearing.

```python
from living_wuxia.rain_lock import before_lock

c = before_lock(short=True)
stop = c.background.run(limit=3)
assert [d.key for d in stop.decisions] == ["passing", "listen", "claim"]
c.markets.fund("bo", 1, "A late passenger pays the fare.")
assert c.background.run().due == ("review/request/1",)
assert c.households.holder("xie", "key") == "yun"
assert c.markets.balance("potter") == 9
```

## Three generations, four different questions

| Question | Look here |
| --- | --- |
| Who descends from whom? | `c.lineages.ancestors(person)` and `descendants(person, living=True)` give shortest recorded distances. A shared ancestor appears once. These are private facts. |
| Who recognises the relationship? | `c.households.kin(house, person)` gives accepted ties. `kin_history` preserves a refusal or reversal. Houses can disagree. |
| Which gift actually took hold? | `c.lineages.bloodline(source)` follows recorded transmissions to their present state. A relative whose inheritance has never been established is left out. `c.gifts.expressions(body)` checks the actual form. |
| Who can use the house's possessions and teachings? | `holder` identifies the last ruling. `can_act` also checks activity and, if requested, location. The custodian, reader, office holder and blood descendant can be four different people. |

### Starting a branch on another clock

Prepare an individual birth before scheduling later events that depend on it. One year normally equals `YEAR` local minutes. Use the appropriate year length and life history for the species. The following inner realm experiences three years for each outside year. The child reaches the chosen stage while the courier waits outside.

```python
from living_wuxia import Birth, Body, Chronicle, Development, Person, Place, YEAR

c = Chronicle()
c.add_world("sea")
c.add_world("shell", 3)
c.atlas.add_place("jetty", Place("sea", "Oyster pier"))
c.atlas.add_place("court", Place("shell", "Pearl court"))
c.people.add_person("pilot", Person("Jin"), Body("Human"), place="jetty")
c.people.add_person("reed", Person("Reed"), Body("Spirit"), place="court")
c.lineages.schedule("spring", Birth(
    "bud", Person("Bud", homes=("court",), development="Closed shell"), Body("Spirit"),
    ("reed",)), place="court", first=0, reason="A new shell separates from the reef.")
c.lineages.schedule("open", Development("bud", "Closed shell", "Open shell", 6),
                    place="court", first=6 * YEAR, reason="The sixth ring is complete.")
c.history.begin_years("wait", "pilot", 2, activity="Keep the signal lamp.",
                      limits="Remain at the pier.", interrupt_for="A returning boat.")
assert c.background.run().reason == "endpoint"
assert c.longevity.exposure("bud").age == 6
assert c.people.person("bud").development == "Open shell"
assert not c.known("pilot")
```

The keeper establishes the actual parents. Use `c.lineages.record(person, parents, reason=..., blood=...)` for existing people. Parentage is separate from names, upbringing, marriage, adoption, sworn kinship and the terms of a house. A recorded birth starts a fresh body, mind, personal history and age clock. It gives no inherited memories, wealth, profession or position. Protecting a player prevents the background runner from silently creating their child or settling their death.

Use `series=` on `Birth` or `Passing` only when the event should change a particular resident count. Name the smallest appropriate series. A linked census carries the flow to its enclosing totals once. A character already included in a population estimate can be brought into focus without another increment. `SettleHome` changes a personal record. Use the existing population movement service for a corresponding aggregate migration when appropriate.

`Passing(person, trace, remains)` needs a resolved cause and the individual's actual embodied soul trace. Multiple living vessels require a separate ruling. A defined continuation may leave a short opportunity for intervention. Lifespan forecasts continue to stop for reassessment. They never schedule this outcome on their own.

### A skipped bloodline

Keep a stable identifier for the original gift and give each transmission finding a fresh key. Use `BloodTransmission(key, ancestor, source, gift, share=..., total=...)`. The keeper defines the branch's possibilities. For example, a flood-born branch might carry the River Ear in one of four cases, while an inland branch may express only the ability to detect rain on stone. There is no universal one-in-four rule.

Omit `ticket` to draw once when preparing the finding. A supplied one-based ticket reproduces a known result. A ticket at or below the share carries the gift. A missed finding reserves its own record. A grandchild can trace an earlier source even if the parent carried nothing. Only documented cases appear in this view.

```python
from living_wuxia.rain_lock import before_lock

c = before_lock()
assert [(r.person, r.state) for r in c.lineages.bloodline("old-ear")] == [
    ("grand", "expressed"), ("bo", "absent"), ("fei", "dormant")]
assert c.lineages.ancestors("fei")["grand"] == 2
assert c.lineages.ancestors("yun") == {}
c.background.run(limit=2)
assert [(r.person, r.state) for r in c.lineages.bloodline("old-ear", living=True)] == [
    ("bo", "absent"), ("fei", "expressed")]
assert c.lineages.source("fei-ear").gift.dormant
assert c.reserves.get("fei", "qi").amount == 1
```

`AwakenBlood` checks the current seal, the bearer and body, the latest relevant experience, a complete practice interval and any required minimum age or reserve. A failed attempt with `opened=False` can cost qi. Repeating it requires fresh evidence. An awakening removes dormancy while preserving the gift's limits. Trained use, interpretation and cultivation progress remain separate accomplishments.

## Agreements and household recognition

Choose eligible participants and the customs they know. A marriage offer names residence and succession terms. The other party can accept, decline or remain undecided. A changed answer names the previous decision. A ceremony needs the continuing agreement. A dissolution records the established right to separate without rewriting assets. A new residence requires arrival.

The following foster agreement is first a private offer, then an answer, then a ruling, then an actual change of home. Try replacing `"accept"` with `"decline"`. The last two actions will lack a recognised basis.

```python
from living_wuxia import Body, Chronicle, Community, Person, Place
from living_wuxia.background import Ambition, AnswerFamily, OfferKinship, RecogniseKin, SettleHome

c = Chronicle()
c.add_world("hill")
c.atlas.add_place("yard", Place("hill", "Courtyard"))
c.atlas.add_place("old", Place("hill", "Old house"))
c.people.add_community("du", Community("House Du", places=("yard",)), reason="Register")
for key in ("han", "lin", "su", "pc"):
    c.people.add_person(key, Person(key, homes=("old",)), Body("Human", senses=("hearing",)),
                        place="yard")
c.households.divide("du", {"register": "su"}, evidence="Su holds the brush.")
offer = OfferKinship("lin", "du", "foster daughter", "Share winter chores",
                     "Will you join our table?", "Han")
petition = "activity/ask/1"
steps = (
    ("ask", "han", offer),
    ("reply", "lin", AnswerFamily("han", petition, "accept", "Yes.", "Lin", terms=offer.terms)),
    ("enter", "su", RecogniseKin("du", "register", "lin", "han", "foster daughter",
                                 "The winter roll", agreement=petition)),
    ("move", "lin", SettleHome("yard", leave="old", house="du", relative="han",
                               relation="foster daughter")),
)
for at, (key, who, action) in enumerate(steps, 1):
    c.background.plan(key, Ambition(who, "yard", key, (action,)), first=at, reason="Winter roll")
c.intervals.begin("noon", "pc", 8, activity="Copy a poem.", limits="Stay here.",
                  interrupt_for="A question")
c.background.run()
assert c.people.person("lin").households == ("du",)
assert not c.lineages.ancestors("lin")
```

For a marriage use `OfferMarriage`, `AnswerFamily` and `CelebrateMarriage`. `SeparateMarriage` needs the actual parties and a current marriage. For protected guests a reviewed offer can bring the scene to them. It never provides their answer. `RecogniseKin` can also refer to an established `birth` plan. When a register office exists it takes precedence, including during a vacancy.

## Succession, obligations and rival branches

Use `ClaimRight` to make a petition. Name the exact current holder or an empty string for a recorded vacancy. A living holder can decide a handover. A vacancy or death requires the specific `succession/<right>` office when established, otherwise `succession`. `JudgeRight` rechecks authority, the original claimant and the evidence for their tie. A change and reversal can still invalidate the old petition. `VacateRight` leaves that interest open. Granting one right does not divide the others.

`PayHouseDebt` spends actual copper or allocates part of the promised crop. A specific `pay/<claim>` office takes precedence over `treasury`. The claim belongs to the house across changes of leadership. Protect a minimum balance or number of units with `keep`. Two petitions or deliveries competing for the same interest can stop for an ordering decision. Inspect `stop.disputed`, then use `c.background.act(key, reason=...)` to give a due action priority.

A custodian must hold `legacy/<source>`. `GrantPart` tests the chosen credentials together. It can require a current family right, recognised tie, working gift expression, skill or token. A grant permits a reading. `Study`, `Interpret` and `PreservePart` each need their own evidence and time. `LosePart` can destroy an original without erasing someone's interpretation.

### A daughter sends her reading to a second branch

Here Yun has already studied and interpreted the glaze. Give her custody of the old tiles. Her transcription can reach Fei through another branch with its own custodian. Fei receives her words and must still work out whether she was right.

```python
from living_wuxia import Community
from living_wuxia.background import Ambition, GrantPart, PreservePart, ReadCopy
from living_wuxia.rain_lock import rain_lock

c = rain_lock()
c.social.answer("activity/request/1", "keeper", "decline")
c.intervals.resolve("review/request/1", "The ferry remains tied.")
c.intervals.end("Wait on the bank.")
c.people.add_community("east", Community("East Bank Xie"), reason="An older branch")
c.households.divide("xie", {"legacy/tiles": "yun"}, evidence="Lan entrusts the tiles to Yun.")
c.households.divide("east", {"legacy/rubbing": "lan"}, evidence="Lan serves the east bank.")
start = c.reading("reed")
for delay, key, who, action in (
    (4, "copy", "yun", PreservePart("xie", "tiles", "opening", "rubbing", 4, branch="east")),
    (5, "allow", "lan", GrantPart("east", "rubbing", "opening", "fei",
                                  expression="hear the undertow")),
    (8, "read-copy", "fei", ReadCopy("rubbing", 3)),
):
    c.background.plan(key, Ambition(who, "lock", key, (action,)), first=start + delay,
                      reason="Send the pattern to the other bank.")
c.intervals.begin("bank", "keeper", start + 10, activity="Wait.", limits="Stay on the bank.",
                  interrupt_for="A rising tide.")
assert c.background.run().reason == "endpoint"
copy, = c.legacies.transmission("rubbing")
assert copy.author == "yun"
assert c.legacies.glimpses("rubbing", "fei")[0].observation == copy.text
assert not c.legacies.understood("rubbing", "fei")
assert c.legacies.remaining("rubbing") == 0
```

Use `c.background.agenda()`, `c.background.history(key)` and `c.scenes.resume()` to return to a running campaign. The keeper schedules particular lives, opportunities and uncertain outcomes. The engine advances them during authorised intervals and preserves private results through saves and transfers. Neither a long timeskip nor an estimate of a regional population produces a world full of invented relatives. Existing journals retain their earlier format until an event requires `lw-36`.
