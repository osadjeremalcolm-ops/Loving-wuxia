"""Immutable control and perception rules for one person across several bodies."""

from __future__ import annotations

from dataclasses import dataclass, replace

from .geography import label


@dataclass(frozen=True, slots=True)
class Attachment:
    """One body's channel and the physical position that persists without orders.

    Passive reception allows local sensations to reach the mind off focus.
    The body's actual senses, signal range and the information carried by an
    observation belong to the GM. A broken channel carries no sensations.
    """

    body: str
    connected: bool = True
    hold: str | None = None
    passive: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, "body", label(self.body))
        if self.hold is not None:
            object.__setattr__(self, "hold", label(self.hold))
        if type(self.connected) is not bool or type(self.passive) is not bool:
            raise TypeError("connected and passive must be booleans")


@dataclass(frozen=True, slots=True)
class Mind:
    """One decision maker. A capacity of one permits alternating attention.

    Focus can be empty. Changing focus never changes a body's grip or stance.
    The caller resolves elapsed time, ownership, perception and exhaustion.
    """

    bodies: tuple[Attachment, ...] = ()
    focus: tuple[str, ...] = ()
    capacity: int = 1

    def __post_init__(self) -> None:
        if type(self.capacity) is not int:
            raise TypeError("attention capacity must be an integer")
        if self.capacity < 1:
            raise ValueError("attention capacity must be positive")
        if not all(isinstance(v, (tuple, list)) for v in (self.bodies, self.focus)):
            raise TypeError("bodies and focus must be tuples or lists")
        bodies = tuple(self.bodies)
        focus = tuple(label(key) for key in self.focus)
        if not all(isinstance(item, Attachment) for item in bodies):
            raise TypeError("each body needs an Attachment")
        by_key = {item.body: item for item in bodies}
        if len(by_key) != len(bodies):
            raise ValueError("body already attached")
        if len(set(focus)) != len(focus):
            raise ValueError("duplicate body in focus")
        if len(focus) > self.capacity:
            raise ValueError("attention capacity exceeded")
        for key in focus:
            if not by_key[key].connected:
                raise ValueError("cannot attend to a disconnected body")
        object.__setattr__(self, "bodies", bodies)
        object.__setattr__(self, "focus", focus)

    def attachment(self, body: str) -> Attachment:
        key = label(body)
        for item in self.bodies:
            if item.body == key:
                return item
        raise KeyError(key)

    def attach(self, attachment: Attachment) -> Mind:
        """Register a body without redirecting any attention to it."""
        return replace(self, bodies=self.bodies + (attachment,))

    def attend(self, bodies: tuple[str, ...]) -> Mind:
        """Choose the complete simultaneous focus, or () to release it."""
        return replace(self, focus=bodies)

    def can_direct(self, body: str) -> bool:
        return self.attachment(body).body in self.focus

    def can_sense(self, body: str) -> bool:
        item = self.attachment(body)
        return item.connected and (item.passive or item.body in self.focus)

    def _update(self, changed: Attachment) -> Mind:
        bodies = tuple(changed if b.body == changed.body else b for b in self.bodies)
        focus = self.focus
        if not changed.connected:
            focus = tuple(key for key in focus if key != changed.body)
        return replace(self, bodies=bodies, focus=focus)

    def link(self, body: str, connected: bool) -> Mind:
        """Loss removes that body's focus. Restoring the link restores access only."""
        return self._update(replace(self.attachment(body), connected=connected))

    def direct(self, body: str, hold: str | None) -> Mind:
        """Record a deliberate change of stance or release in a focused body."""
        if not self.can_direct(body):
            raise ValueError("directing a body requires connected attention")
        return self.settle(body, hold)

    def settle(self, body: str, hold: str | None) -> Mind:
        """Apply a GM-established physical change, such as a slipping grip."""
        return self._update(replace(self.attachment(body), hold=hold))

    def separate(self, body: str) -> tuple[Mind, Mind]:
        """Split off an independent person by an explicit GM decision.

        The continuing mind may be left bodiless. The newly independent mind
        controls its own body locally, even if the old channel was severed.
        Neither party inherits the other's future attention or observations.
        """
        item = self.attachment(body)
        remaining = replace(
            self,
            bodies=tuple(b for b in self.bodies if b.body != item.body),
            focus=tuple(key for key in self.focus if key != item.body),
        )
        independent = Mind((replace(item, connected=True),), (item.body,))
        return remaining, independent
