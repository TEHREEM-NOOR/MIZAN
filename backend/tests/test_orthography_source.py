from app.text_processing.orthography import CLASSIFICATION_SOURCE


def test_source_text_is_not_corrupted():
    assert "OrthographicCategory" not in CLASSIFICATION_SOURCE
    assert "block chart" in CLASSIFICATION_SOURCE


def test_source_text_keeps_the_mizan_decision_note():
    assert "documented MIZAN decision" in CLASSIFICATION_SOURCE