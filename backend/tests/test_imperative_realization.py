import pytest

from app.inflection.verbal import realize_imperative


@pytest.mark.parametrize(
    ("slot_id", "expected"),
    [
        ("second_singular_masculine", "\u0627\u064F\u0643\u0652\u062A\u064F\u0628\u0652"),
        ("second_singular_feminine", "\u0627\u064F\u0643\u0652\u062A\u064F\u0628\u0650\u064A"),
        ("second_dual_shared", "\u0627\u064F\u0643\u0652\u062A\u064F\u0628\u064E\u0627"),
        ("second_plural_masculine", "\u0627\u064F\u0643\u0652\u062A\u064F\u0628\u064F\u0648\u0627"),
        ("second_plural_feminine", "\u0627\u064F\u0643\u0652\u062A\u064F\u0628\u0652\u0646\u064E"),
    ],
)
def test_regular_form_i_imperative_forms(slot_id, expected):
    result = realize_imperative("\u0643\u0652\u062A\u064F\u0628", slot_id)

    assert result.original_form == expected
    assert result.vocalized_form == expected


@pytest.mark.parametrize(
    ("stem", "slot_id", "expected"),
    [
        (
            "\u0641\u0652\u062A\u064E\u062D",
            "second_singular_masculine",
            "\u0627\u0650\u0641\u0652\u062A\u064E\u062D\u0652",
        ),
        (
            "\u0636\u0652\u0631\u0650\u0628",
            "second_singular_masculine",
            "\u0627\u0650\u0636\u0652\u0631\u0650\u0628\u0652",
        ),
    ],
)
def test_imperative_hamza_vowel_from_second_radical(
    stem, slot_id, expected
):
    result = realize_imperative(stem, slot_id)

    assert result.original_form == expected


@pytest.mark.parametrize(
    "slot_id",
    [
        "third_singular_masculine",
        "first_singular_shared",
        "first_plural_shared",
    ],
)
def test_non_second_person_slots_are_rejected(slot_id):
    with pytest.raises(ValueError, match="second-person"):
        realize_imperative("\u0643\u0652\u062A\u064F\u0628", slot_id)


@pytest.mark.parametrize(
    "stem",
    [
        "",
        "\u0643\u062A\u0628",  # Unvocalized
        "\u0643\u0652\u062A\u0628",  # Missing second-radical vowel
        "\u0643\u062A\u0652\u0628",  # Missing first-radical sukun
        "\u0645\u064E\u0631\u0652\u0645\u0650\u064A",  # Weak-final
        "\u0645\u064E\u062F\u0652\u062F\u0651",  # Geminate
    ],
)
def test_unsupported_stems_are_rejected(stem):
    with pytest.raises(ValueError):
        realize_imperative(stem, "second_singular_masculine")


def test_unvocalized_form_is_returned():
    result = realize_imperative(
        "\u0643\u0652\u062A\u064F\u0628",
        "second_singular_masculine",
    )

    assert result.unvocalized_form == "\u0627\u0643\u062A\u0628"