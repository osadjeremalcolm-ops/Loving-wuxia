# Ash Pass and the last ferry

At the hearth shrine the dead leave thumbprints in the ash. Children are supposed to recognise their grandparents by the whorls. Mei's mother always pressed a little crescent into hers with the nail of her other hand.

Tonight Mei has three jars of sleeping ash for the infirmary across the gorge. It takes a spark from the shrine and a whole evening to fill one. The last ferry can carry the jars and one person.

```sh
python3 -m living_wuxia --ash-pass early
python3 -m living_wuxia --ash-pass late
```

You keep the night hearth. Decide how you answer Mei. Nothing in the example commits you to spare fuel, shelter her goods or teach her a technique.

## What happened beyond the shrine

The following notes are for the game master. Run the Python examples independently from the repository root. The [full scene](../living_wuxia/ash_pass.py) uses the existing [political rules](phase-14.md), [background plans](living-world.md) and [markets](living-commerce.md).

| Local time | Both histories |
| --- | --- |
| 17:01 | Lu tables terms. Captain Wen musters three guards on an earlier order. |
| 17:02–17:05 | Two delegates compare the wording. Both chambers assent. Lu closes the sitting. |
| 17:06–17:07 | Shi signs for Ember. Lu signs for Reed and learns that the treaty is complete. |
| 17:08–17:12 | Wen reaches the winch with the guards. Four portions have been issued. The watch secures the windlass and two people take the post. |
| 17:19 | The only loaded sailing falls due. A crossing takes four minutes. |
| 17:29 | Wen can dismiss the watch if the chain has been removed. |
| 17:33 | Mei approaches the keeper. |

| Result | Early departure | Late departure |
| --- | ---: | ---: |
| Lu arrives after six minutes on the ridge | 17:15 | 17:25 |
| Wen hears the countersigned text | 17:16 | 17:26 |
| The chain comes down | 17:17 | 17:27 |
| Jars delivered to Tao | 3 | 0 |
| Boatmen receive | 6 copper | 0 |
| Mei's closing purse, starting from 6 | 21 copper | 6 copper |
| The infirmary's unspent balance | 0 copper | 21 copper |

The only changed input is Lu's travel appointment. Wen attempts to hear and implement the treaty on the same schedule in both histories. The crossing checks the route as it stood during the whole journey. Mei's personal memory of getting the jars aboard or missing the crossing determines the request. Neither request is selected by the departure flag.

```python
from living_wuxia.ash_pass import ash_pass

early, late = ash_pass(), ash_pass(late=True)
for c in (early, late):
    assert c.courts.motion("chain").passed
    assert c.diplomacy.state("truce") == "in force"
    assert not c.atlas.conditions("ferry").closed
    assert c.forces.tally("watch").discharged == 3
    assert not c.known("keeper", "accord/truce")
    assert c.background.run().due == ("review/request/1",)
assert early.commerce.sales("embers")[0].total == 21
assert not late.commerce.sales("embers")
print(late.scenes.inspect())
```

Use `c.scenes.resume()` to recover the question. Play the player's words. If they decline, record `c.social.answer("activity/request/1", "keeper", "decline")` and resolve `review/request/1` with what happened. A promise to teach still leaves the lesson to be arranged.

## Give a chamber a reason to refuse

The institutions already hold appointments and the court holds procedures. `TableMotion` uses the same requirements as `Petition`. Use the former to identify a sitting for scheduled delegates. The latter still stops immediately for a keeper's ruling. `Ballot` checks the proposed text, the delegate's current power and the rule in force when the motion was made. A delegate who speaks for one chamber cannot also speak for another. Later changes of position preserve earlier votes.

`CountVotes` closes on the scheduled date. Only yes votes count. Use `wait_for_all=True` when the chair should wait for every chamber, including an explicit abstention. The chair receives either the text or the fallback under `ruling/<motion>`. A vote does not spend the treasury, deploy a force or sign for either party.

```python
from dataclasses import replace
from living_wuxia.ash_pass import before_ferry

c = before_ferry()
plan = c.background.revisions("fire")[-1].ambition
refusal = replace(plan.options[0], choice="no")
c.background.revise("fire", replace(plan, options=(refusal,)),
                    reason="The kilns have received no assurance against another toll.")
c.background.run()
assert c.courts.motion("chain").needed == 1
assert c.diplomacy.pending("truce") == ("reed",)
assert c.frontiers.staff("ash") == ("reed-1", "reed-2")
assert c.forces.tally("watch").ready == 1
assert c.atlas.conditions("ferry").closed
```

People outside the chamber can organise too. Use `c.courts.organise` to identify a grievance. Give each person a `TakeSide` action with a stake, a concrete act and optionally an exact report. Refusal, joining and leaving belong to the individual. A correction received by one shopkeeper leaves everyone else's knowledge untouched. The record of participation does not automatically transfer money or inflict the threatened harm.

## Change rulers while a letter is on the road

`Recognise` takes a polity, a holder or vacancy, and the expected number of previous reign entries. Establish an actual appointment or loss of office first. A sleeping cultivator with a live crown is still a holder. The person recording recognition must have that power at the seat. A protected claimant keeps their decision.

`WriteWarrant` creates one physical paper with the recognised sovereign's primary body. The carrier can travel, hand custody over through the letters book, or `ShowLetter` to a present reader. Only witnesses receive the contents. `ReviewWarrant` lets a successor who has seen the suspended paper confirm or cancel it. The successor alone receives the decision under `review/<edition>`. Carry confirmation to the officer before `BeginWarrant`. Beginning records reliance under the existing royal warrant rules. A real building still requires labour and supplies.

```python
from living_wuxia.ash_pass import before_ferry
from living_wuxia.background import Ambition, BeginWarrant, Recognise, ShowLetter, WriteWarrant

c = before_ferry()
for who, powers in (("lu", ("recognise",)), ("bo", ("crown",)), ("yan", ("begin",))):
    c.institutions.grant("reed", who, "summer", by="lu", reason="Summer court", powers=powers)
for when, key, who, action in (
    (1038, "crown", "lu", Recognise("reed", "bo", 0)),
    (1039, "write", "bo", WriteWarrant("reed", "roof", "shrine", "Set the first beam")),
    (1040, "show", "bo", ShowLetter("roof", "yan")),
    (1041, "begin", "yan", BeginWarrant("reed", "roof", "Mark the foundation")),
):
    c.background.plan(key, Ambition(who, "hall", key, (action,)), first=when,
                      reason="Prepare a winter shelter.")
c.background.cancel("return", reason="Lu remains in the hall for the succession.")
c.background.run()
assert c.courts.status("roof") == "begun"
assert c.letters.carrier("roof") == "bo"
assert c.letters.recipients("roof") == {"yan"}
```

The [court tests](../tests/test_background_court.py) follow the same paper through abdication, cancellation, confirmation and delayed receipt.

## Negotiate, interpret news and leave a coalition

One `Negotiate` action creates a draft at a meeting. The first two delegates must hold their mandates. Further parties need to receive the wording separately. A seat requiring a court vote binds to a fresh, open motion for that exact wording. Every party chooses separately whether to `SignTreaty`. An appointed delegate who did not chair the sitting needs the result. The last signer receives `accord/<treaty>`. Earlier signers still need news of ratification.

`InspectTreaty` records evidence and a response. `EndTreaty` requires a properly empowered party and the relevant report. The keeper judges whether the evidence amounts to a breach and which response is lawful. Dates, scope, exceptions and local implementation remain separate. `WeighReports` uses delivered editions and preserves shared origins. A report copied three times is still traceable to one source.

`CommitAim` records one party's public demand, private objective, acceptable settlement, fears, supporters, contribution and exit. A planned revision must name the expected length of that party's history. `WithdrawAim` ends that commitment unilaterally or on a received settlement. Allies retain their own aims.

```python
from living_wuxia import WarAim
from living_wuxia.ash_pass import before_ferry
from living_wuxia.background import Ambition, CommitAim, WithdrawAim

c = before_ferry()
aim = WarAim("Safe winter passage", "Restore landing dues", "One free boat",
             "An icebound town", ("Kilns",), "Three guards", "A countersigned crossing")
c.institutions.grant("reed", "lu", "marshal", by="lu", reason="Winter powers", powers=("war",))
c.tell("lu", "blockade", "Pilot", "No loaded boats")
c.background.plan("enter", Ambition("lu", "hall", "Secure passage",
                  (CommitAim("ice", "reed", aim, "blockade", "No loaded boats"),)),
                  first=1020, reason="Respond to the pilot.")
c.diplomacy.commit("ice", "ember", aim, cause="The lower kilns still need fuel.")
terms = c.background.revisions("second")[0].ambition.options[0].wording
c.background.plan("leave", Ambition("lu", "pass", "Withdraw Reed's commitment",
                  (WithdrawAim("ice", "reed", "accord/truce", terms, agreement="truce"),)),
                  first=1038, reason="The crossing has been agreed.")
c.background.run()
assert c.diplomacy.engaged("ice") == ("ember",)
assert c.diplomacy.history("ice", "reed")[-1].settled == "truce"
```

## Move a detachment and account for the people

1. **Muster.** A command names a leader. Give that person the live office power `command/<command>`. A promise of troops supplies no bodies. Record actual arrivals as stable roll marks, counted separately from the leader. Named volunteers must be there and agree to the exact `Muster.terms(c)`. A second body cannot count again.
2. **March.** Schedule at the origin for arrival. Check the whole elapsed leg, capacity, individual travel allowances, existing duties and any report the order depends on. The leader needs their own food too. A day of provisions follows the covered people into their next assignment. An individual who joins later still needs a portion.
3. **FieldAction.** Set up an `Objective` with an answerable question. The keeper supplies the finding, cost in time, changes to anonymous roll marks and whether the objective succeeded. Each turn has a number. A stale result cannot be applied twice. Record named injuries through the individual's health record. Use `review=True` to stop after an adjudicated finding. If the decision itself belongs to the player, stop before the action.
4. **HoldPost.** A successful local finding can support one barrier at that objective. Name the affected routes touching the post and the minimum ready detail. A delay represents inspection. With zero delay the barrier closes those routes. Assigned guards remain present but unavailable to march. The atlas keeps unrelated interests in the same place. Holding the chain supplies no title to orchards, shrines or villages.
5. **OpenPost.** A domestic withdrawal requires `withdraw/<post>`. Treaty implementation requires `implement/<post>`, receipt of the ratified text and a live agreement covering this party, place and `post/<post>` subject. Provide the observed conditions. The officer must be there. A separate rockfall or second barrier survives. A later closure requires fresh evidence and the matching revision.
6. **StandDown.** Release guards from their post before discharging them from the roll. Relief frees only the surviving detail still on that duty. The roll preserves wounds, casualties and missing people. Orders contested at one instant pause for an explicit priority decision. Resolve the first with `c.background.act(key, reason=...)`, then run again against the changed situation.

The [field guide](field-guide.md) covers exceptional practitioners, manpower and rations. A powerful individual can change the keeper's finding. The officer still needs real people to staff the resulting post.

## Rebuild after the crossing

At a different ford the council can pay for a roof from its restricted fund. The crew consumes real beams. A second official decides whether lessons can take place underneath.

```python
from living_wuxia import Body, Chronicle, Crop, Institution, Person, Place, PublicFund, Service, Works
from living_wuxia.background import Ambition, AwardWorks, BeginWorks, InspectWorks, PayCrew, TendWorks

c = Chronicle()
c.add_world("river")
c.atlas.add_place("ford", Place("river", "Slate Ford"))
for who in ("keeper", "li", "su", "lin"):
    c.people.add_person(who, Person(who.title()), Body("Human"), place="ford")
c.institutions.found("town", Institution("Slate", "Council", "ford", "Repairs", "Fees",
                     "Pupils", "Spring sitting"), founder="lin", reason="Charter",
                     powers=("appoint", "build", "inspect", "pay"))
c.institutions.grant("town", "su", "tutor", by="lin", reason="Literacy", powers=("teach",))
c.markets.fund("gift", 35, "Roof fund")
c.districts.open("gift", PublicFund("ford", "town", "school"))
c.districts.propose("school", Works("ford", "School", "Common", "Children", "Check the roof"))
c.services.set("rafters", Service("ford", "Beam fitting", 12, provider="li"), reason="Offer")
c.harvest.reap("cedar", Crop("Wood", "beam", "ford", "li", 1, 6, "Li", "Li", "Li",
                            "Paid", "Cedar"))
award = "activity/award/1"
for when, key, who, decision in (
    (1, "award", "lin", AwardWorks("school", "gift", "rafters", 12, "build")),
    (2, "fit", "li", BeginWorks("school", award, "Roof", "Fit cedar", 6, stock=(("cedar", 3),))),
    (8, "check", "lin", InspectWorks("school", award, "Dry loft", "inspect",
                                   uses=("lessons",), review_in=30)),
    (9, "pay", "lin", PayCrew(award, "pay")),
    (10, "staff", "su", TendWorks("school", award, "lessons", "teach")),
):
    c.background.plan(key, Ambition(who, "ford", key, (decision,)), first=when, reason="Repairs")
c.intervals.begin("watch", "keeper", 12, activity="Read", limits="Stay", interrupt_for="A visitor")
c.background.run()
assert c.harvest.available("cedar") == 3
assert c.markets.balance("gift") == 23 and c.markets.balance("li") == 12
assert c.districts.on_duty("school", "lessons") == "su"
```

For exceptional spending, set `motion` and `scope` on the award, then table its exact `terms`. The appropriation reserves the money. Inspection records actual uses, even when a shift is interrupted. The pay claim can survive an unsuccessful build. A later `AwardWorks` can refer to the previous award and use `upkeep=True` once a review falls due. Check `on_duty` at the moment someone needs the service. A building can stand empty.

## Limits and continuity

These 27 additional actions operate on the people, places, evidence and alternatives prepared for the campaign. The keeper judges uncertain tactical results, legal authority, the effects of a movement and the physical findings at a site. No procedurally generated government decides the player's loyalties. No victory silently annexes an entire country. A direct keeper edit that replaces a post's claim or barrier requires the keeper to reconcile its detail as well.

Plans and personal goals use journal format `lw-34` and the existing Scale IX edition. A saved decision replays its original vote, receipt, ration issue, movement or payment. The [Ash Pass tests](../tests/test_ash_pass.py) compare uninterrupted and resumed play, including the moment of the player's decision.
