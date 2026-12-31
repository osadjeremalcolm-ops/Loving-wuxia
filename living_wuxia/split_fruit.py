"""Optional VIII.14–15 opening. Sixty harvests and a question for the scales."""

from dataclasses import replace

from .census import Census, Change
from .chronicle import Chronicle
from .discoveries import Discovery
from .gates import Gate
from .geography import Claim, Place, Route
from .harvest import Crop
from .identity import Body, Community, Person, Practice
from .interiors import Habitat, Interior
from .routes import Passage

_DAY = 1440
_YEAR = 365 * _DAY
_HUMAN = Body("Human", senses=("sight", "hearing", "touch", "smell"), traits=("hands",))
SPLITTING = "divided ripening"
GRAFT = "bearing graft"
RED = "finished pigment"
THREAD = "sound thread"


def _camp(c):
    c.add_world("coast")
    c.add_world("vale", 6, parent="coast")
    c.atlas.add_place("yard", Place("coast", "The Blue Jar courtyard",
                                    landmarks=("A white wall where dye samples hang",)))
    c.atlas.add_place("basin", Place("vale", "Vale of Split Fruit"))
    c.atlas.add_place("orchard", Place("vale", "First Orchard", parent="basin"))
    c.atlas.add_place("scales", Place("vale", "Basket Camp", parent="basin"))
    c.atlas.add_route("down", Route("orchard", "scales", duration=24))
    c.atlas.add_route("up", Route("scales", "orchard", duration=40))
    p = c.people
    p.add_person("owner", Person("Lin Hui", occupations=("Sword cultivator",)),
                 _HUMAN, place="yard")
    p.add_person("creditor", Person("Deng Ju", occupations=("Nursery lender",)),
                 _HUMAN, place="yard")
    c.interiors.found("vale", Interior(
        "scales", "A copper hoop set in a wooden tally.", "Lin Hui's returning breath.",
        extent="Two inhabited banks below the clay rim.",
        strain="The tally opens along its grain after a heavy load.",
        renewal="The hoop cools in the well between openings.",
        will="Keep both banks supplied with the same water.", reach="As far as the last root.",
    ), founder="owner", reason="Hui learnt to divide a current between two thirsty fields.")
    c.link("basket", Passage("vale", "coast", period=_DAY, opening_duration=60))
    c.gates.open("basket", Gate("scales", "yard", modes=("cargo", "body"), capacity=9),
                 reason="The settlers secured a way home before unpacking.")
    c.link("return", Passage("coast", "vale", period=_DAY, opening_duration=60))
    c.gates.open("return", Gate("yard", "scales", modes=("cargo", "body"), capacity=9),
                 reason="The nursery sends stock by the same hoop on the inward stroke.")
    p.add_community("pickers", Community(
        "The Nine Baskets", places=("orchard", "scales"),
        beginnings="Nine families brought grafts, blankets and a contract on mulberry paper.",
        sustenance="Barley in the low fields until the grafts take.",
        households="For the first winter every stove takes its flour from the same sack.",
    ), reason="The last arriving family lends the first its cooking pot.")
    p.add_person("grafter", Person("Qiao Shan", communities=("pickers",), homes=("orchard",),
                                   occupations=("Grafting hand",)), _HUMAN, place="orchard")
    c.censuses.record("bank", "basin", Census(41), boundary="Both banks",
                      meaning="Usual residents including the households away on business",
                      source="Blankets issued at camp")
    c.establish("contract", "One basket in six of each harvest of fruit goes to Deng Ju.")
    c.tell("creditor", "contract", "Deng's own copy", c.fact("contract"))
    c.interiors.record("vale", "scales", "The families pool the first harvest.",
                       cause="There is timber for just two drying racks.",
                       effects=("Mark each household's basket with a cut in the handle.",))


def _first_harvests(c):
    d = c.discoveries
    c.advance(c.reference_duration("vale", _YEAR))
    c.interiors.habitat("orchard", Habitat(
        conditions=("first frost",), laws=(SPLITTING,),
        cycle="At the first frost the next fruit sets two dates for ripening.",
    ), reason="Shan covered one row with straw and marked the trees that iced over.")
    d.record("split", Discovery(
        "Two days on one stem", "orchard", "grafter", "The sheltered row bears whole fruit.",
        "Expose a bearing graft to the season's first frost. Mark the next fruit.",
        materials=(GRAFT,), conditions=("first frost",), laws=(SPLITTING,),
    ))
    d.trial("split", "orchard", materials=(GRAFT,), success=True,
            outcome="Sweet flesh on the fifth day, a bitter stone on the ninth.",
            evidence="Shan's two cuts in the same hanging tally.")
    c.interiors.record("vale", "orchard", "Leave the second half on the tree.",
                       cause="Pulling off breakfast tore the hinge and spoiled the stone.",
                       effects=("Even a full basket can cost a neighbour four days of work.",))
    c.advance(c.reference_duration("vale", 2 * _YEAR))
    c.people.set_practice("grafter", "lift", Practice(True, teaching=True),
                          reason="Shan taught a whole row to lift without twisting.")
    d.record("hinge", Discovery(
        "The upward lift", "orchard", "grafter", "A ripe hinge turns pale at one edge.",
        "Brace the stem with a finger and lift the early half towards the branch.",
        materials=("split fruit",), skill="lift",
    ), parent="split")
    d.record("grind", Discovery(
        "Stone red", "scales", "grafter", "Rain left a red ring under a split sack.",
        "Dry the bitter stones on the upper rack and grind them under a wet pebble.",
        materials=("ripe bitter stone", "wet pebble"),
    ), parent="hinge")
    d.record("dye", Discovery(
        "A red that stays", "scales", "grafter", "The stained guide survived three washings.",
        "Work the prepared paste into damp cloth. Hang it in the shade.", materials=(RED,),
    ), parent="grind")
    c.atlas.revise_place("scales", Place("vale", "The Red Scales", parent="basin",
                         landmarks=("Two drying racks", "The stained hinge book")),
                         reason="The families fit a beam and two baskets to the camp gate.")
    c.interiors.record("vale", "scales", "Hang the first illustrated hinge book by the beam.",
                       cause="The book fell into a batch of spoiled fruit.",
                       effects=("New hands must point to the ripe hinge on an entirely red page.",))


def _second_generation(c, exports):
    c.advance(c.reference_duration("vale", 21 * _YEAR))
    p = c.people
    p.add_person("keeper", Person(
        "Qiao Yun", communities=("pickers",), homes=("orchard",), ancestry=("Qiao Shan",),
        occupations=("Orchard keeper",), familiar_skills=("Reading the old nursery hand",),
    ), _HUMAN, place="orchard")
    c.tell("keeper", "contract", "Shan unfolded the original at supper.", c.fact("contract"))
    c.censuses.project("bank", Change(births=37, deaths=9, settled=12, left=3),
                       source="Reckoning of hearths on both banks")
    if exports:
        choice = "Lease the scales to the grinding houses in exchange for a second mill."
        cause = "Coastal sailmakers will pay for red that lasts three summers."
        custom = "A child receives a thumbprint of stone red on the day they can carry a sack."
        institution = "A paid scale clerk counts the sacks. Pickers may demand a second weighing."
    else:
        choice = "Give every house its own stones after the autumn division."
        cause = "The coastal sailmakers sent back their samples without an order."
        custom = "Parents paint a family adventure each winter on a child's bedroom wall."
        institution = "Each house lends one painter to the hall for a week after harvest."
    c.interiors.record("vale", "scales", choice, cause=cause, effects=(custom, institution))
    p.revise_community("pickers", replace(
        p.community("pickers"), name="The Two Banks", sustenance="Barley, dried fruit and beans.",
        households="Each stove keeps its own key to the shared winter store.",
        learning="Young hands copy the hinge book and work a row beside an elder.",
        customs=(custom,), institutions=(institution,),
    ), reason=choice)


def _country(c, exports):
    c.advance(c.reference_duration("vale", 36 * _YEAR))
    p = c.people
    p.set_state("grafter", "ended", reason="Shan's burial beneath the sheltered row.")
    c.censuses.project("bank", Change(births=95, deaths=30, settled=22, left=11),
                       source="The first water assembly counted each resident once.")
    council = "Each bank elects a water judge. Either judge can call a public weighing."
    p.revise_community("pickers", replace(
        p.community("pickers"), name="The Country of Two Ripenings",
        institutions=(*p.community("pickers").institutions, council),
    ), reason="The keepers of the upstream weir asked the far bank to share repairs.")
    c.interiors.revise("vale", replace(c.interiors.get("vale").profile, governments=("pickers",)),
                       reason="Both banks placed their seals on the water charter.")
    c.interiors.record("vale", "scales", council, cause="The charter needs a court.",
                       effects=("The court has yet to hear a case about the second half.",))
    childhood = ("Painted in soot until a grinder lent her a spoonful of red." if exports else
                 "Thought every child fell asleep under a painted story of the family's arrival.")
    p.add_person("painter", Person(
        "Qiao Ru", communities=("pickers",), homes=("scales",), ancestry=("Qiao Yun",),
        occupations=("Sleeve painter",), upbringing=(childhood,),
    ), _HUMAN, place="scales")
    p.add_person("factor", Person("Mo Jin", communities=("pickers",),
                                  occupations=("Basket factor",)), _HUMAN, place="scales")
    p.add_person("dyer", Person("Dai Bao", occupations=("Dyer",)), _HUMAN, place="yard")
    p.add_community("riders", Community("Salt Road Riders", places=("yard",)),
                    reason="The riders dry their coats inside the dyer's gate.")
    p.add_person("rider", Person("Liu Min", communities=("riders",),
                                 occupations=("Armour mender",)), _HUMAN, place="yard")
    c.atlas.set_claim("fruit", Claim("scales", "Deng Ju", "Every sixth basket, both halves",
                                    layer="harvest"), reason="Deng still reckons in whole fruit.")
    c.atlas.set_claim("stones", Claim("scales", "The pickers", "All late stones after a clean lift",
                                     layer="harvest"), reason="The clean lift came later.")
    c.social.propose("sixth", "keeper", ("keeper", "factor", "creditor"),
                     "Weigh the edible halves alone for the sixth. Hang both totals in public.")
    c.social.answer("sixth", "keeper", "accept")
    c.tell("factor", "sixth", "Qiao Yun's note beside the baskets",
           "I can read the contract. Can you show me where our grandparents put the second half?")
    c.discoveries.record("stitch", Discovery(
        "The hinge seam", "scales", "painter", "The painted ferry tore in two at the elbow.",
        "Leave a loop beneath each gunwale so the two panels slide independently.",
        materials=(THREAD,), skill="stitch",
    ), parent="hinge")
    p.set_practice("painter", "stitch", Practice(True, travelling=True, teaching=True,
                   available=True, required_traits=("hands",)),
                   reason="Ru can now bend her arm without pulling the ferry apart.")
    c.martial.recognise("pickers", "painter", "stitch", accepted=True, source="Water assembly",
                        reason="Ru signed the first sleeve before the judges.")
    c.tell("painter", "sleeve", "At the water assembly",
           "Bend your elbow and the ferry slips under the bridge. Straighten it and the "
           "boatman is home again. One of the judges asked you to do it six times.")
    c.gates.transfer("return", 1, cargo="Dai Bao’s written order", reason="Delivered to Ru.")
    c.tell("painter", "offer", "A written offer under the scales",
           "A coastal dyer will buy one jar. Will you bring your ferry sleeve to his shop?")


def split_fruit(*, exports: bool = False) -> Chronicle:
    """Open after sixty local years. A first small order can follow either history."""
    if type(exports) is not bool:
        raise TypeError("choose whether the sailmakers placed an order")
    c = Chronicle()
    _camp(c)
    _first_harvests(c)
    _second_generation(c, exports)
    _country(c, exports)
    return c


def _sale(c, key, name, unit, source, use):
    """Follow one item from its producer to the dyer's bench."""
    c.harvest.reap(key, Crop(
        name, unit, "scales", "factor", beds=1, per_bed=1, planted_by="First Orchard families",
        worked_by=source, owner="The supplying household", owed="Sale proceeds held for division",
        control="Mo Jin weighs and seals the basket.",
    ))
    parcel = "delivered-" + key
    c.harvest.ship(key, parcel, 1, gate="basket", recipient="dyer")
    c.harvest.receive(parcel)
    c.harvest.use(parcel, 1, reason=use)


def across_the_gate(c: Chronicle) -> None:
    """One possible continuation from the opening. Ru accepts the invitation."""
    if c.reading("vale") != 60 * _YEAR or c.atlas.position("painter") != "scales":
        raise ValueError("start at the first order from the coastal dye shop")
    d = c.discoveries
    _sale(c, "red", RED, "jar", "The upper mill", "Work the jar into a damp bolt of silk.")
    c.gates.transfer("return", 1, cargo="Nine copper coins in a purse",
                     reason="Payment for one jar, including the factor's fee.")
    c.establish("fee", "Mo Jin takes one copper. Eight wait in a sealed pot for the hearing.")
    c.gates.cross("basket", "painter", anchor="Hui keeps the tally at the courtyard well.",
                  exit_plan="Take the inward opening after the lessons.",
                  reason="Ru wants to see the colour against the sea.")
    c.tell("rider", "stitch", "Ru lifts her sleeve",
           "Watch the boat slide under the bridge when I bend my elbow.")
    d.trial("stitch", "yard", body="rider", materials=(THREAD,), success=False,
            outcome="The sleeve binds.", evidence="Min copied the picture and missed the loop.")
    c.training.begin("sleeve", "rider", "Let the panels move independently.")
    c.advance(7 * _DAY)
    d.trial("dye", "yard", body="dyer", materials=(RED,), success=True,
            outcome="The colour holds.", evidence="Dai washed half the silk every day for a week.")
    c.tell("dyer", "dye", "The wash line", "The two ends of the silk are still the same red.")
    c.training.record("sleeve", "Liu Min unpicked and resewed the ferry under Ru's eye.",
                      spent=420, conditions="Sound thread, an old riding coat and a moving arm.",
                      guidance="Qiao Ru", retained=("Leaving a loop beneath each gunwale",))
    c.people.set_practice("rider", "stitch", Practice(True, required_traits=("hands",)),
                          reason="Min can now sew it from memory on either shoulder.")
    d.trial("stitch", "yard", body="rider", materials=(THREAD,), success=True,
            outcome="The shoulder slides as the arm rises.", evidence="Min draws a bow in the coat.")
    c.martial.recognise("riders", "painter", "stitch", accepted=True, sponsor="rider",
                        source="Salt Road Riders' coat roll", reason="Founder of the hinge seam.")
    c.tell("painter", "stitch", "Liu Min reads the coat roll aloud",
           "Qiao Ru, founder of the hinge seam. May we put your ferry on the left shoulder?")
    c.gates.cross("return", "painter", anchor="Hui holds the tally steady.",
                  exit_plan="The basket gate still opens every coastal morning.",
                  reason="Ru takes the question back to the judges.")
    c.advance(_YEAR - 7 * _DAY)
    c.interiors.record("vale", "scales", "Weigh both halves in public for a trial season.",
                       cause="Six local harvests went by with the eight coppers still in escrow.",
                       effects=("The factor now backs Yun's proposal.",))
    c.social.answer("sixth", "factor", "accept")
    c.gates.transfer("return", 1, cargo="A reel of salt-resistant thread",
                     reason="Dai pays Yun for a scion from the first row.")
    _sale(c, "branch", "Dormant scion", "branch", "Yun's winter crew",
          "Graft onto the dyer's established tree beside the courtyard wall.")
    c.advance(_YEAR)
    c.interiors.record("vale", "scales", "Keep two sets of weights in the court.",
                       cause="A late stone can weigh twice as much after rain.",
                       effects=("The judges offer the creditor a seat at the next weighing.",))
    c.interiors.habitat("yard", Habitat(conditions=("first frost",)),
                        reason="Dai scraped ice from a marked twig on the first cold morning.")
    d.trial("split", "yard", body="dyer", materials=(GRAFT,), success=False,
            outcome="The graft bears whole fruit.", evidence="Dai sliced the first fruit open.")
    c.tell("dyer", "split", "Beneath the courtyard wall",
           "There was ice on the branch. One fruit, one stone and no hinge.")
