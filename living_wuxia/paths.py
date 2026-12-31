"""IX.1–4 and IX.10–11. The keeper's evidence for an interpretation of a Dao."""

from dataclasses import asdict, dataclass
from fractions import Fraction

from .geography import _labels, label
from .identity import _Record
from .martial import Evidence
from .training import Work


@dataclass(frozen=True, slots=True)
class Dao(_Record):
    """One interpretation, possibly a synthesis of several existing paths."""

    name: str
    principle: str
    practice: str
    source: str
    limit: str
    body: str = ""
    purpose: str = ""
    parents: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class Inquiry:
    """The person's explanation and the keeper's judgement can disagree."""

    when: Fraction
    observation: str
    interpretation: str
    conditions: str
    finding: str
    scope: str
    transfer: str
    course: str | None
    art: str | None
    edition: str | None


@dataclass(frozen=True, slots=True)
class Transmission:
    """An observer, a practitioner, a reader and a carrier may be four people."""

    witnessed: tuple[tuple[str, Evidence], ...]
    received: tuple[str, ...]
    carrying: tuple[str, ...]
    practice: tuple[tuple[str, Work], ...]
    performances: tuple[Evidence, ...]
    mastery: str | None


def _distinct(keys):
    return tuple(dict.fromkeys(_labels(keys)))


class Paths:
    def __init__(self, session):
        self._session = session
        self._paths: dict[str, Dao] = {}
        self._history: dict[tuple[str, str], list[Inquiry]] = {}

    def define(self, key: str, path: Dao) -> None:
        key = label(key)
        if key in self._paths or not isinstance(path, Dao):
            raise ValueError("choose a fresh key and a Dao")
        for parent in path.parents:
            self.get(parent)
        self._paths[key] = path
        self._session._journal.append(["path", "define", key, asdict(path)])

    def get(self, key: str) -> Dao:
        return self._paths[label(key)]

    def lineage(self, key: str) -> tuple[str, ...]:
        """Return the ancestors and this path once each, in registration order."""
        pending = [label(key)]
        found = set()
        while pending:
            key = pending.pop()
            if key not in found:
                found.add(key)
                pending.extend(self.get(key).parents)
        return tuple(key for key in self._paths if key in found)

    def examine(self, person: str, path: str, observation: str, *, interpretation: str,
                conditions: str, finding: str = "clue", scope: str = "", transfer: str = "",
                course=None, art=None, edition=None) -> Inquiry:
        """Date an inference without making a claim on the person's behalf.

        Scope describes what survived testing. Transfer names the different case
        they could recognise or address. A clue or mistaken inference may still
        prompt a useful exercise recorded separately in Training or Martial.
        """
        c = self._session
        person, path, observation = map(label, (person, path, observation))
        interpretation, conditions = label(interpretation), label(conditions)
        c.people._active(person)
        self.get(path)
        if finding not in ("clue", "mistaken", "partial", "understood"):
            raise ValueError("unknown inquiry finding")
        if finding in ("partial", "understood"):
            scope = label(scope)
        elif scope != "":
            raise ValueError("record separate gains on their own merits")
        if finding == "understood":
            transfer = label(transfer)
        elif transfer != "":
            raise ValueError("transfer belongs to demonstrated comprehension")
        if course is not None:
            course = label(course)
            training = c.training.get(course)
            if training.person != person or not training.spent:
                raise ValueError("cite the practitioner's own completed work")
        if art is not None:
            art = label(art)
            c.martial.teaching(art)
        if edition is not None:
            edition = label(edition)
            if (person != c.letters.edition(edition).author and
                    person not in c.letters.recipients(edition)):
                raise ValueError("this interpretation cites an unread edition")
        item = Inquiry(c.now, observation, interpretation, conditions, finding, scope,
                       transfer, course, art, edition)
        self._history.setdefault((person, path), []).append(item)
        c._journal.append(["path", "examine", person, path, observation, interpretation,
                           conditions, finding, scope, transfer, course, art, edition])
        return item

    def history(self, person: str, path: str) -> tuple[Inquiry, ...]:
        person, path = label(person), label(path)
        self._session.people.person(person)
        self.get(path)
        return tuple(self._history.get((person, path), ()))

    def transmission(self, person: str, art: str, *, teachers=(), editions=(),
                     courses=()) -> Transmission:
        """Compare actual records across a GM-selected set of relevant sources.

        The same roster can be used for the whole watch. No copy is inferred
        from a related text and a new branch inherits no personal mastery.
        """
        c = self._session
        person, art = label(person), label(art)
        performances = c.martial.evidence(person, art)
        witnessed = tuple((teacher, proof) for teacher in _distinct(teachers)
                          for proof in c.martial.evidence(teacher, art)
                          if person in proof.witnesses)
        editions = _distinct(editions)
        received = tuple(k for k in editions if person in c.letters.recipients(k))
        carrying = tuple(k for k in editions if c.letters.carrier(k) == person)
        practice = tuple((k, work) for k in _distinct(courses)
                         if c.training.get(k).person == person
                         for work in c.training.history(k) if work.spent)
        return Transmission(witnessed, received, carrying, practice, performances,
                            c.martial.mastery(person, art))

    def _replay(self, event):
        match event:
            case ["define", key, dict() as data]:
                self.define(key, Dao(**data))
            case ["examine", who, path, observed, idea, context, finding, scope,
                  transfer, course, art, edition]:
                self.examine(who, path, observed, interpretation=idea, conditions=context,
                             finding=finding, scope=scope, transfer=transfer, course=course,
                             art=art, edition=edition)
            case _:
                raise ValueError("unknown path event")
