import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
BASE = "/api/v1/phonology"

VOWEL_IDS = {
    "msa-v-a_short", "msa-v-i_short", "msa-v-u_short",
    "msa-v-a_long", "msa-v-i_long", "msa-v-u_long",
}


def get_sounds(**params):
    return client.get(f"{BASE}/sounds", params=params)


def ids(response) -> set[str]:
    return {s["sound_id"] for s in response.json()["sounds"]}


def test_kind_vowel_returns_the_six_vowels_without_warning():
    r = get_sounds(kind="vowel")
    assert r.status_code == 200
    assert ids(r) == VOWEL_IDS
    assert r.json()["warnings"] == []


@pytest.mark.parametrize(
    "params,expected",
    [
        ({"quality": "a"}, {"msa-v-a_short", "msa-v-a_long"}),
        ({"quality": "u"}, {"msa-v-u_short", "msa-v-u_long"}),
        ({"length": "long"}, {"msa-v-a_long", "msa-v-i_long", "msa-v-u_long"}),
        ({"length": "short"}, {"msa-v-a_short", "msa-v-i_short", "msa-v-u_short"}),
        ({"quality": "i", "length": "short"}, {"msa-v-i_short"}),
    ],
)
def test_vowel_filters(params, expected):
    assert ids(get_sounds(**params)) == expected


@pytest.mark.parametrize(
    "q,expected",
    [
        ("a", {"msa-v-a_short"}),
        ("a\u02d0", {"msa-v-a_long"}),
        ("\u064e", {"msa-v-a_short"}),
        ("\u0648", {"msa-v-u_long", "msa-c-w"}),
    ],
)
def test_vowel_search(q, expected):
    assert ids(get_sounds(q=q)) == expected


def test_consonant_filter_excludes_vowels():
    assert ids(get_sounds(place="velar")) == {"msa-c-k"}


def test_vowel_filter_excludes_consonants():
    assert ids(get_sounds(quality="a", kind="consonant")) == set()


def test_default_list_contains_both_kinds():
    kinds = {s["kind"] for s in get_sounds().json()["sounds"]}
    assert kinds == {"consonant", "vowel"}


@pytest.mark.parametrize(
    "params", [{"quality": "e"}, {"length": "medium"}, {"quality": ""}]
)
def test_invalid_vowel_filters_return_422(params):
    assert get_sounds(**params).status_code == 422


def test_vowel_detail():
    r = client.get(f"{BASE}/sounds/msa-v-a_long")
    assert r.status_code == 200
    data = r.json()
    assert data["kind"] == "vowel"
    assert data["features"]["length"] == "long"
    assert data["ipa"] == "a\u02d0"


def test_unknown_vowel_is_404():
    r = client.get(f"{BASE}/sounds/msa-v-zzz")
    assert r.status_code == 404
    assert r.json()["error"]["code"] == "http_error"