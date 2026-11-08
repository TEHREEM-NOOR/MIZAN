import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
BASE = "/api/v1/knowledge/concepts"


def test_list_all_concepts():
    r = client.get(BASE)
    assert r.status_code == 200
    data = r.json()
    assert data["count"] == len(data["concepts"]) == 11
    assert data["notice"]


def test_search_by_term_is_exact_and_case_insensitive():
    r = client.get(BASE, params={"q": "PHONEME"})
    assert [c["concept_id"] for c in r.json()["concepts"]] == ["kb-phoneme"]


def test_search_by_term_with_spaces():
    r = client.get(BASE, params={"q": "Place of articulation"})
    assert [c["concept_id"] for c in r.json()["concepts"]] == ["kb-place_of_articulation"]


def test_search_by_id():
    r = client.get(BASE, params={"q": "kb-voicing"})
    assert r.json()["count"] == 1


def test_search_no_match_is_empty_200():
    r = client.get(BASE, params={"q": "zzz"})
    assert r.status_code == 200 and r.json()["count"] == 0


def test_concept_detail():
    r = client.get(f"{BASE}/kb-allophone")
    assert r.status_code == 200
    assert r.json()["provenance"]["verification"] == "unverified"


def test_unknown_concept_is_404_in_standard_shape():
    r = client.get(f"{BASE}/kb-zzz")
    assert r.status_code == 404
    assert r.json()["error"]["code"] == "http_error"


@pytest.mark.parametrize("bad", ["BAD_ID", "phoneme"])
def test_malformed_concept_id_is_422(bad):
    assert client.get(f"{BASE}/{bad}").status_code == 422