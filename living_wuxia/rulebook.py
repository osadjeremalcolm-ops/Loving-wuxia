"""XVII.2. Read the repository's complete text, a chapter, or selected sections."""

from pathlib import Path
import re

_PHASES = "I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII".split()
_RULES = Path(__file__).resolve().parents[1] / "rules"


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


def rule_text(*references: str, rules_dir=_RULES) -> str:
    """Use 'all', 'index', 'core', a Roman numeral, or one or more section references."""
    if not references or any(not isinstance(ref, str) for ref in references):
        raise ValueError("supply at least one rule reference")
    names = [ref.strip().upper() for ref in references]
    paths = {"CORE": "core.txt", **{phase: f"phase-{n:02}.txt"
                                   for n, phase in enumerate(_PHASES, 1)}}
    if names == ["ALL"]:
        return _complete(*((Path(rules_dir) / f).read_bytes().decode("utf-8") for f in paths.values()))
    if names == ["INDEX"]:
        headings = []
        for chapter, path in paths.items():
            page = (Path(rules_dir) / path).read_bytes().decode("utf-8")
            headings.append(page.splitlines()[0])
            headings.extend(text.splitlines()[0] for _, text in _sections(chapter, page))
        return "\n".join(headings) + "\n"
    pages, sections, chosen = {}, {}, []
    for name in names:
        chapter = "CORE" if name.isdecimal() else name.partition(".")[0]
        if chapter not in paths:
            raise ValueError(f"unknown reference {name}, see --rules index")
        if chapter not in pages:
            pages[chapter] = (Path(rules_dir) / paths[chapter]).read_bytes().decode("utf-8")
        if name == chapter:
            chosen.append(pages[chapter])
        else:
            if chapter not in sections:
                sections[chapter] = dict(_sections(chapter, pages[chapter]))
            if name not in sections[chapter]:
                raise ValueError(f"unknown section {name}, see --rules index")
            chosen.append(sections[chapter][name])
    return "\n".join(chosen)
