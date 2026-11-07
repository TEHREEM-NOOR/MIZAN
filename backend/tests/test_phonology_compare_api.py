import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
BASE = "/api/v1/phonology"


def compare(*ids):
    return client.get(f"{BASE}/compare", params={"ids": list(ids)})


def test_compare_two_sounds():
    r = compare("msa-c-t", "msa-c-t_emph")
    assert r.status_code == 200
    data = r.json()
    assert data["comparable"] is True
    assert data["differing_count"] == 1
    assert data["differing"][0]["feature"] == "pharyngealized"
    assert data["unverified_count"] == 2


def test_compare_four_sounds():
    assert compare("msa-c-b", "msa-c-t", "msa-c-k", "msa-c-q").status_code == 200


def test_compare_vowels():
    data = compare("msa-v-a_short", "msa-v-a_long").json()
    assert data["comparable"] is True
    assert [e["feature"] for e in data["differing"]] == ["length"]


def test_compare_mixed_kinds_is_not_comparable():
    data = compare("msa-c-t", "msa-v-a_short").json()
    assert data["comparable"] is False
    assert data["notes"]


def test_unknown_sound_is_404():
    r = compare("msa-c-t", "msa-c-zzz")
    assert r.status_code == 404
    assert r.json()["error"]["code"] == "http_error"


@pytest.mark.parametrize(
    "ids",
    [
        ["msa-c-t"],
        ["msa-c-b", "msa-c-t", "msa-c-k", "msa-c-q", "msa-c-s"],
        ["msa-c-t", "msa-c-t"],
        ["msa-c-t", "BAD_ID"],
    ],
)
def test_invalid_id_lists_return_422(ids):
    assert compare(*ids).status_code == 422


def test_missing_ids_returns_422():
    assert client.get(f"{BASE}/compare").status_code == 422


def test_compare_error_uses_standard_shape():
    body = compare("msa-c-t").json()
    assert body["error"]["code"] == "validation_error"


def test_features_default_is_unchanged():
    data = client.get(f"{BASE}/features").json()
    assert [f["feature"] for f in data["features"]] == [
        "place", "manner", "voicing", "pharyngealized",
    ]


def test_vowel_features():
    data = client.get(f"{BASE}/features", params={"kind": "vowel"}).json()
    assert [f["feature"] for f in data["features"]] == [
        "quality", "length", "height", "backness",
    ]
    for f in data["features"]:
        for v in f["values"]:
            assert v["provenance"]["verification"] == "unverified"


def test_length_definition_says_it_is_not_a_duration():
    data = client.get(f"{BASE}/features", params={"kind": "vowel"}).json()
    length = next(f for f in data["features"] if f["feature"] == "length")
    assert all("not a phonetic duration" in v["provenance"]["notes"] for v in length["values"])


def test_invalid_features_kind_returns_422():
    assert client.get(f"{BASE}/features", params={"kind": "glide"}).status_code == 422


def test_every_vowel_feature_value_in_the_inventory_is_defined():
    from app.phonology.vowels import VOWELS

    data = client.get(f"{BASE}/features", params={"kind": "vowel"}).json()
    defined = {
        f["feature"]: {v["value"] for v in f["values"]} for f in data["features"]
    }
    for v in VOWELS:
        for name, value in v.features.model_dump().items():
            assert value in defined[name], (v.sound_id, name, value)