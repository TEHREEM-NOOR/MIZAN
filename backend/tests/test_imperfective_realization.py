
import pytest

from app.inflection.verbal import realize_imperfective


STEM = "\u0643\u0652\u062A\u064F\u0628"  # كْتُب


EXPECTED_INDICATIVE = {
    "third_singular_masculine": "\u064A\u064E\u0643\u0652\u062A\u064F\u0628\u064F",
    "third_singular_feminine": "\u062A\u064E\u0643\u0652\u062A\u064F\u0628\u064F",
    "third_dual_masculine": "\u064A\u064E\u0643\u0652\u062A\u064F\u0628\u064E\u0627\u0646\u0650",
    "third_dual_feminine": "\u062A\u064E\u0643\u0652\u062A\u064F\u0628\u064E\u0627\u0646\u0650",
    "third_plural_masculine": "\u064A\u064E\u0643\u0652\u062A\u064F\u0628\u064F\u0648\u0646\u064E",
    "third_plural_feminine": "\u064A\u064E\u0643\u0652\u062A\u064F\u0628\u0652\u0646\u064E",
    "second_singular_masculine": "\u062A\u064E\u0643\u0652\u062A\u064F\u0628\u064F",
    "second_singular_feminine": "\u062A\u064E\u0643\u0652\u062A\u064F\u0628\u0650\u064A\u0646\u064E",
    "second_dual_shared": "\u062A\u064E\u0643\u0652\u062A\u064F\u0628\u064E\u0627\u0646\u0650",
    "second_plural_masculine": "\u062A\u064E\u0643\u0652\u062A\u064F\u0628\u064F\u0648\u0646\u064E",
    "second_plural_feminine": "\u062A\u064E\u0643\u0652\u062A\u064F\u0628\u0652\u0646\u064E",
    "first_singular_shared": "\u0623\u064E\u0643\u0652\u062A\u064F\u0628\u064F",
    "first_plural_shared": "\u0646\u064E\u0643\u0652\u062A\u064F\u0628\u064F",
}


EXPECTED_SUBJUNCTIVE = {
    "third_singular_masculine": "\u064A\u064E\u0643\u0652\u062A\u064F\u0628\u064E",
    "third_singular_feminine": "\u062A\u064E\u0643\u0652\u062A\u064F\u0628\u064E",
    "third_dual_masculine": "\u064A\u064E\u0643\u0652\u062A\u064F\u0628\u064E\u0627",
    "third_dual_feminine": "\u062A\u064E\u0643\u0652\u062A\u064F\u0628\u064E\u0627",
    "third_plural_masculine": "\u064A\u064E\u0643\u0652\u062A\u064F\u0628\u064F\u0648\u0627",
    "third_plural_feminine": "\u064A\u064E\u0643\u0652\u062A\u064F\u0628\u0652\u0646\u064E",
    "second_singular_masculine": "\u062A\u064E\u0643\u0652\u062A\u064F\u0628\u064E",
    "second_singular_feminine": "\u062A\u064E\u0643\u0652\u062A\u064F\u0628\u0650\u064A",
    "second_dual_shared": "\u062A\u064E\u0643\u0652\u062A\u064F\u0628\u064E\u0627",
    "second_plural_masculine": "\u062A\u064E\u0643\u0652\u062A\u064F\u0628\u064F\u0648\u0627",
    "second_plural_feminine": "\u062A\u064E\u0643\u0652\u062A\u064F\u0628\u0652\u0646\u064E",
    "first_singular_shared": "\u0623\u064E\u0643\u0652\u062A\u064F\u0628\u064E",
    "first_plural_shared": "\u0646\u064E\u0643\u0652\u062A\u064F\u0628\u064E",
}


EXPECTED_JUSSIVE = {
    "third_singular_masculine": "\u064A\u064E\u0643\u0652\u062A\u064F\u0628\u0652",
    "third_singular_feminine": "\u062A\u064E\u0643\u0652\u062A\u064F\u0628\u0652",
    "third_dual_masculine": "\u064A\u064E\u0643\u0652\u062A\u064F\u0628\u064E\u0627",
    "third_dual_feminine": "\u062A\u064E\u0643\u0652\u062A\u064F\u0628\u064E\u0627",
    "third_plural_masculine": "\u064A\u064E\u0643\u0652\u062A\u064F\u0628\u064F\u0648\u0627",
    "third_plural_feminine": "\u064A\u064E\u0643\u0652\u062A\u064F\u0628\u0652\u0646\u064E",
    "second_singular_masculine": "\u062A\u064E\u0643\u0652\u062A\u064F\u0628\u0652",
    "second_singular_feminine": "\u062A\u064E\u0643\u0652\u062A\u064F\u0628\u0650\u064A",
    "second_dual_shared": "\u062A\u064E\u0643\u0652\u062A\u064F\u0628\u064E\u0627",
    "second_plural_masculine": "\u062A\u064E\u0643\u0652\u062A\u064F\u0628\u064F\u0648\u0627",
    "second_plural_feminine": "\u062A\u064E\u0643\u0652\u062A\u064F\u0628\u0652\u0646\u064E",
    "first_singular_shared": "\u0623\u064E\u0643\u0652\u062A\u064F\u0628\u0652",
    "first_plural_shared": "\u0646\u064E\u0643\u0652\u062A\u064F\u0628\u0652",
}


@pytest.mark.parametrize(
    ("slot_id", "expected"),
    EXPECTED_INDICATIVE.items(),
)
def test_all_thirteen_indicative_slots(slot_id, expected):
    result = realize_imperfective(STEM, slot_id, "indicative")

    assert result.original_form == expected
    assert result.vocalized_form == expected


@pytest.mark.parametrize(
    ("slot_id", "expected"),
    EXPECTED_SUBJUNCTIVE.items(),
)
def test_all_thirteen_subjunctive_slots(slot_id, expected):
    result = realize_imperfective(STEM, slot_id, "subjunctive")

    assert result.original_form == expected


@pytest.mark.parametrize(
    ("slot_id", "expected"),
    EXPECTED_JUSSIVE.items(),
)
def test_all_thirteen_jussive_slots(slot_id, expected):
    result = realize_imperfective(STEM, slot_id, "jussive")

    assert result.original_form == expected


def test_unvocalized_output_removes_diacritics_only():
    result = realize_imperfective(
        STEM,
        "third_singular_masculine",
        "indicative",
    )

    assert result.unvocalized_form == "\u064A\u0643\u062A\u0628"


def test_default_mood_is_indicative():
    result = realize_imperfective(
        STEM,
        "third_singular_masculine",
    )

    assert result.original_form == EXPECTED_INDICATIVE[
        "third_singular_masculine"
    ]


@pytest.mark.parametrize("invalid_mood", ["", "passive", "perfective", "unknown"])
def test_invalid_mood_is_rejected(invalid_mood):
    with pytest.raises(ValueError, match="Unsupported imperfective mood"):
        realize_imperfective(STEM, "third_singular_masculine", invalid_mood)


@pytest.mark.parametrize(
    "invalid_stem",
    [
        "",
        " ",
        "كْتُبَ",       # final vowel already supplied
        "كْتُبْ",       # final sukūn already supplied
        "كْتُبّ",       # geminate marker
        "كْتَى",        # weak-final
        "كتب",          # fewer than three vocalized-base letters
        "كْتُب abc",    # whitespace and non-Arabic material
    ],
)
def test_unsupported_stems_are_rejected(invalid_stem):
    with pytest.raises(ValueError):
        realize_imperfective(
            invalid_stem,
            "third_singular_masculine",
        )


def test_invalid_slot_is_rejected():
    with pytest.raises(ValueError, match="Unknown MSA verbal paradigm slot"):
        realize_imperfective(STEM, "invalid_slot")


def test_perfective_function_remains_available():
    from app.inflection.verbal import realize_perfective

    result = realize_perfective(
        "\u0643\u064E\u062A\u064E\u0628\u064E",
        "third_singular_masculine",
    )

    assert result.original_form == "\u0643\u064E\u062A\u064E\u0628\u064E"
