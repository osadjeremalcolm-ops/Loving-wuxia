"""Civil life along the roads. Each new place has its own roll, court and school.

Generation records the local situation through the same services as a hand-built
settlement. The neighbours' signatures, new pupils and judgments remain open.
"""

from dataclasses import dataclass
from random import Random

from .admissions import Opening, Standard
from .courts import Polity
from .diplomacy import Compact, Mandate
from .geography import Claim
from .identity import Community, Person, Practice
from .institutions import Institution
from .justice import Suit
from .organisations import MemberGroup
from .origin_peoples import KIN, body
from .personality import Temperament


@dataclass(frozen=True, slots=True)
class _Tradition:
    emblem: str
    work: str
    custom: str
    discipline: str
    trial: tuple[str, str]
    duty: str
    landmark: str
    testimony: tuple[str, str]


_TRADITIONS = {
    "orchard": _Tradition(
        "Green Apricot", "orchard grafting", "The first fruit goes to whoever found the scion.",
        "Falling Blossom Step", ("cross the blossom cloth", "leave the pollen lines unbroken"),
        "Collect seed for the nursery.", "the old grafting bench",
        ("There were practice cuts on the last sound lengths of stock.",
         "Those branches were set aside for the grafting lesson. Ask the nursery.")),
    "steppe": _Tradition(
        "White Mane", "pasture rotation", "Returning riders leave a spare tether on the west post.",
        "Rider's Breath", ("match a cantering rhythm", "hold a low note as the pace changes"),
        "Check the night ropes.", "the last tether post",
        ("A herd came loose where the pupils cut through our ropes.",
         "The rope had frayed through. A pupil tied off the end before the foals got out.")),
    "tidal": _Tradition(
        "Moon Shell", "tide keeping", "People sign a rescue book with the name of their boat.",
        "Turning Current", ("read a submerged pennant", "return a float against the ebb"),
        "Mark the height of the evening tide.", "the stranded beacon",
        ("The floats blocked the repair punt until half tide.",
         "Our line marked the only channel deep enough for that punt.")),
    "kiln": _Tradition(
        "Red Glaze", "saggar making", "Every firing leaves a small empty space for a stranger's cup.",
        "Quiet Furnace", ("find a draught by its sound", "steady the flame through a shutter change"),
        "Sort cracked kiln furniture.", "the clinker ramp",
        ("The school left the bottom shutter wedged open all night.",
         "We found a cracked hinge when we arrived in the morning.")),
    "heights": _Tradition(
        "Long Vane", "rigging windbreaks", "Each household flies the ribbon of a missing traveller.",
        "Sky Anchor", ("judge a gust from the vanes", "keep a plumb line still through it"),
        "Patch the shelter sails.", "the outer anchor ring",
        ("The class ropes wore through the copper lining.",
         "We took the ropes down before the wind rose. The ring was bare.")),
    "forest": _Tradition(
        "Twin Leaf", "tending seed groves", "A listener names the parent tree before telling a story.",
        "Root Listening", ("locate a hollow by vibration", "trace the deeper root around it"),
        "Clear deadwood from the nursery.", "the lightning stump",
        ("The pupils rang the wood until the wound opened again.",
         "Half the seam was open before we tapped it.")),
    "river": _Tradition(
        "Seven Oars", "ferry work", "Boat crews call the names of all aboard before pushing off.",
        "Hollow Reed", ("hear a split in a sounding pole", "bring a full bowl across a rocking deck"),
        "Read the depth marks at dusk.", "the broken landing",
        ("The school tied up where the carpenters needed to work.",
         "The boat was holding the loose planks against the bank.")),
    "karst": _Tradition(
        "Deep Bell", "spring surveying", "The guide entering a cave last carries the first lamp out.",
        "Stone Echo", ("count the returning tones", "distinguish a side chamber from an open shaft"),
        "Keep a second copy of the cave chart.", "the stone throat",
        ("We heard three calls after we hung the warning lamp.",
         "The last two calls were echoes. There was nobody left inside.")),
}

# Local procedure determines how many independent seals can change the common use.
_GOVERNMENTS = (
    ("Ward Assembly", "Hearths elect a speaker.", "Outer farms often miss the vote.", 2),
    ("Three Keys Court", "The three officers rotate the chair.", "A single absence can stall a vote.", 3),
    ("Wayhouse Bench", "Guides choose a chair each season.", "Newcomers have no vote.", 2),
)


def _residents(c, land, rng, local, family, work, discipline):
    p = land.prefix
    names = rng.sample(("Jian", "Kang", "Min", "Ru", "Shu", "Tian", "Wei", "Yun", "Zhen"), 3)
    surnames = rng.sample(("Bao", "Cui", "Fang", "Gu", "He", "Ji", "Luo", "Sun", "Tong", "Yu"), 2)
    steward, elder, tutor = p + "/steward", p + "/elder", p + "/tutor"
    for i, (who, trade, motives, age, rank) in enumerate((
        (steward, "Ward steward", ("safe roads", "recognition"), rng.randint(32, 58), 0),
        (elder, work, ("family", "custody"), rng.randint(55, 74), 0),
        (tutor, discipline, ("pupils", "access"), rng.randint(36, 68), rng.choice((1, 1, 2))),
    )):
        # The household recognises the elder and the tutor as kin. Office
        # and martial proficiency are recorded separately from that tie.
        kind = land.form if i != 1 or rng.randrange(2) else "human"
        kin = KIN[kind]
        resident = Person(
            surnames[int(i != 0)] + " " + names[i], homes=(land.town,),
            communities=(local, family) if i else (local,), households=(family,) if i else (),
            languages=(land.language,), occupations=(trade,), familiar_skills=(trade,),
            citizenship=(land.name,))
        form = body({"people": kind, "appearance": rng.choice(kin.appearances)})
        c.people.add_person(who, resident, form, place=land.town, reason="Current local register.")
        c.longevity.register(who, age, reason="Age declared on the roll.")
        c.souls.trace(who, who, basis="One independent resident on the roll.")
        c.personality.set(who, Temperament(motives), reason="Priorities in the shelter debate.")
        c.people.set_practice(who, trade, Practice(True, teaching=who == tutor, available=True),
                              reason="Long practice in the district.")
        c.progression.establish(who, rank, basis="Earlier demonstrations at the hall." if rank
                                else "No established cultivation.", functions=(trade,) if rank else ())
    c.relationships.follow(steward, elder, tutor)
    c.households.recognise(family, elder, tutor, "sworn kin", evidence="Two names on the hearth deed.")
    c.households.divide(family, {"family archive": elder, "practice yard": tutor},
                        evidence="The deed separates the archive and yard.")
    c.social.record(tutor, elder, "instruction", "Taught me to spot a false mark.",
                    reason="Shared training before the school opened.")
    return steward, elder, tutor


def _school(c, land, rng, t, local, tutor):
    p = land.prefix
    school, trial, opening = p + "/sect", p + "/trial", p + "/opening"
    c.institutions.found(school, Institution(
        t.emblem + rng.choice((" Hall", " Sect", " Lodge")), "local martial school", land.town,
        "Train guides and keep the public shelter.", "Guide fees and board in kind.",
        "Resident students", t.custom, teaching=t.discipline, community=local),
        founder=tutor, reason="The current teaching charter.", powers=("appoint", "examine", "sign", "reform"))
    # Unnamed residents already on the roll are separate from the named teacher.
    places = {"hamlet": 1, "village": 2, "town": 3}[land.size]
    assistants = min(places, max(0, land.population - 3))
    if assistants:
        c.organisations.census(school, (MemberGroup("shelter keeper", 0, assistants, land.town),),
                               source="The shelter pay list excludes the teacher.")
    c.admissions.publish(trial, school, Standard(
        t.discipline, t.trial, "A witnessed demonstration or testimony from a previous teacher."), by=tutor)
    c.admissions.open(opening, school, Opening(
        "outer disciple", places, "Guide trial", "One season of lessons and lodging.",
        (t.duty,), "The next teaching rotation.", requires=(trial,)), by=tutor)
    c.organisations.support(opening, beds=places, meals=places, teaching=places,
                            evidence="A bed, a meal allotment and a teaching turn per place.")


def _charter(c, land, rng, t, local, family, steward, elder, tutor):
    p = land.prefix
    council, clan = p + "/council", p + "/clan"
    style, succession, weakness, threshold = rng.choice(_GOVERNMENTS)
    c.institutions.found(council, Institution(
        land.town_name + " " + style, style, land.town, "Hear petitions and maintain wayhouses.",
        "Shares of market fees.", "Travellers and residents", succession, community=local),
        founder=steward, reason="Renewal of the district charter.",
        powers=("appoint", "procedure", "table", "judge", "execute", "reform", "sign", "ward seal"))
    c.courts.charter(council, Polity("The ward roll names the recognised bench.",
                                   land.name, weakness, succession))
    c.institutions.found(clan, Institution(
        c.people.community(family).name, "sworn clan", land.town, "Keep household deeds.",
        t.work, "Kin and fosterlings", t.custom, community=family),
        founder=elder, reason="Recognition of the hearth deed.", powers=("appoint", "sign", "reform"))
    c.institutions.grant(clan, tutor, "yard keeper", by=elder, reason="The divided hearth deed.",
                         duties=("Maintain the practice yard.",))
    for who, seal in ((elder, "clan seal"), (tutor, "school seal")):
        c.institutions.grant(council, who, seal + " holder", by=steward, powers=(seal,),
                             reason="A separate voice in the shelter vote.")
    c.courts.procedure(council, "shelter", ("ward seal", "clan seal", "school seal"),
                       by=steward, threshold=threshold, reason="Each delegate has one voice.")
    c.atlas.set_claim(p + "/jurisdiction", Claim(land.territory, council, "civil jurisdiction"),
                      reason="The reach of the public bench.")
    c.atlas.set_claim(p + "/custody", Claim(land.wild, clan, "upkeep of " + t.landmark),
                      reason="The household repair book.")
    c.atlas.set_claim(p + "/instruction", Claim(land.wild, p + "/sect", "access for instruction"),
                      reason="The guide school's use of " + t.landmark + ".")


def _shelter(c, land, parent, t, steward, elder, tutor):
    p = land.prefix
    council, clan, school = p + "/council", p + "/clan", p + "/sect"
    compact = p + "/compact"
    c.diplomacy.draft(compact, Compact(
        "Give a witness shelter until the next hearing.", (land.town,), ("witness",),
        "A signed summons.", "Restore the lodging.", requires=("summons",)), (
            Mandate(council, "sign", "Hear the case.", "Public order", "Accept sworn kin as witnesses."),
            Mandate(clan, "sign", "Keep the archive.", "Custody", "Lend the guest room."),
            Mandate(school, "sign", "Protect pupils.", "Safe testimony", "Provide a night watch.")))
    for party, signer in ((council, steward), (clan, elder), (school, tutor)):
        c.diplomacy.sign(compact, party, by=signer, basis="Seal on the shelter register.")

    # A lawful use of the wilds remains contested. Neither testimony proves title.
    c.justice.file(p + "/case", Suit(
        p + "/boundary", land.wild, council, clan, school,
        "A training party must leave room for repairs.", "Two independent accounts.",
        "Reserve " + t.landmark + " for repairs at dawn.", "Our pupils have used it at dawn for years."))
    for witness, account in zip((elder, tutor), t.testimony):
        c.tell(steward, p + "/boundary", c.people.person(witness).name, account)

    if parent is None:
        return
    # The parent may have lost its government. Its signature needs an
    # authorised holder, even if both places previously shared a charter.
    wording = f"Honour summonses for lodging in both {land.town_name} and {parent.town_name}."
    motion, accord = p + "/extension", p + "/accord"
    c.courts.move(motion, council, "shelter", wording, by=steward,
                  fallback="Retain the local compact alone.")
    c.diplomacy.draft(accord, Compact(
        wording, (land.town, parent.town), ("witness",), "A summons from either bench.",
        "Provide another bed.", requires=("summons",)), (
            Mandate(council, "sign", "Offer reciprocal lodging.", "Safe travel", "Supply bedding.", motion),
            Mandate(parent.prefix + "/council", "sign", "Review the shelter terms.",
                    "Hearing costs", "Receive visiting witnesses.")))
    for who, seal in ((steward, "ward seal"), (elder, "clan seal"), (tutor, "school seal")):
        c.courts.vote(motion, seal, "yes", by=who, reason="Terms cover visitors in both directions.")
    c.courts.close(motion, by=steward, reason="The three seals agree.")
    c.diplomacy.sign(accord, council, by=steward, basis="This bench's sealed copy.")


def settle(c, land, parent=None):
    """Register a new local society. The caller places the district and its sites first."""
    p = land.prefix
    t = _TRADITIONS[land.biome]
    rng = Random(land.seed + "/society")
    local, family = p + "/locals", p + "/kindred"
    c.people.add_community(local, Community(
        land.town_name, places=(land.territory,), languages=(land.language,),
        sustenance=t.work, learning=t.discipline, customs=(t.custom,)), reason="Ward register.")
    c.people.add_community(family, Community(
        t.emblem + rng.choice((" Kindred", " Hearth", " Clan")), places=(land.town,),
        languages=(land.language,), households="Sworn and foster kin share the hearth register.",
        customs=(t.custom,)), reason="The current hearth deed.")
    delegates = _residents(c, land, rng, local, family, t.work, t.discipline)
    _school(c, land, rng, t, local, delegates[2])
    _charter(c, land, rng, t, local, family, *delegates)
    _shelter(c, land, parent, t, *delegates)


def society_view(c, land):
    """The public board. Exclude testimony, deliberations and unannounced vacancies."""
    p = land.prefix
    council, school = p + "/council", p + "/sect"
    lines = list(c.people.community(p + "/locals").customs[:1])
    if c.institutions.active(council) and c.diplomacy.state(p + "/compact") == "in force":
        lines.append("A notice promises lodging to summoned witnesses.")
    if (c.institutions.active(school) and
            c.admissions.current_opening(school, "outer disciple") == p + "/opening"):
        first, second = c.admissions.standard(p + "/trial").criteria
        lines.append(f"The {c.institutions.get(school).name} trial asks you to {first} and {second}.")
    return " ".join(lines)
