"""XVI.12. A pupil's own work, the limits of a skill and public scores."""

from .panel_layout import Section, meter
from .practice_balance import Exercise
from .turn_tasks import Practice, Travel


def _record(c, who, title, fields):
    readings = c.lives._display(who)
    rows = tuple((key.split(" · ", 1)[-1], value)
                 for field in fields for key, value in readings.items()
                 if key == field or key.startswith(field + " · "))
    if rows:
        yield Section(title, rows)


def _practice(c, who):
    """The work on a resolved turn is public. Private course goals can be secret."""
    for plan in reversed(c.turns._plans.values()):
        if plan.person != who:
            continue
        history = c.turns.history(plan.key)
        for i in reversed(range(len(history))):
            action = plan.steps[i].action
            if isinstance(action, Travel):
                action = action.practice
            if isinstance(action, Exercise):
                return Section("Last exercise", (("Practice", action.task),
                                                  ("Time", f"{action.minutes} min"),
                                                  ("Result", history[i].text)))
            if isinstance(action, Practice) and history[i].result == "success":
                return Section("Last exercise", (("Practice", action.work),
                                                  ("Time", f"{action.minutes} min")))


def cultivation(c):
    who = c.scenes.player()
    sections = list(_record(c, who, "Foundation", (
        "Realm", "Cultivation method", "Spirit Root", "Root Quality", "Overall Potential", "Dao Comprehension",
        "Cultivation Progress", "Stamina", "Qi", "Wrist")))
    readings = c.lives._display(who)
    if "Opening exercise" in readings:
        rows = [("Aim", readings["Opening exercise"])]
        # Only the disclosed starting exercise has a public sequence. A fraction of
        # demonstrated exercises says nothing about the chance of a breakthrough.
        if who in c.lives._openings and "foundation" in c.training.courses(who):
            course = c.training.get("foundation")
            if course.steps == ("settle", "shift", "recover"):
                rows.append(("Exercises", meter(len(course.completed), 3, steps=3)))
                if course.remaining:
                    rows.append(("Next exercise", course.remaining[0].capitalize()))
        sections.append(Section("Opening practice", tuple(rows)))
    if progress := tuple(c.cultivation.panel(c.scenes.body())):
        sections.append(Section("Cultivation path", progress))
    if practice := tuple(c.development.practice_record(c.scenes.body())):
        sections.append(Section("Method practice", practice))
    from .dao_origins import grades
    for record in c.dao.visible(who):
        sections.append(Section(c.paths.get(record.path).name, tuple(grades(record))))
    if row := _practice(c, who):
        sections.append(row)
    return tuple(sections)


def arts(c):
    who = c.scenes.player()
    sections = list(_record(c, who, "Combat", (
        "Cultivation method", "Main Weapon", "Martial Arts", "Technique Mastery")))
    # An introduction or a registered branch alone grants no form. Do not use
    # private teaching origins, a witness list, or an unlearned parent technique.
    for person, key in c.martial._evidence:
        if person != who:
            continue
        form = c.martial.teaching(key).art
        level = c.martial.mastery(who, key)
        if level:
            rows = (("Mastery", level), ("Use", form.purpose), ("Drill", form.drill),
                    ("Limit", form.limitation))
        else:
            rows = (("Practice", "Attempt recorded"), ("Mastery", "Undemonstrated"))
        sections.append(Section(form.name, rows))
    for key in c.arts.repertoire(who):
        form = c.arts.ability(key)
        sections.append(Section(form.name, (("Action", form.action), ("Burden", form.burden),
                                            ("Sustain", form.continuance), ("Growth", form.growth))))
    return tuple(sections)


def _bench(c, who):
    """The steps published by the apprentice's guild, excluding the answer key."""
    stages = {"observe": "Watch the demonstration", "assist": "Assist on a sample",
              "prove": "Submit an independent sample"}
    lessons = set(c.training.courses(who))
    for town in c.urban.history():
        office = town.prefix + "/bench"
        key = office + "/" + who
        if key not in lessons or not c.institutions.active(office):
            continue
        course = c.training.get(key)
        if c.institutions.has(office, who, "take orders"):
            step = "Qualified for paid orders"
        elif c.institutions.has(office, who, "learn") and course.remaining:
            step = "On hold" if course.blockers else stages.get(course.remaining[0], "Consult the guild")
        else:
            continue
        rows = (("Trade", course.goal), ("Bench time", f"{course.spent} min"), ("Next", step))
        yield Section(c.institutions.get(office).name, rows)


def professions(c):
    who = c.scenes.player()
    sections = list(_record(c, who, "Background", (
        "Familiar work", "Seal reading", "Alchemy", "Artifact Refining", "Formation", "Medicine")))
    sections.extend(_bench(c, who))
    latest = {}
    for key in c.professions.portfolio(who):
        lesson = c.professions.get(key).lesson
        latest[lesson.skill] = lesson
    for skill, lesson in latest.items():
        rows = [("Last sample", lesson.mode.capitalize()), ("Task", lesson.task),
                ("Result", lesson.result)]
        if lesson.correction and lesson.correction not in lesson.result:
            rows.append(("Correction", lesson.correction))
        # An independent attempt may have failed. Only a supported assessment
        # establishes reliable work, and a trade qualification is separate.
        if assessments := c.professions.history(who, skill):
            scope = assessments[-1]
            rows.extend((("Assessed", scope.mode.capitalize()), ("Reliable", scope.reliable),
                         ("Limit", scope.limits)))
            if scope.mastery:
                rows.append(("Mastery", scope.mastery))
        sections.append(Section(skill, tuple(rows)))
    return tuple(sections)


def _present(c, players):
    """Use only displayed names at the venue, never names from private profiles."""
    names = [alias for body, alias in c.scenes._company if c.people.owner(body) in players]
    if names:
        yield "In view", ", ".join(names)


def _beans(c, who):
    for key, game in c.games._beans.items():
        if who not in game.players:
            continue
        i = game.players.index(who)
        if game.winners:
            step = "Shared win" if len(game.winners) == 2 else "Won" if who in game.winners else "Lost"
        elif key in c.games._sealed and c.games._sealed[key][0] == who:
            step = "Your choice is sealed. Wait for the reveal."
        else:
            step = "Choose boat, market or rain. Stake one or two beans."
        rows = (*_present(c, game.players), ("Revealed rounds", meter(game.rounds, 3, steps=3)),
                ("Your score", str(game.scores[i])),
                ("Opponent", str(game.scores[1 - i])), ("Beans left", str(game.unused[i])),
                ("Winning signs", "Boat beats market, market beats rain, rain beats boat."),
                ("Result" if game.winners else "Next", step))
        yield Section("Boat, market, rain", rows)


def _sleeves(c, who):
    for game in c.gatherings._games.values():
        if who not in game.left + game.right:
            continue
        i = int(who in game.right)
        rows = [*_present(c, game.left + game.right),
                ("Sides", "Doubles" if len(game.left) > 1 else "Singles"),
                ("Qi", "Allowed" if game.qi else "Forbidden"),
                ("Your side", str(game.scores[i])), ("Opposition", str(game.scores[1 - i]))]
        if game.winners:
            result = "Shared honours" if game.shared else "Won" if who in game.winners else "Lost"
            rows.append(("Result", result))
        elif game.tied and not game.playoff:
            rows.append(("Next", "Share honours or agree unanimously to a decider."))
        else:
            target = "first button only" if game.playoff else "either button"
            rows.extend((("Round", str(len(game.rounds) + 1)),
                         ("Next", f"Cast {len(game.rings) + 1} of 3 · {target}")))
        yield Section("Flying sleeves", tuple(rows))


def _eaves(c, who):
    for game in c.games._eaves.values():
        if who not in game.players:
            continue
        caller = game.callers[-1] if game.roofs else game.callers[0]
        if len(game.roofs) == 2:
            step = "Run the course" if who in game.runners else "Watch for errors"
        elif caller == who:
            step = "Call a different roof" if game.roofs else "Call a roof from one to six"
        else:
            step = "Wait for the call"
        yield Section("Seven eaves", (
            *_present(c, game.players), ("You", "Runner" if who in game.runners else "Caller"),
            ("Rounds", str(game.rounds)), ("Roofs", " · ".join(map(str, game.roofs)) or "Awaiting the call"),
            ("Next", step)))


def _bouts(c, who):
    for key, entry in c.bouts._bouts.items():
        if who not in entry.parties:
            continue
        # A proposal entered by the keeper can be unknown to its intended
        # recipient. Show only terms that the participant explicitly accepted.
        if not any(a.person == who and a.decision == "accept"
                   for a in c.social.answers(entry.proposal)):
            continue
        bout = c.bouts.get(key)
        terms = bout.terms
        role = "Competitor" if who in bout.parties[:2] else "Companion"
        rows = [*_present(c, bout.parties), ("Role", role),
                ("Objective", terms.objective), ("Allowed", terms.permitted),
                ("Forbidden", terms.forbidden), ("Risk", terms.risks), ("Stakes", terms.stakes)]
        if terms.limit:
            rows.append(("Intervals", f"{bout.intervals} of {terms.limit}"))
        if bout.status == "closed":
            result = "Closed"
            if bout.outcome == "draw":
                result = "Draw"
            elif bout.winner and role == "Competitor":
                result = "Won" if bout.winner == who else "Lost"
            rows.append(("Result", result))
        elif bout.status == "paused":
            rows.append(("Next", "Wait for the judge to resume or end the bout."))
        elif bout.status == "offered":
            rows.append(("Next", "All must agree before the opening signal."))
        elif not c.social.agreed(bout.proposal):
            rows.append(("Next", "Confirm participation before continuing."))
        else:
            rows.append(("Next", "Continue under the agreed terms."))
        yield Section(terms.purpose, tuple(rows))


def competition(c):
    who = c.scenes.player()
    sections = list(_record(c, who, "Competition", ("Competition", "Score", "Participants", "Rules")))
    for group in (_beans, _sleeves, _eaves, _bouts):
        sections.extend(group(c, who))
    return tuple(sections)
