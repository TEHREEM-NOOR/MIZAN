import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
BASE = "/api/v1/syllable"
STRESS = "\u02c8"
MAKTAB_IDS = ["msa-c-m", "msa-v-a_short", "msa-c-k", "msa-c-t",
              "msa-v-a_short", "msa-c-b"]
MAKTAB_AR = "\u0645\u064e\u0643\u0652\u062a\u064e\u0628\u0652"
NONFINAL = ["msa-c-k", "msa-v-a_short", "msa-c-m", "msa-v-a_long", "msa-c-k",
            "msa-c-t", "msa-v-a_short"]


def post(**body):
    return client.post(f"{BASE}/analyze", json=body)


# ---------- rules ----------

def test_rules_endpoint():
    r = client.get(f"{BASE}/rules")
    assert r.status_code == 200
    d = r.json()
    groups = [x["group"] for x in d["rules"]]
    assert {g: groups.count(g) for g in set(groups)} == {
        "phonotactics": 5, "syllabification": 6, "weight": 3, "stress": 6}
    assert d["all_rules_unverified"] and d["default_use_inference"] is True
    assert all(x["verification"] == "unverified" for x in d["rules"])
    assert {p["pattern"] for p in d["patterns"]} == {"CV", "CVV", "CVC", "CVVC", "CVCC"}
    st06 = next(x for x in d["rules"] if x["rule_id"] == "ST-06")
    assert st06["evidence_type"] == "inference" and st06["can_disable"]
    assert st06["source_wording"] is None and st06["inference_reasoning"]
    assert next(x for x in d["rules"] if x["rule_id"] == "PT-05")["implemented"] is False


# ---------- successful analyses ----------

def test_sound_ids():
    r = post(input_kind="sound_ids", sound_ids=MAKTAB_IDS)
    assert r.status_code == 200
    d = r.json()
    assert d["success"] and d["failed_stage"] is None and d["ipa"] == "mak.tab"
    assert d["stress"]["marked_ipa"] == STRESS + "mak.tab"
    assert [s["pattern"] for s in d["syllables"]] == ["CVC", "CVC"]
    assert [s["weight"] for s in d["syllables"]] == ["heavy", "heavy"]
    assert [s["stressed"] for s in d["syllables"]] == [True, False]
    assert d["syllables"][0]["coda_ipa"] == "k" and d["syllables"][1]["onset_ipa"] == "t"
    assert d["phonotactics"]["valid"] and d["clusters"]["cluster_count"] == 1
    assert d["weight"]["weights"] == ["heavy", "heavy"]
    assert d["all_rules_unverified"] and d["sound_ids"] == MAKTAB_IDS


def test_ipa():
    d = post(input_kind="ipa", text="maktab").json()
    assert d["success"] and d["input_text"] == "maktab" and len(d["tokens"]) == 6


def test_arabic_preserved_exactly():
    d = post(input_kind="arabic", text=MAKTAB_AR).json()
    assert d["success"] and d["input_text"] == MAKTAB_AR
    assert d["sound_ids"] == MAKTAB_IDS and d["tokens"][-1]["end"] == len(MAKTAB_AR)


def test_pause_form_stress_st04():
    d = post(input_kind="ipa", text="rabt", form="pause").json()
    assert d["success"] and d["stress"]["rule_id"] == "ST-04"
    assert d["syllables"][0]["weight"] == "superheavy"


def test_inference_switch():
    on = post(input_kind="sound_ids", sound_ids=NONFINAL, form="pause").json()
    off = post(input_kind="sound_ids", sound_ids=NONFINAL, form="pause",
               use_inference=False).json()
    assert on["stress"]["status"] == "assigned" and on["stress"]["decided_by_inference"]
    assert off["stress"]["status"] == "no_rule_available" and off["success"]
    assert off["use_inference"] is False and off["stress"]["stressed_index"] is None


def test_monosyllable_is_success_with_no_rule_available():
    d = post(input_kind="ipa", text="maa".replace("aa", "a\u02d0")).json()
    assert d["success"] and d["stress"]["status"] == "no_rule_available"


# ---------- failures are results, not HTTP errors ----------

def test_reader_failure_stage_input():
    r = post(input_kind="arabic", text="\u0645\u0643\u064e")
    assert r.status_code == 200
    d = r.json()
    assert not d["success"] and d["failed_stage"] == "input"
    assert d["phonotactics"] is None and d["weight"] is None and d["syllables"] == []
    assert d["syllabification"]["issues"][0]["code"] == "INPUT-MISSING-DIACRITIC"


def test_phonotactic_failure_stage():
    d = post(input_kind="ipa", text="am").json()
    assert not d["success"] and d["failed_stage"] == "phonotactics"
    assert d["phonotactics"]["valid"] is False and d["stress"]["status"] == "failed"


def test_syllabification_failure_stage():
    d = post(input_kind="ipa", text="rima".replace("ima", "iam")).json()
    assert not d["success"]
    assert d["failed_stage"] in ("syllabification", "phonotactics", "input")


def test_full_form_superheavy_rejected():
    d = post(input_kind="ipa", text="razi\u02d0r", form="full").json()
    assert not d["success"] and d["failed_stage"] == "syllabification"


def test_unknown_sound_id():
    d = post(input_kind="sound_ids", sound_ids=["msa-c-zzz"]).json()
    assert not d["success"] and d["failed_stage"] == "input"


# ---------- request validation (422, standard error shape) ----------

@pytest.mark.parametrize("body", [
    {"input_kind": "ipa"},
    {"input_kind": "arabic"},
    {"input_kind": "sound_ids"},
    {"input_kind": "sound_ids", "sound_ids": []},
    {"input_kind": "sound_ids", "sound_ids": ["msa-c-m"], "text": "m"},
    {"input_kind": "ipa", "text": "ma", "sound_ids": ["msa-c-m"]},
    {"input_kind": "dialect", "text": "ma"},
    {"input_kind": "ipa", "text": "ma", "form": "quranic"},
    {"input_kind": "ipa", "text": "m" * 129},
    {"input_kind": "sound_ids", "sound_ids": ["msa-c-m"] * 65},
    {"input_kind": "ipa", "text": "ma", "variety": "cairene"},
    {"input_kind": "ipa", "text": "ma", "use_inference": "maybe"},
])
def test_invalid_requests(body):
    r = client.post(f"{BASE}/analyze", json=body)
    assert r.status_code == 422
    assert r.json()["error"]["code"] == "validation_error"


def test_empty_text_is_a_result_not_an_error():
    d = post(input_kind="ipa", text="").json()
    assert not d["success"] and d["syllabification"]["issues"][0]["code"] == "INPUT-EMPTY"


def test_wrong_method():
    assert client.get(f"{BASE}/analyze").status_code == 405
