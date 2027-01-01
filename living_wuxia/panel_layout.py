"""XVI.12. Plain text for a chat screen. No terminal control sequences or markup."""

from dataclasses import dataclass
from unicodedata import category, east_asian_width


def clean(text):
    """One public line. Player-provided labels cannot insert an extra heading."""
    if not isinstance(text, str):
        raise TypeError("panel text must be a string")
    return " ".join("".join(ch if ch == "\u200d" or category(ch) not in ("Cc", "Cf", "Cs")
                            else " " for ch in text).split())


@dataclass(frozen=True, slots=True)
class Section:
    title: str
    rows: tuple[tuple[str, str], ...]

    def __post_init__(self):
        rows = tuple((clean(k), clean(v)) for k, v in self.rows)
        if not clean(self.title) or not rows or any(not value for _, value in rows):
            raise ValueError("give each section a title and at least one reading")
        object.__setattr__(self, "title", clean(self.title))
        object.__setattr__(self, "rows", rows)


def _glyphs(text):
    """Keep modifiers, accents and joined symbols on the same line as their base."""
    current = ""
    for ch in text:
        if current and not (category(ch).startswith("M") or ch == "\u200d"
                            or current.endswith("\u200d") or 0x1F3FB <= ord(ch) <= 0x1F3FF
                            or len(current) == 1 and 0x1F1E6 <= ord(current) <= 0x1F1FF
                            and 0x1F1E6 <= ord(ch) <= 0x1F1FF):
            yield current
            current = ""
        current += ch
    if current:
        yield current


def _size(glyph):
    return 2 if ("\ufe0f" in glyph or any(east_asian_width(ch) in "WF"
                 or 0x1F1E6 <= ord(ch) <= 0x1F1FF for ch in glyph)) else 1


def cells(text):
    return sum(_size(g) for g in _glyphs(text))


def _wrap(text, width, indent=""):
    """Prefer complete words. Split an unbroken name only where it cannot fit."""
    row, used = "", 0
    for word in text.split():
        size = cells(word)
        if used and used + 1 + size > width:
            yield row
            row, used = indent, len(indent)
        elif used:
            row += " "
            used += 1
        if size + used <= width:
            row += word
            used += size
            continue
        for glyph in _glyphs(word):
            n = _size(glyph)
            if used + n > width:
                yield row
                row, used = indent, len(indent)
            row += glyph
            used += n
    if row:
        yield row


def meter(amount, capacity, steps=10):
    """Show the exact reading even when a whole segment has yet to fill."""
    reading = f"{amount}/{capacity}"
    if "/" in str(amount) or "/" in str(capacity):
        reading = f"{amount} of {capacity}"
    if capacity <= 0 or amount < 0 or amount > capacity:
        return reading
    filled = int(amount * steps // capacity)
    return "▰" * filled + "▱" * (steps - filled) + "  " + reading


@dataclass(frozen=True, slots=True)
class Panel:
    """A shareable view. No references to the source journal or keeper's objects."""

    title: str
    location: str
    clock: str
    sections: tuple[Section, ...]

    def __post_init__(self):
        for key in ("title", "location", "clock"):
            object.__setattr__(self, key, clean(getattr(self, key)))
        object.__setattr__(self, "sections", tuple(self.sections))
        if not self.title or not self.sections or any(type(s) is not Section for s in self.sections):
            raise ValueError("supply a heading and at least one section")

    def render(self, *, width=42, page=None):
        """Render every section, or a single numbered section for a short exchange."""
        if type(width) is not int or not 28 <= width <= 96:
            raise ValueError("use a panel width between 28 and 96")
        sections = self.sections
        if page is not None:
            if type(page) is not int or not 1 <= page <= len(sections):
                raise ValueError(f"choose a section from 1 to {len(sections)}")
            sections = (sections[page - 1],)
        head = "❖  " + self.title.upper() + "  ❖"
        lines = [head] if cells(head) <= width else list(_wrap("❖ " + self.title.upper(), width))
        byline = "  ◇  ".join(part for part in (self.clock, self.location) if part)
        if cells(byline) <= width:
            lines.append(byline)
        else:
            lines.extend(_wrap(byline, width, "  "))
        for section in sections:
            lines.append("")
            index = f"  {page}/{len(self.sections)}" if page else ""
            title = f"✦  {section.title}{index}"
            lines.extend([title] if cells(title) <= width else _wrap(title, width))
            for label, value in section.rows:
                row = f"{label}  ·  {value}" if label else value
                if cells(row) <= width:
                    lines.append(row)
                elif label and cells(label) <= width and cells(value) <= width - 2:
                    lines.extend((label, "  " + value))
                else:
                    lines.extend(_wrap(row, width, "  "))
        return "\n".join(lines)
