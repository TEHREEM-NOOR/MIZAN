# API (version 1, prefix /api/v1)

| Method | Path | Purpose |
|---|---|---|
| GET | /health | Status plus database: `healthy` and `ok`, or `degraded` and `unavailable` |
| GET | /profiles | List profiles |
| GET | /profiles/{id} | One profile, 404 if unknown |
| GET | /models | List models |
| GET | /engines | List engines |
| GET | /engines/{id}/capabilities | Capabilities, 404 if unknown |
| POST | /text/process | Inspect, classify, tokenize and optionally normalize Arabic text (M2) |
| GET | /text/policies | List normalization policies and which profiles allow them (M2) |

Planned, not implemented: POST /analyses, /comparisons, /generations.

## POST /text/process

Request:

```json
{"text": "<Arabic text>", "profile": "msa", "normalization_policy": "none"}
```

- `profile`: `msa` or `quranic` (default `msa`).
- `normalization_policy`: default `none`. Allowed values: `none`, `unicode_nfc`, `unicode_nfd`, `remove_diacritics`, `remove_tatweel`, `normalize_alif`, `normalize_hamza`. The `quranic` profile accepts only `none`, `unicode_nfc` and `unicode_nfd`.
- `text`: validated by the M1 rules (not empty, at most 1000 characters, no control characters, at least one Arabic letter). It is never trimmed or normalized.

Response fields: `original_text`, `profile`, `normalization_policy`, `normalized_text`, `characters`, `orthography`, `orthography_summary`, `tokens`, `normalization`, `warnings`, `metadata`. `metadata.morphological_analysis_performed` is always `false`. Offsets are Unicode code points.

Invalid requests (empty text, no Arabic letter, too long, unknown profile or policy, a policy the profile rejects) return 422 `validation_error`.

## Errors

All errors use one shape:

```json
{"error": {"code": "http_error", "message": "...", "details": null}}
```

Codes: `http_error`, `validation_error` (with details), `internal_error` (no internals exposed). Interactive docs: http://localhost:8010/docs
## Phonology and knowledge endpoints (M3)
See docs/m3-phonetics-phonology.md for the list. All are read-only GET endpoints and use the standard error shape.

## Syllable endpoints (M4)
| Method | Path | Purpose |
|---|---|---|
| POST | /syllable/analyze | Full MSA pipeline: phonotactics, syllables, weight, clusters, stress |
| GET | /syllable/rules | All M4 rules with evidence type and verification |

Request: {"input_kind": "arabic|ipa|sound_ids", "text": "...", "sound_ids": [...], "form": "full|pause", "use_inference": true}. Rule or input failures return 200 with success=false and failed_stage; malformed requests return 422.


## Root-and-pattern (M5, MSA, all output unverified)

| Method | Path | Purpose |
|---|---|---|
| GET | /root-pattern/measures | 19 measure records with status, notations, unresolved items |
| GET | /root-pattern/classification-rules | The 10 classification rules |
| POST | /root-pattern/classify | Classify a root `{radicals}` |
| POST | /root-pattern/generate | Generate stems `{radicals, measure_id, lexical_vowel?, acknowledge_unverified}`; 404 for an unknown measure |
| POST | /root-pattern/analyze | Recognise a vocalized stem `{text, acknowledge_unverified}` |

Generation and recognition fail unless `acknowledge_unverified` is true. Invalid input returns 422.
