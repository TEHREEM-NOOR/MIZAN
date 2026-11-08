from typing import get_args

import pytest
from fastapi.testclient import TestClient
from app.phonology.vowels import VOWELS
from app.main import app
from app.phonology.consonants import CONSONANTS
from app.schemas.phonology import Place

client = TestClient(app)
BASE = "/api/v1/phonology"

EMPHATICS = {
    "msa-c-s_emph",
    "msa-c-d_emph",
    "msa-c-t_emph",
    "msa-c-dh_emph",
}


def get_sounds(**params):
    return client.get(f"{BASE}/sounds", params=params)


def ids(response) -> set[str]:
    return {s["sound_id"] for s in response.json()["sounds"]}


# ---------- list ----------

def test_list_returns_whole_inventory():
    r = get_sounds()
    assert r.status_code == 200
    data = r.json()
    assert data["count"] == len(data["sounds"]) == len(CONSONANTS)


def test_list_records_carry_provenance():
    data = get_sounds().json()
    for s in data["sounds"]:
        assert s["provenance"]["evidence_status"]
        assert s["provenance"]["verification"] in ("unverified", "source_checked")
    assert data["unverified_count"] == sum(
        1 for s in data["sounds"] if s["provenance"]["verification"] == "unverified"
    )


def test_list_has_notice():
    assert get_sounds().json()["notice"]


# ---------- filters ----------

@pytest.mark.parametrize(
    "params,expected",
    [
        ({"place": "pharyngeal"}, {"msa-c-hha", "msa-c-ayn"}),
        ({"place": "glottal"}, {"msa-c-hamza", "msa-c-h"}),
        ({"place": "uvular"}, {"msa-c-kh", "msa-c-gh", "msa-c-q"}),
        ({"manner": "affricate"}, {"msa-c-j"}),
        ({"manner": "trill"}, {"msa-c-r"}),
        ({"manner": "lateral"}, {"msa-c-l"}),
        ({"manner": "nasal"}, {"msa-c-m", "msa-c-n"}),
        ({"place": "uvular", "manner": "stop"}, {"msa-c-q"}),
        ({"pharyngealized": "true"}, EMPHATICS),
        ({"kind": "consonant", "place": "labiovelar"}, {"msa-c-w"}),
    ],
)
def test_filters(params, expected):
    r = get_sounds(**params)
    assert r.status_code == 200
    assert ids(r) == expected


def test_voicing_filters_partition_the_inventory():
    voiceless = ids(get_sounds(voicing="voiceless"))
    voiced = ids(get_sounds(voicing="voiced"))
    assert voiceless.isdisjoint(voiced)
    assert len(voiceless) + len(voiced) == len(CONSONANTS)


def test_pharyngealized_false_excludes_emphatics():
    found = ids(get_sounds(pharyngealized="false"))
    assert found.isdisjoint(EMPHATICS)
    assert len(found) == len(CONSONANTS) - len(EMPHATICS)

# it was causing isuue 
# def test_kind_vowel_is_empty_with_warning():
#     data = get_sounds(kind="vowel").json()
#     assert data["count"] == 0
#     assert data["warnings"]


def test_profile_quranic_is_empty():
    assert get_sounds(profile="quranic").json()["count"] == 0


def test_profile_msa_returns_everything():
    assert get_sounds(profile="msa").json()["count"] == len(CONSONANTS)


# ---------- search ----------

@pytest.mark.parametrize(
    "q,expected",
    [
        ("\u0633", {"msa-c-s"}),
        ("\u0635", {"msa-c-s_emph"}),
        ("\u062a", {"msa-c-t"}),
        ("\u0637", {"msa-c-t_emph"}),
        ("\u0634", {"msa-c-sh"}),
        ("s", {"msa-c-s"}),
        ("s\u02e4", {"msa-c-s_emph"}),
        ("t\u02e4", {"msa-c-t_emph"}),
        ("\u0283", {"msa-c-sh"}),
        ("\u0621", {"msa-c-hamza"}),
        ("\u0623", {"msa-c-hamza"}),
        ("msa-c-t", {"msa-c-t"}),
        ("MSA-C-T", {"msa-c-t"}),
    ],
)
def test_search_by_ipa_grapheme_and_id(q, expected):
    r = get_sounds(q=q)
    assert r.status_code == 200
    assert ids(r) == expected


def test_search_does_not_include_realizations_by_default():
    assert get_sounds(q="\u0261").json()["count"] == 0


def test_search_includes_realizations_on_request():
    r = get_sounds(q="\u0261", include_realizations="true")
    assert ids(r) == {"msa-c-j", "msa-c-q"}


def test_search_phoneme_vs_realization_of_glottal_stop():
    assert ids(get_sounds(q="\u0294")) == {"msa-c-hamza"}
    both = ids(get_sounds(q="\u0294", include_realizations="true"))
    assert both == {"msa-c-hamza", "msa-c-q"}


def test_search_no_match_is_empty_200():
    r = get_sounds(q="zzz")
    assert r.status_code == 200
    assert r.json()["count"] == 0


def test_search_combines_with_filters():
    assert ids(get_sounds(q="s", place="alveolar")) == {"msa-c-s"}
    assert get_sounds(q="s", place="uvular").json()["count"] == 0


# ---------- invalid input ----------

@pytest.mark.parametrize(
    "params",
    [
        {"place": "throat"},
        {"manner": "sticky"},
        {"voicing": "half"},
        {"kind": "glide"},
        {"profile": "klingon"},
        {"pharyngealized": "maybe"},
        {"q": ""},
        {"q": "s t"},
        {"include_realizations": "perhaps"},
    ],
)
def test_invalid_values_return_422(params):
    assert get_sounds(**params).status_code == 422


def test_invalid_filter_uses_standard_error_shape():
    r = get_sounds(place="throat")
    body = r.json()
    assert r.status_code == 422
    assert body["error"]["code"] == "validation_error"
    assert any("place" in d["loc"] for d in body["error"]["details"])


def test_overlong_query_returns_422():
    assert get_sounds(q="a" * 33).status_code == 422


# ---------- detail ----------

def test_sound_detail_returns_record():
    r = client.get(f"{BASE}/sounds/msa-c-q")
    assert r.status_code == 200
    data = r.json()
    assert data["ipa"] == "q"
    assert data["features"]["place"] == "uvular"
    assert {x["phonetic"] for x in data["realizations"]} == {"\u0294", "\u0261"}


def test_unknown_sound_is_404_in_standard_shape():
    r = client.get(f"{BASE}/sounds/msa-c-zzz")
    assert r.status_code == 404
    assert r.json()["error"]["code"] == "http_error"


def test_malformed_sound_id_is_422():
    assert client.get(f"{BASE}/sounds/BAD_ID").status_code == 422


# ---------- features ----------

def test_features_lists_the_four_features_in_order():
    data = client.get(f"{BASE}/features").json()
    assert [f["feature"] for f in data["features"]] == [
        "place", "manner", "voicing", "pharyngealized",
    ]


def test_place_values_match_the_enum():
    data = client.get(f"{BASE}/features").json()
    place = data["features"][0]
    assert [v["value"] for v in place["values"]] == list(get_args(Place))


def test_feature_definitions_are_unverified():
    data = client.get(f"{BASE}/features").json()
    for f in data["features"]:
        for v in f["values"]:
            assert v["provenance"]["verification"] == "unverified"


def test_pharyngealized_is_marked_as_modeling_choice():
    data = client.get(f"{BASE}/features").json()
    phar = data["features"][3]
    assert phar["kind"] == "boolean"
    assert phar["values"][0]["provenance"]["evidence_status"] == "engineering_assumption"


def test_every_place_used_by_the_inventory_is_defined():
    data = client.get(f"{BASE}/features").json()
    defined = {v["value"] for v in data["features"][0]["values"]}
    assert {c.features.place for c in CONSONANTS} <= defined




def test_list_returns_whole_inventory():
    r = get_sounds()
    assert r.status_code == 200
    data = r.json()
    assert data["count"] == len(data["sounds"]) == len(CONSONANTS) + len(VOWELS)


def test_kind_vowel_returns_vowels_without_warning():
    data = get_sounds(kind="vowel").json()
    assert data["count"] == len(VOWELS)
    assert data["warnings"] == []


def test_profile_msa_returns_everything():
    assert get_sounds(profile="msa").json()["count"] == len(CONSONANTS) + len(VOWELS)