from app.metrics import PASHTO_LETTERS, character_error_rate, letter_recall, normalize


def test_normalize_removes_marks_and_collapses_space():
    assert normalize("کِتاب\u200c   ہے") == "کتاب ہے"


def test_cer():
    assert character_error_rate("abcdefghij", "abcdefghij") == 0.0
    assert character_error_rate("abcdefghij", "abcdefghix") == 0.1
    assert character_error_rate("", "") == 0.0
    assert character_error_rate("abc", "") == 1.0


def test_pashto_letter_recall_detects_substituted_letters():
    reference = "زه ښوونځي ته ځم"
    assert letter_recall(reference, reference, PASHTO_LETTERS) == 1.0
    assert letter_recall(reference, "زه سوونجي ته جم", PASHTO_LETTERS) == 0.0
    assert letter_recall("hello", "hello", PASHTO_LETTERS) == 1.0