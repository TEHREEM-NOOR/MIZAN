import pytest
from pydantic import ValidationError

from app.schemas import (
    AnalysisRequest,
    AnalysisResponse,
    CandidateAnalysis,
    MorphologicalFeatures,
    ModelMetadata,
    ProfileRef,
    Segmentation,
)

KATIB = "كَاتِب"
# Same letters with shadda and fatha in the two possible orders.
KATTABA_A = "\u0643\u064E\u062A\u064E\u0651\u0628\u064E"
KATTABA_B = "\u0643\u064E\u062A\u0651\u064E\u0628\u064E"


def make_response(**overrides):
    data = dict(
        input=KATIB,
        normalized_input=KATIB,
        profile=ProfileRef(id="msa", name="Modern Standard Arabic"),
        produced_by=ModelMetadata(id="test-model", name="Test model", kind="other"),
    )
    data.update(overrides)
    return AnalysisResponse(**data)


# ---------- request: valid ----------

def test_request_accepts_diacritized_word():
    request = AnalysisRequest(text=KATIB)
    assert request.text == KATIB


def test_request_preserves_input_exactly():
    text = "  " + KATIB + "  "
    assert AnalysisRequest(text=text).text == text


@pytest.mark.parametrize("text", [KATTABA_A, KATTABA_B])
def test_request_does_not_reorder_diacritics(text):
    assert AnalysisRequest(text=text).text == text


def test_shadda_orders_are_distinct_strings():
    assert KATTABA_A != KATTABA_B


def test_request_defaults_to_msa():
    assert AnalysisRequest(text=KATIB).profile == "msa"


def test_request_accepts_quranic_profile():
    assert AnalysisRequest(text=KATIB, profile="quranic").profile == "quranic"


# ---------- request: invalid ----------

@pytest.mark.parametrize(
    "text",
    [
        "",
        "   ",
        "hello",
        "12345",
        "ك" * 1001,
        "ك\x00ت",
        "ك\u202eت",  # right-to-left override
    ],
)
def test_request_rejects_invalid_text(text):
    with pytest.raises(ValidationError):
        AnalysisRequest(text=text)


@pytest.mark.parametrize("profile", ["MSA", "ms a", "", "1msa"])
def test_request_rejects_bad_profile_format(profile):
    with pytest.raises(ValidationError):
        AnalysisRequest(text=KATIB, profile=profile)


def test_request_rejects_unknown_field():
    with pytest.raises(ValidationError):
        AnalysisRequest(text=KATIB, colour="red")


# ---------- features and candidates ----------

def test_features_are_all_optional():
    features = MorphologicalFeatures()
    assert features.gender is None
    assert features.other == {}


def test_features_reject_unknown_value():
    with pytest.raises(ValidationError):
        MorphologicalFeatures(gender="neuter")


def test_candidate_allows_all_null_fields():
    candidate = CandidateAnalysis()
    assert candidate.root is None
    assert candidate.lemma is None
    assert candidate.confidence is None


def test_candidate_accepts_full_analysis():
    candidate = CandidateAnalysis(
        segmentation=Segmentation(stem=KATIB),
        lemma=KATIB,
        root=["ك", "ت", "ب"],
        pattern="فَاعِل",
        part_of_speech="NOUN",
        features=MorphologicalFeatures(gender="masculine"),
        confidence=0.5,
    )
    assert candidate.root == ["ك", "ت", "ب"]


@pytest.mark.parametrize(
    "root",
    [["ك"], ["ك", "ت", "ب", "د", "ر", "ز"], ["كت", "ب", "د"], ["a", "b", "c"]],
)
def test_candidate_rejects_bad_root(root):
    with pytest.raises(ValidationError):
        CandidateAnalysis(root=root)


@pytest.mark.parametrize("confidence", [-0.1, 1.1])
def test_candidate_rejects_confidence_out_of_range(confidence):
    with pytest.raises(ValidationError):
        CandidateAnalysis(confidence=confidence)


# ---------- response ----------

def test_response_supports_multiple_candidates():
    response = make_response(
        analyses=[
            CandidateAnalysis(lemma=KATIB, part_of_speech="NOUN"),
            CandidateAnalysis(lemma=KATIB, part_of_speech="ADJ"),
        ]
    )
    assert len(response.analyses) == 2


def test_response_allows_no_analyses():
    assert make_response().analyses == []


def test_response_rejects_changed_text_under_policy_none():
    with pytest.raises(ValidationError):
        make_response(normalized_input="كاتب")


def test_response_json_round_trip_keeps_diacritics():
    original = make_response(input=KATTABA_A, normalized_input=KATTABA_A)
    restored = AnalysisResponse.model_validate_json(original.model_dump_json())
    assert restored.input == KATTABA_A
    assert restored == original