"""A three-seal succession dispute. The words on the motion bind the later choice."""

from dataclasses import dataclass

from .courts import Polity
from .geography import label
from .sovereign_lands import DAY

OPEN = "Seat the gate elder and open the first rubbing to visiting practitioners."
KEEP = "Seat the archive elder and retain the reading for members."
POWERS = ("appoint", "dismiss", "reform", "assess", "examine", "admit", "teach",
          "authorise", "treat", "command", "spend", "table", "procedure", "chair seal")
ACTIONS = {
    "advocate": (20, "Present a case to the master before the council vote."),
    "council": (0, "Read the votes posted by the three seals."),
}


def _winner(c, school):
    row = c.courts.motion(school + "/succession")
    if row.closed is None or row.text != OPEN or row.fallback != KEEP:
        return None
    return school + ("-gate" if row.passed else "-archive")


@dataclass(frozen=True, slots=True)
class SeatElder:
    school: str

    def __post_init__(self):
        label(self.school)

    def validate(self, c, body, place):
        row = c.courts.motion(self.school + "/succession")
        if (row.polity != self.school or row.text != OPEN or row.fallback != KEEP
                or place != c.institutions.get(self.school).seat):
            raise ValueError("the council must decide these terms at its own seat")

    def claims(self, c, body, place):
        return ("master/" + self.school, "person/" + self.school + "-gate",
                "person/" + self.school + "-archive")

    def blocked(self, c, body, place, protected):
        s, old = self.school, c.people.owner(body)
        new = _winner(c, s)
        if not new or new in protected or old in protected:
            return "A closed sitting and two independent officers are needed."
        chair = c.institutions
        if (chair.get(s).seat != place or chair.members(s, "sect master") != {old}
                or not all(chair.has(s, old, p) for p in ("appoint", "procedure"))
                or not chair.has(s, new, "teach") or new not in chair.members(s, "elder")):
            return "Neither a vacant seal nor a missing elder can transfer the office."
        vote = next((v for v in reversed(c.courts.motion(s + "/succession").votes)
                     if v.by == new), None)
        stance = next((p.stance for p in reversed(c.courts.movement(s + "/access").history)
                       if p.person == new), None)
        if (not vote or vote.choice != ("yes" if new.endswith("-gate") else "no")
                or stance != ("join" if new.endswith("-gate") else "oppose")):
            return "The chosen elder has not personally stood for this office."
        try:
            c.harvest._present(new, place)
            now = c.reading("sky")
            if c.people.owner(new) != new or any(book.busy(new, "sky", now, now + 1)
                    for book in (c.calendar, c.rosters, c.forces, c.districts)):
                return "The chosen elder is unavailable."
        except (KeyError, ValueError):
            return "The chosen elder is absent."
        if s + "/transfer" in chair._decisions:
            return "The seat has already passed."
        return ""

    def apply(self, c, body, place, key, reason):
        if issue := self.blocked(c, body, place, c.background.protected()):
            raise ValueError(issue)
        s, old = self.school, c.people.owner(body)
        new = _winner(c, s)
        chair = c.institutions
        row = c.courts.motion(s + "/succession")
        result = row.text if row.passed else row.fallback
        chair.decide(s + "/transfer", s, by=old, power="procedure", question=row.scope,
                     procedure="Two of three seats", result=result, reason=reason,
                     evidence=(s + "/succession",), implementation="procedure")
        chair.grant(s, new, "sect master", by=old, powers=POWERS, reason=result)
        chair.grant(s, old, "grand elder", by=old, powers=("teach",), reason="Retired to teaching.")
        chair.leave(s, new, "elder", by=new, reason="Took the master's seat.")
        chair.leave(s, old, "sect master", by=old, reason=result)
        chair.implement(s + "/transfer", by=new, outcome=result)
        return result


BACKGROUND = (SeatElder,)


def setup(c, town, advocate):
    from .background import Ambition, Ballot, CountVotes
    from .motives import View
    from .relationships import Response
    from .personality import Goal
    s = town.prefix + "/jade"
    motion, master = s + "/succession", s + "-master"
    place = town.site("compound")
    c.courts.charter(s, Polity("Three seated seals", "The courtyard school",
                               "The public roll has only one copy.", "A majority of three."))
    c.courts.procedure(s, "succession", ("gate seal", "archive seal", "chair seal"),
                       by=master, reason="The two teaching lines have separate votes.", threshold=2)
    c.courts.move(motion, s, "succession", OPEN, by=master, fallback=KEEP)
    c.courts.organise(s + "/access", s, "The first rubbing is reserved for sworn pupils.")
    for side, text in (("gate", OPEN), ("archive", KEEP)):
        c.relationships.watch(master, Response(
            "speech", s + "/case", side, "A practitioner pleaded this case in person.",
            toward=advocate, subject=s + "/brief", words=text))
    now = c.reading("sky")
    first = now // DAY * DAY + 17 * 60
    if first <= now:
        first += DAY
    for role, choice, motive, offset, why in (
        ("gate", "yes", "teaching", 0, "Travellers need a defence against the river current."),
        ("archive", "no", "stewardship", 8, "A wet copy once cost the school its last commentary."),
    ):
        elder = s + "-" + role
        c.courts.participate(s + "/access", elder, "join" if choice == "yes" else "oppose",
                             interest=why, action="Stand for the next term under this seal.")
        vote = Ballot(s, motion, role + " seal", choice, OPEN)
        c.personality.pursue(elder + "/vote", elder, place, (Goal(why, motive, (vote,)),),
                             first=first + offset, reason=why)

    def ballot(answer):
        return Ballot(s, motion, "chair seal", answer, OPEN)

    c.personality.pursue(master + "/vote", master, place, (
        Goal("Support a witnessed public lesson", "teaching", (ballot("yes"),),
             requires=(View(advocate, s + "/case", "gate"),)),
        Goal("Keep the original safe", "stewardship", (ballot("no"),)),
    ), first=first + 16, reason="Require a public advocate before releasing the rubbing.")
    for key, task, at, why in (
        ("count", CountVotes(s, motion, OPEN, wait_for_all=True), first + 24, "Count the three seals."),
        ("seat", SeatElder(s), first + 3 * DAY + 50, "Install the willing elder after three days."),
    ):
        c.background.plan(s + "/" + key, Ambition(master, place, why, (task,)), first=at, reason=why)


def opened(c, school):
    row = c.institutions._decisions.get(school + "/transfer")
    return bool(row and row.carried_out is not None and row.result == OPEN)


def guide(c, town, body):
    s = town.prefix + "/jade"
    if c.institutions.active(s):
        yield "council  ·  Which elder will hold the Jade seal?"
        if (c.intervals.next_at(s + "-master/vote") is not None
                and not c.social.standing(s + "-master", c.people.owner(body)).get(s + "/case")):
            yield "advocate --option gate|archive  ·  Defend open teaching or custody, 20 min"


def check(c, town, body, action, option):
    from .sect_play import available
    s = town.prefix + "/jade"
    if action == "council":
        if option:
            raise ValueError("the public sitting takes no option")
        return
    master = s + "-master"
    due = c.intervals.next_at(master + "/vote")
    span = c.intervals.current()
    start = span.start if span else c.reading("sky")
    if (option not in ("gate", "archive") or due is None or start + 20 >= due
            or not c.institutions.has(s, master, "chair seal")
            or c.social.standing(master, c.people.owner(body)).get(s + "/case")):
        raise ValueError("make one case for gate or archive before the chair votes")
    available(c, town, body, master, 20)


def finish(c, town, body, action, option, event, *, start):
    s = town.prefix + "/jade"
    if action == "advocate":
        who = c.people.owner(body)
        c.scenes.say(event, body, s + "/brief", OPEN if option == "gate" else KEEP,
                     source=c.people.person(who).name, to=(s + "-master",), recognised_by=(s + "-master",))
        c.courts.participate(s + "/access", who, "join" if option == "gate" else "oppose",
                             interest="Reading access", action="Presented evidence to the chair.")
        return "The chair heard your case. Each seal still has its own vote."
    row = c.courts.motion(s + "/succession")
    lines = [OPEN, KEEP]
    lines.extend(f"{v.seal} · {v.choice}" for v in row.votes)
    if not c.institutions.active(s):
        lines.append("The school has since dissolved.")
    elif row.closed is None:
        lines.append("The sitting remains open.")
    elif s + "/transfer" not in c.institutions._decisions:
        lines.append("The count favoured the gate." if row.passed else "The archive won the count.")
        lines.append("No transfer has been recorded.")
    else:
        lines.append(c.institutions.decision(s + "/transfer").outcome)
    return "\n".join(lines)
