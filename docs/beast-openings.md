# A first life in the wild

In the willow shallows the water presses gently against your flank. Then every small ripple stops at once. You can wait, dive for cover, or follow the disturbance.

## Start as an ordinary carp

Use the existing world blueprint. The player is the animal. No keeper, party, spoken language, guild, human family, starter kit or purse comes with the wild opening. The nearest district still has inhabitants, food stocks, roads and a history. A district record gives its author no claim on the animal.

```python
from living_wuxia import start_world

c = start_world(seed=82, blueprint={"people": "carp", "age": 0, "name": "Little Reed"})
print(c.scenes.resume().render())
assert c.atlas.position("player") == "beyond"
assert c.progression.get("player").rank == 0
assert c.instinct.profile("player").native.pool == "stamina"
```

If the player chooses to hold position in the eddy, the keeper can resolve that work once the local time has passed. Check for decisions and interruptions during longer intervals.

```python
c.advance(3)
c.instinct.practise("first", "player", "movement", minutes=3, quality=3, cost=1,
                   faculty="swim", evidence="Held position in the eddy.")
c.scenes.pause("player", "The willow shifts.", location="The shallows",
               awaiting="What do you do?")
```

This records practice. A lasting adaptation, a new life stage and an actual realm crossing each have their own evidence. The carp can reach any of the thirty realms in its native form.

## Choose a life

| Blueprint | Opening |
| --- | --- |
| `{"people":"wolf"}` | A wild wolf on a ridge with scent, hearing, sight and touch. |
| `{"people":"carp"}` | An untrained river carp in the shallows. Specify training or rank for an experienced life. |
| `{"people":"crane","spirit_beast":{"mode":"wild"}}` | An independent marsh crane. Also available for fox and eel. |
| `{"people":"crane"}` | A High Nest crane in the existing district draw with a matching beast record. Fox and eel have the same option. |
| `{"people":"fox","spirit_beast":{"mode":"none"}}` | A speaking fox with only the established resident records. |
| `{"people":"fox","spirit_beast":{"mode":"resident","native":{}}}` | A resident with individual native practice enabled and normal access to household and institution choices. |

Use `spirit_beast` for the life of the creature. The pre-existing `beast` field remains an aptitude. The normal world map and the optional `arrival` settings for reincarnation or transmigration apply to these starts. Only a chosen language permits an authored line of speech from a present speaker of that language. Supply a gesture, scent or movement as a scene moment instead. A creature can make its own decisions without speaking.

## A keeper-authored species

```python
from living_wuxia import WorldDraft

draft = WorldDraft(choices={
    "people": "mist-deer", "name": "Fan", "age": 2380, "rank": 11,
    "location": {"beyond": "The moving grove", "biome": "forest"},
    "body": {"senses": ["mist pressure"], "needs": ["night dew"]},
    "spirit_beast": {
        "species": "Mist deer", "maturity": "Third antlers", "habitat": "Cloud forest",
        "history": "Strayed beyond a bank of fog.", "intelligence": "Maps returns",
        "aim": "Rejoin the summer herd", "fear": "Still air",
        "core": "Frost knot", "bloodline": "Veiled ancestor",
        "centre": "antler", "point": "hoof", "territory": ["beyond"],
        "native": {"organ": "antler", "diet": ["Mist plum"], "digestion": 30}
    },
    "history": "Held the mist around the fawns through a hostile wind.",
    "functions": ["shelter herd"],
    "cultivation": {"path": "Returning fog", "stage": "late", "aptitude": 125,
                    "evidence": "Recovered the boundary during the gale."},
    "scene": {"moment": "A narrow lane of dry air cuts the mist in two."}
}).fill(seed="summer")
print(draft.preview())
c = draft.start()
assert c.beasts.get("player").species == "mist-deer"
assert c.instinct.profile("player").native.organ == "antler"
assert c.cultivation.get("player").stage == "late"
```

The species key is local to this campaign. A new species can describe its own nourishment, perception, movement, rest, renewal, learning, qi, instincts and habitat. Name actual body senses, needs, conditions, traits, pace, travel tags and familiarity through `body`. A description alone never teaches a sense, activates a gift or unlocks a travel tag. Use actual place keys for territory. Choose the opening site from `home`, `market` or `beyond`. The wild default is `beyond`.

The nested history describes the individual life. The top-level history and functions describe retained cultivation. Maturity, intelligence and ability to speak are independent. A core or bloodline name records provenance. Use a native organ, paid art, gift or measured energy profile to establish its working powers. The keeper can keep lineage, fears and potential private until someone learns them.

## Energy and practice

Wild players enter native practice immediately. Body age includes years before the opening. Active play starts with no banked training minutes. Before Meridian Opening the default organ spends stamina. From II it uses the established qi reserve, with intake per local minute and a per-release outlet. Unless the keeper specifies an intake or outlet, the native qi limits track the living reserve. A measured fixed limit remains until reassessed. Use `spirit_beast.native` to select the organ, pool, intake, outlet, diet, digestion, upkeep, required traits or expressions, seat or growth setting. Reassess the organ when changing from a stamina route to qi.

With no explicit stage, wild rank zero starts Early. Wild I through XXX start Middle to preserve reference capacities. For wild and ordinary openings alike, the optional `cultivation` object accepts a path, stage and evidence plus integer refinement, achievement, integration and aptitude. The latter is a percentage from 80 to 200. Keep existing save histories as recorded. A later assessment in a continuing campaign belongs to the keeper.

See [world creation](universal-character-creation.md) for places, retained gifts and exact earlier lives. [The opening tests](../tests/test_beast_origins.py) exercise all thirty ranks, an actual natural crossing, the first three minutes of a carp's practice and save replay.
