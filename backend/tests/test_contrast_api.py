import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
URL = "/api/v1/phonology/contrasts"


def get(**params):
    return client.get(URL, params=params)


def ids(r):
    return {v["contrast"]["contrast_id"] for v in r.json()["contrasts"]}


def test_list_all():
    r = get()
    assert r.status_code == 200
    data = r.json()
    assert data["count"] == len(data["contrasts"]) == 6
    assert data["notice"]
    assert len(data["statuses"]) == 3


def test_filter_by_sound_matches_either_side():
    assert ids(get(sound_id="msa-c-t")) == {"msa-contrast-t_vs_t_emph"}
    assert ids(get(sound_id="msa-c-z")) == {"msa-contrast-s_vs_z"}
    assert ids(get(sound_id="msa-c-s")) == {
        "msa-contrast-s_vs_s_emph", "msa-contrast-s_vs_z",
    }


def test_filter_by_status():
    assert get(status="unverified_example").json()["count"] == 5
    assert ids(get(status="no_example")) == {"msa-contrast-a_short_vs_a_long"}
    assert get(status="verified_minimal_pair").json()["count"] == 0


def test_differing_features_are_computed():
    view = get(sound_id="msa-c-k").json()["contrasts"][0]
    assert view["differing_features"] == ["place"]
    assert view["comparable"] is True
    assert "manner" in view["shared_features"]


def test_nothing_is_claimed_phonemic():
    for v in get().json()["contrasts"]:
        assert v["contrast"]["kind"] == "feature_difference_only"


def test_unknown_sound_is_404():
    r = get(sound_id="msa-c-zzz")
    assert r.status_code == 404
    assert r.json()["error"]["code"] == "http_error"


@pytest.mark.parametrize(
    "params", [{"status": "certain"}, {"sound_id": "BAD ID"}, {"profile": "x"}]
)
def test_invalid_values_return_422(params):
    r = get(**params)
    assert r.status_code == 422
    assert r.json()["error"]["code"] == "validation_error"