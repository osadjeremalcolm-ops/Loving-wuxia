"""XVII.2. Read the repository's complete text, a chapter, or selected sections."""

from pathlib import Path
import re

_PHASES = "I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII".split()
_SCALES = ("S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8", "S9")
_RULES = Path(__file__).resolve().parents[1] / "rules"
_PAGES = {"CORE": "core.txt",
          **{p: f"phase-{n:02}.txt" for n, p in enumerate(_PHASES, 1)},
          **{s: f"scale-{n:02}.txt" for n, s in enumerate(_SCALES, 1)}}


def _edition_files(directory, *, through=None):
    """Ordered files for a private transfer ending at a phase or a scale."""
    names = ["core.txt", *sorted(p.name for p in directory.glob("phase-*.txt")),
             *sorted(p.name for p in directory.glob("scale-*.txt"))]
    current = list(_PAGES.values())
    if len(names) < 2 or names != current[:len(names)]:
        raise ValueError("supply the numbered phase texts followed by the scale references")
    if through is not None:
        if type(through) is not int or not 1 <= through < len(names):
            raise ValueError("the requested edition is unavailable")
        return names[:through + 1]
    if directory.resolve() == _RULES and names != current:
        raise ValueError("recover the full set of rule texts")
    return names


def _complete(original, *chapters):
    # Preserve the expanded edition's reading instructions, index and separators.
    headings = "\n".join(chapter.splitlines()[0].removeprefix("PHASE ") for chapter in chapters)
    instructions = (
        'Use the preceding 52 sections and the following expansions together as one game master prompt. '
        'Apply the relevant procedures when the situation arises. '
        'The original final rule governs the whole work. '
        'Keep examples available as possibilities. '
        'Established campaign facts and the player’s decisions take precedence '
        'over illustrative details. Read all applicable material before '
        'beginning a new campaign or resuming a saved one.\n\n'
        "EXPANDED EDITION THROUGH PHASE XVII\n\n"
        f"{headings}\n\n"
        "Find a chapter by its phase heading or a numbered part such as I.3. "
        "Plain numbers refer to the original sections.\n"
    )
    return "\n\n".join((original, instructions, *chapters))


def _sections(chapter, page):
    # Core section 3 contains its own numbered list of twenty realms.
    pattern = r"^(\d+)\. (.+)$" if chapter == "CORE" else rf"^{chapter}\.(\d+)  (.+)$"
    headings = [h for h in re.finditer(pattern, page, re.MULTILINE)
                if chapter != "CORE" or h[2].isupper()]
    if not headings or [int(h[1]) for h in headings] != list(range(1, len(headings) + 1)):
        raise ValueError(f"check the headings in {chapter}")
    for index, h in enumerate(headings):
        stop = headings[index + 1].start() if index + 1 < len(headings) else len(page)
        reference = h[1] if chapter == "CORE" else f"{chapter}.{h[1]}"
        yield reference, page[h.start():stop]


def _further_realms():
    """Live supplement. Historical editions and their file manifests stay unchanged."""
    from .realms import REALMS

    for item in REALMS[20:]:
        lines = [f"{item.section}  {item.name}", item.achievement, item.capability,
                 item.limits, item.longevity, item.question]
        if item.advancement:
            lines.append(item.advancement)
        yield item.section, "\n".join(lines) + "\n"


def rule_text(*references: str, rules_dir=_RULES) -> str:
    """Use 'all', 'index', 'core', a phase (I), scale (S1), supplement (R31) or section."""
    if not references or any(not isinstance(ref, str) for ref in references):
        raise ValueError("supply at least one rule reference")
    names = [ref.strip().upper() for ref in references]
    directory = Path(rules_dir)
    paths = _PAGES
    if names in (["ALL"], ["INDEX"]):
        paths = dict(zip(_PAGES, _edition_files(directory)))
    if names == ["ALL"]:
        # Keep the original chapter index and all of the reviewed text intact.
        pages = [(directory / f).read_bytes().decode("utf-8") for f in paths.values()]
        split = 1 + len(_PHASES)
        if len(pages) < split:
            raise ValueError("the expanded edition requires all seventeen phases")
        return "\n\n".join((_complete(*pages[:split]), *pages[split:]))
    if names == ["INDEX"]:
        headings = []
        for chapter, path in paths.items():
            page = (directory / path).read_bytes().decode("utf-8")
            headings.append(page.splitlines()[0])
            headings.extend(text.splitlines()[0] for _, text in _sections(chapter, page))
        return "\n".join(headings) + "\n"
    pages, sections, chosen = {}, {}, []
    for name in names:
        chapter = "CORE" if name.isdecimal() else name.partition(".")[0]
        if chapter == "R31":
            if chapter not in sections:
                sections[chapter] = dict(_further_realms())
            if name == chapter:
                chosen.append("\n".join(sections[chapter].values()))
            elif name in sections[chapter]:
                chosen.append(sections[chapter][name])
            else:
                raise ValueError(f"unknown section {name}, see --rules R31")
            continue
        if chapter not in paths:
            raise ValueError(f"unknown reference {name}, see --rules index")
        if chapter not in pages:
            pages[chapter] = (directory / paths[chapter]).read_bytes().decode("utf-8")
        if name == chapter:
            chosen.append(pages[chapter])
        else:
            if chapter not in sections:
                sections[chapter] = dict(_sections(chapter, pages[chapter]))
            if name not in sections[chapter]:
                raise ValueError(f"unknown section {name}, see --rules index")
            chosen.append(sections[chapter][name])
    return "\n".join(chosen)
