# Package XXXIV · Can you still hold the sword?

A fisher's apprentice can lash a damaged wrist to an oar. A bell founder can recast it. A spirit sword master may have no use for a grip at all. Establish what the chosen move needs before resolving it. Use the same wound throughout, from the first loss of function to rehabilitation.

## When contact matters

In new encounters, a penetrating blow can aggravate **one** existing injury in addition to causing its own damage. The most damaged common layer at the affected site takes three extra points of loss. On a tie, the newest matching injury takes the strain. A physical injury reaching 12 points this way can disable its grip or the support needed to step and balance. Four grazes against a single wrist can therefore impair that hand. The same four grazes on unrelated sites still contribute to the body's overall condition.

A right forearm injury can be disturbed by a blow described as striking the right arm. A right shoulder and a right wrist remain distinct. Hyphens, underscores and case are normalised. Reuse precise site names for unusual bodies and higher supports. A blow to a left wing should never be recorded as damage to both wings. Read the active injury and the actual losses with `c.endurance.active(body)` and `c.integrity.losses(body, incident)`. The exchange report describes what the new blow did. The integrity reading also includes everything it aggravated.

A missed, harmless or fully absorbed hit leaves the wound alone. Real damage to an overlapping site during a paid pulse invalidates that pulse even if the new injury has since healed. Old pulses retain their original matching rules when replayed.

## Three repair choices

| Mode for `c.regeneration.begin` or `quote` | Usual time and cost per pulse | What it accomplishes |
| --- | --- | --- |
| `stabilise` | Quarter | Protects the existing wound from one aggravation. New blows can still hurt and interrupt healing. Leaves restrictions and hostile effects in place. |
| `functional` | Half | Returns a local grip or footing if a half-strength pulse brings the physical loss to 12 or lower. Other injuries and deeper losses still count. Cannot regrow a missing limb. |
| `complete` | Full | Repairs the nominated layers within the method's limits. Repeat as necessary. Defaults to physical integrity and vitality. |

Realm I spends stamina. From II onwards a body with measured qi pays the usual defensive price or signature price for deep repair, adjusted by the mode. A registered method retains its own minimum duration, actual charges and healing ceiling. Reconstruction still needs its prescribed function. Faster local time advances the pulse on the patient's clock. Normal ailments can improve quickly at high realms while a damaged anchor still needs a compatible method.

For example, after resolving a penetrating blow in an encounter called `"pier"`:

```python
hit = c.combat.get("pier").history[-1].impact
body, wound = hit.body, hit.injury
offer = c.regeneration.quote(body, wound, mode="functional")
pulse = c.regeneration.begin("splint", body, wound, mode="functional",
                             evidence="Bind the damaged wrist inside its scabbard")
```

Offer the player the choice before committing. If the quote fails, look for lost support or a wound requiring more treatment first. Use the ordinary encounter clock while work proceeds. At the due turning, call `c.regeneration.finish("splint", evidence="Grip tested")`. If the pulse lost its support, call `c.regeneration.interrupt("splint", reason="The cut reopened")` and reassess. Spent energy stays spent. Never charge again for a completed stretch of time.

## Force the next action

When one existing, noncritical limb injury prevents a decisive move, the keeper can offer a riskier choice in place of repair.

```python
c.regeneration.force("pier", body, wound, use="right grip",
                     evidence="Reinforce the wrist for one desperate parry")
```

The cost is two stamina at I or one defensive release at II–XXX. Authority for an upper-realm encounter must still be established. The exception applies only to the affected grip or footing in this fight. It cannot replace missing anatomy, overcome a separate injury blocking the same function or restore the ability to fight through cumulative collapse. The next active attempt consumes the preparation. Loading that limb aggravates the injury even on a miss. A stabilised wound can absorb this aggravation. Previews and passive responses leave it available. If the wound or body changes, reassess before attempting the move.

## Hostile intent and counterplay

Register the property on a measured attack in advance. A technique can leave an obstruction only when it produces an actual injury involving a named layer.

```python
c.regeneration.disruptive("winter-cut", layers=("physical", "meridians"),
                          counter="thaw", evidence="Frost remains inside the cut")
```

Here a restorative art keyed `thaw`, a healing art carrying the demonstrated `thaw` function, or an available regenerative gift expressing `thaw` can clear the frost with a successful repair. The obstruction applies to that incident, including ordinary clinical treatment. A paid stabilisation can still buy time. A failed or interrupted cure leaves the frost in place. Permanent requirements, such as the ability to regrow a severed arm, remain independent.

Use `c.regeneration.brief(body)` privately. The keeper might see the counter while the player sees only ice reforming at the edge of a wound. Describe the evidence a practitioner can recognise and allow investigation or help from an ally.
