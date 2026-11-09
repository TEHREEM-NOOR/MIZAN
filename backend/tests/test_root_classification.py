"""M5-T04 classification tests. Roots here are test fixtures, not linguistic claims."""

import ast
import importlib.util
import itertools

import pytest
from pydantic import ValidationError

from app.root_pattern.classification import (
    NOTICE,
    apply_classification,
    classify_root,
    list_rules,
)
from app.schemas.root_classification import RootClassification
from app.schemas.root_pattern import Root

# Letters used in fixtures (Unicode escapes; names are for the reader).
KAF, TA, BA = "\u0643", "\u062a", "\u0628"
WAW, YA = "\u0648", "\u064a"
SAD, LAM, QAF, REH, MEEM, DAL, JEEM, HAH = (
    "\u0635", "\u0644", "\u0642", "\u0631", "\u0645", "\u062f", "\u062c", "\u062d")
HAMZA, HAMZA_ALEF, HAMZA_ALEF_BELOW = "\u0621", "\u0623", "\u0625"
KHA, THAL, SEEN, ZAIN, FEH, NOON = "\u062e", "\u0630", "\u0633", "\u0632", "\u0641", "\u0646"
ALEF, ALEF_MAKSURA, TEH_MARBUTA = "\u0627", "\u0649", "\u0629"


def make(*radicals):
    try:
        return Root(radicals=list(radicals))
    except ValidationError:
        pytest.skip("Root rejects this letter, so it cannot reach the classifier")


def cls(*radicals):
    return classify_root(make(*radicals))


# ---- single classes (triliteral) ----
@pytest.mark.parametrize("radicals, expected", [
    ((KAF, TA, BA), "sound"),
    ((WAW, SAD, LAM), "assimilated"),
    ((YA, SEEN, REH), "assimilated"),
    ((QAF, WAW, LAM), "hollow"),
    ((REH, MEEM, YA), "defective"),
    ((MEEM, DAL, DAL), "geminate"),
    ((HAMZA_ALEF, KHA, THAL), "hamzated"),
    ((QAF, REH, HAMZA), "hamzated"),
    ((KAF, LAM, KAF), "sound"),  # C1 = C3 is not gemination
])
def test_single_classes(radicals, expected):
    r = cls(*radicals)
    assert r.success and r.root_class == expected and not r.is_mixed


def test_properties_and_positions():
    r = cls(WAW, FEH, YA)
    assert r.root_class == "doubly_weak"
    assert r.properties == ["assimilated", "defective"]
    assert r.weak_positions == [1, 3]


def test_doubly_weak_c2_c3():
    r = cls(REH, WAW, YA)
    assert r.root_class == "doubly_weak" and r.properties == ["hollow", "defective"]


# ---- mixed ----
def test_hollow_plus_hamzated_is_mixed():
    r = cls(JEEM, YA, HAMZA)
    assert r.root_class == "unclassified" and r.is_mixed
    assert r.properties == ["hollow", "hamzated"]
    assert "RC-08" in r.rules_applied


def test_geminate_with_weak_is_mixed():
    r = cls(KAF, WAW, WAW)
    assert r.is_mixed and r.properties == ["hollow", "defective", "geminate"]


# ---- hamza identity ----
@pytest.mark.parametrize("seat", [HAMZA, HAMZA_ALEF, HAMZA_ALEF_BELOW])
def test_hamza_seats_flagged_and_not_normalized(seat):
    r = cls(seat, MEEM, NOON)
    assert r.root_class == "hamzated" and r.hamza_positions == [1]
    assert r.radicals[0] == seat


# ---- rejection ----
@pytest.mark.parametrize("bad", [ALEF, ALEF_MAKSURA, TEH_MARBUTA])
def test_non_radical_letters_fail(bad):
    r = cls(KAF, bad, LAM)
    assert not r.success and r.root_class == "unclassified"
    assert r.issues[0].code == "NON_RADICAL_LETTER" and r.rules_applied == ["RC-09"]


# ---- quadriliteral ----
def test_quadriliteral_sound_and_reduplicated():
    assert cls(DAL, HAH, REH, JEEM).root_class == "sound"
    assert cls(ZAIN, LAM, ZAIN, LAM).root_class == "sound"


def test_quadriliteral_weak_is_unclassified_with_warning():
    r = cls(WAW, SEEN, WAW, SEEN)
    assert r.success and r.root_class == "unclassified" and not r.is_mixed
    assert r.weak_positions == [1, 3]
    assert [i.code for i in r.issues] == ["QUAD_WEAK_UNDEFINED"]


def test_quadriliteral_hamzated():
    assert cls(HAMZA_ALEF, SEEN, KAF, LAM).root_class == "hamzated"


# ---- purity, contract, rules ----
def test_input_not_changed_and_deterministic():
    root = make(QAF, WAW, LAM)
    before = root.model_dump()
    assert classify_root(root) == classify_root(root)
    assert root.model_dump() == before


def test_apply_classification_sets_class_keeps_radicals():
    root = make(QAF, WAW, LAM)
    out = apply_classification(root)
    assert out.root_class == "hollow" and out.radicals == root.radicals
    assert root.root_class == "unclassified"


def test_result_is_always_marked_unverified():
    r = cls(KAF, TA, BA)
    assert r.all_rules_unverified is True and r.notice == NOTICE


def test_rules_table():
    rules = list_rules()
    ids = [r.rule_id for r in rules]
    assert ids == [f"RC-{n:02d}" for n in range(1, 11)]
    assert all(r.provenance.verification == "unverified" for r in rules)
    assert any(r.provenance.evidence_status == "engineering_assumption" for r in rules)


def test_schema_invariants():
    with pytest.raises(ValidationError):  # failure needs an error issue
        RootClassification(success=False, radicals=[KAF, TA, BA], arity=3,
                           root_class="unclassified", notice="n")
    with pytest.raises(ValidationError):  # mixed must be unclassified
        RootClassification(success=True, radicals=[KAF, TA, BA], arity=3,
                           root_class="hollow", is_mixed=True, notice="n")


@pytest.mark.parametrize("n", [3, 4])
def test_exhaustive_small_alphabet(n):
    rule_ids = {r.rule_id for r in list_rules()}
    for combo in itertools.product([WAW, YA, HAMZA, KAF, BA], repeat=n):
        r = classify_root(Root(radicals=list(combo)))
        assert r.success and r.radicals == list(combo)
        assert set(r.rules_applied) <= rule_ids
        if r.root_class == "sound":
            assert r.properties == [] and not r.weak_positions and not r.hamza_positions
        if r.is_mixed:
            assert r.root_class == "unclassified"


# ---- boundary ----
@pytest.mark.parametrize("module", ["app.root_pattern.classification",
                                    "app.schemas.root_classification"])
def test_imports_only_shared_schemas(module):
    origin = importlib.util.find_spec(module).origin
    tree = ast.parse(open(origin, encoding="utf-8").read())
    found = {n.module for n in ast.walk(tree)
             if isinstance(n, ast.ImportFrom) and n.module and n.module.startswith("app.")}
    allowed = {"app.schemas.provenance", "app.schemas.root_classification",
               "app.schemas.root_pattern", "app.schemas.base"}
    assert found <= allowed, found - allowed