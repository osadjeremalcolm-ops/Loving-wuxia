# Who inherits a lesson?

An old man sets three cups on the rafters. One for his teacher, one for the person who will succeed him and one for the neighbour who lends him a ladder. A visitor asks which cup is his.

“The ladder,” he says. “I brought it back last night.”

Read [XV.6–8 and XV.11](../rules/phase-15.txt) alongside the [guide to the martial world](phase-05.md), [Inner Worlds](phase-08.md), [institutions and families](phase-11.md) and [workshops](phase-12.md). The continuations here contain keeper information. Each Python example starts with an independent history.

## Six questions with six owners

| Question | What establishes the answer | What can still change |
|---|---|---|
| May this person inspect this part? | `legacies.access` records the actual result of a test, invitation, theft or refusal. | A machine can accept a stolen key. A guardian can withdraw permission. |
| Where is it? | A fixed seat, the current place of a ware or the body of a living teacher. | The teacher can leave before the student arrives. |
| What did they understand? | `legacies.study` records a sensory impression and an optional reading. `reflect` can revise it later. | A better translation might overturn the first reading. |
| What can they do? | Test the working through the appropriate body, practice, art, craft or discovery. | An injury, new tool or unfamiliar environment can change the result. |
| Who accepts them? | A community can recognise a public teacher. An institution controls its own appointments. | A second school can reach another conclusion about the very same demonstration. |
| What did they promise? | Use actual proposals, recorded terms, family claims, payments or supernatural bonds. | A paid debt can leave a private grievance. The buyer of a book may never meet the lender. |

Use one source for material with a shared place and a shared limit. A scroll and its detached cover can travel separately, so give them separate sources. A single memory divided among several impressions may have a common pool. A legacy’s `uses` counts total successful exposures across every reader and part. A successful exposure can puzzle the recipient. A failed attempt to read while blind consumes nothing. Where light itself destroys the ink, resolve that physical loss with `lose` even if nobody saw a word.

Choose neutral keys. The observer receives the sensory observation under the source key. The true giver, private motive, decision history, keeper's description of a reading and later interpretations stay in the private journal. Speak the visitor's own conclusions as the fiction warrants. A companion who watched the visitor turn a page might know its colour without knowing the writing on its reverse.

## XV.7 · The scabbard is in use

Open `python3 -m living_wuxia --explore lip`. An and Ai need the gauge to cut net floats. Their grandmother taught them how to put their weight down safely on a wet plank. If someone in the party can make a second gauge, the family can spare the original a little longer. An offer of public recognition might seem very strange to people whose immediate concern is tomorrow's catch.

Ting's third turn sends a sound to the cheap seats. Cao uses the close form against her belt. They have both mastered their versions, and neither has a reason to volunteer every detail to a stranger. A person who can find the school name in an archive may learn less about landing than one who helps stack the planks.

```python
from living_wuxia.empty_scabbard import empty_scabbard

c = empty_scabbard()
assert c.martial.lineage("third") == ("step", "third")
assert c.martial.lineage("close") == ("step", "close")
assert c.martial.mastery("player", "third") == "Mastered"
assert c.martial.mastery("guard", "close") == "Mastered"
assert c.markets.ware("wood").holder == "net"
assert c.martial.mastery("pupil", "step") is None
```

An agrees to let the visitor run a finger over the left lip. The crescent is smooth on only one side. Give the exact sensation. A guess about the use of the gauge might be good enough to suggest an experiment or entirely wrong. The observation itself survives either outcome.

```python
from living_wuxia.empty_scabbard import empty_scabbard

c = empty_scabbard()
l = c.legacies
l.access("curve", "pupil", "lip", granted=True, by="net", reason="A minute between floats.")
l.study("curve", "pupil", "lip", sense="touch", observation="A smooth crescent on the left.")
assert not l.understood("curve", "pupil")
assert not l.admitted("curve", "pupil", "lining")
l.access("curve", "pupil", "lip", granted=False, by="net", reason="The corks have arrived.")
c.advance(40)
l.reflect("curve", "pupil", 0, reason="Ting rests the blade against a stool between songs.",
          meaning="Something rested there between strokes.")
assert l.understood("curve", "pupil") == {"lip"}
assert len(c.known("pupil", "curve")) == 1
```

The zero in `reflect` identifies this person's first impression of that source. To retract a mistaken reading, supply `meaning=None` with the new reason. The earlier gloss remains in the history. A new impression acquired through another body belongs to its current controller. A witness can receive a description through conversation. Taking the original away cannot erase what the first visitor felt.

### A variation that deserves its own name

Suppose the visitor asks Cao to hold one end of a cord while standing on a plank. A float placed on the slack strikes the belt whenever the partner steps. The visitor may have invented a way of guiding someone across a deck in a storm. A sharp crosswind also makes the float swing.

```python
from living_wuxia.empty_scabbard import empty_scabbard, try_cord

c = empty_scabbard()
l = c.legacies
for key, part, teacher, note, reading in (
    ("curve", "lip", "net", "A nick bright with use.", "A rest between taps."),
    ("close", "turn", "guard", "One knock through the sash.", "A cue through clothing."),
):
    l.access(key, "pupil", part, granted=True, by=teacher, reason="A demonstration in the yard.")
    l.study(key, "pupil", part, sense="touch", observation=note, meaning=reading)
version = try_cord(c)
assert version.sources == (("curve", "lip"), ("close", "turn"))
for success, note in ((False, "Two taps in a gust."), (True, "A clear tap beside the wall.")):
    c.discoveries.trial("cord", "yard", materials=("cord", "float"), body="pupil",
                        success=success, outcome=note, evidence="Cao counted first.")
assert [t.success for t in l.tests("cord")] == [False, True]
assert not c.martial.recognised("guild", "teach")
```

The reconstruction connects an actual discovery with the parts the originator has interpreted. The keeper records the gap, the solution, its limit and the historical claim separately. The trial still needs its materials. If a counted float breaks, debit it through its own stock. Keep a correction that only works out of the wind. A stage manager with a sheltered courtyard might employ the pupil for that correction alone. The fisher family could keep its old method for the exposed deck.

## XV.6 · A city with its own appointments

Open `--explore reed`. Lan left a city in the unplayed note of his whistle. The seven wards sustain it in turn. Lan's family believes the next tutor has already been chosen. The wards have held a vote. Lan's catch can settle one question about the width of a reed tooth.

The tooth was taken from Lan’s drawer. The person registered as its current possessor has a practical ability to bargain with the steward. The wards and Lan's relatives can dispute title. Let someone who refuses to use a stolen tooth speak to the steward first. A traveller capable of another crossing can attempt that route. The continuation below is for a particular traveller who uses the porch and accepts the steward's offer.

```python
from living_wuxia.reed_palace import enter, reed_palace, sound

c = reed_palace()
sound(c)
assert c.legacies.admitted("lock", "heir", "catch")
assert not c.martial.recognised("wards", "public tutor")
c.markets.sell("tooth", "heir", "steward", 1, "Return it to the porch.")
enter(c)
assert c.markets.ware("tooth").place == "porch"
assert c.atlas.position("heir") == "choir"
assert c.gates.preview("out", "body").entry == 20
assert c.now == 2
```

There are eighteen reference minutes until the answering note, or fifty-four minutes inside the city. The entry note opens once an hour for one minute. Its return opens twenty minutes later, also for a minute. Crossing takes two reference minutes in either direction. The windows govern departure. The twenty-minute promise on the porch gives no assurance of a boat waiting at the other end.

```python
from living_wuxia.reed_palace import enter, reed_palace, sound

c = reed_palace()
sound(c)
c.markets.sell("tooth", "heir", "steward", 1, "The old tooth stays behind.")
enter(c)
c.legacies.access("harmony", "heir", "entry", by="child", granted=True,
                  reason="Drift invites the visitor to the lower ward.")
c.legacies.study("harmony", "heir", "entry", sense="hearing",
                 observation="The youngest voice begins before the old one falls silent.",
                 meaning="There must be an overlap.")
c.advance(c.reference_duration("reed", 54))
c.gates.cross("out", "heir", anchor="Drift names the returning note.",
              exit_plan="The steward waits on the porch.", reason="Go home for supper.")
assert c.now == 22 and c.reading("reed") == 66
assert "heir" not in c.martial.recognised("wards", "public tutor")
```

Perhaps Drift wants a pupil rather than a teacher. She could invite the visitor back for the lower ward's next entrance. If the person responsible for the latch misses that entrance, her classmates may practice without her. A week of late returns is three weeks of missed rehearsals in the city.

```python
from living_wuxia.reed_palace import reed_palace

c = reed_palace()
c.gates.close("in", reason="The fourth hole splits.")
c.advance(181)
assert c.people.experience("child").active == 543
assert c.gates.preview("in", "body") is None
assert c.gates.preview("out", "body").entry == 200
```

A blocked way in leaves a functioning way out. An elder might arrive on the porch asking why the new tutor has missed every rehearsal. Return permission, capacity, the time of the next opening and a crossing actually taken each belong to the gate and its users.

## The memory of a seventh joint

In `--explore memory` the guest can decline an extraordinary gift and still see the dancer's last performance. The cloth holds one sensation. The old dancer warns that the guest's arm could feel strange forever. Give that warning while the guest can walk away. The offer is already on the table. The guest's answer belongs to the player.

```python
from living_wuxia.borrowed_elbow import borrowed_elbow

c = borrowed_elbow()
assert c.legacies.admitted("rain", "guest", "lift")
assert not c.social.agreed("gift")
c.social.answer("gift", "guest", "decline")
assert c.legacies.remaining("rain") == 1
assert not c.legacies.glimpses("rain", "guest")
```

If both people agree, the guest may acquire an exquisitely exact impression whose last bend is physically impossible. A new body or apparatus could change the question later. The guest may be more interested in telling the dancer what the experience was like.

```python
from living_wuxia.borrowed_elbow import borrowed_elbow, receive

c = borrowed_elbow()
c.social.answer("gift", "guest", "accept")
receive(c)
assert c.legacies.remaining("rain") == 0
assert c.legacies.understood("rain", "guest") == {"lift"}
assert c.martial.assess("guest", "wing").missing_traits == ("seven hinges",)
assert c.martial.mastery("guest", "wing") is None
```

One witness asks to try the sleeve next. It is empty. A second witness asks the guest to describe the dream in a poem. A third wants to rent the theatre and hang six short sleeves from a cord. All three can bring something valuable to the farewell.

## The workshop that chooses its pupil

Open `--explore tortoise`. May holds the sign. A customer holds a claim for three wheel rims. Auntie Nine has spent years keeping several temperatures alive on one shell. She would like to see the marsh flowers before the end of the week.

```python
from living_wuxia.walking_forge import walking_forge

c = walking_forge()
assert c.households.holder("shop", "sign") == "cousin"
assert c.households.claim("rims").remaining == 3
assert not c.companions.response("ride").allows
assert not c.legacies.admitted("heat", "cousin", "rim")
```

If May takes down the harness, a question about the heat could invite a much smaller offer. Resolve the new request from Nine's interests and her view of this particular person. The demonstration below is one possible agreement. The teacher can decline tomorrow.

```python
from living_wuxia.walking_forge import walking_forge, lesson

c = walking_forge()
c.companions.contact("tap", "teacher", "cousin", "show one rim", allows=True,
                     signal="A shell plate lifts beneath May's palm.", sense="touch",
                     motive="Nine wants company.", way_out="The mud track remains clear.")
assert lesson(c).lesson.mode == "observed"
assert c.legacies.understood("heat", "cousin") == {"rim"}
assert not c.legacies.admitted("heat", "cousin", "rim")
assert c.households.claim("rims").remaining == 3
```

A lesson can also be postponed for a day in the marsh. If May must stay with the cart, Nine can leave on her own. Her name follows her to the mud. The family sign can stay on the green.

```python
from living_wuxia.walking_forge import walking_forge

c = walking_forge()
trip = c.atlas.plan("green", "mud", actor="teacher")
c.atlas.travel("teacher", trip.legs[0])
assert c.legacies.place("heat") == "mud"
assert c.atlas.position("cousin") == "green"
assert c.legacies.get("heat").place == "green"
```

## XV.11 · A print goes home

In `print` the prospective buyer has permission to read the margin before paying. The second hand used an ink that disappears in water. A severe shower might erase the only remaining instructions for setting movable type aboard a swaying boat. Let the buyer choose how to carry it. A waterproof wrapper is a sensible solution.

```python
from living_wuxia.last_print import last_print, sell

c = last_print()
c.legacies.study("ink", "buyer", "margin", sense="sight", observation="Two dots and a boat.")
sell(c)
assert c.households.claim("share").remaining == 15
assert c.markets.balance("press") == 30
assert c.markets.ware("leaf").holder == "buyer"
assert not c.legacies.admitted("ink", "buyer", "method")
c.markets.pay_claim("share", 15, "The finder signs beside the vinegar stain.")
assert c.markets.balance("press") == 15
assert c.markets.balance("finder") == 15
```

On a different day the buyer arrives at the quay with the print soaked through. The two dots in the margin look like the mooring posts alongside the book boat. A remembered observation can gain meaning after the original has been ruined.

```python
from living_wuxia.last_print import last_print, sell

c = last_print()
c.legacies.study("ink", "buyer", "margin", sense="sight", observation="Two dots and a boat.")
sell(c)
c.atlas.travel("buyer", c.atlas.plan("shop", "quay", actor="buyer").legs[0])
c.markets.carry("leaf", "buyer", "Tucked in a wet jacket.")
c.markets.mend("leaf", "buyer", "Blank margin", "The second ink bleeds through.")
c.legacies.lose("ink", "margin", reason="The rain takes the two dots.")
c.legacies.reflect("ink", "buyer", 0, reason="The mooring posts match.",
                   meaning="Tie both corners of the case before setting the first letter.")
assert c.legacies.place("ink") == "quay"
assert c.legacies.understood("ink", "buyer") == {"margin"}
assert not c.legacies.loss("ink", "method")
```

If the buyer makes a rubbing before the rain, give that copy its own physical history. Let a child treasure the paper for the boat drawn in the corner. A reader could send one interpretation by letter, a second could sell a teaching, and a third could remain silent about the printer's mistake. The family still has to find someone who knows where the old block went.
