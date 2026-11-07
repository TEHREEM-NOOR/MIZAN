from app.text_processing.tokenizer import (
    TokenType,
    reconstruct,
    separators,
    tokenize,
)

KAF, TA, BA = "\u0643", "\u062a", "\u0628"
FATHA = "\u064e"
WAKATABA = "\u0648\u064e\u0643\u064e\u062a\u064e\u0628\u064e"
ALTALIB = "\u0627\u0644\u0637\u0651\u064e\u0627\u0644\u0650\u0628\u064f"
ALDARS = "\u0627\u0644\u062f\u0651\u064e\u0631\u0652\u0633\u064e"
SENTENCE = f"{WAKATABA} {ALTALIB} {ALDARS}."


def texts(text):
    return [t.text for t in tokenize(text)]


def kinds(text):
    return [t.token_type for t in tokenize(text)]


def test_sentence_tokens():
    assert texts(SENTENCE) == [WAKATABA, ALTALIB, ALDARS, "."]
    assert kinds(SENTENCE) == [
        TokenType.ARABIC_WORD, TokenType.ARABIC_WORD,
        TokenType.ARABIC_WORD, TokenType.PUNCTUATION,
    ]


def test_attached_forms_are_not_split():
    # No clitic or article segmentation: that is morphology (later).
    assert texts(WAKATABA) == [WAKATABA]
    assert texts("\u0648\u064e\u0627\u0644\u0652\u0643\u0650\u062a\u064e\u0627\u0628\u064f") == [
        "\u0648\u064e\u0627\u0644\u0652\u0643\u0650\u062a\u064e\u0627\u0628\u064f"
    ]


def test_spans_match_original_text():
    for t in tokenize(SENTENCE):
        assert SENTENCE[t.start : t.end] == t.text
    assert [t.index for t in tokenize(SENTENCE)] == [0, 1, 2, 3]


def test_bismillah_two_tokens():
    text = "\u0628\u0650\u0633\u0652\u0645\u0650 \u0627\u0644\u0644\u0651\u064e\u0647\u0650"
    assert len(tokenize(text)) == 2


def test_arabic_punctuation_is_separate():
    text = "\u0643\u0650\u062a\u064e\u0627\u0628\u060c \u0642\u064e\u0644\u064e\u0645\u064c."
    assert kinds(text) == [
        TokenType.ARABIC_WORD, TokenType.PUNCTUATION,
        TokenType.ARABIC_WORD, TokenType.PUNCTUATION,
    ]
    assert texts(text)[1] == "\u060c"


def test_every_punctuation_character_is_its_own_token():
    assert texts("...") == [".", ".", "."]


def test_mixed_arabic_and_latin_with_space():
    text = "Arabic \u0643\u0650\u062a\u064e\u0627\u0628"
    assert kinds(text) == [TokenType.NON_ARABIC_WORD, TokenType.ARABIC_WORD]


def test_mixed_script_without_space_is_one_token():
    text = "Arabic" + KAF + TA + BA
    assert kinds(text) == [TokenType.MIXED_SCRIPT_WORD]


def test_rahman_with_superscript_alef_is_one_token():
    rahman = "\u0627\u0644\u0631\u064e\u0651\u062d\u0652\u0645\u064e\u0670\u0646\u0650"
    assert texts(rahman) == [rahman]
    assert kinds(rahman) == [TokenType.ARABIC_WORD]


def test_quranic_annotation_sign_is_own_token():
    assert kinds("\u06de") == [TokenType.QURANIC_SIGN]
    assert kinds(KAF + "\u06dd") == [TokenType.ARABIC_WORD, TokenType.QURANIC_SIGN]
    assert kinds(KAF + " \u06dd") == [TokenType.ARABIC_WORD, TokenType.QURANIC_SIGN]


def test_attached_and_free_pause_signs():
    assert texts(KAF + "\u06d6") == [KAF + "\u06d6"]  # attached: same token
    assert kinds(KAF + " \u06d6") == [TokenType.ARABIC_WORD, TokenType.ISOLATED_MARK]


def test_tatweel_stays_inside_word():
    word = KAF + "\u0640\u0640" + TA
    assert texts(word) == [word]
    assert kinds(word) == [TokenType.ARABIC_WORD]


def test_zwnj_inside_word():
    word = KAF + "\u200c" + TA
    assert texts(word) == [word]


def test_digits():
    assert kinds("\u0661\u0662") == [TokenType.NUMBER]
    assert kinds("abc12") == [TokenType.NON_ARABIC_WORD, TokenType.NUMBER]


def test_whitespace_variants_and_spans():
    text = f"  {KAF}\t\n  {TA}   "
    tokens = tokenize(text)
    assert [t.text for t in tokens] == [KAF, TA]
    assert tokens[0].start == 2
    assert all(g == "" or g.isspace() for g in separators(text, tokens))


def test_reconstruct_is_exact():
    for text in (SENTENCE, f"  {KAF}\t\n  {TA}   ", "Arabic \u06de " + KAF, "..."):
        assert reconstruct(text, tokenize(text)) == text


def test_empty_and_whitespace_only():
    assert tokenize("") == []
    assert tokenize("   \t\n") == []
    assert reconstruct("   ", []) == "   "


def test_deterministic():
    assert tokenize(SENTENCE) == tokenize(SENTENCE)


def test_maximum_length_input():
    text = (KAF + " ") * 500
    tokens = tokenize(text)
    assert len(tokens) == 500
    assert reconstruct(text, tokens) == text