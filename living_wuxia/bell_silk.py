"""XVII.9–10. Two days for one note, a lost string and a question of fair play."""

from .bouts import Terms
from .chronicle import Chronicle
from .endurance import Injury, Pace
from .geography import Place
from .identity import Body, Person
from .intervals import Turning
from .reserves import Reserve


def bell_silk():
    c = Chronicle()
    c.add_world("vale", reading=360)
    c.atlas.add_place("arch", Place("vale", "The arch of a hundred bells"))
    for key, name, form in (("singer", "Red Plum", "Silkworm spirit"),
                            ("drummer", "Hollow Heel", "Stone hare"),
                            ("judge", "Ember", "Kiln keeper")):
        c.people.add_person(key, Person(name), Body(form, senses=("sight", "hearing")),
                            place="arch")
    for body, cost in (("singer", 1), ("drummer", 2)):
        c.reserves.set(body, "breath", Reserve(15, 15, cost),
                       reason="A full night's sleep. Measured at the morning rehearsal.")
    c.bouts.challenge("bells", "singer", "drummer", Terms(
        "arch", "Decide which sound will open the fair.",
        "Ring the white bell by sympathetic vibration.",
        "Voice or drum from dawn to noon. Sleep and work until the next dawn.",
        "Touching the arch or bell.", "A returning note can catch in a thread.",
        "The losing musician owes the other a dance.", "judge"))
    for body in ("singer", "drummer"):
        c.bouts.answer("bells", body, "accept")
    c.bouts.start("bells", position="Opposite ends of the arch. Silk laid along the ground.")
    c.intervals.begin("music", "singer", 360 + 2 * 1440 + 360,
                      activity="Play until the third noon, resting between sessions.",
                      limits="Only the opening register.", interrupt_for="A bell, rebounding "
                      "tone or a call from the judge.")
    c.intervals.schedule("echo", Turning("vale", 360 + 2 * 1440 + 30,
                                         "One false overtone", "What can still sound?"))
    voice = Pace("singer", "breath", 60, draw=1, uses=("opening note",))
    drum = Pace("drummer", "breath", 60, draw=2, uses=("drum",))
    for day in range(2):
        noon = 720 + day * 1440
        c.endurance.step(f"song-{day}", voice, drum,
                         until=noon, reason="Vary the opening note through the morning.")
        c.bouts.exchange("bells", "pause", "No bell by noon. Return at dawn.")
        c.endurance.step(f"sleep-{day}", Pace("singer", "breath", 180, restore=1),
                         Pace("drummer", "breath", 90, restore=1), until=noon + 1080,
                         reason="A quiet shift at the fair, supper, sleep and breakfast.")
        c.bouts.exchange("bells", "resume", "The judge lifts the lantern.")
    c.endurance.step("third", voice, drum, reason="A low duet at daybreak.")
    c.bouts.exchange("bells", "pause", "A broken thread. No white bell yet.",
                     position="Both musicians keep their feet. The drumhead still hums.",
                     witnesses=("judge", "drummer"))
    c.endurance.injure("singer", "thread", Injury(
        "Silver throat string", "The upper note sounds in two places.",
        "The arch reflected a low tone along a buried silver wire.",
        "The high part splits. Speech and the lower register are clear.",
        "A high trill could unspool the string.", "The loose thread rests in a reed case.",
        "Listen for a single echo after the silk is joined.", blocked=("high trill",)),
        evidence="Two loops of snapped silver still hum against the wire.")
    c.people.perceive("singer", "hearing", "string", "The torn string",
                      "Your high note splits. The low note holds.")
    c.people.perceive("drummer", "hearing", "bells", "Across the arch",
                      "One voice came from two places.")
    c.intervals.resolve("echo", "The outer string snapped. Both players can still compete.",
                        interrupt="Consider another approach or yield.")
    c.scenes.say("dance", "drummer", "dance",
                 "You can still sing bass. Or are you that keen to dance with me?",
                 source="Hollow Heel", to=("singer",), witnesses=("judge",))
    c.scenes.pause("singer", "One thread curls inside the reed case. Your low note holds. "
                   "Ember keeps the lantern down. The white bell hangs quite still.",
                   location="Third dawn · The arch of a hundred bells",
                   company=(("judge", "Ember"), ("drummer", "Hollow Heel")), last="dance")
    return c
