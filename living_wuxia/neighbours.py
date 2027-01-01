"""Player encounters on an existing letter round, including return visits."""

from . import neighbour_family, neighbour_paths, neighbour_roster, neighbour_social
from .geography import label
from .neighbour_roster import ROLES
from .turn_tasks import _free

ACTIONS = {"meet": (0, "Read the lantern watch register on the quay."), **neighbour_social.ACTIONS}


class Neighbours:
    """An index into People. A name, home, skill or commitment has one live owner."""

    def __init__(self, session):
        self._session = session
        self._circles = {}

    def history(self):
        return tuple(self._circles)

    def residents(self, hub):
        return dict(self._circles.get(label(hub), ()))

    def obstacle(self, key, site, speaker, guest):
        """A courtship or retelling must still be possible when its hour comes."""
        if not self._circles:
            return ""
        c = self._session
        town = c.urban.at(site)
        if not town or town.hub not in self._circles:
            return ""
        cast = self.residents(town.hub)
        if speaker not in cast.values() or guest not in cast.values():
            return ""
        house = town.prefix + "/family"
        if key in (house + "/proposal", house + "/answer", house + "/lamps"):
            if not c.social.agreed(f"activity/{house}/ribbon/1"):
                return "The earlier courtship no longer has both participants' consent."
        if not (key.startswith(house + "/") or key.endswith("/word")):
            return ""
        try:
            for person in (speaker, guest):
                if town.language not in c.people.person(person).languages:
                    return "The pair cannot understand one another in the local language."
                c.endurance.require(person, "hearing", "talk", "speech")
        except (KeyError, ValueError):
            return "The exchange needs two able participants."
        return ""

    def _found(self, town, body):
        c = self._session
        if not town or c.atlas.position(body) != town.site("quay") or town.hub in self._circles:
            raise ValueError("start the letter round once, on this city's quay")
        cast = neighbour_roster.create(c, town, c.people.owner(body))
        for service in (neighbour_family, neighbour_paths, neighbour_social):
            service.setup(c, town, cast)
        self._register(town.hub, cast)

    def _register(self, hub, cast):
        c = self._session
        town = c.urban.at(hub + "/ward/quay")
        if not town or town.hub != hub or hub in self._circles or set(cast) != ROLES.keys():
            raise ValueError("expected one new letter round in a surveyed ward")
        for role, (site, *_) in ROLES.items():
            who = cast[role]
            if (who != town.prefix + "/" + role or c.people.owner(who) != who
                    or c.atlas.position(who) != town.site(site)
                    or town.site(site) not in c.people.person(who).homes):
                raise ValueError("resident or address disagrees with the register")
            c.personality.profiles(who)
        c.people.community(town.prefix + "/lanterns")
        house = town.prefix + "/family"
        c.people.community(house)
        if not c.households.kin_history(house, cast["heir"], cast["elder"], "child"):
            raise ValueError("the register needs a recorded parent and descendant")
        self._circles[hub] = tuple((k, cast[k]) for k in ROLES)
        c._journal.append(["neighbours", "register", hub, dict(self._circles[hub])])

    def _replay(self, details):
        match details:
            case ["register", str() as hub, dict() as cast]:
                self._register(hub, cast)
            case _:
                raise ValueError("unknown letter round")


def _contact(c, town, body, who, start, end, action="talk"):
    site = c.atlas.position(body)
    if (c.atlas._positions.get(who) != site or c.people._owners.get(who) != who
            or who in c.background.protected() or who == c.people.owner(body)
            or c.history.reading_at("sky", c.atlas.arrived(who)) > start):
        raise ValueError("meet a resident here in person")
    c.harvest._present(who, site)
    uses = tuple(dict.fromkeys(("talk", "speech", "hearing", action)))
    for participant in (body, who):
        owner = c.scenes._listener(participant, "hearing")
        try:
            since = c.endurance.usable_since(participant, *uses)
        except ValueError:
            raise ValueError("both speakers must be able to take part") from None
        if c.history.reading_at("sky", since) > start:
            raise ValueError("both speakers need the whole visit")
        if town.language not in c.people.person(owner).languages:
            raise ValueError("find a common language before starting a conversation")
    _free(c, who, "sky", start, end)
    # Completed journeys and shifts account for time retroactively. Keep the
    # chat on this side of the appointment, even at the instant of arrival.
    if any(a.owner and start <= a.at <= end
           and (a.owner == who or who in c.background.revisions(a.key)[-1].contacts)
           for a in c.background.agenda(place=site)):
        raise ValueError("this resident has another engagement, try again later")


def guide(c, town, body):
    site = c.atlas.position(body)
    cast = c.neighbours.residents(town.hub)
    if site == town.site("quay"):
        if not cast:
            yield "meet  ·  Read the lantern watch register and meet the neighbours"
        else:
            yield "The letter round serves homes, the practice hall, the guild and the bazaar."
    for role, who in cast.items():
        now = c.reading("sky")
        try:
            _contact(c, town, body, who, now, now + ACTIONS["talk"][0])
        except (KeyError, ValueError):
            continue
        person = c.people.person(who)
        job = person.occupations[0] if person.occupations else "Resident"
        if role == "artisan" and c.institutions.active(town.prefix + "/bench"):
            for rank in ("journeyman", "apprentice"):
                if who in c.institutions.members(town.prefix + "/bench", rank):
                    job = "Guild " + rank
                    break
        yield f"{person.name}  ·  {job}"
        yield from neighbour_social.guide(c, town, body, who)


def check(c, town, body, action, option):
    cast = c.neighbours.residents(town.hub)
    if not cast:
        raise ValueError("read the lantern watch register at the quay first")
    if action == "meet":
        if option or c.atlas.position(body) != town.site("quay"):
            raise ValueError("read the register at the quay without an option")
        if town.language not in c.people.person(c.people.owner(body)).languages:
            raise ValueError("the register is in the local language")
        return
    if option not in cast:
        raise ValueError("choose a local resident with --option ROLE")
    span = c.intervals.current()
    start = span.start if span and span.body == body else c.reading("sky")
    who = cast[option]
    _contact(c, town, body, who, start, start + ACTIONS[action][0], action)
    neighbour_social.check(c, town, body, action, who)


def participants(c, town, owner, action, option):
    if action in neighbour_social.ACTIONS:
        return owner, c.neighbours.residents(town.hub)[option]
    return (owner,)


def finish(c, town, body, action, option, event, *, start):
    if action == "meet":
        name = c.people.person(c.neighbours.residents(town.hub)["courier"]).name
        return (f"A strip of red paper curls around the lantern. {name} carries letters from "
                "the quay to the bazaar. The return address belongs to the family at the "
                "courtyard. Two more names give the practice hall and the guild as addresses.\n"
                "Try talk --option courier here, or walk to homes to meet the family.")
    who = c.neighbours.residents(town.hub)[option]
    owner = c.people.owner(body)
    before = c.social.standing(who, owner)
    lines = []
    if action == "talk" and before.get("friendship") != "grudge":
        if not neighbour_social.met(c, owner, who):
            lines.append(neighbour_roster.introduction(c, who))
        if option == "courier":
            lines.extend(neighbour_roster.round_news(c, who))
        elif option in ("seeker", "artisan"):
            lines.extend(neighbour_paths.details(c, town, who))
        else:
            lines.extend(neighbour_family.details(c, town, who))
        if lines:
            c.tell(owner, who + "/news", c.people.person(who).name, " ".join(lines))
    lines.append(neighbour_social.finish(c, town, body, action, who, event, start=start))
    return "\n".join(lines)


def addressed(c, action, lines):
    """Display the actual addressed line once, leaving it open for a free reply."""
    if action.task not in neighbour_social.ACTIONS:
        return (), None
    town = c.urban.at(action.site)
    who = c.neighbours.residents(town.hub)[action.option]
    name = c.people.person(who).name
    lines[-1] = lines[-1].rpartition("\n")[0] or action.description
    return ((who, name),), who + "/reply"


def _changes(c, town, role, who):
    """Only first-person, completed milestones can prompt an unsolicited greeting."""
    if role == "courier":
        for decision in c.personality.history(who + "/lodgings"):
            if decision.primary:
                yield decision.when, neighbour_roster.round_news(c, who)[0].strip("“”")
    elif role in ("heir", "partner"):
        house = town.prefix + "/family"
        try:
            union = c.households.match(f"activity/{house}/proposal/1")
        except KeyError:
            union = None
        if union and union.celebrated is not None and union.ended is None:
            spouse = next(p for p in union.partners if p != who)
            yield union.celebrated, (f"Did you see the two lamps under our arch? "
                                     f"{c.people.person(spouse).name} and I are married.")
    elif role == "artisan":
        office = town.prefix + "/bench"
        if c.institutions.active(office) and who in c.institutions.members(office, "journeyman"):
            for decision in c.personality.history(who + "/order"):
                if decision.primary and decision.motive == "income":
                    yield decision.when, "My first paid order went out under my own name. Come see the stamp!"
    elif role == "seeker":
        art = c.martial.teaching(who + "/form").art
        if art.name in c.progression.available(who):
            for decision in c.personality.history(who + "/crossing"):
                if decision.primary and decision.aim == "Enter Body Tempering":
                    yield decision.when, (f"I made it through to Body Tempering. "
                                          f"Remember {art.name}? Watch how I do it now.")


def welcome(c, town, body):
    owner, now = c.people.owner(body), c.reading("sky")
    for role, who in c.neighbours.residents(town.hub).items():
        if c.atlas._positions.get(who) != c.atlas.position(body) or not neighbour_social.met(c, owner, who):
            continue
        try:
            _contact(c, town, body, who, now, now + 1)
        except (KeyError, ValueError):
            continue
        ties = c.social.standing(who, owner)
        if (ties.get("friendship") in ("grudge", "guarded")
                or ties.get("ward reputation") == "scornful"):
            continue
        previous = c.scenes.recall(owner, who + "/news", who + "/reply")
        last_visit = previous[-1].received if previous else c.now
        for when, line in _changes(c, town, role, who):
            if when <= last_visit:
                continue
            topic, name = who + "/reply", c.people.person(who).name
            c.scenes.say(topic + "/" + str(len(c._journal)), who, topic, line, source=name,
                         to=(body,), about=(who + "/news",))
            return ((who, name),), topic
    return (), None
