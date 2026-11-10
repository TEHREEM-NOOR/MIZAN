"""M5-T1 regression tests. Synthetic structural tests, NOT linguistic claims."""

import pytest

from app.root_pattern.classification import (
    RootClassificationError, apply_classification, classify_root,
)
from app.root_pattern.measures import list_measures, template_notation
from app.schemas.root_pattern import Root, StemTemplate, TemplateElement


def R(i, **kw):
    return TemplateElement(kind="radical", radical_index=i, **kw)


def V(q):
    return TemplateElement(kind="vowel", vowel=q)


def template(elements):
    return StemTemplate(measure_id="I", stem_type="perfective_active", elements=elements)


def test_repeated_placement_accepted_and_distinct_from_geminate():
    t = template([R(1), V("a"), R(2), V("a"), R(3), R(2, repeated_placement=True)])
    assert template_notation(t) == "C1aC2aC3C2^r"
    assert not any(e.geminate for e in t.elements)


def test_duplicate_radical_without_flag_rejected():
    with pytest.raises(ValueError):
        template([R(1), V("a"), R(2), R(2), R(3)])


def test_first_occurrence_cannot_be_repeated_placement():
    with pytest.raises(ValueError):
        template([R(1, repeated_placement=True), V("a"), R(2), R(3)])


def test_missing_or_misordered_slot_rejected():
    with pytest.raises(ValueError):
        template([R(1), V("a"), R(3), V("a"), R(2)])
    with pytest.raises(ValueError):
        template([R(1), V("a"), R(2), V("a")])


def test_geminate_and_repeated_cannot_combine():
    with pytest.raises(ValueError):
        R(2, geminate=True, repeated_placement=True)


def test_template_consonant_kind():
    el = TemplateElement(kind="template_consonant", consonant="\u062a")
    assert el.affix is None
    with pytest.raises(ValueError):
        TemplateElement(kind="template_consonant")
    with pytest.raises(ValueError):
        TemplateElement(kind="template_consonant", consonant="t")


def test_existing_inventory_unchanged():
    entries = list_measures()
    assert len(entries) == 19
    assert sum(len(e.definition.templates) for e in entries) == 37
    assert not any(e.engine_enabled for e in entries)


def test_apply_classification_fails_explicitly():
    bad = Root(radicals=["\u0642", "\u0627", "\u0644"])  # alif is not a radical
    assert classify_root(bad).success is False
    with pytest.raises(RootClassificationError) as info:
        apply_classification(bad)
    assert info.value.result.rules_applied == ["RC-09"]


def test_apply_classification_success_keeps_radicals():
    root = Root(radicals=list("\u0643\u062a\u0628"))
    out = apply_classification(root)
    assert out.root_class == "sound"
    assert out.radicals == root.radicals