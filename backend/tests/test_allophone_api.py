import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
URL = "/api/v1/phonology/allophones"


def get(**params):
    return client.get(URL, params=params)


def ids(r):
    return {a["allophone_id"] for a in r.json()["allophones"]}


def test_list_all():
    r = get()
    assert r.status_code == 200
    data = r.json()
    assert data["count"] == len(data["allophones"]) == 5
    assert data["notice"]
    assert len(data["statuses"]) == 4


def test_filter_by_phoneme():
    assert ids(get(phoneme_id="msa-c-q")) == {
        "msa-allo-q_glottal_stop", "msa-allo-q_voiced_velar_stop",
    }


def test_filter_by_status():
    assert get(status="profile_specific").json()["count"] == 4
    assert ids(get(status="unimplemented")) == {"msa-allo-emphatic_vowel_coloring"}
    assert get(status="documented_rule").json()["count"] == 0


def test_phoneme_without_records_is_empty_200():
    r = get(phoneme_id="msa-c-b")
    assert r.status_code == 200 and r.json()["count"] == 0


def test_profile_filter():
    assert get(profile="quranic").json()["count"] == 0


def test_unknown_phoneme_is_404_in_standard_shape():
    r = get(phoneme_id="msa-c-zzz")
    assert r.status_code == 404
    assert r.json()["error"]["code"] == "http_error"


@pytest.mark.parametrize(
    "params", [{"status": "certain"}, {"phoneme_id": "BAD ID"}, {"profile": "x"}]
)
def test_invalid_values_return_422(params):
    r = get(**params)
    assert r.status_code == 422
    assert r.json()["error"]["code"] == "validation_error"


def test_records_carry_provenance():
    for a in get().json()["allophones"]:
        assert a["provenance"]["verification"] == "unverified"