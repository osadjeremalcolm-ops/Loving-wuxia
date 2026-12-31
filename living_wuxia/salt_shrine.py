"""X.13. Two explanations for what happened on a market morning."""

from .arts import Ability
from .chronicle import Chronicle
from .geography import Place
from .heaven import Office
from .identity import Body, Person
from .reserves import Reserve


def salt_shrine() -> Chronicle:
    """One night after the petitioner spoke into a painted ear."""
    c = Chronicle()
    c.add_world("flats", reading=7 * 60)
    c.atlas.add_place("salt", Place("flats", "The painted ear",
                                    landmarks=("A half-buried tree", "A bowl of bark slips")))
    human = Body("Human", senses=("sight", "hearing"))
    for key, name, work in (("petitioner", "Ge Shen", "Salt raker"),
                            ("friend", "Qu Lin", "Lamp maker"),
                            ("priest", "Master Zou", "Priest"),
                            ("painter", "Little Yu", "Painter")):
        c.people.add_person(key, Person(name, occupations=(work,)), human, place="salt")
    c.people.add_person("tree", Person(
        "Bitter Well", spiritual_source="The old root drinks the wash from painted bark.",
        development="Once it waited eagerly for a market day. Now it counts the days of rest.",
    ), Body("Awakened salt tree", senses=("scent", "pressure")), place="salt")
    c.heaven.install("shrine", Office(
        "Keeper of the painted ear", ("salt",), ("collect the offering",),
        "Receive a copper for a bark slip.", "The market household leases the shrine.",
        "The lease gives the keeper no power over dreams.",
    ), holder="priest", reason="The salt merchants witnessed the lease.")
    c.social.confide("ox", "petitioner", "friend", "The white ox has my mother's hands.",
                     understood="Shen has seen the same animal every night.",
                     source="Ge Shen on the way to the shrine")
    c.heaven.offer("bark", "petitioner", "Let me sleep without the ox.",
                   offering="A copper and a painted slip buried in salt.", person="tree")
    trace = c.social.observe("ox", "painter", "Through a knothole in the partition",
                             "A white ox with a woman's hands.")
    slip = c.social.relay("ox", "painter", "priest", "A white ox with fingers instead of hooves.",
                          source="Yu's brush on bark", previous=trace)
    c.social.relay("ox", "priest", "petitioner", "A spirit tells me you fear a white ox with hands.",
                   source="Master Zou", previous=slip)
    c.heaven.sign("voice", "salt", "Zou names the beast before the offering is buried.",
                  causes=("The partition carries words.", "Zou reads Yu's painting under the tray."),
                  effects=("Shen pays a copper.",), office="shrine", power="collect the offering")
    c.heaven.receive("bark", "tree", sense="scent", via="Ink on the buried bark",
                     heard="The blade of her brush smells of salt. Four fingers and a thumb.")
    c.reserves.set("tree", "rest", Reserve(2, 2, 1), reason="Two nights since market day")
    c.arts.define("bear", Ability(
        "The Sleeper Below", "A root took up the ink of a sleeper's fear.",
        "Curl a fine root around the picture.", "The dream on one bark slip",
        "The tree dreams in the sleeper's place.", "One night of rest.",
        "Until the ink is released.", "An unpainted slip carries no dream.",
        "Let the dream go at dawn.", senses=("scent",), requires=("painted bark",),
    ), costs={"rest": 1})
    c.arts.learn("tree", "bear", evidence="A root once dreamt of the sea for a sailor.")
    c.arts.invoke("night", "bear", "tree", target="The ox on Shen's slip",
                  conditions=("painted bark",), result="The root takes the ox into its sleep.")
    c.advance(24 * 60)
    c.heaven.sign("quiet", "salt", "Shen wakes without the ox.",
                  causes=("The root now carries the dream.",), petition="bark",
                  effects=("The root taps on the floor beside Yu's bed.",))
    c.people.perceive("painter", "hearing", "floor", "Under the cot",
                      "Five taps. A rest. Five more, like fingers walking.")
    c.tell("petitioner", "sleep", "At sunrise",
           "You slept until the rakers knocked. No hooves, no hands. Yu has come to your door.")
    return c


def close_shrine(c: Chronicle) -> None:
    """One possible market decision. Neither the fraud nor the lease sustained the dream."""
    if c.heaven.holder("shrine") != "priest":
        raise ValueError("the priest no longer holds the lease")
    c.heaven.transfer("shrine", None, reason="The salt merchants lift the false partition.",
                      support="Zou goes home to the family lampshop.")
    if (c.people.experience("petitioner").state == "active"
            and c.people.owner("petitioner") == "petitioner"
            and c.atlas.position("petitioner") == "salt"
            and "sight" in c.people.body("petitioner").senses
            and c.people.mind("petitioner").can_sense("petitioner")):
        c.social.observe("ox", "petitioner", "The exposed partition",
                         "A speaking tube ends at Yu's stool. The slips fit under Zou's tray.",
                         inference="The priest could have read a painting.")


def follow_root(c: Chronicle, body: str) -> int:
    """Trace the tapping under Yu's cot. Leave the witness to interpret the marks."""
    who = c.people.owner(body)
    if (not c.arts.active("night") or c.atlas.position(body) != "salt"
            or "sight" not in c.people.body(body).senses
            or not c.people._active(who).mind.can_sense(body)):
        raise ValueError("a witness needs a view of the dreaming root")
    return c.social.observe("ox", who, "Under the salt crust",
                            "A root curls around the bark. Each time it knocks, the ox on the "
                            "slip lifts one ink-black finger.")


def release_dream(c: Chronicle) -> None:
    """Bitter Well elects to let go. The sleeper's next night is still ahead."""
    if (c.atlas.position("tree") != "salt"
            or not c.people._active("tree").mind.can_direct("tree")):
        raise ValueError("Bitter Well must be able to uncurl the root")
    c.arts.end("night", reason="Bitter Well uncurls its root and lets the ink run out.",
               remains="Four lines and a thumb dry in the salt.")
