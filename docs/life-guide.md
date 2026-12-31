# Two shoes on the sill

The boy below the window has tied a knot in his sleeve. The left shoe hangs from it. His free hand holds the right one against his chest.

“Good morning, Miss He. Good morning, Grandmother He. Good morning, Auntie He.”

There is a pause. He appears to have run out of Hes before he got to you.

## XVI.2 · Before the shutters open

Read [the full chapter](../rules/phase-16.txt) with sections 41–47 and 50 of the [original prompt](../rules/core.txt). These are five possible lives. Each example runs independently. The Python calls and the underlying journal are for the keeper. Give a player only the lines their character could receive.

First listen for the kind of start the player wants. A person who asks for a life in a fishing family has already given a useful answer. Settle where those families live, what they do during a closed season, which craft the household can lend and who might be out using it. Let the child be reasonably good at the things they have done for years. If they also asked to have never trained, leave that limit intact.

For a player who wants to draw everything, establish the population first. A school taking its first pupils on the bay might gather all eighty residents to see the reeds sing. A second school might see only the seven who survived an examination at the pass. The same brilliant swimmer could be conspicuous on the pass and entirely ordinary at home.

```python
from living_wuxia.reed_lottery import candidates

c = candidates()
assert c.lives.concept("student")[0] == "Eighty winter residents"
table = c.lives.table("student", "family")
assert table.weights == (("roe", 44), ("net", 27), ("salt", 9))
assert table.total == 80
assert table.revision == 1
```

One reed per person is a local custom in this example. Tickets 1 through 44 belong to the roe boats. Ticket 45 is the first name under the net menders. At the end of the line nine reeds bear the white threads of the salt divers. The threads are a joke. After three days in the brine even a diver's eyebrows turn white.

A complete resident partition uses an exact count. Check who might appear twice before counting. The keeper determines the categories and verifies their membership. A range of estimates can inform an openly stated set of relative weights. Keep these as weights alone by omitting `census`. Record why the estimate suits this person. Picking the son of a pearl diver does not make every child in the district a likely heir to a pearl forest.

```python
from living_wuxia import Chronicle
from living_wuxia.reed_lottery import candidates

c = candidates()
roll = c.lives.draw("student", "family")
assert 1 <= roll.ticket <= roll.table.total
back = Chronicle.loads(c.dumps())
assert back.lives.history("student")[-1] == roll
```

The default draw samples a uniform integer over the total positive weight. The ticket is written into the journal. Reloading uses that ticket. When the player asks to roll at the table, agree on the mapping first. For a twenty-part draw a single d20 works. For eighty possibilities, two differently coloured dice can supply four groups of twenty. Record the actual group and face if they matter. The following is a worked outcome.

```python
from living_wuxia.reed_lottery import candidates

c = candidates()
group, face = 3, 11
record = c.lives.draw("student", "family", ticket=20 * (group - 1) + face)
assert record.value == "net"
assert record.ticket == 51
```

A real fishing village can have many trades. One family spends the winter making folded paper floats that release a shout when a fish pulls them under. A neighbouring crew collects the escaped shouts in jars. A woman with no spiritual education at all can judge seven varieties of bream by the pitch of the first cry. She could teach someone to do it on the way home.

Give each named subject their own terms. If a player asks for an unusual aptitude for one older sister, use her own table and put the request in its basis. Her reputation can influence the expectations placed on her younger brother while his gifts remain his own.

```python
from living_wuxia.reed_lottery import candidates

c = candidates()
for person, n in (("sister", 6), ("brother", 1)):
    c.lives.begin(person, "Older boat children", concept="A sibling of Bao")
    c.lives.weigh(person, "pitch", (("ordinary", 9), ("exceptional", n)),
                  basis="Family estimate, with extra weight for the sister by request")
assert c.lives.table("sister", "pitch").total == 15
assert c.lives.table("brother", "pitch").total == 10
assert c.lives.current("student") == {"name": "Bao"}
```

### Reroll a cause and follow its consequences

Use `choose` for fixed decisions. Use `depends` for a draw built on an earlier result. If an authorised reroll changes a result, its dependent tables retire, including a supplier or instructor selected through an intermediate trade. The old entries remain available in `history`. A second ticket that yields the same answer keeps the derived details. When the changed life still needs an apprenticeship, supply the new possibilities before entering play.

```python
from living_wuxia.reed_lottery import candidates

c = candidates()
l = c.lives
l.draw("student", "family", ticket=48)
l.weigh("student", "craft", (("Bind floats", 3), ("Braid leaders", 2)),
        depends=("family",), basis="Last year's orders")
l.draw("student", "craft", ticket=2)
l.weigh("student", "teacher", (("Uncle Dan", 1),),
        depends=("craft",), basis="The only teacher with a free bench")
change = l.draw("student", "family", ticket=79, reroll="One new reed at the player's request")
assert change.invalidated == ("craft", "teacher")
assert l.current("student") == {"family": "salt", "name": "Bao"}
```

The keeper turns the agreed results into a person. The draft lets you give fields names that belong to this household. Only the agreed `name` has a prescribed mapping. Put the other facts into the appropriate body, occupations, history, social ties, resources, limitations and talents. When a visit begins, creation closes. Use a correction for a mistake after that point. The new named individual can already have a place in the census.

```python
from living_wuxia import Body, Person
from living_wuxia.reed_lottery import candidates

c = candidates()
family = c.lives.draw("student", "family", ticket=73).value
c.lives.enter("student", Person("Bao", communities=(family,), homes=("bay",),
              familiar_skills=("Loosening a stiff knot with one hand",)),
              Body("Human", senses=("hearing", "touch", "sight")),
              place="school", reason="The tide has brought the winter households in.")
assert c.people.person("student").communities == ("salt",)
assert c.censuses.history("winter")[-1].totals.residents.low == 80
```

### Bao hears the cup

Open `python3 -m living_wuxia --live draw`. Uncle Bai asks whether Bao will try the cup. A player can say no, ask what happened to the last cup or walk round to see what the oldest pupil has in her hands. The invitation itself can be the most interesting part of the morning.

```python
from living_wuxia.reed_lottery import reed_lottery

c = reed_lottery()
assert c.lives.current("student")["quality"] == "Earth"
assert "Earth" not in c.lives.panel("student", classic=True)
assert not c.social.agreed("root/reed")
```

After agreement the cup produces one low note. Many a healthy winter reed makes just such a sound. The tester thinks the water too fresh for a useful conclusion. Only the observation reaches the visitor here.

```python
from living_wuxia.reed_lottery import reed_lottery, try_cup

c = reed_lottery()
try_cup(c)
reading = c.lives.panel("student", heading="Reed cup", fields=("Reed",))
assert "One low note" in " ".join(reading.split())
assert "Earth" not in reading
assert "salt water" not in reading
assert "No leaf visible" not in reading
```

If Bai decides to explain his reservations, preserve the new account. A second copy can contain something the first omitted. A classmate standing on a bench can see the reed bend and still have missed the low note. Give the classmate their own account if the sight matters.

```python
from living_wuxia.reed_lottery import reed_lottery, try_cup

c = reed_lottery()
try_cup(c)
c.roots.disclose("reed", "student", source="Bai", fields=("confidence",))
c.lives.pin("student", "Limit", "examination", index=1, evidence="reported")
assert "Weak with this" in " ".join(c.lives.panel("student").split())
assert len(c.roots.copies("reed")) == 2
```

## XVI.3 · How far back to begin

Open `--live shoes` for a childhood above a ferry. Grandmother prices the past in journeys that used to take a week. Mother knows the length of a foot from the first step out of a puddle. Young Wu has tried to rehearse the morning and forgotten what to do about an open window. The grown-ups have their own concerns. Grandmother might be trying to arrange work for the boy. Mother may have turned down the same pair twice.

```python
from living_wuxia.both_shoes import both_shoes

c = both_shoes()
assert c.atlas.position("child") == "loft"
assert c.atlas.position("caller") == "street"
assert "both shoes" in c.known("child", "caller")[-1].statement
assert c.lives.current("child")["training"] == "Untrained"
```

If the player calls down “Which one are you wearing?”, let Wu look. If the player goes back to bed, Mother can decide to take the job herself. A valuable consequence might arrive next week when Wu comes back with a brother whose feet never touch the ground.

At `--live elder` the player is already seventy-three. Let a master start with competence. Xiao taught a turning step for thirty winters. Captain Yao, once the pupil who always heated an extra pane, is trying to ask for a lesson. A stiff heel at dawn says little about a lesson after lunch. Ask which skill the master would recognise in the pupil now.

```python
from living_wuxia.last_lantern import last_lantern

c = last_lantern()
assert c.people.practice("master", "folding step").teaching
assert c.atlas.position("pupil") == "gate"
assert c.atlas.position("master") == "steps"
assert "west gate" not in c.lives.panel("master")
```

Suppose Xiao used to heat the fifth pane for a pupil in danger. There are only four panes in this lamp. The fifth is the reflection in the water below the sill. A master who remembers the old method may use it. Decide whether Yao is still looking, whether the water has frozen and who else in the gatehouse could recognise the answer. Allow a player who just wants to sit a while with the memory to do that too.

## XVI.12 · A familiar design across turns

Open `--live courier` for the narrow view. The heading, time and grouped fields belong to the record. Let the next call from the landing stand on its own outside it. In ordinary conversation omit the panel until asked or until a visible change warrants one. A narrow view can carry every established field. The classic option restores the framed headings, all fields of section 47 and the remaining personal notes. Generic blank values in that full view say “Unassessed”. A private attribute outside these public fields can stay entirely absent.

```python
from living_wuxia.willow_courier import willow_courier

c = willow_courier()
before = c.dumps()
whole = c.lives.panel("yan", classic=True, clock=True, purse=True)
assert "CULTIVATOR STATUS" in whole and "26 coppers" in whole
assert "second tide" not in whole
assert c.dumps() == before
```

Choose a section or a short list when the player asks about one thing. At 09:20 the courier wants to know if there is time for noodles. The bridge is a mile round the bend. A child at the cook's stall keeps an empty place for the next runner even when the benches look full.

```python
from living_wuxia.willow_courier import willow_courier

c = willow_courier()
view = c.lives.panel("yan", heading="Morning boat", clock=True, purse=True,
                     fields=("Landing", "Ferry", "Purse"))
assert "09:20" in view and "09:30" in view
assert "Strength" not in view
```

The worked crossing assumes an ordinary six-minute meal, a working boat and a request to make the trip. The ferry carries the borrowed ash staff and the parcel. The former must return by nightfall. The latter still needs a recipient. Boarding, arriving and delivering belong to different moments. If the cook is holding up an injured hand, play the interruption before resolving the interval.

```python
from living_wuxia.willow_courier import willow_courier, cross

c = willow_courier()
slip = cross(c)
assert "09:45" in slip
assert "26 → 21 coppers" in slip
assert c.escorts.cargo("morning", "parcel").place == "ox"
assert c.escorts.cargo("morning", "parcel").receipt is None
assert c.markets.balance("stall") == 3 and c.markets.balance("crew") == 2
```

Use a receipt when the whole change is known to the character. Mark the current offset in that person's market entries. Give each subsequent entry a public caption. The receipt uses the amounts actually booked. A private ledger reason stays in the keeper's record. Where a purse is hidden, pooled or inaccessible, leave `purse` off and provide the last reliable report with its date. Use `clock` only when the observer can tell the local time of their clock body. It displays the current minute. Fractional time remains in the chronicle.

```python
from living_wuxia.willow_courier import willow_courier

c = willow_courier()
start = len(c.markets.entries("yan"))
c.markets.pay("yan", "seller", 1, "The seller secretly sets the coin aside for Qiao.")
slip = c.lives.receipt("yan", "At the gate", since=start, captions=("Pickles",))
assert "26 → 25" in slip and "Qiao" not in slip
```

### A promise of rain

At `--live antlers` Min has three stories about an elk. A beast panel can include those stories with their different sources. Use `pin` only for an account already received, with a neutral field name and an honest description of its evidence. Statements marked `known` are for settled personal information. `reported`, `rumour`, `suspected` and `tested` retain attribution. A test can be wrong. A line about a beast's wishes should be as uncertain as the evidence warrants.

```python
from living_wuxia.antler_record import antler_record

c = antler_record()
view = c.lives.panel("keeper", heading="Rain elk", fields=("Road", "Sound", "Offer"))
assert "Rumour" in view
assert "fish seller" in view
assert "a bell behind its jaw" not in view
assert not c.known("elk", "visitor")
```

If the animal finally arrives, describe what changes. A soft sound when it bows. The ring of rust left in a puddle. A keeper who hears the noise a second time can still disagree with the seller. Preserve both accounts. Posting a new line replaces the current display. Removing a line leaves the original testimony available.

```python
from living_wuxia.antler_record import antler_record

c = antler_record()
c.atlas.locate("elk", "stand", reason="The salt licks are open.")
c.people.perceive("keeper", "hearing", "visitor", "The roof",
                  "A small ring when the animal bows.")
c.lives.pin("keeper", "Sound", "visitor", index=3, evidence="known")
c.lives.unpin("keeper", "Road")
assert len(c.known("keeper", "visitor")) == 4
assert "fish seller" not in c.lives.panel("keeper")
```

Apply that same discipline to an invitation from a sect, an item held on loan, a tournament score or a map of an Inner World. Establish the change with its actual owner. Give the relevant person their account. Pin the parts useful to them now. The view is an aid for a trusted keeper. A role name in a Python call offers no protection to a journal shared with another reader.

## Questions for a second visit

**Depth.** When the shutters open a second time, what did Wu do with the shoes? How far did he walk in them? Which member of the household has he stopped greeting so carefully?

**Originality.** Ask the oldest singer in the bay what she remembers of the first reed. Perhaps the first notes were meant to call lost fishing crews home in fog. The crew which most needs the signal might be the one that knows least about cultivation.

**Balance.** Draw the same morning for a fisher, an admitted pupil and the teacher. A strong root can change what one of them is capable of learning. A teacher can decline to teach today. The fisher may be the only person who knows where the missing crew took shelter.
