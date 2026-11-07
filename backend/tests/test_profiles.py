from fastapi.testclient import TestClient

from app.main import app
from app.profiles.registry import get_profile, list_profiles
from app.schemas.profile import ProfileRef

client = TestClient(app, raise_server_exceptions=False)


def test_list_endpoint_returns_msa_and_quranic():
    response = client.get("/api/v1/profiles")
    assert response.status_code == 200
    ids = [p["id"] for p in response.json()]
    assert ids == ["msa", "quranic"]


def test_profile_ids_are_unique():
    ids = [p.id for p in list_profiles()]
    assert len(ids) == len(set(ids))


def test_no_profile_claims_to_be_available():
    for profile in list_profiles():
        assert profile.status != "available"
        for resource in profile.resources:
            assert resource.status != "available"


def test_profiles_state_their_limitations():
    for profile in list_profiles():
        assert profile.limitations


def test_quranic_is_separate_from_msa():
    msa, quranic = get_profile("msa"), get_profile("quranic")
    assert msa is not None and quranic is not None
    assert msa.name != quranic.name
    assert msa.resources is not quranic.resources


def test_arabic_names_are_preserved_in_json():
    body = client.get("/api/v1/profiles/msa").json()
    assert body["arabic_name"] == "العربية الفصحى الحديثة"


def test_get_one_profile():
    response = client.get("/api/v1/profiles/quranic")
    assert response.status_code == 200
    assert response.json()["id"] == "quranic"


def test_unknown_profile_returns_error_shape():
    response = client.get("/api/v1/profiles/xyz")
    assert response.status_code == 404
    body = response.json()
    assert body["error"]["code"] == "http_error"
    assert "xyz" in body["error"]["message"]


def test_to_ref_gives_small_reference():
    ref = get_profile("msa").to_ref()
    assert isinstance(ref, ProfileRef)
    assert ref.id == "msa"