"""M5-T4 API tests: transport and contract only, no linguistic claims."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
KTB = ["\u0643", "\u062a", "\u0628"]
PREFIX = "/api/v1/root-pattern"


def test_measures_lists_all_19_with_status():
    body = client.get(f"{PREFIX}/measures").json()
    assert len(body["measures"]) == 19 and body["all_rules_unverified"] is True
    by = {m["measure_id"]: m for m in body["measures"]}
    assert by["XI"]["generation_available"] is False
    assert by["QIII"]["generation_available"] is False
    assert by["II"]["generation_available"] is True
    assert not any(m["engine_enabled"] for m in body["measures"])


def test_classification_rules_listed():
    assert len(client.get(f"{PREFIX}/classification-rules").json()) == 10


def test_classify_sound_and_failure():
    ok = client.post(f"{PREFIX}/classify", json={"radicals": KTB}).json()
    assert ok["success"] is True and ok["root_class"] == "sound"
    bad = client.post(f"{PREFIX}/classify", json={"radicals": ["\u0642", "\u0627", "\u0644"]}).json()
    assert bad["success"] is False


def test_generate_and_round_trip():
    r = client.post(f"{PREFIX}/generate", json={
        "radicals": KTB, "measure_id": "II", "acknowledge_unverified": True})
    assert r.status_code == 200
    entry = next(e for e in r.json()["entries"] if e["stem_type"] == "perfective_active")
    assert entry["result"]["success"] is True
    surface = entry["result"]["stem"]["surface"]
    a = client.post(f"{PREFIX}/analyze", json={"text": surface, "acknowledge_unverified": True}).json()
    assert a["success"] is True and a["candidates"][0]["measure_id"] == "II"


def test_generate_without_acknowledgement_reports_failure():
    r = client.post(f"{PREFIX}/generate", json={"radicals": KTB, "measure_id": "II"}).json()
    assert all(not e["result"]["success"] for e in r["entries"])


def test_unknown_measure_is_404():
    r = client.post(f"{PREFIX}/generate", json={
        "radicals": KTB, "measure_id": "XVI", "acknowledge_unverified": True})
    assert r.status_code == 404


def test_invalid_input_is_422():
    assert client.post(f"{PREFIX}/classify", json={"radicals": ["a", "b", "c"]}).status_code == 422
    assert client.post(f"{PREFIX}/classify", json={"radicals": KTB[:2]}).status_code == 422
    assert client.post(f"{PREFIX}/classify", json={"radicals": KTB, "extra": 1}).status_code == 422
    assert client.post(f"{PREFIX}/analyze", json={"text": ""}).status_code == 422
    assert client.post(f"{PREFIX}/generate", json={
        "radicals": KTB, "measure_id": "II", "lexical_vowel": "x"}).status_code == 422