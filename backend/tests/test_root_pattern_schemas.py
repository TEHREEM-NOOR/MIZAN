"""M5-T03 contract tests (proposal). Fixtures are test data, not linguistic claims."""

import ast
import importlib.util

import pytest
from pydantic import ValidationError

from app.schemas.provenance import Provenance, SourceRef
from app.schemas.root_pattern import (
    DerivedStem,
    MeasureDefinition,
    RuleApplication,
    Root,
    StemResult,
    StemTemplate,
    TemplateElement,
    ValidationIssue,
)

KSR = ["\u0643", "\u0633", "\u0631"]


def rad(i, geminate=False):
    return TemplateElement(kind="radical", radical_index=i, geminate=geminate)


def vow(v):
    return TemplateElement(kind="vowel", vowel=v)


def prov():
    return Provenance(
        evidence_status="source_supported",
        sources=[SourceRef(title="Inheritance-based Approach to Arabic Verbal "
                           "Root-and-Pattern Morphology", author="Al-Najem",
                           year=2007, locator="p. 68, Table 5.1 (OCR, unchecked)")],
    )


def measure_ii_template():
    return StemTemplate(measure_id="II", stem_type="perfective_active",
                        elements=[rad(1), vow("a"), rad(2, True), vow("a"), rad(3)])


# ---- Root ----
@pytest.mark.parametrize("radicals", [KSR, ["\u062f", "\u062d", "\u0631", "\u062c"]])
def test_root_valid(radicals):
    assert Root(radicals=radicals).arity == len(radicals)


@pytest.mark.parametrize("radicals", [
    ["\u0643", "\u062a"], ["\u0627", "\u0628", "\u062a", "\u062b", "\u062c"], ["k", "s", "r"],
    ["\u0643\u0633", "\u0631", "\u062a"], ["\u0643", "", "\u0631"], [],
])
def test_root_invalid(radicals):
    with pytest.raises(ValidationError):
        Root(radicals=radicals)


def test_root_keeps_hamza_seat_and_order():
    assert Root(radicals=["\u0623", "\u0645", "\u0631"]).radicals == ["\u0623", "\u0645", "\u0631"]


def test_root_class_defaults_unclassified_and_rejects_unknown():
    assert Root(radicals=KSR).root_class == "unclassified"
    with pytest.raises(ValidationError):
        Root(radicals=KSR, root_class="mixed")


def test_extra_fields_forbidden():
    with pytest.raises(ValidationError):
        Root(radicals=KSR, transliteration="ksr")


# ---- TemplateElement ----
def test_element_rules():
    assert TemplateElement(kind="affix", affix="\u062a").affix == "\u062a"
    for bad in (
        dict(kind="radical"),
        dict(kind="radical", radical_index=1, vowel="a"),
        dict(kind="vowel"),
        dict(kind="vowel", vowel="a", geminate=True),
        dict(kind="affix"),
        dict(kind="affix", affix="t"),
        dict(kind="affix", affix="\u062a", radical_index=1),
    ):
        with pytest.raises(ValidationError):
            TemplateElement(**bad)


# ---- StemTemplate / MeasureDefinition ----
def test_measure_ii_template_ok():
    assert len(measure_ii_template().elements) == 5


def test_form_i_lexical_vowel_representable():
    t = StemTemplate(measure_id="I", stem_type="perfective_active",
                     elements=[rad(1), vow("a"), rad(2), vow("lexical"), rad(3)])
    assert t.elements[3].vowel == "lexical"


def test_infix_template_representable():
    StemTemplate(measure_id="VIII", stem_type="perfective_active",
                 elements=[rad(1), TemplateElement(kind="affix", affix="\u062a"),
                           vow("a"), rad(2), vow("a"), rad(3)])


@pytest.mark.parametrize("measure_id", ["XVI", "QV", "", "ii", "Q", "IIII"])
def test_invalid_measure_ids(measure_id):
    with pytest.raises(ValidationError):
        StemTemplate(measure_id=measure_id, stem_type="perfective_active",
                     elements=[rad(1), vow("a"), rad(2), vow("a"), rad(3)])


def test_template_radical_order_and_arity():
    with pytest.raises(ValidationError):
        StemTemplate(measure_id="II", stem_type="perfective_active",
                     elements=[rad(2), vow("a"), rad(1), vow("a"), rad(3)])
    with pytest.raises(ValidationError):  # quadriliteral needs 4 radicals
        StemTemplate(measure_id="QI", stem_type="perfective_active",
                     elements=[rad(1), vow("a"), rad(2), vow("a"), rad(3)])
    StemTemplate(measure_id="QI", stem_type="perfective_active",
                 elements=[rad(1), vow("a"), rad(2), rad(3), vow("a"), rad(4)])


def test_measure_definition_ok_and_mismatch():
    m = MeasureDefinition(measure_id="II", provenance=prov(),
                          templates={"perfective_active": measure_ii_template()})
    assert m.arity == 3 and m.provenance.verification == "unverified"
    with pytest.raises(ValidationError):
        MeasureDefinition(measure_id="III", provenance=prov(),
                          templates={"perfective_active": measure_ii_template()})
    with pytest.raises(ValidationError):
        MeasureDefinition(measure_id="II", provenance=prov(),
                          templates={"imperative": measure_ii_template()})


# ---- DerivedStem ----
def stem(**kw):
    base = dict(root=Root(radicals=KSR), measure_id="II", stem_type="perfective_active",
                underlying="x", surface="x")
    base.update(kw)
    return DerivedStem(**base)


def test_derived_stem_rules():
    stem()
    with pytest.raises(ValidationError):
        stem(surface="y")  # changed with no recorded operation
    stem(surface="y", operations=[RuleApplication(
        step=1, rule_id="TEST-01", description="test", before="x", after="y")])
    with pytest.raises(ValidationError):
        stem(measure_id="QI")  # arity mismatch


# ---- StemResult ----
def test_result_rules():
    n = "unverified"
    assert StemResult(success=True, stem=stem(), notice=n).all_rules_unverified is True
    err = ValidationIssue(code="E1", message="no")
    assert StemResult(success=False, issues=[err], notice=n).stem is None
    for bad in (
        dict(success=True, notice=n),
        dict(success=True, stem=stem(), issues=[err], notice=n),
        dict(success=False, notice=n),
        dict(success=False, stem=stem(), issues=[err], notice=n),
        dict(success=False, issues=[ValidationIssue(code="W", message="w", severity="warning")], notice=n),
    ):
        with pytest.raises(ValidationError):
            StemResult(**bad)


# ---- Boundary ----
def test_module_imports_only_shared_neutral_schemas():
    """M5 contracts must not depend on M4, M6 or any engine package."""
    origin = importlib.util.find_spec("app.schemas.root_pattern").origin
    tree = ast.parse(open(origin, encoding="utf-8").read())
    allowed = {"app.schemas.arabic", "app.schemas.base",
               "app.schemas.profile", "app.schemas.provenance"}
    found = {n.module for n in ast.walk(tree)
             if isinstance(n, ast.ImportFrom) and n.module and n.module.startswith("app.")}
    assert found <= allowed, found - allowed