"""M5-T05 measure inventory tests. Everything checked here is UNVERIFIED data."""

import ast
import importlib.util

import pytest

from app.root_pattern.measures import (
    UNSUPPORTED,
    get_measure,
    list_measures,
    template_notation,
)

ORDER = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "QI", "QII"]

# Table 5.1 as printed in Ch. 5 p. 68 (chapter notation), except that the
# root-selected final vowels of Measure I are encoded as V (lexical).
TABLE_5_1 = {
    "I": {"perfective_active": "C1aC2VC3", "perfective_passive": "C1uC2iC3",
          "imperfective_active": "C1C2VC3", "imperfective_passive": "C1C2aC3"},
    "II": {"perfective_active": "C1aC2~aC3", "perfective_passive": "C1uC2~iC3",
           "imperfective_active": "C1aC2~iC3", "imperfective_passive": "C1aC2~aC3"},
    "III": {"perfective_active": "C1aAC2aC3", "perfective_passive": "C1uwC2iC3",
            "imperfective_active": "C1aAC2iC3", "imperfective_passive": "C1aAC2aC3"},
    "IV": {"perfective_active": "^AaC1C2aC3", "perfective_passive": "^AuC1C2iC3"},
    "V": {"perfective_active": "taC1aC2~aC3", "perfective_passive": "tuC1uC2~iC3",
          "imperfective_active": "taC1aC2~aC3"},
    "QI": {"perfective_active": "C1aC2C3aC4", "perfective_passive": "C1uC2C3iC4",
           "imperfective_active": "C1aC2C3iC4", "imperfective_passive": "C1aC2C3aC4"},
    "QII": {"perfective_active": "taC1aC2C3aC4", "perfective_passive": "tuC1uC2C3iC4",
            "imperfective_active": "taC1aC2C3aC4"},
}

# Perfective active (past 3ms) from the secondary summary, Section 1.1 / 7.3.2,
# written with its initial vowel where the summary shows one.
SECONDARY_PERFECTIVE = {
    "I": "C1aC2VC3", "II": "C1aC2~aC3", "III": "C1aAC2aC3", "IV": "^AaC1C2aC3",
    "V": "taC1aC2~aC3", "VI": "taC1aAC2aC3", "VII": "inC1aC2aC3", "VIII": "iC1taC2aC3",
    "IX": "iC1C2aC3~", "X": "istaC1C2aC3", "QI": "C1aC2C3aC4", "QII": "taC1aC2C3aC4",
}


def by_id():
    return {e.definition.measure_id: e for e in list_measures()}


def test_inventory_ids_and_order():
    assert [e.definition.measure_id for e in list_measures()] == ORDER


@pytest.mark.parametrize("measure_id", ORDER)
def test_entry_basics(measure_id):
    e = by_id()[measure_id]
    d = e.definition
    prov = d.provenance
    assert d.profile == "msa" and e.all_rules_unverified is True
    assert prov.verification == "unverified" and prov.evidence_status == "source_supported"
    assert prov.sources and all(s.locator for s in prov.sources)
    want = 4 if measure_id.startswith("Q") else 3
    for template in d.templates.values():
        radicals = [x for x in template.elements if x.kind == "radical"]
        assert len(radicals) == want


@pytest.mark.parametrize("measure_id", sorted(TABLE_5_1))
def test_matches_table_5_1(measure_id):
    templates = by_id()[measure_id].definition.templates
    for stem_type, expected in TABLE_5_1[measure_id].items():
        assert template_notation(templates[stem_type]) == expected, (measure_id, stem_type)
    extra = set(templates) - set(TABLE_5_1[measure_id]) - {"imperative"}
    assert not extra


@pytest.mark.parametrize("measure_id", ORDER)
def test_matches_secondary_summary(measure_id):
    e = by_id()[measure_id]
    shown = template_notation(e.definition.templates["perfective_active"])
    prefix = "i" if e.initial_epenthesis else ""
    assert prefix + shown == SECONDARY_PERFECTIVE[measure_id]


def test_imperative_equals_imperfective_active_when_present():
    for e in list_measures():
        t = e.definition.templates
        if "imperfective_active" in t:
            assert t["imperative"].elements == t["imperfective_active"].elements
        else:
            assert "imperative" not in t


def test_uncertain_cells_are_not_encoded_and_are_listed():
    entries = by_id()
    iv = entries["IV"].definition.templates
    assert not {"imperfective_active", "imperfective_passive", "imperative"} & set(iv)
    assert "imperfective_passive" not in entries["V"].definition.templates
    assert "imperfective_passive" not in entries["QII"].definition.templates
    for mid in ("IV", "V", "QII"):
        assert any("Q2" in u for u in entries[mid].unresolved)


def test_every_incomplete_measure_explains_what_is_missing():
    for e in list_measures():
        if len(e.definition.templates) < 5:
            assert e.unresolved, e.definition.measure_id


def test_epenthesis_flag_only_for_vii_to_x():
    flagged = [e.definition.measure_id for e in list_measures() if e.initial_epenthesis]
    assert flagged == ["VII", "VIII", "IX", "X"]


def test_lexical_vowel_only_in_measure_i_active_stems():
    for e in list_measures():
        for st, t in e.definition.templates.items():
            has = any(x.vowel == "lexical" for x in t.elements)
            expected = e.definition.measure_id == "I" and st in (
                "perfective_active", "imperfective_active", "imperative")
            assert has == expected, (e.definition.measure_id, st)


def test_unsupported_measures_are_listed_and_absent():
    assert set(UNSUPPORTED) == {"XI", "XII", "XIII", "XIV", "XV", "QIII", "QIV"}
    assert not set(UNSUPPORTED) & set(by_id())
    assert all(UNSUPPORTED.values())


def test_get_measure_and_isolation():
    assert get_measure("II").definition.measure_id == "II"
    assert get_measure("XVI") is None and get_measure("QIII") is None
    first = list_measures()
    first[0].notes.append("changed")
    first[0].definition.templates.clear()
    again = list_measures()
    assert "changed" not in again[0].notes and again[0].definition.templates
    assert list_measures() == list_measures()


def test_total_template_count():
    assert sum(len(e.definition.templates) for e in list_measures()) == 37


@pytest.mark.parametrize("module", ["app.root_pattern.measures",
                                    "app.schemas.root_pattern_inventory"])
def test_imports_only_shared_schemas(module):
    origin = importlib.util.find_spec(module).origin
    tree = ast.parse(open(origin, encoding="utf-8").read())
    found = {n.module for n in ast.walk(tree)
             if isinstance(n, ast.ImportFrom) and n.module and n.module.startswith("app.")}
    allowed = {"app.schemas.base", "app.schemas.provenance", "app.schemas.root_pattern",
               "app.schemas.root_pattern_inventory"}
    assert found <= allowed, found - allowed