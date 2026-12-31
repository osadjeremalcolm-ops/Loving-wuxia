"""GM records of distinct communities, individuals, bodies and learned work."""

from dataclasses import dataclass, fields

from .geography import _labels


class _Record:
    """Freeze input collections so old revisions cannot be changed by the caller."""

    __slots__ = ()

    def __post_init__(self):
        for field in fields(self):
            value = getattr(self, field.name)
            if field.type is str:
                if not isinstance(value, str):
                    raise TypeError(f"{field.name} must be text")
                if field.default != "" and not value.strip():
                    raise ValueError(f"missing {field.name}")
                value = value.strip()
            elif field.type is bool:
                if type(value) is not bool:
                    raise TypeError(f"{field.name} must be a boolean")
            else:
                value = tuple(dict.fromkeys(_labels(value)))
            object.__setattr__(self, field.name, value)


@dataclass(frozen=True, slots=True)
class Community(_Record):
    """A people, nation, household or local tradition in its own terms."""

    name: str
    places: tuple[str, ...] = ()
    beginnings: str = ""
    sustenance: str = ""
    life_cycle: str = ""
    households: str = ""
    learning: str = ""
    languages: tuple[str, ...] = ()
    recognition: str = ""
    customs: tuple[str, ...] = ()
    institutions: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class Person(_Record):
    """The same individual can adopt a new home or form without losing identity."""

    name: str
    homes: tuple[str, ...] = ()
    communities: tuple[str, ...] = ()
    origin: str = ""
    ancestry: tuple[str, ...] = ()
    spiritual_source: str = ""
    inherited: tuple[str, ...] = ()
    households: tuple[str, ...] = ()
    upbringing: tuple[str, ...] = ()
    languages: tuple[str, ...] = ()
    citizenship: tuple[str, ...] = ()
    faiths: tuple[str, ...] = ()
    occupations: tuple[str, ...] = ()
    loyalties: tuple[str, ...] = ()
    familiar_skills: tuple[str, ...] = ()
    development: str = ""


@dataclass(frozen=True, slots=True)
class Body(_Record):
    """Capabilities of the current form. The GM decides what a sense can reveal."""

    form: str
    senses: tuple[str, ...] = ()
    needs: tuple[str, ...] = ()
    traits: tuple[str, ...] = ()
    conditions: tuple[str, ...] = ()
    travel_tags: tuple[str, ...] = ()
    familiarity: str = ""


@dataclass(frozen=True, slots=True)
class Practice(_Record):
    """A particular person's standing and current commitments for one skill."""

    qualified: bool
    travelling: bool = False
    teaching: bool = False
    available: bool = False
    notes: str = ""
    required_traits: tuple[str, ...] = ()
