from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

URL = "/api/v1/text/process"
KAF, TA, BA = "\u0643", "\u062a", "\u0628"
FATHA = "\u064e"
KATABA = KAF + FATHA + TA + FATHA + BA + FATHA
SENTENCE = KATABA + " \u0627\u0644\u0637\u0651\u064e\u0627\u0644\u0650\u0628\u064f."
BISMILLAH = "\u0628\u0650\u0633\u0652\u0645\u0650 \u0627\u0644\u0644\u0651\u064e\u0647\u0650"


def post(**body):
    return client.post(URL, json=body)


def test_successful_processing_with_defaults():
    response = post(text=SENTENCE)
    assert response.status_code == 200
    data = response.json()
    assert data["original_text"] == SENTENCE
    assert data["normalized_text"] == SENTENCE
    assert data["profile"] == "msa"
    assert data["normalization_policy"] == "none"
    assert len(data["characters"]) == len(SENTENCE)
    assert len(data["orthography"]) == len(SENTENCE)
    assert [t["text"] for t in data["tokens"]][0] == KATABA
    assert data["metadata"]["morphological_analysis_performed"] is False
    assert data["warnings"] == []


def test_original_input_is_preserved_exactly():
    text = "  " + KATABA + "  "
    data = post(text=text).json()
    assert data["original_text"] == text


def test_response_has_real_results_not_placeholders():
    data = post(text=KATABA).json()
    assert data["characters"][0]["code_point"] == "U+0643"
    assert data["characters"][1]["diacritic_name"] == "fatha"
    assert data["orthography"][0]["category"] == "base_letter"
    assert data["tokens"][0]["start"] == 0 and data["tokens"][0]["end"] == 6
    assert data["orthography_summary"] == {"base_letter": 3, "short_vowel": 3}


def test_msa_with_normalization():
    data = post(text=KATABA, profile="msa", normalization_policy="remove_diacritics").json()
    assert data["normalized_text"] == KAF + TA + BA
    assert data["original_text"] == KATABA
    assert data["normalization"]["changed"] is True
    assert data["warnings"]


def test_quranic_profile_request():
    response = post(text=BISMILLAH, profile="quranic", normalization_policy="unicode_nfc")
    assert response.status_code == 200
    data = response.json()
    assert data["profile"] == "quranic"
    assert len(data["tokens"]) == 2
    assert "Quranic" in data["metadata"]["profile_note"]


def test_quranic_profile_rejects_destructive_policy():
    response = post(text=KATABA, profile="quranic", normalization_policy="remove_diacritics")
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"


def test_unsupported_profile():
    response = post(text=KATABA, profile="klingon")
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"


def test_unsupported_normalization_policy():
    response = post(text=KATABA, normalization_policy="strip_all")
    assert response.status_code == 422


def test_empty_and_whitespace_input():
    assert post(text="").status_code == 422
    assert post(text="   ").status_code == 422


def test_text_without_arabic_letter():
    assert post(text="hello").status_code == 422


def test_control_character_is_rejected():
    assert post(text=KAF + "\u0000").status_code == 422


def test_maximum_text_length():
    assert post(text=KAF * 1000).status_code == 200
    assert post(text=KAF * 1001).status_code == 422


def test_missing_text_and_extra_field():
    assert post(profile="msa").status_code == 422
    assert post(text=KATABA, unexpected=1).status_code == 422


def test_wrong_method():
    response = client.get(URL)
    assert response.status_code == 405
    assert response.json()["error"]["code"] == "http_error"


def test_quranic_sign_with_msa_profile_warns():
    data = post(text=KAF + " \u06de").json()
    assert [t["token_type"] for t in data["tokens"]] == ["arabic_word", "quranic_sign"]
    assert any("Quranic" in w for w in data["warnings"])


def test_policies_endpoint():
    response = client.get("/api/v1/text/policies")
    assert response.status_code == 200
    data = response.json()
    assert data["default_policy"] == "none"
    names = [p["policy"] for p in data["policies"]]
    assert names[0] == "none" and len(names) == 7
    quranic = [p["policy"] for p in data["policies"] if p["suitable_for_quranic"]]
    assert quranic == ["none", "unicode_nfc", "unicode_nfd"]


def test_existing_endpoints_still_work():
    assert client.get("/api/v1/profiles").status_code == 200