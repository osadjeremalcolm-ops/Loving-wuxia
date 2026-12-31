# Phase III · A person, a body and a place on the roll

In the northern gallery a child has just asked a visiting fire spirit to make the colour of a snare drum. The visitor knows the southern debate perfectly. She has never heard it played.

Start with the [complete Phase III text](../rules/phase-03.txt). These examples show which parts the chronicle can check and which decisions are still open to the keeper and player. They are separate campaigns. The numbers and local customs can change.

## Who raised the visiting performer?

The twelve original workers from Red Roof are away from home. Five stay at the northern kilns, three leave for other coastal towns and four return. A returning worker comes off the list of absences. The eight who settle elsewhere leave both the old roll and its absences. Northern households may count their new neighbours on a separate roll.

```python
from dataclasses import replace
from living_wuxia import Body, Census, Change, Chronicle, Community, Count, Person, Place

c = Chronicle()
c.add_world("sky")
c.atlas.add_place("roof", Place("sky", "Red Roof"))
c.atlas.add_place("north", Place("sky", "Northern kilns"))
c.censuses.record("workers", "roof", Census(12, absent=12),
                  boundary="The twelve original contracts", meaning="Workers resident at Red Roof",
                  source="The kiln steward")
c.advance(365 * 1440)
roll = c.censuses.project("workers", Change(returned=4, left=8, absent_removed=8),
                          source="Four workers returned, five settled north and three on the coast")
assert roll.totals.residents == Count(4)
assert roll.totals.absent == Count(0)

p = c.people
p.add_community("troupe", Community(
    "Gallery households", places=("north",), languages=("Soot signs",),
    beginnings="Five workers and their neighbours financed a covered passage.",
    customs=("Colour debate",), institutions=("Winter school",),
), reason="A school opens in the new passage")
# In this example a generation later, spectators can follow the debate by ear.
c.advance(24 * 365 * 1440)
p.revise_community("troupe", replace(p.community("troupe"),
                   customs=("Colour debate with drums",)), reason="An actor scored the debate")
c.advance(25 * 365 * 1440)
p.add_person("hui", Person(
    "Hui", homes=("north",), communities=("troupe",), ancestry=("Red Roof flames",),
    upbringing=("Raised by a human drummer and the winter school's keeper",),
    languages=("Soot signs",), familiar_skills=("Reading drum cues",),
), Body("Lamp flame", senses=("heat", "light"), needs=("A covered lamp",)), place="roof")
assert p.residents("north") == p.present("roof") == {"hui"}
assert p.community_history("troupe")[0].record.customs == ("Colour debate",)
assert p.person("hui").citizenship == ()
```

This scene starts with the third generation visiting the south. The intervals above are illustrative. The keeper chose the new custom and the point at which it became common. Advancing a clock cannot grant it to anyone. The original twelve-person series remains a historical record. It says nothing about the size of the city today.

Use a community for a people, a local society or a tradition with a history. A person can belong to several. Give the individual a separate spiritual source, upbringing, household, inherited traits, languages, citizenship, faith, occupation, loyalties and development as they become relevant. `revise_person` and `revise_community` retain dated copies and reasons. A country's definition of a citizen can conflict with another's. A player's loyalty and the recognition of a new mind are decisions for play.

## At the Swallows' Tile Yard

A spare body holds a tile on the cold rack. Its copper line passes through a narrow hole in the wall. The master is talking in the yard. Lu An, a kiln figure with a distinct mind, is paid to watch the line. Give Lu An the knowledge their training supports. They might see the tile move before Qiao Lan can feel it.

```python
from living_wuxia.kiln import kiln_yard

c = kiln_yard()
p = c.people
assert p.present("yard") == {"maker", "apprentice"}
assert p.mind("maker").attachment("hands").hold == "steadying a roof tile"
assert not p.mind("maker").can_direct("hands")
p.perceive("apprentice", "sight", "tile", "the rack", "A corner lifted.")
assert c.known("maker", "tile") == ()
# If the maker turns her attention to the hands, touch becomes available.
p.attend("maker", ("hands",))
p.perceive("hands", "touch", "tile", "clay thumb", "The edge presses down.")
assert c.known("maker", "tile")[0].statement == "The edge presses down."
```

The first body shares its key with the person. To register someone already on a map, omit `place` and retain the existing position. Each extra body needs its own key and position. A person's attention capacity defaults to one. A connection marked `passive=True` can carry a sensation outside focus. In this scene the maker can hear a bang through her own ears even while attending to the hands. She cannot see through fingers that only have touch.

| Action | Consequence |
|---|---|
| `attend` | Set the entire current focus, limited to connected bodies and the person's capacity. |
| `direct` | Change a focused body's grip or position deliberately. |
| `link` | Sever or restore a channel. A cut drops focus. Reconnecting leaves the next choice open. |
| `settle` | Record a physical consequence such as a grip slipping after the copper breaks. |
| `change_form` | Supply the whole resulting body, including any injuries, restrictions, equipment effects and senses that persist. |
| `lose_body` | Remove a destroyed secondary body from the mind and from presence. Its key stays reserved and the journal preserves its former locations. |
| `separate` | Establish an independent person under a secondary body's key. Preserve the continuing character's control of the original body. |

The keeper establishes the reach, delay and accuracy of a signal. Advance the clock to its arrival if necessary. Use `perceive` for an actual sensation and `tell` for the statement a witness eventually gives. A fact about an unseen cause belongs in the keeper's private chronicle.

## Two singers, one memory of yesterday

Explain foreseeable consequences before the player attempts a deliberate separation. This example chooses full memory up to the moment of firing. Another lineage might carry only one carefully taught song.

```python
from living_wuxia import Body, Chronicle, Person, Place

c = Chronicle()
c.add_world("sky")
c.atlas.add_place("hall", Place("sky", "Song hall"))
p = c.people
p.add_person("first", Person("Jin"), Body("Clay", senses=("sound",)), place="hall")
p.attach("first", "second", Body("Clay", senses=("sound",)),
         place="hall", reason="The second voice begins")
c.tell("first", "promise", "Teacher", "You have a place in the spring choir.")
p.separate("second", Person("Jin"), share_memories=True, reason="Two independent voices")
p.perceive("second", "sound", "work", "Visiting conductor", "Can you travel this winter?")
assert c.known("first", "promise") == c.known("second", "promise")
assert c.known("first", "work") == ()
assert p.present("hall") == {"first", "second"}
```

Shared memories copy existing accounts and route reports once, with their original dates and sources. Address observations to the person who owns a body. A split is refused if the new identity already has accounts or reports of its own. The new person needs their own profile, practices and choices. Use `share_memories=False` and disclose selected memories explicitly for a partial transfer. A spare body by itself has no separate roll entry. If the new person belongs in an aggregate register, record one awakening when that register is updated.

## Time across bodies and worlds

`experience` measures elapsed and active local minutes since registration. The primary body supplies the clock by default. Use `set_clock_body` when another body governs a shared life. A person on two shores still experiences one interval. The chosen body's world controls the pace, including any change of rate and committed travel. If that secondary body separates or is lost, the original body resumes this role.

Use `set_state` to distinguish active, dormant and ended lives. Dormancy preserves residence and elapsed time while suspending active experience and deliberate action. An ended life leaves the current rolls and stops accumulating time. A continuing ghost can remain active in a changed form. The keeper establishes continuity, survival, maturity, needs and any lawful return. An old memory never awards an adult body or a professional qualification.

## How far away is the nearest guide?

```python
from living_wuxia.valleys import SKILL, end_feast, next_feast, six_valleys

c = six_valleys()
p = c.people
local = p.specialists(SKILL, residents="valleys")
meeting = p.specialists(SKILL, present="rehearsal")
assert (len(local), len(meeting), len(local - meeting)) == (24, 15, 9)
assert len(p.specialists(SKILL, present="rehearsal", qualified=False)) == 6
assert set(p.responders(SKILL, "herd", deadline=510)) == {"Lin Yue"}
next_feast(c)
assert len(p.specialists(SKILL, residents="valleys")) == 25
assert len(p.specialists(SKILL, residents="valleys", travelling=True)) == 23
assert len(p.specialists(SKILL, residents="plateau", present="rehearsal")) == 3
end_feast(c)
assert len(p.specialists(SKILL, present="valleys")) == 25
```

`among` can restrict a search to an invitation list or the people someone has actually met. Repeating one key cannot create another guide. The keeper records qualification, willingness to travel, teaching and immediate availability independently with `set_practice`. Use `qualified=None` to include recorded learners as well as experts. People without any record for that work are outside both groups.

`responders` asks who could set out now. The deadline is an inclusive local clock reading. A guide needs a focused body with the practice's required traits and a feasible journey using the offered transport. The planner uses current weather, bodily route restrictions and stored travel budgets. Use separate queries for groups with different means or access. Cross-world deployments require separate passage decisions. The result maps each person to a journey. The journey’s `actor` identifies the body that can make the trip. A preview dispatches nobody. The keeper still resolves what the guide knows, wants and can accomplish on arrival.

The example year lasts 365 local days. It demonstrates two retirements from travel, one apprentice taking responsibility, and a week of visitors. The ordinary clock applies no such changes on its own.

## A census for the cook

A count needs a time, a place, a boundary, a definition and a source. Keep the names relevant to play. They may already appear in an aggregate estimate. A person with several bodies in one area counts once in that area's named population. For overlapping districts, take the union of the keys before counting.

```python
from living_wuxia import Census, Change, Count
from living_wuxia.examples import reed_sky

c = reed_sky()
record = c.censuses.record(
    "fair", "willowwake", Census(4200, absent=160, overnight_guests=900, day_visitors=1100),
    boundary="Town and gardens", meaning="Residents and fair visitors", source="Fair stewards")
assert record.totals.overnight == Count(4940)
assert record.totals.midday == Count(6040)
c.advance(365 * 1440)
later = c.censuses.project(
    "fair", Change(births=113, deaths=81, settled=96, left=142, returned=160),
    source="Annual returns and the crews' log")
assert later.totals.residents == Count(4186)
assert c.censuses.history("fair")[0] == record
```

This example assumes all 160 crew members return. That changes absences alone. New visitor counts are for the new date and default to zero. Keep administrative additions or removals separate from migration and describe any new boundary. Use a fresh observation for a different population definition. For estimates use inclusive ranges such as `Count(880, 920)`. The arithmetic assumes independent bounds and rejects combinations that could produce impossible counts. Record a new measured baseline if the underlying figures depend on one another.
