"""M5 consolidated inventory: pattern dataset integrity tests.

Structural and data-integrity tests. They establish no linguistic truth.
"""

import hashlib
import re
from collections import Counter

import pytest

from app.root_pattern.measures import list_measures
from app.root_pattern.reference.loader import (
    check_cross_references,
    get_pattern,
    load_patterns,
)
from app.root_pattern.reference.normalization import normalize
from app.root_pattern.reference.templates import comparison_key, render_template
from app.schemas.root_pattern_reference import (
    COMBINING_MARKS,
    FORM_COLUMNS,
    STEM_NAMES,
)

INVENTORY = load_patterns()
BY_ID = {p.pattern_id: p for p in INVENTORY.patterns}

FORM_I = [f"I-{n}" for n in range(1, 7)]
GENERAL = [f"F-{x}" for x in
           ["II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV"]]
RESEMBLING = [f"R-{n:02d}" for n in range(1, 21)]
QUAD = ["Q-I", "Q-II", "Q-III", "Q-IV"]

# SHA-256 over every source cell, in dataset order. Any edit to a source string
# changes it. Update ONLY after a deliberate, reviewed change to source text.
SOURCE_DIGEST = "69cb9785cc48258263c3e0b2e848ff20e044a6d7b68573b06133badb0472fafa"

# Source strings the extraction flags as malformed, as code points.
MALFORMED = {
    ("F-IV", "perfect"): "0623 064E 064E 0641 0652 0639 064E 0644 064E",
    ("F-II", "perfect"): "0641 064E 064E 0639 0651 064E 0644 064E",
    ("F-IX", "command"): "0627 0650 0641 0652 0652 0639 064E 0644 0651 064E 0650",
    ("F-IX", "active_participle"): "0645 064F 0641 0652 0639 064E 0644 0651 0651",
    ("F-XI", "command"): "0627 0650 0641 0652 0652 0639 064E 0627 0644 0651 064E 0650",
    ("Q-IV", "command"): "0627 0650 0641 0652 0639 064E 0644 0650 0644 0651 064E 0650",
}


def codepoints(text):
    return " ".join(f"{ord(c):04X}" for c in text)


# ---- catalogue integrity ----
def test_all_44_entries_in_source_order_with_unique_ids():
    ids = [p.pattern_id for p in INVENTORY.patterns]
    assert len(ids) == 44 and len(set(ids)) == 44
    assert [p.source_order for p in INVENTORY.patterns] == list(range(1, 45))
    assert set(ids) == set(FORM_I + GENERAL + RESEMBLING + QUAD)


def test_group_counts_and_membership():
    counts = Counter(p.group for p in INVENTORY.patterns)
    assert counts == {"basic_triliteral": 6, "general_additional_triliteral": 14,
                      "resembling_triliteral": 20, "basic_quadriliteral": 1,
                      "additional_quadriliteral": 3}
    assert {p.pattern_id for p in INVENTORY.patterns if p.group == "resembling_triliteral"} \
        == set(RESEMBLING)
    assert not any(pid in RESEMBLING for pid in GENERAL)   # distinct families
    for info in INVENTORY.groups:
        assert info.count == counts[info.group]


def test_root_arity():
    for p in INVENTORY.patterns:
        assert p.arity == (4 if p.pattern_id.startswith("Q-") else 3), p.pattern_id
        assert len(p.radical_letter_map) == p.arity


def test_resembling_patterns_all_use_arity_3():
    assert all(BY_ID[pid].arity == 3 for pid in RESEMBLING)


def test_six_form_i_classes_are_the_six_vowel_pairs():
    pairs = {(BY_ID[pid].form_i_class.perfect_vowel, BY_ID[pid].form_i_class.imperfect_vowel)
             for pid in FORM_I}
    assert pairs == {("a", "u"), ("a", "i"), ("a", "a"), ("i", "a"), ("i", "i"), ("u", "u")}
    assert all(BY_ID[pid].engine_measure_id == "I" for pid in FORM_I)


# ---- Decision 3: status dimensions ----
def test_status_dimensions_on_every_record():
    for p in INVENTORY.patterns:
        s = p.status
        assert s.source == "verified_against_LAO" and s.owner_scope == "approved"
        assert s.teacher == "pending" and s.engine == "not_implemented"
        assert s.transcription in ("certain", "uncertain")


def test_uncertain_records_match_the_extraction_flags():
    uncertain = {p.pattern_id for p in INVENTORY.patterns if p.status.transcription == "uncertain"}
    assert uncertain == set(FORM_I) | {"F-IV", "F-II", "F-IX", "F-XI", "R-13", "R-14", "R-19", "R-20", "Q-IV"}
    for pid in uncertain:
        assert BY_ID[pid].transcription_notes, pid


def test_every_anomalous_string_belongs_to_an_uncertain_record():
    for p in INVENTORY.patterns:
        for cell in p.forms.values():
            for v in cell.values:
                if v.is_changed or v.normalization_diff.unresolved:
                    assert p.status.transcription == "uncertain", p.pattern_id


def test_certain_does_not_imply_teacher_or_engine_status():
    assert all(p.status.teacher == "pending" for p in INVENTORY.patterns
               if p.status.transcription == "certain")


# ---- Decision 1: source strings preserved ----
def test_source_cells_are_pinned():
    digest = hashlib.sha256()
    for p in INVENTORY.patterns:
        for col, cell in p.forms.items():
            digest.update(f"{p.pattern_id}|{col}|{cell.source_cell}\n".encode("utf-8"))
    assert digest.hexdigest() == SOURCE_DIGEST


@pytest.mark.parametrize("key,expected", list(MALFORMED.items()))
def test_malformed_source_strings_are_preserved_exactly(key, expected):
    pid, col = key
    value = BY_ID[pid].forms[col].values[0]
    assert codepoints(value.source_form) == expected


def test_normalized_form_is_recomputable_and_diff_explicit():
    for p in INVENTORY.patterns:
        for cell in p.forms.values():
            for v in cell.values:
                assert normalize(v.source_form).normalized == v.normalized_form
                if v.source_form != v.normalized_form:
                    assert v.normalization_diff.steps and v.normalization_diff.char_ops


def test_exactly_the_duplicate_mark_strings_are_normalized():
    changed = {(p.pattern_id, col) for p in INVENTORY.patterns
               for col, c in p.forms.items() for v in c.values if v.is_changed}
    assert changed == set(MALFORMED) - {("Q-IV", "command")}


def test_unresolved_conflicts_are_kept_not_repaired():
    for key in [("F-IX", "command"), ("F-XI", "command"), ("Q-IV", "command")]:
        v = BY_ID[key[0]].forms[key[1]].values[0]
        assert v.normalization_diff.unresolved
        assert BY_ID[key[0]].unavailable_templates["imperative"] == "unresolved_diacritic_conflict"


def test_arabic_and_diacritics_preserved():
    for p in INVENTORY.patterns:
        for col, cell in p.forms.items():
            for v in cell.values:
                assert re.search(r"[\u0600-\u06ff]", v.source_form)
                if col in ("command", "perfect", "imperfect"):
                    assert any(ch in COMBINING_MARKS for ch in v.source_form), (p.pattern_id, col)


def test_blank_cells_are_recorded_as_blank_not_inferred():
    assert BY_ID["I-2"].absent_forms["passive_participle"] == "blank_in_source"
    assert BY_ID["F-VII"].absent_forms["passive_participle"] == "blank_in_source"
    for p in INVENTORY.patterns:
        assert set(p.forms) | set(p.absent_forms) == set(FORM_COLUMNS)
        assert not set(p.forms) & set(p.absent_forms)


def test_gerunds_label_kept_with_documented_mapping():
    assert "gerunds" in FORM_COLUMNS and "verbal_noun" not in FORM_COLUMNS
    assert INVENTORY.terminology["gerunds"].source_label == "Gerunds"
    assert INVENTORY.terminology["gerunds"].mizan_field == "verbal_nouns"


def test_source_locators_present():
    for p in INVENTORY.patterns:
        assert p.source_ref.url == "https://www.learnarabiconline.com/verbal-paradigms/"
        assert p.source_ref.section_heading in {g.source_heading for g in INVENTORY.groups}


# ---- templates: radical slots, repeated placement, gemination, consonants ----
def tokens(template):
    out = []
    for e in template.elements:
        if e.kind == "radical":
            out.append(f"C{e.radical_index}" + ("*" if e.geminate else "") + ("^" if e.repeated_placement else ""))
        elif e.kind == "vowel":
            out.append(e.vowel)
        elif e.kind == "pattern_consonant":
            out.append(e.letter + ("*" if e.geminate else ""))
    return out


W, Y, N, T, M = "\u0648", "\u064a", "\u0646", "\u062a", "\u0645"
EXPECTED_PERFECTIVE = {   # written by hand, independent of the parser
    "F-II": ["C1", "a", "C2*", "a", "C3"],
    "F-III": ["C1", "aa", "C2", "a", "C3"],
    "F-IX": ["C1", "C2", "a", "C3*"],
    "F-XI": ["C1", "C2", "aa", "C3*"],
    "F-XII": ["C1", "C2", "a", W, "C2^", "a", "C3"],
    "F-XIII": ["C1", "C2", "a", W + "*", "a", "C3"],
    "F-XIV": ["C1*", "a", "C2*", "a", "C3"],
    "F-XV": ["C1*", "aa", "C2", "a", "C3"],
    "R-01": ["C1", "a", "C2", "C3", "a", "C3^"],
    "R-03": ["C1", "a", "C2", W, "a", "C3"],
    "R-05": ["C1", "a", W, "C2", "a", "C3"],
    "R-07": ["C1", "a", "C2", Y, "a", "C3"],
    "R-13": ["C1", "a", "C2", "C3", "aa"],
    "R-15": [M, "a", "C1", "C2", "a", "C3"],
    "R-18": ["C1", "C2", "a", N, "C3", "a", "C3^"],
    "R-20": ["C1", T, "a", "C2", "C3", "aa"],
    "Q-III": ["C1", "C2", "a", N, "C3", "a", "C4"],
    "Q-IV": ["C1", "C2", "a", "C3", "a", "C4*"],
}


@pytest.mark.parametrize("pid", sorted(EXPECTED_PERFECTIVE))
def test_perfective_templates_match_hand_written_expectations(pid):
    assert tokens(BY_ID[pid].templates["perfective_active"]) == EXPECTED_PERFECTIVE[pid]


def test_repeated_placement_exactly_where_expected_and_never_with_gemination():
    repeated = {p.pattern_id: p.structure.repeated_radical_slots
                for p in INVENTORY.patterns if p.structure and p.structure.repeated_radical_slots}
    assert repeated == {"F-XII": [2], "R-01": [3], "R-02": [3], "R-18": [3]}
    for p in INVENTORY.patterns:
        for t in p.templates.values():
            for e in t.elements:
                assert not (e.geminate and e.repeated_placement)


def test_gemination_is_separate_from_repeated_placement_and_from_pattern_consonants():
    assert BY_ID["F-II"].structure.geminated_radical_slots == [2]
    assert BY_ID["F-II"].structure.repeated_radical_slots == []
    assert BY_ID["F-XIII"].structure.geminated_pattern_consonants == [W]
    assert BY_ID["F-XIII"].structure.geminated_radical_slots == []
    assert BY_ID["F-XIV"].structure.geminated_radical_slots == [1, 2]
    assert BY_ID["Q-IV"].structure.geminated_radical_slots == [4]


def test_resembling_and_quadriliteral_twins_stay_distinct_records():
    for r, q in [("R-01", "Q-I"), ("R-02", "Q-II"), ("R-18", "Q-III")]:
        assert BY_ID[r].arity == 3 and BY_ID[q].arity == 4
        assert BY_ID[r].group != BY_ID[q].group
        assert [l.pattern_id for l in BY_ID[r].links] == [q]
        assert [l.pattern_id for l in BY_ID[q].links] == [r]
        assert BY_ID[r].source_ref.section_heading != BY_ID[q].source_ref.section_heading
        assert BY_ID[r].structure.repeated_radical_slots and not BY_ID[q].structure.repeated_radical_slots


def test_radical_first_occurrences_in_order_for_every_template():
    for p in INVENTORY.patterns:
        for stem, t in p.templates.items():
            t.check_radicals(p.arity)
            assert t.radical_slots() == list(range(1, p.arity + 1)), (p.pattern_id, stem)


def test_every_stem_is_a_template_or_has_a_stated_reason():
    for p in INVENTORY.patterns:
        for stem in STEM_NAMES:
            assert (stem in p.templates) != (stem in p.unavailable_templates), (p.pattern_id, stem)
        assert p.unavailable_templates["perfective_passive"] == "not_given_by_source"
        assert p.unavailable_templates["imperfective_passive"] == "not_given_by_source"


def test_withheld_templates_are_exactly_the_unresolved_ones():
    withheld = {(p.pattern_id, s): r for p in INVENTORY.patterns
                for s, r in p.unavailable_templates.items() if r != "not_given_by_source"}
    assert withheld == {
        ("F-IX", "imperative"): "unresolved_diacritic_conflict",
        ("F-XI", "imperative"): "unresolved_diacritic_conflict",
        ("Q-IV", "imperative"): "unresolved_diacritic_conflict",
        ("R-14", "imperfective_active"): "ambiguous_parse",
    }


def test_templates_render_back_to_their_source_forms():
    columns = {"perfective_active": "perfect", "imperfective_active": "imperfect", "imperative": "command"}
    checked = 0
    for p in INVENTORY.patterns:
        for stem, template in p.templates.items():
            rendered = render_template(template, p.radical_letter_map)
            source = p.forms[columns[stem]].values[0].normalized_form
            assert comparison_key(rendered) == comparison_key(source), (p.pattern_id, stem)
            checked += 1
    assert checked == 44 * 3 - 4


def test_structure_summary_comes_from_the_perfective_template():
    for p in INVENTORY.patterns:
        assert p.structure is not None and p.structure.radical_slots == list(range(1, p.arity + 1))


# ---- consistency with the existing engine catalogue (read-only comparison) ----
def _ref_tokens(template):
    return [t for e, t in zip(template.elements, _all_tokens(template)) if e.kind in
            ("radical", "vowel", "pattern_consonant")]


def _all_tokens(template):
    out = []
    for e in template.elements:
        if e.kind == "radical":
            out.append(f"C{e.radical_index}" + ("*" if e.geminate else "") + ("^" if e.repeated_placement else ""))
        elif e.kind == "vowel":
            out.append(e.vowel)
        elif e.kind == "pattern_consonant":
            out.append(e.letter + ("*" if e.geminate else ""))
        else:
            out.append(None)
    return out


def _engine_tokens(template):
    out = []
    for e in template.elements:
        if e.kind == "radical":
            out.append(f"C{e.radical_index}" + ("*" if e.geminate else "") + ("^" if e.repeated_placement else ""))
        elif e.kind == "vowel":
            out.append(e.vowel)
        elif e.kind == "affix":
            out.extend(list(e.affix))
        else:
            out.extend(list(e.consonant))
    return out


def test_derived_templates_agree_with_the_existing_catalogue_where_both_exist():
    engine = {m.definition.measure_id: m.definition.templates for m in list_measures()}
    compared = 0
    for p in INVENTORY.patterns:
        mid = p.engine_measure_id
        if mid in (None, "I"):
            continue
        for stem, template in p.templates.items():
            other = engine.get(mid, {}).get(stem)
            if other is None:
                continue
            assert _ref_tokens(template) == _engine_tokens(other), (p.pattern_id, stem)
            compared += 1
    assert compared == 23


def test_engine_measure_ids_exist_in_the_catalogue():
    ids = {m.definition.measure_id for m in list_measures()}
    assert {p.engine_measure_id for p in INVENTORY.patterns if p.engine_measure_id} <= ids


def test_inventory_is_data_not_engine_state():
    assert len(list_measures()) == 19           # the existing catalogue is untouched
    assert not any(m.engine_enabled for m in list_measures())


# ---- links, rules, isolation ----
def test_cross_references_between_datasets_are_consistent():
    assert check_cross_references() == []


def test_loader_returns_independent_copies():
    first = load_patterns()
    first.patterns[0].notes.append("changed")
    first.patterns.pop()
    again = load_patterns()
    assert len(again.patterns) == 44 and "changed" not in again.patterns[0].notes
    assert get_pattern("XX") is None and get_pattern("F-II").pattern_id == "F-II"