# Phase IV · Culture, religion, relationships and everyday life

The [reviewed chapter](../rules/phase-04.txt) gives all sixteen sections in full. These examples are keeper tools. Each block starts a fresh optional scene. A command can also leave you a private journal at the decision point.

```sh
mkdir -p saves
python3 -m living_wuxia --culture painting --save saves/paper.json
```

Load an existing journal with `Chronicle.loads(path.read_text(encoding="utf-8"))` for a Python `Path`. Use the game views and a character's accounts for narration. The file itself contains everything that the keeper knows.

## A chair by the flue

The [Little Summer](../living_wuxia/summer.py) opens at 18:00 on market day six. The house rents a warm floor above the oven. A brush rattles in the flue. The traveller can leave a message for the silversmith, walk to the harbour or take an empty chair in a cold room if Nan offers it.

```python
from living_wuxia.summer import little_summer

c = little_summer()
assert not c.services.quote("display").possible
assert c.calendar.next("clasps").start - c.reading("coast") == 1440
assert c.atlas.plan("summer", "shop", actor="guest").arrival == 8290

# One possible intervention. The keeper resolves the wind technique.
c.advance(5)
c.calendar.finish("cleaning", reason="The wind carried the soot out in one sweep")
assert c.services.quote("floor").blocked_by == ("cold",)
assert c.atlas.position("diao") == "shop"

# Even the next scheduled opening is only an expectation.
c.advance(1435)
display = c.services.quote("display")
assert display.scheduled and not display.attending
```

The example uses a six-day market round. Diao displays on the first and fourth evenings from 18:00 to 21:00. The reading class runs on the second evening from 18:00 to 20:00. The family cleans on the sixth evening from 18:00 to 21:00. Here the floor normally stays cold until 05:00. The two-copper table, ten-minute walk and 365-day anniversary interval are illustrative. If the fire is relit early, wait for actual warmth before ending the cold interval.

A `Routine` uses local start, duration and optional period in minutes. The opening instant counts and the closing instant does not. `next` includes a current occurrence. Cancel a single upcoming start with `cancel`, shorten an active occurrence with `finish` or change later starts with `revise`. Advance the chronicle separately. Use observed conditions for irregular events such as the first hatch of the year.

A `Service` can require a named provider, any one of several opening windows, an amount of capacity and the absence of blocking conditions. A present provider needs a focused body at the venue. The quote neither reserves stock nor spends money. For unusual bodies, assess what the actual food supplies. A simple meal carries no implicit cultivation gain.

## People who know each other

```python
from living_wuxia.summer import little_summer

c = little_summer()
c.culture.introduce("guest", "nan", "home", "Little Brush", source="Auntie", permitted=False)
assert c.culture.addresses("guest", "nan", "home")[-1].permitted is False
assert not c.culture.addresses("reader", "nan", "home")
assert not c.calendar.known("guest", "anniversary")
c.calendar.remember("guest", "anniversary", 10560, source="Nan",
                    note="I like to spend that first hour drawing alone.")
assert c.calendar.known("guest", "anniversary")[0].source == "Nan"
```

Use a neutral key for a private date or subject. An account can carry a mistaken date. An altered schedule never edits what a person remembers. Record multiple birthdays, adoptions or awakenings separately. The character decides whether to send congratulations and may have no practical way to do it.

| Situation | What to keep distinct |
|---|---|
| A rented loft or an old clan hall | Register the household with `people.add_community`. Use `culture.assign` for keys, rent, labour, care and the memorial shelf. `people.residents` and `people.present` answer different questions. |
| A child trying a potter's lesson | Record the demonstration through `culture.learn` or `tell`. Revise familiar skills or a practice only after learning is established. Curiosity spends no automatic skill roll. |
| A style of dress spreads | Use `culture.record` with a source for each local fashion, law or preference. Use a fresh key in a new community. Describe the performance or trade that carried it. |
| A form changes | Apply the actual effects with `people.change_form`. The transformation does not change somebody else's opinion or establish attraction. |
| A death or return | Set the established state of the person, inform actual witnesses and record transfers of care or work. A memorial entry can remain when a person returns. Physical survival follows the campaign's established laws. |

## A confidence at the workbench

The keeper has Nan's request and Diao's interpretation. No outsider has heard either. The following is one possibility after a customer visits the shop.

```python
from living_wuxia.summer import little_summer

c = little_summer()
s = c.social
trip = c.atlas.plan("summer", "shop", actor="customer")
c.atlas.travel("customer", trip.legs[0])
seen = s.observe("sketch", "customer", "An open shutter", "A clasp in Master Yan's style.",
                 inference="Nan has gone back to her teacher.")
assert s.first_outside("sketch").observer == "customer"
s.relay("sketch", "customer", "master", "Your pupil is back.",
        source="A note from Min", previous=seen)
assert c.known("master", "sketch")[0].statement == "Your pupil is back."
assert not c.known("guest", "sketch")

# Resolve the work, apology and trust on their own evidence.
c.establish("fit", "The clasp closes around two layers of felt.")
c.establish("curtain", "A curtain now hangs over the workbench.")
s.record("nan", "diao", "drawings", "No unfinished drawings for now",
         reason="The customer recognised my hand")
s.record("nan", "diao", "games", "Save him a seat again",
         reason="He apologised over tea", initiated_by="diao")
assert s.standing("nan", "diao")["drawings"] == "No unfinished drawings for now"
```

The original request is entry zero. A retelling cites an entry the speaker received or their own original request. A correction is another dated disclosure. The keeper can follow `trace` and each `previous` index back to the source. The listener hears only the supplied statement. An authorised circle grants no automatic knowledge. A separation with shared memories can itself carry information outside that circle. A copied name carries its context, while permission to use it remains personal.

## Faith, family and individual answers

```python
from living_wuxia.empty_oar import empty_oar

c = empty_oar()
assert c.culture.rite("dawn").missing == ("oil",)
assert c.services.quote("noodles", 4).total == 12
assert c.culture.circle("oar", "blanket room key") == {"mei"}
assert not c.social.answers("watch")
c.social.answer("watch", "lu", "accept")
assert not c.social.agreed("watch")
assert c.known("guest", "bank")[0].statement == "There is a bowl and an unlit lamp."
```

The [Empty Oar](../living_wuxia/empty_oar.py) records the public teaching, two private views, an observed ritual and an established cause independently. A rite keeps the custom as it was on that morning. Its material list identifies missing items. Neither a full list nor an empty one proves divine intervention.

For a proposed household, commission or adult partnership, write the exact terms and known consequences before asking for answers. Include every person whose assent matters, even the proposer if applicable. `accept`, `decline`, `undecided` and `withdraw` preserve individual choices. A change in terms needs a fresh proposal. `agreed` describes the latest recorded replies only. It cannot compel consent, create a legal union, trigger a supernatural oath or make a decision for a player. Record actual recognition and consequences separately. Keep young friendships age-appropriate.

## Three games for conversation

### Boat, Market, Rain

```python
from living_wuxia import Chronicle
from living_wuxia.summer import little_summer

c = little_summer()
opening = c.games.start_beans("cups", "guest", "father")
# The keeper commits Old Luo's move before hearing the guest's choice.
assert c.games.choose("cups", "father", "boat", 1) == opening
c = Chronicle.loads(c.dumps())
assert not c.games.beans("cups").reveals
round_one = c.games.choose("cups", "guest", "rain", 2)
assert round_one.scores == (3, 0)
assert round_one.unused == (4, 5)
```

Boat beats market, market beats rain and rain beats boat. Choose one or two beans under each cup. The winner scores both stakes. Equal signs score each person's own stake. After three rounds unused beans count once. Tied players share the win. Show the scorecard, never the private journal. Choose opponents' moves from their habits and observations.

### The Seven Eaves

```python
from living_wuxia.summer import little_summer

g = little_summer().games
g.start_eaves("roofs", ("guest", "reader", "nan", "customer"), "reader")
g.call("roofs", "reader", 2)
g.call("roofs", "reader", 5)
race = g.finish("roofs", last=("nan",), errors=("customer", "guest"))
assert race.callers == ("customer", "guest")
assert race.runners == ("reader", "nan")
```

The second roof completes the call. Resolve footing, timing and the route home before entering the result. Errors take precedence. When two callers would leave fewer than two runners, or runners tie for last without an error, supply the actual lot result. Nobody is eliminated.

### Painting the Part That Went Missing

```python
from living_wuxia.summer import little_summer

c = little_summer()
f = c.folds
f.start("sheet", "summer", "The harbour", ("nan", "guest"), teller="father")
f.draw("sheet", "nan", "A bell", ("a short hook", "a thick blue curl"))
assert f.view("sheet").drawings == ()
f.draw("sheet", "guest", "A donkey's ears", ("two tufts", "one loop"))
f.draw("sheet", "nan", "An anchor", ("a thin chain", "a black arc"))
f.draw("sheet", "guest", "A sleeve caught on a nail")
assert len(f.view("sheet").drawings) == 4
f.tell("sheet", "father", "The donkey borrowed the harbour and forgot to bring it back.")
f.tell("sheet", "nan", "The bell is calling for help. The harbour is walking away.")
assert f.vote("sheet", {"father": 2, "nan": 2}) is None
assert f.view("sheet").house_until == c.reading("coast") + 7 * 1440
```

Show only `view` during play. Ask what a player wants to draw, or how they want to participate. Resolve the execution before recording the strokes. A new painter sees the two exposed ends. Four turns open the sheet. A tie leaves it at the house for seven local days and other guests may offer stories. The keeper supplies the audience's actual votes. For enchanted ink, set `moving_minutes` at the start and record observed changes through `move_ink` while the ink is active. The original drawings remain recoverable.
