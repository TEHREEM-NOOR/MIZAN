import pytest

from app.inflection.verbal import realize_perfective

# Escapes are used on purpose: file/console encoding cannot corrupt them.
FATHA = "\u064E"
DAMMA = "\u064F"
SUKUN = "\u0652"

# kataba without the final vowel mark: كَتَب
K = "\u0643\u064E\u062A\u064E\u0628"

STEM_FATHA = K + FATHA          # كَتَبَ
STEM_SUKUN = K + SUKUN          # كَتَبْ

EXPECTED_PERFECTIVE_FORMS = {
    "third_singular_masculine": K + FATHA,                                  # كَتَبَ
    "third_singular_feminine": K + FATHA + "\u062A\u0652",                  # كَتَبَتْ
    "third_dual_masculine": K + FATHA + "\u0627",                           # كَتَبَا
    "third_dual_feminine": K + FATHA + "\u062A\u064E\u0627",                # كَتَبَتَا
    "third_plural_masculine": K + DAMMA + "\u0648\u0627",                   # كَتَبُوا
    "third_plural_feminine": K + SUKUN + "\u0646\u064E",                    # كَتَبْنَ
    "second_singular_masculine": K + SUKUN + "\u062A\u064E",                # كَتَبْتَ
    "second_singular_feminine": K + SUKUN + "\u062A\u0650",                 # كَتَبْتِ
    "second_dual_shared": K + SUKUN + "\u062A\u064F\u0645\u064E\u0627",     # كَتَبْتُمَا
    "second_plural_masculine": K + SUKUN + "\u062A\u064F\u0645\u0652",      # كَتَبْتُمْ
    "second_plural_feminine": K + SUKUN + "\u062A\u064F\u0646\u064E\u0651", # كَتَبْتُنَّ
    "first_singular_shared": K + SUKUN + "\u062A\u064F",                    # كَتَبْتُ
    "first_plural_shared": K + SUKUN + "\u0646\u064E\u0627",                # كَتَبْنَا
}

# Hamzated strong stem: قَرَأ
Q = "\u0642\u064E\u0631\u064E\u0623"


def test_expected_table_has_thirteen_slots():
    assert len(EXPECTED_PERFECTIVE_FORMS) == 13


@pytest.mark.parametrize("stem", [STEM_FATHA, STEM_SUKUN])
@pytest.mark.parametrize(
    ("slot_id", "expected_form"),
    EXPECTED_PERFECTIVE_FORMS.items(),
)
def test_all_thirteen_slots_for_both_stem_representations(
    stem,
    slot_id,
    expected_form,
):
    result = realize_perfective(stem, slot_id)

    assert result.original_form == expected_form
    assert result.vocalized_form == expected_form


@pytest.mark.parametrize(
    "slot_id", list(EXPECTED_PERFECTIVE_FORMS)
)
def test_both_representations_are_equivalent(slot_id):
    a = realize_perfective(STEM_FATHA, slot_id)
    b = realize_perfective(STEM_SUKUN, slot_id)

    assert a.vocalized_form == b.vocalized_form
    assert a.unvocalized_form == b.unvocalized_form


@pytest.mark.parametrize(
    ("slot_id", "expected_unvocalized"),
    [
        ("third_singular_masculine", "\u0643\u062A\u0628"),
        ("third_plural_masculine", "\u0643\u062A\u0628\u0648\u0627"),
        ("second_singular_masculine", "\u0643\u062A\u0628\u062A"),
        ("first_plural_shared", "\u0643\u062A\u0628\u0646\u0627"),
    ],
)
def test_unvocalized_representation_is_preserved_separately(
    slot_id,
    expected_unvocalized,
):
    result = realize_perfective(STEM_FATHA, slot_id)

    assert result.unvocalized_form == expected_unvocalized
    assert result.vocalized_form != result.unvocalized_form


@pytest.mark.parametrize("stem", [Q + FATHA, Q + SUKUN])
def test_hamzated_strong_stem_with_both_representations(stem):
    result = realize_perfective(stem, "first_singular_shared")

    assert result.vocalized_form == Q + SUKUN + "\u062A\u064F"  # قَرَأْتُ
    assert result.unvocalized_form == "\u0642\u0631\u0623\u062A"
    assert "\u0623" in result.vocalized_form  # hamza preserved


@pytest.mark.parametrize(
    "stem",
    [
        "\u062F\u064E\u0639\u064E\u0627",  # دَعَا
        "\u0631\u064E\u0645\u064E\u0649",  # رَمَى
    ],
)
def test_weak_final_stems_are_rejected(stem):
    with pytest.raises(ValueError, match="Weak-final"):
        realize_perfective(stem, "first_singular_shared")


def test_geminate_stem_is_rejected():
    with pytest.raises(ValueError, match="Geminate"):
        realize_perfective(
            "\u0645\u064E\u062F\u064E\u0651", "first_singular_shared"
        )


def test_unvocalized_stem_is_rejected():
    with pytest.raises(ValueError, match="vocalized stem"):
        realize_perfective("\u0643\u062A\u0628", "first_singular_shared")


@pytest.mark.parametrize("stem", ["", "   "])
def test_empty_stem_is_rejected(stem):
    with pytest.raises(ValueError):
        realize_perfective(stem, "first_singular_shared")


def test_outer_whitespace_is_rejected():
    with pytest.raises(ValueError, match="outer whitespace"):
        realize_perfective(" " + STEM_FATHA, "first_singular_shared")


def test_lone_mark_is_rejected():
    with pytest.raises(ValueError):
        realize_perfective(FATHA, "first_singular_shared")


def test_unknown_slot_is_rejected():
    with pytest.raises(ValueError, match="Unknown MSA"):
        realize_perfective(STEM_FATHA, "second_dual_masculine")