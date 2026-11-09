"""M5-T3 tests: engine behaviour only. They establish no linguistic truth."""

import pytest

from app.root_pattern.combination import EPENTHETIC_PREFIX, FATHA, KASRA, SHADDA
from app.root_pattern.derivation import generate_all_measures, generate_measure
from app.root_pattern.recognition import analyze
from app.schemas.root_pattern import Root

K, T, B = "\u0643", "\u062a", "\u0628"
KTB = Root(radicals=[K, T, B])
DHRJ = Root(radicals=["\u062f", "\u0647", "\u0631", "\u062c"])


def codes(result):
    return [i.code for i in result.issues if i.severity == "error"]


def test_measure_iv_generates_encoded_cells_and_reports_the_rest():
    report = generate_measure(KTB, "IV", acknowledge_unverified=True)
    by = {e.stem_type: e.result for e in report.entries}
    assert by["perfective_active"].success and by["perfective_passive"].success
    for stem in ("imperfective_active", "imperfective_passive", "imperative"):
        assert not by[stem].success
        assert codes(by[stem]) == ["TEMPLATE_NOT_ENCODED"]


def test_features_labelled():
    report = generate_measure(KTB, "II", acknowledge_unverified=True)
    features = {e.stem_type: e.features for e in report.entries}
    assert features["perfective_passive"] == {"aspect": "perfective", "voice": "passive"}
    assert features["imperative"]["mood"] == "imperative"


def test_measure_i_imperative_with_lexical_u_fails_inside_report():
    report = generate_measure(KTB, "I", lexical_vowel="u", acknowledge_unverified=True)
    imperative = next(e for e in report.entries if e.stem_type == "imperative").result
    assert codes(imperative) == ["EPENTHESIS_VOWEL_UNRESOLVED"]


def test_unacknowledged_generation_fails_everywhere():
    report = generate_measure(KTB, "II")
    assert all(codes(e.result) == ["UNVERIFIED_NOT_ACKNOWLEDGED"] for e in report.entries)


def test_summary_skips_catalogue_and_not_established():
    summary = generate_all_measures(KTB, lexical_vowel_for_i="a", acknowledge_unverified=True)
    skipped = {i.code for i in summary.skipped}
    assert {"CATALOGUE_ONLY", "NOT_ESTABLISHED_FOR_MSA"} <= skipped
    assert "QI" not in {r.measure_id for r in summary.reports}
    assert "I" in {r.measure_id for r in summary.reports}


@pytest.mark.parametrize("root", [KTB, DHRJ])
def test_every_generated_form_is_recognised_back(root):
    summary = generate_all_measures(root, lexical_vowel_for_i="a", acknowledge_unverified=True)
    checked = 0
    for report in summary.reports:
        for entry in report.entries:
            if not entry.result.success:
                continue
            stem = entry.result.stem
            result = analyze(stem.surface, acknowledge_unverified=True)
            assert result.success, (report.measure_id, entry.stem_type)
            assert any(
                c.root.radicals == root.radicals and c.measure_id == report.measure_id
                and c.stem_type == entry.stem_type for c in result.candidates
            ), (report.measure_id, entry.stem_type)
            checked += 1
    assert checked > 0


def test_imperative_and_imperfective_are_told_apart_by_prefix():
    imperative = generate_measure(KTB, "I", lexical_vowel="i", acknowledge_unverified=True)
    imperf = next(e for e in imperative.entries if e.stem_type == "imperfective_active").result
    imper = next(e for e in imperative.entries if e.stem_type == "imperative").result
    assert imper.stem.surface == EPENTHETIC_PREFIX + imperf.stem.surface
    a = analyze(imperf.stem.surface, acknowledge_unverified=True)
    b = analyze(imper.stem.surface, acknowledge_unverified=True)
    assert any(c.stem_type == "imperfective_active" for c in a.candidates)
    assert not any(c.stem_type == "imperative" for c in a.candidates)
    assert any(c.stem_type == "imperative" for c in b.candidates)


def test_weak_root_candidate_rejected_not_analysed():
    hollow_shape = "\u0642" + FATHA + "\u0648" + SHADDA + FATHA + "\u0644"   # II-shaped, root q-w-l
    result = analyze(hollow_shape, acknowledge_unverified=True)
    assert not result.success
    assert codes(result) == ["NO_SUPPORTED_ANALYSIS"]
    assert any(r.code == "ROOT_CLASS_UNSUPPORTED" for r in result.rejected)


@pytest.mark.parametrize("text,expected", [
    ("", "EMPTY_INPUT"),
    ("   ", "EMPTY_INPUT"),
    (K + T + B, "UNVOCALIZED_INPUT_UNSUPPORTED"),
    (K + FATHA + " " + T + FATHA, "INPUT_NOT_SINGLE_WORD"),
    (K + FATHA, "NO_MATCHING_TEMPLATE"),
])
def test_input_rejections(text, expected):
    assert codes(analyze(text, acknowledge_unverified=True)) == [expected]


def test_analysis_requires_acknowledgement():
    assert codes(analyze(K + FATHA + T + FATHA + B )) == ["UNVERIFIED_NOT_ACKNOWLEDGED"]


def test_ambiguity_flag_matches_candidate_count():
    result = analyze(K + FATHA + T + FATHA + B , acknowledge_unverified=True)
    assert result.success and result.ambiguous == (len(result.candidates) > 1)
    assert all("Unverified" in c.explanation for c in result.candidates)
    assert [(c.measure_id, c.stem_type) for c in result.candidates] == [("I", "perfective_active")]


def test_kasra_constant_used():
    assert KASRA and EPENTHETIC_PREFIX.endswith(KASRA)