"""M5 consolidated inventory: morphophonological rule dataset tests.

Structural tests only. They establish no linguistic truth, and they do not
test that any rule is correct or executable (no rule is implemented).
"""

import pytest
from pydantic import ValidationError

from app.root_pattern.reference.loader import check_cross_references, load_patterns, load_rules
from app.schemas.root_pattern_reference import (
    RuleInventory,
    RuleOperation,
    RuleOrdering,
    RuleRecord,
)

RULES = load_rules()
BY_ID = {r.rule_id: r for r in RULES.rules}
PATTERN_IDS = {p.pattern_id for p in load_patterns().patterns}
FAMILIES = {f.family: f for f in RULES.families}


def test_rule_ids_unique_and_well_formed():
    ids = [r.rule_id for r in RULES.rules]
    assert len(ids) == len(set(ids)) == 32
    assert all(i.startswith("MR-") for i in ids)


def test_every_rule_family_is_declared_with_an_extraction_status():
    assert set(FAMILIES) == {"hamza", "assimilated", "hollow", "deficient",
                             "doubled_geminate", "lafeef", "paradigm_specific"}
    assert {r.family for r in RULES.rules} <= set(FAMILIES)
    assert FAMILIES["paradigm_specific"].extraction_status == "extracted_from_supplied_reference"
    assert FAMILIES["doubled_geminate"].extraction_status == "summary_only"
    for name in ("hamza", "assimilated", "hollow", "deficient", "lafeef"):
        assert FAMILIES[name].extraction_status == "pending_source_extraction"


def test_no_invented_rules_for_families_whose_text_was_not_supplied():
    # Rules recorded in these families come only from paradigm-specific source prose.
    allowed = {"MR-IV-02": "hamza", "MR-VIII-01": "assimilated", "MR-VIII-02": "assimilated",
               "MR-IV-01": "hollow", "MR-II-02": "hollow", "MR-X-01": "hollow"}
    for family in ("hamza", "assimilated", "hollow", "deficient", "lafeef"):
        found = {r.rule_id for r in RULES.rules if r.family == family}
        assert found == {k for k, v in allowed.items() if v == family}, family


def test_doubled_family_has_the_seven_rules_plus_the_alternatives_placeholder():
    ids = sorted(r.rule_id for r in RULES.rules if r.family == "doubled_geminate")
    assert ids == [f"MR-DBL-{n:02d}" for n in range(1, 9)]
    for rid in ids:
        rule = BY_ID[rid]
        assert rule.status.source == "owner_summary_unchecked"
        assert rule.status.transcription == "uncertain" and rule.unresolved
        assert not rule.operations and not rule.examples and not rule.exceptions


def test_doubled_rule_two_states_vowel_transfer_precedes_gemination():
    ordering = BY_ID["MR-DBL-02"].ordering
    assert ordering.basis == "stated_in_source_text" and "before gemination" in BY_ID["MR-DBL-02"].description


def test_every_rule_has_explicit_scope_and_source():
    for r in RULES.rules:
        assert r.scope and r.scope_note
        assert set(r.scope) <= {"M5", "M6", "M7", "derived_nouns_reference"}
        assert r.source_ref.section_heading and r.source_ref.extraction_reference
        assert r.status.teacher == "pending" and r.status.engine == "not_implemented"


def test_scope_assignments_follow_the_stated_boundaries():
    assert BY_ID["MR-DBL-05"].scope == ["M7"] and BY_ID["MR-DBL-08"].scope == ["M7"]
    assert BY_ID["MR-V-01"].scope == ["M7"]                 # depends on a person prefix
    assert "M5" in BY_ID["MR-VIII-04"].scope
    assert BY_ID["MR-II-02"].scope == ["derived_nouns_reference"]
    assert BY_ID["MR-FI-01"].scope == ["M6"]


def test_operations_and_targets_use_the_controlled_vocabulary():
    for r in RULES.rules:
        for op in r.operations:
            assert op.operation and op.target
    with pytest.raises(ValidationError):
        RuleOperation(operation="invented_operation", target="C1")
    with pytest.raises(ValidationError):
        RuleOperation(operation="gemination", target="C9")


def test_ordering_is_only_numbered_where_the_source_states_it():
    stated = {r.rule_id for r in RULES.rules if r.operations and r.ordering.basis == "stated_in_source_text"}
    assert stated == {"MR-II-02", "MR-VIII-01"}
    for rid in stated:
        assert [o.order for o in BY_ID[rid].operations] == [1, 2]
    for r in RULES.rules:
        if r.ordering.basis == "not_stated":
            assert all(o.order is None for o in r.operations), r.rule_id


def test_ordering_validation_rejects_invented_sequences():
    data = BY_ID["MR-V-03"].model_dump(mode="json")
    data["operations"][0]["order"] = 1
    data["operations"][1]["order"] = 2
    with pytest.raises(ValidationError):
        RuleRecord.model_validate(data)
    data = BY_ID["MR-II-02"].model_dump(mode="json")
    data["operations"][1]["order"] = 1                       # not ascending
    with pytest.raises(ValidationError):
        RuleRecord.model_validate(data)


def test_exceptions_are_represented_where_the_source_gives_them():
    assert BY_ID["MR-IV-02"].exceptions and BY_ID["MR-X-01"].exceptions
    assert BY_ID["MR-VIII-02"].exceptions[0].source_text is not None


def test_uncertain_rules_say_why():
    uncertain = [r for r in RULES.rules if r.status.transcription == "uncertain"]
    assert uncertain and all(r.unresolved for r in uncertain)
    assert {"MR-III-02", "MR-V-03", "MR-VI-01", "MR-VI-02", "MR-VIII-02", "MR-VIII-03",
            "MR-VIII-05", "MR-VIII-06"} <= {r.rule_id for r in uncertain}


def test_pattern_and_class_references_resolve():
    assert check_cross_references() == []
    for r in RULES.rules:
        assert set(r.affected_pattern_ids) <= PATTERN_IDS


def test_dependencies_must_exist_and_not_be_self_referential():
    data = RULES.model_dump(mode="json")
    data["rules"][0]["ordering"] = {"basis": "not_stated", "depends_on": ["MR-NOPE-01"], "note": None}
    with pytest.raises(ValidationError):
        RuleInventory.model_validate(data)
    data = RULES.model_dump(mode="json")
    data["rules"][0]["ordering"] = {"basis": "not_stated", "depends_on": [data["rules"][0]["rule_id"]], "note": None}
    with pytest.raises(ValidationError):
        RuleInventory.model_validate(data)
    assert BY_ID["MR-VI-02"].ordering.depends_on == ["MR-V-03"]


def test_duplicate_rule_ids_and_undeclared_families_are_rejected():
    data = RULES.model_dump(mode="json")
    data["rules"].append(dict(data["rules"][0]))
    with pytest.raises(ValidationError):
        RuleInventory.model_validate(data)
    data = RULES.model_dump(mode="json")
    data["families"] = [f for f in data["families"] if f["family"] != "hamza"]
    with pytest.raises(ValidationError):
        RuleInventory.model_validate(data)


def test_examples_keep_source_text_and_forms_with_diffs():
    for r in RULES.rules:
        for e in r.examples:
            assert e.source_text
            for form in (e.underlying, e.result):
                if form is not None:
                    assert form.source_form and form.normalization_diff.policy_id
    assert BY_ID["MR-II-02"].underlying_form.source_form != BY_ID["MR-II-02"].resulting_form.source_form


def test_form_viii_environments_are_separate_rules():
    viii = [r for r in RULES.rules if "F-VIII" in r.affected_pattern_ids]
    assert len(viii) == 6 and all(r.rule_id.startswith("MR-VIII-") for r in viii)


def test_rules_are_not_implemented_and_not_engine_connected():
    assert all(r.status.engine == "not_implemented" for r in RULES.rules)
    assert all(not p.status.engine == "implemented" for p in load_patterns().patterns)