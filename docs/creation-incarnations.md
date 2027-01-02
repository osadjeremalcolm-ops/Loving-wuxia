# VI · Constructs, puppets, clones and artificial life

An order, the hand that carries it and the person who chooses to obey it can have three different histories. The same clay figure can begin as a second body of the potter, run a prepaid watch when its link snaps and one day emerge as a person. That last transition requires the GM to establish a new self. Intelligence alone does not decide personhood.

## One watch at the eastern kiln

This example uses one local unit of material in family one, a Realm III operator or stronger and a free forge rated at least Q3. The craft and the later watch both use the local clock.

```python
from living_wuxia import Body
from living_wuxia.incarnations import Vessel

def kiln_watch(c, artisan, lot, estate):
    design = Vessel("puppet", Body("Clay heron", senses=("sight",)),
                    4, 3, "Watch the sluice", "Glazed reeds",
                    "A red silk tether", "One wax tablet",
                    intelligence=2, duties=("watch",))
    i = c.incarnations
    i.assemble("heron", artisan, design, lot=lot, estate=estate,
               reason="Fire the kiln before the monsoon")
    i.fuel("heron", artisan, 10, reason="Transfer from the potter")
    i.deploy(artisan, ("heron",), duration=30, reason="Half an hour on the bank")
    return i.order("heron", artisan, "watch", "sluice", duration=5,
                   sense="sight", reason="Count the marked boats")
```

Advance the scene through the appropriate clock or turn service. Once the five-minute watch has actually elapsed, call `complete("heron", finding="One red flag returned by the empty channel")`. This records evidence on the tablet. A severed tether leaves the observer unaware. Reconnect the link, bring the heron into focus and use `recall` before narrating what the observer knows. A witness counting flags has no basis for identifying an unseen passenger.

## Thirty-six connected rules

| # | Engine entry | Consequence |
|---|---|---|
| 1 | Vessel.kind | The GM names the creation, including constructs, puppets, avatars, clones and grown shells. |
| 2 | Body | Form, senses, needs, traits, movement tags and current conditions are bodily properties. |
| 3 | purpose, link and memory | The actual embodiment preserves the maker's intended use, channel and memory medium. |
| 4 | assemble | Consume an existing harvest lot at the source's location. Material quantity scales with family. |
| 5 | fabrication._free | A single unoccupied forge station supplies both grade and workmanship. Wear falls on that actual station. |
| 6 | forms.embody | An uninterrupted local operation costs time and the artisan's effort. The new shell begins beside its creator. |
| 7 | recognise | A previously created vessel can receive a first measurement without recreating the original action. |
| 8 | grade | All 44 grades have throughput divisions and material limits. |
| 9 | rank | Embodied output is capped at the lesser of attainment and shell rating across I–XXX. Subsequent crossings obey the same cap. |
| 10 | constitution | Workmanship and division affect core capacity, control, outlet and circulation. |
| 11 | energy.adopt | A new core starts empty. Body Tempering uses vital effort instead of invented qi. |
| 12 | fuel | A real local source loses what the receiving body gains. Each transfer respects both outlets and remaining capacity. |
| 13 | stamina | Mechanical work has its own initially empty stamina reserve. |
| 14 | quote | Preview the full cost of a deployment without taking a single unit. |
| 15 | deploy | Each body prepays its local operating window. The controller pays a coordination cost that rises above attention capacity. |
| 16 | group deployment | Preflight every participating body before charging any of them. |
| 17 | people.attend | One mind retains one attention budget. Creating more bodies never grants simultaneous control. |
| 18 | people.link | Cutting a channel releases focus. Restoring it permits a new choice of focus. |
| 19 | ready | Expiry, world mismatch, component failure and conflicting orders block deliberate actions. |
| 20 | anchor | A fixed installation requires the named estate and its continued operation. |
| 21 | order | Only a connected controller or an independent self can issue a new duty. |
| 22 | intelligence | The nine levels run from inert through independent existence. Routine service needs response, a watch needs instinct and awakening needs self-awareness. |
| 23 | watch | An observed report requires a real sense, enough time and the original location. |
| 24 | recall | Disconnected memories remain inside the shell until recovered through attended control or merging. |
| 25 | deliver | A paid messenger carries the literal commissioned statement. The recipient needs a functioning sense and must be present. |
| 26 | labour | Completed work yields effective work minutes according to duration, finish and remaining integrity. |
| 27 | social.agreed | A paid shift requires an accepted employer proposal and actual cash. Settlement rechecks consent and available funds. |
| 28 | cancel | A controller may cancel an order. Deployed time and committed fuel remain spent. |
| 29 | combat | The current shell rating, condition, stamina and attack requirements affect the normal combat resolver. Wounding impacts wear the shell. |
| 30 | damage | Frame, limb, sense, relay and core faults interrupt different functions. Structural collapse stops the deployment. |
| 31 | refit | Local stock and a suitable forge restore structure or a named component. A disabled frame requires extra stock. Personal trauma remains on the injury ledger. |
| 32 | evolve | Each increase of intelligence costs three more completed duties and a paid physical refit. |
| 33 | awaken | Separate a new person, explicitly choose which past is shared and establish independent cultivation. The shell's energy stays in that body. Future relationships, study and evidence are personal. |
| 34 | merge | Only a connected secondary shell can rejoin the same person. Recover unread reports and limited remaining energy. Excess dissipates and the retired reserves are exhausted. |
| 35 | destroy and last_resort | Losing a secondary shell leaves the ongoing person alive. An independent death follows the person's soul trace. A prepaid refuge needs an active, connected recipient with a live receiving function. |
| 36 | history, brief and studio.inspect | The keeper can review structural changes, expiry, duties and unread reports. Public knowledge follows observation and testimony. |

Use named shells for individuals requiring a continuous identity. An autonomous task is deliberately narrow. The engine does not fabricate a scene, inventory of finished goods, witness or personal motive from a count of work minutes. For deliberate travel, martial actions, crafting and cultivation, direct the actual body through the corresponding engine service.
