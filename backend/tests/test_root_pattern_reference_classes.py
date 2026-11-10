"""M5 consolidated inventory: root classification inventory tests.

Roots here are fixtures, not linguistic claims.
"""

import pytest
from pydantic import ValidationError

from app.root_pattern.classification import (
    RootClassificationError,
    apply_classification,
    classify_root,
)
from app.root_pattern.reference.classes import inventory_classes_for
from app.root_pattern.reference.loader import load_root_classes
from app.schemas.root_pattern import Root

CLASSES = load_root_classes()
BY_ID = {c.class_id: c for c in CLASSES.classes}

W, Y, HAMZA, ALEF_HAMZA = "\u0648", "\u064a", "\u0621", "\u0623"
K, T, B, L, Q, R, M, D, A = ("\u0643", "\u062a", "\u0628", "\u0644", "\u0642",
                             "\u0631", "\u0645", "\u062f", "\u0639")
ALEF, MAKSURA, MARBUTA = "\u0627", "\u0649", "\u0629"


def classes(*radicals):
    return inventory_classes_for(classify_root(Root(radicals=list(radicals))))


def test_the_eight_required_classes_are_present():
    assert set(BY_ID) == {"RCL-SOUND", "RCL-HAMZATED", "RCL-ASSIMILATED", "RCL-HOLLOW",
                          "RCL-DEFICIENT", "RCL-DOUBLED", "RCL-LAFEEF_SEPARATED", "RCL-LAFEEF_JOINED"}
    assert BY_ID["RCL-LAFEEF_SEPARATED"].positions == [1, 3]
    assert BY_ID["RCL-LAFEEF_JOINED"].positions == [2, 3]


def test_no_class_is_exclusive_and_status_is_independent():
    for c in CLASSES.classes:
        assert c.exclusive is False
        assert c.status.teacher == "pending" and c.status.engine == "not_implemented"
        assert c.status.source == "owner_summary_unchecked"   # not claimed as LAO-verified


def test_engine_property_names_are_mapped_not_renamed_silently():
    assert BY_ID["RCL-DEFICIENT"].engine_properties == ["defective"]
    assert BY_ID["RCL-DOUBLED"].engine_properties == ["geminate"]
    assert any("defective" in n for n in BY_ID["RCL-DEFICIENT"].notes)


@pytest.mark.parametrize("radicals,expected", [
    ((K, T, B), ["RCL-SOUND"]),
    ((W, A, D), ["RCL-ASSIMILATED"]),
    ((Y, T, B), ["RCL-ASSIMILATED"]),
    ((Q, W, L), ["RCL-HOLLOW"]),
    ((R, M, Y), ["RCL-DEFICIENT"]),
    ((M, D, D), ["RCL-DOUBLED"]),
])
def test_single_property_roots(radicals, expected):
    assert classes(*radicals) == expected


@pytest.mark.parametrize("radicals", [
    (ALEF_HAMZA, K, L), (K, ALEF_HAMZA, L), (K, L, ALEF_HAMZA),            # hamza in each position
    (HAMZA, K, L), (K, HAMZA, L), (K, L, HAMZA),
])
def test_hamzated_in_every_position(radicals):
    assert classes(*radicals) == ["RCL-HAMZATED"]


@pytest.mark.parametrize("radicals,expected", [
    ((W, Q, Y), {"RCL-ASSIMILATED", "RCL-DEFICIENT", "RCL-LAFEEF_SEPARATED"}),
    ((R, W, Y), {"RCL-HOLLOW", "RCL-DEFICIENT", "RCL-LAFEEF_JOINED"}),
    ((W, W, Y), {"RCL-ASSIMILATED", "RCL-HOLLOW", "RCL-DEFICIENT",
                 "RCL-LAFEEF_SEPARATED", "RCL-LAFEEF_JOINED"}),
    ((Y, K, ALEF_HAMZA), {"RCL-ASSIMILATED", "RCL-HAMZATED"}),
])
def test_combined_classifications_keep_every_property(radicals, expected):
    assert set(classes(*radicals)) == expected


def test_owner_examples_classify_as_stated():
    for c in CLASSES.classes:
        for example in c.examples:
            assert c.class_id in classes(*example.root), example.word.source_form


def test_preserves_underlying_radicals_separately_from_surface_forms():
    example = BY_ID["RCL-DEFICIENT"].examples[0]
    assert example.root == [R, M, Y]                      # underlying root: ya
    assert MAKSURA in example.word.source_form            # surface realization: alif maqsura
    assert MAKSURA not in "".join(example.root)


def test_quadriliterals_only_get_defined_classes():
    assert inventory_classes_for(classify_root(Root(radicals=["\u062f", "\u062d", R, "\u062c"]))) == ["RCL-SOUND"]
    assert inventory_classes_for(classify_root(Root(radicals=[ALEF_HAMZA, "\u0633", K, L]))) == ["RCL-HAMZATED"]
    assert inventory_classes_for(classify_root(Root(radicals=[W, "\u0633", W, "\u0633"]))) == []


@pytest.mark.parametrize("radicals", [[K, T], [K, T, B, L, Q], [], [K, "", B], ["k", "t", "b"]])
def test_invalid_root_lengths_and_characters_never_reach_classification(radicals):
    with pytest.raises(ValidationError):
        Root(radicals=radicals)


@pytest.mark.parametrize("bad", [ALEF, MAKSURA, MARBUTA])
def test_failed_classification_never_becomes_a_successful_class(bad):
    result = classify_root(Root(radicals=[K, bad, L]))
    assert result.success is False and result.root_class == "unclassified"
    assert result.issues and result.issues[0].severity == "error"
    assert inventory_classes_for(result) == []
    with pytest.raises(RootClassificationError):
        apply_classification(Root(radicals=[K, bad, L]))


def test_failed_result_cannot_be_constructed_as_success():
    from app.schemas.root_classification import RootClassification
    with pytest.raises(ValidationError):
        RootClassification(success=False, radicals=[K, T, B], arity=3, root_class="unclassified", notice="n")
    with pytest.raises(ValidationError):
        RootClassification(success=True, radicals=[K, T, B], arity=3, root_class="hollow",
                           is_mixed=True, notice="n")


def test_mixed_roots_keep_the_full_property_list():
    result = classify_root(Root(radicals=[Y, K, ALEF_HAMZA]))
    assert result.is_mixed and result.root_class == "unclassified"
    assert set(result.properties) == {"assimilated", "hamzated"}