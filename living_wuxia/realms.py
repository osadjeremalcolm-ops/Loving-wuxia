"""The common names in core §3, Phase VII and the further crossings of Package XXXI.

Each capability illustrates a suitable trained art. Age bands are optional Reed
Sky examples for healthy humans in favourable conditions, in total years lived
from birth. They describe populations. An individual's remaining years, access
to a technique and survival of an injury all depend on that person's history.
"""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Realm:
    """Advancement describes the crossing from this achievement to the next."""

    rank: int
    name: str
    family: str
    achievement: str
    capability: str
    limits: str
    advancement: str | None
    question: str
    longevity: str
    age_band: tuple[int, int] | None = None

    @property
    def section(self) -> str:
        return f"VII.{self.rank + 2}" if self.rank <= 20 else f"R31.{self.rank}"


_MORTAL = "Mortal Foundation"
_INNER = "Inner World Development"
_HIGHER = "Higher Realms"
_ORIGIN = "Heavens and Origins"


REALMS: tuple[Realm, ...] = (
    Realm(
        1, "Body Tempering", _MORTAL,
        achievement="Refinement leaves a durable change in the living body after the stimulus fades.",
        capability="A quarry student can use a tempered grip, back and feet to secure a sliding "
                   "cart. A theatre pupil may have cultivated a soft landing instead.",
        limits="A stronger leap can exceed what the knees can receive. Recovery from work "
               "can improve while a serious wound still heals slowly.",
        advancement="Guide power through a prepared passage while retaining the bodily "
                    "improvements that support it.",
        question="Days away from the paper shop and its spiritual dust, does the new balance "
                 "still show on the stone market steps?",
        longevity="90 to 110 years where an ordinary healthy span is 70 to 90.",
        age_band=(90, 110),
    ),
    Realm(
        2, "Meridian Opening", _MORTAL,
        achievement="Direct a useful current independently through a route with a safe "
                    "return or release.",
        capability="A roof runner can send force through a foot against a wall to correct a fall.",
        limits="A chain of connected passages can do work that many isolated openings cannot. "
               "Repeated surges may exhaust one passage while the body still feels fresh.",
        advancement="Gather, refine and retain an independent supply through a change of activity.",
        question="When the teacher stops supplying the current, where does the pupil's own "
                 "current go after the useful stroke?",
        longevity="Renewal commonly supports 105 to 130 years.",
        age_band=(105, 130),
    ),
    Realm(
        3, "Qi Gathering", _MORTAL,
        achievement="A supply gathered and refined by the practitioner remains available "
                    "away from the source and the gathering posture.",
        capability="A healer can sustain a thread of perception through a willing person's hand.",
        limits="Controlling a thread after release takes a suitable art. A hard fight can "
               "outspend intake, and frequent refills can conceal incompatible deposits.",
        advancement="Establish a pattern that restores its order after disruption and supports "
                    "the chosen arts.",
        question="Once the lamp maker sets down the carrying yoke, which reserve can she "
                 "still draw on and who refined its contents?",
        longevity="The attainable span may reach 120 to 155 years.",
        age_band=(120, 155),
    ),
    Realm(
        4, "Foundation Establishment", _MORTAL,
        achievement="An underlying structure maintains and restores order through movement, "
                    "sleep and disturbances within its tolerance.",
        capability="An adept can keep a field around a moving palanquin or maintain personal "
                   "reinforcement while directing a separate attack.",
        limits="An inherited foundation may hinder a mature art. Sword flight still needs "
               "support, control, balance and a way down.",
        advancement="Let the foundation bear a coherent beginning that can develop internal "
                    "relationships of its own.",
        question="When the travelling knot of currents is disturbed, what brings it back "
                 "into order while the practitioner sleeps?",
        longevity="A sound foundation may support 145 to 190 years, spanning several "
                  "generations of disciples.",
        age_band=(145, 190),
    ),
    Realm(
        5, "Inner Seed", _INNER,
        achievement="The foundation bears a centre of possible creation. A developing "
                    "relationship can preserve a change of its own.",
        capability="A swordsmith can hold one moment of cooling steady through many hammer blows.",
        limits="The seed remains vulnerable during use and offers no reliable room for "
               "passengers or stores. Excess nourishment can crowd out further change.",
        advancement="Sustain an inside, a boundary and distinctions of place after close "
                    "attention is withdrawn.",
        question="Did the seed preserve the relation between pressure and a fracture, or "
                 "can the dreamer return to the cracked stone in an enduring garden?",
        longevity="A span of 180 to 240 years is plausible.",
        age_band=(180, 240),
    ),
    Realm(
        6, "Inner World Formation", _INNER,
        achievement="A bounded interior with distinct places persists without continuous "
                    "close attention.",
        capability="A cultivator can inspect a disturbance from within or redirect a gust "
                   "through the linked mouths of an inner pearl.",
        limits="A failed redirection may stir a storm inside. Physical cargo needs a route "
               "of its own, and maintaining the first territory can occupy much attention.",
        advancement="Form another place that exchanges something with the first while both "
                    "remain distinct and intact.",
        question="When the scroll leaves town, whose world still holds the garden and "
                 "what maintains its boundary?",
        longevity="Life may reach 230 to 310 years.",
        age_band=(230, 310),
    ),
    Realm(
        7, "Inner World Expansion", _INNER,
        achievement="Distinct territories grow together through recurring flows, distances "
                    "and local differences in supply.",
        capability="A canyon's mist may shelter a convoy, form a false road and give way "
                   "to a clearing crosswind.",
        limits="Drawing too deeply on one river can disable several arts. A new region "
               "without a return flow can drain its neighbours.",
        advancement="Coordinate the major exchanges of the whole under changing loads, "
                    "including the loss of a favoured source.",
        question="Where does the flow from the new territory return, and what suffers "
                 "when that outlet closes?",
        longevity="Several supporting cycles can sustain 300 to 440 years.",
        age_band=(300, 440),
    ),
    Realm(
        8, "World Core Formation", _INNER,
        achievement="A stable centre, possibly distributed, regulates the world's major "
                    "exchanges as demands change.",
        capability="A ward keeper may shelter a harbour through a seasonal storm across "
                   "changes of watch, even while sleeping.",
        limits="The ward still needs anchors, permission and power. A core can misdirect "
               "resources when confronted with unfamiliar conditions.",
        advancement="Enable the world itself to recognise a genuinely new need and answer "
                    "within its nature.",
        question="With one regulating island lost, do the other two still coordinate "
                 "the whole or can the regions only exchange locally?",
        longevity="A well-supported core may sustain 420 to 600 years.",
        age_band=(420, 600),
    ),
    Realm(
        9, "World Spirit Awakening", _INNER,
        achievement="The world recognises and answers new needs through responsive "
                    "self-regulation. The nature of that awareness remains open.",
        capability="A dry valley may redirect a failed river. A defence may preserve an "
                   "escape route while its cultivator lies unconscious.",
        limits="An inner steward can perceive only what reaches it. Its response might "
               "protect inhabitants against the cultivator's own wishes.",
        advancement="Understand a relation well enough to establish where, when and how "
                    "it holds across different circumstances.",
        question="What did the valley perceive, and does the new river course show a "
                 "tendency, several local wills or someone who can refuse?",
        longevity="A span of 600 to 900 years can encompass changes on the scale of kingdoms.",
        age_band=(600, 900),
    ),
    Realm(
        10, "Law Formation", _INNER,
        achievement="A principle operates as a dependable property of the world under "
                    "conditions that can be tested.",
        capability="A traveller's seal may carry an instance of a law along an established "
                   "connection and return a lost caravan to shelter.",
        limits="Light, range and capacity matter. Faulty wording can repeatedly harm "
               "inhabitants, and a foreign landscape may resist a broader change.",
        advancement="Extend an orderly influence beyond the self and sustain it against "
                    "the existing order of a place.",
        question="If the road under both moons returns a walker to the last shelter freely "
                 "offered, where does it lead when the tent has moved?",
        longevity="Life may reach 950 to 1,500 years.",
        age_band=(950, 1_500),
    ),
    Realm(
        11, "Domain Formation", _INNER,
        achievement="The practitioner's order can maintain an influence across an external "
                    "area with a boundary, a reach and a means of renewal.",
        capability="In the House of Returning Footsteps a listener may locate an angry "
                   "attacker by the delayed echo of each step.",
        limits="A stationary archer can wait. The listener must hear the echo, and holding "
               "unfamiliar ground can exhaust attention or strain the anchors.",
        advancement="Bring a working feature or process of the interior into external "
                    "relationship while preserving both sides.",
        question="After the hired builders leave, what sustains the sanctuary in the "
                 "bronze posts, the keeper's domain and the bond between them?",
        longevity="A span of 2,000 to 3,000 years is conceivable.",
        age_band=(2_000, 3_000),
    ),
    Realm(
        12, "World Manifestation", _INNER,
        achievement="A feature of the interior participates directly in an external place "
                    "through passage, overlap or an extended connection.",
        capability="A practitioner may bring a summer orchard into a winter town or "
                   "manifest a single spring inside a sealed jar.",
        limits="Damage to a mountain outside can alter a watershed within. Travellers "
               "need a way back before the connection closes.",
        advancement="Maintain an external order with several linked functions that renew "
                    "their operation through changes of condition.",
        question="When the orchard withdraws, which fruit remains in town and what "
                 "has changed in the orchard inside?",
        longevity="Sustained integration can support 3,500 to 5,000 years.",
        age_band=(3_500, 5_000),
    ),
    Realm(
        13, "Heavenly Domain", _HIGHER,
        achievement="Interacting laws, sources and cycles sustain a local external order "
                    "through intervals without close supervision.",
        capability="A rain sovereign can feed cisterns with snow and return mist to "
                   "cloud terraces above a barren province.",
        limits="An outside range can intercept the returning wind. Turning the sky "
               "against a fleet may endanger services that depend on the same cycle.",
        advancement="Sustain the essential existence of a world through a real separation "
                    "from the practitioner's routine circulation.",
        question="While the sovereign is away, what renews the clouds and which anchor "
                 "still ties that cycle to its maker?",
        longevity="A lifespan of 8,000 to 12,500 years can span changes of language, "
                  "coastline and species.",
        age_band=(8_000, 12_500),
    ),
    Realm(
        14, "Lesser World", _HIGHER,
        achievement="The creation sustains its essential existence when ordinary support "
                    "from the cultivator is interrupted under suitable conditions.",
        capability="A traveller can establish a haven with seasons, food and roads along "
                   "a dangerous crossing between worlds.",
        limits="Independence alone proves little about physical separation, access by "
               "outsiders or survival after the creator's death.",
        advancement="Integrate profoundly different environments or orders so that they "
                    "can keep transforming without one disruption deciding everything.",
        question="During a safe interruption of routine support, which cycles continue "
                 "and which deeper bonds remain?",
        longevity="The bond can extend a life to 20,000 to 30,000 years.",
        age_band=(20_000, 30_000),
    ),
    Realm(
        15, "Greater World", _HIGHER,
        achievement="Regions with divergent laws and histories can coexist and withstand "
                    "large changes as they develop.",
        capability="A boundary expert can maintain a migration road or isolate a region "
                   "invaded by incompatible laws.",
        limits="Independent growth can put distant regions beyond the centre's knowledge. "
               "The means to ruin a world may offer little help in saving its inhabitants.",
        advancement="Exercise coherent authority throughout that complexity, with a way "
                    "for changes and their consequences to reach the centre.",
        question="Which local compact lets a migration road remain usable where the "
                 "centre's own laws have become unintelligible?",
        longevity="Life may reach 50,000 to 75,000 years.",
        age_band=(50_000, 75_000),
    ),
    Realm(
        16, "World Lord", _HIGHER,
        achievement="The practitioner deliberately acts on a whole world through its "
                    "sustaining relationships and receives consequences through them.",
        capability="A lord may turn the axis of the seasons, close a breach in the heavens "
                   "or carry a world through hostile surroundings.",
        limits="Jurisdiction can be contested. An impossible order can split authority "
               "between centres, and distant consequences take time to arrive.",
        advancement="Command a principle that remains intelligible outside the authority "
                    "of the familiar world.",
        question="When a shift of seasons saves the coast, how soon does the lord hear "
                 "that the sea's spawning season has been lost?",
        longevity="With a living world bond, 200,000 to 300,000 years are plausible. "
                  "A severed bond can change that prospect abruptly.",
        age_band=(200_000, 300_000),
    ),
    Realm(
        17, "Dao Lord", _HIGHER,
        achievement="A deeply understood principle can be recognised and exercised across "
                    "very different systems of reality.",
        capability="A master of parting can discern where dream meets host and separate "
                   "a plague of dreams from several connected worlds.",
        limits="Union, a hidden continuity or the absence of the relevant distinction "
               "may resist the art. The ethical choice remains with the practitioner.",
        advancement="Establish or transform a governing relation where familiar applications "
                    "of the attained Dao fall short.",
        question="What happens to people who have lived as both dream and host for generations?",
        longevity="A Dao sustained across worlds may support 2,200,000 to 3,600,000 years. "
                  "A fracture in understanding threatens the bond.",
        age_band=(2_200_000, 3_600_000),
    ),
    Realm(
        18, "Dao Sovereign", _HIGHER,
        achievement="An attained principle can establish a previously impossible relation "
                    "or change how existing laws meet.",
        capability="A sovereign can open an interval for a dying world to pass its memories "
                   "to a newborn world.",
        limits="A change needs a means of transmission and a cost of transition. It "
               "may benefit opponents or destroy the source of the sovereign's own renewal.",
        advancement="Maintain a coherent self capable of renewal through loss of ordinary "
                    "supports of age and embodiment.",
        question="Who can read the inherited memories, and can a later world refuse them?",
        longevity="An enduring relation between laws may sustain 32,000,000 to 50,000,000 years "
                  "through the dissolution of successive worlds.",
        age_band=(32_000_000, 50_000_000),
    ),
    Realm(
        19, "Immortal Realm", _HIGHER,
        achievement="The self can renew beyond ordinary ageing and embodiment under "
                    "specific attained conditions.",
        capability="An immortal may gather again around a note surviving throughout a "
                   "world or return by a cultivated connection through reflections.",
        limits="A return requires the established means in core §40. Losing the final "
               "support can be lasting, and surviving a calamity can still cost an age of recovery.",
        advancement="Act or persist beyond a fundamental condition that still defines "
                    "this immortal existence.",
        question="Which reflection still reaches the continuing self, and what material "
                 "and time would a return require?",
        longevity="Ordinary ageing sets no natural end while the attained conditions hold.",
    ),
    Realm(
        20, "Transcendent Realm", _HIGHER,
        achievement="The practitioner has crossed a named condition that once governed "
                    "even their immortal existence. Establish what still binds them.",
        capability="Beyond the familiar sequence of time, one shelter might endure "
                   "through the endings of many universes.",
        limits="Reach depends on actual relationships. A companion may still require "
               "protection. Changing history requires a means and an account of affected "
               "pasts, memories and evidence.",
        advancement="Carry a freedom through a pair of anchors so another person can "
                    "use it while the source is absent.",
        question="How can someone still inside ordinary time enter the shelter, spend "
                 "an interval there and find the way home?",
        longevity="Where the relevant clock no longer governs, leave the conventional "
                  "maximum age undefined.",
    ),
    Realm(
        21, "Heaven Thread", _ORIGIN,
        achievement="A law once inseparable from the cultivator now holds between two "
                    "independently witnessed anchors.",
        capability="A ferryman walks a rope through a stretch of missing time. Silk from "
                   "the other bank marks when the next traveller may step onto it.",
        limits="A severed end stops new crossings. Account for travellers caught in flight, "
               "which objects the thread can bear and who knows the landing signal.",
        advancement="Let an exchange survive the loss of its strongest anchor by rerouting "
                    "through a third world.",
        question="What still arrives on the far bank when the ferryman goes home?",
        longevity="An anchored interval can outlast its maker's ordinary body. Establish "
                  "where the maker's own continuity rests.",
    ),
    Realm(
        22, "Constellation Weaving", _ORIGIN,
        achievement="A cluster of worlds can redirect its exchanges around a missing node "
                    "without losing the identity of what each carries.",
        capability="A courier sends the same warning by two stars. A village burns only one "
                   "signal fire even if both messages arrive.",
        limits="The surviving route has its own capacity and local clock. Sending the same "
               "grain by two roads never doubles the harvest.",
        advancement="Redirect a common current through several clusters while maintaining "
                    "the return flow downstream.",
        question="Which island receives the last measure of rain if the shortest road goes dark?",
        longevity="Renewal can pass to a surviving star only for as long as the necessary "
                  "return journey remains possible.",
    ),
    Realm(
        23, "Star Sea Regent", _ORIGIN,
        achievement="The practitioner steers shared currents through multiple clusters and "
                    "can return a diverted flow without starving the next catchment.",
        capability="A regent turns a stellar tide into a road for a migration of lantern whales "
                   "and leaves enough current for the winter hatch.",
        limits="Other regents may share the same tide. Depleting the nursery can break a "
               "route an entire civilisation will need in its next season.",
        advancement="Keep differently timed Star Seas in a workable relation through a "
                    "change in their relative rates.",
        question="What holds the road open when the migrating herd finally turns upstream?",
        longevity="A succession of stellar seasons can restore a regent. A stranded tide "
                  "may leave a body ageing on an unfamiliar shore.",
    ),
    Realm(
        24, "Heaven Axis", _ORIGIN,
        achievement="A common point of reference relates independent histories across Star "
                    "Seas even while the rate of one changes.",
        capability="Two bells permit physicians to exchange a pulse reading between a sea of "
                   "swift seasons and a sea in the middle of its first dawn.",
        limits="A reference can align an observation only where its evidence arrives. A "
               "change of clock leaves the days already lived intact.",
        advancement="Bind a tested exception to the boundary of an entire universe, "
                    "including a way to recognise where it ceases.",
        question="Who knows the bells have drifted apart before a new signal arrives?",
        longevity="Different bodies may age by different clocks. Establish which relation "
                  "preserves the continuing person.",
    ),
    Realm(
        25, "Universe Sovereign", _ORIGIN,
        achievement="An exception to the common order of a universe can be held across its "
                    "constituent Star Seas and withdrawn at a defined boundary.",
        capability="A sovereign grants safe passage to the final breath of every dying sun "
                   "along the roads leading to a particular sanctuary.",
        limits="A sovereign needs a means to reach each participating order. An isolated "
               "enclave or an older sanctuary may resist the exception.",
        advancement="Carry the meaning of a law into a universe whose underlying order "
                    "cannot express its original form.",
        question="Which parts of the sanctuary still follow the exception after the boundary moves?",
        longevity="The governed order can shelter a lifetime across stellar extinctions. "
                  "Continuity through the loss of that order needs its own proof.",
    ),
    Realm(
        26, "Myriad Heavens", _ORIGIN,
        achievement="A law can take different forms across universes within one multiverse "
                    "while preserving a chosen invariant on return.",
        capability="In one heaven an oath survives as music, in another as a sequence of "
                   "seasons. Both recognise the same release from its terms.",
        limits="An untranslated condition may lose its force. A covenant that carries a "
               "promise may leave names, languages and enforcement on the first shore.",
        advancement="Preserve an identified continuity through the dissolution and renewal "
                    "of the order that once carried it.",
        question="How can the second heaven distinguish an oath faithfully returned from a copy?",
        longevity="An existence sustained in several heavens depends on which parts of "
                  "the self survive each translation.",
    ),
    Realm(
        27, "Samsara Weaver", _ORIGIN,
        achievement="A selected continuity survives a full cycle of dissolution and "
                    "renewal with its losses and witnesses still distinguishable.",
        capability="A keeper carries an unfinished funeral song into the next cosmic spring "
                   "and returns the final verse to its surviving singer.",
        limits="A surviving song cannot by itself restore a singer. The actual fate of a "
               "soul still follows core §40, including irreversible loss.",
        advancement="Carry a supported relation across the divide between two multiverses "
                    "that do not share a cycle of renewal.",
        question="Which witnesses can recognise the traveller after the old calendar has ended?",
        longevity="A cycle may span the rise and passing of universes. Trace each recovery "
                  "to what actually crossed the interval.",
    ),
    Realm(
        28, "Lord of Many Shores", _ORIGIN,
        achievement="A relay between independent multiverses can uphold a specific "
                    "exchange despite incompatible origins and histories.",
        capability="A convoy of refugees keeps its separate calendars and family rolls "
                   "through a relay between two otherwise unrelated creations.",
        limits="Each receiving shore must have a viable landing. The Many Shores has no "
               "known final inventory and the title confers no claim over every reality.",
        advancement="Establish the first stable relation in a region of the Unformed "
                    "Expanse without assuming that it already has space or sequence.",
        question="What can return if the receiving shore will carry people but refuses their clocks?",
        longevity="Separate multiverses may uphold the same person where a surviving relay "
                  "still carries what renewal requires.",
    ),
    Realm(
        29, "Primordial Embryo", _ORIGIN,
        achievement="A finite seed sustains a first dependable distinction in the Unformed "
                    "Expanse and can shelter a second event there.",
        capability="A potter forms a vessel in which one turn of the wheel reliably follows "
                   "another. A passenger can count a journey inside it.",
        limits="Order is local to the established seed. A passenger reaching outside might "
               "lose sequence, orientation or a route back into its shelter.",
        advancement="Let the seed form a lasting order capable of raising independent "
                    "descendants once its founder withdraws support.",
        question="Which test can a passenger repeat safely on both sides of the rim?",
        longevity="Where time itself is forming, a sequence of verified events may be "
                  "the only meaningful measure of a life.",
    ),
    Realm(
        30, "Origin Ancestor", _ORIGIN,
        achievement="An order of creation can sustain independent descendant realities "
                    "that continue after the founding hand withdraws.",
        capability="The children of an artificial heaven raise a new sky by a method "
                   "their ancestor never learned. Their sky can refuse the ancestral law.",
        limits="Independence permits departure, opposition and loss. An ancestor's own "
               "survival, knowledge and access require a continuing relation to each creation.",
        advancement=None,
        question="What future can the youngest heaven choose that its originator cannot undo?",
        longevity="An ancestry can endure after the individual has ceased. Establish the "
                  "bearer's continuity separately from the survival of the lineage.",
    ),
)


def realm(rank_or_exact_name: int | str) -> Realm:
    """Resolve a canonical rank or exact name. Interpret local titles in play."""
    if type(rank_or_exact_name) is int and 1 <= rank_or_exact_name <= len(REALMS):
        return REALMS[rank_or_exact_name - 1]
    if isinstance(rank_or_exact_name, str):
        for item in REALMS:
            if item.name == rank_or_exact_name:
                return item
    raise ValueError(f"expected a realm rank from 1 to {len(REALMS)} or an exact common name")
