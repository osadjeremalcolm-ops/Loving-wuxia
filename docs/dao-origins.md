# Package XXXVI · A path before the first scene

A sword escort and a physician both know how to free a passenger pinned beneath a wagon. The escort knows when to cut the loaded axle. The physician knows which edge of the wound is still alive. Ask what each would examine before drawing a blade.

## Give the keeper a starting point

`python3 -m living_wuxia --dao 11` shows the usual range of understanding and Intent for Domain Formation and one possible expression. Ranks 0 through 30 work. `--dao ladder` still opens the [Soft Ladder lesson](phase-09.md).

An ordinary [world opening](universal-character-creation.md) can include a personal interpretation for the player, a contact, a relative, or the instructor of a clan or sect. The singular field `dao` on the character still describes potential. The plural `daos` describes actual prior discoveries.

- When `daos` is omitted, an independent practice or seclusion career from Foundation Establishment onward draws one primary interpretation. The generator considers the person's method, occupation and demonstrated history. An inherited structure alone conveys no comprehension. A newly transmigrated player starts without an inferred path.
- `"daos": []` leaves that history open. `"daos": [{"generate": true}]` asks for a specific prior insight even for a mortal. This uses a separate draw keyed by seed and person. The generated path key is `origin/dao` for the player or the person's key followed by `/dao` for anyone else.
- Give a list of personal records for exceptional histories, including prior-life memories that the character actually retained. Define an interpretation once with `dao`. Later records can reference its path key alone. Entry order is player, relatives, instructors and contacts. Each person still needs their own evidence.
- On a clan or a sect, `daos` belongs to the instructor. On a family, put it on each relevant row in `family.members`. A school with a lone founder uses the player's own record.

For an editable proposal, `living_wuxia.dao_origins.draw(seed, person, rank, occupation=..., method=..., evidence=...)` returns a record suitable for the list. Review the observation and replace it if it does not fit the life. The proposed authority concerns this path alone. A live [law](dao-world.md) still needs its own source, reach and support.

## Give two people different command of one sword art

An escort school teaches a law of protective separation. One escort has studied it for centuries. The other learned the form yesterday.

```python
from living_wuxia import Chronicle, start_world, verify_campaign

gate = {
    "path": "gate",
    "dao": {
        "name": "The Escort Blade",
        "principle": "One blade can leave a retreat open while closing pursuit.",
        "practice": "Parry around a moving passenger.",
        "source": "A winter convoy over the red ridge.",
        "limit": "A second route around the escort may still be open."
    },
    "families": ["martial", "conceptual"], "forms": ["personal"],
    "stage": 6, "degree": 3, "intent": 5, "authority": 4,
    "heart": 2, "conviction": "The last passenger deserves the same guard as the first.",
    "evidence": "The escort kept both lanes apart even when the ridge road collapsed."
}
stroke = {
    "ability": {
        "name": "Separate the Gate", "origin": "West watch", "action": "strike",
        "subject": "A pursuing spear", "effect": "Part the shaft", "burden": "One breath",
        "continuance": "One cut", "resistance": "Step away", "growth": "A second direction",
        "path": "gate"
    },
    "dao": {"stage": 5, "intent": 4},
    "energy": {"tier": "signature"}, "combat": {"kind": "slash"},
    "evidence": "The watch taught the cut at the gate."
}
c = start_world(seed=12, blueprint={
    "age": 600, "rank": 11, "people": "human", "profession": "convoy escort",
    "history": "Only the passengers passed through the gate.",
    "functions": ["hold a sheltered road"], "daos": [gate], "arts": [stroke],
    "contacts": [{
        "name": "Yi", "role": "companion", "age": 600, "rank": 11,
        "history": "Hired for this convoy.", "view": "Still learning the route.",
        "daos": [{"path": "gate", "stage": 3, "intent": 2,
                  "evidence": "Yi held the line against a slow wooden spear."}],
        "arts": [stroke]
    }]
})
assert c.arts.assess("origin/art/0", "player").possible
assert c.energy.price("player", "origin/art/0").total == 12_300_000_000
assert not c.arts.assess("contact/0/art/0", "contact/0").possible
print(c.panels.render("cultivation"))
print(c.continuity.keeper(cast=("contact/0",)).render())  # Private
verify_campaign(Chronicle.loads(c.dumps()).dumps())
```

The keeper can also give the player an acquired feature in `gate["properties"]` before starting the campaign. Each item takes the named fields of `c.dao.develop`, including its own evidence. For example a learned eye can contribute only to the appropriate stroke.

```python
gate["properties"] = [{
    "name": "Copper Eyes", "kind": "embodiment", "degree": 2,
    "effect": "Distinguish metal hidden in a sleeve.", "sense": "metal",
    "art": "origin/art/0", "strike": 1,
    "evidence": "The escort picked out the sheathed knife among six wooden decoys."
}]
stroke["dao"]["minimums"] = [["Copper Eyes", 2]]
```

The feature is checked after the person's repertoire exists. If the eyes lose their function, the stroke now lacks a requirement. Establish sustained manifestations in play on their actual paid workings.

For a combined form, include both interpretations on the same practitioner. To record that the incoming tide carries the blade, give the gate record `"relations": [{"other":"tide","kind":"resonance","context":"ferry","evidence":"The returning wave lifted the blade."}]`. Put `"partner":"tide","context":"ferry"` in the stroke's `dao` options. This supports the ferry application. A different use on dry ground needs its own justification.

## Keep private discoveries private

A native or reincarnated player normally recognises their entered paths. Set `visible` to false on any path to withhold it. Explicit paths for transmigrators start hidden unless marked visible. NPC records remain in the private cast briefing.

The cultivation panel shows only the acknowledged name and grades. A later change stays private until the keeper calls `c.dao.disclose("player", "gate", evidence="The bell master confirmed the new grade.")` and records the next scene pause. A pursuit, weakness, conviction, heart demon or undiscovered property belongs in the keeper briefing or the character's own testimony when appropriate.
