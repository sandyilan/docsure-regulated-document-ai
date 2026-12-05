from scripts.evaluate_extraction import normalize


def test_amount_normalization_ignores_currency_and_thousands_separator():
    assert normalize("amount", "$1,250.00") == normalize("amount", "1250")


def test_date_normalization_accepts_iso_and_day_first_date():
    assert normalize("document_date", "2026-10-05") == normalize(
        "document_date", "05/10/2026"
    )


def test_name_normalization_ignores_case_and_punctuation():
    assert normalize("subject_name", "Asha Retail, Ltd.") == normalize(
        "subject_name", "asha retail ltd"
    )
