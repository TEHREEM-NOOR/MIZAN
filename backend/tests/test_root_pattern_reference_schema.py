"""M5 consolidated inventory: schema, normalization and template-tool tests.

Structural tests only. They establish no linguistic truth.
"""

import ast
import importlib.util

import pytest
from pydantic import ValidationError

from app.root_pattern.reference.loader import get_pattern
from app.root_pattern.reference.normalization import (
    POLICY_ID,
    detect_unresolved,
    make_form_value,
    normalize,
)
from app.root_pattern.reference.templates import (
    TemplateParseError,
    comparison_key,
    parse_template,
    render_template,
)
from app.schemas.root_pattern_reference import (
    CharOp,
    FormValue,
    NormalizationDiff,
    NormalizationStep,
    ReferenceStatus,
    StemTemplate,
    TemplateElement,
    apply_char_ops,
)

FA, AIN, LAM = "\u0641", "\u0639", "\u0644"
FATHA, KASRA, DAMMA, SHADDA, SUKUN = "\u064e", "\u0650", "\u064f", "\u0651", "\u0652"
WAW, YA, ALIF = "\u0648", "\u064a", "\u0627"
LETTERS = [FA, AIN, LAM]


def R(i, **kw):
    return TemplateElement(kind="radical", radical_index=i, **kw)


def V(q, letter=None):
    return TemplateElement(kind="vowel", vowel=q, letter=letter)


def PC(letter, **kw):
    return TemplateElement(kind="pattern_consonant", letter=letter, **kw)


# ---- Decision 3: five independent status dimensions ----
def test_status_has_exactly_five_independent_dimensions():
    assert set(ReferenceStatus.model_fields) == {
        "source", "owner_scope", "teacher", "transcription", "engine"}


def test_status_defaults_keep_teacher_pending_and_engine_not_implemented():
    status = ReferenceStatus(source="verified_against_LAO", owner_scope="approved",
                             transcription="certain")
    assert status.teacher == "pending" and status.engine == "not_implemented"


@pytest.mark.parametrize("field,value", [
    ("source", "teacher_verified"), ("owner_scope", "implemented"),
    ("teacher", "verified"), ("transcription", "unknown"), ("engine", "implemented"),
])
def test_status_rejects_values_that_would_merge_dimensions(field, value):
    good = dict(source="verified_against_LAO", owner_scope="approved",
                teacher="pending", transcription="certain", engine="not_implemented")
    good[field] = value
    with pytest.raises(ValidationError):
        ReferenceStatus(**good)


def test_status_extra_fields_forbidden():
    with pytest.raises(ValidationError):
        ReferenceStatus(source="verified_against_LAO", owner_scope="approved",
                        transcription="certain", verified=True)


# ---- Decision 1: source_form / normalized_form / normalization_diff ----
def test_unchanged_form_has_empty_diff():
    value = make_form_value("\u0641" + FATHA + "\u0639" + FATHA + "\u0644" + FATHA)
    assert value.source_form == value.normalized_form
    assert value.normalization_diff.steps == [] and value.normalization_diff.char_ops == []
    assert value.normalization_diff.policy_id == POLICY_ID


def test_duplicate_mark_is_removed_and_recorded_not_overwritten():
    source = FA + FATHA + FATHA + AIN + SHADDA + FATHA + LAM + FATHA
    result = normalize(source)
    assert result.normalized == FA + FATHA + AIN + SHADDA + FATHA + LAM + FATHA
    assert [s.rule_id for s in result.diff.steps] == ["N1-duplicate_mark_removal"]
    assert apply_char_ops(source, result.diff.char_ops) == result.normalized
    value = make_form_value(source)
    assert value.source_form == source and value.is_changed


def test_conflicting_vowels_are_reported_but_not_resolved():
    source = LAM + FATHA + KASRA + SHADDA
    result = normalize(source)
    assert result.normalized == source
    assert result.diff.steps == []
    assert any("conflicting_short_vowels" in u for u in result.diff.unresolved)
    assert detect_unresolved(source) == result.diff.unresolved


def test_normalization_is_idempotent():
    source = FA + FATHA + FATHA + AIN + SUKUN + SUKUN
    once = normalize(source).normalized
    assert normalize(once).normalized == once and normalize(once).diff.steps == []


def test_form_value_rejects_inconsistent_diff():
    step = NormalizationStep(rule_id="N1", before="ab", after="a")
    op = CharOp(op="delete", source_start=1, source_end=2, source_text="b", normalized_text="")
    ok = NormalizationDiff(policy_id=POLICY_ID, steps=[step], char_ops=[op])
    assert FormValue(source_form="ab", normalized_form="a", normalization_diff=ok).is_changed
    empty = NormalizationDiff(policy_id=POLICY_ID)
    with pytest.raises(ValidationError):  # differing forms need an explicit diff
        FormValue(source_form="ab", normalized_form="a", normalization_diff=empty)
    with pytest.raises(ValidationError):  # identical forms must have an empty diff
        FormValue(source_form="a", normalized_form="a", normalization_diff=ok)
    with pytest.raises(ValidationError):  # steps not chained from the source form
        FormValue(source_form="xb", normalized_form="a", normalization_diff=ok)
    with pytest.raises(ValidationError):  # steps end somewhere else
        FormValue(source_form="ab", normalized_form="b", normalization_diff=ok)


def test_char_op_rejects_bad_spans():
    with pytest.raises(ValidationError):
        CharOp(op="delete", source_start=2, source_end=1, source_text="", normalized_text="")
    with pytest.raises(ValidationError):
        CharOp(op="delete", source_start=0, source_end=2, source_text="a", normalized_text="")
    with pytest.raises(ValidationError):
        CharOp(op="insert", source_start=0, source_end=1, source_text="a", normalized_text="b")
    with pytest.raises(ValueError):
        apply_char_ops("abc", [CharOp(op="delete", source_start=0, source_end=1,
                                      source_text="x", normalized_text="")])


# ---- Decision 2: radical slots, repeated placement, gemination, consonants ----
def test_repeated_placement_and_gemination_are_distinct_and_exclusive():
    assert R(3, repeated_placement=True).repeated_placement
    assert R(3, geminate=True).geminate and not R(3, geminate=True).repeated_placement
    with pytest.raises(ValidationError):
        R(3, geminate=True, repeated_placement=True)


def test_pattern_consonant_may_be_geminate_but_other_kinds_may_not():
    assert PC(WAW, geminate=True).geminate
    for bad in (dict(kind="vowel", vowel="a", geminate=True),
                dict(kind="wasl", letter=ALIF, vowel="i", geminate=True),
                dict(kind="pattern_consonant", letter=WAW, repeated_placement=True),
                dict(kind="pattern_consonant", letter=WAW, radical_index=1),
                dict(kind="pattern_consonant", letter="w")):
        with pytest.raises(ValidationError):
            TemplateElement(**bad)


def test_vowel_letter_rules():
    assert V("aa", ALIF).letter == ALIF and V("ii", YA).letter == YA
    for bad in (dict(kind="vowel", vowel="aa"), dict(kind="vowel", vowel="a", letter=ALIF),
                dict(kind="vowel", vowel="ii", letter=ALIF), dict(kind="vowel")):
        with pytest.raises(ValidationError):
            TemplateElement(**bad)


def test_marker_elements_are_constrained():
    TemplateElement(kind="wasl", letter=ALIF, vowel="i")
    TemplateElement(kind="person_prefix", letter=YA, vowel="u")
    TemplateElement(kind="citation_ending", ending="sukun")
    for bad in (dict(kind="wasl", letter=ALIF, vowel="a"), dict(kind="wasl", letter=ALIF),
                dict(kind="person_prefix", letter=YA, vowel="i"),
                dict(kind="citation_ending"), dict(kind="citation_ending", ending="sukun", vowel="a")):
        with pytest.raises(ValidationError):
            TemplateElement(**bad)


def test_template_first_occurrences_stay_in_order_and_repeats_are_explicit():
    ok = StemTemplate(elements=[R(1), V("a"), R(2), R(3), V("a"), R(3, repeated_placement=True)])
    ok.check_radicals(3)
    assert ok.radical_slots() == [1, 2, 3]
    for elements in (
        [R(1), V("a"), R(2), R(2), R(3)],                                   # repeat without flag
        [R(1, repeated_placement=True), V("a"), R(2), R(3)],                # first occurrence flagged
        [R(1), V("a"), R(3), V("a"), R(2)],                                 # out of order
        [R(1), V("a"), R(2), V("a")],                                       # missing slot
    ):
        with pytest.raises(ValueError):
            StemTemplate(elements=elements).check_radicals(3)
    with pytest.raises(ValueError):                                         # arity 4 needs C4
        StemTemplate(elements=[R(1), V("a"), R(2), R(3)]).check_radicals(4)


def test_repeated_placement_is_not_a_fourth_radical():
    template = StemTemplate(elements=[R(1), V("a"), R(2), R(3), V("a"), R(3, repeated_placement=True)])
    template.check_radicals(3)
    with pytest.raises(ValueError):
        template.check_radicals(4)


# ---- pattern record invariants (mutating a real record) ----
def _mutated(pattern_id, change):
    data = get_pattern(pattern_id).model_dump(mode="json")
    change(data)
    from app.schemas.root_pattern_reference import PatternRecord
    return PatternRecord.model_validate(data)


@pytest.mark.parametrize("change", [
    lambda d: d.update(arity=4),                                           # group/arity mismatch
    lambda d: d["status"].update(source="owner_summary_unchecked"),        # pattern must be LAO-verified
    lambda d: d["status"].update(owner_scope="not_assessed"),
    lambda d: d.update(transcription_notes=[]) or d["status"].update(transcription="uncertain"),
    lambda d: d["forms"].pop("perfect"),                                   # column neither present nor absent
    lambda d: d["absent_forms"].update(perfect="blank_in_source"),         # column both present and absent
    lambda d: d["unavailable_templates"].pop("perfective_passive"),        # stem neither present nor absent
    lambda d: d.update(radical_letter_map=["\u0641", "\u0639"]),
    lambda d: d.update(group="resembling_triliteral"),                     # wrong group for the id
])
def test_record_invariants_reject_bad_data(change):
    with pytest.raises(ValidationError):
        _mutated("F-II", change)


def test_anomalous_record_cannot_claim_certain_transcription():
    def change(d):
        d["status"]["transcription"] = "certain"
        d["transcription_notes"] = []
    with pytest.raises(ValidationError):
        _mutated("F-II", change)


def test_structure_must_match_the_perfective_template():
    def change(d):
        d["structure"]["geminated_radical_slots"] = []
    with pytest.raises(ValidationError):
        _mutated("F-II", change)


# ---- template parser / renderer ----
@pytest.mark.parametrize("form,stem,expected", [
    ("\u0641\u064e\u0639\u064e\u0644\u064e", "perfective_active", "C1 a C2 a C3"),
    ("\u0641\u064e\u0639\u0651\u064e\u0644\u064e", "perfective_active", "C1 a C2* a C3"),
    ("\u064a\u064f\u0641\u064e\u0639\u0651\u0650\u0644", "imperfective_active", "C1 a C2* i C3"),
    ("\u0627\u0650\u0641\u0652\u0639\u064e\u0644\u0651\u064e", "perfective_active", "C1 C2 a C3*"),
])
def test_parse_basic_templates(form, stem, expected):
    template = parse_template(form, stem, LETTERS)
    tokens = []
    for e in template.elements:
        if e.kind in ("wasl", "person_prefix", "citation_ending"):
            continue
        tokens.append(f"C{e.radical_index}" + ("*" if e.geminate else "") if e.kind == "radical"
                      else e.vowel)
    assert " ".join(tokens) == expected


@pytest.mark.parametrize("form,stem", [
    # ya after fatha with no sukun: more than one reading
    (YA + FATHA + "\u062a" + FATHA + FA + FATHA + AIN + SUKUN + LAM + FATHA + YA, "imperfective_active"),
    # waw after fatha with no mark: more than one reading
    (FA + FATHA + AIN + FATHA + WAW + LAM + FATHA, "perfective_active"),
])
def test_ambiguous_forms_are_refused_not_guessed(form, stem):
    with pytest.raises(TemplateParseError):
        parse_template(form, stem, LETTERS)


def test_parser_refuses_conflicting_vowels():
    with pytest.raises(TemplateParseError):
        parse_template(LAM + FATHA + KASRA, "perfective_active", LETTERS)


def test_render_round_trips_modulo_documented_conventions():
    for pid in ("F-II", "F-XII", "F-XIII", "R-01", "R-20", "Q-IV"):
        record = get_pattern(pid)
        rendered = render_template(record.templates["perfective_active"], record.radical_letter_map)
        source = record.forms["perfect"].values[0].normalized_form
        assert comparison_key(rendered) == comparison_key(source), pid


def test_comparison_key_ignores_only_sukun_and_marks_on_alif():
    a = FA + SUKUN + ALIF + FATHA + AIN
    b = FA + ALIF + AIN
    assert comparison_key(a) == comparison_key(b)
    assert comparison_key(FA + FATHA) != comparison_key(FA + KASRA)


# ---- boundary ----
@pytest.mark.parametrize("module,allowed", [
    ("app.schemas.root_pattern_reference", {"app.schemas.base"}),
    ("app.root_pattern.reference.normalization", {"app.schemas.root_pattern_reference"}),
    ("app.root_pattern.reference.templates",
     {"app.schemas.root_pattern_reference", "app.root_pattern.reference.normalization"}),
    ("app.root_pattern.reference.loader", {"app.schemas.root_pattern_reference"}),
    ("app.root_pattern.reference.classes",
     {"app.schemas.root_classification", "app.root_pattern.reference.loader"}),
])
def test_reference_modules_do_not_import_the_engine(module, allowed):
    origin = importlib.util.find_spec(module).origin
    with open(origin, encoding="utf-8-sig") as handle:
        tree = ast.parse(handle.read())
    found = {n.module for n in ast.walk(tree)
             if isinstance(n, ast.ImportFrom) and n.module and n.module.startswith("app.")}
    assert found <= allowed, found - allowed