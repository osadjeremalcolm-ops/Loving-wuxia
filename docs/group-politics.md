# The Cinder Bell

The first thing you learn about the sword school is what it asks of you. At half past six you are sweeping the steps at Soot Pass when a woman's shadow rises from the ash. The sword she left above your door rings once.

Use fresh filenames. Run one opening for the player. Run both to compare two private histories.

```sh
python3 -m living_wuxia --cinder-bell believe --save believe.json
python3 -m living_wuxia --cinder-bell doubt --save doubt.json
python3 -m living_wuxia --resume believe.json
python3 -m living_wuxia --resume doubt.json --recall request
```

The player keeps the shrine. They can refuse, ask to meet the teachers, examine the sword, offer another place or do something unexpected. Only the request has reached them. The following sections are for the keeper.

## What changed on the other side of the pass

Lan and Fu found Cinder Bell in an abandoned kiln. Lan seeks a swordswoman, a tracker and a bell founder among people whose work she knows. Rou and Zhi want the school to teach children displaced by the ash tide. They form Open Gate inside the new school. Opponents in the coming vote still find six copper between them for beacon oil.

Fu has trusted Lan with the children's hiding place. Lan tells Zhi so someone can check the flue. Zhi privately warns En, the bell founder, about Lan's discretion. En hears the allegation in both histories. The one difference is what En thought of Zhi's evidence at an earlier trial.

| Decision | En trusts Zhi | En doubts Zhi |
| --- | --- | --- |
| 06:15 | En regards Lan as unsafe with secrets | En remembers the account and still trusts Lan |
| 06:20 | En casts the fifth sword for Rou | En casts the fifth sword for Lan |
| 06:21 | Rou takes the seal by three votes to two | Lan keeps it by three votes to two |
| 06:24 | Open Gate continues as an internal faction | Both faction members agree to close it |
| 06:26 | All five remain in Cinder Bell | Rou and Zhi resign to found Reed Scabbard |
| 06:30 | Rou asks the keeper to ring the bell for a free lesson | Rou asks to teach beneath the keeper's peach tree |

The player can change what happens at the shrine. Refusing the request cannot reverse the vote. The six copper stay with En. Buying oil requires a separate transaction.

```python
from living_wuxia.cinder_bell import cinder_bell

c = cinder_bell(believe=False)
election, = c.groups.council.history("bell")
assert election.winner == "lan"
assert c.groups.members("bell") == {"lan", "fu", "en"}
assert c.groups.members("reed") == {"rou", "zhi"}
assert c.groups.aims.get("bell", "oil").paid == 6
assert c.institutions.history("reed")[-1].related == "bell"
assert len(c.known("keeper")) == 1
assert c.intervals.due() == ("review/shrine/1",)
```

To try a third history, give En every reason to trust Zhi and take away the warning. Save immediately before the vote. Lan can still win.

```python
from living_wuxia import Chronicle
from living_wuxia.cinder_bell import before_council

c = before_council(believe=True)
c.background.cancel("warn", reason="Zhi decides the risk to the children is too great.")
c.background.run(limit=18)
assert not c.known("en", "warning")
c = Chronicle.loads(c.dumps())
assert c.background.run().due == ("review/shrine/1",)
assert c.groups.leader("bell") == "lan"
```

## Found a different group

The keeper supplies a possible charter, the people and the actions they would consider. The [background scheduler](living-world.md) checks their circumstances when their local opportunities arrive. `prepare` establishes no membership. Named NPCs can act during authorised intervals. Untouched inhabitants of a census have no private ballots or invented decisions.

```python
from living_wuxia import Body, Chronicle, Institution, Person, Place
from living_wuxia.background import Ambition, Join, Scout
from living_wuxia.motives import View
from living_wuxia.personality import Goal, Temperament

c = Chronicle()
c.add_world("coast")
c.atlas.add_place("pier", Place("coast", "Pearl Steps"))
for who in ("mei", "yu", "traveller"):
    c.people.add_person(who, Person(who.title()), Body("Human", senses=("hearing",)),
                        place="pier")
c.groups.prepare("rope", Institution("Red Rope", "Escort band", "pier",
                 "Guide fishing families through the fog", "Passage fees",
                 "Two boat crews", "Choose the guide by open vote"), capacity=4)
c.social.record("mei", "yu", "tides", "reliable", reason="Reached us before the flood.")
c.social.record("yu", "mei", "pay", "fair", reason="Shared the last fee with the cook.")
terms = "Start Red Rope with me? Equal shares and I keep the seal until our first vote."
c.background.plan("ask", Ambition("mei", "pier", "Find a pilot",
                  (Scout("rope", "tides", "reliable", terms, "Mei"),)),
                  first=3, reason="The fog returns tonight.")
c.personality.set("yu", Temperament(("work", "rest")), reason="Yu needs a fair wage.")
c.personality.pursue("reply", "yu", "pier", (
    Goal("Pilot for Mei", "work", (Join("mei", "rope", "accept", "I will.", "Yu",
         terms=terms),), requires=(View("mei", "pay", "fair"),)),
    Goal("Take the evening off", "rest", (Join("mei", "rope", "decline",
         "Ask someone else.", "Yu", terms=terms),)),
), first=6, reason="Decide before the watch changes.")
c.intervals.begin("tea", "traveller", 10, activity="Drink tea", limits="Stay on the pier",
                  interrupt_for="A direct approach")
c.background.run(limit=1)
assert not c.groups.active("rope")
c.background.run()
assert c.groups.members("rope") == {"mei", "yu"}
assert c.institutions.has("rope", "mei", "appoint")
assert not c.known("traveller")
```

### Charters and affiliation

| Kind | How to use it |
| --- | --- |
| `circle` | Travelling partners, sworn friends, hunting parties or a private club. A common seat can be their current camp. |
| `society` | A school, sect, clan association or merchant house. Spell out the charter's actual support and dependants. |
| `faction` | Give `origin` as the parent institution, including an existing Phase XI institution. Both founders and subsequent recruits must belong to that parent. A faction's seal grants power within its own circle. |
| `splinter` | Name a prepared parent group as `origin`. Two current members agree to resign, leave at least one active person behind and open a separate roll. Both sign at the parent's seat. Resolve any faction posts and separate duties first. |

The initiating founder holds the first leadership post until a successor takes office or the founder leaves. The office carries appointment, dismissal and reform powers on this roll. A founder retains an ordinary place after losing the office. Formal lineage, family recognition, martial inheritance, primary affiliation, land and debts use their existing records. A group name grants none of them.

## Twelve actions for independent NPCs

These actions are options in `Ambition` and `Goal`. Give alternatives meaningful reasons and different opportunities to act. Use `Affiliation(group)`, `Affiliation(group, "leader")` or `Affiliation(group, "departed")` from `living_wuxia.motives` to test the actor's own position. A departure test requires personal resignation history. See [personal choices](personal-decisions.md) for combining these tests with prior experiences and private beliefs.

| Action | What changes |
| --- | --- |
| `Gather` | Addresses a particular listening body. The recruiter signs and the recipient hears the terms. |
| `Scout` | Searches the recruiter's own current opinions for a matching aspect and view, preferring recent evidence. It approaches an eligible acquaintance in a present primary body. Use `Gather` for a recognised second body. |
| `Join` | Matches the recruiter, group and exact heard terms. The NPC may accept, decline or defer. Silence holds no seat. Only an acceptance can found the group or fill a vacancy. |
| `Leave` | Resigns the actor's own posts. Loss of the leader can leave a vacancy. Separate duties must be settled first. |
| `Challenge` | Posts a platform and the candidate's own ballot at the seat. A rival may present another platform. |
| `Back` | Casts or changes one member's vote. A member may require exact platform wording. |
| `Resolve` | Counts the latest ballots. A strict majority of active named members fills the office. Ties leave the question open. The counter observes the result. |
| `Launch` | Opens a named copper collection for a present beneficiary, with a purpose and target. |
| `Sponsor` | Pays from the sponsor's actual purse while preserving their specified reserve. The giver and recipient see the new total. A gift exceeding the balance needed is blocked. |
| `Compact` | A leader proposes expansion of a finite capacity, dissolution or union with a surviving group. |
| `Ratify` | Each member may sign the exact terms, decline or withdraw consent. A person on both rolls has one voice. |
| `Seal` | Enacts a fully signed compact when the signatories can meet. A union admits the incoming members once and closes the old charter. Buildings, money, secrets and promises remain with their actual holders. |

### Competing promises and private politics

Accepting another place normally preserves the first affiliation. Use `Join(..., leave="old")` for a voluntary defection. The old post stays intact if the new seat disappears. A controlled admission still needs its published process. The ordinary member limit includes unnamed personnel. The group cannot vote on behalf of an unrepresented population. Use the existing institutional decisions for other customs and larger assemblies.

An offer leaves a firsthand `offer` memory under `group/<key>`. An insider with an actual invitation can use `Recount` to inform an elder. A listener can doubt the account or reconsider a later vote. A secret's original circle and any actual breaches remain available through [relationship history](social-networks.md). Keeping a faction private means giving news only to actual recipients.

Inspect `c.groups.affiliations(person)`, `children(group)`, `history(group)`, `council.current(group)`, `aims.get(group, aim)` and `unions.pending(group, name)` on the groups service. Keep these records out of the player's scene. A changed leadership mandate invalidates old offers. Changed rolls can require fresh votes or signatures. Simultaneous claims on a seat, person or purse stop the scheduler for a ruling.

New association entries use journal format `lw-30` and the existing Scale IX rules. Earlier saves can be loaded directly. A prepared charter or a plan does not disturb a paused player scene. A real political action runs through the ordinary time and replay checks.
