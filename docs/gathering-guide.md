# The day nobody sent for us

A thousand-year-old swordsman comes to the Wash Court for the first time since his retirement. His favourite opponent has moved to the other side of the river. Her daughter, who seems to have inherited her habit of sucking her teeth, offers him a throw at a copper button. He misses.

The daughter measures the distance with her foot. “My mother said you'd do that.”

Read [Phase XV](../rules/phase-15.txt), especially XV.9–10 and XV.15. Use these pages when the thing somebody wants to do is the whole reason they came. Keep the private causes for the keeper. Each example starts independently.

## A sleeve against the sun

Open `python3 -m living_wuxia --explore sleeves`. Ninth Aunt has offered the guest a wager. The sheets on the line are heavy. Getting them down without dragging the corners through the mud takes two people. The drummer has already agreed to help whoever loses.

The players stand at opposite marks inside a painted circle. Two buttons lie a pace apart. A side has three cloth rings of one colour. Each of three beats gives both sides a throw. Leave the rings on the ground. At the last beat, score one for each ring still around a button. Collect them and play again. Three rounds decide the match. The number of the copper button never changes its value.

Let a guest ask what happens if a ring lands on a rival's wrist, who calls fouls or how far up a sleeve a ring may travel. Ninth Aunt has had thirty years to think about those questions. Every lane has at least one player whose entire technique revolves around a disputed answer.

### Call the first beat

The drummer points to the button nearest his toes. Ninth Aunt can see the guest watching him. Decide where she means to put the ring before resolving who can react to whom. The keeper supplies the actual landing of each throw. Use zero for a miss, one for the near button and two for the far one. Retain those two numbers for both players throughout a round.

```python
from living_wuxia.gatherings import Cast
from living_wuxia.flying_sleeves import flying_sleeves

c = flying_sleeves()
g = c.gatherings
opening = g.beat("wash", Cast("guest"), Cast("rival", 1))
assert opening.rings == ((0, 1),)
assert opening.scores == (0, 0)
second = g.beat("wash", Cast("guest", 1, slide=1), Cast("rival", 2))
assert second.rings == ((0, 0), (1, 2))
third = g.beat("wash", Cast("guest", 2), Cast("rival", 1, outside=True))
assert third.rounds == ((2, 1),)
assert not third.rings
```

On the second beat the guest skims a ring across the dirt. In this version it walks the blue ring off the first button and settles around the copper. `slide=1` identifies the rival's first throw. It can also be the number of the current beat when both rings collide. Each cast can displace one scoring ring. The guest's first miss still lies where it fell. It may matter to a later throw even though it cannot earn a point.

The strip of yellow silk on Aunt's shoe trails over the paint. Does her heel go with it? If her foot really crosses, mark that throw with `outside=True`. Under these house rules a void throw leaves the other rings as they were. In a yard where an errant throw stops the drum, wait to record the replacement beat. The game accepts one resolved pair at a time.

### A laundry dispute

Ninth Aunt can make the next three throws without taking her eyes off the sheets. A sudden gust brings one corner dangerously close to a puddle. Give the player room to catch it, even in the middle of the match.

```python
from living_wuxia import Chronicle
from living_wuxia.gatherings import Cast
from living_wuxia.flying_sleeves import flying_sleeves, skimming_throw

c = flying_sleeves()
skimming_throw(c)
c.advance(4)
c.gatherings.beat("wash", Cast("guest", 1), Cast("rival", 2))
c = Chronicle.loads(c.dumps())
assert c.gatherings.sleeves("wash").rings == ((1, 2),)
for _ in range(5):
    result = c.gatherings.beat("wash", Cast("guest", 1), Cast("rival", 2))
assert result.scores == (8, 7)
assert result.winners == ("guest",)
```

A wager is its own agreement. The guest may refuse it and still play. If they accept, find out whether a friendly offer of help is welcome before folding Aunt's sheets. Someone who can turn a cloud inside out might use that power to dry a sheet while everyone argues about whether it was legal to move a ring with a breeze.

### Shared honours and a single button

On a level score, call `tie` for shared honours. For a decider first establish that every player actually agrees. Remove the second button. Each side gets three casts, still one per beat. If the new round also ends level, ask what the people round the circle want to do. One keeper can resolve a winter tournament in a few exchanges. Another may play the last cast from the perspective of the drummer.

```python
from living_wuxia import Chronicle
from living_wuxia.gatherings import Cast
from living_wuxia.flying_sleeves import flying_sleeves

c = flying_sleeves()
for _ in range(9):
    c.gatherings.beat("wash", Cast("guest", 1), Cast("rival", 2))
alternative = Chronicle.loads(c.dumps())
assert alternative.gatherings.tie("wash").winners == ("guest", "rival")
c.gatherings.tie("wash", decider=True, agreed=("guest", "rival"))
for _ in range(3):
    last = c.gatherings.beat("wash", Cast("guest", 1), Cast("rival"))
assert last.winners == ("guest",)
```

In doubles the partners share their colour's three rings. Perhaps one takes the low throws and the other prefers to cast over a raised umbrella. Choose whether qi is permitted at the start. Permission gives nobody a new art. Resolve any use of a real technique, what it costs and how it interacts with the ground before recording a cast made with it.

```python
from living_wuxia.gatherings import Cast
from living_wuxia.flying_sleeves import flying_sleeves, skimming_throw

c = flying_sleeves()
skimming_throw(c)
for _ in range(6):
    c.gatherings.beat("wash", Cast("guest"), Cast("rival"))
g = c.gatherings
g.start("pairs", "court", ("guest", "tailor"), ("rival", "cousin"), qi=True)
g.beat("pairs", Cast("tailor", 2), Cast("cousin", 2))
second = g.beat("pairs", Cast("guest", 2, slide=1), Cast("rival", 1))
assert second.rings == ((2, 0), (2, 1))
```

## A wedding coat at the gallows

Run `--explore endings`. The executioner is waiting. The tailor has explained that the prince came to sew a coat for his father. The judge insists the executioner ran away to make silk flowers. Madam Wei is studying the coat on the wall of the inn as if she might have business with it.

The prince could have promised a cask to every household that let him stay the night. One brewer's table might finish the tale by sending him to pay his debts. Another might insist that the executioner has already forgiven him and now needs someone to taste the beer. Let the player tell their whole ending. If they go to look at the coat instead, give them the chance to hear somebody else's.

```python
from living_wuxia.borrowed_endings import ask_about_coat, borrowed_endings

c = borrowed_endings()
ask_about_coat(c)
assert c.known("brewer", "embroidery")
assert not c.known("reader", "embroidery")
c.gatherings.perform("tale", "brewer", "A woman unpicks the name. The prince follows the thread.")
assert c.gatherings.programme("tale").support["brewer"] == 0
```

The history of the prince and the history of his most popular ending can both survive in the same town. A widow can object to one detail and still come back for the song. Carry an actual confidence through [the social rules](phase-04.md). The people at the next table heard the performance. What they make of it depends on what they knew beforehand.

### Tomorrow's dinner

The inn takes return requests from seven until nine the following evening. The service uses local readings and accepts one request from each guest present. It preserves a tie if one occurs. The host can offer to split dinner, take names for a further sitting or decide that a second helping of dumplings is cheaper than an argument.

```python
from living_wuxia.borrowed_endings import borrowed_endings

c = borrowed_endings()
g = c.gatherings
g.perform("tale", "brewer", "The prince exchanges his coat for the right to brew in the palace.")
c.advance(1440)
g.request("tale", "reader", "brewer")
g.request("tale", "host", "brewer")
g.request("tale", "widow", "tailor")
assert not g.invited("tale")
c.advance(120)
assert g.invited("tale") == ("brewer",)
assert c.markets.balance("brewer") == 0
```

The invitation says whose dinner was earned. The brewer may be out of town when the request is counted. Have the host send word by an actual route. Let a generous player give the meal away if the house agrees.

## The first boat of next year

In `boats`, a child's boat named Yesterday is round the first corner before the woman who painted its name can sit down. The children have built a channel from discarded tiles. One tile dips just enough to gather water. The youngest builder calls the dip an ocean. Ask which way the player folds the stern.

At sundown, judge the effect of changes to boats, current and course in the fiction. Advance time as the boats travel. Record each crossing on the local clock. A person can go to fetch a towel and come back to find their boat has won.

```python
from living_wuxia.starch_fleet import starch_fleet, long_bend

c = starch_fleet()
result = long_bend(c)
assert result.times == {"plum": 2, "fox": 3, "reed": 5}
assert result.winners == ("plum",)
assert result.last == ("reed",)
c.gatherings.name_boat("light", "reed", "As Soon as I Can")
assert c.gatherings.heat("light").next_name == "As Soon as I Can"
```

A tied finish is possible. If two children come last together, let them choose a name together and have one announce it. The first name recorded stands. When next year comes, recall it in the child's actual company. A boat may already be waiting beneath a floorboard for the sound of its name.

The older water practitioners rebuild the course. Agree how to compensate for differences between a ripple and a whole borrowed river. Here the spectators add time to the result of a practitioner who can lift a standing wave. Decide who might use a weaker technique to win a better handicap and who might want the crowd to see their best even if it costs them first place.

```python
from fractions import Fraction
from living_wuxia.starch_fleet import starch_fleet, long_bend

c = starch_fleet()
long_bend(c)
c.advance(40)
g = c.gatherings
g.launch("deep", "tiles", "The ocean first and the spoon bridge last.",
         ("tide", "river"), handicaps={"tide": Fraction(3, 2), "river": 0})
c.advance(1)
g.finish("deep", "tide", assisted=True)
c.advance(1)
deep = g.finish("deep", "river", assisted=True)
assert deep.winners == ("river",)
assert deep.times["tide"] == Fraction(5, 2)
assert deep.arrivals[0][0] == "tide"
```

The assisted race has its own results. The naming privilege belongs to the children's ordinary heat. A wish written underneath in starch water stays private until someone actually sees or hears what was written.

## The listening hall

In `screen`, White Plum offers a place on next week's bill to the guest who recognises the workshop behind the music. A player who hears the noise of a shuttle in the first bar has made a real discovery. A weaver might identify a damaged tool. A neighbour may recognise the sound for a different reason. For years he fell asleep on the other side of that wall.

```python
from living_wuxia.listening_hall import guess, listening_hall

c = listening_hall()
attempt = guess(c, "Someone has taken the foot off a potter's wheel.",
                recognised=False, judgement="Tu grins and offers a second seat behind the screen.")
assert not attempt.fulfilled
assert not c.known("listener", "workshop")
```

Decide what the host will accept. Let the listener use their own words. An invitation is subject to a choice, and the last answer before the performance matters.

```python
from living_wuxia.listening_hall import WEEK, bring, guess, listening_hall

c = listening_hall()
guess(c, "My mother's loom had that limp.", recognised=True,
      judgement="The weaver lifts the screen and bows.")
assert not c.social.agreed("next")
c.social.answer("next", "listener", "accept")
c.advance(WEEK)
visit = bring(c, "Rice falling through a split measuring cup.")
assert visit.fulfilled
assert len(c.gatherings.history("blue")) == 3
```

This invitation covers the first hour of the next weekly gathering. Another visit could lead to a paying engagement or a request to help take down the silk after the crowd goes home. Decide what the musician values before offering either.

## A teacher who loses

At `yards`, the schools have already shown a display and given an open lesson. One caught a bell without ringing it. The teacher then spent a long time helping a frightened child make the first safe drop from a bench. Which trick will the town remember?

Each courtyard has offered a challenge to a visiting pupil. Read the agreed equipment, withdrawal, rest and contact rules through [Phase V](phase-05.md). Play a serious match through the ordinary challenge service. A visiting pupil can refuse it.

```python
from living_wuxia.three_courts import three_courts

c = three_courts()
c.bouts.answer("mantis", "mantis", "accept")
c.bouts.answer("mantis", "second", "decline")
assert not c.social.agreed(c.bouts.get("mantis").proposal)
assert c.gatherings.programme("lesson").support["mantis"] == 0
```

Use the short continuation only after establishing that both parties accepted and the winner has been resolved. The crowd's invitation depends on its experience of the lesson. At the gate, someone will still want to discuss the missing bell.

```python
from living_wuxia.three_courts import fan, three_courts

c = three_courts()
assert fan(c, "rain", "third").winner == "third"
c.advance(180)
c.gatherings.request("lesson", "pupil", "rain")
c.gatherings.request("lesson", "father", "rain")
c.advance(60)
assert c.gatherings.invited("lesson") == ("rain",)
assert c.bouts.get("rain").winner == "third"
```

## A season with no employer

Open `shadows`. Tao wants to see a coloured shadow and has left room for it at the end of a painted screen. The first red stain moves when the sun moves. A pale cliff above the path throws the light of a red outcrop back into the shade. At the blue wall, a mineral stains only where something interrupts the sun. The same trick that moved the first patch of red leaves the second one behind.

```python
from living_wuxia.coloured_shadows import DAY, coloured_shadows, wall

c = coloured_shadows()
c.advance(30 * DAY)
entry = wall(c)
assert entry.when == 30 * DAY + 153
assert c.atlas.position("painter") == "blue"
assert len(c.gatherings.history("shade")) == 2
```

The keeper can put a whole life into the month spent on one cliff. A bath, a neighbour's wedding and a week of waiting for a cloud to lift may be everything the player wants. A person with less time can take the path the same morning. The third valley has a spring whose caretaker catches the breath between verses in the fold of one palm. She can keep a shadow there while she tells a single story. It vanishes when the story closes or her palm opens.

```python
from living_wuxia.coloured_shadows import DAY, coloured_shadows, sit, wall

c = coloured_shadows()
wall(c)
c.advance(60 * DAY - c.now)
route = c.atlas.plan("blue", "palm", actor="painter")
c.atlas.travel("painter", route.legs[0])
c.advance(90 * DAY - c.now)
sit(c, "How a beetle came to own the spring for one evening.")
assert c.gatherings.history("shade")[-1].fulfilled
assert c.social.standing("host", "painter")["company"] == "Come back in autumn."
assert not c.known("painter", "secret")
```

Tao can put down the brush. If the player asks to learn the art, find out what the host is willing and able to teach, then use the existing learning and capability rules. If they ask for a longer story, let the host think of one.

### A pastime invented at the table

Any person can keep an account of something they chose to do. It may stay a private pleasure, become a profession, survive a long absence or reach a satisfying end in a single afternoon. Use an entry when something deserves remembering. Keep the actual objects in their existing owners' hands. Keep a separate account for each person who sees an event differently.

```python
from living_wuxia.flying_sleeves import flying_sleeves

c = flying_sleeves()
g = c.gatherings
g.record("hems", "guest", "court", purpose="Collect the local ways to mend a hem.",
         activity="Ask Aunt to turn over her sleeve.",
         result="The last stitch is a bird's foot.")
c.advance(30)
g.record("hems", "guest", "court", purpose="Remember who taught Aunt.",
         activity="Sketch the little bird beside her mother's name.",
         result="Aunt asks for a copy for her daughter.", fulfilled=True)
assert g.history("hems")[1].when - g.history("hems")[0].when == 30
```

An entry records how the person understood the afternoon. It creates no commission, payment, technique, reputation or compulsory future errand. Perhaps in twenty years the player will open a neatly mended bundle and recognise the hand that sent it.
