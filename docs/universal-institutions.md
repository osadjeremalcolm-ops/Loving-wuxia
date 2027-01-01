# Clans, sects and old grounds in a world origin

Ask what the player wants to claim at the first moment. Leave other fields out for the linked draw. For a boy born into a cultivation clan, a keeper can start with this entire blueprint.

```json
{"age": 15, "gender": "Male", "clan": {"kind": "cultivation"}}
```

His household may have little influence in the clan. His instructor knows one branch's practice. The family register gives him a place in it. Whether anyone will support his ambitions is a question for play.

## Existing institutions

| Field | Meaning |
|---|---|
| `clan.kind` | `cultivation`, `mundane` or `none`. A mundane branch teaches a conventional art. |
| `sect.kind` | `disciple`, `founder` or `none`. Use `disciple` for a seat in an existing school, even when overriding the role. |
| `name`, `history`, `support` | Public name, branch history known to the instructor and basis for the institution's finances. |
| `members` | Total on an existing roll, at least two including the player and the instructor. The rest form regional groups. |
| `clan.relatives` | Optional list of active household roles to include in that total, such as `["parent", "sibling-1"]`. Supply those people in the family and use `[]` to reserve no seats. By default the first living birth parent joins the roll when space permits. The clan recognises recorded parentage even after death. |
| `treasury` | Nonnegative copper in the institution's own account. |
| `teacher`, `rank` | Instructor name and present realm. Use 0 for a mundane branch, 1–30 for a cultivation clan or 0–30 for a school. `teacher_age` and [career](cultivation-history.md) can establish the instructor’s own history. |
| `role`, `duty`, `powers` | Title, obligation and list of actions the player can authorise. By default a clan member may consult the birth register and a disciple has no administrative powers. An explicit list replaces that default. |
| `access` | `closed`, `outer` (default) or `full`. The manual remains at home. |
| `art` | A title for a drawn drill, or an entire martial art with its own purpose, exercise, evidence and limitations. |

Supplying details without a kind selects a cultivation clan or an existing sect. An empty object leaves the choice open. A `none` object takes no further fields. The draw uses scenario odds. A noble or practitioner has a 30% chance of a cultivation clan, others 8%. A further 20% of each pool has a mundane branch. A practitioner or someone from a sect household aged twelve or more has a one in four chance of an existing school post. Becoming a founder takes an explicit choice. These are adjustable premises for a campaign, separate from the planetary census.

```json
{
  "clan": {
    "name": "Snow Needle Clan",
    "history": "A quarrel over the river toll drove this branch inland.",
    "members": 2400, "support": "Three surviving weaving shops.", "treasury": 12,
    "access": "closed"
  },
  "sect": {
    "kind": "disciple", "name": "Hall of Quiet Thunder",
    "teacher": "Jin Shou", "rank": 3,
    "role": "Keeper of damaged instruments",
    "duty": "Return the cracked bell before the autumn procession.",
    "access": "outer",
    "art": {
      "name": "Second Echo",
      "purpose": "Identify a hidden fault in a casting.",
      "force": "Let a hanging striker fall under its own weight.",
      "movement": "Catch the striker before it rebounds.",
      "drill": "Find the split among five covered bells.",
      "strength": "The same bell is identified after the covers are exchanged.",
      "limitation": "A second sound can mask the echo.",
      "senses": ["hearing"]
    }
  }
}
```

For the keeper, `birth-clan` and `sect` are the institution keys. Each has a local `/teacher`, `/manual` and `/form`. The regional roll counts each named holder once. Relatives have their own household records. A school takes precedence over a clan for `c.organisations.primary("player")` while both memberships remain in force. Disclosing a role to the player requires opening evidence. The instructor's private accounts and the treasury stay off the personal record.

For a player asking to open the outer leaf at home, check access, establish the sense and describe what they could actually observe. A reading is an exposure. Interpretation and mastery remain separate decisions.

```python
c.legacies.study("sect/manual", "player", "outer leaf", sense="sight",
                 observation="The striker hangs a thumb's width above the rim.")
c.scenes.pause("player", "A thin line of daylight shows between the striker and the rim.",
               location=c.atlas.place("home").name, awaiting="What do you do?")
```

## A school with one founder

```json
{
  "age": 21, "gender": "Male", "arrival": "transmigrated",
  "sect": {
    "kind": "founder", "name": "Missing Note Sect", "members": 0,
    "grounds": "ruined", "previous": "Five Strings Sect",
    "trace": "Somebody has replaced the strings on the broken zither."
  }
}
```

Founders start at `beyond`. For this new charter, `members` counts other people and must be zero. The register has one name. The council grants use of the outer court. An old sign conveys no right to the previous sect's holdings or teachings. The keeper can investigate the trace through ordinary play and decide who left it. Choose `grounds: "open"` for empty practice ground without a former charter, trace or repair project. Ruins are the default.

Inspect `c.surveys.history("beyond")` and the claim `founding/ground`. For ruins, `living_wuxia.ruined_grounds.begin_repair(c, stage, by="player")` checks current authority and permission before the works system commits resources. Resolve time and inspection through `c.districts`. The first invitation uses `founding/intake` and has no supported places at entry. A prospective disciple needs provision and consent. The founder can also leave both opportunities untouched.
