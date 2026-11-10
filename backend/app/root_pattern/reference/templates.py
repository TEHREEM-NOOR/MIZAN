"""Derive stem templates from normalized source forms, and render them back.

parse_template reads ONE vocalized form (a normalized_form) and the record's
radical_letter_map and returns an ordered StemTemplate. It refuses (raises
TemplateParseError) whenever a string has more than one reading, instead of
choosing one. render_template does the reverse, so tests can check that a
template and the source form it came from agree (modulo explicit sukun marks
and marks written on alif, see comparison_key).

These are dataset authoring/validation tools. They are not the generation or
recognition engine and do not import it.
"""

from app.root_pattern.reference.normalization import clusters
from app.schemas.root_pattern_reference import (
    LONG_QUALITIES,
    LONG_VOWEL_LETTERS,
    MARK_DAMMA,
    MARK_FATHA,
    MARK_KASRA,
    MARK_SHADDA,
    MARK_SUKUN,
    SHORT_VOWEL_MARKS,
    StemTemplate,
    TemplateElement,
)

ALIF, ALIF_MAKSURA, YA, WAW = "\u0627", "\u0649", "\u064a", "\u0648"

_MARK_TO_VOWEL = {MARK_FATHA: "a", MARK_KASRA: "i", MARK_DAMMA: "u"}
_MARK_TO_ENDING = {MARK_FATHA: "fatha", MARK_KASRA: "kasra", MARK_DAMMA: "damma"}
_VOWEL_TO_MARK = {"a": MARK_FATHA, "i": MARK_KASRA, "u": MARK_DAMMA,
                  "aa": MARK_FATHA, "ii": MARK_KASRA, "uu": MARK_DAMMA}
_ENDING_TO_MARK = {"fatha": MARK_FATHA, "kasra": MARK_KASRA,
                   "damma": MARK_DAMMA, "sukun": MARK_SUKUN}


class TemplateParseError(ValueError):
    """The form has no single unambiguous reading."""


def _last_short_vowel(elements: list[TemplateElement]) -> str | None:
    if elements and elements[-1].kind == "vowel" and elements[-1].vowel in ("a", "i", "u"):
        return elements[-1].vowel
    return None


def parse_template(form: str, stem: str, radical_letters: list[str]) -> StemTemplate:
    arity = len(radical_letters)
    cl = clusters(form)
    if not cl:
        raise TemplateParseError("Empty form.")
    elements: list[TemplateElement] = []
    next_new = 0
    start = 0

    if stem == "imperfective_active":
        base, marks = cl[0]
        if base != YA or len(marks) != 1 or marks[0] not in (MARK_FATHA, MARK_DAMMA):
            raise TemplateParseError("Imperfect form does not start with ya' plus a or u.")
        elements.append(TemplateElement(kind="person_prefix", letter=YA,
                                        vowel=_MARK_TO_VOWEL[marks[0]]))
        start = 1

    for idx in range(start, len(cl)):
        base, marks = cl[idx]
        last = idx == len(cl) - 1
        shorts = [m for m in marks if m in SHORT_VOWEL_MARKS]
        if len(set(shorts)) > 1:
            raise TemplateParseError(f"Conflicting vowels on cluster {idx}.")
        short = shorts[0] if shorts else None
        shadda = MARK_SHADDA in marks
        sukun = MARK_SUKUN in marks
        plain = short is None and not shadda  # no vowel, no gemination (sukun allowed)

        if idx == start and stem != "imperfective_active" and base == ALIF \
                and short in (MARK_KASRA, MARK_DAMMA) and not shadda:
            elements.append(TemplateElement(kind="wasl", letter=ALIF,
                                            vowel=_MARK_TO_VOWEL[short]))
            continue

        if base in (ALIF, ALIF_MAKSURA) and not shadda and not sukun \
                and short in (None, MARK_FATHA):
            if _last_short_vowel(elements) != "a":
                raise TemplateParseError(f"Long a at cluster {idx} does not follow a fatha.")
            elements[-1] = TemplateElement(kind="vowel", vowel="aa", letter=base)
            continue

        if base in (YA, WAW) and plain and elements:
            prev = _last_short_vowel(elements)
            if base == YA and prev == "i":
                elements[-1] = TemplateElement(kind="vowel", vowel="ii", letter=YA)
                continue
            if base == WAW and prev == "u":
                elements[-1] = TemplateElement(kind="vowel", vowel="uu", letter=WAW)
                continue
            if prev is not None and not (prev == "a" and sukun):
                raise TemplateParseError(
                    f"{base!r} after vowel {prev!r} at cluster {idx} has more than one reading.")

        # A consonant: radical (first or repeated) or pattern consonant.
        element: TemplateElement
        if next_new < arity and base == radical_letters[next_new]:
            element = TemplateElement(kind="radical", radical_index=next_new + 1, geminate=shadda)
            next_new += 1
        elif base in radical_letters[:next_new]:
            if shadda:
                raise TemplateParseError("A repeated radical with shadda is ambiguous.")
            index = max(j for j in range(next_new) if radical_letters[j] == base) + 1
            element = TemplateElement(kind="radical", radical_index=index,
                                      repeated_placement=True)
        else:
            element = TemplateElement(kind="pattern_consonant", letter=base, geminate=shadda)
        elements.append(element)

        if last:
            if short is not None:
                elements.append(TemplateElement(kind="citation_ending",
                                                ending=_MARK_TO_ENDING[short]))
            elif sukun:
                elements.append(TemplateElement(kind="citation_ending", ending="sukun"))
        elif short is not None:
            elements.append(TemplateElement(kind="vowel", vowel=_MARK_TO_VOWEL[short]))

    template = StemTemplate(elements=elements)
    template.check_radicals(arity)
    return template


def render_template(template: StemTemplate, radical_letters: list[str]) -> str:
    """Render a template as vocalized Arabic (marks are canonical, not source order)."""
    cl: list[tuple[str, list[str]]] = []

    def add(letter: str, *marks: str) -> None:
        cl.append((letter, list(marks)))

    def mark(m: str) -> None:
        if not cl:
            raise ValueError("A vowel or ending needs a preceding letter.")
        cl[-1][1].append(m)

    for e in template.elements:
        if e.kind == "wasl":
            add(e.letter, _VOWEL_TO_MARK[e.vowel])
        elif e.kind == "person_prefix":
            add(e.letter, _VOWEL_TO_MARK[e.vowel])
        elif e.kind == "radical":
            add(radical_letters[e.radical_index - 1], *([MARK_SHADDA] if e.geminate else []))
        elif e.kind == "pattern_consonant":
            add(e.letter, *([MARK_SHADDA] if e.geminate else []))
        elif e.kind == "vowel":
            mark(_VOWEL_TO_MARK[e.vowel])
            if e.vowel in LONG_QUALITIES:
                add(e.letter)
        else:  # citation_ending
            mark(_ENDING_TO_MARK[e.ending])
    return "".join(base + "".join(marks) for base, marks in cl)


def comparison_key(form: str) -> list[tuple[str, frozenset[str]]]:
    """Order-insensitive form key for template/source checks.

    Ignores two orthographic conventions only: explicit sukun marks, and any
    mark written on alif / alif maqsura. Everything else must agree.
    """
    key: list[tuple[str, frozenset[str]]] = []
    for base, marks in clusters(form):
        kept = frozenset(m for m in marks if m != MARK_SUKUN)
        if base in (ALIF, ALIF_MAKSURA):
            kept = frozenset()
        key.append((base, kept))
    return key


def long_letters_ok() -> bool:  # small self-check used by tests
    return all(isinstance(v, tuple) for v in LONG_VOWEL_LETTERS.values())