"""A lantern watch, freely chosen ties, and what the neighbours repeat at home."""

from .background import Ambition, Recount
from .identity import Community
from .relationships import Response
from .sovereign_lands import DAY


ACTIONS = {
    "talk": (5, "Ask how your neighbour is keeping."),
    "lendhand": (30, "Take half an hour of lantern watch together."),
    "rivalry": (10, "Suggest a friendly rivalry in solving lantern riddles."),
    "mock": (1, "Ridicule your neighbour's work."),
    "apologise": (5, "Apologise for mocking their work."),
    "swear": (15, "Offer sworn siblinghood. Either sibling can refuse a favour or leave."),
    "part": (5, "End the sworn sibling bond."),
}
_WORDS = {
    "talk": "How are things with you?",
    "lendhand": "I'll mind the lanterns with you.",
    "rivalry": "Shall we be rivals, each trying to solve the other's lantern riddles?",
    "mock": "Even a straw dummy could do your work better.",
    "apologise": "I was wrong to mock your work. I'm sorry.",
    "swear": "Let's be sworn siblings. Either of us can refuse a favour or leave the bond.",
    "part": "I release us both from our sibling oath.",
}
_NEIGHBOUR = {"elder": "heir", "heir": "partner", "partner": "elder"}
_GOSSIP = {
    "grudge": ("scornful", "said a straw dummy would do my work better."),
    "guarded": ("contrite", "came back and apologised for the insult."),
    "friend": ("steadfast", "has kept the lamps with me on different days."),
}


def setup(c, town, cast):
    c.people.add_community(town.prefix + "/lanterns", Community(
        town.motif + " Lantern Circle", places=(town.site("quay"),),
        customs=("Two names on one lantern strip, either free to tear it.",)),
        reason="The watch keeps a register of sworn kin.")
    for who in cast.values():
        # Prospective reactions. Each listener weighs the testimony separately
        # from their own experience, and retains all earlier encounters.
        def watch(action, view, reason, **options):
            c.relationships.watch(who, Response(
                "speech", "friendship", view, reason, subject=who + "/" + action,
                words=_WORDS[action], **options))

        watch("talk", "acquaintance", "We spoke face to face.")
        watch("mock", "grudge", "They mocked my livelihood.", previous=None)
        watch("apologise", "guarded", "They owned the insult. I'll judge what follows.",
              previous="grudge")
        for prior in ("guarded", "acquaintance"):
            watch("lendhand", "friend", "They came back for another watch after a full day.",
                  previous=prior, after=2, gap=DAY)
        for view, _ in _GOSSIP.values():
            c.relationships.watch(who, Response(
                "report", "ward reputation", view, "Someone at home described their encounter.",
                subject=town.prefix + "/word/" + view, previous=None))


def _home_story(c, town, who, owner, event, view):
    """One opportunity for a firsthand witness to tell one neighbour by the hearth."""
    role = who.rsplit("/", 1)[-1]
    if role not in _NEIGHBOUR or c.atlas.position(who) != town.site("homes"):
        return
    guest = town.prefix + "/" + _NEIGHBOUR[role]
    if c.people._owners.get(guest) != guest or guest == owner:
        return
    report, detail = _GOSSIP[view]
    retell = Recount(guest, owner, "speech", town.prefix + "/word/" + report,
                     f"{c.people.person(owner).name} {detail}", c.people.person(who).name,
                     origin="speech/" + event)
    aim = "Tell someone at home about the visitor."
    # The household hears petitions and exchanges ribbons at :13 and :43.
    # Keep casual retellings clear of those appointments, even before a
    # conditional reply has acquired a date.
    when = c.reading("sky") + 60
    others = {a.at for a in c.background.agenda(place=town.site("homes"))}
    while when % 30 == 13 or when in others:
        when += 1
    c.background.plan(event + "/word", Ambition(who, town.site("homes"), aim, (retell,)),
                      first=when, reason=aim)


def _insult(c, owner, who):
    # Offer an apology for the player's own words, never for a private view.
    topics = (who + "/mock", who + "/apologise")
    said = c.scenes.ground(owner, *topics, listener=who).said_to_listener
    return bool(said) and said[-1] == _WORDS["mock"]


def met(c, owner, who):
    """Only the resident's own words addressed to this person count."""
    return bool(c.scenes.ground(who, who + "/reply", listener=owner).said_to_listener)


def guide(c, town, body, who):
    """Check each visit on its own clock without making an offer or booking a watch."""
    role = who.rsplit("/", 1)[-1]
    if c.neighbours.residents(town.hub).get(role) != who:
        return ()
    familiar = met(c, c.people.owner(body), who)
    candidates = ("talk", "lendhand", "mock", "rivalry", "apologise", "swear", "part")
    options = []
    for action in candidates if familiar else ("talk",):
        try:
            c.urban.step(body, action, (), None, role)
        except (KeyError, ValueError):
            continue
        options.append(action)
    if not options:
        return ()
    if not familiar:
        return (f"talk --option {role}  ·  Ask after them, 5 min",)
    line = ", ".join(options) + " --option " + role
    if "swear" in options or "part" in options:
        return line, "Sworn siblings may refuse favours or leave the bond."
    return (line,)


def check(c, town, body, action, who):
    owner = c.people.owner(body)
    if who in c.background.protected() or c.people.owner(who) != who:
        raise ValueError("the other person must be free to answer")
    if action != "talk" and not met(c, owner, who):
        raise ValueError("talk to this neighbour first")
    ties = c.social.standing(owner, who)
    if action == "part" and ties.get("sworn kin") != "sibling":
        raise ValueError("there is no sworn sibling bond to release")
    if action == "swear" and ties.get("sworn kin") == "sibling":
        raise ValueError("you are already sworn siblings")
    if action == "rivalry" and ties.get("rivalry") == "riddle rivals":
        raise ValueError("you are already riddle rivals")
    if action == "apologise" and not _insult(c, owner, who):
        raise ValueError("there is no outstanding insult to apologise for")


def _kin(c, town, owner, who, event, accepted):
    c.households.recognise(town.prefix + "/lanterns", owner, who, "sworn sibling",
                           accepted=accepted, evidence=event)
    for a, b in ((owner, who), (who, owner)):
        c.social.record(a, b, "sworn kin", "sibling" if accepted else "released",
                        reason=_WORDS["swear" if accepted else "part"], initiated_by=owner)


def _offer(c, town, owner, who, action, event, standing, priorities):
    """An invitation is the player's assent to precisely these terms."""
    c.social.propose(event, owner, (owner, who), _WORDS[action])
    c.social.answer(event, owner, "accept")
    friendship = standing.get("friendship")
    if friendship in ("grudge", "guarded"):
        refusal = "I remember what you said about my work. Give me time."
    elif "privacy" in priorities:
        refusal = "I prefer to keep my own company. I'll pass."
    elif standing.get("ward reputation") == "scornful":
        refusal = "I heard how you treated someone in this house. I'll pass."
    elif action == "swear" and friendship != "friend":
        refusal = "A strip of paper won't make us friends. Keep the lamps with me another day."
    else:
        refusal = ""
    c.social.answer(event, who, "decline" if refusal else "accept")
    if not c.social.agreed(event):
        return refusal
    if action == "swear":
        _kin(c, town, owner, who, event, True)
        return "I swear it. I'll put our two names on one strip."
    for a, b in ((who, owner), (owner, who)):
        c.social.record(a, b, "rivalry", "riddle rivals", reason=_WORDS[action],
                        initiated_by=owner)
    return "Agreed. Try this one. What can cross the river without getting its feet wet?"


def _chat(c, who, owner, standing, priorities, returning):
    if standing.get("friendship") == "grudge":
        return "The straw dummy has nothing to say to you."
    if standing.get("friendship") == "guarded":
        return "I heard your apology. Let's see what you do next."
    if standing.get("ward reputation") == "scornful":
        return "Word at home is that you have a sharp tongue. Is it true?"
    # A free reply carries no automatic assent, insult or oath. Quote only
    # words this speaker actually addressed to this listener during a visit.
    spoken = c.scenes.ground(owner, who + "/reply", listener=who).said_to_listener
    received = c.scenes.received(who, who + "/reply")
    if (spoken and received and len(spoken[-1]) <= 120 and "\n" not in spoken[-1]
            and received[-1][1] is c.known(who, who + "/reply")[-1]
            and received[-1][1].statement == spoken[-1]):
        return f"You said ‘{spoken[-1]}’. I kept wondering about that. Tell me more?"
    if standing.get("sworn kin") == "sibling":
        return "Sibling, I kept the best seat by the lamps for you."
    if standing.get("rivalry") == "riddle rivals":
        return "My rival returns. Have you a riddle for me this time?"
    if standing.get("friendship") == "friend":
        return "There's my friend. Long night ahead. Stay a while?"
    if standing.get("ward reputation") == "steadfast":
        return "Someone at home spoke well of you. Will you keep the lamps with me too?"
    if returning:
        return "Back again? I remember our last conversation."
    if "curiosity" in priorities:
        return "I've been collecting riddles for the lanterns. Know any good ones?"
    if "privacy" in priorities:
        return "Well enough. I like the quiet on lantern watch."
    return "Keeping the lamps lit. A promise is a promise, even on a wet night."


def finish(c, town, body, action, who, event, *, start):
    owner = c.people.owner(body)
    name = c.people.person(who).name
    before = c.social.standing(who, owner)
    priorities = c.personality.profiles(who)[-1].temperament.priorities
    c.scenes.unused(event, event + "/reply")
    c.scenes.say(event, body, who + "/" + action, _WORDS[action], source=c.people.person(owner).name,
                 to=(who,), recognised_by=(who,))
    standing = c.social.standing(who, owner)
    view = standing.get("friendship")
    if view != before.get("friendship") and view in _GOSSIP:
        _home_story(c, town, who, owner, event, view)

    if action in ("rivalry", "swear"):
        line = _offer(c, town, owner, who, action, event, standing, priorities)
    elif action == "part":
        _kin(c, town, owner, who, event, False)
        line = "I'll take the strip down. Go in peace."
    elif action == "mock":
        line = "Then find yourself a straw dummy. I'll remember this."
    elif action == "apologise":
        line = "I hear you. Trust will take longer."
    elif action == "lendhand":
        if view == "grudge":
            line = "Keep to your end of the row. I'm still angry."
        elif view == "friend":
            line = "I knew I could count on you, friend."
        else:
            line = "Thank you. Come back after a full day and keep watch with me again."
    else:
        line = _chat(c, who, owner, standing, priorities, "friendship" in before)
    c.scenes.say(event + "/reply", who, who + "/reply", line, source=name, to=(body,))
    return f'{name} says, “{line}”'
