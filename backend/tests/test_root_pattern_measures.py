
"""M5-T05 measure inventory tests.

All linguistic templates and operations remain UNVERIFIED.
The seven catalogue-only records are not enabled for generation.
"""

import ast
import importlib.util

import pytest

from app.root_pattern.measures import (
    UNSUPPORTED,
    get_measure,
    list_measures,
    template_notation,
)


ORDER = [
    "I", "II", "III", "IV", "V", "VI",
    "VII", "VIII", "IX", "X",
    "XI", "XII", "XIII", "XIV", "XV",
    "QI", "QII", "QIII", "QIV",
]

CATALOGUE_ONLY = {
    "XI", "XII", "XIII", "XIV", "XV", "QIII", "QIV"
}

ARCHAIC_POETIC = {"XI", "XII", "XIII", "XIV", "XV"}
RARE_MSA = {"QIII", "QIV"}


TABLE_5_1 = {
    "I": {
        "perfective_active": "C1aC2VC3",
        "perfective_passive": "C1uC2iC3",
        "imperfective_active": "C1C2VC3",
        "imperfective_passive": "C1C2aC3",
    },
    "II": {
        "perfective_active": "C1aC2~aC3",
        "perfective_passive": "C1uC2~iC3",
        "imperfective_active": "C1aC2~iC3",
        "imperfective_passive": "C1aC2~aC3",
    },
    "III": {
        "perfective_active": "C1aAC2aC3",
        "perfective_passive": "C1uwC2iC3",
        "imperfective_active": "C1aAC2iC3",
        "imperfective_passive": "C1aAC2aC3",
    },
    "IV": {
        "perfective_active": "^AaC1C2aC3",
        "perfective_passive": "^AuC1C2iC3",
    },
    "V": {
        "perfective_active": "taC1aC2~aC3",
        "perfective_passive": "tuC1uC2~iC3",
        "imperfective_active": "taC1aC2~aC3",
    },
    "QI": {
        "perfective_active": "C1aC2C3aC4",
        "perfective_passive": "C1uC2C3iC4",
        "imperfective_active": "C1aC2C3iC4",
        "imperfective_passive": "C1aC2C3aC4",
    },
    "QII": {
        "perfective_active": "taC1aC2C3aC4",
        "perfective_passive": "tuC1uC2C3iC4",
        "imperfective_active": "taC1aC2C3aC4",
    },
}


SECONDARY_PERFECTIVE = {
    "I": "C1aC2VC3",
    "II": "C1aC2~aC3",
    "III": "C1aAC2aC3",
    "IV": "^AaC1C2aC3",
    "V": "taC1aC2~aC3",
    "VI": "taC1aAC2aC3",
    "VII": "inC1aC2aC3",
    "VIII": "iC1taC2aC3",
    "IX": "iC1C2aC3~",
    "X": "istaC1C2aC3",
    "QI": "C1aC2C3aC4",
    "QII": "taC1aC2C3aC4",
}

SECONDARY_INITIAL_I = {"VII", "VIII", "IX", "X"}


def by_id():
    return {
        entry.definition.measure_id: entry
        for entry in list_measures()
    }


def operations_for(entry, stem_type):
    return [
        operation
        for operation in entry.surface_operations
        if stem_type in operation.stem_types
    ]


def test_inventory_ids_and_order():
    assert [
        entry.definition.measure_id
        for entry in list_measures()
    ] == ORDER


@pytest.mark.parametrize("measure_id", ORDER)
def test_entry_basics(measure_id):
    entry = by_id()[measure_id]
    definition = entry.definition
    provenance = definition.provenance

    assert definition.profile == "msa"
    assert entry.all_rules_unverified is True
    assert entry.engine_enabled is False
    assert provenance.verification == "unverified"
    assert provenance.evidence_status == "source_supported"
    assert provenance.sources
    assert all(source.locator for source in provenance.sources)


@pytest.mark.parametrize("measure_id", sorted(TABLE_5_1))
def test_matches_table_5_1(measure_id):
    templates = by_id()[measure_id].definition.templates

    for stem_type, expected in TABLE_5_1[measure_id].items():
        assert template_notation(templates[stem_type]) == expected, (
            measure_id,
            stem_type,
        )

    extra = (
        set(templates)
        - set(TABLE_5_1[measure_id])
        - {"imperative"}
    )
    assert not extra


@pytest.mark.parametrize("measure_id", list(SECONDARY_PERFECTIVE))
def test_matches_secondary_summary(measure_id):
    entry = by_id()[measure_id]

    underlying = template_notation(
        entry.definition.templates["perfective_active"]
    )

    operations = operations_for(entry, "perfective_active")

    if measure_id in SECONDARY_INITIAL_I:
        assert len(operations) == 1
        assert operations[0].operation == "initial_epenthesis"
        shown = "i" + underlying
    else:
        assert operations == []
        shown = underlying

    assert shown == SECONDARY_PERFECTIVE[measure_id]


def test_initial_epenthesis_is_stem_specific():
    entries = by_id()

    expected = {
        "I": {"imperative"},
        "VII": {"perfective_active"},
        "VIII": {"perfective_active"},
        "IX": {"perfective_active"},
        "X": {"perfective_active", "imperative"},
                }

    for measure_id, expected_stems in expected.items():
        entry = entries[measure_id]

        actual_stems = {
            stem_type
            for operation in entry.surface_operations
            if operation.operation == "initial_epenthesis"
            for stem_type in operation.stem_types
        }

        assert actual_stems == expected_stems, measure_id


def test_initial_epenthesis_provenance_status():
    entries = by_id()

    expected_status = {
        "I": "source_supported",
        "VII": "source_supported",
        "VIII": "generalization",
        "IX": "generalization",
        "X": "generalization",
    }

    for measure_id, status in expected_status.items():
        operations = entries[measure_id].surface_operations

        assert len(operations) == 1
        provenance = operations[0].provenance

        assert provenance.evidence_status == status
        assert provenance.verification == "unverified"
        assert provenance.sources
        assert all(source.locator for source in provenance.sources)


def test_imperative_equals_imperfective_active_when_present():
    for entry in list_measures():
        templates = entry.definition.templates

        if "imperfective_active" in templates:
            assert "imperative" in templates
            assert (
                templates["imperative"].elements
                == templates["imperfective_active"].elements
            )
        else:
            assert "imperative" not in templates


def test_uncertain_cells_are_not_encoded_and_are_listed():
    entries = by_id()

    iv = entries["IV"].definition.templates

    assert not {
        "imperfective_active",
        "imperfective_passive",
        "imperative",
    } & set(iv)

    assert "imperfective_passive" not in (
        entries["V"].definition.templates
    )
    assert "imperfective_passive" not in (
        entries["QII"].definition.templates
    )

    for measure_id in ("IV", "V", "QII"):
        assert any(
            "Q2" in unresolved
            for unresolved in entries[measure_id].unresolved
        )


def test_every_incomplete_measure_explains_what_is_missing():
    for entry in list_measures():
        if len(entry.definition.templates) < 5:
            assert entry.unresolved, entry.definition.measure_id


def test_surface_operations_only_reference_available_stem_types():
    for entry in list_measures():
        available = set(entry.definition.templates)

        for operation in entry.surface_operations:
            assert operation.stem_types
            assert set(operation.stem_types) <= available


def test_lexical_vowel_only_in_measure_i_active_stems():
    for entry in list_measures():
        for stem_type, template in entry.definition.templates.items():
            has_lexical_vowel = any(
                element.kind == "vowel"
                and element.vowel == "lexical"
                for element in template.elements
            )

            expected = (
                entry.definition.measure_id == "I"
                and stem_type in (
                    "perfective_active",
                    "imperfective_active",
                    "imperative",
                )
            )

            assert has_lexical_vowel == expected, (
                entry.definition.measure_id,
                stem_type,
            )


def test_catalogue_only_measures_are_present_but_not_operational():
    entries = by_id()

    assert set(UNSUPPORTED) == CATALOGUE_ONLY

    for measure_id in CATALOGUE_ONLY:
        entry = entries[measure_id]

        assert entry.definition.templates == {}
        assert entry.engine_enabled is False
        assert entry.all_rules_unverified is True
        assert entry.definition.provenance.verification == "unverified"
        assert entry.definition.provenance.sources
        assert entry.unresolved
        assert entry.notes


def test_archaic_poetic_measure_metadata():
    entries = by_id()

    for measure_id in ARCHAIC_POETIC:
        entry = entries[measure_id]

        assert entry.variety == "archaic_poetic"
        assert entry.msa_status == "not_established"


def test_rare_quadriliteral_measure_metadata():
    entries = by_id()

    for measure_id in RARE_MSA:
        entry = entries[measure_id]

        assert entry.variety == "msa"
        assert entry.msa_status == "rare_attested"


def test_get_measure_and_isolation():
    assert get_measure("II").definition.measure_id == "II"
    assert get_measure("XVI") is None
    assert get_measure("QIII").definition.measure_id == "QIII"

    first = list_measures()
    first[0].notes.append("changed")
    first[0].definition.templates.clear()

    again = list_measures()

    assert "changed" not in again[0].notes
    assert again[0].definition.templates
    assert list_measures() == list_measures()


def test_total_template_count():
    assert sum(
        len(entry.definition.templates)
        for entry in list_measures()
    ) == 37


@pytest.mark.parametrize(
    "module",
    [
        "app.root_pattern.measures",
        "app.schemas.root_pattern_inventory",
    ],
)
def test_imports_only_shared_schemas(module):
    origin = importlib.util.find_spec(module).origin

    with open(origin, encoding="utf-8-sig") as source_file:
        tree = ast.parse(source_file.read())

    found = {
        node.module
        for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom)
        and node.module
        and node.module.startswith("app.")
    }

    allowed = {
        "app.schemas.base",
        "app.schemas.provenance",
        "app.schemas.root_pattern",
        "app.schemas.root_pattern_inventory",
    }

    assert found <= allowed, found - allowed
